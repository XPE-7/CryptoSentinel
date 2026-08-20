import Link from "next/link";
import JurisdictionBadge from "@/components/ui/JurisdictionBadge";
import type { CalendarEvent } from "@/lib/types";
import { daysUntil, formatDate, localDateKey, mondayOf, parseDateKey } from "@/lib/utils";

const IMPACT_COLOR: Record<string, string> = {
  critical: "text-critical",
  high: "text-high",
  medium: "text-medium",
  low: "text-low",
};

// Always visible regardless of which week/month is currently being
// browsed — otherwise a high-impact event three weeks out (an FOMC
// decision, a CPI print) is invisible unless you happen to click
// "Next week" the right number of times to stumble onto it.
export default function UpNext({ events }: { events: CalendarEvent[] }) {
  const today = localDateKey(new Date());
  const upcoming = events
    .filter((e) => e.event_date >= today && (e.impact_level === "critical" || e.impact_level === "high"))
    .sort((a, b) => a.event_date.localeCompare(b.event_date))
    .slice(0, 5);

  if (upcoming.length === 0) return null;

  return (
    <div className="rounded-lg border border-border bg-surface p-4">
      <p className="mb-3 text-xs font-semibold uppercase tracking-wide text-mist">
        Up next — high &amp; critical impact
      </p>
      <div className="flex flex-wrap gap-3">
        {upcoming.map((e) => (
          <Link
            key={e.id}
            href={`/calendar?view=week&week=${localDateKey(mondayOf(parseDateKey(e.event_date)))}`}
            className="flex min-w-[180px] flex-1 flex-col gap-1 rounded-md border border-border bg-surface-2 p-3 transition-colors hover:border-live/40"
          >
            <div className="flex items-center justify-between">
              <span className="font-mono text-xs text-mist">{formatDate(e.event_date)}</span>
              <span className={`text-xs font-medium ${IMPACT_COLOR[e.impact_level]}`}>{daysUntil(e.event_date)}d</span>
            </div>
            <span className="text-sm text-bright">{e.title}</span>
            {e.jurisdiction && <JurisdictionBadge code={e.jurisdiction} size="sm" />}
          </Link>
        ))}
      </div>
    </div>
  );
}
