export const COLORS = {
  ink: "#0F172A",
  paper: "#FFFDF7",
  cream: "#F8F3E6",
  cuttingMat: "#15803D",
  highlightYellow: "#FACC15",
  accentBlue: "#2563EB",
  accentCoral: "#E11D48",
  mutedText: "#475569",
  borderDark: "#1E293B",
};

export const SPRING_PRESETS = {
  snappyPop: { damping: 12, stiffness: 185, mass: 0.8 },
  paperStand: { damping: 15, stiffness: 115, mass: 1.0 },
  gentleFloat: { damping: 18, stiffness: 90, mass: 1.1 },
} as const;

export const SAFE_AREA = {
  vertical: {
    topPx: 190,
    bottomPx: 260,
    sidePx: 72,
    rightUiMarginPx: 110,
  },
  landscape: {
    topPx: 72,
    bottomPx: 110,
    sidePx: 96,
    rightUiMarginPx: 96,
  },
} as const;
