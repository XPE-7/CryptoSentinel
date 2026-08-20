"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { jurisdictionInfo } from "@/lib/tokens";
import type { ImpactLevel } from "@/lib/types";

const JURISDICTIONS = Object.keys(jurisdictionInfo);
const IMPACTS: { value: ImpactLevel; label: string; color: string }[] = [
  { value: "critical", label: "Critical", color: "var(--color-critical)" },
  { value: "high", label: "High", color: "var(--color-high)" },
  { value: "medium", label: "Medium", color: "var(--color-medium)" },
  { value: "low", label: "Low", color: "var(--color-low)" },
];
const TYPES = [
  { value: "regulatory_deadline", label: "Regulatory deadline" },
  { value: "token_event", label: "Token event" },
  { value: "governance", label: "Governance vote" },
  { value: "audit", label: "Audit date" },
  { value: "economic_data", label: "Economic data" },
];

function fromCsv(value: string | null): string[] {
  return (value ?? "").split(",").filter(Boolean);
}

export default function CalendarFilters() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const selectedJurisdictions = fromCsv(searchParams.get("jurisdiction"));
  const selectedImpacts = fromCsv(searchParams.get("impact"));
  const type = searchParams.get("type") ?? "";

  function setParam(key: string, value: string | null) {
    const params = new URLSearchParams(searchParams.toString());
    if (value) params.set(key, value);
    else params.delete(key);
    router.push(`/calendar?${params.toString()}`);
  }

  function toggleCsv(key: string, current: string[], value: string) {
    const next = current.includes(value) ? current.filter((v) => v !== value) : [...current, value];
    setParam(key, next.join(","));
  }

  const allJurisdictionsSelected = selectedJurisdictions.length === 0;

  return (
    <div className="flex flex-col gap-4 rounded-lg border border-border bg-surface p-4">
      <div>
        <div className="mb-2 flex items-center justify-between">
          <p className="text-xs font-semibold uppercase tracking-wide text-mist">Jurisdiction</p>
          {!allJurisdictionsSelected && (
            <button onClick={() => setParam("jurisdiction", null)} className="text-xs text-live hover:text-bright">
              Clear
            </button>
          )}
        </div>
        <div className="flex flex-wrap gap-1.5">
          {JURISDICTIONS.map((code) => {
            const active = allJurisdictionsSelected || selectedJurisdictions.includes(code);
            return (
              <button
                key={code}
                onClick={() => toggleCsv("jurisdiction", allJurisdictionsSelected ? [code] : selectedJurisdictions, code)}
                className={`rounded-md border px-2 py-1 text-xs transition-colors ${
                  active && !allJurisdictionsSelected
                    ? "border-live bg-live/10 text-live"
                    : allJurisdictionsSelected
                      ? "border-border text-text"
                      : "border-border text-mist hover:text-text"
                }`}
              >
                {jurisdictionInfo[code].flag} {code}
              </button>
            );
          })}
        </div>
      </div>

      <div className="flex flex-wrap gap-6">
        <div>
          <p className="mb-2 text-xs font-medium uppercase tracking-wide text-mist">Impact</p>
          <div className="flex gap-1.5">
            {IMPACTS.map((impact) => {
              const active = selectedImpacts.length === 0 || selectedImpacts.includes(impact.value);
              return (
                <button
                  key={impact.value}
                  onClick={() => toggleCsv("impact", selectedImpacts.length === 0 ? IMPACTS.map((i) => i.value).filter((v) => v !== impact.value) : selectedImpacts, impact.value)}
                  className="flex items-center gap-1.5 rounded-md border border-border px-2 py-1 text-xs transition-colors hover:border-live/40"
                  style={{ opacity: active ? 1 : 0.35 }}
                >
                  <span className="h-2.5 w-2.5 rounded-sm" style={{ backgroundColor: impact.color }} />
                  {impact.label}
                </button>
              );
            })}
          </div>
        </div>

        <div>
          <p className="mb-2 text-xs font-medium uppercase tracking-wide text-mist">Type</p>
          <select
            value={type}
            onChange={(e) => setParam("type", e.target.value || null)}
            className="rounded-md border border-border bg-ground px-2 py-1.5 text-xs text-text"
          >
            <option value="">All types</option>
            {TYPES.map((t) => (
              <option key={t.value} value={t.value}>
                {t.label}
              </option>
            ))}
          </select>
        </div>
      </div>
    </div>
  );
}
