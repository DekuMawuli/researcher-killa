from rapidfuzz.fuzz import token_set_ratio
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Event


def find_duplicate(db: Session, candidate: dict) -> Event | None:
    official_url = candidate.get("official_url")
    if official_url:
        found = db.scalar(select(Event).where(Event.official_url == official_url))
        if found:
            return found

    same_slug = db.scalar(select(Event).where(Event.slug == candidate.get("slug")))
    if same_slug:
        return same_slug

    # Fuzzy fallback against recent titles
    events = db.scalars(select(Event).order_by(Event.updated_at.desc()).limit(100)).all()
    for evt in events:
        score = token_set_ratio((evt.title or "").lower(), (candidate.get("title") or "").lower())
        if score >= 92:
            return evt
    return None
