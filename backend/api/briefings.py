from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from api.serializers import briefing_to_detail, briefing_to_summary
from models.db import Briefing, Contradiction
from models.schemas import BriefingDetailOut, BriefingSummaryOut, PaginatedResponse
from services.database import get_db

router = APIRouter()

# Jurisdictions checked, in priority order, when building the home
# page's "one per top jurisdiction" latest-briefings list.
TOP_JURISDICTIONS = ["IN", "US", "EU", "UAE", "SG", "HK"]


def _filtered_briefings_query(
    db: Session,
    jurisdiction: str | None,
    profile: str | None,
    impact: str | None,
    date_from: date | None = None,
    date_to: date | None = None,
    source_id: str | None = None,
):
    query = db.query(Briefing)

    if source_id:
        query = query.filter(Briefing.source_id == source_id)

    if jurisdiction:
        codes = [j.strip().upper() for j in jurisdiction.split(",") if j.strip()]
        if codes:
            query = query.filter(Briefing.jurisdiction.in_(codes))

    if profile in ("cex", "defi", "custodian"):
        column = {"cex": Briefing.impact_cex, "defi": Briefing.impact_defi, "custodian": Briefing.impact_custodian}[profile]
        if impact:
            query = query.filter(column["level"].astext == impact)
        else:
            query = query.filter(column["level"].astext != "not_applicable")
    elif impact:
        # No profile given but an impact filter was — match any profile at that level.
        query = query.filter(
            (Briefing.impact_cex["level"].astext == impact)
            | (Briefing.impact_defi["level"].astext == impact)
            | (Briefing.impact_custodian["level"].astext == impact)
        )

    if date_from:
        query = query.filter(Briefing.detected_at >= date_from)
    if date_to:
        query = query.filter(Briefing.detected_at <= date_to)

    return query


def _paginate(query, page: int, page_size: int) -> PaginatedResponse:
    total = query.count()
    rows = (
        query.order_by(Briefing.detected_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return PaginatedResponse(
        items=[briefing_to_summary(b) for b in rows],
        page=page,
        page_size=page_size,
        total=total,
    )


@router.get("/briefings", response_model=PaginatedResponse)
def list_briefings(
    jurisdiction: str | None = Query(None, description="Comma-separated jurisdiction codes"),
    profile: str | None = Query(None, description="cex | defi | custodian"),
    impact: str | None = Query(None, description="critical | high | medium | low"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = _filtered_briefings_query(db, jurisdiction, profile, impact)
    return _paginate(query, page, page_size)


@router.get("/feed", response_model=PaginatedResponse)
def feed(
    jurisdiction: str | None = Query(None, description="Comma-separated jurisdiction codes"),
    profile: str | None = Query(None, description="cex | defi | custodian"),
    impact: str | None = Query(None, description="critical | high | medium | low"),
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    source_id: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """The Layer 2 change feed — same underlying data as /briefings, with date-range filtering for the feed's filter bar. Also used by the Sources page to show a source's recent history."""
    query = _filtered_briefings_query(db, jurisdiction, profile, impact, date_from, date_to, source_id)
    return _paginate(query, page, page_size)


@router.get("/briefings/latest", response_model=list[BriefingSummaryOut])
def latest_briefings(db: Session = Depends(get_db)):
    """One most-recent briefing per top jurisdiction, for the home page's 'today's changes' cards."""
    results = []
    for jurisdiction in TOP_JURISDICTIONS:
        b = (
            db.query(Briefing)
            .filter(Briefing.jurisdiction == jurisdiction)
            .order_by(Briefing.detected_at.desc())
            .first()
        )
        if b:
            results.append(briefing_to_summary(b))
    return results


@router.get("/briefings/{briefing_id}", response_model=BriefingDetailOut)
def get_briefing(briefing_id: UUID, db: Session = Depends(get_db)):
    b = db.get(Briefing, briefing_id)
    if not b:
        raise HTTPException(status_code=404, detail=f"No briefing found with id {briefing_id}")

    related = (
        db.query(Briefing)
        .filter(Briefing.source_id == b.source_id, Briefing.id != b.id)
        .order_by(Briefing.detected_at.desc())
        .limit(3)
        .all()
    )

    contradictions = (
        db.query(Contradiction)
        .filter(Contradiction.briefing_id == b.id)
        .all()
    )

    return briefing_to_detail(b, related, contradictions)
