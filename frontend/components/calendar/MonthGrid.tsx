import type { CalendarEvent } from "@/lib/types";

const IMPACT_DOT: Record<string, string> = {
  critical: "bg-critical",
  high: "bg-high",
  medium: "bg-medium",
  low: "bg-low",
};

export default function MonthGrid({ events }: { events: CalendarEvent[] }) {
  const now = new Date();
  const year = now.getFullYear();
  const month = now.getMonth();

  const firstDay = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const todayDate = now.getDate();

  const eventsByDay = new Map<number, CalendarEvent[]>();
  for (const event of events) {
    const d = new Date(event.event_date);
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
      <div className="grid grid-cols-7 gap-2 text-center text-xs text-mist">
        {["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map((d) => (
          <div key={d}>{d}</div>
        ))}
      </div>
      <div className="mt-2 grid grid-cols-7 gap-2">
        {cells.map((day, i) => {
          const dayEvents = day ? eventsByDay.get(day) ?? [] : [];
          return (
            <div
              key={i}
              className={`flex min-h-[76px] flex-col gap-1 rounded-md border p-1.5 text-xs ${
                day === todayDate ? "border-live/60 bg-live/5" : "border-border bg-surface"
              } ${day === null ? "border-transparent bg-transparent" : ""}`}
            >
              {day && <span className="text-mist">{day}</span>}
              <div className="flex flex-wrap gap-1">
                {dayEvents.slice(0, 4).map((e) => (
                  <span
                    key={e.id}
                    title={e.title}
                    className={`h-1.5 w-1.5 rounded-full ${IMPACT_DOT[e.impact_level]}`}
                  />
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
