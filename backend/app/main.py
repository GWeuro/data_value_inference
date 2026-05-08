from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import settings
from .api.v1 import routes_health, routes_jobs, routes_reviews

app = FastAPI(title="Data Value Inference Engine", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_health.router, prefix="/api/v1")
app.include_router(routes_jobs.router, prefix="/api/v1")
app.include_router(routes_reviews.router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"status": "ok", "app": app.title}
