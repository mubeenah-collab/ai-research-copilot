"""
FastAPI Application Factory — Presentation Layer.

Separating the app factory (create_app) from the server entry point (main.py)
allows tests to instantiate the app without starting uvicorn, enabling
proper async test clients via httpx.AsyncClient.

Responsibilities:
  - Create the FastAPI instance
  - Register CORS middleware
  - Register all API routers (lazily — missing modules are skipped with a warning)
  - Register global exception handlers (domain errors → HTTP responses)
  - Register infrastructure routes (/health, /metrics)
  - Manage application lifespan (startup + shutdown hooks)
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.config.settings import get_settings
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


# ── Lifespan ─────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application startup and shutdown lifecycle.

    STARTUP (before first request):
      1. Configure logging
      2. Ensure upload directories exist
      3. Initialise database engine (lazy singleton)

    SHUTDOWN (after last request):
      1. Dispose database engine and close all pool connections
    """
    settings = get_settings()

    # ── Startup ───────────────────────────────────────────────────────────────
    from src.config.logging_config import configure_logging
    configure_logging(settings)

    logger.info(
        "Starting AI Copilot",
        extra={
            "extra": {
                "app": settings.APP_NAME,
                "version": settings.APP_VERSION,
                "env": settings.APP_ENV,
                "debug": settings.DEBUG,
            }
        },
    )

    # Ensure all upload directories exist
    for directory in (
        settings.upload_raw_dir,
        settings.upload_processed_dir,
        settings.upload_cache_dir,
    ):
        os.makedirs(directory, exist_ok=True)

    logger.info("Upload directories ready: %s", settings.UPLOAD_BASE_DIR)

    # Warm up the database engine
    from src.config.database_config import get_engine
    _ = get_engine()
    logger.info("Database engine initialised")

    yield  # ←── Application serves requests here

    # ── Shutdown ──────────────────────────────────────────────────────────────
    logger.info("Shutting down AI Copilot — cleaning up resources")

    from src.config.database_config import close_db_connections
    await close_db_connections()

    logger.info("Shutdown complete")


# ── Application Factory ───────────────────────────────────────────────────────

def create_app() -> FastAPI:
    """Create and fully configure the FastAPI application.

    Called by uvicorn (via --factory flag) and by tests.

    Returns:
        Configured FastAPI application instance.
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "AI Copilot — A multimodal RAG-powered assistant.\n\n"
            "Supports textual documents (PDF, DOCX, PPTX, CSV, XLSX) via the RAG pipeline "
            "and visual content (images, charts, diagrams) via Gemini Vision. "
            "CrewAI agents orchestrate complex multi-step reasoning tasks."
        ),
        contact={"name": "AI Copilot Team"},
        license_info={"name": "MIT"},
        debug=settings.DEBUG,
        lifespan=lifespan,
        # Disable docs in production for security
        docs_url="/api/docs" if not settings.is_production else None,
        redoc_url="/api/redoc" if not settings.is_production else None,
        openapi_url="/api/openapi.json" if not settings.is_production else None,
    )

    _add_cors(app, settings)
    _add_middleware(app)
    _add_exception_handlers(app)
    _add_routers(app)
    _add_internal_routes(app, settings)

    logger.debug("FastAPI application fully configured")
    return app


# ── Private helpers ───────────────────────────────────────────────────────────

def _add_cors(app: FastAPI, settings) -> None:  # type: ignore[no-untyped-def]
    """Configure Cross-Origin Resource Sharing."""
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=settings.ALLOWED_METHODS,
        allow_headers=settings.ALLOWED_HEADERS,
        expose_headers=["X-Trace-ID", "X-Process-Time"],
    )


def _add_middleware(app: FastAPI) -> None:
    """Register custom Starlette middleware.

    Middleware is added in reverse order of execution:
    the last added is the outermost (first to run on request).
    Full middleware will be implemented in Module 15 (Monitoring).
    """
    # Middleware stubs — will be registered in Module 15
    # app.add_middleware(RequestLoggerMiddleware)
    pass


def _add_routers(app: FastAPI) -> None:
    """Register all API routers.

    Each import is wrapped in try/except so that missing modules
    (implemented in later modules) do not crash startup.
    The warning clearly indicates which router is not yet available.
    """
    V1 = "/api/v1"

    _try_include(app, "src.presentation.api.v1.routers.auth_router",
                 "router", prefix=f"{V1}/auth", tags=["Authentication"])

    _try_include(app, "src.presentation.api.v1.routers.document_router",
                 "router", prefix=f"{V1}/documents", tags=["Documents"])

    _try_include(app, "src.presentation.api.v1.routers.ai_router",
                 "router", prefix=f"{V1}/ai", tags=["AI"])


def _try_include(
    app: FastAPI,
    module_path: str,
    attr: str,
    **kwargs,  # type: ignore[no-untyped-def]
) -> None:
    """Attempt to import and register a router; log warning if not yet implemented."""
    try:
        import importlib
        module = importlib.import_module(module_path)
        router = getattr(module, attr)
        app.include_router(router, **kwargs)
        logger.debug("Router registered: %s", module_path)
    except (ImportError, AttributeError):
        logger.warning("Router not yet implemented — skipping: %s", module_path)


def _add_exception_handlers(app: FastAPI) -> None:
    """Map domain errors to appropriate HTTP responses.

    Handler order matters: more specific exceptions must be registered BEFORE
    their parent classes, otherwise the parent handler catches everything.
    """
    from src.domain.errors.not_found_error import NotFoundError
    from src.domain.errors.unauthorized_error import UnauthorizedError
    from src.domain.errors.validation_error import DomainValidationError
    from src.domain.errors.domain_error import DomainError

    @app.exception_handler(NotFoundError)
    async def _handle_not_found(request: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": exc.message, "error": "NOT_FOUND"},
        )

    @app.exception_handler(UnauthorizedError)
    async def _handle_unauthorized(request: Request, exc: UnauthorizedError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"detail": exc.message, "error": "UNAUTHORIZED"},
            headers={"WWW-Authenticate": "Bearer"},
        )

    @app.exception_handler(DomainValidationError)
    async def _handle_validation(request: Request, exc: DomainValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": exc.message, "error": "VALIDATION_ERROR"},
        )

    @app.exception_handler(DomainError)
    async def _handle_domain_error(request: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": exc.message, "error": "DOMAIN_ERROR"},
        )

    @app.exception_handler(Exception)
    async def _handle_unhandled(request: Request, exc: Exception) -> JSONResponse:
        logger.exception(
            "Unhandled exception",
            extra={"extra": {"path": str(request.url), "method": request.method}},
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "An unexpected error occurred. Please try again.",
                "error": "INTERNAL_SERVER_ERROR",
            },
        )


def _add_internal_routes(app: FastAPI, settings) -> None:  # type: ignore[no-untyped-def]
    """Register infrastructure / operational routes."""

    @app.get(
        "/health",
        tags=["Infrastructure"],
        summary="Health Check",
        response_model=dict,
    )
    async def health_check() -> dict:
        """Returns application health status.

        Used by Docker HEALTHCHECK and load balancers.
        """
        return {
            "status": "healthy",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": settings.APP_ENV,
        }

    if settings.ENABLE_METRICS:
        @app.get(
            "/metrics",
            tags=["Infrastructure"],
            summary="Application Metrics",
            response_model=dict,
        )
        async def get_metrics() -> dict:
            """Returns collected application performance metrics.

            Includes timing summaries (p50/p95/p99) and counters.
            Disable in production if metrics are exposed to untrusted networks.
            """
            from src.monitoring.metrics import metrics
            return metrics.get_snapshot()
