"""The shared state object every LangGraph node reads from and writes to."""

from dataclasses import dataclass, field
from typing import Literal, TypedDict


class SentinelState(TypedDict):
    # What triggered this run
    source_id: str
    jurisdiction: str
    regulator_body: str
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
    impacts: "dict[str, ImpactAssessment]"  # keyed "cex", "defi", "custodian"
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
    cited_passages: list[str] = field(default_factory=list)  # short excerpts, max 12 words each


@dataclass
class ImpactAssessment:
    profile: str  # "cex" | "defi" | "custodian"
    level: Literal["critical", "high", "medium", "low", "not_applicable"]
    why_it_matters: str
    action_required: str
    deadline: str | None = None


@dataclass
class Contradiction:
    topic: str
    jurisdiction_a: str
    jurisdiction_b: str
    source_a_id: str
    source_b_id: str
    description: str
