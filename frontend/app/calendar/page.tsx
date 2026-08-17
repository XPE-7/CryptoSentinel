import Link from "next/link";
import { api } from "@/lib/api";
import CalendarFilters from "@/components/calendar/CalendarFilters";
import WeekNav from "@/components/calendar/WeekNav";
import DayGroup from "@/components/calendar/DayGroup";
import MonthGrid from "@/components/calendar/MonthGrid";

function mondayOf(date: Date): Date {
  const d = new Date(date);
  const day = d.getDay(); // 0 = Sunday
  const diff = day === 0 ? -6 : 1 - day;
  d.setDate(d.getDate() + diff);
  d.setHours(0, 0, 0, 0);
  return d;
}

function toIso(date: Date): string {
  return date.toISOString().slice(0, 10);
}

export default async function CalendarPage({
  searchParams,
}: {
  searchParams: { jurisdiction?: string; impact?: string; type?: string; week?: string; view?: string };
}) {
  // Regulatory deadlines land a few times a month, not daily like forex
  // data — a single week is usually empty, so month is the more useful
  // default. Week view (the ForexFactory-style day-by-day drill-down)
  // is still fully available via the toggle.
  const view = searchParams.view === "week" ? "week" : "month";
  const weekStart = mondayOf(searchParams.week ? new Date(searchParams.week) : new Date());
  const weekEnd = new Date(weekStart);
  weekEnd.setDate(weekEnd.getDate() + 6);

  const events = await api.calendar({
    jurisdiction: searchParams.jurisdiction,
    impact: searchParams.impact,
    type: searchParams.type,
    ...(view === "week" ? { date_from: toIso(weekStart), date_to: toIso(weekEnd) } : {}),
  });

  const days = Array.from({ length: 7 }, (_, i) => {
    const d = new Date(weekStart);
    d.setDate(d.getDate() + i);
    return d;
  });

  return (
    <main className="mx-auto max-w-4xl px-6 py-10">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl font-bold text-bright">Calendar</h1>
          <p className="mt-2 text-mist">
            What&apos;s coming — regulatory deadlines, token events, and governance votes across every
            jurisdiction we track.
          </p>
        </div>
        <div className="flex gap-1 rounded-md border border-border p-0.5">
          {(["week", "month"] as const).map((v) => {
            const params = new URLSearchParams();
            for (const [key, value] of Object.entries(searchParams)) {
              if (value) params.set(key, value);
            }
            params.set("view", v);
            return (
              <Link
                key={v}
                href={`/calendar?${params.toString()}`}
                className={`rounded px-3 py-1 text-xs capitalize transition-colors ${
                  view === v ? "bg-live/10 text-live" : "text-mist hover:text-text"
                }`}
              >
                {v}
              </Link>
            );
          })}
        </div>
      </div>

      <div className="mt-8 flex flex-col gap-4">
        <CalendarFilters />

        {view === "week" ? (
          <>
            <WeekNav weekStart={weekStart} />
            <div className="flex flex-col gap-4">
              {days.map((day) => {
                const dayEvents = events.filter((e) => {
                  const eventDate = new Date(e.event_date + "T00:00:00");
                  return (
                    eventDate.getFullYear() === day.getFullYear() &&
                    eventDate.getMonth() === day.getMonth() &&
                    eventDate.getDate() === day.getDate()
                  );
                });
                return <DayGroup key={day.toISOString()} date={day} events={dayEvents} />;
              })}
            </div>
          </>
        ) : (
          <MonthGrid events={events} />
        )}
      </div>
    </main>
  );
}
