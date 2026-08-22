import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        ground: "var(--color-ground)",
        surface: "var(--color-surface)",
        "surface-2": "var(--color-surface-2)",
        border: "var(--color-border)",
        mist: "var(--color-mist)",
        text: "var(--color-text)",
        bright: "var(--color-bright)",
        live: "var(--color-live)",
        critical: "var(--color-critical)",
        high: "var(--color-high)",
        medium: "var(--color-medium)",
        low: "var(--color-low)",
        tightened: "var(--color-tightened)",
        relaxed: "var(--color-relaxed)",
        new: "var(--color-new)",
        clarified: "var(--color-clarified)",
      },
      fontFamily: {
        display: ["var(--font-display)"],
        body: ["var(--font-body)"],
        mono: ["var(--font-mono)"],
      },
      borderRadius: {
        sm: "var(--radius-sm)",
        md: "var(--radius-md)",
        lg: "var(--radius-lg)",
      },
      keyframes: {
        ticker: {
          "0%": { transform: "translateX(0)" },
          "100%": { transform: "translateX(-50%)" },
        },
        "flash-in": {
          "0%": { backgroundColor: "color-mix(in srgb, var(--color-live) 30%, transparent)" },
          "100%": { backgroundColor: "transparent" },
        },
      },
      animation: {
        ticker: "ticker 150s linear infinite",
        "flash-in": "flash-in 1.5s ease-out",
      },
    },
  },
  plugins: [],
};

export default config;
