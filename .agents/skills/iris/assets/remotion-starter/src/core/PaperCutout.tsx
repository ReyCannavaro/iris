import React from "react";
import { Img, staticFile, useCurrentFrame } from "remotion";
import { EntranceMode } from "../types";
import { SpringPop } from "./SpringPop";
import { COLORS } from "./theme";

interface PaperCutoutProps {
  src?: string;
  customContent?: React.ReactNode;
  label?: string;
  widthPx: number;
  delayFrames?: number;
  idleBob?: boolean;
  stickerRim?: boolean;
  groundShadow?: boolean;
  entranceMode?: EntranceMode;
}

export const PaperCutout: React.FC<PaperCutoutProps> = ({
  src,
  customContent,
  label,
  widthPx,
  delayFrames = 0,
  idleBob = false,
  stickerRim = true,
  groundShadow = false,
  entranceMode = "paper-stand",
}) => {
  const frame = useCurrentFrame();
  const bobY = idleBob ? Math.sin((frame + delayFrames) * 0.14) * 5 : 0;
  const swayDeg = idleBob ? Math.sin((frame + delayFrames) * 0.08) * 1.4 : 0;

  return (
    <SpringPop delayFrames={delayFrames} mode={entranceMode}>
      <div
        style={{
          position: "relative",
          width: widthPx,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
        }}
      >
        {groundShadow ? (
          <div
            style={{
              position: "absolute",
              bottom: -14,
              width: "68%",
              height: 26,
              borderRadius: "50%",
              backgroundColor: "rgba(15, 23, 42, 0.24)",
              filter: "blur(6px)",
              transform: `scale(${1 - bobY * 0.008})`,
              zIndex: 0,
            }}
          />
        ) : null}

        <div
          style={{
            position: "relative",
            zIndex: 1,
            width: "100%",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            transform: `translateY(${bobY}px) rotate(${swayDeg}deg)`,
            filter: stickerRim
              ? "drop-shadow(0px 10px 16px rgba(15, 23, 42, 0.26))"
              : undefined,
          }}
        >
          {customContent ? (
            customContent
          ) : src ? (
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
      </div>
    </SpringPop>
  );
};
