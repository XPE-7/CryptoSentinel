from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from models.db import Contradiction
from models.schemas import ContradictionOut
from services.database import get_db

router = APIRouter()


@router.get("/contradictions", response_model=list[ContradictionOut])
def list_contradictions(
    topic: str | None = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Contradiction)
    if topic:
        query = query.filter(Contradiction.topic.ilike(f"%{topic}%"))

    rows = query.order_by(Contradiction.detected_at.desc()).all()
    return [ContradictionOut.model_validate(r) for r in rows]
