import type { BriefingDetail } from "@/lib/types";

export default function DiffPanel({ briefing }: { briefing: BriefingDetail }) {
  return (
    <div className="overflow-hidden rounded-lg border border-border">
      <div className="grid sm:grid-cols-2">
        <div className="flex flex-col gap-3 border-b border-border p-6 sm:border-b-0 sm:border-r">
          <p className="text-xs font-semibold uppercase tracking-wide text-mist">Before</p>
          <p className="text-mist">{briefing.old_obligation ?? "No prior version on record."}</p>
        </div>
        <div className="flex flex-col gap-3 bg-surface-2 p-6">
          <p className="text-xs font-semibold uppercase tracking-wide text-live">After</p>
          <p className="text-bright">{briefing.new_obligation ?? briefing.what_changed}</p>
        </div>
      </div>
      <div className="flex items-center justify-between border-t border-border bg-surface px-6 py-3">
        <p className="text-xs text-mist">Source: {briefing.source_display_name}</p>
        <a
          href={briefing.source_url}
          target="_blank"
          rel="noreferrer"
          className="font-mono text-xs text-live hover:text-bright"
        >
          View original source →
        </a>
      </div>
    </div>
  );
}
