from datetime import datetime, date
from sqlalchemy import String, Text, DateTime, Date, Float, ForeignKey, Integer, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    slug: Mapped[str] = mapped_column(String(512), index=True)
    summary: Mapped[str | None] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    event_type: Mapped[str | None] = mapped_column(String(64))
    topics: Mapped[list | None] = mapped_column(JSON)
    tags: Mapped[list | None] = mapped_column(JSON)

    official_url: Mapped[str | None] = mapped_column(String(1024), index=True)
    source_url: Mapped[str | None] = mapped_column(String(1024))
    source_name: Mapped[str | None] = mapped_column(String(256))
    organizer: Mapped[str | None] = mapped_column(String(256))
    parent_conference: Mapped[str | None] = mapped_column(String(256))

    submission_deadline: Mapped[date | None] = mapped_column(Date)
    notification_date: Mapped[date | None] = mapped_column(Date)
    camera_ready_date: Mapped[date | None] = mapped_column(Date)
    event_start_date: Mapped[date | None] = mapped_column(Date)
    event_end_date: Mapped[date | None] = mapped_column(Date)

    location: Mapped[str | None] = mapped_column(String(256))
    mode: Mapped[str | None] = mapped_column(String(32))

    relevance_score: Mapped[float] = mapped_column(Float, default=0.0)
    venue_quality_score: Mapped[float] = mapped_column(Float, default=0.0)
    source_trust_score: Mapped[float] = mapped_column(Float, default=0.0)
    score_breakdown: Mapped[dict | None] = mapped_column(JSON)

    status: Mapped[str] = mapped_column(String(64), default="upcoming", index=True)
    discovered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_verified_at: Mapped[datetime | None] = mapped_column(DateTime)

    source_records = relationship("EventSourceRecord", back_populates="event", cascade="all,delete")


class EventSourceRecord(Base):
    __tablename__ = "event_source_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id", ondelete="CASCADE"), index=True)
    raw_source_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    source_name: Mapped[str | None] = mapped_column(String(256))
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    raw_title: Mapped[str | None] = mapped_column(String(512))
    raw_content_hash: Mapped[str | None] = mapped_column(String(128), index=True)
    parser_version: Mapped[str | None] = mapped_column(String(64))
    raw_payload: Mapped[dict | None] = mapped_column(JSON)

    event = relationship("Event", back_populates="source_records")


class Digest(Base):
    __tablename__ = "digests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    generated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    start_period: Mapped[date | None] = mapped_column(Date)
    end_period: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(64), default="generated")
    total_events: Mapped[int] = mapped_column(Integer, default=0)
    html_content: Mapped[str | None] = mapped_column(Text)
    plain_text_content: Mapped[str | None] = mapped_column(Text)

    events = relationship("DigestEvent", back_populates="digest", cascade="all,delete")


class DigestEvent(Base):
    __tablename__ = "digest_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    digest_id: Mapped[int] = mapped_column(ForeignKey("digests.id", ondelete="CASCADE"), index=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id", ondelete="CASCADE"), index=True)
    section_name: Mapped[str] = mapped_column(String(128))
    rank: Mapped[int] = mapped_column(Integer, default=0)

    digest = relationship("Digest", back_populates="events")
    event = relationship("Event")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(256), unique=True, index=True)
    preferred_topics: Mapped[list | None] = mapped_column(JSON)
    frequency: Mapped[str] = mapped_column(String(32), default="weekly")
    delivery_day: Mapped[str] = mapped_column(String(16), default="sun")
    delivery_time: Mapped[str] = mapped_column(String(16), default="18:00")
    timezone: Mapped[str] = mapped_column(String(64), default="Africa/Accra")
    deadline_alert_days: Mapped[int] = mapped_column(Integer, default=7)
    preferred_channels: Mapped[list | None] = mapped_column(JSON)
    only_upcoming: Mapped[bool] = mapped_column(default=True)
    venue_preference_strength: Mapped[str] = mapped_column(String(16), default="high")


class Bookmark(Base):
    __tablename__ = "bookmarks"
    __table_args__ = (UniqueConstraint("event_id", "label", name="uq_event_label"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id", ondelete="CASCADE"), index=True)
    label: Mapped[str] = mapped_column(String(64), default="saved")
    note: Mapped[str | None] = mapped_column(Text)
    state: Mapped[str] = mapped_column(String(32), default="considering")
