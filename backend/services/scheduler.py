"""
APScheduler wiring — one recurring job per active source, each firing at
its own crawl_every_hrs interval from sources.yaml. In-process, no
external queue: this is a single-instance deployment, so a background
thread pool inside the same FastAPI process is the right amount of
infrastructure.
"""

import logging
from datetime import datetime, timedelta

from apscheduler.executors.pool import ThreadPoolExecutor as APSThreadPoolExecutor
from apscheduler.schedulers.background import BackgroundScheduler

from config import load_source_registry
from services.database import SessionLocal, mark_source_crawled
from models.db import Source
from agents.graph import run_pipeline

logger = logging.getLogger(__name__)

_scheduler: BackgroundScheduler | None = None


def crawl_source(source_id: str) -> dict:
    """
    Looks up the source fresh (so is_active toggles take effect without
    a restart), runs the pipeline, and records the outcome on the
    source row either way. Used by both the scheduled jobs and the
    manual "Crawl now" API endpoint, so both get identical error
    handling and status tracking.
    """
    db = SessionLocal()
    try:
        source = db.get(Source, source_id)
        if source is None:
            return {"status": "error", "error": f"no such source: {source_id}"}
        if not source.is_active:
            return {"status": "skipped", "error": None}
        source_dict = {
            "id": source.id,
            "jurisdiction": source.jurisdiction,
            "regulator_body": source.regulator_body,
            "url": source.url,
        }
    finally:
        db.close()

    try:
        result = run_pipeline(source_dict)
        logger.info("crawl_source(%s): status=%s", source_id, result.get("status"))
        return {"status": result.get("status"), "error": None}
    except Exception as exc:
        logger.exception("crawl_source(%s) failed", source_id)
        mark_source_crawled(source_id, error=str(exc))
        return {"status": "error", "error": str(exc)}


def start_scheduler() -> BackgroundScheduler:
    global _scheduler
    if _scheduler is not None:
        return _scheduler

    scheduler = BackgroundScheduler(executors={"default": APSThreadPoolExecutor(max_workers=5)})

    # Stagger first runs two minutes apart so 21 sources don't all hit
    # Firecrawl/Cerebras/Voyage in the same instant on startup.
    for i, source in enumerate(load_source_registry()):
        first_run = datetime.now() + timedelta(minutes=2 * i)
        scheduler.add_job(
            crawl_source,
            "interval",
            hours=source["crawl_every_hrs"],
            args=[source["id"]],
            id=f"crawl:{source['id']}",
            replace_existing=True,
            next_run_time=first_run,
        )

    scheduler.start()
    _scheduler = scheduler
    logger.info("scheduler started with %d jobs", len(scheduler.get_jobs()))
    return scheduler


def stop_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
