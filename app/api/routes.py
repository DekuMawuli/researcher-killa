from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Event, Digest
from app.services.discovery import run_discovery
from app.services.digest import generate_weekly_digest
from app.services.delivery import send_digest_email
from app.core.config import settings

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/jobs/discovery")
def trigger_discovery(db: Session = Depends(get_db)):
    return run_discovery(db)


@router.post("/jobs/weekly-digest")
def trigger_weekly_digest(db: Session = Depends(get_db)):
    digest = generate_weekly_digest(db)
    delivery = send_digest_email(
        to_email=settings.default_digest_email,
        subject="Weekly Agentic AI Research Digest",
        html_content=digest.html_content or "",
        plain_content=digest.plain_text_content or "",
    )
    return {"digest_id": digest.id, "delivery": delivery}


@router.get("/events")
def list_events(db: Session = Depends(get_db)):
    rows = db.scalars(select(Event).order_by(Event.relevance_score.desc()).limit(200)).all()
    return [
        {
            "id": e.id,
            "title": e.title,
            "event_type": e.event_type,
            "deadline": e.submission_deadline,
            "event_start": e.event_start_date,
            "status": e.status,
            "relevance_score": e.relevance_score,
            "score_breakdown": e.score_breakdown,
            "official_url": e.official_url,
            "source_name": e.source_name,
        }
        for e in rows
    ]


@router.get("/digests")
def list_digests(db: Session = Depends(get_db)):
    rows = db.scalars(select(Digest).order_by(Digest.generated_at.desc()).limit(20)).all()
    return [{"id": d.id, "generated_at": d.generated_at, "status": d.status, "total_events": d.total_events} for d in rows]


@router.get("/admin/summary")
def admin_summary(db: Session = Depends(get_db)):
    total_events = db.scalar(select(func.count(Event.id))) or 0
    open_events = db.scalar(select(func.count(Event.id)).where(Event.status.in_(["open", "deadline soon", "upcoming"]))) or 0
    total_digests = db.scalar(select(func.count(Digest.id))) or 0
    return {
        "total_events": total_events,
        "open_like_events": open_events,
        "total_digests": total_digests,
    }
