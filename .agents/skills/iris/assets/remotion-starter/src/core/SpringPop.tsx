import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SPRING_PRESETS } from "./theme";

export type EntranceMode = "pop" | "paper-stand" | "slide-up" | "fade";

interface SpringPopProps {
  children: React.ReactNode;
  delayFrames?: number;
  mode?: EntranceMode;
  style?: React.CSSProperties;
}

export const SpringPop: React.FC<SpringPopProps> = ({
  children,
  delayFrames = 0,
  mode = "pop",
  style,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const localFrame = Math.max(0, frame - delayFrames);

  const springConfig =
    mode === "paper-stand"
      ? SPRING_PRESETS.paperStand
      : SPRING_PRESETS.snappyPop;

  const progress = spring({
    frame: localFrame,
    fps,
    config: springConfig,
  });

  const opacity = interpolate(localFrame, [0, 6], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  let transform = "";
  if (mode === "pop") {
    const scale = interpolate(progress, [0, 1], [0.4, 1]);
    transform = `scale(${scale})`;
  } else if (mode === "paper-stand") {
    const rotateX = interpolate(progress, [0, 1], [88, 0]);
    const scaleY = interpolate(progress, [0, 1], [0.75, 1]);
    transform = `perspective(900px) rotateX(${rotateX}deg) scaleY(${scaleY})`;
  } else if (mode === "slide-up") {
    const translateY = interpolate(progress, [0, 1], [56, 0]);
    transform = `translateY(${translateY}px)`;
  }

  return (
    <div
      style={{
        opacity,
        transform,
        transformOrigin: mode === "paper-stand" ? "bottom center" : "center",
        ...style,
      }}
    >
      {children}
    </div>
  );
};
