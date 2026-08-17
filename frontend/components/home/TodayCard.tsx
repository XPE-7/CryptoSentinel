import Link from "next/link";
import JurisdictionBadge from "@/components/ui/JurisdictionBadge";
import type { BriefingSummary } from "@/lib/types";

export default function TodayCard({ briefing }: { briefing: BriefingSummary }) {
  return (
    <Link
      href={`/briefings/${briefing.id}`}
      className="flex flex-col gap-3 rounded-lg border border-border bg-surface p-5 transition-colors hover:border-live/50 hover:bg-surface-2"
    >
      <div className="flex items-center justify-between">
        <JurisdictionBadge code={briefing.jurisdiction} size="sm" />
        <span className="font-mono text-xs text-mist">{briefing.regulator_body}</span>
      </div>
      <p className="text-sm font-medium leading-snug text-bright">{briefing.plain_summary}</p>
      <span className="mt-auto text-sm text-live">Read more →</span>
    </Link>
  );
}
