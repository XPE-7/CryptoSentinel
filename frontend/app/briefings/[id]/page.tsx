import Link from "next/link";
import { notFound } from "next/navigation";
import { api } from "@/lib/api";
import ChangeTypePill from "@/components/ui/ChangeTypePill";
import JurisdictionBadge from "@/components/ui/JurisdictionBadge";
import DiffPanel from "@/components/briefing/DiffPanel";
import ProfileImpactCard from "@/components/briefing/ProfileImpactCard";
import ContradictionAlert from "@/components/briefing/ContradictionAlert";
import { formatDate } from "@/lib/utils";

export default async function BriefingPage({ params }: { params: { id: string } }) {
  const briefing = await api.briefing(params.id).catch(() => null);

  if (!briefing) {
    notFound();
  }

  const impacts = [briefing.impact_cex, briefing.impact_defi, briefing.impact_custodian].filter(
    (i): i is NonNullable<typeof i> => i !== null
  );

  return (
    <main className="mx-auto max-w-4xl px-6 py-10">
      <div className="flex flex-wrap items-center gap-3">
        <JurisdictionBadge code={briefing.jurisdiction} />
        <span className="font-mono text-sm text-mist">{briefing.regulator_body}</span>
        <span className="text-sm text-mist">Detected {formatDate(briefing.detected_at)}</span>
        {briefing.effective_date && (
          <span className="text-sm text-medium">Effective {formatDate(briefing.effective_date)}</span>
        )}
        <ChangeTypePill type={briefing.change_type} />
      </div>

      <h1 className="mt-4 font-display text-2xl font-bold leading-snug text-bright sm:text-3xl">
        {briefing.plain_summary}
      </h1>

      <section className="mt-8">
        <DiffPanel briefing={briefing} />
      </section>

      {briefing.contradictions.length > 0 && (
        <section className="mt-8 flex flex-col gap-3">
          {briefing.contradictions.map((c) => (
            <ContradictionAlert key={c.id} contradiction={c} />
          ))}
        </section>
      )}

      <section className="mt-10">
        <h2 className="mb-4 text-sm font-semibold uppercase tracking-wide text-mist">
          What this means for you
        </h2>
        <div className="grid gap-4 sm:grid-cols-3">
          {impacts.map((impact) => (
            <ProfileImpactCard key={impact.profile} impact={impact} />
          ))}
        </div>
      </section>

      {briefing.related_briefings.length > 0 && (
        <section className="mt-10 border-t border-border pt-8">
          <h2 className="mb-4 text-sm font-semibold uppercase tracking-wide text-mist">
            Related changes from {briefing.source_display_name}
          </h2>
          <div className="flex flex-col gap-2">
            {briefing.related_briefings.map((r) => (
              <Link
                key={r.id}
                href={`/briefings/${r.id}`}
                className="flex items-center justify-between rounded-md border border-border bg-surface px-4 py-3 text-sm transition-colors hover:bg-surface-2"
              >
                <span className="text-text">{r.plain_summary}</span>
                <span className="whitespace-nowrap text-mist">{formatDate(r.detected_at)}</span>
              </Link>
            ))}
          </div>
        </section>
      )}

      {briefing.langfuse_trace_url && (
        <p className="mt-10 font-mono text-xs text-mist">
          <a href={briefing.langfuse_trace_url} target="_blank" rel="noreferrer" className="hover:text-live">
            View agent trace →
          </a>
        </p>
      )}
    </main>
  );
}
