# CryptoSentinel — Complete Build Brief

> Hand this entire document to Claude Code as project context before writing a single line of code.
> Read it fully first. Build in the phases at the end. Do not skip ahead.
> When a phase requires something only the developer can do (create an account, get a key, run a command),
> STOP, print exactly what is needed as a numbered checklist, and wait for confirmation before continuing.

---

## 1. What This Project Is

CryptoSentinel tracks crypto regulation across every major jurisdiction in the world, detects what actually changed in the legal text (not just that a page updated), and translates it into plain English that anyone can understand — then layers on deeper technical analysis for users who want it.

The project has five levels of depth. A curious first-time visitor lands on the home page and immediately understands what changed in crypto law today, written like a newspaper. A compliance professional clicks three levels deeper and sees a precise semantic diff of the old obligation versus the new one, with per-company-profile impact assessments and cross-jurisdiction contradiction flags. A technical recruiter clicks to the Sources page and sees a live agent system with Langfuse trace links proving every decision is observable.

That layered depth — beginner on the surface, serious engineering underneath — is the entire thesis of the project, both as a product and as a portfolio piece.

The three things that make this genuinely novel and not a news aggregator:

1. **Semantic diff, not word diff.** The agent reads old and new versions of a regulatory document and produces a human-readable account of what the legal obligation actually changed — not which words differ.
2. **Profile-specific impact assessment.** Every change is assessed against three company types (CEX, DeFi protocol, custodian) independently. A KYC threshold change matters critically to a CEX and not at all to a fully decentralized DeFi protocol.
3. **Cross-jurisdiction contradiction detection.** An agent searches the full corpus for regulatory positions that conflict across countries on the same topic (SEC says ETH is a security; CFTC says commodity; MiCA has a third classification). Nobody can monitor this manually at scale.

---

## 2. Project Name

**CryptoSentinel** — tagline: *"Every rule. Every country. Nothing missed."*

---

## 3. Tech Stack

```
Backend          FastAPI (Python 3.11+)
Agent framework  LangGraph
LLM              Anthropic Claude (Sonnet 4.6 for reasoning, Haiku for classification)
Vector DB        Qdrant Cloud (managed, free cluster)
Relational DB    PostgreSQL via Supabase (free tier)
Observability    Langfuse (free cloud tier)
Scraping         Firecrawl SDK + requests fallback
Scheduler        APScheduler (in-process, no external queue needed)
Streaming        SSE via sse-starlette
Migrations       Alembic

Frontend         Next.js 14 (App Router, TypeScript)
Styling          Tailwind CSS
Animation        Framer Motion
Charts           Recharts
HTTP client      fetch + EventSource (native)

Deploy           Backend → Railway | Frontend → Vercel
```

---

## 4. Repository Structure

This structure is intentional — it should read like a senior engineer laid it out, not like a generated scaffold. Every folder has one clear job. Nothing is over-nested.

```
cryptosentinel/
│
├── backend/
│   ├── main.py                        # FastAPI app entry, lifespan events
│   ├── config.py                      # Settings loaded from env, source registry loader
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── .env.example
│   │
│   ├── agents/
│   │   ├── graph.py                   # LangGraph graph definition and edge wiring
│   │   ├── state.py                   # SentinelState TypedDict + all dataclasses
│   │   ├── nodes/
│   │   │   ├── crawler.py             # crawl_node: fetch + hash + compare
│   │   │   ├── differ.py              # diff_node: semantic diff via LLM
│   │   │   ├── impact.py              # impact_node: per-profile assessment
│   │   │   ├── contradiction.py       # contradiction_node: cross-corpus conflict search
│   │   │   └── finalizer.py           # finalizer_node: persist + emit SSE
│   │   └── prompts.py                 # all LLM prompts in one place, versioned
│   │
│   ├── services/
│   │   ├── scraper.py                 # Firecrawl + requests fallback, content hashing
│   │   ├── qdrant.py                  # collection setup, upsert, search, get_previous
│   │   ├── database.py                # SQLAlchemy session, engine setup
│   │   ├── scheduler.py               # APScheduler setup, source registry loop
│   │   └── embeddings.py              # embedding model wrapper (Voyage AI / OpenAI)
│   │
│   ├── api/
│   │   ├── router.py                  # includes all sub-routers
│   │   ├── briefings.py               # /briefings endpoints
│   │   ├── calendar.py                # /calendar endpoints
│   │   ├── contradictions.py          # /contradictions endpoints
│   │   ├── sources.py                 # /sources endpoints + manual crawl trigger
│   │   ├── stream.py                  # SSE /stream endpoint
│   │   └── health.py                  # /health
│   │
│   ├── models/
│   │   ├── db.py                      # SQLAlchemy ORM models
│   │   └── schemas.py                 # Pydantic request/response schemas
│   │
│   ├── migrations/
│   │   └── versions/                  # Alembic migration files
│   │
│   └── data/
│       ├── sources.yaml               # all 30+ regulatory sources defined here
│       └── events.yaml                # seed upcoming events for calendar
│
└── frontend/
    ├── package.json
    ├── tailwind.config.ts
    ├── tsconfig.json
    ├── next.config.ts
    ├── .env.local.example
    │
    ├── app/
    │   ├── layout.tsx                 # root layout: font loading, nav, footer
    │   ├── globals.css                # design tokens as CSS vars, base resets
    │   ├── page.tsx                   # / home — Layer 1 (beginner)
    │   ├── feed/
    │   │   └── page.tsx               # /feed — Layer 2 (crypto-aware)
    │   ├── briefings/
    │   │   └── [id]/
    │   │       └── page.tsx           # /briefings/[id] — Layer 3 (compliance)
    │   ├── calendar/
    │   │   └── page.tsx               # /calendar — events (all levels)
    │   ├── contradictions/
    │   │   └── page.tsx               # /contradictions — Layer 4 (analyst)
    │   └── sources/
    │       └── page.tsx               # /sources — Layer 5 (technical)
    │
    ├── components/
    │   ├── layout/
    │   │   ├── Navbar.tsx
    │   │   └── Footer.tsx
    │   ├── home/
    │   │   ├── LiveTicker.tsx         # the scrolling live change strip
    │   │   ├── JurisdictionGrid.tsx   # world map / country grid
    │   │   ├── TodayCard.tsx          # plain-English top story per jurisdiction
    │   │   └── EventsPreview.tsx      # upcoming 3 events strip
    │   ├── feed/
    │   │   ├── ChangeCard.tsx
    │   │   ├── FeedFilters.tsx
    │   │   └── ImpactBadge.tsx
    │   ├── briefing/
    │   │   ├── DiffPanel.tsx          # old vs new obligation, side by side
    │   │   ├── ProfileImpactCard.tsx  # per-profile impact block
    │   │   └── ContradictionAlert.tsx
    │   ├── calendar/
    │   │   ├── EventRow.tsx
    │   │   └── CalendarFilters.tsx
    │   ├── contradictions/
    │   │   └── ConflictRow.tsx
    │   ├── sources/
    │   │   ├── SourceRow.tsx
    │   │   └── CrawlButton.tsx
    │   └── ui/
    │       ├── JurisdictionBadge.tsx  # IN / EU / US etc with flag color
    │       ├── ImpactPill.tsx         # Critical / High / Medium / Low
    │       ├── ChangeTypePill.tsx     # Tightened / New Rule / Relaxed / Clarified
    │       ├── ProfileTag.tsx         # CEX / DeFi / Custodian icon+label
    │       ├── LiveDot.tsx            # pulsing indicator for live sources
    │       └── Skeleton.tsx           # loading states
    │
    ├── lib/
    │   ├── api.ts                     # all fetch calls to backend, typed
    │   ├── sse.ts                     # SSE hook
    │   ├── types.ts                   # TypeScript types mirroring backend schemas
    │   ├── tokens.ts                  # design tokens as JS constants
    │   └── utils.ts                   # date formatting, truncation, etc.
    │
    └── public/
        └── flags/                     # SVG country flags for jurisdiction badges
```

Nothing in this structure was generated by pattern-matching a tutorial. Every file exists because there is a specific thing it needs to do.

---

## 5. The Five Layers — Detailed Spec

### Layer 1 — Home `/` (Anyone)

**Job:** A person with zero crypto knowledge understands what changed in the world of crypto law today. No jargon survives this page.

**What it shows:**
- A live ticker strip at the very top — short, plain-English summaries of the most recent changes, scrolling left. "India tightened identity checks for crypto exchanges · EU suspended three exchanges without MiCA license · US SEC opened investigation into token X ·" Each item is a link to the briefing. This is the signature element of the whole site — it establishes liveness immediately.
- Below the ticker: one large "top story" card per jurisdiction (India, US, EU, UAE, Singapore, HK) written like a newspaper headline + 2-sentence explainer. No legal language. The word "VASP" does not appear on this page.
- An upcoming events strip: "Bitcoin halving countdown — 12 days" / "MiCA full enforcement — July 1" / "India FSB peer review — October". Three cards, visual countdown.
- A jurisdiction activity grid — countries as cards, color-coded green/amber/red by change frequency this month. Click any country → goes to `/feed?jurisdiction=IN`.
- A plain-English explainer block at the bottom: "What are we tracking? Who is this for? What do the colors mean?" Three questions, three short answers. No onboarding modal.

**What it does NOT show:** Impact levels, semantic diffs, Qdrant, agents, compliance language. None of it.

### Layer 2 — Change Feed `/feed` (Crypto-aware)

**Job:** Show all detected regulatory changes in a scannable, filterable list. User knows what an exchange is but isn't a lawyer.

**What it shows:**
- Filter bar: Jurisdiction (multi-select flag chips) | Profile (CEX / DeFi / Custodian toggle) | Impact (Critical → Low slider) | Date range
- Each change card: Jurisdiction badge + Regulator name + Date + Change type pill (Tightened / New Rule / Relaxed / Clarified / Removed) + one plain-English sentence of what changed + three profile impact dots (filled = affected, empty = not applicable) + "Read briefing" link
- Pagination or infinite scroll — 20 per page
- A sidebar showing change count by jurisdiction this month as a simple bar

### Layer 3 — Briefing Detail `/briefings/[id]` (Compliance professional)

**Job:** Understand precisely what changed legally, what your company needs to do about it, and whether it conflicts with other jurisdictions.

**What it shows:**
- Header: Source name + Jurisdiction badge + Regulator + Date detected + Effective date (if known) + Change type pill
- **The Diff Panel** — the centrepiece of this page. Two columns: left side shows "Before" in muted text, right side shows "After" in full-brightness text. Not a word diff — a semantic, human-written description of what the obligation was and what it now is. A small citation chip at the bottom of each column links to the original source URL.
- **Three Impact Cards** — one per profile. Each card: Profile icon (CEX / DeFi / Custodian) + Impact level badge + "Why this matters to you" (2-3 sentences specific to this profile type) + "What to do" (action item) + Deadline if known. If not applicable, the card says so clearly and explains why.
- **Contradiction alerts** — if this change conflicts with another jurisdiction's position on the same topic, a banner appears: "This conflicts with [SEC guidance from March 2026] — [brief description]" → link to `/contradictions`
- Related changes from the same source (last 3)

### Layer 4 — Contradictions `/contradictions` (Analyst)

**Job:** Surface every detected cross-jurisdiction conflict on the same regulatory topic.

**What it shows:**
- Filter by topic: Token Classification | AML/KYC | DeFi Exemption | Stablecoins | Custody Rules | Tax Treatment
- Each row: Topic pill | Jurisdiction A → Jurisdiction B | One sentence describing the conflict | Date detected | Link to each source briefing
- Expandable row: the two conflicting regulatory positions shown side by side, with source citations
- A count summary at top: "14 active conflicts detected across 8 topic areas"

### Layer 5 — Sources `/sources` (Technical / Recruiter)

**Job:** Show the full surveillance system — all sources, their live status, and the agent infrastructure behind each run.

**What it shows:**
- Table of all monitored sources: Country flag | Body | URL | Crawl frequency | Last crawled | Last changed | Status indicator (Live pulsing dot / Warning / Error)
- Per-row: "Crawl now" button (calls `POST /api/sources/{id}/crawl`, shows live spinner)
- Expandable row: last 5 change events for that source as a mini timeline
- A Langfuse trace link on each recent change: "View agent trace →" — opens Langfuse with the full run trace for that briefing
- System stats footer: total sources / total changes detected / agent runs today / avg diff latency

### Events Calendar `/calendar` (All levels)

**Job:** Show what's coming — scheduled regulatory deadlines, token events, governance votes.

**What it shows:**
- ForexFactory-style table: Date | Event | Jurisdiction | Impact level | What it means
- Color-coded impact rows: red = critical (like MiCA full enforcement deadline), amber = high, green = informational
- Filter by: Jurisdiction | Type (Regulatory deadline / Token event / Governance vote / Audit date)
- A month-view toggle (list and calendar grid)
- Each row expands to show: what this event means in plain English + which company profiles it affects

The events calendar is seeded manually at first (from `data/events.yaml`) and grows automatically as the diff agent detects effective dates in new regulatory documents and adds them to the calendar.

---

## 6. The Agent System (LangGraph)

### State

```python
# agents/state.py

from typing import TypedDict, Literal
from dataclasses import dataclass, field

class SentinelState(TypedDict):
    # What triggered this run
    source_id: str
    jurisdiction: str
    url: str
    run_id: str

    # Raw content from this crawl vs last crawl
    current_content: str
    previous_content: str
    current_hash: str
    previous_hash: str

    # Whether a meaningful change was detected
    has_changed: bool

    # Agent outputs, built up as the graph runs
    diff: "SemanticDiff | None"
    impacts: "dict[str, ImpactAssessment]"   # keyed "cex", "defi", "custodian"
    contradictions: "list[Contradiction]"

    # Routing and error
    status: Literal[
        "crawling", "diffing", "assessing",
        "finding_contradictions", "saving", "done", "no_change", "error"
    ]
    error: str | None


@dataclass
class SemanticDiff:
    what_changed: str
    old_obligation: str
    new_obligation: str
    change_type: Literal[
        "new_requirement", "tightened", "relaxed",
        "clarified", "removed", "new_definition"
    ]
    effective_date: str | None
    cited_passages: list[str]     # short excerpts from source, max 12 words each


@dataclass
class ImpactAssessment:
    profile: str                  # "cex" | "defi" | "custodian"
    level: Literal["critical", "high", "medium", "low", "not_applicable"]
    why_it_matters: str
    action_required: str
    deadline: str | None


@dataclass
class Contradiction:
    topic: str
    jurisdiction_a: str
    jurisdiction_b: str
    source_a_id: str
    source_b_id: str
    description: str
```

### Nodes

**`crawler_node`** (`agents/nodes/crawler.py`)
Calls `scraper.fetch(url)` to get clean markdown. Computes SHA-256 of the content. Calls `qdrant.get_previous(source_id)` to retrieve the last stored version. If hashes match, sets `has_changed = False` and routes to done. If different, passes both content versions to the diff node. No LLM calls in this node.

**`diff_node`** (`agents/nodes/differ.py`)
The most reasoning-intensive node — uses `claude-sonnet-4-6`. Given `previous_content` and `current_content`, the LLM is asked to produce a `SemanticDiff`. The prompt is specific: do not describe formatting changes, navigation updates, or date stamp changes. Only report changes to legal obligations, thresholds, definitions, timelines, or requirements. Output must be structured JSON matching `SemanticDiff`. If no meaningful legal change is found despite hash difference, sets `has_changed = False` and routes to done. This node is wrapped in a Langfuse span.

**`impact_node`** (`agents/nodes/impact.py`)
Uses `claude-haiku-4-5-20251001` — this is a classification task, not reasoning-heavy. Runs three times in parallel (one per profile) using LangGraph's parallel fan-out. Each call receives the `SemanticDiff` + a profile definition and returns an `ImpactAssessment`. The profile definitions live in `prompts.py` as static strings — CEX profile includes what a CEX is legally responsible for; DeFi profile includes the "fully decentralized" exemption logic; custodian profile covers reserve, segregation, and cyber requirements. All three calls are batched in a single parallel node execution.

**`contradiction_node`** (`agents/nodes/contradiction.py`)
Searches `qdrant` collection `change_events` for semantically similar changes from *other* jurisdictions on the same topic (using the `what_changed` text as the query vector). Returns top 5 candidates. Passes those candidates + the new diff to `claude-haiku-4-5-20251001` to determine: do any of these positions actually conflict with the new change? If yes, returns `Contradiction` objects. If no meaningful conflicts found, returns empty list. This node is what makes the intelligence layer — it is searching the memory of every past change to find conflicts.

**`finalizer_node`** (`agents/nodes/finalizer.py`)
Upserts new content to Qdrant `regulatory_documents` collection (marks old version `is_latest = False`). Inserts new vector to `change_events` collection. Writes `Briefing` record to Postgres. Writes any `Contradiction` records to Postgres. Emits SSE event to all listening frontend connections. Updates `sources.last_changed_at` in Postgres.

### Graph Edges

```python
# agents/graph.py

graph.add_edge(START, "crawler")
graph.add_conditional_edges(
    "crawler",
    lambda s: "diff" if s["has_changed"] else END,
)
graph.add_conditional_edges(
    "diff",
    lambda s: "impact" if s["has_changed"] else END,
)
graph.add_edge("impact", "contradiction")
graph.add_edge("contradiction", "finalizer")
graph.add_edge("finalizer", END)
```

### Prompts (`agents/prompts.py`)

Keep all prompts in one file. Version them with a comment showing the date they were last changed. Each prompt is a module-level constant — not generated inline. This makes them reviewable, cacheable, and testable in isolation.

Use Anthropic prompt caching on `diff_node` and `impact_node` system prompts — they're long and static. The cache hit rate after the first crawl cycle will be near 100%, cutting inference cost significantly.

---

## 7. Storage Design

### Qdrant — Two Collections

**`regulatory_documents`**
One point per source, updated on each change (old version `is_latest` set to False, new version inserted). The vector is an embedding of the full page content. The payload carries everything needed to reconstruct the diff without a DB call.

```python
{
  "id": "sha256_of_content",
  "vector": embed(content[:8000]),   # first 8K chars for embedding
  "payload": {
    "source_id": "fiu-india",
    "jurisdiction": "IN",
    "body": "FIU-IND",
    "url": "https://...",
    "content": "...",
    "content_hash": "sha256...",
    "scraped_at": "2026-08-05T10:00:00Z",
    "is_latest": True
  }
}
```

**`change_events`**
One point per detected change. The vector is an embedding of `what_changed` — this is what the contradiction node searches against.

```python
{
  "id": "uuid",
  "vector": embed(diff.what_changed),
  "payload": {
    "source_id": "fiu-india",
    "jurisdiction": "IN",
    "change_type": "tightened",
    "what_changed": "KYC threshold lowered from ₹50,000 to ₹10,000...",
    "briefing_id": "uuid",
    "detected_at": "2026-08-05T10:00:00Z"
  }
}
```

The contradiction node runs `qdrant.search("change_events", query_vector=embed(diff.what_changed), filter={"must_not": [{"key": "jurisdiction", "match": {"value": state["jurisdiction"]}}]}, limit=5)` — this finds semantically similar changes from *different* jurisdictions only.

### PostgreSQL — Three Tables

```sql
-- All monitored regulatory sources
CREATE TABLE sources (
    id              TEXT PRIMARY KEY,
    display_name    TEXT NOT NULL,
    jurisdiction    TEXT NOT NULL,
    regulator_body  TEXT NOT NULL,
    url             TEXT NOT NULL,
    crawl_every_hrs INTEGER NOT NULL DEFAULT 24,
    affects_cex     BOOLEAN DEFAULT TRUE,
    affects_defi    BOOLEAN DEFAULT FALSE,
    affects_custody BOOLEAN DEFAULT FALSE,
    is_active       BOOLEAN DEFAULT TRUE,
    last_crawled_at TIMESTAMPTZ,
    last_changed_at TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Every detected change + its full analysis
CREATE TABLE briefings (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id           TEXT REFERENCES sources(id),
    jurisdiction        TEXT NOT NULL,
    detected_at         TIMESTAMPTZ DEFAULT NOW(),
    effective_date      TEXT,
    change_type         TEXT NOT NULL,
    plain_summary       TEXT NOT NULL,   -- one sentence, jargon-free
    what_changed        TEXT NOT NULL,
    old_obligation      TEXT,
    new_obligation      TEXT,
    impact_cex          JSONB,
    impact_defi         JSONB,
    impact_custodian    JSONB,
    has_contradictions  BOOLEAN DEFAULT FALSE,
    langfuse_trace_url  TEXT,
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

-- Detected cross-jurisdiction conflicts
CREATE TABLE contradictions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    topic           TEXT NOT NULL,
    jurisdiction_a  TEXT NOT NULL,
    jurisdiction_b  TEXT NOT NULL,
    source_a_id     TEXT REFERENCES sources(id),
    source_b_id     TEXT REFERENCES sources(id),
    briefing_id     UUID REFERENCES briefings(id),
    description     TEXT NOT NULL,
    is_resolved     BOOLEAN DEFAULT FALSE,
    detected_at     TIMESTAMPTZ DEFAULT NOW()
);

-- Upcoming events (seeded + auto-populated from diff agent)
CREATE TABLE events (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title           TEXT NOT NULL,
    plain_summary   TEXT NOT NULL,
    jurisdiction    TEXT,
    event_type      TEXT NOT NULL,   -- "regulatory_deadline" | "token_event" | "governance" | "audit"
    impact_level    TEXT NOT NULL,
    event_date      DATE NOT NULL,
    source_url      TEXT,
    affects_cex     BOOLEAN DEFAULT FALSE,
    affects_defi    BOOLEAN DEFAULT FALSE,
    affects_custody BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 8. Regulatory Sources Registry

All 30+ sources live in `backend/data/sources.yaml`. The scheduler reads this at startup and registers a crawl job per source. To add a new source, edit this file — no code change needed.

```yaml
sources:

  # ── INDIA (highest change velocity — 6hr crawl on all) ──────────────────

  - id: in-fiu
    display_name: "FIU-IND — VASP Registration & AML Obligations"
    jurisdiction: IN
    regulator_body: FIU-IND
    url: "https://fiuindia.gov.in/files/VDA.html"
    crawl_every_hrs: 6
    affects_cex: true
    affects_defi: false
    affects_custody: true

  - id: in-sebi
    display_name: "SEBI — VDA & Token Securities Oversight"
    jurisdiction: IN
    regulator_body: SEBI
    url: "https://www.sebi.gov.in/press-releases/index.html"
    crawl_every_hrs: 6
    affects_cex: true
    affects_defi: true
    affects_custody: true

  - id: in-rbi
    display_name: "RBI — Crypto, CBDC & FEMA Press Releases"
    jurisdiction: IN
    regulator_body: RBI
    url: "https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx"
    crawl_every_hrs: 6
    affects_cex: true
    affects_defi: false
    affects_custody: false

  - id: in-mof
    display_name: "Ministry of Finance — VDA Tax Rules (30% / 1% TDS)"
    jurisdiction: IN
    regulator_body: MoF
    url: "https://www.incometaxindia.gov.in/pages/tax-on-virtual-digital-assets.aspx"
    crawl_every_hrs: 24
    affects_cex: true
    affects_defi: true
    affects_custody: true

  # ── UNITED STATES ────────────────────────────────────────────────────────

  - id: us-sec
    display_name: "SEC — Crypto Enforcement & Token Guidance"
    jurisdiction: US
    regulator_body: SEC
    url: "https://www.sec.gov/litigation/litreleases.shtml"
    crawl_every_hrs: 12
    affects_cex: true
    affects_defi: true
    affects_custody: false

  - id: us-cftc
    display_name: "CFTC — Crypto Commodity Rulings & DeFi Guidance"
    jurisdiction: US
    regulator_body: CFTC
    url: "https://www.cftc.gov/PressRoom/PressReleases/index.htm"
    crawl_every_hrs: 12
    affects_cex: true
    affects_defi: true
    affects_custody: false

  - id: us-fincen
    display_name: "FinCEN — AML/KYC for VASPs & Travel Rule"
    jurisdiction: US
    regulator_body: FinCEN
    url: "https://www.fincen.gov/resources/statutes-regulations/guidance"
    crawl_every_hrs: 24
    affects_cex: true
    affects_defi: false
    affects_custody: true

  - id: us-irs
    display_name: "IRS — Crypto Broker Reporting (Form 1099-DA)"
    jurisdiction: US
    regulator_body: IRS
    url: "https://www.irs.gov/businesses/corporations/digital-assets"
    crawl_every_hrs: 48
    affects_cex: true
    affects_defi: false
    affects_custody: true

  - id: us-dfs
    display_name: "NY DFS — BitLicense & Virtual Currency Guidance"
    jurisdiction: US
    regulator_body: NY DFS
    url: "https://www.dfs.ny.gov/virtual_currency_businesses"
    crawl_every_hrs: 48
    affects_cex: true
    affects_defi: false
    affects_custody: true

  # ── EUROPEAN UNION ────────────────────────────────────────────────────────

  - id: eu-esma
    display_name: "ESMA — MiCA CASP Authorization & Guidance"
    jurisdiction: EU
    regulator_body: ESMA
    url: "https://www.esma.europa.eu/esmas-activities/digital-finance-and-innovation/markets-crypto-assets-regulation-mica"
    crawl_every_hrs: 24
    affects_cex: true
    affects_defi: true
    affects_custody: true

  - id: eu-eba
    display_name: "EBA — Stablecoin & E-Money Token Rules (MiCA)"
    jurisdiction: EU
    regulator_body: EBA
    url: "https://www.eba.europa.eu/regulation-and-policy/crypto-assets"
    crawl_every_hrs: 24
    affects_cex: true
    affects_defi: false
    affects_custody: false

  - id: eu-dac8
    display_name: "EU DAC8 / CARF — Crypto Tax Reporting (live Jan 2026)"
    jurisdiction: EU
    regulator_body: EU Commission
    url: "https://taxation-customs.ec.europa.eu/taxation/good-governance-tax-matters/administrative-cooperation/dac8_en"
    crawl_every_hrs: 48
    affects_cex: true
    affects_defi: false
    affects_custody: true

  # ── UAE ──────────────────────────────────────────────────────────────────

  - id: uae-vara
    display_name: "VARA Dubai — Rulebook & Enforcement Notices"
    jurisdiction: UAE
    regulator_body: VARA
    url: "https://www.vara.ae/en/notices/"
    crawl_every_hrs: 24
    affects_cex: true
    affects_defi: false
    affects_custody: true

  - id: uae-adgm
    display_name: "ADGM FSRA — Abu Dhabi Crypto Framework"
    jurisdiction: UAE
    regulator_body: ADGM/FSRA
    url: "https://www.adgm.com/setting-up/financial-services/virtual-assets"
    crawl_every_hrs: 48
    affects_cex: true
    affects_defi: false
    affects_custody: true

  # ── SINGAPORE ────────────────────────────────────────────────────────────

  - id: sg-mas
    display_name: "MAS — DPT Services & MPI License"
    jurisdiction: SG
    regulator_body: MAS
    url: "https://www.mas.gov.sg/regulation/payment-services"
    crawl_every_hrs: 24
    affects_cex: true
    affects_defi: false
    affects_custody: true

  # ── HONG KONG ────────────────────────────────────────────────────────────

  - id: hk-sfc
    display_name: "SFC Hong Kong — VASP License & Stablecoin Rules"
    jurisdiction: HK
    regulator_body: SFC
    url: "https://www.sfc.hk/en/Regulatory-functions/Intermediaries/Licensing/Virtual-asset-trading-platforms"
    crawl_every_hrs: 24
    affects_cex: true
    affects_defi: false
    affects_custody: true

  # ── TIER 2 (48–72hr crawl) ───────────────────────────────────────────────

  - id: uk-fca
    display_name: "UK FCA — Crypto Asset Registration"
    jurisdiction: UK
    regulator_body: FCA
    url: "https://www.fca.org.uk/consumers/crypto-assets"
    crawl_every_hrs: 48
    affects_cex: true
    affects_defi: false
    affects_custody: false

  - id: jp-fsa
    display_name: "Japan FSA — JVCEA Rules & Stablecoin Framework"
    jurisdiction: JP
    regulator_body: FSA
    url: "https://www.fsa.go.jp/en/policy/virtual_currency/index.html"
    crawl_every_hrs: 72
    affects_cex: true
    affects_defi: false
    affects_custody: false

  - id: ch-finma
    display_name: "Switzerland FINMA — DLT Act & Token Classification"
    jurisdiction: CH
    regulator_body: FINMA
    url: "https://www.finma.ch/en/supervision/fintech/blockchain-and-icos/"
    crawl_every_hrs: 72
    affects_cex: true
    affects_defi: true
    affects_custody: false

  - id: kr-fsc
    display_name: "South Korea FSC — VAUPA Enforcement"
    jurisdiction: KR
    regulator_body: FSC
    url: "https://www.fsc.go.kr/eng/pr010101"
    crawl_every_hrs: 48
    affects_cex: true
    affects_defi: false
    affects_custody: false

  - id: au-asic
    display_name: "Australia ASIC — Crypto Licensing Consultation"
    jurisdiction: AU
    regulator_body: ASIC
    url: "https://asic.gov.au/regulatory-resources/digital-assets-and-crypto/"
    crawl_every_hrs: 48
    affects_cex: true
    affects_defi: false
    affects_custody: false
```

---

## 9. Events Calendar Seed (`data/events.yaml`)

Claude Code should populate this file with 20+ real upcoming events before the first deploy. Supplement with events auto-extracted by the diff agent (when it finds an effective date in a regulatory document, it creates an event record).

```yaml
events:
  - title: "MiCA Full Enforcement Deadline"
    plain_summary: "All crypto exchanges and wallet providers serving EU users must have MiCA authorization or cease operations."
    jurisdiction: EU
    event_type: regulatory_deadline
    impact_level: critical
    event_date: "2026-07-01"
    source_url: "https://www.esma.europa.eu/..."
    affects_cex: true
    affects_defi: true
    affects_custody: true

  - title: "India FSB Peer Review"
    plain_summary: "India undergoes Financial Stability Board review, expected to accelerate formal crypto regulatory framework."
    jurisdiction: IN
    event_type: regulatory_deadline
    impact_level: high
    event_date: "2026-10-01"
    affects_cex: true
    affects_defi: true
    affects_custody: true

  - title: "California DFAL Live (Crypto Exchange License)"
    plain_summary: "California's Digital Financial Assets Law requires all crypto exchanges to hold a DFAL license."
    jurisdiction: US
    event_type: regulatory_deadline
    impact_level: high
    event_date: "2026-07-01"
    affects_cex: true
    affects_defi: false
    affects_custody: false

  - title: "EU DAC8 / CARF Crypto Tax Reporting Active"
    plain_summary: "EU exchanges must now share customer transaction data with tax authorities across all EU member states."
    jurisdiction: EU
    event_type: regulatory_deadline
    impact_level: high
    event_date: "2026-01-01"
    affects_cex: true
    affects_defi: false
    affects_custody: true

  # Add 15+ more events before first deploy
```

---

## 10. Backend API Endpoints

```
GET  /api/health
GET  /api/briefings                     ?jurisdiction=IN&profile=cex&impact=critical&page=1
GET  /api/briefings/:id
GET  /api/briefings/latest              returns 6 most recent (one per top jurisdiction, for home page)
GET  /api/feed                          ?jurisdiction=IN,EU&page=1  (change feed)
GET  /api/contradictions                ?topic=token_classification
GET  /api/calendar                      ?jurisdiction=IN&type=regulatory_deadline
GET  /api/sources                       all sources with live status
POST /api/sources/:id/crawl             manual crawl trigger
GET  /api/stream                        SSE — emits briefing events as detected
GET  /api/stats                         dashboard stats for home page
```

### SSE Event Shape

The `/api/stream` endpoint emits JSON events. The frontend `LiveTicker` and dashboard listen to this.

```json
{
  "event": "new_briefing",
  "data": {
    "id": "uuid",
    "jurisdiction": "IN",
    "regulator": "FIU-IND",
    "plain_summary": "India tightened KYC threshold for crypto exchanges",
    "impact_level": "critical",
    "change_type": "tightened",
    "detected_at": "2026-08-05T10:23:00Z"
  }
}
```

---

## 11. Frontend Design

### Concept

CryptoSentinel is a surveillance system for crypto law. The aesthetic should feel like a live intelligence terminal — purposeful, dark, information-dense on deeper pages, clean and readable on the surface. The design must avoid two common traps: the generic crypto site (neon green on black, aggressive gradients, rotating 3D coins) and the generic SaaS dashboard (white cards, blue accent, Tailwind defaults).

The approach: **dark ground, controlled color, geographic anchoring, motion only where it serves the data.**

### Design Tokens (put in `globals.css` as CSS variables AND in `lib/tokens.ts` as JS constants)

```css
/* Color */
--color-ground:     #080C14;   /* page background — near black with blue undertone */
--color-surface:    #0F1623;   /* card / panel background */
--color-surface-2:  #161E2E;   /* elevated panels, hover states */
--color-border:     #1E2D42;   /* all borders */
--color-mist:       #8899AA;   /* secondary text, labels */
--color-text:       #D4E0EE;   /* primary text */
--color-bright:     #F0F6FF;   /* headings, emphasis */

/* Signal colors — used sparingly, each has one job */
--color-live:       #3B9EFF;   /* active / live indicators, links, jurisdiction pills */
--color-critical:   #EF4444;   /* critical impact, error states */
--color-high:       #F97316;   /* high impact */
--color-medium:     #EAB308;   /* medium impact */
--color-low:        #22C55E;   /* low impact, success, no-change */
--color-tightened:  #EF4444;   /* change type: tightened = bad */
--color-relaxed:    #22C55E;   /* change type: relaxed = good */
--color-new:        #3B9EFF;   /* change type: new rule */
--color-clarified:  #8B5CF6;   /* change type: clarified */

/* Typography */
--font-display:  'Syne', sans-serif;       /* headings only — geometric, slightly unusual */
--font-body:     'Inter', sans-serif;       /* all body text */
--font-mono:     'JetBrains Mono', mono;   /* hashes, IDs, source URLs, timestamps */

/* Spacing scale — use these, not arbitrary values */
--space-1: 4px;   --space-2: 8px;   --space-3: 12px;
--space-4: 16px;  --space-6: 24px;  --space-8: 32px;
--space-12: 48px; --space-16: 64px;

/* Border radius */
--radius-sm: 4px;
--radius-md: 8px;
--radius-lg: 12px;
```

**Why Syne for display:** It's geometric and slightly angular — fitting for a surveillance/intelligence tool. It's not a default choice (not Inter, not Space Grotesk, not Clash Display). Used only for H1 and H2 headings, at large sizes — maximum 6 uses across the whole site.

**Why the palette works:** The blue undertone in the ground (`#080C14`) is the single unusual choice — it references the blue of screens, satellite imagery, global tracking. Every accent color has a single semantic job. Nothing decorates.

### Jurisdiction Badge Colors

Each jurisdiction gets a fixed accent color used consistently across the site:

```
IN  →  #FF9933  (India saffron)
US  →  #3B9EFF  (cool blue)
EU  →  #003399  (EU flag blue, lightened to #4A6FFF for dark bg)
UAE →  #00732F  (UAE green, lightened to #22C55E)
SG  →  #EF4444  (Singapore red)
HK  →  #EF4444  (HK red — same family as SG)
UK  →  #C41E3A  (union red)
JP  →  #BC002D  (Japanese red)
CH  →  #FF0000  (Swiss red, muted to #E05252)
KR  →  #CD2E3A  (Korean red, muted)
AU  →  #00843D  (Australian green)
```

### The Signature Element — The Live Ticker

The top of the home page is a horizontal scrolling strip, one line tall, that shows the latest regulatory changes as they arrive via SSE. Each item: `[🇮🇳 CRITICAL]  India FIU-IND raised KYC reporting threshold — 2 min ago  ·`. Items are separated by a centered dot. The strip scrolls continuously leftward at 40px/second, pauses on hover (respects `prefers-reduced-motion`). New items prepend to the left as SSE events arrive — they animate in with a brief flash of `--color-live` on the background.

This is the one place motion is used deliberately. Nothing else on the page moves unless the user acts.

### Home Page Layout

```
┌────────────────────────────────────────────────────────┐
│ [LIVE TICKER — scrolling regulatory changes strip]      │
├────────────────────────────────────────────────────────┤
│ Navbar: CryptoSentinel logo | Feed | Calendar |         │
│         Contradictions | Sources                        │
├────────────────────────────────────────────────────────┤
│                                                         │
│  "Crypto regulation, translated."          [stat: 147  │
│  Track every rule change. Understand        changes    │
│  what it means for you.                     this month]│
│                                                         │
├────────────────────────────────────────────────────────┤
│  TODAY'S CHANGES — plain English, one card per country  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│  │ 🇮🇳 India │ │ 🇺🇸 US   │ │ 🇪🇺 EU   │ │ 🇦🇪 UAE  │  │
│  │ FIU-IND  │ │ SEC      │ │ ESMA     │ │ VARA     │  │
│  │ tightened│ │ charged  │ │ issued   │ │ fined 3  │  │
│  │ KYC rules│ │ exchange │ │ MiCA     │ │ platforms│  │
│  │ [Read →] │ │ [Read →] │ │ [Read →] │ │ [Read →] │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘  │
├────────────────────────────────────────────────────────┤
│  UPCOMING — what you need to prepare for               │
│  🔴 Jul 1  MiCA full enforcement — EU                  │
│  🟡 Oct    India FSB peer review                       │
│  🟢 Dec    Japan FSA annual JVCEA review               │
│                              [See full calendar →]      │
├────────────────────────────────────────────────────────┤
│  WORLD ACTIVITY — click a country to see its changes   │
│  [Jurisdiction grid — 12 countries, color by activity] │
├────────────────────────────────────────────────────────┤
│  WHAT IS THIS?                                         │
│  Q: What are we tracking?  A: ...                      │
│  Q: Who is this for?       A: ...                      │
│  Q: What do the colors mean? A: ...                    │
└────────────────────────────────────────────────────────┘
```

### Writing Rules for the UI

These apply to every page, every component:

- Never use "VASP", "CASP", "MPI", "DPT" on Layer 1 without a parenthetical explanation in plain English
- Change type plain-English equivalents: "tightened" → "stricter rules", "new_requirement" → "new rule added", "relaxed" → "rules eased", "removed" → "rule removed", "clarified" → "rules clarified"
- Impact level plain-English: "critical" → "Act now", "high" → "Review soon", "medium" → "Worth knowing", "low" → "Minor change"
- Every empty state is an invitation: "No changes detected in the last 7 days for this jurisdiction. It's either quiet or we haven't caught it yet."
- Every error is specific: not "Something went wrong" but "Couldn't reach FIU-IND — last successful crawl was 3 hours ago."

---

## 12. Manual Setup Steps Claude Code Will Stop For

Claude Code will not generate API keys or create accounts. At each of the following, it will print a numbered checklist and wait for confirmation:

**Stop 1 — Before Phase 1:**
```
MANUAL SETUP REQUIRED — do these before continuing:

1. Create a free Qdrant Cloud account at cloud.qdrant.io
   → Create a cluster (free tier is fine)
   → Copy the cluster URL and API key
   → Add to backend/.env:
       QDRANT_URL=https://your-cluster.qdrant.io
       QDRANT_API_KEY=your-key

2. Create a free Supabase project at supabase.com
   → Copy the database connection string (Settings → Database → Connection string → URI)
   → Add to backend/.env:
       DATABASE_URL=postgresql://postgres:password@...

3. Get an Anthropic API key at console.anthropic.com
   → Add to backend/.env:
       ANTHROPIC_API_KEY=sk-ant-...

4. Get a Firecrawl API key at firecrawl.dev (free: 500 credits)
   → Add to backend/.env:
       FIRECRAWL_API_KEY=fc-...

5. Create a Langfuse account at cloud.langfuse.com
   → Create a project
   → Copy public key and secret key
   → Add to backend/.env:
       LANGFUSE_PUBLIC_KEY=pk-lf-...
       LANGFUSE_SECRET_KEY=sk-lf-...

6. (Optional for better embeddings) Get a Voyage AI key at voyageai.com (free tier available)
   → Add to backend/.env:
       VOYAGE_API_KEY=pa-...

Reply "done" when all keys are added and I'll continue.
```

**Stop 2 — Before Phase 5 (historical bootstrap):**
```
MANUAL STEP REQUIRED:

The historical data bootstrap script is ready at scripts/bootstrap_history.py.
Run it from the backend directory:

  cd backend
  python scripts/bootstrap_history.py

This will:
- Pull 24 months of snapshots from the Wayback Machine for the top 6 sources
- Run each adjacent snapshot pair through the diff agent
- Populate your database with real historical change data

It takes about 15-20 minutes and costs roughly $0.30 in API calls.
Watch the logs — it will print each change it finds.

Reply "done" when it finishes and I'll continue with the frontend.
```

**Stop 3 — Before Phase 8 (deploy):**
```
MANUAL SETUP REQUIRED — deployment:

Backend → Railway:
1. Go to railway.app → New Project → Deploy from GitHub repo
2. Set root directory to "backend"
3. Add all env vars from backend/.env to Railway's environment variables
4. Railway will auto-detect the Dockerfile and deploy
5. Copy the generated Railway URL

Frontend → Vercel:
1. Go to vercel.com → New Project → Import GitHub repo
2. Set root directory to "frontend"
3. Add env var: NEXT_PUBLIC_API_URL=https://your-railway-url
4. Deploy

Reply with both URLs when ready and I'll run the post-deploy verification.
```

---

## 13. Build Sequence

Each phase has a clear done condition. Do not move to the next phase until the done condition is met.

**Phase 0 — Foundation**
Scaffold both apps. `backend/main.py` starts with no errors. `GET /api/health` returns `{"status": "ok"}`. Next.js `npm run dev` starts with no errors. The two apps can talk to each other (CORS configured). Done: health check passes end-to-end.

**Phase 1 — Accounts and config** *(STOP 1 here)*
After developer confirms keys are in `.env`: verify each connection individually. Qdrant client connects and creates both collections. Postgres connects and Alembic migrations run. Langfuse SDK initializes. Firecrawl SDK initializes. Done: a script `scripts/verify_connections.py` prints "All connections OK".

**Phase 2 — Source registry and scraper**
Load `sources.yaml` into Postgres `sources` table on startup. Build `scraper.py` — Firecrawl for JS-heavy pages, `requests` + `BeautifulSoup` for plain HTML. Test against 5 real source URLs. Verify clean markdown comes back. Compute SHA-256 hash. Store first snapshot in Qdrant. Done: `scripts/test_scraper.py` successfully fetches and stores 5 sources with no errors.

**Phase 3 — Diff agent**
Build `diff_node` in complete isolation. Write a test that feeds it two manually edited versions of a real regulatory page (change one number, add one sentence). Verify it produces a `SemanticDiff` with the correct `change_type` and coherent `what_changed` text. Tune the prompt until it reliably ignores cosmetic changes (navigation updates, date stamps). Done: 5 test pairs all produce correct diffs.

**Phase 4 — Impact and contradiction agents**
Build `impact_node`. Test each profile independently. Verify the CEX and custodian profiles produce materially different assessments for the same diff. Build `contradiction_node`. Seed Qdrant manually with two known conflicting changes (SEC ETH security ruling + CFTC ETH commodity ruling). Verify the contradiction node finds and describes the conflict. Done: end-to-end agent graph runs successfully on a test input.

**Phase 5 — Scheduler and full pipeline**
Wire APScheduler. Run a manual crawl of 3 real sources. Verify the full pipeline: crawl → diff → impact → contradiction → Postgres + Qdrant → SSE emission. Check Langfuse — a full trace with child spans for each node should appear. Done: 3 real sources crawled, briefings visible in Postgres, trace visible in Langfuse. *(STOP 2 — historical bootstrap here)*

**Phase 6 — Backend API**
All endpoints implemented and returning correct data. SSE stream tested with `curl`. Done: every endpoint returns correct data when queried manually.

**Phase 7 — Home page and live ticker**
The home page with live ticker, jurisdiction grid, today's cards, events preview. SSE connected. Ticker scrolls. Done: home page renders real data from the backend.

**Phase 8 — Feed and briefing detail**
`/feed` with filters. `/briefings/[id]` with diff panel, impact cards, contradiction alerts. Done: full click-through from home → feed → briefing detail works with real data.

**Phase 9 — Calendar, contradictions, sources pages**
All three remaining pages. CrawlButton functional. Done: all five layers of the site are navigable.

**Phase 10 — Design pass**
Apply all design tokens precisely. Check every page for typographic consistency, spacing correctness, color semantic accuracy. Responsive down to 375px. Verify `prefers-reduced-motion` stops the ticker animation. Done: visual review of all pages on desktop and mobile.

**Phase 11 — Deploy** *(STOP 3 here)*
After developer confirms Railway and Vercel URLs: run post-deploy verification. Trigger a manual crawl via the deployed API. Verify the briefing appears in the live UI. Done: live URL accessible, real data flowing, Langfuse traces visible.

**Phase 12 — README**
Architecture diagram. Setup instructions. Eval methodology section. Screenshot of each of the five layers. Demo script. Done: README covers everything a technical recruiter needs to evaluate the project.

---

## 14. Evaluation Methodology (for README)

Put this in the README — it is a strong signal that you understand agentic AI quality, not just building it.

**Diff accuracy:** Select 10 known regulatory changes with documented before/after text (e.g., India's 1% TDS introduction July 2022, MiCA transitional period changes, FIU-IND VASP registration requirement additions). Run each through the diff agent. Score: did `what_changed` correctly identify the change? Did `change_type` classify correctly? Target: 8/10.

**Impact relevance:** For the same 10 changes, verify the per-profile impact assessments identify the correct compliance area and correct impact level. Target: a KYC rule change should always be Critical for CEX, Not Applicable for fully decentralized DeFi.

**Contradiction recall:** Seed the corpus with 5 known cross-jurisdiction conflicts (SEC vs CFTC on ETH; India SEBI vs RBI on token oversight; MiCA DeFi exemption vs SEC's no-exemption stance). Verify the contradiction agent surfaces at least 4/5.

**Noise suppression:** Scrape the same page twice within 1 minute (content identical). Verify no diff event fires. Scrape the same page with only the navigation updated. Verify no diff event fires (the diff node should recognize cosmetic changes).

All eval runs are logged as Langfuse traces, so results are reproducible and linkable.

---

## 15. Stretch Goals (build after everything else works)

- Email digest: daily summary email per subscribed profile type
- Natural language search: "show me all DeFi-relevant changes in India since January"
- Regulatory confidence map: heat map showing how stable each jurisdiction's rules are (high change frequency = low confidence)
- Alert thresholds: user sets "notify me when any Critical change appears for CEX in India"
- Multi-language summaries: plain-English summaries auto-translated to Hindi, Arabic, Mandarin for the relevant jurisdictions

---

## 16. What Makes This Project Worth Hiring For

When you demo this, the conversation you want to have is:

"The scraper and scheduler are plumbing — straightforward engineering. The interesting parts are the three agent nodes. The diff node has to understand that changing '₹50,000' to '₹10,000' in a compliance threshold is not the same kind of change as updating a copyright year. The impact node has to know why a DeFi protocol with no identifiable operator is genuinely exempt from a rule that would be critical for a centralized exchange. The contradiction node has to search a vector database of past changes and reason about whether two regulatory positions from different countries actually conflict on the same legal question, or just use similar language about different things. Those are hard problems. The agents solve them, and Langfuse shows you exactly how."

That's the story. Every technical decision in this brief exists to support that story.
