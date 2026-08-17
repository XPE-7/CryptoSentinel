import type { SourceStatus } from "@/lib/types";

const COLORS: Record<SourceStatus, string> = {
  live: "var(--color-low)",
  warning: "var(--color-medium)",
  error: "var(--color-critical)",
};

export default function LiveDot({ status = "live" }: { status?: SourceStatus }) {
  const color = COLORS[status];

  return (
    <span className="relative inline-flex h-2.5 w-2.5">
      {status === "live" && (
        <span
          className="absolute inline-flex h-full w-full animate-ping rounded-full opacity-60"
          style={{ backgroundColor: color }}
        />
      )}
      <span className="relative inline-flex h-2.5 w-2.5 rounded-full" style={{ backgroundColor: color }} />
    </span>
  );
}
