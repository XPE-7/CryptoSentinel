import EventRow from "./EventRow";
import type { CalendarEvent } from "@/lib/types";

function isSameDay(a: Date, b: Date): boolean {
  return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();
}

export default function DayGroup({ date, events }: { date: Date; events: CalendarEvent[] }) {
  const today = new Date();
  const isToday = isSameDay(date, today);
  const weekday = date.toLocaleDateString("en-US", { weekday: "long" });
  const dateStr = date.toLocaleDateString("en-US", { month: "short", day: "numeric" });

  return (
    <div className="overflow-hidden rounded-lg border border-border">
      <div
        className={`flex items-center gap-2 px-4 py-2 text-xs font-semibold uppercase tracking-wide ${
          isToday ? "bg-live/15 text-live" : "bg-surface-2 text-mist"
        }`}
      >
        {weekday} · {dateStr}
        {isToday && <span className="rounded-full bg-live/20 px-1.5 py-0.5 text-[10px] text-live">Today</span>}
      </div>
      <div className="divide-y divide-border bg-surface">
        {events.length === 0 ? (
          <p className="px-4 py-4 text-xs text-mist">No events this day.</p>
        ) : (
          events.map((event) => <EventRow key={event.id} event={event} isToday={isToday} />)
        )}
      </div>
    </div>
  );
}
