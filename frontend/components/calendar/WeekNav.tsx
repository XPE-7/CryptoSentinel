"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { localDateKey } from "@/lib/utils";

function formatRange(start: Date, end: Date): string {
  // Always including the month on both ends avoids an Intl.DateTimeFormat
  // quirk: asking for year+day without month produces an unexpected
  // disambiguating string ("2026 (day: 16)") instead of a clean date.
  const startStr = start.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  const endStr = end.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  return `${startStr} – ${endStr}, ${end.getFullYear()}`;
}

export default function WeekNav({ weekStart }: { weekStart: Date }) {
  const router = useRouter();
  const searchParams = useSearchParams();

  const weekEnd = new Date(weekStart);
  weekEnd.setDate(weekEnd.getDate() + 6);

  function goToWeek(startDate: Date | null) {
    const params = new URLSearchParams(searchParams.toString());
    if (startDate) {
      params.set("week", localDateKey(startDate));
    } else {
      params.delete("week");
    }
    router.push(`/calendar?${params.toString()}`);
  }

  function shift(days: number) {
    const next = new Date(weekStart);
    next.setDate(next.getDate() + days);
    goToWeek(next);
  }

  return (
    <div className="flex items-center justify-between rounded-lg border border-border bg-surface px-4 py-3">
      <button onClick={() => shift(-7)} className="rounded-md px-2 py-1 text-sm text-mist hover:text-bright">
        ← Previous week
      </button>
      <div className="flex items-center gap-3">
        <span className="font-mono text-sm text-bright">{formatRange(weekStart, weekEnd)}</span>
        <button onClick={() => goToWeek(null)} className="rounded-md border border-border px-2 py-0.5 text-xs text-live hover:bg-live/10">
          This week
        </button>
      </div>
      <button onClick={() => shift(7)} className="rounded-md px-2 py-1 text-sm text-mist hover:text-bright">
        Next week →
      </button>
    </div>
  );
}
