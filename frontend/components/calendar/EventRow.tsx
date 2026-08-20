"use client";

import { useState } from "react";
import JurisdictionBadge from "@/components/ui/JurisdictionBadge";
import ProfileTag from "@/components/ui/ProfileTag";
import type { CalendarEvent } from "@/lib/types";

const IMPACT_COLOR: Record<string, string> = {
  critical: "var(--color-critical)",
  high: "var(--color-high)",
  medium: "var(--color-medium)",
  low: "var(--color-low)",
};

const TYPE_LABEL: Record<string, string> = {
  regulatory_deadline: "Regulatory deadline",
  token_event: "Token event",
  governance: "Governance vote",
  audit: "Audit date",
  economic_data: "Economic data",
};

// The colored-square stack is this app's equivalent of ForexFactory's
// folder icon — three squares, filled left-to-right by severity, so
// impact reads at a glance without leaning on color alone.
function ImpactIcon({ level }: { level: string }) {
  const filled = { critical: 3, high: 3, medium: 2, low: 1 }[level] ?? 1;
  const color = IMPACT_COLOR[level] ?? IMPACT_COLOR.low;
  return (
    <span className="flex items-center gap-0.5" title={level}>
      {[0, 1, 2].map((i) => (
        <span
          key={i}
          className="h-2.5 w-1.5 rounded-[1px]"
          style={{ backgroundColor: i < filled ? color : "var(--color-border)" }}
        />
      ))}
    </span>
  );
}

export default function EventRow({ event, isToday }: { event: CalendarEvent; isToday?: boolean }) {
  const [expanded, setExpanded] = useState(false);
  const profiles: { key: "cex" | "defi" | "custodian"; affected: boolean }[] = [
    { key: "cex", affected: event.affects_cex },
    { key: "defi", affected: event.affects_defi },
    { key: "custodian", affected: event.affects_custody },
  ];

  return (
    <>
      <tr
        onClick={() => setExpanded((e) => !e)}
        className={`cursor-pointer border-b border-border/60 text-sm transition-colors hover:bg-surface-2 ${
          isToday ? "bg-live/5" : ""
        }`}
      >
        <td className="whitespace-nowrap py-1.5 pl-4 pr-3 font-mono text-xs text-mist">All Day</td>
        <td className="whitespace-nowrap py-1.5 pr-3">
          {event.jurisdiction ? <JurisdictionBadge code={event.jurisdiction} size="sm" /> : <span className="text-xs text-mist">—</span>}
        </td>
        <td className="whitespace-nowrap py-1.5 pr-3">
          <ImpactIcon level={event.impact_level} />
        </td>
        <td className="py-1.5 pr-3 text-text">{event.title}</td>
        <td className="hidden whitespace-nowrap py-1.5 pr-4 text-right text-xs text-mist sm:table-cell">
          {TYPE_LABEL[event.event_type]}
        </td>
      </tr>

      {expanded && (
        <tr className="border-b border-border/60 bg-surface-2/50">
          <td colSpan={5} className="px-4 py-3">
            <p className="text-sm text-text">{event.plain_summary}</p>
            <div className="mt-2 flex flex-wrap items-center gap-2">
              <span className="text-xs text-mist">Affects:</span>
              {profiles.map((p) => (
                <ProfileTag key={p.key} profile={p.key} filled={p.affected} />
              ))}
              {event.source_url && (
                <a
                  href={event.source_url}
                  target="_blank"
                  rel="noreferrer"
                  className="ml-2 text-xs text-live hover:text-bright"
                >
                  Source →
                </a>
              )}
            </div>
          </td>
        </tr>
      )}
    </>
  );
}
