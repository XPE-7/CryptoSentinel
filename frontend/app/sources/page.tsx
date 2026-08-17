import { api } from "@/lib/api";
import SourceRow from "@/components/sources/SourceRow";

export default async function SourcesPage() {
  const [sources, stats] = await Promise.all([api.sources(), api.stats()]);

  return (
    <main className="mx-auto max-w-6xl px-6 py-10">
      <h1 className="font-display text-3xl font-bold text-bright">Sources</h1>
      <p className="mt-2 max-w-2xl text-mist">
        Every regulator this system watches, and the live agent infrastructure behind each run. Click a
        source to see its recent history.
      </p>

      <div className="mt-8 overflow-x-auto rounded-lg border border-border bg-surface">
        <table className="w-full min-w-[720px] text-left">
          <thead>
            <tr className="border-b border-border text-xs font-semibold uppercase tracking-wide text-mist">
              <th className="px-4 py-3 sm:pl-4">Jurisdiction</th>
              <th className="py-3 pr-4">Body</th>
              <th className="py-3 pr-4">Frequency</th>
              <th className="py-3 pr-4">Last crawled</th>
              <th className="py-3 pr-4">Last changed</th>
              <th className="py-3 pr-4">Status</th>
              <th className="py-3"></th>
            </tr>
          </thead>
          <tbody className="px-4">
            {sources.map((source) => (
              <SourceRow key={source.id} source={source} />
            ))}
          </tbody>
        </table>
      </div>

      <div className="mt-8 grid grid-cols-2 gap-4 sm:grid-cols-4">
        <StatTile label="Total sources" value={stats.total_sources} />
        <StatTile label="Changes detected" value={stats.total_changes} />
        <StatTile label="Agent runs today" value={stats.agent_runs_today} />
        <StatTile
          label="Avg diff latency"
          value={stats.avg_diff_latency_seconds ? `${stats.avg_diff_latency_seconds.toFixed(1)}s` : "—"}
        />
      </div>
    </main>
  );
}

function StatTile({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-lg border border-border bg-surface p-4 text-center">
      <p className="font-display text-2xl font-bold text-bright">{value}</p>
      <p className="mt-1 text-xs text-mist">{label}</p>
    </div>
  );
}
