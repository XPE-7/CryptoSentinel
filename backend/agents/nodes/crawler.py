"""
crawler_node — fetches the source, hashes it, and compares against
whatever we last stored. No LLM calls here; this is pure plumbing, and
keeping it that way means a crawl that finds nothing new costs nothing
but a scrape.

Three outcomes:
  1. No previous version exists at all (first-ever crawl of this
     source). There's nothing to diff against, so we store this as the
     baseline snapshot right here and route straight to done — the diff
     node has nothing useful to do on a single version.
  2. The hash matches the stored version exactly — nothing changed,
     route to done without touching Qdrant again.
  3. The hash differs — hand both versions to diff_node. Storing the
     new version as "latest" happens in finalizer_node, only once we
     know whether the difference was a real legal change or noise.
"""

from datetime import datetime, timezone

from langfuse.decorators import observe

from services.database import mark_source_crawled
from services.qdrant import get_previous, upsert_document
from services.scraper import fetch
from agents.state import SentinelState


@observe(name="crawler_node")
def crawler_node(state: SentinelState) -> SentinelState:
    current_content = fetch(state["url"])
    scraped_at = datetime.now(timezone.utc).isoformat()

    previous = get_previous(state["source_id"])

    if previous is None:
        upsert_document(
            source_id=state["source_id"],
            jurisdiction=state["jurisdiction"],
            body=state["regulator_body"],
            url=state["url"],
            content=current_content,
            scraped_at=scraped_at,
        )
        mark_source_crawled(state["source_id"])
        return {
            **state,
            "current_content": current_content,
            "previous_content": "",
            "has_changed": False,
            "status": "no_change",
        }

    if previous["content"] == current_content:
        mark_source_crawled(state["source_id"])
        return {
            **state,
            "current_content": current_content,
            "previous_content": previous["content"],
            "previous_hash": previous["content_hash"],
            "has_changed": False,
            "status": "no_change",
        }

    return {
        **state,
        "current_content": current_content,
        "previous_content": previous["content"],
        "previous_hash": previous["content_hash"],
        "has_changed": True,
        "status": "diffing",
    }
