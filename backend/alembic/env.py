"""
Alembic Migration Environment.

Configures the async SQLAlchemy engine for running migrations.
The database URL is loaded from application settings (never hardcoded).

Usage:
    # Apply all pending migrations
    alembic upgrade head

    # Rollback one migration
    alembic downgrade -1

    # Auto-generate a new migration from model changes
    alembic revision --autogenerate -m "describe your change"

    # View migration history
    alembic history --verbose
"""
from __future__ import annotations

import asyncio
import os
import sys
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import create_async_engine

# ── Ensure the backend root is on the Python path ───────────────────────────
# Allows `from src.config.settings import get_settings` to resolve correctly
# when alembic is run from the backend/ directory.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.settings import get_settings

# Import all models so Alembic discovers them for autogenerate.
# Add new model imports here as each module is implemented.
from src.infrastructure.database.base import Base  # noqa: F401 — required for metadata

# Future model imports (uncomment as each module is implemented):
# from src.infrastructure.database.models.user_model import UserModel        # noqa: F401
# from src.infrastructure.database.models.document_model import DocumentModel # noqa: F401
# from src.infrastructure.database.models.chunk_model import ChunkModel      # noqa: F401
# from src.infrastructure.database.models.conversation_model import ConversationModel  # noqa: F401
# from src.infrastructure.database.models.message_model import MessageModel  # noqa: F401
# from src.infrastructure.database.models.report_model import ReportModel    # noqa: F401
# from src.infrastructure.database.models.session_model import SessionModel  # noqa: F401

# ── Alembic config object ────────────────────────────────────────────────────
config = context.config

# Set up Python logging from alembic.ini [loggers] section
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Target metadata for schema autogeneration
target_metadata = Base.metadata

_settings = get_settings()


def get_database_url() -> str:
    """Return the database URL from application settings."""
    return _settings.DATABASE_URL


# ── Offline mode ─────────────────────────────────────────────────────────────
def run_migrations_offline() -> None:
    """Run migrations without a live database connection.

    Generates SQL script to stdout. Useful for reviewing migrations
    before applying them in production.
    """
    url = get_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()


# ── Online mode ──────────────────────────────────────────────────────────────
def do_run_migrations(connection) -> None:  # type: ignore[no-untyped-def]
    """Execute migrations using a live connection."""
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Create an async engine and run migrations online."""
    connectable = create_async_engine(
        get_database_url(),
        poolclass=pool.NullPool,  # Migrations don't benefit from pooling
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    """Entry point for online migration mode."""
    asyncio.run(run_async_migrations())


# ── Dispatch ─────────────────────────────────────────────────────────────────
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
