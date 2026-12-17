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

export const ToastNotification: React.FC<{
  item: ToastItem;
  slotIndex?: number;
}> = ({ item, slotIndex = 0 }) => {
  const palette = TONE_MAP[item.tone || "neutral"];
  const topPercent = item.yPercent ?? 26 + slotIndex * 10.5;
  return (
    <div
      style={{
        position: "absolute",
        left: `${item.xPercent ?? 50}%`,
        top: `${topPercent}%`,
        transform: "translate(-50%, -50%)",
        zIndex: 35 + slotIndex,
      }}
    >
      <SpringPop delayFrames={item.delayFrames} mode="pop">
        <div
          style={{
            minWidth: 380,
            maxWidth: 620,
            padding: "16px 24px",
            backgroundColor: palette.bg,
            border: `4px solid ${COLORS.borderDark}`,
            borderRadius: 18,
            boxShadow: "0 10px 24px rgba(15, 23, 42, 0.2)",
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
            <div style={{ fontWeight: 800, fontSize: 27, color: COLORS.ink }}>
              {item.title}
            </div>
            {item.subtitle ? (
              <div
                style={{
                  fontWeight: 600,
                  fontSize: 21,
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
