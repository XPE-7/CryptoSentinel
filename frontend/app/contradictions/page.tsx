import Link from "next/link";
import { api } from "@/lib/api";
import ConflictRow from "@/components/contradictions/ConflictRow";

const TOPICS = ["Token Classification", "AML/KYC", "DeFi Exemption", "Stablecoins", "Custody Rules", "Tax Treatment"];

export default async function ContradictionsPage({
  searchParams,
}: {
  searchParams: { topic?: string };
}) {
  const [filtered, all] = await Promise.all([
    api.contradictions(searchParams.topic),
    api.contradictions(),
  ]);

  const topicCount = new Set(all.map((c) => c.topic)).size;

  return (
    <main className="mx-auto max-w-4xl px-6 py-10">
      <h1 className="font-display text-3xl font-bold text-bright">Contradictions</h1>
      <p className="mt-2 text-mist">
        Cross-jurisdiction conflicts detected by searching the full corpus of past changes — nobody can
        track this manually at scale.
      </p>

      <p className="mt-4 font-mono text-sm text-live">
        {all.length} active conflict{all.length === 1 ? "" : "s"} detected across {topicCount} topic area
        {topicCount === 1 ? "" : "s"}
      </p>

      <div className="mt-6 flex flex-wrap gap-2">
        <Link
          href="/contradictions"
          className={`rounded-md border px-2.5 py-1 text-xs transition-colors ${
            !searchParams.topic ? "border-live bg-live/10 text-live" : "border-border text-mist hover:text-text"
          }`}
        >
          All
        </Link>
        {TOPICS.map((topic) => (
          <Link
            key={topic}
            href={`/contradictions?topic=${encodeURIComponent(topic)}`}
            className={`rounded-md border px-2.5 py-1 text-xs transition-colors ${
              searchParams.topic === topic
                ? "border-live bg-live/10 text-live"
                : "border-border text-mist hover:text-text"
            }`}
          >
            {topic}
          </Link>
        ))}
      </div>

      <div className="mt-6 flex flex-col gap-3">
        {filtered.length > 0 ? (
          filtered.map((c) => <ConflictRow key={c.id} contradiction={c} />)
        ) : (
          <p className="rounded-lg border border-border bg-surface p-6 text-sm text-mist">
            No contradictions detected for this topic yet. Either everyone agrees, or we haven&apos;t found
            the conflict yet.
          </p>
        )}
      </div>
    </main>
  );
}
