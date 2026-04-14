import re
from datetime import datetime
from dateutil.parser import parse as dtparse

from app.services.adapters.base import RawCandidate


DATE_RX = re.compile(r"(\d{4}-\d{2}-\d{2})")


def _extract_dates(text: str) -> list[str]:
    return DATE_RX.findall(text or "")


def parse_candidate(candidate: RawCandidate) -> dict:
    text = candidate.content or ""
    dates = _extract_dates(text)
    submission_deadline = dates[0] if dates else None
    event_start = dates[1] if len(dates) > 1 else None
    event_end = dates[2] if len(dates) > 2 else event_start

    def p(x):
        if not x:
            return None
        return dtparse(x).date()

    lowered = text.lower()
    if "workshop" in lowered:
        event_type = "workshop"
    elif "symposium" in lowered:
        event_type = "symposium"
    elif "seminar" in lowered:
        event_type = "seminar"
    else:
        event_type = "conference"

    mode = "unknown"
    if "virtual" in lowered:
        mode = "virtual"
    if "hybrid" in lowered:
        mode = "hybrid"
    if "in-person" in lowered or "in person" in lowered:
        mode = "in-person"

    return {
        "title": candidate.title or "unknown",
        "summary": text[:300],
        "description": text,
        "event_type": event_type,
        "topics": [],
        "tags": [],
        "official_url": candidate.official_url_hint or candidate.source_url,
        "source_url": candidate.source_url,
        "source_name": candidate.source_name,
        "organizer": None,
        "parent_conference": None,
        "submission_deadline": p(submission_deadline),
        "notification_date": None,
        "camera_ready_date": None,
        "event_start_date": p(event_start),
        "event_end_date": p(event_end),
        "location": "unknown",
        "mode": mode,
        "source_trust_score": candidate.trust_score,
        "last_verified_at": datetime.utcnow(),
    }
