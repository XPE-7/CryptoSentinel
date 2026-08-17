import type { ChangeType } from "@/lib/types";

const STYLES: Record<ChangeType, { color: string; label: string }> = {
  tightened: { color: "var(--color-tightened)", label: "Stricter rules" },
  new_requirement: { color: "var(--color-new)", label: "New rule added" },
  relaxed: { color: "var(--color-relaxed)", label: "Rules eased" },
  removed: { color: "var(--color-relaxed)", label: "Rule removed" },
  clarified: { color: "var(--color-clarified)", label: "Rules clarified" },
  new_definition: { color: "var(--color-clarified)", label: "Term redefined" },
};

export default function ChangeTypePill({ type }: { type: ChangeType }) {
  const { color, label } = STYLES[type];

  return (
    <span
      className="inline-flex items-center rounded-md border px-2.5 py-1 text-xs font-medium"
      style={{ borderColor: `color-mix(in srgb, ${color} 40%, transparent)`, color }}
    >
      {label}
    </span>
  );
}
