"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useLiveBriefings } from "@/lib/sse";
import { jurisdictionInfo } from "@/lib/tokens";
import type { BriefingSummary, NewBriefingEvent } from "@/lib/types";
import { timeAgo } from "@/lib/utils";

type TickerItem = {
  id: string;
  jurisdiction: string;
  plain_summary: string;
  impact_level: string;
  detected_at: string;
  isNew?: boolean;
};

function fromSummary(b: BriefingSummary): TickerItem {
  const levels = [b.impact_cex_level, b.impact_defi_level, b.impact_custodian_level];
  const worst = ["critical", "high", "medium", "low"].find((l) => levels.includes(l as any)) ?? "low";
  return { id: b.id, jurisdiction: b.jurisdiction, plain_summary: b.plain_summary, impact_level: worst, detected_at: b.detected_at };
}

function fromEvent(e: NewBriefingEvent): TickerItem {
  return { id: e.id, jurisdiction: e.jurisdiction, plain_summary: e.plain_summary, impact_level: e.impact_level, detected_at: e.detected_at, isNew: true };
}

export default function LiveTicker() {
  const [seed, setSeed] = useState<TickerItem[]>([]);
  const live = useLiveBriefings();

  useEffect(() => {
    api
      .feed({ page_size: 12 })
      .then((res) => setSeed(res.items.map(fromSummary)))
      .catch(() => setSeed([]));
  }, []);

  const liveItems = live.map(fromEvent);
  const seenIds = new Set(liveItems.map((i) => i.id));
  const items = [...liveItems, ...seed.filter((i) => !seenIds.has(i.id))].slice(0, 16);

  if (items.length === 0) {
    return (
      <div className="border-b border-border bg-surface py-2.5 text-center text-sm text-mist">
        Watching every source. Nothing new in the last few minutes — that&apos;s normal.
      </div>
    );
  }

  // Rendered twice back to back so the CSS animation can loop seamlessly.
  const loop = [...items, ...items];

  return (
    <div className="group overflow-hidden border-b border-border bg-surface">
      <div className="flex w-max animate-ticker whitespace-nowrap py-2.5 group-hover:[animation-play-state:paused]">
        {loop.map((item, i) => (
          <Link
            key={`${item.id}-${i}`}
            href={`/briefings/${item.id}`}
            className={`mx-4 inline-flex items-center gap-2 text-sm transition-colors hover:text-bright ${
              item.isNew && i < items.length ? "animate-flash-in" : "text-text"
            }`}
          >
            <span className="font-mono text-xs uppercase text-mist">
              [{jurisdictionInfo[item.jurisdiction]?.flag ?? ""} {item.impact_level}]
            </span>
            <span>{item.plain_summary}</span>
            <span className="text-mist">— {timeAgo(item.detected_at)}</span>
            <span className="ml-4 text-border">·</span>
          </Link>
        ))}
      </div>
    </div>
  );
}
