// Mirrors the CSS custom properties in app/globals.css.
// Use these when a value is needed in JS/TS (e.g. Framer Motion, Recharts)
// rather than in a className. Keep the two files in sync by hand — there
// aren't enough tokens here to justify generating one from the other.

export const colors = {
  ground: "#080C14",
  surface: "#0F1623",
  surface2: "#161E2E",
  border: "#1E2D42",
  mist: "#8899AA",
  text: "#D4E0EE",
  bright: "#F0F6FF",

  live: "#3B9EFF",
  critical: "#EF4444",
  high: "#F97316",
  medium: "#EAB308",
  low: "#22C55E",

  tightened: "#EF4444",
  relaxed: "#22C55E",
  new: "#3B9EFF",
  clarified: "#8B5CF6",
} as const;

export const jurisdictionColors: Record<string, string> = {
  IN: "#FF9933",
  US: "#3B9EFF",
  EU: "#4A6FFF",
  UAE: "#22C55E",
  SG: "#EF4444",
  HK: "#EF4444",
  UK: "#C41E3A",
  JP: "#BC002D",
  CH: "#E05252",
  KR: "#CD2E3A",
  AU: "#00843D",
};

export const jurisdictionInfo: Record<string, { flag: string; name: string }> = {
  IN: { flag: "🇮🇳", name: "India" },
  US: { flag: "🇺🇸", name: "United States" },
  EU: { flag: "🇪🇺", name: "European Union" },
  UAE: { flag: "🇦🇪", name: "UAE" },
  SG: { flag: "🇸🇬", name: "Singapore" },
  HK: { flag: "🇭🇰", name: "Hong Kong" },
  UK: { flag: "🇬🇧", name: "United Kingdom" },
  JP: { flag: "🇯🇵", name: "Japan" },
  CH: { flag: "🇨🇭", name: "Switzerland" },
  KR: { flag: "🇰🇷", name: "South Korea" },
  AU: { flag: "🇦🇺", name: "Australia" },
};

export const spacing = {
  1: "4px",
  2: "8px",
  3: "12px",
  4: "16px",
  6: "24px",
  8: "32px",
  12: "48px",
  16: "64px",
} as const;
