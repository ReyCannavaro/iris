# Iris Visual Style Presets

Iris ships with modular scene presets in `assets/remotion-starter/src/presets/`. Presets can be used standalone or mixed across scenes in the same video.

---

## 1. `pop-up-story` (2.5D Paper Cutout & Diorama)
Best for personal journeys, storytelling, brand origin stories, and playful explainers.
- **Visual Signature**:
  - Multi-layered 2.5D depth (sky/backdrop, mid-ground buildings/trees, foreground stage grid/ground plane).
  - Assets wrapped in `<PaperCutout>` with crisp white sticker outlines and soft drop shadows.
  - Pop-up transitions (`rotateX` unfolding from 90° flat to 0° upright) with spring physics.
  - Floating badges, toast notifications, and word-by-word highlighted bottom captions.
- **Recommended Assets**:
  - Character cutouts in 3–5 expressions/poses (`idle`, `wave`, `think`, `celebrate`).
  - Separated foreground/midground props processed via `image_prep.py --remove-bg --sticker-outline 10 --shadow`.

## 2. `kinetic-explainer` (Typography, Cards & Data Motion)
Best for educational clips, hooks, comparisons, lists, and fast-paced social explainers.
- **Visual Signature**:
  - High-contrast background (editorial cream or deep slate) with subtle animated grid/noise texture.
  - Bold kinetic headlines entering via `<SpringPop>`, paired with crisp SVG icons, stat cards, and callout badges.
  - Clean step indicators and slide/push camera motion via `<CameraRig>`.
- **Recommended Assets**:
  - Programmatic SVGs, clean stat numbers, optional speaker/mascot corner cutout.

## 3. `ui-showcase` (Product Demo & Feature Spotlight)
Best for SaaS launches, app walkthroughs, feature teasers, and portfolio demos.
- **Visual Signature**:
  - Framed app screenshots or live UI cards floating with subtle 3D perspective tilt and specular border.
  - Animated toast popups, cursor/highlight callouts, and feature pills.
- **Recommended Assets**:
  - High-resolution UI screenshots (`1080px+` width) or custom React UI components inside Remotion.
