from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .core.config import settings
from .core.logging_config import LoggingMiddleware
from .api.v1 import routes_health, routes_jobs, routes_reviews, routes_auth, routes_fields, routes_projects, routes_opportunities, routes_valuation, routes_reports, routes_delivery, routes_model_runs
from .db.session import Base, engine
# Import models to ensure they are registered on the Base metadata
from .models.job import InferenceJob, RawField
from .models.llm import InferenceResult
from .models.user import RefreshSession, User
from .models.project import Project, BusinessBrief
from .models.opportunity import OpportunityCard, BusinessObject
from .models.valuation import DataGap, ValuationVariable
from .models.report import Report, AssetVersion
from .models import alpha  # noqa: F401
from .models import evidence  # noqa: F401

app = FastAPI(title="Data Value Inference Engine", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(LoggingMiddleware)


@app.on_event("startup")
async def on_startup():
    # Only automatically create tables in dev/test if explicitly allowed (baseline for schema migration)
    # Production environments MUST use Alembic migrations
    import os
    auto_create = os.getenv("AUTO_CREATE_TABLES", "false").lower() == "true"
    if settings.env in ("dev", "test") and auto_create:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)


app.include_router(routes_health.router, prefix="/api/v1")
app.include_router(routes_auth.router, prefix="/api/v1")
app.include_router(routes_jobs.router, prefix="/api/v1")
app.include_router(routes_reviews.router, prefix="/api/v1")
app.include_router(routes_fields.router, prefix="/api/v1")
app.include_router(routes_projects.router, prefix="/api/v1")
app.include_router(routes_opportunities.router, prefix="/api/v1")
app.include_router(routes_valuation.router, prefix="/api/v1")
app.include_router(routes_reports.router, prefix="/api/v1")
app.include_router(routes_delivery.router, prefix="/api/v1")
app.include_router(routes_model_runs.router, prefix="/api/v1")

frontend_path = Path(__file__).resolve().parents[2] / "frontend"
frontend_dist_path = frontend_path / "dist"
frontend_root = frontend_dist_path if frontend_dist_path.exists() else frontend_path

assets_path = frontend_root / "assets"
if assets_path.exists():
    app.mount("/assets", StaticFiles(directory=assets_path), name="frontend-assets")


@app.get("/favicon.png", include_in_schema=False)
async def favicon():
    favicon_path = frontend_root / "favicon.png"
    if favicon_path.exists():
        return FileResponse(favicon_path)
    return FileResponse(frontend_path / "favicon.png")


@app.get("/{full_path:path}", include_in_schema=False)
async def serve_frontend(full_path: str):
    requested_path = frontend_root / full_path
    if requested_path.is_file():
        return FileResponse(requested_path)
    return FileResponse(frontend_root / "index.html")
