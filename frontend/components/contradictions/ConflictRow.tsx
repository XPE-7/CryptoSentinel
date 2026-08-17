"use client";

import { useState } from "react";
import Link from "next/link";
import JurisdictionBadge from "@/components/ui/JurisdictionBadge";
import type { Contradiction } from "@/lib/types";
import { formatDate } from "@/lib/utils";

export default function ConflictRow({ contradiction }: { contradiction: Contradiction }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="rounded-lg border border-border bg-surface">
      <button
        onClick={() => setExpanded((e) => !e)}
        className="flex w-full flex-col gap-2 p-4 text-left sm:flex-row sm:items-center sm:justify-between"
      >
        <div className="flex flex-wrap items-center gap-2">
          <span className="rounded-md border border-clarified/40 px-2 py-0.5 text-xs text-clarified">
            {contradiction.topic}
          </span>
          <JurisdictionBadge code={contradiction.jurisdiction_a} size="sm" />
          <span className="text-mist">vs</span>
          <JurisdictionBadge code={contradiction.jurisdiction_b} size="sm" />
        </div>
        <span className="text-xs text-mist">{formatDate(contradiction.detected_at)}</span>
      </button>

      <p className="px-4 pb-4 text-sm text-text sm:pt-0">{contradiction.description}</p>

      {expanded && (
        <div className="flex flex-col gap-2 border-t border-border px-4 py-4 text-sm">
          <p className="text-mist">
            {contradiction.jurisdiction_a}&apos;s position and {contradiction.jurisdiction_b}&apos;s
            position are incompatible on this topic — a company can&apos;t coherently comply with both
            at once.
          </p>
          {contradiction.briefing_id && (
            <Link href={`/briefings/${contradiction.briefing_id}`} className="text-live hover:text-bright">
              View the briefing that surfaced this →
            </Link>
          )}
          <div className="flex gap-4 text-xs">
            <Link href={`/feed?jurisdiction=${contradiction.jurisdiction_a}`} className="text-mist hover:text-text">
              See {contradiction.jurisdiction_a}&apos;s changes →
            </Link>
            <Link href={`/feed?jurisdiction=${contradiction.jurisdiction_b}`} className="text-mist hover:text-text">
              See {contradiction.jurisdiction_b}&apos;s changes →
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}
