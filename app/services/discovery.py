from hashlib import sha256
from sqlalchemy.orm import Session

from app.models import Event, EventSourceRecord
from app.services.adapters.seed_adapter import SeedAdapter
from app.services.dedup import find_duplicate
from app.services.normalizer import normalize_event
from app.services.parser import parse_candidate
from app.services.ranking import score_event
from app.services.status import compute_status


class SourceRegistry:
    def __init__(self):
        self.adapters = [SeedAdapter()]

    def all_adapters(self):
        return self.adapters


def run_discovery(db: Session) -> dict:
    registry = SourceRegistry()
    created, updated = 0, 0

    for adapter in registry.all_adapters():
        for raw in adapter.fetch():
            parsed = parse_candidate(raw)
            event_data = normalize_event(parsed)
            event_data["status"] = compute_status(event_data)
            score, venue_score, breakdown = score_event(event_data)
            event_data["relevance_score"] = score
            event_data["venue_quality_score"] = venue_score
            event_data["score_breakdown"] = breakdown

            existing = find_duplicate(db, event_data)
            if existing:
                for k, v in event_data.items():
                    setattr(existing, k, v)
                event = existing
                updated += 1
            else:
                event = Event(**event_data)
                db.add(event)
                db.flush()
                created += 1

            src_hash = sha256((raw.content or "").encode("utf-8")).hexdigest()
            db.add(EventSourceRecord(
                event_id=event.id,
                raw_source_url=raw.source_url,
                source_name=raw.source_name,
                raw_title=raw.title,
                raw_content_hash=src_hash,
                parser_version="v1",
                raw_payload={"content": raw.content}
            ))

    db.commit()
    return {"created": created, "updated": updated}
