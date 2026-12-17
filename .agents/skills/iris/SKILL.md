---
name: iris
description: This skill should be used when the user asks to "create a video", "make a content video", "bikin video", "buat video", "generate video with iris", "remotion video", "video storytelling", or wants an AI-directed, interactive workflow to detail an idea, prepare voiceover/image assets using hybrid local or API backends, and render a Remotion video.
version: 0.2.0
---

# Iris — AI-Directed Programmatic Video Studio

Iris is a general-purpose, modular video production workflow built on **Remotion** and hybrid local/API asset tools. Follow every phase strictly in order. Never skip the interactive Creative Brief Gate or jump straight to code when the user's idea still has ambiguous creative or technical details.

---

## Core Operating Rules

1. **Mandatory Interview Gate**: Never invent missing user preferences (aspect ratio, visual style, narration tone, voice gender, character identity, language, or API backend choice). Audit the user's prompt against `references/brief-checklist.md` and ask targeted follow-up questions before producing assets or code.
2. **Ask in Batches (3–5 Questions Max)**: Group missing details concisely (prefer `ask_question` for discrete choices plus plain questions for open creative details) so the user is not overwhelmed.
3. **Hybrid Backend Rule (Local/Free Default + Optional API)**: Default to free local tools (`scripts/tts_generate.py`, `scripts/audio_prep.py`, `scripts/bgm_synth.py`, `scripts/sfx_synth.py`, `scripts/caption_align.py`, `scripts/image_prep.py`, built-in `image-generator`, and SVG components). During briefing, transparently warn that free `edge-tts` sounds flatter/formal for casual storytelling, and ask whether the user wants:
   - User voice recording polished via `audio_prep.py` (most natural & free),
   - Free local `edge-tts` (fast prototype), or
   - Expressive API TTS (`GEMINI_API_KEY` with `--style` & `<laugh>`/`<breath>` tags, `OPENAI_API_KEY` `gpt-4o-mini-tts`, or `ELEVENLABS_API_KEY`).
4. **Audio-First Timing**: Always generate or ingest voiceover audio and measure exact durations before finalizing Remotion scene frame counts.
5. **Visual QA Before Full Render**: Render representative keyframe PNGs and inspect them visually before rendering the full MP4.

---

## Workflow Phases

### Phase 0: Environment Diagnostic

Before starting production in a workspace, check tool availability:

```powershell
python .agents/skills/iris/scripts/iris_doctor.py
```

If dependencies are missing, inform the user cleanly and explain which fallback or optional install applies. Do not silently fail.

### Phase 1: Creative Brief Interview (Mandatory)

Read `references/brief-checklist.md` and evaluate the user's initial prompt. Identify every unanswered mandatory dimension:

1. **Goal & Audience**: Storytelling, product showcase, tutorial/explainer, or social hook.
2. **Format & Specs**: Aspect ratio (`9:16` vertical, `16:9` widescreen, or `1:1`), target duration, and language.
3. **Visual Style Preset**: Consult `references/style-presets.md` and let the user choose (`pop-up-story`, `kinetic-explainer`, `ui-showcase`, or custom blend).
4. **Audio & Voice Backend**:
   - Voiceover source: user-recorded audio file, local/free TTS, API TTS (ask if user has a key), or no VO (music + on-screen text only).
   - Voice persona (gender, tone, pacing) and background music mood.
5. **Visual Assets & Identity**:
   - Source: built-in `image-generator` / programmatic SVG, user-supplied photos/logos, or API image generation (ask if user has a key).
   - Recurring characters, brand colors, typography mood, or specific scenes/shots required.
6. **Script Detail**: Does the user already have a script/outline, or should Iris draft one for approval?

Ask only what is still unknown or underspecified. Repeat follow-up turns until the Creative Brief is complete.

### Phase 2: Script, Beat Sheet & Approval Gate

Once the brief is clear, write a structured **Beat Sheet** (scene-by-scene plan) containing:
- Scene ID and preset type
- Spoken narration (VO line) and on-screen highlight text
- Visual elements, props, character poses, and camera motion
- Audio cues (SFX triggers, BGM mood shifts)
- Estimated duration

Save the plan in `projects/<slug>/brief-and-storyboard.md` (or present it clearly in chat) and **wait for explicit user approval** before running asset generation or scaffolding Remotion.

### Phase 3: Audio-First Asset Production

Consult `references/hybrid-backends.md` for exact flags and fallback behavior.

1. **Scaffold project first** so assets land directly in `projects/<slug>/public/assets/`:
   ```powershell
   node .agents/skills/iris/scripts/init_video_project.mjs --slug <slug> --preset <preset> --ratio <9:16|16:9|1:1>
   ```
2. **Produce Voiceover & Synced Captions per Scene** (or full VO):
   - **If user records their own voice**: polish raw mic audio first with `audio_prep.py`, then run `caption_align.py`:
     ```powershell
     python .agents/skills/iris/scripts/audio_prep.py --in raw_scene1.wav --out projects/<slug>/public/assets/audio/scene1.mp3
     ```
   - **Local/free default** (`edge-tts` neural voices with Indonesian loanword normalization and native `WordBoundary` sync, falling back to Windows offline SAPI):
     ```powershell
     python .agents/skills/iris/scripts/tts_generate.py --text "..." --out projects/<slug>/public/assets/audio/scene1.mp3 --captions-out projects/<slug>/src/data/captions-scene1.json --lang id --backend auto
     ```
   - **Optional expressive API backend** (when user requests and supplies key): pass `--backend gemini|openai|elevenlabs` with `--style "casual energetic Indonesian storyteller"` (and optional inline vocal tags `<laugh>`, `<breath>`, `<short pause>` for Gemini TTS).
   - Record exact audio duration in seconds (printed as JSON by `tts_generate.py` or `audio_prep.py`) and convert to frames (`Math.ceil(seconds * fps) + paddingFrames`).
3. **Align External/User-Recorded/API Audio (when `tts_generate.py` did not emit `edge-word-boundary`)**:
   ```powershell
   python .agents/skills/iris/scripts/caption_align.py --audio projects/<slug>/public/assets/audio/scene1.mp3 --text "..." --out projects/<slug>/src/data/captions-scene1.json
   ```
4. **Synthesize Built-in SFX & Background Music**:
   - SFX presets (`pop`, `whoosh`, `chime`, `click`, `error`, `riser`):
     ```powershell
     python .agents/skills/iris/scripts/sfx_synth.py --preset pop --out projects/<slug>/public/assets/sfx/pop.wav
     ```
   - Always include BGM unless the user prefers pure silence. If the user does not supply a music track, generate a loopable instrumental bed (`upbeat-marimba`, `chill-lofi`, `warm-inspiring`, `tense-pulse`):
     ```powershell
     python .agents/skills/iris/scripts/bgm_synth.py --preset upbeat-marimba --bars 4 --out projects/<slug>/public/assets/audio/bgm.mp3
     ```

### Phase 4: Visual Asset Preparation

1. **Generate or Gather Raw Art**:
   - For local/free illustration/props: invoke `image-generator` (with explicit style consistency rules matching the selected preset) or author clean inline React SVG components.
   - If the user chose an external API backend and provided a key: run `scripts/image_generate.py`.
2. **Post-Process for Remotion** (`scripts/image_prep.py`):
   - Remove backgrounds (using local `rembg` or solid-color flood removal).
   - For `pop-up-story` paper-cutout style, apply sticker outline + soft shadow:
     ```powershell
     python .agents/skills/iris/scripts/image_prep.py --in raw_char.png --out projects/<slug>/public/assets/images/char_wave.png --remove-bg --sticker-outline 10 --shadow --max-size 1200
     ```

### Phase 5: Modular Remotion Assembly

Consult `references/pacing-and-motion.md` for motion physics, safe areas, and camera curves.

1. Populate `projects/<slug>/src/data/videoManifest.ts` with measured scene frame durations, caption JSON imports, `bgmSrc`, `backdrop` (`office`, `campus`, `room`, `minimal`), `transition` (`book-flip`, `slide-up`, `fade`), audio cues, and visual layers.
2. Pass custom animated SVG components cleanly through `componentRegistry` on `<MainVideo>` (referenced by `layer.componentKey`) rather than modifying `src/core/` internals.
3. Verify visual framing rules from `references/pacing-and-motion.md`: never stack toasts on top of character heads or other cards, keep elements centered around `xPercent: 50` unless intentionally staggered, and ensure characters sit cleanly on the ground stage with `groundShadow`.

### Phase 6: Visual QA & Render

1. Install dependencies inside `projects/<slug>` if not yet installed (`npm install`).
2. Render representative still frames (`npx remotion still MainVideo out/check-01.png --frame=<f>`) across key scene transitions and inspect them via `read_file` to verify:
   - Text readability and social platform safe areas (no clipping under UI overlays)
   - Paper cutout alignment, layering, and contrast
   - Caption visibility
3. Offer the user a live preview command (`npx remotion studio`) or final MP4 render:
   ```powershell
   npx remotion render MainVideo out/<slug>.mp4
   ```

---

## Additional Resources

### Reference Files
- **`references/brief-checklist.md`** — Required and optional Creative Brief questions and interview etiquette.
- **`references/style-presets.md`** — Built-in visual presets (`pop-up-story`, `kinetic-explainer`, `ui-showcase`) and customization guidelines.
- **`references/pacing-and-motion.md`** — Frame math, `spring()` presets, safe-area margins, and audio-visual sync rules.
- **`references/hybrid-backends.md`** — Local/free vs API backend options, environment variables, and installation notes.

### Built-in Scripts
- **`scripts/iris_doctor.py`** — Checks Node, Python, packages (`Pillow`, `rembg`, `edge-tts`, `imageio-ffmpeg`, etc.), and optional API keys.
- **`scripts/init_video_project.mjs`** — Copies `assets/remotion-starter/` into `projects/<slug>/` and configures aspect ratio & preset.
- **`scripts/tts_generate.py`** — Hybrid voiceover generator returning JSON with exact duration, frame estimates, Indonesian phonetic normalization, and `--style` emotion control.
- **`scripts/audio_prep.py`** — FFmpeg voice mastering tool (silence trim, EQ/compressor, `-14 LUFS` loudness) for user-recorded narration.
- **`scripts/bgm_synth.py`** — Zero-dependency procedural loopable BGM synthesizer (`upbeat-marimba`, `chill-lofi`, `warm-inspiring`, `tense-pulse`).
- **`scripts/caption_align.py`** — Word-level caption timestamp generator (`faster-whisper` or deterministic text-audio alignment fallback).
- **`scripts/sfx_synth.py`** — Zero-dependency pure-Python synthesizer for common motion SFX (`pop`, `whoosh`, `chime`, `click`, `error`, `riser`).
- **`scripts/image_prep.py`** — Background removal, 2.5D sticker white-border & shadow generator, and image optimizer.
- **`scripts/image_generate.py`** — Optional API image generator (Gemini / OpenAI) for users supplying API keys.
