import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { CameraRig } from "../core/CameraRig";
import { PaperCutout } from "../core/PaperCutout";
import { SpringPop } from "../core/SpringPop";
import { StageBackdrop } from "../core/StageBackdrop";
import { ToastNotification } from "../core/ToastNotification";
import { COLORS, SAFE_AREA } from "../core/theme";
import { ComponentRegistry, IrisSceneConfig } from "../types";

const SPARKLES = [
  { x: "14%", y: "24%", size: 12, phase: 0 },
  { x: "84%", y: "28%", size: 10, phase: 1.4 },
  { x: "22%", y: "48%", size: 9, phase: 2.8 },
  { x: "78%", y: "44%", size: 11, phase: 4.1 },
];

export const PopUpStoryScene: React.FC<{
  scene: IrisSceneConfig;
  componentRegistry?: ComponentRegistry;
}> = ({ scene, componentRegistry }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const [skyTop, skyBottom] = scene.skyColors || ["#7DD3FC", "#E0F2FE"];
  const groundColor = scene.groundColor || COLORS.cuttingMat;
  const cloudDrift = (frame * 0.35) % 120;
  const showSparkles = scene.sparkles !== false;

  return (
    <CameraRig
      fromScale={scene.camera?.fromScale ?? 1}
      toScale={scene.camera?.toScale ?? 1.04}
      fromX={scene.camera?.fromX ?? 0}
      toX={scene.camera?.toX ?? 0}
      fromY={scene.camera?.fromY ?? 0}
      toY={scene.camera?.toY ?? 0}
    >
      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, ${skyTop} 0%, ${skyBottom} 68%, ${COLORS.cream} 100%)`,
          fontFamily: "system-ui, -apple-system, Segoe UI, sans-serif",
        }}
      >
        {/* Soft vector clouds */}
        <svg
          width="210"
          height="92"
          viewBox="0 0 210 92"
          style={{
            position: "absolute",
            top: "5.5%",
            left: `${6 + cloudDrift * 0.1}%`,
            opacity: 0.78,
            filter: "drop-shadow(0 6px 10px rgba(15,23,42,0.08))",
            zIndex: 2,
          }}
        >
          <path
            d="M 38 78 L 172 78 C 190 78 202 66 202 50 C 202 35 190 24 174 25 C 168 10 152 2 134 4 C 122 -2 98 0 88 14 C 72 10 54 18 48 32 C 30 32 16 44 16 58 C 16 70 25 78 38 78 Z"
            fill="#FFFFFF"
          />
        </svg>
        <svg
          width="170"
          height="76"
          viewBox="0 0 210 92"
          style={{
            position: "absolute",
            top: "14.5%",
            right: `${7 + cloudDrift * 0.08}%`,
            opacity: 0.72,
            filter: "drop-shadow(0 6px 10px rgba(15,23,42,0.08))",
            zIndex: 2,
          }}
        >
          <path
            d="M 38 78 L 172 78 C 190 78 202 66 202 50 C 202 35 190 24 174 25 C 168 10 152 2 134 4 C 122 -2 98 0 88 14 C 72 10 54 18 48 32 C 30 32 16 44 16 58 C 16 70 25 78 38 78 Z"
            fill="#FFFFFF"
          />
        </svg>

        {/* Depth backdrop silhouettes along the pop-up horizon */}
        <StageBackdrop preset={scene.backdrop || "office"} horizonPercent={67} />

        {/* Subtle ambient diorama sparkles */}
        {showSparkles
          ? SPARKLES.map((sp, idx) => {
              const pulse = 0.45 + 0.55 * Math.sin(frame * 0.14 + sp.phase);
              return (
                <div
                  key={idx}
                  style={{
                    position: "absolute",
                    left: sp.x,
                    top: sp.y,
                    width: sp.size,
                    height: sp.size,
                    borderRadius: 999,
                    backgroundColor: "#FFFFFF",
                    opacity: pulse * 0.7,
                    transform: `scale(${0.7 + pulse * 0.4})`,
                    boxShadow: "0 0 12px rgba(255,255,255,0.9)",
                    zIndex: 6,
                    pointerEvents: "none",
                  }}
                />
              );
            })
          : null}

        {/* Full-bleed 2.5D cutting-mat / pop-up stage floor */}
        <div
          style={{
            position: "absolute",
            left: "-18%",
            right: "-18%",
            top: "66%",
            bottom: "-8%",
            backgroundColor: groundColor,
            backgroundImage:
              "linear-gradient(rgba(255,255,255,0.2) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,0.2) 2px, transparent 2px)",
            backgroundSize: "56px 56px",
            borderTop: `10px solid ${COLORS.paper}`,
            transform: "perspective(850px) rotateX(34deg)",
            transformOrigin: "top center",
            boxShadow: "inset 0 22px 46px rgba(0,0,0,0.24)",
            zIndex: 10,
          }}
        />

        {/* Optional top scene headline banner */}
        {scene.headline ? (
          <div
            style={{
              position: "absolute",
              top: isVertical
                ? SAFE_AREA.vertical.topPx
                : SAFE_AREA.landscape.topPx,
              left: 64,
              right: 64,
              display: "flex",
              justifyContent: "center",
              zIndex: 40,
            }}
          >
            <SpringPop delayFrames={4} mode="pop">
              <div
                style={{
                  backgroundColor: COLORS.paper,
                  border: `4px solid ${COLORS.borderDark}`,
                  borderRadius: 20,
                  padding: "14px 28px",
                  boxShadow: "0 8px 0 rgba(15,23,42,0.18)",
                  textAlign: "center",
                }}
              >
                <div style={{ fontWeight: 900, fontSize: 38, color: COLORS.ink }}>
                  {scene.headline}
                </div>
                {scene.subheadline ? (
                  <div
                    style={{
                      fontWeight: 600,
                      fontSize: 22,
                      color: COLORS.mutedText,
                      marginTop: 4,
                    }}
                  >
                    {scene.subheadline}
                  </div>
                ) : null}
              </div>
            </SpringPop>
          </div>
        ) : null}

        {/* Standing paper-cutout layers */}
        {(scene.layers || []).map((layer) => (
          <div
            key={layer.id}
            style={{
              position: "absolute",
              left: `${layer.xPercent}%`,
              top: `${layer.yPercent}%`,
              transform: "translate(-50%, -100%)",
              zIndex: layer.zIndex ?? 20,
            }}
          >
            <PaperCutout
              src={layer.src}
              customContent={
                layer.componentKey && componentRegistry
                  ? componentRegistry[layer.componentKey]
                  : undefined
              }
              label={layer.label}
              widthPx={layer.widthPx}
              delayFrames={layer.delayFrames ?? 6}
              idleBob={layer.idleBob}
              stickerRim={layer.stickerRim ?? true}
              groundShadow={layer.groundShadow ?? layer.yPercent >= 66}
              entranceMode={layer.entranceMode ?? "paper-stand"}
            />
          </div>
        ))}

        {/* Floating notifications / callout cards */}
        {(scene.toasts || []).map((toast, idx) => (
          <ToastNotification key={toast.id} item={toast} slotIndex={idx} />
        ))}
      </AbsoluteFill>
    </CameraRig>
  );
};
