from app.db import SessionLocal
from app.services.digest import generate_weekly_digest

if __name__ == "__main__":
    db = SessionLocal()
    try:
        digest = generate_weekly_digest(db)
        print({"digest_id": digest.id, "events": digest.total_events})
    finally:
        db.close()
