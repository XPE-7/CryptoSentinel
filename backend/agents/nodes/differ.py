"""
diff_node — the most reasoning-intensive node in the graph.

Takes the previous and current content of a source and decides: did the
underlying legal obligation actually change, and if so, what changed?
This is deliberately kept independent of the crawler and the rest of the
graph so it can be tested against hand-built before/after pairs without
needing a live scrape.
"""

from langfuse.decorators import observe

from config import get_settings
from services.database import mark_source_crawled
from services.llm import complete_json
from agents.prompts import DIFF_SYSTEM_PROMPT, build_diff_user_prompt
from agents.state import SemanticDiff, SentinelState


@observe(name="diff_node")
def run_diff(previous_content: str, current_content: str) -> SemanticDiff | None:
    """
    Returns a SemanticDiff if a real legal change was found, or None if
    the LLM decided the difference was cosmetic. Raises on malformed
    model output rather than silently guessing.
    """
    settings = get_settings()
    result = complete_json(
        system=DIFF_SYSTEM_PROMPT,
        user=build_diff_user_prompt(previous_content, current_content),
        model=settings.cerebras_reasoning_model,
        temperature=0.1,
        max_tokens=1800,  # 1000 was too tight — long cited_passages could truncate the JSON mid-string
    )

    if not result.get("has_changed"):
        return None

    required = ["what_changed", "old_obligation", "new_obligation", "change_type"]
    missing = [key for key in required if not result.get(key)]
    if missing:
        raise ValueError(f"diff_node: model said has_changed=true but is missing fields: {missing}")

    return SemanticDiff(
        what_changed=result["what_changed"],
        old_obligation=result["old_obligation"],
        new_obligation=result["new_obligation"],
        change_type=result["change_type"],
        effective_date=result.get("effective_date"),
        cited_passages=result.get("cited_passages", []),
    )


def diff_node(state: SentinelState) -> SentinelState:
    diff = run_diff(state["previous_content"], state["current_content"])

    if diff is None:
        # The raw content changed (that's why we got this far) but the
        # model decided it was cosmetic — nav, date stamp, etc. That's
        # still a completed crawl attempt, so the Sources page's
        # last_crawled_at needs to move even though nothing legal changed.
        mark_source_crawled(state["source_id"])
        return {**state, "has_changed": False, "diff": None, "status": "no_change"}

    return {**state, "has_changed": True, "diff": diff, "status": "assessing"}
