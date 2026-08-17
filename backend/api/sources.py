from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from models.db import Briefing, Source
from models.schemas import SourceOut, StatsOut
from services.database import get_db
from services.scheduler import crawl_source

router = APIRouter()

# The manual "Crawl now" button is intentionally unauthenticated — it's
# a public demo feature. Without a cooldown, anyone who finds the URL
# could loop it across every source and burn through the Firecrawl /
# Cerebras / Voyage quotas in seconds. A per-source cooldown, tracked
# in-process, is enough for a single-instance deployment; it doesn't
# need to survive a restart.
CRAWL_COOLDOWN = timedelta(minutes=5)
_last_manual_trigger: dict[str, datetime] = {}


def _derive_status(source: Source) -> str:
    """
    Live / Warning / Error, derived rather than stored — stored state
    would drift out of sync the moment someone changes crawl_every_hrs.
    """
    if source.last_crawl_error:
        return "error"

    if source.last_crawled_at is None:
        return "warning"  # never successfully crawled yet

    age_hours = (datetime.now(timezone.utc) - source.last_crawled_at).total_seconds() / 3600
    if age_hours > source.crawl_every_hrs * 2:
        return "warning"  # overdue by more than 2 full cycles

    return "live"


def _to_source_out(source: Source) -> SourceOut:
    return SourceOut(
        id=source.id,
        display_name=source.display_name,
        jurisdiction=source.jurisdiction,
        regulator_body=source.regulator_body,
        url=source.url,
        crawl_every_hrs=source.crawl_every_hrs,
        affects_cex=source.affects_cex,
        affects_defi=source.affects_defi,
        affects_custody=source.affects_custody,
        is_active=source.is_active,
        last_crawled_at=source.last_crawled_at,
        last_changed_at=source.last_changed_at,
        last_crawl_error=source.last_crawl_error,
        status=_derive_status(source),
    )


@router.get("/sources", response_model=list[SourceOut])
def list_sources(db: Session = Depends(get_db)):
    rows = db.query(Source).order_by(Source.jurisdiction, Source.id).all()
    return [_to_source_out(s) for s in rows]


@router.post("/sources/{source_id}/crawl")
def trigger_crawl(source_id: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    source = db.get(Source, source_id)
    if not source:
        raise HTTPException(status_code=404, detail=f"No source with id {source_id}")

    now = datetime.now(timezone.utc)
    last_triggered = _last_manual_trigger.get(source_id)
    if last_triggered and now - last_triggered < CRAWL_COOLDOWN:
        wait_seconds = int((CRAWL_COOLDOWN - (now - last_triggered)).total_seconds())
        raise HTTPException(
            status_code=429,
            detail=f"{source.display_name} was crawled manually too recently. Try again in {wait_seconds}s.",
        )

    _last_manual_trigger[source_id] = now
    background_tasks.add_task(crawl_source, source_id)
    return {"message": f"Crawl started for {source.display_name}", "source_id": source_id}


@router.get("/stats", response_model=StatsOut)
def stats(db: Session = Depends(get_db)):
    total_sources = db.query(Source).count()
    total_changes = db.query(Briefing).count()

    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    agent_runs_today = db.query(Briefing).filter(Briefing.detected_at >= today_start).count()

    return StatsOut(
        total_sources=total_sources,
        total_changes=total_changes,
        agent_runs_today=agent_runs_today,
        avg_diff_latency_seconds=None,  # would need per-run timing captured in Langfuse; not tracked in Postgres
    )
