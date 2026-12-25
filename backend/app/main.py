"""FastAPI application entrypoint for InvariantX."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import health, reviews
from app.core.config import get_settings
from app.core.exceptions import InvariantXError
from app.core.logging import get_logger, setup_logging
from app.database.connection import init_db

settings = get_settings()
setup_logging(settings.log_level)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database tables on startup."""
    init_db()
    logger.info("InvariantX backend initialized", extra={"extra_data": {"version": settings.app_version}})
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Evidence-Driven Multi-Agent Application Security and Code Review Framework",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(InvariantXError)
async def invariantx_exception_handler(_request: Request, exc: InvariantXError) -> JSONResponse:
    """Handle domain exceptions with consistent JSON responses."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.message, "detail": exc.detail},
    )


app.include_router(health.router)
app.include_router(reviews.router)
