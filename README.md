# CryptoSentinel

Crypto regulation changes constantly, across a dozen different regulators, and almost none of them agree with each other. CryptoSentinel watches the primary sources — SEC, FCA, MAS, RBI, FINMA, and 17 others — and turns raw regulatory text into something a person can actually use: what changed, whether it matters to you, and whether two countries are now telling you contradictory things.

Live at **[crypto-sentinel-orcin.vercel.app](https://crypto-sentinel-orcin.vercel.app)**. A short visual overview is in [`docs/CryptoSentinel-Overview.pdf`](docs/CryptoSentinel-Overview.pdf).

## What it actually does

Most "regulatory tracking" tools are just RSS feeds with a search bar. This one reads the actual before/after text of a regulator's page and decides, the way an analyst would, whether anything legally meaningful happened — a new requirement, a changed threshold, a loosened rule — versus a nav bar update or a date stamp. Cosmetic changes get thrown away automatically instead of cluttering the feed.

When something real does change, it gets assessed three separate ways — for a centralized exchange, a DeFi protocol, and a custodian — because the same rule can be a five-alarm fire for one and completely irrelevant to another. It also gets checked against everything the system has seen before, so if the US calls a token a security while the EU just said the opposite for the same token, that contradiction surfaces on its own instead of staying buried in two separate PDFs nobody cross-referenced.

There's also a calendar — not just regulatory deadlines, but the token unlocks, options expiries, and macro releases (CPI, NFP, FOMC) that actually move crypto markets, laid out the way a trader's economic calendar looks rather than a generic list of dates.

## How it's built

**Backend** — FastAPI, with the actual detection logic running as a small pipeline of LangGraph nodes:

```
crawl source → did it change? → what changed, legally? → who does it affect? → does it contradict anything? → done
```

A crawl that finds nothing, or a diff that turns out to be cosmetic, short-circuits early — the expensive reasoning steps only run on changes that turned out to be real. Each source is scraped with a plain HTTP request first, falling back to a real headless browser for the handful of sites that need JavaScript to render, so the whole thing runs without needing a paid scraping service.

The reasoning itself runs on Gemini's free tier. Past changes are embedded and stored in Qdrant, which is what makes the contradiction-detection possible — a new change gets compared against the semantic memory of every past one, not just a keyword match. Everything is traced through Langfuse, so every decision the pipeline makes is inspectable after the fact, not a black box.

**Frontend** — Next.js 14, App Router, TypeScript, Tailwind. No component library — the dark, dense, terminal-adjacent look is hand-built to fit a product about reading dense legal text quickly, not a generic admin dashboard theme.

**Data** — Postgres (via Supabase) for structured records, Qdrant for vector search, both free tier.

## Running it yourself

You'll need Python 3.12+, Node 18+, and free accounts with Qdrant, Supabase, and Google AI Studio at minimum (Langfuse, Voyage, and Firecrawl are optional — the app degrades gracefully without them).

**Backend:**

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
playwright install chromium

cp .env.example .env           # then fill in your own keys
uvicorn main:app --reload
```

**Frontend**, in a separate terminal:

```bash
cd frontend
npm install
cp .env.local.example .env.local   # point it at your backend's URL
npm run dev
```

Open `http://localhost:3000`. The backend syncs its source list and starts crawling on its own the first time it boots — no seed script to run by hand.

## Deploying

The backend ships with a `Dockerfile` because it needs to run a real headless browser, which rules out most serverless hosts. It's currently running on Render's free tier (backend) and Vercel (frontend) — see `backend/Dockerfile` for the container setup if you're deploying elsewhere.

## A note on scope

This tracks the jurisdictions and sources that mattered most while building it — it's not exhaustive, and regulatory sites occasionally restructure their pages in ways that need a source-config update to keep parsing correctly. If a source starts showing stale data on the Sources page, that's usually why.
