"""
Runs the complete LangGraph pipeline (crawl -> diff -> impact ->
contradiction -> finalizer) end to end against 3 real sources from the
registry. This is the Phase 5 checkpoint from the build brief.

Waiting for a real regulatory change to happen on demand isn't
practical, so this script seeds a manufactured "previous version" of
each source's content into Qdrant and mocks the live fetch to return a
crafted "current version" with one real legal change in it. Everything
downstream of that — the diff, impact, and contradiction LLM calls,
the Postgres writes, the Qdrant writes, the SSE publish, the Langfuse
trace — is the real thing, not mocked.

    cd backend
    python scripts/test_full_pipeline.py
"""

import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

sys.stdout.reconfigure(errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text  # noqa: E402

from agents.graph import run_pipeline  # noqa: E402
from services.database import engine  # noqa: E402
from services.qdrant import upsert_change_event, upsert_document  # noqa: E402

CASES = [
    {
        "source": {"id": "in-rbi", "jurisdiction": "IN", "regulator_body": "RBI", "url": "https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx"},
        "previous": "RBI Press Release\n\nRegulated entities must verify customer identity for crypto-asset transactions exceeding Rs. 50,000 per day, per existing KYC Master Directions.",
        "current": "RBI Press Release\n\nRegulated entities must verify customer identity for crypto-asset transactions exceeding Rs. 10,000 per day, per updated KYC Master Directions effective 2026-09-01.",
    },
    {
        "source": {"id": "us-sec", "jurisdiction": "US", "regulator_body": "SEC", "url": "https://www.sec.gov/litigation/litreleases.shtml"},
        "previous": "SEC Framework for Digital Asset Analysis\n\nThe classification of Ether (ETH) under securities law has not been formally resolved by the Commission.",
        "current": "SEC Framework for Digital Asset Analysis\n\nThe Commission has determined that Ether (ETH) qualifies as a security under the Howey test and must be registered accordingly.",
    },
    {
        "source": {"id": "us-fincen", "jurisdiction": "US", "regulator_body": "FinCEN", "url": "https://www.fincen.gov/resources/statutes-regulations/guidance"},
        "previous": "FinCEN Guidance on Virtual Asset Service Providers\n\nVASPs must maintain transaction records for five years.",
        "current": "FinCEN Guidance on Virtual Asset Service Providers\n\nVASPs must maintain transaction records for five years. Effective 2026-10-01, VASPs must also transmit originator and beneficiary information for transfers exceeding $1,000 under the Travel Rule.",
    },
]


def seed_previous_versions() -> None:
    now = datetime.now(timezone.utc).isoformat()
    for i, case in enumerate(CASES):
        if i > 0:
            time.sleep(22)  # Voyage free tier: 3 embeddings/minute
        s = case["source"]
        upsert_document(
            source_id=s["id"], jurisdiction=s["jurisdiction"], body=s["regulator_body"],
            url=s["url"], content=case["previous"], scraped_at=now,
        )

    # Also plant the EU counter-position so us-sec's ETH ruling has a real
    # contradiction to find, same as the isolated contradiction_node test.
    time.sleep(22)
    upsert_change_event(
        source_id="eu-esma", jurisdiction="EU", change_type="new_definition",
        what_changed="ESMA clarified that Ether (ETH) is not a financial instrument or security under MiCA.",
        briefing_id="pipeline-test-eu-eth", detected_at=now,
    )


def briefing_count() -> int:
    with engine.connect() as conn:
        return conn.execute(text("SELECT COUNT(*) FROM briefings")).scalar()


def main() -> None:
    print("Seeding manufactured 'previous' versions into Qdrant...")
    seed_previous_versions()

    before_count = briefing_count()
    print(f"\nBriefings in Postgres before run: {before_count}")

    for i, case in enumerate(CASES):
        s = case["source"]
        print(f"\n{'=' * 60}\n[{i + 1}/{len(CASES)}] {s['id']}\n{'=' * 60}")

        with patch("agents.nodes.crawler.fetch", return_value=case["current"]):
            result = run_pipeline(s)

        print(f"  status: {result['status']}")
        if result.get("diff"):
            print(f"  change_type: {result['diff'].change_type}")
            print(f"  what_changed: {result['diff'].what_changed}")
        if result.get("contradictions"):
            for c in result["contradictions"]:
                print(f"  CONTRADICTION: {c.jurisdiction_a} vs {c.jurisdiction_b} — {c.description}")

        if i < len(CASES) - 1:
            time.sleep(22)  # keep Voyage's embed calls (finalizer + next case's crawl) spaced out

    after_count = briefing_count()
    print(f"\nBriefings in Postgres after run: {after_count} (expected {before_count + len(CASES)})")

    with engine.connect() as conn:
        trace_urls = conn.execute(
            text("SELECT source_id, langfuse_trace_url FROM briefings ORDER BY created_at DESC LIMIT :n"),
            {"n": len(CASES)},
        ).fetchall()
    print("\nLangfuse traces (open these to confirm child spans for each node):")
    for source_id, url in trace_urls:
        print(f"  {source_id}: {url}")

    if after_count != before_count + len(CASES):
        print("\nFAIL: expected one new briefing per case")
        sys.exit(1)

    print("\nPASS: full pipeline produced a briefing for all 3 sources.")


if __name__ == "__main__":
    main()
