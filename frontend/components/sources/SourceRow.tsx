"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import JurisdictionBadge from "@/components/ui/JurisdictionBadge";
import LiveDot from "@/components/ui/LiveDot";
import CrawlButton from "./CrawlButton";
import type { BriefingSummary, Source } from "@/lib/types";
import { formatDate, timeAgo } from "@/lib/utils";

export default function SourceRow({ source }: { source: Source }) {
  const [expanded, setExpanded] = useState(false);
  const [history, setHistory] = useState<BriefingSummary[] | null>(null);
  const [loading, setLoading] = useState(false);

  async function toggle() {
    const next = !expanded;
    setExpanded(next);
    if (next && history === null) {
      setLoading(true);
      try {
        const res = await api.feed({ source_id: source.id, page_size: 5 });
        setHistory(res.items);
      } finally {
        setLoading(false);
      }
    }
  }

  return (
    <>
      <tr className="border-b border-border last:border-0">
        <td className="py-3 pr-4">
          <JurisdictionBadge code={source.jurisdiction} size="sm" />
        </td>
        <td className="py-3 pr-4">
          <button onClick={toggle} className="text-left text-sm text-text hover:text-bright">
            {source.display_name}
          </button>
        </td>
        <td className="py-3 pr-4 font-mono text-xs text-mist">every {source.crawl_every_hrs}h</td>
        <td className="py-3 pr-4 text-xs text-mist">
          {source.last_crawled_at ? timeAgo(source.last_crawled_at) : "never"}
        </td>
        <td className="py-3 pr-4 text-xs text-mist">
          {source.last_changed_at ? timeAgo(source.last_changed_at) : "—"}
        </td>
        <td className="py-3 pr-4">
          <span className="inline-flex items-center gap-2 text-xs capitalize">
            <LiveDot status={source.status} />
            {source.status}
          </span>
        </td>
        <td className="py-3">
          <CrawlButton sourceId={source.id} onDone={() => setHistory(null)} />
        </td>
      </tr>

      {expanded && (
        <tr className="border-b border-border bg-surface-2/50 last:border-0">
          <td colSpan={7} className="px-4 py-4">
            {source.last_crawl_error && (
              <p className="mb-3 text-xs text-critical">
                Last error: {source.last_crawl_error}
              </p>
            )}
            {loading && <p className="text-xs text-mist">Loading history…</p>}
            {!loading && history && history.length === 0 && (
              <p className="text-xs text-mist">No changes detected from this source yet.</p>
            )}
            {!loading && history && history.length > 0 && (
              <ul className="flex flex-col gap-2">
                {history.map((b) => (
                  <li key={b.id} className="flex items-center justify-between text-xs">
                    <span className="text-text">{b.plain_summary}</span>
                    <span className="flex items-center gap-3 whitespace-nowrap text-mist">
                      {formatDate(b.detected_at)}
                      {b.langfuse_trace_url && (
                        <a
                          href={b.langfuse_trace_url}
                          target="_blank"
                          rel="noreferrer"
                          className="text-live hover:text-bright"
                        >
                          View agent trace →
                        </a>
                      )}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </td>
        </tr>
      )}
    </>
  );
}
