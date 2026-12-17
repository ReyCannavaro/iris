import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { CameraRig } from "../core/CameraRig";
import { SpringPop } from "../core/SpringPop";
import { COLORS } from "../core/theme";
import { IrisSceneConfig } from "../types";

export const ShowcaseScene: React.FC<{ scene: IrisSceneConfig }> = ({ scene }) => {
  const accent = scene.accentColor || COLORS.accentBlue;
  const bullets = scene.bullets || [];

  return (
    <CameraRig
      fromScale={scene.camera?.fromScale ?? 1}
      toScale={scene.camera?.toScale ?? 1.03}
    >
      <AbsoluteFill
        style={{
          background: "linear-gradient(160deg, #0F172A 0%, #1E293B 100%)",
          padding: "180px 64px 260px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 32,
          fontFamily: "system-ui, -apple-system, Segoe UI, sans-serif",
        }}
      >
        {scene.headline ? (
          <SpringPop delayFrames={2} mode="slide-up">
            <h2
              style={{
                margin: 0,
                fontSize: 52,
                fontWeight: 900,
                color: "#FFFFFF",
                textAlign: "center",
              }}
            >
              {scene.headline}
            </h2>
          </SpringPop>
        ) : null}

        <SpringPop delayFrames={8} mode="pop">
          <div
            style={{
              width: 880,
              maxWidth: "100%",
              borderRadius: 28,
              border: "2px solid rgba(255,255,255,0.22)",
              backgroundColor: "#0B1120",
              padding: 16,
              boxShadow: "0 30px 70px rgba(0,0,0,0.48)",
              transform: "perspective(1100px) rotateX(4deg)",
            }}
          >
            {scene.showcaseImageSrc ? (
              <Img
                src={staticFile(scene.showcaseImageSrc)}
                style={{ width: "100%", borderRadius: 18, display: "block" }}
              />
            ) : (
              <div
                style={{
                  height: 480,
                  borderRadius: 18,
                  background: `linear-gradient(135deg, ${accent}33, #1E293B)`,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  color: "#E2E8F0",
                  fontWeight: 700,
                  fontSize: 30,
                }}
              >
                {scene.subheadline || "UI / Product Frame"}
              </div>
            )}
          </div>
        </SpringPop>

        {bullets.length > 0 ? (
          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              justifyContent: "center",
              gap: 14,
            }}
          >
            {bullets.map((pill, idx) => (
              <SpringPop key={`${pill}-${idx}`} delayFrames={14 + idx * 5} mode="pop">
                <div
                  style={{
                    backgroundColor: "rgba(255,255,255,0.1)",
                    border: "1.5px solid rgba(255,255,255,0.24)",
                    borderRadius: 999,
                    padding: "12px 22px",
                    color: COLORS.paper,
                    fontSize: 24,
                    fontWeight: 700,
                  }}
                >
                  {pill}
                </div>
              </SpringPop>
            ))}
          </div>
        ) : null}
      </AbsoluteFill>
    </CameraRig>
  );
};
