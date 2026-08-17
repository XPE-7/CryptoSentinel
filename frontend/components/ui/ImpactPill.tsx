import type { ImpactLevel } from "@/lib/types";

const STYLES: Record<ImpactLevel, { color: string; label: string }> = {
  critical: { color: "var(--color-critical)", label: "Act now" },
  high: { color: "var(--color-high)", label: "Review soon" },
  medium: { color: "var(--color-medium)", label: "Worth knowing" },
  low: { color: "var(--color-low)", label: "Minor change" },
  not_applicable: { color: "var(--color-mist)", label: "Doesn't apply" },
};

export default function ImpactPill({ level }: { level: ImpactLevel }) {
  const { color, label } = STYLES[level];

  return (
    <span
      className="inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-medium"
      style={{ backgroundColor: `color-mix(in srgb, ${color} 15%, transparent)`, color }}
    >
      <span className="h-1.5 w-1.5 rounded-full" style={{ backgroundColor: color }} />
      {label}
    </span>
  );
}
