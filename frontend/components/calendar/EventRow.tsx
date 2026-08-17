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
    <div className={isToday ? "bg-live/5" : ""}>
      <button
        onClick={() => setExpanded((e) => !e)}
        className="grid w-full grid-cols-[64px_72px_36px_1fr] items-center gap-3 px-4 py-2.5 text-left transition-colors hover:bg-surface-2 sm:grid-cols-[64px_72px_36px_1fr_140px]"
      >
        <span className="font-mono text-xs text-mist">All Day</span>
        {event.jurisdiction ? (
          <JurisdictionBadge code={event.jurisdiction} size="sm" />
        ) : (
          <span className="text-xs text-mist">—</span>
        )}
        <ImpactIcon level={event.impact_level} />
        <span className="text-sm text-text">{event.title}</span>
        <span className="hidden text-xs text-mist sm:block">{TYPE_LABEL[event.event_type]}</span>
      </button>

      {expanded && (
        <div className="flex flex-col gap-3 border-t border-border bg-surface-2/40 px-4 py-4">
          <p className="text-sm text-text">{event.plain_summary}</p>
          <div className="flex items-center gap-2">
            <span className="text-xs text-mist">Affects:</span>
            {profiles.map((p) => (
              <ProfileTag key={p.key} profile={p.key} filled={p.affected} />
            ))}
          </div>
          {event.source_url && (
            <a href={event.source_url} target="_blank" rel="noreferrer" className="text-xs text-live hover:text-bright">
              Source →
            </a>
          )}
        </div>
      )}
    </div>
  );
}
