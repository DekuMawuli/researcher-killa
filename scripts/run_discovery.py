from app.db import SessionLocal
from app.services.discovery import run_discovery

if __name__ == "__main__":
    db = SessionLocal()
    try:
        print(run_discovery(db))
    finally:
        db.close()
