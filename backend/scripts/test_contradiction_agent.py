"""
Seeds Qdrant with a known cross-jurisdiction conflict (a US ruling that
ETH is a security vs an EU position that it is not) plus an unrelated
distractor event, then verifies contradiction_node finds and correctly
describes the real conflict — and doesn't invent one out of the
distractor. Second half of the Phase 4 checkpoint.

Note: the brief's own contradiction filter excludes candidates from the
SAME jurisdiction as the new change (see services/qdrant.py
search_other_jurisdictions), so this test uses a genuinely
cross-country pair rather than same-country agencies like SEC vs CFTC.

    cd backend
    python scripts/test_contradiction_agent.py
"""

import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

sys.stdout.reconfigure(errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from services.qdrant import ensure_collections, get_client, CHANGE_EVENTS, upsert_change_event  # noqa: E402
from qdrant_client.http import models as qm  # noqa: E402
from agents.nodes.contradiction import find_contradictions  # noqa: E402
from agents.state import SemanticDiff  # noqa: E402

TEST_BRIEFING_PREFIX = "contradiction-test-"


def seed() -> None:
    ensure_collections()
    now = datetime.now(timezone.utc).isoformat()

    # The conflicting EU position — planted so the new US change can find it.
    upsert_change_event(
        source_id="eu-esma",
        jurisdiction="EU",
        change_type="new_definition",
        what_changed="ESMA clarified that Ether (ETH) is not a financial instrument or security under MiCA and does not require securities registration.",
        briefing_id=f"{TEST_BRIEFING_PREFIX}eu-eth",
        detected_at=now,
    )
    time.sleep(22)  # Voyage free tier: 3 requests/minute

    # An unrelated distractor from a third jurisdiction — should NOT be flagged.
    upsert_change_event(
        source_id="sg-mas",
        jurisdiction="SG",
        change_type="tightened",
        what_changed="MAS tightened reserve requirements for licensed stablecoin issuers under the Payment Services Act.",
        briefing_id=f"{TEST_BRIEFING_PREFIX}sg-stablecoin",
        detected_at=now,
    )
    time.sleep(22)


def cleanup() -> None:
    client = get_client()
    for source_id in ("eu-esma", "sg-mas"):
        client.delete(
            collection_name=CHANGE_EVENTS,
            points_selector=qm.Filter(must=[qm.FieldCondition(key="source_id", match=qm.MatchValue(value=source_id))]),
        )


def main() -> None:
    seed()

    new_diff = SemanticDiff(
        what_changed="The SEC ruled that Ethereum (ETH) qualifies as a security under the Howey test and must be registered accordingly.",
        old_obligation="ETH's classification under securities law was previously unresolved.",
        new_obligation="ETH is classified as a security and issuers/exchanges must treat it as such.",
        change_type="new_definition",
        effective_date=None,
    )

    contradictions = find_contradictions(jurisdiction="US", source_id="us-sec", diff=new_diff)

    print(f"\nFound {len(contradictions)} contradiction(s):")
    for c in contradictions:
        print(f"  [{c.topic}] {c.jurisdiction_a} vs {c.jurisdiction_b}: {c.description}")

    found_eu_conflict = any(c.jurisdiction_b == "EU" for c in contradictions)
    no_sg_false_positive = not any(c.jurisdiction_b == "SG" for c in contradictions)

    print("\n--- checks ---")
    print(f"Found the real EU/US ETH conflict: {found_eu_conflict}")
    print(f"Did not flag the unrelated SG distractor: {no_sg_false_positive}")

    if not (found_eu_conflict and no_sg_false_positive):
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    finally:
        print("\ncleaning up test data...")
        cleanup()
