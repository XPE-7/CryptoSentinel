"use client";

import { useRouter, useSearchParams } from "next/navigation";

export default function MonthNav({ monthStart }: { monthStart: Date }) {
  const router = useRouter();
  const searchParams = useSearchParams();

  function goToMonth(date: Date | null) {
    const params = new URLSearchParams(searchParams.toString());
    if (date) {
      const y = date.getFullYear();
      const m = String(date.getMonth() + 1).padStart(2, "0");
      params.set("month", `${y}-${m}`);
    } else {
      params.delete("month");
    }
    router.push(`/calendar?${params.toString()}`);
  }

  function shift(months: number) {
    goToMonth(new Date(monthStart.getFullYear(), monthStart.getMonth() + months, 1));
  }

  const label = monthStart.toLocaleDateString("en-US", { month: "long", year: "numeric" });

  return (
    <div className="flex items-center justify-between rounded-lg border border-border bg-surface px-4 py-3">
      <button onClick={() => shift(-1)} className="rounded-md px-2 py-1 text-sm text-mist hover:text-bright">
        ← Previous month
      </button>
      <div className="flex items-center gap-3">
        <span className="font-mono text-sm text-bright">{label}</span>
        <button onClick={() => goToMonth(null)} className="rounded-md border border-border px-2 py-0.5 text-xs text-live hover:bg-live/10">
          This month
        </button>
      </div>
      <button onClick={() => shift(1)} className="rounded-md px-2 py-1 text-sm text-mist hover:text-bright">
        Next month →
      </button>
    </div>
  );
}
