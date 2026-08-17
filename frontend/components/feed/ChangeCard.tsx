import Link from "next/link";
import ChangeTypePill from "@/components/ui/ChangeTypePill";
import JurisdictionBadge from "@/components/ui/JurisdictionBadge";
import ImpactBadge from "./ImpactBadge";
import type { BriefingSummary } from "@/lib/types";
import { formatDate } from "@/lib/utils";

export default function ChangeCard({ briefing }: { briefing: BriefingSummary }) {
  return (
    <Link
      href={`/briefings/${briefing.id}`}
      className="flex flex-col gap-3 rounded-lg border border-border bg-surface p-5 transition-colors hover:border-live/50 hover:bg-surface-2 sm:flex-row sm:items-center sm:justify-between"
    >
      <div className="flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <JurisdictionBadge code={briefing.jurisdiction} size="sm" />
          <span className="font-mono text-xs text-mist">{briefing.regulator_body}</span>
          <span className="text-xs text-mist">{formatDate(briefing.detected_at)}</span>
          <ChangeTypePill type={briefing.change_type} />
          {briefing.has_contradictions && (
            <span className="rounded-md border border-clarified/40 px-2 py-0.5 text-xs text-clarified">
              Conflicts with another jurisdiction
            </span>
          )}
        </div>
        <p className="mt-2 text-sm text-text">{briefing.plain_summary}</p>
      </div>

      <div className="flex items-center justify-between gap-4 sm:flex-col sm:items-end">
        <ImpactBadge
          cex={briefing.impact_cex_level}
          defi={briefing.impact_defi_level}
          custodian={briefing.impact_custodian_level}
        />
        <span className="whitespace-nowrap text-sm text-live">Read briefing →</span>
      </div>
    </Link>
  );
}
