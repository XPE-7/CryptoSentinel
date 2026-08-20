import { Fragment } from "react";
import EventRow from "./EventRow";
import type { CalendarEvent } from "@/lib/types";
import { localDateKey } from "@/lib/utils";

function isSameDay(a: Date, b: Date): boolean {
  return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();
}

// One continuous table for the whole week, ForexFactory-style: a slim
// day-divider row, then every event for that day as a table row —
// not a separate bordered card per day. Density is the whole point.
export default function WeekTable({ days, eventsByDay }: { days: Date[]; eventsByDay: Map<string, CalendarEvent[]> }) {
  const today = new Date();

  return (
    <div className="overflow-hidden rounded-lg border border-border">
      <table className="w-full border-collapse">
        <thead>
          <tr className="border-b border-border bg-surface-2 text-left text-[11px] font-semibold uppercase tracking-wide text-mist">
            <th className="py-2 pl-4 pr-3 font-semibold">Time</th>
            <th className="py-2 pr-3 font-semibold">Jurisdiction</th>
            <th className="py-2 pr-3 font-semibold">Impact</th>
            <th className="py-2 pr-3 font-semibold">Event</th>
            <th className="hidden py-2 pr-4 text-right font-semibold sm:table-cell">Type</th>
          </tr>
        </thead>
        <tbody className="bg-surface">
          {days.map((day) => {
            const key = localDateKey(day);
            const dayEvents = eventsByDay.get(key) ?? [];
            const isToday = isSameDay(day, today);
            const weekday = day.toLocaleDateString("en-US", { weekday: "long" });
            const dateStr = day.toLocaleDateString("en-US", { month: "short", day: "numeric" });

            return (
              <Fragment key={key}>
                <tr className={isToday ? "bg-live/15" : "bg-surface-2/60"}>
                  <td colSpan={5} className="px-4 py-1.5 text-xs font-semibold uppercase tracking-wide">
                    <span className={isToday ? "text-live" : "text-mist"}>
                      {weekday} · {dateStr}
                    </span>
                    {isToday && (
                      <span className="ml-2 rounded-full bg-live/20 px-1.5 py-0.5 text-[10px] text-live">Today</span>
                    )}
                    {dayEvents.length === 0 && <span className="ml-3 text-mist/60">No events</span>}
                  </td>
                </tr>
                {dayEvents.map((event) => (
                  <EventRow key={event.id} event={event} isToday={isToday} />
                ))}
              </Fragment>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
