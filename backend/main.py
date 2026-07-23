"""
Application Entry Point.

Bootstraps and starts the Uvicorn ASGI server with the FastAPI application.

Run modes:
  Development:  python main.py
                (auto-reload enabled via DEBUG=true in .env)

  Production:   python main.py
                (or via Docker: CMD ["python", "main.py"])

  Uvicorn CLI:  uvicorn src.app:create_app --factory --host 0.0.0.0 --port 8000

  Gunicorn:     gunicorn src.app:create_app --worker-class uvicorn.workers.UvicornWorker
"""
from __future__ import annotations

import sys

import uvicorn

from src.config.settings import get_settings


def main() -> int:
    """Bootstrap and start the application server.

    Returns:
        Exit code (0 = success).
    """
    settings = get_settings()

    uvicorn.run(
        # Use factory mode so uvicorn calls create_app() per worker process
        # rather than importing a module-level app instance.
        app="src.app:create_app",
        factory=True,
        host=settings.HOST,
        port=settings.PORT,
        # Use 1 worker in debug mode — reload doesn't work with multiple workers
        workers=1 if settings.DEBUG else settings.WORKERS,
        reload=settings.DEBUG,
        reload_dirs=["src"] if settings.DEBUG else None,
        log_level=settings.LOG_LEVEL.lower(),
        access_log=not settings.is_production,  # Handled by our middleware in production
        loop="asyncio",
        # HTTP/1.1 keep-alive timeout
        timeout_keep_alive=30,
    )

    return 0


if __name__ == "__main__":
    sys.exit(main())
