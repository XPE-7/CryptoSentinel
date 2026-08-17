import Link from "next/link";
import { jurisdictionInfo } from "@/lib/tokens";

const ALL_JURISDICTIONS = Object.keys(jurisdictionInfo);

// Activity color is a rough "how much has happened here this month"
// signal, not a risk rating — a quiet jurisdiction isn't a bad one.
function activityColor(count: number): string {
  if (count === 0) return "border-border text-mist";
  if (count <= 2) return "border-low/40 text-low";
  if (count <= 5) return "border-medium/40 text-medium";
  return "border-critical/40 text-critical";
}

export default function JurisdictionGrid({ counts }: { counts: Record<string, number> }) {
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 md:grid-cols-6">
      {ALL_JURISDICTIONS.map((code) => {
        const count = counts[code] ?? 0;
        const info = jurisdictionInfo[code];
        return (
          <Link
            key={code}
            href={`/feed?jurisdiction=${code}`}
            className={`flex flex-col items-center gap-1.5 rounded-lg border bg-surface px-3 py-4 text-center transition-colors hover:bg-surface-2 ${activityColor(count)}`}
          >
            <span className="text-2xl leading-none">{info.flag}</span>
            <span className="text-xs font-medium text-text">{info.name}</span>
            <span className="font-mono text-xs">{count} this month</span>
          </Link>
        );
      })}
    </div>
  );
}
