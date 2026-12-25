from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os

from app.db.session import engine, Base
from app.api import ingest, topics, radar, content_ideas, platform, diagnose, scrape, performance, jobs, generate, export
from app.scheduler import setup_scheduler, shutdown_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    setup_scheduler()
    yield
    shutdown_scheduler()


app = FastAPI(
    title="Tech IP Opportunity Radar",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(ingest.router, prefix="/ingest", tags=["Ingest"])
app.include_router(topics.router, prefix="/topics", tags=["Topics"])
app.include_router(radar.router, prefix="/radar", tags=["Radar"])
app.include_router(content_ideas.router, prefix="/content-ideas", tags=["Content Ideas"])
app.include_router(platform.router, prefix="/platform", tags=["Platform"])
app.include_router(diagnose.router, prefix="/diagnose", tags=["Diagnose"])
app.include_router(scrape.router, prefix="/scrape", tags=["Scrape"])
app.include_router(performance.router, prefix="/performance", tags=["Performance"])
app.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])
app.include_router(generate.router, prefix="/generate", tags=["Generate"])
app.include_router(export.router, prefix="/export", tags=["Export"])


# Serve dashboard
static_dir = os.path.join(os.path.dirname(__file__), "static")


@app.get("/dashboard")
def dashboard():
    return FileResponse(os.path.join(static_dir, "index.html"))


@app.get("/health")
def health_check():
    return {"status": "ok", "version": "0.1.0"}
