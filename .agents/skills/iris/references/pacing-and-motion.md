# Iris Pacing, Motion & Safe-Area Guidelines

## 1. Audio-First Frame Math
- Default frame rate: `30` fps (use `60` fps only if the user requests ultra-smooth motion and accepts longer render time).
- Formula per scene:
  ```ts
  const sceneFrames = Math.ceil(audioDurationSec * fps) + tailPaddingFrames;
  ```
- Recommended `tailPaddingFrames`: `12`–`24` frames (0.4s–0.8s) so narration breathes naturally before a scene transition.
- Avoid awkward dead silence > `1.0s` in vertical short-form (`9:16`) videos unless intentionally dramatic.

## 2. Spring & Easing Defaults
- **Snappy Pop-in (cards, badges, stickers)**: `{ damping: 12, stiffness: 180, mass: 0.8 }`
- **Pop-up Book Unfold (`rotateX`)**: `{ damping: 16, stiffness: 110, mass: 1.0 }`
- **Camera Pan / Zoom**: Smooth `interpolate()` with `Easing.inOut(Easing.cubic)` over `20`–`45` frames.
- **Character Idle Motion**: Gentle sinusoidal sway/bob (`Math.sin(frame / 10)`) scaled subtly (`2`–`5px` Y or `1.5°` rotation) so cutouts feel alive without distracting from text.

## 3. Safe Areas (Crucial for Vertical `9:16` Content)
In `1080x1920` (TikTok / Instagram Reels / YouTube Shorts), platform UI covers the edges:
- **Top Safe Margin**: Keep critical titles below `y = 220px` (~11.5%).
- **Bottom Safe Margin**: Keep captions and key visuals above `y = 1520px` (leave `~360–400px` clear at bottom, or place `WordCaption` around `bottom: 240px–300px`).
- **Right Safe Margin**: Leave `120px` on the right edge clear of critical small labels (like/comment/share buttons sit there).
- **Left Margin**: At least `72px`.

## 4. Typography & Composition Guardrails
- Minimum body/caption font size at `1080px` width: `44px`–`56px` bold with dark stroke (`pop-outline`, default) or high-contrast pill backdrop (`pill-dark`).
- Never use CSS `transition` on Remotion captions or animated nodes; always animate with `spring()` / `interpolate()` and keep horizontal word spacing generous (`gap: 16px`) so highlighted words never merge together.
- Keep `WordCaption` chunks to **3–5 words per line** centered symmetrically (`left: 72, right: 72` in `9:16`) so viewers scan instantly.
- **Anti-Overlap Rule**: Place `headline` banners in the top zone (`~10%`–`18%`), stacked `toasts` / floating cards in the upper-middle zone (`26%`–`48%`, leaving `>= 10%` vertical gap between stacked cards), and grounded characters/desks on the lower ground plane (`yPercent: 76%–84%`) with `groundShadow: true` so cards never collide with character heads.
- Never place low-contrast colored text directly over busy illustrations without a subtle drop shadow, outline, or card surface.
