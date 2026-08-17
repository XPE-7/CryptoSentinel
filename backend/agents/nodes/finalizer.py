"""
finalizer_node — the only node that writes anything durable. By the time
we get here, has_changed is True and diff/impacts/contradictions are all
populated, so this node's only job is persistence and notification:

  1. Store the new document version in Qdrant (old version -> not latest)
  2. Store the change event vector in Qdrant (what contradiction search runs against)
  3. Write the Briefing row to Postgres
  4. Write any Contradiction rows to Postgres
  5. Bump sources.last_changed_at
  6. Publish an SSE event for anyone listening on the live feed
"""

import dataclasses
from datetime import datetime, timezone

from langfuse.decorators import langfuse_context, observe

from services.database import SessionLocal
from services.events import publish
from services.qdrant import upsert_change_event, upsert_document
from models.db import Briefing, Contradiction as ContradictionRow, Source
from agents.state import SentinelState

# Plain-English one-liners for the SSE ticker and the /feed page, per the
# build brief's writing rules — nobody outside this file should have to
# know what a "change_type" enum value means.
PLAIN_CHANGE_TYPE = {
    "tightened": "tightened rules",
    "new_requirement": "added a new rule",
    "relaxed": "eased rules",
    "removed": "removed a rule",
    "clarified": "clarified rules",
    "new_definition": "redefined a key term",
}


def _overall_impact_level(impacts) -> str:
    """The SSE ticker needs one headline level — take the most severe of the three."""
    order = ["critical", "high", "medium", "low", "not_applicable"]
    levels = [impacts[p].level for p in ("cex", "defi", "custodian")]
    for level in order:
        if level in levels:
            return level
    return "low"


@observe(name="finalizer_node")
def finalizer_node(state: SentinelState) -> SentinelState:
    diff = state["diff"]
    now = datetime.now(timezone.utc)
    now_iso = now.isoformat()

    upsert_document(
        source_id=state["source_id"],
        jurisdiction=state["jurisdiction"],
        body=state["regulator_body"],
        url=state["url"],
        content=state["current_content"],
        scraped_at=now_iso,
    )

    db = SessionLocal()
    try:
        impacts = state["impacts"]
        briefing = Briefing(
            source_id=state["source_id"],
            jurisdiction=state["jurisdiction"],
            detected_at=now,
            effective_date=diff.effective_date,
            change_type=diff.change_type,
            plain_summary=diff.what_changed,
            what_changed=diff.what_changed,
            old_obligation=diff.old_obligation,
            new_obligation=diff.new_obligation,
            impact_cex=dataclasses.asdict(impacts["cex"]),
            impact_defi=dataclasses.asdict(impacts["defi"]),
            impact_custodian=dataclasses.asdict(impacts["custodian"]),
            has_contradictions=len(state["contradictions"]) > 0,
            langfuse_trace_url=langfuse_context.get_current_trace_url(),
        )
        db.add(briefing)
        db.flush()  # populates briefing.id before we reference it below

        upsert_change_event(
            source_id=state["source_id"],
            jurisdiction=state["jurisdiction"],
            change_type=diff.change_type,
            what_changed=diff.what_changed,
            briefing_id=str(briefing.id),
            detected_at=now_iso,
        )

        for c in state["contradictions"]:
            db.add(ContradictionRow(
                topic=c.topic,
                jurisdiction_a=c.jurisdiction_a,
                jurisdiction_b=c.jurisdiction_b,
                source_a_id=c.source_a_id,
                source_b_id=c.source_b_id,
                briefing_id=briefing.id,
                description=c.description,
            ))

        source = db.get(Source, state["source_id"])
        if source:
            source.last_changed_at = now
            source.last_crawled_at = now
            source.last_crawl_error = None

        db.commit()

        publish("new_briefing", {
            "id": str(briefing.id),
            "source_id": state["source_id"],
            "jurisdiction": state["jurisdiction"],
            "regulator": state["regulator_body"],
            "plain_summary": diff.what_changed,
            "impact_level": _overall_impact_level(impacts),
            "change_type": diff.change_type,
            "change_type_plain": PLAIN_CHANGE_TYPE.get(diff.change_type, diff.change_type),
            "detected_at": now_iso,
        })

        return {**state, "status": "done"}
    finally:
        db.close()
