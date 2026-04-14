from app.core.config import settings
from app.db import SessionLocal
from app.services.discovery import run_discovery
from app.services.digest import generate_weekly_digest
from app.services.delivery import send_digest_email


if __name__ == "__main__":
    db = SessionLocal()
    try:
        run_discovery(db)
        digest = generate_weekly_digest(db)
        result = send_digest_email(
            to_email=settings.default_digest_email,
            subject="Weekly Agentic AI Research Digest",
            html_content=digest.html_content or "",
            plain_content=digest.plain_text_content or "",
        )
        print({"digest_id": digest.id, "delivery": result})
    finally:
        db.close()
