import { api } from "@/lib/api";
import LiveTicker from "@/components/home/LiveTicker";
import TodayCard from "@/components/home/TodayCard";
import EventsPreview from "@/components/home/EventsPreview";
import JurisdictionGrid from "@/components/home/JurisdictionGrid";
import { withFallback } from "@/lib/utils";

function startOfMonth(): string {
  const now = new Date();
  return new Date(now.getFullYear(), now.getMonth(), 1).toISOString().slice(0, 10);
}

export default async function HomePage() {
  const [latest, monthFeed, events] = await Promise.all([
    withFallback(api.latestBriefings(), [], "home:latestBriefings"),
    withFallback(api.feed({ date_from: startOfMonth(), page_size: 100 }), { items: [], page: 1, page_size: 100, total: 0 }, "home:monthFeed"),
    withFallback(api.calendar(), [], "home:calendar"),
  ]);

  const countsByJurisdiction: Record<string, number> = {};
  for (const b of monthFeed.items) {
    countsByJurisdiction[b.jurisdiction] = (countsByJurisdiction[b.jurisdiction] ?? 0) + 1;
  }

  const today = new Date().toISOString().slice(0, 10);
  const upcomingEvents = events.filter((e) => e.event_date >= today).slice(0, 3);

  return (
    <>
      <LiveTicker />

      <main className="mx-auto max-w-6xl px-6">
        <section className="flex flex-col items-start justify-between gap-6 py-16 sm:flex-row sm:items-end">
          <div>
            <h1 className="font-display text-4xl font-bold leading-tight text-bright sm:text-5xl">
              Crypto regulation, translated.
            </h1>
            <p className="mt-4 max-w-xl text-mist">
              Track every rule change across every major jurisdiction. Understand what it means for you —
              no legal degree required.
            </p>
          </div>
          <div className="rounded-lg border border-border bg-surface px-6 py-4 text-center">
            <p className="font-display text-3xl font-bold text-live">{monthFeed.total}</p>
            <p className="text-xs text-mist">changes this month</p>
          </div>
        </section>

        <section className="pb-16">
          <h2 className="mb-4 text-sm font-semibold uppercase tracking-wide text-mist">
            Today&apos;s changes
          </h2>
          {latest.length > 0 ? (
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {latest.map((b) => (
                <TodayCard key={b.id} briefing={b} />
              ))}
            </div>
          ) : (
            <p className="text-sm text-mist">
              No changes detected in the last 7 days. It&apos;s either quiet or we haven&apos;t caught it
              yet.
            </p>
          )}
        </section>

        <section className="pb-16">
          <h2 className="mb-4 text-sm font-semibold uppercase tracking-wide text-mist">
            Upcoming — what you need to prepare for
          </h2>
          <EventsPreview events={upcomingEvents} />
        </section>

        <section className="pb-16">
          <h2 className="mb-4 text-sm font-semibold uppercase tracking-wide text-mist">
            World activity — click a country to see its changes
          </h2>
          <JurisdictionGrid counts={countsByJurisdiction} />
        </section>

        <section className="border-t border-border py-16">
          <h2 className="mb-6 text-sm font-semibold uppercase tracking-wide text-mist">What is this?</h2>
          <div className="grid gap-8 sm:grid-cols-3">
            <div>
              <p className="font-medium text-bright">What are we tracking?</p>
              <p className="mt-2 text-sm text-mist">
                Every major crypto regulator&apos;s website, checked on a schedule. When the underlying
                legal text changes, we catch it — not just when the page updates.
              </p>
            </div>
            <div>
              <p className="font-medium text-bright">Who is this for?</p>
              <p className="mt-2 text-sm text-mist">
                Anyone curious what changed today, all the way to compliance teams who need the precise
                legal diff and what to do about it.
              </p>
            </div>
            <div>
              <p className="font-medium text-bright">What do the colors mean?</p>
              <p className="mt-2 text-sm text-mist">
                Red means act now, amber means review soon, green means minor or good news. On the world
                map, color reflects how much regulatory activity a country has had recently — not risk.
              </p>
            </div>
          </div>
        </section>
      </main>
    </>
  );
}
