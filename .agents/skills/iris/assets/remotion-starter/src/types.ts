export type ScenePresetType =
  | "pop-up-story"
  | "kinetic-explainer"
  | "ui-showcase";

export interface WordToken {
  text: string;
  startMs: number;
  endMs: number;
}

export interface CaptionChunk {
  text: string;
  startMs: number;
  endMs: number;
  words: WordToken[];
}

export interface CaptionData {
  durationSec: number;
  fps: number;
  totalFrames: number;
  words: WordToken[];
  chunks: CaptionChunk[];
}

export interface AudioCue {
  /** Path relative to public/, e.g. "assets/sfx/pop.wav" */
  src: string;
  /** Frame offset within the scene */
  frame: number;
  volume?: number;
}

export interface PopUpLayer {
  id: string;
  /** Path relative to public/, e.g. "assets/images/tree.png" */
  src?: string;
  /** Optional fallback text/emoji badge if image asset is not yet added */
  label?: string;
  xPercent: number;
  yPercent: number;
  widthPx: number;
  delayFrames?: number;
  zIndex?: number;
  idleBob?: boolean;
  stickerRim?: boolean;
}

export interface ToastItem {
  id: string;
  title: string;
  subtitle?: string;
  tone?: "neutral" | "accent" | "success" | "warning";
  delayFrames: number;
  xPercent?: number;
  yPercent?: number;
}

export interface StatBadge {
  label: string;
  value: string;
  accentColor?: string;
  delayFrames?: number;
}

export interface IrisSceneConfig {
  id: string;
  preset: ScenePresetType;
  durationInFrames: number;
  headline?: string;
  subheadline?: string;
  /** Path relative to public/, e.g. "assets/audio/scene1.mp3" */
  voiceoverSrc?: string;
  captions?: CaptionData;
  sfxCues?: AudioCue[];
  skyColors?: [string, string];
  groundColor?: string;
  accentColor?: string;
  camera?: {
    fromScale?: number;
    toScale?: number;
    fromX?: number;
    toX?: number;
    fromY?: number;
    toY?: number;
  };
  layers?: PopUpLayer[];
  toasts?: ToastItem[];
  badges?: StatBadge[];
  showcaseImageSrc?: string;
  bullets?: string[];
}

export interface IrisVideoManifest {
  title: string;
  bgmSrc?: string;
  bgmVolume?: number;
  scenes: IrisSceneConfig[];
}
