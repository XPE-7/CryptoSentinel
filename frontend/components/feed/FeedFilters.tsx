"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { jurisdictionInfo } from "@/lib/tokens";
import type { ImpactLevel, Profile } from "@/lib/types";

const JURISDICTIONS = Object.keys(jurisdictionInfo);
const PROFILES: { value: Profile; label: string }[] = [
  { value: "cex", label: "Exchange" },
  { value: "defi", label: "DeFi" },
  { value: "custodian", label: "Custodian" },
];
const IMPACTS: ImpactLevel[] = ["critical", "high", "medium", "low"];

export default function FeedFilters() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const selectedJurisdictions = (searchParams.get("jurisdiction") ?? "").split(",").filter(Boolean);
  const selectedProfile = searchParams.get("profile") ?? "";
  const selectedImpact = searchParams.get("impact") ?? "";

  function updateParam(key: string, value: string | null) {
    const params = new URLSearchParams(searchParams.toString());
    if (value) params.set(key, value);
    else params.delete(key);
    params.delete("page");
    router.push(`/feed?${params.toString()}`);
  }

  function toggleJurisdiction(code: string) {
    const next = selectedJurisdictions.includes(code)
      ? selectedJurisdictions.filter((c) => c !== code)
      : [...selectedJurisdictions, code];
    updateParam("jurisdiction", next.join(","));
  }

  return (
    <div className="flex flex-col gap-4 rounded-lg border border-border bg-surface p-4">
      <div>
        <p className="mb-2 text-xs font-medium uppercase tracking-wide text-mist">Jurisdiction</p>
        <div className="flex flex-wrap gap-2">
          {JURISDICTIONS.map((code) => {
            const active = selectedJurisdictions.includes(code);
            return (
              <button
                key={code}
                onClick={() => toggleJurisdiction(code)}
                className={`rounded-md border px-2 py-1 text-xs transition-colors ${
                  active ? "border-live bg-live/10 text-live" : "border-border text-mist hover:text-text"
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
          <p className="mb-2 text-xs font-medium uppercase tracking-wide text-mist">Profile</p>
          <div className="flex gap-2">
            {PROFILES.map((p) => (
              <button
                key={p.value}
                onClick={() => updateParam("profile", selectedProfile === p.value ? null : p.value)}
                className={`rounded-md border px-2.5 py-1 text-xs transition-colors ${
                  selectedProfile === p.value
                    ? "border-live bg-live/10 text-live"
                    : "border-border text-mist hover:text-text"
                }`}
              >
                {p.label}
              </button>
            ))}
          </div>
        </div>

        <div>
          <p className="mb-2 text-xs font-medium uppercase tracking-wide text-mist">Impact</p>
          <div className="flex gap-2">
            {IMPACTS.map((level) => (
              <button
                key={level}
                onClick={() => updateParam("impact", selectedImpact === level ? null : level)}
                className={`rounded-md border px-2.5 py-1 text-xs capitalize transition-colors ${
                  selectedImpact === level
                    ? "border-live bg-live/10 text-live"
                    : "border-border text-mist hover:text-text"
                }`}
              >
                {level}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
