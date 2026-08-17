"""SQLAlchemy ORM models — mirrors the schema in the build brief section 7."""

import uuid
from datetime import datetime, date

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Source(Base):
    __tablename__ = "sources"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    display_name: Mapped[str] = mapped_column(String, nullable=False)
    jurisdiction: Mapped[str] = mapped_column(String, nullable=False)
    regulator_body: Mapped[str] = mapped_column(String, nullable=False)
    url: Mapped[str] = mapped_column(String, nullable=False)
    crawl_every_hrs: Mapped[int] = mapped_column(Integer, nullable=False, default=24)
    affects_cex: Mapped[bool] = mapped_column(Boolean, default=True)
    affects_defi: Mapped[bool] = mapped_column(Boolean, default=False)
    affects_custody: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_crawled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_changed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_crawl_error: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)


class Briefing(Base):
    __tablename__ = "briefings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_id: Mapped[str] = mapped_column(String, ForeignKey("sources.id"))
    jurisdiction: Mapped[str] = mapped_column(String, nullable=False)
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    effective_date: Mapped[str | None] = mapped_column(String)
    change_type: Mapped[str] = mapped_column(String, nullable=False)
    plain_summary: Mapped[str] = mapped_column(Text, nullable=False)
    what_changed: Mapped[str] = mapped_column(Text, nullable=False)
    old_obligation: Mapped[str | None] = mapped_column(Text)
    new_obligation: Mapped[str | None] = mapped_column(Text)
    impact_cex: Mapped[dict | None] = mapped_column(JSONB)
    impact_defi: Mapped[dict | None] = mapped_column(JSONB)
    impact_custodian: Mapped[dict | None] = mapped_column(JSONB)
    has_contradictions: Mapped[bool] = mapped_column(Boolean, default=False)
    langfuse_trace_url: Mapped[str | None] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    source: Mapped["Source"] = relationship("Source")


class Contradiction(Base):
    __tablename__ = "contradictions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topic: Mapped[str] = mapped_column(String, nullable=False)
    jurisdiction_a: Mapped[str] = mapped_column(String, nullable=False)
    jurisdiction_b: Mapped[str] = mapped_column(String, nullable=False)
    source_a_id: Mapped[str | None] = mapped_column(String, ForeignKey("sources.id"))
    source_b_id: Mapped[str | None] = mapped_column(String, ForeignKey("sources.id"))
    briefing_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("briefings.id"))
    description: Mapped[str] = mapped_column(Text, nullable=False)
    is_resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)


class Event(Base):
    __tablename__ = "events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String, nullable=False)
    plain_summary: Mapped[str] = mapped_column(Text, nullable=False)
    jurisdiction: Mapped[str | None] = mapped_column(String)
    event_type: Mapped[str] = mapped_column(String, nullable=False)
    impact_level: Mapped[str] = mapped_column(String, nullable=False)
    event_date: Mapped[date] = mapped_column(Date, nullable=False)
    source_url: Mapped[str | None] = mapped_column(String)
    affects_cex: Mapped[bool] = mapped_column(Boolean, default=False)
    affects_defi: Mapped[bool] = mapped_column(Boolean, default=False)
    affects_custody: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
