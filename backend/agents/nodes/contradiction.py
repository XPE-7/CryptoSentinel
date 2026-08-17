"""
contradiction_node — searches the memory of every past change for
positions from other jurisdictions that might conflict with the new one,
then asks the model to judge which candidates are real conflicts.

This is what turns the corpus into something more than a news feed: it's
the node that would otherwise require a human analyst to remember every
regulatory position ever taken, across every country, at once.
"""

from langfuse.decorators import observe

from config import get_settings
from services.llm import complete_json
from services.qdrant import search_other_jurisdictions
from agents.prompts import CONTRADICTION_SYSTEM_PROMPT, build_contradiction_user_prompt
from agents.state import Contradiction, SemanticDiff, SentinelState


@observe(name="contradiction_node")
def find_contradictions(
    jurisdiction: str,
    source_id: str,
    diff: SemanticDiff,
    candidate_limit: int = 5,
) -> list[Contradiction]:
    candidates = search_other_jurisdictions(diff.what_changed, exclude_jurisdiction=jurisdiction, limit=candidate_limit)

    if not candidates:
        return []

    settings = get_settings()
    result = complete_json(
        system=CONTRADICTION_SYSTEM_PROMPT,
        user=build_contradiction_user_prompt(jurisdiction, diff.what_changed, candidates),
        model=settings.cerebras_fast_model,
        temperature=0.1,
        max_tokens=800,
    )

    contradictions = []
    for entry in result.get("contradictions", []):
        idx = entry.get("candidate_index")
        if idx is None or not (0 <= idx < len(candidates)):
            continue
        candidate = candidates[idx]
        contradictions.append(
            Contradiction(
                topic=entry["topic"],
                jurisdiction_a=jurisdiction,
                jurisdiction_b=candidate["jurisdiction"],
                source_a_id=source_id,
                source_b_id=candidate["source_id"],
                description=entry["description"],
            )
        )
    return contradictions


def contradiction_node(state: SentinelState) -> SentinelState:
    contradictions = find_contradictions(state["jurisdiction"], state["source_id"], state["diff"])
    return {**state, "contradictions": contradictions, "status": "saving"}
