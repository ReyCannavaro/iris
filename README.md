# Iris

**Iris** is a modular, AI-directed programmatic video studio built around **Antigravity Skills** and **Remotion**.

Instead of generating fragile, raw pixels from scratch, Iris guides an AI agent and a human creator through a strict **Creative Brief -> Storyboard Approval -> Audio-First Asset Pipeline -> Modular Remotion Assembly -> Visual QA & Render** workflow.

## Key Principles

1. **Mandatory Creative Brief Gate**: The AI agent is forbidden from jumping straight into code or asset generation when creative details are missing. It interviews the creator about format, pacing, style preset, narration, voice/image backend preference, and visual assets first.
2. **General-Purpose Modular Framework**: Works across multiple video formats (`pop-up-story`, `kinetic-explainer`, `ui-showcase`, or custom compositions) sharing reusable motion primitives (`SpringPop`, `CameraRig`, `PaperCutout`, `WordCaption`, `AudioBed`).
3. **Hybrid Asset Pipeline (Local/Free First, API Optional)**:
   - **Default (Free / Local)**: `edge-tts` or Windows built-in speech, pure-Python `sfx_synth.py`, `faster-whisper` (or text-aligned timing fallback), Antigravity built-in `image-generator` / programmatic SVG, and `image_prep.py` (Pillow / optional `rembg`).
   - **Optional API Backends**: If the user supplies API keys (`GEMINI_API_KEY`, `ELEVENLABS_API_KEY`, `OPENAI_API_KEY`), Iris asks first and can route TTS or image generation through those APIs.
4. **Audio-First Timeline**: Voiceover and audio cues are generated and measured before assembling Remotion `<Sequence>` durations so scenes and word-by-word captions stay perfectly synchronized.

## Directory Structure

```text
iris/
├── README.md
├── requirements.txt
├── .env.example
├── projects/                          # Generated per-video Remotion workspaces
└── .agents/
    └── skills/
        └── iris/
            ├── SKILL.md               # Main SOP and mandatory interview rules
            ├── references/
            │   ├── brief-checklist.md
            │   ├── style-presets.md
            │   ├── pacing-and-motion.md
            │   └── hybrid-backends.md
            ├── scripts/               # Built-in CLI tools for audio, images, & setup
            │   ├── iris_doctor.py
            │   ├── tts_generate.py
            │   ├── caption_align.py
            │   ├── sfx_synth.py
            │   ├── image_prep.py
            │   ├── image_generate.py
            │   └── init_video_project.mjs
            └── assets/
                └── remotion-starter/  # Reusable Remotion 4 + TypeScript template
```

## Quick Setup

1. Open `C:\Users\Rey Cannavaro\iris` as your **Active Workspace** in Antigravity so `.agents/skills/iris` is automatically discovered.
2. Run the environment diagnostic script:
   ```powershell
   python .agents/skills/iris/scripts/iris_doctor.py
   ```
3. Install optional Python dependencies for free local TTS, image prep, and Whisper alignment:
   ```powershell
   python -m pip install -r requirements.txt
   ```
4. Start a chat in Antigravity with a prompt like:
   > "Pakai skill iris, aku mau bikin video vertikal 60 detik tentang ..."
   Iris will interview you for missing details, prepare assets, scaffold a project in `projects/<slug>/`, preview in Remotion Studio, and render to MP4.
