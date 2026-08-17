import ImpactPill from "@/components/ui/ImpactPill";
import type { ImpactAssessment } from "@/lib/types";
import { formatDate } from "@/lib/utils";

const PROFILE_LABELS = {
  cex: "Centralized Exchange",
  defi: "DeFi Protocol",
  custodian: "Custodian",
} as const;

export default function ProfileImpactCard({ impact }: { impact: ImpactAssessment }) {
  const notApplicable = impact.level === "not_applicable";

  return (
    <div className={`flex flex-col gap-3 rounded-lg border p-5 ${notApplicable ? "border-border bg-surface/50" : "border-border bg-surface"}`}>
      <div className="flex items-center justify-between">
        <p className="font-medium text-bright">{PROFILE_LABELS[impact.profile as keyof typeof PROFILE_LABELS]}</p>
        <ImpactPill level={impact.level} />
      </div>

      <div>
        <p className="text-xs font-semibold uppercase tracking-wide text-mist">Why this matters</p>
        <p className="mt-1 text-sm text-text">{impact.why_it_matters}</p>
      </div>

      {!notApplicable && (
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-mist">What to do</p>
          <p className="mt-1 text-sm text-text">{impact.action_required}</p>
        </div>
      )}

      {impact.deadline && (
        <p className="font-mono text-xs text-medium">Deadline: {formatDate(impact.deadline)}</p>
      )}
    </div>
  );
}
