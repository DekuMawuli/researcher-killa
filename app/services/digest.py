from datetime import datetime, timedelta, date
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Digest, DigestEvent, Event


def _sectionize(events: list[Event], start_period: date):
    top = sorted(events, key=lambda e: e.relevance_score, reverse=True)[:10]
    soon = [e for e in events if e.status == "deadline soon"][:10]
    newly = [e for e in events if e.discovered_at.date() >= start_period][:10]
    workshops = [e for e in events if e.event_type == "workshop" and e.venue_quality_score >= 2.5][:10]

    used_ids = {e.id for e in top + soon + newly + workshops}
    other = [e for e in events if e.id not in used_ids][:10]

    return {
        "Top high-relevance events": top,
        "Deadlines closing soon": soon,
        "Newly discovered events this week": newly,
        "Workshops under major conferences": workshops,
        "Other relevant opportunities": other,
    }


def generate_weekly_digest(db: Session) -> Digest:
    end_period = date.today()
    start_period = end_period - timedelta(days=7)

    events = db.scalars(
        select(Event).where(Event.status.in_(["open", "upcoming", "deadline soon", "deadline passed"]))
        .order_by(Event.relevance_score.desc())
    ).all()

    sections = _sectionize(events, start_period)

    template_dir = Path(__file__).resolve().parent.parent / "templates"
    env = Environment(loader=FileSystemLoader(template_dir), autoescape=select_autoescape(["html", "xml"]))
    html = env.get_template("email_digest.html.j2").render(
        generated_at=datetime.utcnow(),
        start_period=start_period,
        end_period=end_period,
        sections=sections,
        total_events=len(events),
    )

    plain = [f"Weekly Research Intelligence Digest ({start_period} to {end_period})"]
    for section, items in sections.items():
        plain.append(f"\n{section}")
        for e in items:
            plain.append(f"- {e.title} | deadline: {e.submission_deadline or 'unknown'} | {e.official_url}")

    digest = Digest(
        start_period=start_period,
        end_period=end_period,
        status="generated",
        total_events=len(events),
        html_content=html,
        plain_text_content="\n".join(plain),
    )
    db.add(digest)
    db.flush()

    for section, items in sections.items():
        for rank, item in enumerate(items, start=1):
            db.add(DigestEvent(digest_id=digest.id, event_id=item.id, section_name=section, rank=rank))

    db.commit()
    db.refresh(digest)
    return digest
