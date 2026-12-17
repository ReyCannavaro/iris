"""Hybrid voiceover generator for Iris (free local defaults + optional API backends)."""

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
    get_audio_duration_seconds,
    load_env_upwards,
    transcode_audio,
    write_pcm16_wav,
)

DEFAULT_EDGE_VOICES = {
    "id": "id-ID-ArdiNeural",
    "id-female": "id-ID-GadisNeural",
    "en": "en-US-AndrewNeural",
    "en-female": "en-US-AriaNeural",
}


def _default_edge_voice(lang: str, voice: str | None) -> str:
    if voice:
        return voice
    return DEFAULT_EDGE_VOICES.get(lang, DEFAULT_EDGE_VOICES["id"])


async def _run_edge_tts(text: str, voice: str, rate: str, out_mp3: Path) -> None:
    import edge_tts  # type: ignore

    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await communicate.save(str(out_mp3))


def _generate_edge(text: str, out_path: Path, lang: str, voice: str | None, rate: str) -> str:
    selected_voice = _default_edge_voice(lang, voice)
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_mp3 = Path(tmp_dir) / "edge_tts.mp3"
        asyncio.run(_run_edge_tts(text, selected_voice, rate, tmp_mp3))
        transcode_audio(tmp_mp3, out_path)
    return selected_voice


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
    text: str, out_path: Path, api_key: str, voice: str | None, model: str
) -> str:
    voice_name = voice or "Puck"
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{"parts": [{"text": text}]}],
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
    text: str, out_path: Path, api_key: str, voice: str | None, model: str
) -> str:
    voice_name = voice or "alloy"
    fmt = "wav" if out_path.suffix.lower() == ".wav" else "mp3"
    payload = {"model": model, "input": text, "voice": voice_name, "response_format": fmt}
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


def _generate_elevenlabs(text: str, out_path: Path, api_key: str, voice: str | None) -> str:
    voice_id = voice or os.environ.get("ELEVENLABS_VOICE_ID") or "21m00Tcm4TlvDq8ikWAM"
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    payload = {"text": text, "model_id": "eleven_multilingual_v2"}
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


def main() -> None:
    load_env_upwards()
    parser = argparse.ArgumentParser(description="Hybrid voiceover generator for Iris.")
    parser.add_argument("--text", required=True, help="Narration text to synthesize.")
    parser.add_argument("--out", required=True, help="Target output audio path (.mp3 or .wav).")
    parser.add_argument(
        "--backend",
        default="auto",
        choices=["auto", "edge", "sapi", "gemini", "openai", "elevenlabs"],
    )
    parser.add_argument("--lang", default="id", help="Voice preset language key (id, id-female, en, en-female).")
    parser.add_argument("--voice", default=None, help="Explicit voice name or ID.")
    parser.add_argument("--rate", default="+0%", help="Edge TTS speed (e.g. +5%%, -5%%).")
    parser.add_argument("--sapi-rate", type=int, default=0, help="Windows SAPI speed (-10 to 10).")
    parser.add_argument("--model", default=None, help="Optional API model override.")
    parser.add_argument("--api-key", default=None, help="Optional API key override.")
    args = parser.parse_args()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    used_backend = args.backend
    used_voice = args.voice or ""
    fallback_note: str | None = None

    if args.backend == "auto":
        try:
            used_voice = _generate_edge(args.text, out_path, args.lang, args.voice, args.rate)
            used_backend = "edge"
        except Exception as edge_err:
            fallback_note = f"edge-tts unavailable ({edge_err}); fell back to windows-sapi."
            used_voice = _generate_sapi(args.text, out_path, args.sapi_rate, args.voice)
            used_backend = "sapi"
    elif args.backend == "edge":
        used_voice = _generate_edge(args.text, out_path, args.lang, args.voice, args.rate)
    elif args.backend == "sapi":
        used_voice = _generate_sapi(args.text, out_path, args.sapi_rate, args.voice)
    elif args.backend == "gemini":
        key = args.api_key or os.environ.get("GEMINI_API_KEY", "")
        if not key:
            raise RuntimeError("GEMINI_API_KEY is required for --backend gemini.")
        used_voice = _generate_gemini(
            args.text, out_path, key, args.voice, args.model or "gemini-2.5-flash-preview-tts"
        )
    elif args.backend == "openai":
        key = args.api_key or os.environ.get("OPENAI_API_KEY", "")
        if not key:
            raise RuntimeError("OPENAI_API_KEY is required for --backend openai.")
        used_voice = _generate_openai(
            args.text, out_path, key, args.voice, args.model or "gpt-4o-mini-tts"
        )
    elif args.backend == "elevenlabs":
        key = args.api_key or os.environ.get("ELEVENLABS_API_KEY", "")
        if not key:
            raise RuntimeError("ELEVENLABS_API_KEY is required for --backend elevenlabs.")
        used_voice = _generate_elevenlabs(args.text, out_path, key, args.voice)

    duration = get_audio_duration_seconds(out_path)
    result = {
        "backend": used_backend,
        "voice": used_voice,
        "output": str(out_path),
        "duration_sec": duration,
        "frames_30fps": int(round(duration * 30)),
        "frames_60fps": int(round(duration * 60)),
    }
    if fallback_note:
        result["note"] = fallback_note
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
