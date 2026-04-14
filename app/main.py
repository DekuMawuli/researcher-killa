from fastapi import FastAPI

from app.api.routes import router
from app.db import Base, engine
from app.tasks.scheduler import setup_scheduler, scheduler

app = FastAPI(title="Research Intelligence System", version="0.1.0")
app.include_router(router)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    setup_scheduler()


@app.on_event("shutdown")
def on_shutdown():
    if scheduler.running:
        scheduler.shutdown(wait=False)
