import React from "react";
import { Img, staticFile, useCurrentFrame } from "remotion";
import { SpringPop } from "./SpringPop";
import { COLORS } from "./theme";

interface PaperCutoutProps {
  src?: string;
  label?: string;
  widthPx: number;
  delayFrames?: number;
  idleBob?: boolean;
  stickerRim?: boolean;
}

export const PaperCutout: React.FC<PaperCutoutProps> = ({
  src,
  label,
  widthPx,
  delayFrames = 0,
  idleBob = false,
  stickerRim = true,
}) => {
  const frame = useCurrentFrame();
  const bobY = idleBob ? Math.sin((frame + delayFrames) * 0.14) * 5 : 0;
  const swayDeg = idleBob ? Math.sin((frame + delayFrames) * 0.08) * 1.4 : 0;

  return (
    <SpringPop delayFrames={delayFrames} mode="paper-stand">
      <div
        style={{
          width: widthPx,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          transform: `translateY(${bobY}px) rotate(${swayDeg}deg)`,
          filter: stickerRim
            ? "drop-shadow(0px 10px 16px rgba(15, 23, 42, 0.28))"
            : undefined,
        }}
      >
        {src ? (
          <Img
            src={staticFile(src)}
            style={{
              width: "100%",
              height: "auto",
              objectFit: "contain",
            }}
          />
        ) : (
          <div
            style={{
              width: "100%",
              padding: "22px 26px",
              backgroundColor: COLORS.paper,
              border: `5px solid ${COLORS.borderDark}`,
              borderRadius: 24,
              boxShadow: "0 10px 0 rgba(15, 23, 42, 0.18)",
              textAlign: "center",
              fontWeight: 800,
              fontSize: 30,
              color: COLORS.ink,
              fontFamily: "system-ui, -apple-system, Segoe UI, sans-serif",
            }}
          >
            {label || "Iris Prop"}
          </div>
        )}
      </div>
    </SpringPop>
  );
};
