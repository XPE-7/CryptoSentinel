"""Pydantic response shapes for the API. Kept separate from the SQLAlchemy models in db.py — one describes storage, the other describes the wire format."""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel

# Plain-English labels, per the build brief's writing rules — the API
# hands these to the frontend directly so no page has to know what a
# "change_type" enum value means.
CHANGE_TYPE_PLAIN = {
    "tightened": "stricter rules",
    "new_requirement": "new rule added",
    "relaxed": "rules eased",
    "removed": "rule removed",
    "clarified": "rules clarified",
    "new_definition": "key term redefined",
}

IMPACT_LEVEL_PLAIN = {
    "critical": "Act now",
    "high": "Review soon",
    "medium": "Worth knowing",
    "low": "Minor change",
    "not_applicable": "Doesn't apply to you",
}


class ImpactAssessmentOut(BaseModel):
    profile: str
    level: str
    level_plain: str
    why_it_matters: str
    action_required: str
    deadline: str | None = None

    @staticmethod
    def from_dict(data: dict | None) -> "ImpactAssessmentOut | None":
        if not data:
            return None
        return ImpactAssessmentOut(
            profile=data["profile"],
            level=data["level"],
            level_plain=IMPACT_LEVEL_PLAIN.get(data["level"], data["level"]),
            why_it_matters=data["why_it_matters"],
            action_required=data["action_required"],
            deadline=data.get("deadline"),
        )


class SourceOut(BaseModel):
    id: str
    display_name: str
    jurisdiction: str
    regulator_body: str
    url: str
    crawl_every_hrs: int
    affects_cex: bool
    affects_defi: bool
    affects_custody: bool
    is_active: bool
    last_crawled_at: datetime | None
    last_changed_at: datetime | None
    last_crawl_error: str | None
    status: str  # "live" | "warning" | "error" — derived, not stored

    class Config:
        from_attributes = True


class BriefingSummaryOut(BaseModel):
    """The lighter shape used by /feed, /briefings/latest, and the SSE ticker."""

    id: UUID
    source_id: str
    jurisdiction: str
    regulator_body: str
    detected_at: datetime
    change_type: str
    change_type_plain: str
    plain_summary: str
    impact_cex_level: str | None
    impact_defi_level: str | None
    impact_custodian_level: str | None
    has_contradictions: bool
    langfuse_trace_url: str | None = None


class ContradictionOut(BaseModel):
    id: UUID
    topic: str
    jurisdiction_a: str
    jurisdiction_b: str
    source_a_id: str | None
    source_b_id: str | None
    briefing_id: UUID | None
    description: str
    is_resolved: bool
    detected_at: datetime

    class Config:
        from_attributes = True


class BriefingDetailOut(BaseModel):
    """The full shape used by /briefings/:id — the diff panel needs all of this."""

    id: UUID
    source_id: str
    source_display_name: str
    source_url: str
    jurisdiction: str
    regulator_body: str
    detected_at: datetime
    effective_date: str | None
    change_type: str
    change_type_plain: str
    plain_summary: str
    what_changed: str
    old_obligation: str | None
    new_obligation: str | None
    impact_cex: ImpactAssessmentOut | None
    impact_defi: ImpactAssessmentOut | None
    impact_custodian: ImpactAssessmentOut | None
    has_contradictions: bool
    contradictions: list[ContradictionOut] = []
    related_briefings: list[BriefingSummaryOut] = []
    langfuse_trace_url: str | None


class EventOut(BaseModel):
    id: UUID
    title: str
    plain_summary: str
    jurisdiction: str | None
    event_type: str
    impact_level: str
    event_date: date
    source_url: str | None
    affects_cex: bool
    affects_defi: bool
    affects_custody: bool

    class Config:
        from_attributes = True


class PaginatedResponse(BaseModel):
    items: list
    page: int
    page_size: int
    total: int


class StatsOut(BaseModel):
    total_sources: int
    total_changes: int
    agent_runs_today: int
    avg_diff_latency_seconds: float | None
