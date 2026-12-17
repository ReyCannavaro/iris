import React from "react";
import { BackdropPreset } from "../types";
import { COLORS } from "./theme";

interface StageBackdropProps {
  preset?: BackdropPreset;
  horizonPercent?: number;
}

export const StageBackdrop: React.FC<StageBackdropProps> = ({
  preset = "office",
  horizonPercent = 66,
}) => {
  if (preset === "minimal") {
    return (
      <svg
        viewBox="0 0 1080 320"
        preserveAspectRatio="none"
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: `${100 - horizonPercent}%`,
          width: "100%",
          height: 240,
          zIndex: 5,
          pointerEvents: "none",
        }}
      >
        <path
          d="M0 320 L0 190 Q240 105 520 175 T1080 155 L1080 320 Z"
          fill="rgba(255,253,247,0.55)"
        />
        <path
          d="M0 320 L0 235 Q320 170 660 225 T1080 205 L1080 320 Z"
          fill="#DCFCE7"
          stroke={COLORS.paper}
          strokeWidth="6"
        />
      </svg>
    );
  }

  if (preset === "room") {
    return (
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 0,
          bottom: `${100 - horizonPercent}%`,
          zIndex: 4,
          pointerEvents: "none",
          overflow: "hidden",
        }}
      >
        {/* Warm interior wall paneling with paper window */}
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(180deg, rgba(254,243,199,0.55) 0%, rgba(255,253,247,0.85) 100%)",
          }}
        />
        <div
          style={{
            position: "absolute",
            left: "50%",
            bottom: 90,
            transform: "translateX(-50%)",
            width: 390,
            height: 310,
            borderRadius: 18,
            border: `8px solid ${COLORS.borderDark}`,
            background: "linear-gradient(180deg, #1E293B 0%, #334155 100%)",
            boxShadow: "0 12px 0 rgba(15,23,42,0.12)",
            overflow: "hidden",
          }}
        >
          <div
            style={{
              position: "absolute",
              left: "50%",
              top: 0,
              bottom: 0,
              width: 8,
              backgroundColor: COLORS.borderDark,
              transform: "translateX(-50%)",
            }}
          />
          <div
            style={{
              position: "absolute",
              top: "50%",
              left: 0,
              right: 0,
              height: 8,
              backgroundColor: COLORS.borderDark,
              transform: "translateY(-50%)",
            }}
          />
        </div>
        {/* Baseboard trim along horizon */}
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            bottom: 0,
            height: 22,
            backgroundColor: "#E2E8F0",
            borderTop: `4px solid ${COLORS.borderDark}`,
          }}
        />
      </div>
    );
  }

  if (preset === "campus") {
    return (
      <svg
        viewBox="0 0 1080 420"
        preserveAspectRatio="none"
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: `${100 - horizonPercent}%`,
          width: "100%",
          height: 360,
          zIndex: 5,
          pointerEvents: "none",
        }}
      >
        <path
          d="M0 420 L0 265 Q270 175 560 245 T1080 225 L1080 420 Z"
          fill="#BBF7D0"
          opacity="0.7"
        />
        {/* Paper campus building silhouette */}
        <g transform="translate(315, 130)" opacity="0.88">
          <rect
            x="0"
            y="70"
            width="450"
            height="220"
            rx="10"
            fill={COLORS.paper}
            stroke={COLORS.borderDark}
            strokeWidth="6"
          />
          <polygon
            points="-20,75 225,5 470,75"
            fill="#FDBA74"
            stroke={COLORS.borderDark}
            strokeWidth="6"
          />
          <rect x="65" y="115" width="60" height="75" rx="6" fill="#BAE6FD" stroke={COLORS.borderDark} strokeWidth="4" />
          <rect x="195" y="115" width="60" height="75" rx="6" fill="#BAE6FD" stroke={COLORS.borderDark} strokeWidth="4" />
          <rect x="325" y="115" width="60" height="75" rx="6" fill="#BAE6FD" stroke={COLORS.borderDark} strokeWidth="4" />
        </g>
        {/* Framing paper bushes */}
        <circle cx="110" cy="365" r="78" fill="#4ADE80" stroke={COLORS.paper} strokeWidth="8" />
        <circle cx="205" cy="385" r="62" fill="#22C55E" stroke={COLORS.paper} strokeWidth="8" />
        <circle cx="965" cy="365" r="78" fill="#4ADE80" stroke={COLORS.paper} strokeWidth="8" />
        <circle cx="870" cy="385" r="62" fill="#22C55E" stroke={COLORS.paper} strokeWidth="8" />
      </svg>
    );
  }

  // Default "office": stylized layered cityscape + indoor cutout skyline
  return (
    <svg
      viewBox="0 0 1080 420"
      preserveAspectRatio="none"
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: `${100 - horizonPercent}%`,
        width: "100%",
        height: 360,
        zIndex: 5,
        pointerEvents: "none",
      }}
    >
      {/* Distant skyline layer */}
      <g fill="rgba(255,255,255,0.58)" stroke="rgba(148,163,184,0.45)" strokeWidth="4">
        <rect x="40" y="160" width="130" height="260" rx="10" />
        <rect x="190" y="110" width="160" height="310" rx="10" />
        <rect x="375" y="195" width="120" height="225" rx="10" />
        <rect x="570" y="135" width="145" height="285" rx="10" />
        <rect x="740" y="95" width="165" height="325" rx="10" />
        <rect x="925" y="175" width="125" height="245" rx="10" />
      </g>
      {/* Soft paper hills at horizon */}
      <path
        d="M0 420 L0 325 Q260 265 540 315 T1080 295 L1080 420 Z"
        fill="rgba(255,253,247,0.88)"
        stroke={COLORS.paper}
        strokeWidth="6"
      />
    </svg>
  );
};
