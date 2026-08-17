import { jurisdictionColors, jurisdictionInfo } from "@/lib/tokens";

// A simple single-series magnitude view — plain bars rather than a
// charting library, since a sidebar widget with one series per
// jurisdiction doesn't need much more than that.
export default function JurisdictionCountBar({ counts }: { counts: Record<string, number> }) {
  const rows = Object.entries(counts)
    .filter(([, count]) => count > 0)
    .sort(([, a], [, b]) => b - a)
    .slice(0, 8);

  const max = Math.max(...rows.map(([, count]) => count), 1);

  if (rows.length === 0) {
    return <p className="text-sm text-mist">No changes recorded yet this month.</p>;
  }

  return (
    <div className="flex flex-col gap-2.5">
      {rows.map(([code, count]) => {
        const color = jurisdictionColors[code] ?? "var(--color-live)";
        return (
          <div key={code} className="flex items-center gap-2 text-xs">
            <span className="w-10 shrink-0 text-mist">{jurisdictionInfo[code]?.flag} {code}</span>
            <div className="h-2 flex-1 overflow-hidden rounded-full bg-surface-2">
              <div
                className="h-full rounded-full"
                style={{ width: `${(count / max) * 100}%`, backgroundColor: color }}
                title={`${count} changes`}
              />
            </div>
            <span className="w-5 shrink-0 text-right font-mono text-mist">{count}</span>
          </div>
        );
      })}
    </div>
  );
}
