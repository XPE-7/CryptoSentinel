import Link from "next/link";
import { api } from "@/lib/api";
import ChangeCard from "@/components/feed/ChangeCard";
import FeedFilters from "@/components/feed/FeedFilters";
import JurisdictionCountBar from "@/components/feed/JurisdictionCountBar";
import { localDateKey, withFallback } from "@/lib/utils";

const PAGE_SIZE = 20;

function startOfMonth(): string {
  const now = new Date();
  return localDateKey(new Date(now.getFullYear(), now.getMonth(), 1));
}

export default async function FeedPage({
  searchParams,
}: {
  searchParams: { [key: string]: string | undefined };
}) {
  const page = Number(searchParams.page ?? "1");

  const [feed, monthFeed] = await Promise.all([
    api.feed({
      jurisdiction: searchParams.jurisdiction,
      profile: searchParams.profile,
      impact: searchParams.impact,
      page,
      page_size: PAGE_SIZE,
    }),
    withFallback(
      api.feed({ date_from: startOfMonth(), page_size: 200 }),
      { items: [], page: 1, page_size: 200, total: 0 },
      "feed:monthFeed"
    ),
  ]);

  const countsByJurisdiction: Record<string, number> = {};
  for (const b of monthFeed.items) {
    countsByJurisdiction[b.jurisdiction] = (countsByJurisdiction[b.jurisdiction] ?? 0) + 1;
  }

  const totalPages = Math.max(1, Math.ceil(feed.total / PAGE_SIZE));

  function pageHref(targetPage: number) {
    const params = new URLSearchParams();
    if (searchParams.jurisdiction) params.set("jurisdiction", searchParams.jurisdiction);
    if (searchParams.profile) params.set("profile", searchParams.profile);
    if (searchParams.impact) params.set("impact", searchParams.impact);
    params.set("page", String(targetPage));
    return `/feed?${params.toString()}`;
  }

  return (
    <main className="mx-auto max-w-6xl px-6 py-10">
      <h1 className="font-display text-3xl font-bold text-bright">Change feed</h1>
      <p className="mt-2 text-mist">Every detected regulatory change, filterable by jurisdiction, profile, and impact.</p>

      <div className="mt-8 grid gap-8 lg:grid-cols-[1fr_260px]">
        <div>
          <FeedFilters />

          <div className="mt-6 flex flex-col gap-4">
            {feed.items.length > 0 ? (
              feed.items.map((b) => <ChangeCard key={b.id} briefing={b} />)
            ) : (
              <p className="rounded-lg border border-border bg-surface p-6 text-sm text-mist">
                No changes match these filters yet. It&apos;s either quiet or we haven&apos;t caught it yet.
              </p>
            )}
          </div>

          {totalPages > 1 && (
            <div className="mt-8 flex items-center justify-center gap-4 text-sm">
              {page > 1 && (
                <Link href={pageHref(page - 1)} className="text-live hover:text-bright">
                  ← Previous
                </Link>
              )}
              <span className="text-mist">
                Page {page} of {totalPages}
              </span>
              {page < totalPages && (
                <Link href={pageHref(page + 1)} className="text-live hover:text-bright">
                  Next →
                </Link>
              )}
            </div>
          )}
        </div>

        <aside className="rounded-lg border border-border bg-surface p-4">
          <p className="mb-4 text-xs font-semibold uppercase tracking-wide text-mist">
            Changes this month
          </p>
          <JurisdictionCountBar counts={countsByJurisdiction} />
        </aside>
      </div>
    </main>
  );
}
