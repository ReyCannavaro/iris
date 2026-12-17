import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { SceneTransitionMode } from "../types";

interface SceneTransitionProps {
  children: React.ReactNode;
  mode?: SceneTransitionMode;
  durationFrames?: number;
}

export const SceneTransition: React.FC<SceneTransitionProps> = ({
  children,
  mode = "fade",
  durationFrames = 10,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  if (mode === "cut") {
    return <AbsoluteFill>{children}</AbsoluteFill>;
  }

  const enterProgress = interpolate(frame, [0, durationFrames], [0, 1], {
    easing: Easing.out(Easing.cubic),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const exitProgress = interpolate(
    frame,
    [Math.max(0, durationInFrames - 8), durationInFrames],
    [1, 0],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  let transform = "";
  let opacity = Math.min(enterProgress, exitProgress);

  if (mode === "book-flip") {
    const rotateX = interpolate(enterProgress, [0, 1], [16, 0]);
    const scale = interpolate(enterProgress, [0, 1], [0.95, 1]);
    transform = `perspective(1200px) rotateX(${rotateX}deg) scale(${scale})`;
    opacity = exitProgress;
  } else if (mode === "slide-up") {
    const y = interpolate(enterProgress, [0, 1], [48, 0]);
    transform = `translateY(${y}px)`;
  }

  return (
    <AbsoluteFill
      style={{
        opacity,
        transform,
        transformOrigin: "bottom center",
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
