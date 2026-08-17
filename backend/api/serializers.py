"""Converts SQLAlchemy rows into the Pydantic response shapes in models/schemas.py. Kept out of the route handlers so those stay about routing, not formatting."""

from models.db import Briefing, Contradiction
from models.schemas import (
    CHANGE_TYPE_PLAIN,
    BriefingDetailOut,
    BriefingSummaryOut,
    ContradictionOut,
    ImpactAssessmentOut,
)


def briefing_to_summary(b: Briefing) -> BriefingSummaryOut:
    return BriefingSummaryOut(
        id=b.id,
        source_id=b.source_id,
        jurisdiction=b.jurisdiction,
        regulator_body=b.source.regulator_body if b.source else "",
        detected_at=b.detected_at,
        change_type=b.change_type,
        change_type_plain=CHANGE_TYPE_PLAIN.get(b.change_type, b.change_type),
        plain_summary=b.plain_summary,
        impact_cex_level=(b.impact_cex or {}).get("level"),
        impact_defi_level=(b.impact_defi or {}).get("level"),
        impact_custodian_level=(b.impact_custodian or {}).get("level"),
        has_contradictions=b.has_contradictions,
        langfuse_trace_url=b.langfuse_trace_url,
    )


def briefing_to_detail(
    b: Briefing,
    related: list[Briefing],
    contradictions: list[Contradiction],
) -> BriefingDetailOut:
    return BriefingDetailOut(
        id=b.id,
        source_id=b.source_id,
        source_display_name=b.source.display_name if b.source else b.source_id,
        source_url=b.source.url if b.source else "",
        jurisdiction=b.jurisdiction,
        regulator_body=b.source.regulator_body if b.source else "",
        detected_at=b.detected_at,
        effective_date=b.effective_date,
        change_type=b.change_type,
        change_type_plain=CHANGE_TYPE_PLAIN.get(b.change_type, b.change_type),
        plain_summary=b.plain_summary,
        what_changed=b.what_changed,
        old_obligation=b.old_obligation,
        new_obligation=b.new_obligation,
        impact_cex=ImpactAssessmentOut.from_dict(b.impact_cex),
        impact_defi=ImpactAssessmentOut.from_dict(b.impact_defi),
        impact_custodian=ImpactAssessmentOut.from_dict(b.impact_custodian),
        has_contradictions=b.has_contradictions,
        contradictions=[ContradictionOut.model_validate(c) for c in contradictions],
        related_briefings=[briefing_to_summary(r) for r in related],
        langfuse_trace_url=b.langfuse_trace_url,
    )
