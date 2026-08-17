import Link from "next/link";
import type { CalendarEvent } from "@/lib/types";
import { daysUntil, formatDate } from "@/lib/utils";

const IMPACT_DOT: Record<string, string> = {
  critical: "bg-critical",
  high: "bg-high",
  medium: "bg-medium",
  low: "bg-low",
};

export default function EventsPreview({ events }: { events: CalendarEvent[] }) {
  if (events.length === 0) {
    return <p className="text-sm text-mist">No upcoming events on the calendar yet.</p>;
  }

  return (
    <div className="grid gap-4 sm:grid-cols-3">
      {events.map((event) => {
        const days = daysUntil(event.event_date);
        return (
          <div key={event.id} className="rounded-lg border border-border bg-surface p-4">
            <div className="flex items-center gap-2 text-xs text-mist">
              <span className={`h-2 w-2 rounded-full ${IMPACT_DOT[event.impact_level]}`} />
              {formatDate(event.event_date)}
            </div>
            <p className="mt-2 text-sm font-medium text-bright">{event.title}</p>
            <p className="mt-1 font-mono text-xs text-live">
              {days > 0 ? `${days} days away` : days === 0 ? "Today" : "Passed"}
            </p>
          </div>
        );
      })}
      <Link
        href="/calendar"
        className="sm:col-span-3 text-sm text-live hover:text-bright transition-colors"
      >
        See full calendar →
      </Link>
    </div>
  );
}
