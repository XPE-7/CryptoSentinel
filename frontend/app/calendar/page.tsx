import Link from "next/link";
import { api } from "@/lib/api";
import CalendarFilters from "@/components/calendar/CalendarFilters";
import WeekNav from "@/components/calendar/WeekNav";
import WeekTable from "@/components/calendar/WeekTable";
import MonthNav from "@/components/calendar/MonthNav";
import MonthGrid from "@/components/calendar/MonthGrid";
import UpNext from "@/components/calendar/UpNext";
import type { CalendarEvent } from "@/lib/types";
import { localDateKey, mondayOf, parseDateKey } from "@/lib/utils";

export default async function CalendarPage({
  searchParams,
}: {
  searchParams: { jurisdiction?: string; impact?: string; type?: string; week?: string; month?: string; view?: string };
}) {
  // Week is the ForexFactory-style default — the calendar now carries
  // enough real recurring crypto market-structure events (options/futures
  // expiry, stablecoin attestations, macro data releases) plus curated
  // regulatory deadlines that most weeks have real content.
  const view = searchParams.view === "month" ? "month" : "week";

  const weekStart = mondayOf(searchParams.week ? parseDateKey(searchParams.week) : new Date());
  const weekEnd = new Date(weekStart);
  weekEnd.setDate(weekEnd.getDate() + 6);

  const monthStart = searchParams.month
    ? (() => {
        const [y, m] = searchParams.month!.split("-").map(Number);
        return new Date(y, m - 1, 1);
      })()
    : new Date(new Date().getFullYear(), new Date().getMonth(), 1);
  const monthEnd = new Date(monthStart.getFullYear(), monthStart.getMonth() + 1, 0);

  const filters = {
    jurisdiction: searchParams.jurisdiction,
    impact: searchParams.impact,
    type: searchParams.type,
  };

  const today = new Date();
  const upNextWindowEnd = new Date(today);
  upNextWindowEnd.setDate(upNextWindowEnd.getDate() + 90);

  const [viewEvents, upNextEvents] = await Promise.all([
    api.calendar({
      ...filters,
      ...(view === "week"
        ? { date_from: localDateKey(weekStart), date_to: localDateKey(weekEnd) }
        : { date_from: localDateKey(monthStart), date_to: localDateKey(monthEnd) }),
    }),
    // Deliberately not scoped to the visible week/month — this is what
    // makes a high-impact event three weeks out visible without having
    // to guess which week to click "Next" into.
    api.calendar({ ...filters, date_from: localDateKey(today), date_to: localDateKey(upNextWindowEnd) }),
  ]);

  const days = Array.from({ length: 7 }, (_, i) => {
    const d = new Date(weekStart);
    d.setDate(d.getDate() + i);
    return d;
  });

  const eventsByDay = new Map<string, CalendarEvent[]>();
  for (const event of viewEvents) {
    const key = event.event_date;
    eventsByDay.set(key, [...(eventsByDay.get(key) ?? []), event]);
  }

  return (
    <main className="mx-auto max-w-5xl px-6 py-10">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl font-bold text-bright">Calendar</h1>
          <p className="mt-2 text-mist">
            What&apos;s coming — regulatory deadlines, token events, governance votes, and market-moving
            economic data across every jurisdiction we track.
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
        <UpNext events={upNextEvents} />

        {view === "week" ? (
          <>
            <WeekNav weekStart={weekStart} />
            <WeekTable days={days} eventsByDay={eventsByDay} />
          </>
        ) : (
          <>
            <MonthNav monthStart={monthStart} />
            <MonthGrid events={viewEvents} monthStart={monthStart} />
          </>
        )}
      </div>
    </main>
  );
}
