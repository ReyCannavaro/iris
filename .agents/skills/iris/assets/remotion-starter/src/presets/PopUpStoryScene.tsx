import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { CameraRig } from "../core/CameraRig";
import { PaperCutout } from "../core/PaperCutout";
import { SpringPop } from "../core/SpringPop";
import { ToastNotification } from "../core/ToastNotification";
import { COLORS } from "../core/theme";
import { IrisSceneConfig } from "../types";

export const PopUpStoryScene: React.FC<{ scene: IrisSceneConfig }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const [skyTop, skyBottom] = scene.skyColors || ["#7DD3FC", "#E0F2FE"];
  const groundColor = scene.groundColor || COLORS.cuttingMat;
  const cloudDrift = (frame * 0.45) % 120;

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
        {/* Soft paper clouds */}
        <div
          style={{
            position: "absolute",
            top: "12%",
            left: `${10 + cloudDrift * 0.15}%`,
            width: 190,
            height: 64,
            borderRadius: 999,
            backgroundColor: "rgba(255,255,255,0.92)",
            border: `4px solid ${COLORS.borderDark}`,
            boxShadow: "0 8px 0 rgba(15,23,42,0.1)",
          }}
        />
        <div
          style={{
            position: "absolute",
            top: "18%",
            right: `${12 + cloudDrift * 0.1}%`,
            width: 150,
            height: 52,
            borderRadius: 999,
            backgroundColor: "rgba(255,255,255,0.88)",
            border: `4px solid ${COLORS.borderDark}`,
            boxShadow: "0 8px 0 rgba(15,23,42,0.1)",
          }}
        />

        {/* Perspective 2.5D cutting-mat / pop-up book base plane */}
        <div
          style={{
            position: "absolute",
            left: "-12%",
            right: "-12%",
            bottom: "-8%",
            height: "36%",
            backgroundColor: groundColor,
            backgroundImage:
              "linear-gradient(rgba(255,255,255,0.18) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,0.18) 2px, transparent 2px)",
            backgroundSize: "52px 52px",
            borderTop: `8px solid ${COLORS.paper}`,
            transform: "perspective(750px) rotateX(48deg)",
            transformOrigin: "bottom center",
            boxShadow: "inset 0 18px 40px rgba(0,0,0,0.22)",
          }}
        />

        {/* Optional top scene headline banner */}
        {scene.headline ? (
          <div
            style={{
              position: "absolute",
              top: 165,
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
              label={layer.label}
              widthPx={layer.widthPx}
              delayFrames={layer.delayFrames ?? 6}
              idleBob={layer.idleBob}
              stickerRim={layer.stickerRim ?? true}
            />
          </div>
        ))}

        {/* Floating notifications / callout cards */}
        {(scene.toasts || []).map((toast) => (
          <ToastNotification key={toast.id} item={toast} />
        ))}
      </AbsoluteFill>
    </CameraRig>
  );
};
