# Iris Creative Brief Checklist

Before producing any storyboard, audio, image, or Remotion code, audit the user's request against this checklist. If any **Mandatory** field is missing or vague, ask the user before proceeding.

## Mandatory Dimensions (Must Be Resolved)

1. **Core Topic & Goal**
   - What story, message, product, or explanation should the video deliver?
   - Target audience and desired viewer action/emotion (inspire, educate, sell, entertain).

2. **Format, Aspect Ratio & Duration**
   - `9:16` (`1080x1920`) for Reels, TikTok, Shorts
   - `16:9` (`1920x1080`) for YouTube, presentations, landing pages
   - `1:1` (`1080x1080`) for square feeds
   - Target length (e.g., 30s, 60s, 90s) and FPS (`30` default or `60`).

3. **Visual Style Preset**
   - Choose from `references/style-presets.md` (`pop-up-story`, `kinetic-explainer`, `ui-showcase`, or custom mix).
   - Color palette / theme mood (warm cream & bold accents, dark tech, pastel editorial, brand colors).

4. **Audio & Voiceover Setup (Hybrid Choice)**
   - **VO Source**:
     - User's own audio recording (ask for file path)
     - Free local TTS (`edge-tts` / Windows offline speech)
     - External API TTS (ask if the user has an API key such as `ELEVENLABS_API_KEY`, `GEMINI_API_KEY`, or `OPENAI_API_KEY`)
     - No VO (on-screen kinetic text + music only)
   - **Voice Style & Language**: Indonesian / English / bilingual; casual, energetic, warm storytelling, or formal.
   - **BGM & SFX**: Music mood changes across scenes and whether motion SFX should be synthesized/included.

5. **Visual Assets Setup (Hybrid Choice)**
   - **Asset Source**:
     - Local/free built-in tools (Antigravity `image-generator`, programmatic SVG, `image_prep.py` sticker cutouts)
     - User-provided photos, screenshots, or logos (ask for file paths)
     - External API image generation (ask if the user has `GEMINI_API_KEY` or `OPENAI_API_KEY`)
   - **Subject Details**: Main character appearance/outfit (if any), key props, logos, or UI screens.

6. **Script / Scene Breakdown**
   - Does the user already have a script or bullet points?
   - If not, offer to draft a concise script + Beat Sheet and confirm whether the user wants edits before asset generation.

---

## Interview Etiquette

- **Never dump 15 questions at once.** Prioritize the top 3–5 missing items per message.
- **Offer sensible defaults** (marked clearly) so beginners can confirm fast while experienced creators can customize deeply.
- **Explicitly ask about API keys vs free/local tools** once per project instead of assuming either way.
- **Stop and confirm** when transitioning from Creative Brief -> Storyboard -> Asset Production.
