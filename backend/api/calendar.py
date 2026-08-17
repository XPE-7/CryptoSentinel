from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from models.db import Event
from models.schemas import EventOut
from services.database import get_db

router = APIRouter()


@router.get("/calendar", response_model=list[EventOut])
def list_events(
    jurisdiction: str | None = Query(None, description="Comma-separated jurisdiction codes"),
    impact: str | None = Query(None, description="Comma-separated: critical,high,medium,low"),
    type: str | None = Query(None, alias="type", description="regulatory_deadline | token_event | governance | audit"),
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Event)

    if jurisdiction:
        codes = [j.strip().upper() for j in jurisdiction.split(",") if j.strip()]
        if codes:
            query = query.filter(Event.jurisdiction.in_(codes))

    if impact:
        levels = [i.strip() for i in impact.split(",") if i.strip()]
        if levels:
            query = query.filter(Event.impact_level.in_(levels))

    if type:
        query = query.filter(Event.event_type == type)

    if date_from:
        query = query.filter(Event.event_date >= date_from)
    if date_to:
        query = query.filter(Event.event_date <= date_to)

    rows = query.order_by(Event.event_date.asc()).all()
    return [EventOut.model_validate(r) for r in rows]
