from collections.abc import Generator
from datetime import date, datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from config import get_settings, load_event_seed, load_source_registry
from models.db import Event, Source

_settings = get_settings()

engine = create_engine(_settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency — yields a session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def mark_source_crawled(source_id: str, error: str | None = None) -> None:
    """
    Bumps last_crawled_at regardless of whether the crawl found a
    change. `error`, when given, is what the Sources page's status
    indicator reads to show Error instead of Live — cleared to None on
    the next successful crawl.
    """
    db = SessionLocal()
    try:
        source = db.get(Source, source_id)
        if source:
            source.last_crawled_at = datetime.now(timezone.utc)
            source.last_crawl_error = error
            db.commit()
    finally:
        db.close()


def sync_sources_from_registry() -> int:
    """
    Upserts every source in sources.yaml into the `sources` table.
    Safe to run on every startup — existing rows are updated in place,
    nothing is deleted (removing a source from the yaml just stops it
    being crawled; the historical data stays).
    """
    sources = load_source_registry()
    db = SessionLocal()
    try:
        for entry in sources:
            existing = db.get(Source, entry["id"])
            if existing:
                existing.display_name = entry["display_name"]
                existing.jurisdiction = entry["jurisdiction"]
                existing.regulator_body = entry["regulator_body"]
                existing.url = entry["url"]
                existing.crawl_every_hrs = entry["crawl_every_hrs"]
                existing.affects_cex = entry["affects_cex"]
                existing.affects_defi = entry["affects_defi"]
                existing.affects_custody = entry["affects_custody"]
            else:
                db.add(Source(
                    id=entry["id"],
                    display_name=entry["display_name"],
                    jurisdiction=entry["jurisdiction"],
                    regulator_body=entry["regulator_body"],
                    url=entry["url"],
                    crawl_every_hrs=entry["crawl_every_hrs"],
                    affects_cex=entry["affects_cex"],
                    affects_defi=entry["affects_defi"],
                    affects_custody=entry["affects_custody"],
                ))
        db.commit()
        return len(sources)
    finally:
        db.close()


def sync_events_from_seed() -> int:
    """
    Inserts any seed event from events.yaml that isn't already in the
    table, matched on (title, event_date) since the seed file has no
    stable id. Real events the diff agent extracts from live documents
    get a proper UUID and never collide with this.
    """
    events = load_event_seed()
    db = SessionLocal()
    inserted = 0
    try:
        existing = {(title, event_date) for title, event_date in db.query(Event.title, Event.event_date).all()}
        for entry in events:
            key = (entry["title"], date.fromisoformat(entry["event_date"]))
            if key in existing:
                continue
            db.add(Event(
                title=entry["title"],
                plain_summary=entry["plain_summary"],
                jurisdiction=entry.get("jurisdiction"),
                event_type=entry["event_type"],
                impact_level=entry["impact_level"],
                event_date=key[1],
                source_url=entry.get("source_url"),
                affects_cex=entry.get("affects_cex", False),
                affects_defi=entry.get("affects_defi", False),
                affects_custody=entry.get("affects_custody", False),
            ))
            inserted += 1
        db.commit()
        return inserted
    finally:
        db.close()
