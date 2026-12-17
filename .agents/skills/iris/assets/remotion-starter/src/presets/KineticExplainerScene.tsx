import React from "react";
import { AbsoluteFill } from "remotion";
import { CameraRig } from "../core/CameraRig";
import { SpringPop } from "../core/SpringPop";
import { COLORS } from "../core/theme";
import { IrisSceneConfig } from "../types";

export const KineticExplainerScene: React.FC<{ scene: IrisSceneConfig }> = ({
  scene,
}) => {
  const accent = scene.accentColor || COLORS.accentBlue;
  const badges = scene.badges || [];
  const bullets = scene.bullets || [];

  return (
    <CameraRig
      fromScale={scene.camera?.fromScale ?? 1}
      toScale={scene.camera?.toScale ?? 1.03}
    >
      <AbsoluteFill
        style={{
          backgroundColor: COLORS.cream,
          backgroundImage:
            "radial-gradient(rgba(15,23,42,0.08) 1.5px, transparent 1.5px)",
          backgroundSize: "28px 28px",
          padding: "190px 72px 260px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          gap: 32,
          fontFamily: "system-ui, -apple-system, Segoe UI, sans-serif",
        }}
      >
        {scene.headline ? (
          <SpringPop delayFrames={2} mode="slide-up">
            <h1
              style={{
                margin: 0,
                fontSize: 64,
                lineHeight: 1.12,
                fontWeight: 900,
                color: COLORS.ink,
              }}
            >
              {scene.headline}
            </h1>
          </SpringPop>
        ) : null}

        {scene.subheadline ? (
          <SpringPop delayFrames={8} mode="slide-up">
            <p
              style={{
                margin: 0,
                fontSize: 32,
                lineHeight: 1.4,
                fontWeight: 600,
                color: COLORS.mutedText,
              }}
            >
              {scene.subheadline}
            </p>
          </SpringPop>
        ) : null}

        {badges.length > 0 ? (
          <div style={{ display: "flex", gap: 20, flexWrap: "wrap" }}>
            {badges.map((badge, idx) => (
              <SpringPop
                key={`${badge.label}-${idx}`}
                delayFrames={badge.delayFrames ?? 10 + idx * 6}
                mode="pop"
              >
                <div
                  style={{
                    backgroundColor: COLORS.paper,
                    border: `4px solid ${COLORS.borderDark}`,
                    borderRadius: 22,
                    padding: "20px 28px",
                    boxShadow: "0 8px 0 rgba(15,23,42,0.16)",
                  }}
                >
                  <div
                    style={{
                      fontSize: 48,
                      fontWeight: 900,
                      color: badge.accentColor || accent,
                    }}
                  >
                    {badge.value}
                  </div>
                  <div
                    style={{
                      fontSize: 22,
                      fontWeight: 700,
                      color: COLORS.ink,
                      marginTop: 4,
                    }}
                  >
                    {badge.label}
                  </div>
                </div>
              </SpringPop>
            ))}
          </div>
        ) : null}

        {bullets.length > 0 ? (
          <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            {bullets.map((line, idx) => (
              <SpringPop
                key={`${line}-${idx}`}
                delayFrames={14 + idx * 7}
                mode="slide-up"
              >
                <div
                  style={{
                    backgroundColor: COLORS.paper,
                    border: `3px solid ${COLORS.borderDark}`,
                    borderRadius: 16,
                    padding: "18px 24px",
                    fontSize: 28,
                    fontWeight: 700,
                    color: COLORS.ink,
                  }}
                >
                  {line}
                </div>
              </SpringPop>
            ))}
          </div>
        ) : null}
      </AbsoluteFill>
    </CameraRig>
  );
};
