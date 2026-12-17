import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { CaptionData } from "../types";
import { COLORS, SAFE_AREA } from "./theme";

interface WordCaptionProps {
  captions?: CaptionData;
}

export const WordCaption: React.FC<WordCaptionProps> = ({ captions }) => {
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

  return (
    <div
      style={{
        position: "absolute",
        left: 64,
        right: 64,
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
          gap: "8px 12px",
          padding: "12px 22px",
          borderRadius: 18,
          backgroundColor: "rgba(15, 23, 42, 0.72)",
          backdropFilter: "blur(6px)",
        }}
      >
        {activeChunk.words.map((word, idx) => {
          const isSpoken =
            currentMs >= word.startMs && currentMs <= word.endMs + 90;
          return (
            <span
              key={`${word.startMs}-${idx}`}
              style={{
                fontFamily: "system-ui, -apple-system, Segoe UI, sans-serif",
                fontWeight: 800,
                fontSize: isVertical ? 46 : 40,
                lineHeight: 1.2,
                color: isSpoken ? COLORS.highlightYellow : "#FFFFFF",
                transform: isSpoken ? "scale(1.06)" : "scale(1)",
                transition: "transform 80ms ease-out",
                textShadow: "0 3px 8px rgba(0,0,0,0.65)",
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
