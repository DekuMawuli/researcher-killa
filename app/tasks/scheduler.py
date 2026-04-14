from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.core.config import settings
from app.db import SessionLocal
from app.services.discovery import run_discovery
from app.services.digest import generate_weekly_digest
from app.services.delivery import send_digest_email

scheduler = BackgroundScheduler(timezone=settings.app_timezone)


def _daily_discovery_job():
    db = SessionLocal()
    try:
        run_discovery(db)
    finally:
        db.close()


def _weekly_digest_job():
    db = SessionLocal()
    try:
        digest = generate_weekly_digest(db)
        send_digest_email(
            to_email=settings.default_digest_email,
            subject="Weekly Agentic AI Research Digest",
            html_content=digest.html_content or "",
            plain_content=digest.plain_text_content or "",
        )
    finally:
        db.close()


def setup_scheduler():
    if getattr(settings, "enable_daily_discovery", True):
        scheduler.add_job(_daily_discovery_job, CronTrigger(hour=7, minute=0), id="daily_discovery", replace_existing=True)

    if settings.enable_weekly_scheduler:
        scheduler.add_job(
            _weekly_digest_job,
            CronTrigger(day_of_week=settings.default_delivery_day, hour=settings.default_delivery_hour, minute=settings.default_delivery_minute),
            id="weekly_digest",
            replace_existing=True,
        )

    scheduler.start()
