import Link from "next/link";
import type { CalendarEvent } from "@/lib/types";
import { localDateKey, mondayOf, parseDateKey } from "@/lib/utils";

const IMPACT_COLOR: Record<string, string> = {
  critical: "border-l-critical text-critical",
  high: "border-l-high text-high",
  medium: "border-l-medium text-medium",
  low: "border-l-low text-low",
};

export default function MonthGrid({ events, monthStart }: { events: CalendarEvent[]; monthStart: Date }) {
  const now = new Date();
  const year = monthStart.getFullYear();
  const month = monthStart.getMonth();
  const isCurrentMonth = now.getFullYear() === year && now.getMonth() === month;

  const firstDay = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const todayDate = isCurrentMonth ? now.getDate() : -1;

  const eventsByDay = new Map<number, CalendarEvent[]>();
  for (const event of events) {
    const d = parseDateKey(event.event_date);
    if (d.getFullYear() === year && d.getMonth() === month) {
      const day = d.getDate();
      eventsByDay.set(day, [...(eventsByDay.get(day) ?? []), event]);
    }
  }

  const cells: (number | null)[] = [
    ...Array(firstDay).fill(null),
    ...Array.from({ length: daysInMonth }, (_, i) => i + 1),
  ];

  return (
    <div>
      <p className="mb-2 text-xs text-mist">Click any day to see its events in full.</p>
      <div className="grid grid-cols-7 gap-2 text-center text-xs text-mist">
        {["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map((d) => (
          <div key={d}>{d}</div>
        ))}
      </div>
      <div className="mt-2 grid grid-cols-7 gap-2">
        {cells.map((day, i) => {
          const dayEvents = day ? eventsByDay.get(day) ?? [] : [];
          const dayDate = day ? new Date(year, month, day) : null;
          const isToday = day === todayDate;

          const content = (
            <>
              {day && <span className={isToday ? "text-live" : "text-mist"}>{day}</span>}
              <div className="mt-1 flex flex-col gap-0.5">
                {dayEvents.slice(0, 3).map((e) => (
                  <span
                    key={e.id}
                    className={`truncate border-l-2 pl-1 text-left text-[10px] leading-tight ${IMPACT_COLOR[e.impact_level]}`}
                  >
                    {e.title}
                  </span>
                ))}
                {dayEvents.length > 3 && (
                  <span className="pl-1 text-left text-[10px] text-mist">+{dayEvents.length - 3} more</span>
                )}
              </div>
            </>
          );

          const cellClasses = `flex min-h-[92px] flex-col gap-1 rounded-md border p-1.5 text-xs ${
            isToday ? "border-live/60 bg-live/5" : "border-border bg-surface"
          } ${day === null ? "border-transparent bg-transparent" : ""}`;

          if (!dayDate) {
            return (
              <div key={i} className={cellClasses}>
                {content}
              </div>
            );
          }

          return (
            <Link
              key={i}
              href={`/calendar?view=week&week=${localDateKey(mondayOf(dayDate))}`}
              className={`${cellClasses} transition-colors hover:border-live/40 hover:bg-surface-2`}
            >
              {content}
            </Link>
          );
        })}
      </div>
    </div>
  );
}
