"""
Database Configuration — Infrastructure Layer.

Manages the async SQLAlchemy engine and session factory lifecycle.
Provides the get_db_session FastAPI dependency for dependency injection.

Architecture note:
    This module belongs to the Infrastructure layer.
    Domain and Application layers never import from here directly —
    they depend only on repository interfaces defined in the Domain layer.
    The DI container (presentation/dependencies/injection.py) wires
    these session factories into concrete repository implementations.
"""
from __future__ import annotations

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from src.config.settings import get_settings
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)

# ── Module-level singletons ───────────────────────────────────────────────────
# Initialised lazily on first access via get_engine() / get_session_factory()
_engine: AsyncEngine | None = None
_session_factory: async_sessionmaker[AsyncSession] | None = None


def _build_engine(settings=None) -> AsyncEngine:  # type: ignore[no-untyped-def]
    """Construct the async SQLAlchemy engine from settings.

    Development:  NullPool (no connection reuse — avoids event-loop conflicts)
    Production:   Connection pool with configurable size, overflow, recycle
    """
    if settings is None:
        settings = get_settings()

    kwargs: dict = {
        "echo": settings.DATABASE_ECHO,
        "future": True,  # Use SQLAlchemy 2.0 style
    }

    if settings.is_production:
        kwargs.update(
            {
                "pool_size": settings.DATABASE_POOL_SIZE,
                "max_overflow": settings.DATABASE_MAX_OVERFLOW,
                "pool_timeout": settings.DATABASE_POOL_TIMEOUT,
                "pool_recycle": settings.DATABASE_POOL_RECYCLE,
                "pool_pre_ping": True,  # Reconnect on stale connections
            }
        )
    else:
        kwargs["poolclass"] = NullPool

    engine = create_async_engine(settings.DATABASE_URL, **kwargs)
    logger.info(
        "Database engine created",
        extra={
            "extra": {
                "db_url": settings.DATABASE_URL.split("@")[-1],  # Omit credentials
                "pool": "NullPool" if not settings.is_production else "QueuePool",
            }
        },
    )
    return engine


def get_engine() -> AsyncEngine:
    """Return the application-wide database engine (lazy singleton)."""
    global _engine
    if _engine is None:
        _engine = _build_engine()
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Return the async session factory (lazy singleton)."""
    global _session_factory
    if _session_factory is None:
        _session_factory = async_sessionmaker(
            bind=get_engine(),
            class_=AsyncSession,
            expire_on_commit=False,  # Avoid lazy-load errors after commit
            autocommit=False,
            autoflush=False,
        )
    return _session_factory


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields a transactional database session.

    Commits on successful completion, rolls back on any exception,
    and always closes the session.

    Usage in a router:
        @router.get("/items")
        async def list_items(db: AsyncSession = Depends(get_db_session)):
            result = await db.execute(select(ItemModel))
            return result.scalars().all()
    """
    factory = get_session_factory()
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def close_db_connections() -> None:
    """Dispose the engine and release all pool connections.

    Should be called during application shutdown (lifespan teardown).
    """
    global _engine, _session_factory
    if _engine is not None:
        await _engine.dispose()
        _engine = None
        _session_factory = None
        logger.info("Database engine disposed — all connections closed")
