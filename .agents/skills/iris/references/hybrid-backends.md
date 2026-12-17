# Iris Hybrid Backends Matrix

Iris defaults to **local & free** tools and upgrades seamlessly when the user provides API keys. Always ask the user during Phase 1 which backend mode they want to use.

---

## 1. Voiceover (TTS) — `scripts/tts_generate.py`

| Backend Flag | Cost / Requirement | Quality & Notes |
|---|---|---|
| `auto` (default) | Free | Uses `edge-tts` if installed + online (with native `WordBoundary` sync via `--captions-out`); falls back to `windows-sapi` offline on Windows. |
| `edge` | Free (`pip install edge-tts`, internet) | Natural neural Indonesian (`id-ID-ArdiNeural`, `id-ID-GadisNeural`) and English voices. Supports `--list-voices`, `--rate`, `--pitch`, `--volume`, `--text-file`, and `--captions-out`. |
| `sapi` | Free, 100% offline (Windows built-in) | Zero Python dependencies; robotic compared to neural voices, great for offline prototyping. |
| `gemini` | Paid/Free-tier (`GEMINI_API_KEY`) | Uses Gemini TTS-capable endpoint if user supplies key. |
| `elevenlabs` | Paid/Free-tier (`ELEVENLABS_API_KEY`) | Expressive studio voice cloning/acting if user supplies key + voice ID. |
| `openai` | Paid (`OPENAI_API_KEY`) | OpenAI `gpt-4o-mini-tts` / `tts-1` if user supplies key. |

---

## 2. Word-Level Caption Alignment — `scripts/caption_align.py`

| Backend Flag | Requirement | Behavior |
|---|---|---|
| `auto` (default) | Zero extra deps required | Uses `faster-whisper` if installed for acoustic word timestamps; falls back to syllable/character-weighted alignment across exact measured audio duration when `--text` is provided. |
| `whisper` | `pip install faster-whisper` | High-precision acoustic word timestamps from any recorded or generated audio. |
| `proportional` | Zero extra deps | Deterministic duration-weighted word timing using exact audio duration (`mutagen` / `wave` / `ffmpeg`). |

---

## 3. Sound Effects (SFX) — `scripts/sfx_synth.py`

- **100% Local & Zero Dependencies** (Python stdlib `wave`, `math`, `struct`, `random`).
- Generates crisp WAV sound effects (`pop`, `whoosh`, `chime`, `click`, `error`, `riser`).
- Can always be supplemented or replaced with user-supplied `.mp3`/`.wav` BGM and SFX files.

---

## 4. Image Generation & Cutout Prep

| Task | Default Local/Free Path | Optional User API Path |
|---|---|---|
| **Concept Art / Characters / Props** | Antigravity built-in `image-generator` tool OR programmatic React SVG components | `scripts/image_generate.py` using `GEMINI_API_KEY` or `OPENAI_API_KEY` |
| **Background Removal** | `scripts/image_prep.py --remove-bg` (uses local `rembg` ONNX model; falls back to corner-color tolerance masking in Pillow) | N/A |
| **2.5D Paper Sticker Styling** | `scripts/image_prep.py --sticker-outline 10 --shadow` (local Pillow morphological dilation + Gaussian shadow) | N/A |
| **FFmpeg Resolution** | Uses global `ffmpeg` if on PATH, else falls back to Python `imageio-ffmpeg` bundled binary | N/A |
