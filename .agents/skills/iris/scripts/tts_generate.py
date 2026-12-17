"""Hybrid voiceover generator for Iris (local edge-tts/SAPI + expressive style APIs)."""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import platform
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _iris_utils import (
    align_proportional_words,
    attach_original_punctuation,
    build_caption_payload,
    get_audio_duration_seconds,
    load_env_upwards,
    normalize_indonesian_tts_text,
    transcode_audio,
    write_pcm16_wav,
)

DEFAULT_EDGE_VOICES = {
    "id": "id-ID-ArdiNeural",
    "id-male": "id-ID-ArdiNeural",
    "id-female": "id-ID-GadisNeural",
    "en": "en-US-AndrewNeural",
    "en-male": "en-US-AndrewNeural",
    "en-female": "en-US-AriaNeural",
    "en-uk-male": "en-GB-RyanNeural",
    "en-uk-female": "en-GB-SoniaNeural",
}


def _default_edge_voice(lang: str, voice: str | None) -> str:
    if voice:
        return voice
    return DEFAULT_EDGE_VOICES.get(lang.lower(), DEFAULT_EDGE_VOICES["id"])


async def _fetch_edge_voices(lang_filter: str | None, gender_filter: str | None) -> list[dict]:
    import edge_tts  # type: ignore

    voices = await edge_tts.list_voices()
    out: list[dict] = []
    for v in voices:
        locale = v.get("Locale", "")
        gender = v.get("Gender", "")
        if lang_filter and not locale.lower().startswith(lang_filter.lower()):
            continue
        if gender_filter and gender.lower() != gender_filter.lower():
            continue
        tag = v.get("VoiceTag") or {}
        out.append(
            {
                "shortName": v.get("ShortName"),
                "locale": locale,
                "gender": gender,
                "personalities": tag.get("VoicePersonalities", []),
                "categories": tag.get("ContentCategories", []),
            }
        )
    return out


async def _run_edge_tts_stream(
    text: str,
    voice: str,
    rate: str,
    pitch: str,
    volume: str,
    out_mp3: Path,
    capture_words: bool,
) -> list[dict]:
    import edge_tts  # type: ignore

    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    boundary = "WordBoundary" if capture_words else "SentenceBoundary"
    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=rate,
        pitch=pitch,
        volume=volume,
        boundary=boundary,
    )
    audio_bytes = bytearray()
    word_events: list[dict] = []
    async for chunk in communicate.stream():
        ctype = chunk.get("type")
        if ctype == "audio":
            audio_bytes.extend(chunk["data"])
        elif capture_words and ctype == "WordBoundary":
            offset_ms = int(round(chunk["offset"] / 10_000))
            dur_ms = max(60, int(round(chunk["duration"] / 10_000)))
            token = str(chunk.get("text", "")).strip()
            if token:
                word_events.append(
                    {"text": token, "startMs": offset_ms, "endMs": offset_ms + dur_ms}
                )

    if not audio_bytes:
        raise RuntimeError("edge-tts returned empty audio stream.")
    out_mp3.write_bytes(bytes(audio_bytes))
    return word_events


def _generate_edge(
    display_text: str,
    spoken_text: str,
    out_path: Path,
    lang: str,
    voice: str | None,
    rate: str,
    pitch: str,
    volume: str,
    capture_words: bool,
) -> tuple[str, list[dict]]:
    selected_voice = _default_edge_voice(lang, voice)
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_mp3 = Path(tmp_dir) / "edge_tts.mp3"
        word_events = asyncio.run(
            _run_edge_tts_stream(
                spoken_text, selected_voice, rate, pitch, volume, tmp_mp3, capture_words
            )
        )
        transcode_audio(tmp_mp3, out_path)
    if capture_words:
        word_events = attach_original_punctuation(word_events, display_text)
    return selected_voice, word_events


def _generate_sapi(text: str, out_path: Path, rate_int: int, voice_hint: str | None) -> str:
    if platform.system() != "Windows":
        raise RuntimeError("Windows SAPI TTS is only available on Windows.")

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_wav = Path(tmp_dir) / "sapi_tts.wav"
        escaped_text = text.replace("'", "''")
        escaped_wav = str(tmp_wav).replace("'", "''")
        select_voice_cmd = ""
        if voice_hint:
            safe_hint = voice_hint.replace("'", "''")
            select_voice_cmd = (
                f"$match = $synth.GetInstalledVoices() | "
                f"Where-Object {{ $_.VoiceInfo.Name -like '*{safe_hint}*' }} | Select-Object -First 1; "
                f"if ($match) {{ $synth.SelectVoice($match.VoiceInfo.Name) }}; "
            )
        ps_script = (
            "Add-Type -AssemblyName System.Speech; "
            "$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            f"$synth.Rate = {rate_int}; "
            f"{select_voice_cmd}"
            f"$synth.SetOutputToWaveFile('{escaped_wav}'); "
            f"$synth.Speak('{escaped_text}'); "
            "$synth.Dispose()"
        )
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0 or not tmp_wav.is_file():
            raise RuntimeError(f"Windows SAPI failed: {proc.stderr.strip()}")
        transcode_audio(tmp_wav, out_path)
    return voice_hint or "windows-default"


def _post_json(url: str, payload: dict, headers: dict[str, str]) -> bytes:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} from {url}: {err_body}") from exc


def _generate_gemini(
    text: str,
    out_path: Path,
    api_key: str,
    voice: str | None,
    model: str,
    style: str | None,
) -> str:
    voice_name = voice or "Puck"
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    part_payload: dict = {"text": text}
    if style:
        part_payload["speechMetadata"] = {"style": style}
    payload = {
        "contents": [{"role": "user", "parts": [part_payload]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice_name}}},
        },
    }
    raw = _post_json(url, payload, {"Content-Type": "application/json"})
    data = json.loads(raw.decode("utf-8"))
    for cand in data.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData")
            if inline and inline.get("data"):
                audio_bytes = base64.b64decode(inline["data"])
                mime = inline.get("mimeType", "")
                with tempfile.TemporaryDirectory() as tmp_dir:
                    if "pcm" in mime.lower() or "l16" in mime.lower() or not mime:
                        tmp_wav = Path(tmp_dir) / "gemini_tts.wav"
                        write_pcm16_wav(audio_bytes, tmp_wav, sample_rate=24000)
                        transcode_audio(tmp_wav, out_path)
                    else:
                        ext = ".wav" if "wav" in mime else ".mp3"
                        tmp_src = Path(tmp_dir) / f"gemini_tts{ext}"
                        tmp_src.write_bytes(audio_bytes)
                        transcode_audio(tmp_src, out_path)
                return voice_name
    raise RuntimeError(f"Gemini response did not contain audio data: {data}")


def _generate_openai(
    text: str,
    out_path: Path,
    api_key: str,
    voice: str | None,
    model: str,
    style: str | None,
) -> str:
    voice_name = voice or "alloy"
    fmt = "wav" if out_path.suffix.lower() == ".wav" else "mp3"
    payload: dict = {
        "model": model,
        "input": text,
        "voice": voice_name,
        "response_format": fmt,
    }
    if style and "gpt-4o" in model:
        payload["instructions"] = style
    raw = _post_json(
        "https://api.openai.com/v1/audio/speech",
        payload,
        {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_src = Path(tmp_dir) / f"openai_tts.{fmt}"
        tmp_src.write_bytes(raw)
        transcode_audio(tmp_src, out_path)
    return voice_name


def _generate_elevenlabs(
    text: str,
    out_path: Path,
    api_key: str,
    voice: str | None,
    stability: float,
    similarity: float,
    style_strength: float,
) -> str:
    voice_id = voice or os.environ.get("ELEVENLABS_VOICE_ID") or "21m00Tcm4TlvDq8ikWAM"
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    payload = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": stability,
            "similarity_boost": similarity,
            "style": style_strength,
            "use_speaker_boost": True,
        },
    }
    raw = _post_json(
        url,
        payload,
        {
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
            "xi-api-key": api_key,
        },
    )
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_mp3 = Path(tmp_dir) / "eleven_tts.mp3"
        tmp_mp3.write_bytes(raw)
        transcode_audio(tmp_mp3, out_path)
    return voice_id


def _resolve_input_text(text_arg: str | None, text_file: str | None) -> str:
    if text_file:
        return Path(text_file).read_text(encoding="utf-8-sig").strip()
    if text_arg:
        return text_arg.strip()
    raise RuntimeError("Provide --text or --text-file when generating voiceover.")


def main() -> None:
    load_env_upwards()
    parser = argparse.ArgumentParser(description="Hybrid voiceover generator for Iris.")
    parser.add_argument("--text", default=None, help="Narration text to synthesize.")
    parser.add_argument("--text-file", default=None, help="UTF-8 file containing narration text.")
    parser.add_argument("--out", default=None, help="Target output audio path (.mp3 or .wav).")
    parser.add_argument(
        "--captions-out",
        default=None,
        help="Optional path to write Remotion word-level captions JSON.",
    )
    parser.add_argument("--words-per-line", type=int, default=4, help="Words per caption chunk.")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS for frame metadata.")
    parser.add_argument(
        "--backend",
        default="auto",
        choices=["auto", "edge", "sapi", "gemini", "openai", "elevenlabs"],
    )
    parser.add_argument(
        "--lang",
        default="id",
        help="Voice preset key (id, id-male, id-female, en, en-male, en-female) or locale prefix.",
    )
    parser.add_argument("--voice", default=None, help="Explicit voice name or ID.")
    parser.add_argument("--gender", default=None, help="Optional gender filter for --list-voices (Male/Female).")
    parser.add_argument("--rate", default="+0%", help="Edge TTS speed (e.g. +8%%, -5%%).")
    parser.add_argument("--pitch", default="+0Hz", help="Edge TTS pitch (e.g. +3Hz, -2Hz).")
    parser.add_argument("--volume", default="+0%", help="Edge TTS volume (e.g. +0%%).")
    parser.add_argument(
        "--style",
        default=None,
        help="Acting tone/instructions for Gemini/OpenAI expressive TTS (e.g. 'casual energetic Indonesian storyteller').",
    )
    parser.add_argument(
        "--no-normalize-id",
        action="store_true",
        help="Disable automatic Indonesian loanword phonetic respelling for edge-tts/sapi.",
    )
    parser.add_argument("--eleven-stability", type=float, default=0.45)
    parser.add_argument("--eleven-similarity", type=float, default=0.78)
    parser.add_argument("--eleven-style", type=float, default=0.35)
    parser.add_argument("--sapi-rate", type=int, default=0, help="Windows SAPI speed (-10 to 10).")
    parser.add_argument("--model", default=None, help="Optional API model override.")
    parser.add_argument("--api-key", default=None, help="Optional API key override.")
    parser.add_argument(
        "--list-voices",
        action="store_true",
        help="List available edge-tts neural voices (optionally filtered by --lang and --gender) and exit.",
    )
    args = parser.parse_args()

    if args.list_voices:
        voices = asyncio.run(_fetch_edge_voices(args.lang, args.gender))
        print(json.dumps({"count": len(voices), "voices": voices}, indent=2))
        return

    if not args.out:
        raise RuntimeError("--out is required unless --list-voices is set.")
    display_text = _resolve_input_text(args.text, args.text_file)
    is_id = args.lang.lower().startswith("id")
    spoken_local_text = (
        normalize_indonesian_tts_text(display_text)
        if (is_id and not args.no_normalize_id)
        else display_text
    )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    used_backend = args.backend
    used_voice = args.voice or ""
    word_events: list[dict] = []
    fallback_note: str | None = None
    want_captions = bool(args.captions_out)

    if args.backend == "auto":
        try:
            used_voice, word_events = _generate_edge(
                display_text,
                spoken_local_text,
                out_path,
                args.lang,
                args.voice,
                args.rate,
                args.pitch,
                args.volume,
                want_captions,
            )
            used_backend = "edge"
        except Exception as edge_err:
            fallback_note = f"edge-tts unavailable ({edge_err}); fell back to windows-sapi."
            used_voice = _generate_sapi(spoken_local_text, out_path, args.sapi_rate, args.voice)
            used_backend = "sapi"
    elif args.backend == "edge":
        used_voice, word_events = _generate_edge(
            display_text,
            spoken_local_text,
            out_path,
            args.lang,
            args.voice,
            args.rate,
            args.pitch,
            args.volume,
            want_captions,
        )
    elif args.backend == "sapi":
        used_voice = _generate_sapi(spoken_local_text, out_path, args.sapi_rate, args.voice)
    elif args.backend == "gemini":
        key = args.api_key or os.environ.get("GEMINI_API_KEY", "")
        if not key:
            raise RuntimeError("GEMINI_API_KEY is required for --backend gemini.")
        used_voice = _generate_gemini(
            display_text,
            out_path,
            key,
            args.voice,
            args.model or "gemini-2.5-flash-preview-tts",
            args.style,
        )
    elif args.backend == "openai":
        key = args.api_key or os.environ.get("OPENAI_API_KEY", "")
        if not key:
            raise RuntimeError("OPENAI_API_KEY is required for --backend openai.")
        used_voice = _generate_openai(
            display_text,
            out_path,
            key,
            args.voice,
            args.model or "gpt-4o-mini-tts",
            args.style,
        )
    elif args.backend == "elevenlabs":
        key = args.api_key or os.environ.get("ELEVENLABS_API_KEY", "")
        if not key:
            raise RuntimeError("ELEVENLABS_API_KEY is required for --backend elevenlabs.")
        used_voice = _generate_elevenlabs(
            display_text,
            out_path,
            key,
            args.voice,
            args.eleven_stability,
            args.eleven_similarity,
            args.eleven_style,
        )

    duration = get_audio_duration_seconds(out_path)
    result: dict = {
        "backend": used_backend,
        "voice": used_voice,
        "output": str(out_path),
        "duration_sec": duration,
        "frames_30fps": int(round(duration * 30)),
        "frames_60fps": int(round(duration * 60)),
    }
    if fallback_note:
        result["note"] = fallback_note
    if args.style:
        result["style"] = args.style

    if args.captions_out:
        if word_events:
            caption_backend = "edge-word-boundary"
            words = word_events
            caption_note = None
        else:
            caption_backend = "proportional"
            words = align_proportional_words(display_text, duration)
            caption_note = "Word boundaries unavailable from TTS backend; used duration-weighted alignment."

        payload = build_caption_payload(
            words=words,
            duration_sec=duration,
            fps=args.fps,
            backend=caption_backend,
            words_per_line=args.words_per_line,
            note=caption_note,
        )
        cap_path = Path(args.captions_out)
        cap_path.parent.mkdir(parents=True, exist_ok=True)
        cap_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        result["captions_out"] = str(cap_path)
        result["captions_backend"] = caption_backend
        result["word_count"] = len(words)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
