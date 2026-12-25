"""Health check API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.connection import get_db

router = APIRouter(tags=["health"])


@router.get("/api/v1/health")
def health_check(db: Session = Depends(get_db)) -> dict:
    """Return backend and SQLite database availability."""
    settings = get_settings()
    db_status = "connected"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "unavailable"

    return {
        "status": "ok" if db_status == "connected" else "degraded",
        "app": settings.app_name,
        "version": settings.app_version,
        "database": db_status,
    }
