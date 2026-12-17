import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CaptionData, CaptionStyleMode } from "../types";
import { COLORS, SAFE_AREA } from "./theme";

interface WordCaptionProps {
  captions?: CaptionData;
  captionStyle?: CaptionStyleMode;
}

export const WordCaption: React.FC<WordCaptionProps> = ({
  captions,
  captionStyle = "pop-outline",
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  if (!captions || captions.chunks.length === 0) {
    return null;
  }

  const currentMs = (frame / fps) * 1000;
  const activeChunk =
    captions.chunks.find(
      (chunk) => currentMs >= chunk.startMs && currentMs <= chunk.endMs + 160
    ) || null;

  if (!activeChunk) {
    return null;
  }

  const isVertical = height > width;
  const bottomOffset = isVertical
    ? SAFE_AREA.vertical.bottomPx
    : SAFE_AREA.landscape.bottomPx;

  const isPill = captionStyle === "pill-dark";

  return (
    <div
      style={{
        position: "absolute",
        // Keep caption box strictly centered so it never drifts off-axis
        left: isVertical ? SAFE_AREA.vertical.sidePx : SAFE_AREA.landscape.sidePx,
        right: isVertical ? SAFE_AREA.vertical.sidePx : SAFE_AREA.landscape.sidePx,
        bottom: bottomOffset,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        zIndex: 50,
      }}
    >
      <div
        style={{
          display: "inline-flex",
          flexWrap: "wrap",
          justifyContent: "center",
          alignItems: "baseline",
          gap: "8px 16px",
          padding: isPill ? "12px 24px" : "8px 16px",
          borderRadius: isPill ? 18 : 0,
          backgroundColor: isPill ? "rgba(15, 23, 42, 0.78)" : "transparent",
          backdropFilter: isPill ? "blur(6px)" : undefined,
        }}
      >
        {activeChunk.words.map((word, idx) => {
          const wordStartFrame = (word.startMs / 1000) * fps;
          const isSpoken =
            currentMs >= word.startMs && currentMs <= word.endMs + 45;
          const hasStarted = currentMs >= word.startMs;

          const pop = hasStarted
            ? spring({
                frame: Math.max(0, frame - wordStartFrame),
                fps,
                config: { damping: 14, stiffness: 260, mass: 0.5 },
              })
            : 0;

          const liftY = isSpoken ? interpolate(pop, [0, 1], [0, -4]) : 0;
          const wordScale = isSpoken ? interpolate(pop, [0, 1], [1, 1.04]) : 1;

          return (
            <span
              key={`${word.startMs}-${idx}`}
              style={{
                display: "inline-block",
                padding: "0 2px",
                fontFamily: "system-ui, -apple-system, Segoe UI, sans-serif",
                fontWeight: 900,
                fontSize: isVertical ? 48 : 42,
                lineHeight: 1.22,
                color: isSpoken ? COLORS.highlightYellow : "#FFFFFF",
                transform: `translateY(${liftY}px) scale(${wordScale})`,
                WebkitTextStroke: isPill ? undefined : "7px #0F172A",
                paintOrder: "stroke fill",
                textShadow: isPill
                  ? "0 3px 8px rgba(0,0,0,0.65)"
                  : "0 5px 14px rgba(15, 23, 42, 0.78)",
              }}
            >
              {word.text}
            </span>
          );
        })}
      </div>
    </div>
  );
};
