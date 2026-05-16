from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.routes import health, lookups, records, search, statistics
from backend.app.core.config import settings

app = FastAPI(
    title="Data Explorer API",
    description="Search and summarize cleaned NYC TLC yellow taxi trip data.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(search.router, prefix="/api")
app.include_router(records.router, prefix="/api")
app.include_router(lookups.router, prefix="/api")
app.include_router(statistics.router, prefix="/api")

