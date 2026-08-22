"""
impact_node — runs the same diff through three separate profile
assessments (CEX, DeFi, Custodian). This is a classification task, not
a reasoning-heavy one, so it uses the fast/lite Gemini model.

The three calls are independent of each other — none of them need to see
the others' output — so they're natural candidates for concurrent
execution rather than three sequential round trips.
"""

import contextvars
from concurrent.futures import ThreadPoolExecutor

from langfuse.decorators import observe

from config import get_settings
from services.llm import complete_json
from agents.prompts import IMPACT_SYSTEM_PROMPT, build_impact_user_prompt
from agents.state import ImpactAssessment, SemanticDiff, SentinelState

PROFILES = ["cex", "defi", "custodian"]


@observe(name="impact_assess_profile")
def assess_profile(profile_key: str, diff: SemanticDiff) -> ImpactAssessment:
    settings = get_settings()
    result = complete_json(
        system=IMPACT_SYSTEM_PROMPT,
        user=build_impact_user_prompt(profile_key, diff.what_changed, diff.new_obligation, diff.change_type),
        model=settings.gemini_fast_model,
        temperature=0.1,
        max_tokens=500,
    )

    return ImpactAssessment(
        profile=profile_key,
        level=result["level"],
        why_it_matters=result["why_it_matters"],
        action_required=result.get("action_required", "None"),
        deadline=result.get("deadline"),
    )


def run_impact_assessment(diff: SemanticDiff) -> dict[str, ImpactAssessment]:
    """
    Runs all three profile assessments concurrently and returns them
    keyed by profile. Each task runs inside its own copy of the calling
    thread's context so the Langfuse span it opens nests under the
    current trace instead of starting a new one — ThreadPoolExecutor
    doesn't propagate contextvars on its own. Each thread needs its own
    Context object; a single Context can't be entered by two threads
    at the same time.
    """
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {
            profile: executor.submit(contextvars.copy_context().run, assess_profile, profile, diff)
            for profile in PROFILES
        }
        return {profile: future.result() for profile, future in futures.items()}


@observe(name="impact_node")
def impact_node(state: SentinelState) -> SentinelState:
    impacts = run_impact_assessment(state["diff"])
    return {**state, "impacts": impacts, "status": "finding_contradictions"}
