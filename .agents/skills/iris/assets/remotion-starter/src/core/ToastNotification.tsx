import React from "react";
import { SpringPop } from "./SpringPop";
import { ToastItem } from "../types";
import { COLORS } from "./theme";

const TONE_MAP: Record<NonNullable<ToastItem["tone"]>, { bg: string; badge: string }> = {
  neutral: { bg: COLORS.paper, badge: "#64748B" },
  accent: { bg: "#EFF6FF", badge: COLORS.accentBlue },
  success: { bg: "#ECFDF5", badge: "#16A34A" },
  warning: { bg: "#FFF1F2", badge: COLORS.accentCoral },
};

export const ToastNotification: React.FC<{ item: ToastItem }> = ({ item }) => {
  const palette = TONE_MAP[item.tone || "neutral"];
  return (
    <div
      style={{
        position: "absolute",
        left: `${item.xPercent ?? 50}%`,
        top: `${item.yPercent ?? 28}%`,
        transform: "translate(-50%, -50%)",
        zIndex: 35,
      }}
    >
      <SpringPop delayFrames={item.delayFrames} mode="pop">
        <div
          style={{
            minWidth: 340,
            maxWidth: 540,
            padding: "16px 22px",
            backgroundColor: palette.bg,
            border: `4px solid ${COLORS.borderDark}`,
            borderRadius: 18,
            boxShadow: "0 10px 24px rgba(15, 23, 42, 0.22)",
            display: "flex",
            alignItems: "center",
            gap: 14,
            fontFamily: "system-ui, -apple-system, Segoe UI, sans-serif",
          }}
        >
          <div
            style={{
              width: 16,
              height: 16,
              borderRadius: 999,
              backgroundColor: palette.badge,
              flexShrink: 0,
            }}
          />
          <div>
            <div style={{ fontWeight: 800, fontSize: 26, color: COLORS.ink }}>
              {item.title}
            </div>
            {item.subtitle ? (
              <div
                style={{
                  fontWeight: 600,
                  fontSize: 20,
                  color: COLORS.mutedText,
                  marginTop: 4,
                }}
              >
                {item.subtitle}
              </div>
            ) : null}
          </div>
        </div>
      </SpringPop>
    </div>
  );
};
