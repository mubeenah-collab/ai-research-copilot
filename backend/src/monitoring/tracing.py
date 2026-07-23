"""
Request Tracing — Monitoring Layer.

Provides lightweight per-request tracing using Python contextvars.
Each incoming HTTP request is assigned a unique trace ID that propagates
through all async tasks for that request — enabling correlation of logs
across the RAG pipeline, AI calls, database queries, and responses.

Architecture:
  The trace context lives in a ContextVar — it's automatically scoped
  to the current async task and is NOT shared between concurrent requests.
  No locks required.

Integration:
  The AuthMiddleware / RequestLoggerMiddleware (Module 15) will call
  start_trace() at the beginning of each request.

Usage:
    from src.monitoring.tracing import start_trace, get_trace_id, get_current_trace

    # In middleware (once per request):
    ctx = start_trace(path="/api/v1/chat", method="POST")

    # In any downstream function (reads the ambient trace):
    trace_id = get_trace_id()  # for log correlation
    ctx = get_current_trace()

    # Create named spans inside the trace:
    span = ctx.start_span("rag_retrieval", tags={"collection": "docs"})
    results = await chroma.query(...)
    span.finish()
"""
from __future__ import annotations

import time
import uuid
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Optional

from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)

# ── Context variable — one TraceContext per async task (request) ───────────────
_trace_ctx: ContextVar[Optional["TraceContext"]] = ContextVar(
    "_trace_ctx", default=None
)


# ── Data classes ──────────────────────────────────────────────────────────────

@dataclass
class TraceSpan:
    """A named timing segment within a trace.

    Attributes:
        name:       Descriptive span name (e.g. "rag_retrieval", "llm_call")
        start_time: Monotonic clock at span creation
        end_time:   Monotonic clock when finish() is called (None until then)
        tags:       Key/value metadata (e.g. {"model": "gemini-1.5-pro"})
    """
    name: str
    start_time: float = field(default_factory=time.monotonic)
    end_time: Optional[float] = None
    tags: dict[str, str] = field(default_factory=dict)

    @property
    def duration_ms(self) -> Optional[float]:
        """Elapsed duration in milliseconds, or None if span is still open."""
        if self.end_time is None:
            return None
        return round((self.end_time - self.start_time) * 1000, 2)

    def finish(self) -> "TraceSpan":
        """Close this span and record its end time. Returns self for chaining."""
        self.end_time = time.monotonic()
        return self


@dataclass
class TraceContext:
    """Full tracing context for a single HTTP request.

    Attributes:
        trace_id:       Unique hex ID for this request (16 bytes / 32 hex chars)
        request_path:   HTTP path (e.g. "/api/v1/chat")
        request_method: HTTP method (e.g. "POST")
        user_id:        Authenticated user ID, if known
        spans:          Ordered list of recorded spans
        start_time:     When the request was received
    """
    trace_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    request_path: str = ""
    request_method: str = ""
    user_id: Optional[str] = None
    spans: list[TraceSpan] = field(default_factory=list)
    start_time: float = field(default_factory=time.monotonic)

    @property
    def total_duration_ms(self) -> float:
        """Total elapsed time since request start, in milliseconds."""
        return round((time.monotonic() - self.start_time) * 1000, 2)

    def start_span(
        self,
        name: str,
        tags: Optional[dict[str, str]] = None,
    ) -> TraceSpan:
        """Create and register a new span within this trace.

        Args:
            name: Descriptive span name.
            tags: Optional key/value metadata.

        Returns:
            Open TraceSpan — call .finish() when the operation completes.
        """
        span = TraceSpan(name=name, tags=tags or {})
        self.spans.append(span)
        return span

    def to_log_dict(self) -> dict:
        """Serialise trace context for structured log output."""
        return {
            "trace_id": self.trace_id,
            "path": self.request_path,
            "method": self.request_method,
            "user_id": self.user_id,
            "duration_ms": self.total_duration_ms,
            "spans": [
                {
                    "name": s.name,
                    "duration_ms": s.duration_ms,
                    "tags": s.tags,
                }
                for s in self.spans
            ],
        }


# ── Public API ────────────────────────────────────────────────────────────────

def start_trace(
    path: str,
    method: str,
    trace_id: Optional[str] = None,
    user_id: Optional[str] = None,
) -> TraceContext:
    """Create and activate a TraceContext for the current async task.

    Should be called once at the start of each request (in middleware).

    Args:
        path:     HTTP request path.
        method:   HTTP method.
        trace_id: Pre-existing trace ID (e.g. from X-Trace-ID header).
        user_id:  Authenticated user ID if already known.

    Returns:
        The newly created and activated TraceContext.
    """
    ctx = TraceContext(
        trace_id=trace_id or uuid.uuid4().hex,
        request_path=path,
        request_method=method,
        user_id=user_id,
    )
    _trace_ctx.set(ctx)
    logger.debug(
        "Trace started",
        extra={"extra": {"trace_id": ctx.trace_id, "path": path, "method": method}},
    )
    return ctx


def get_current_trace() -> Optional[TraceContext]:
    """Return the active TraceContext for the current async task.

    Returns:
        Active TraceContext, or None if called outside a traced request.
    """
    return _trace_ctx.get()


def get_trace_id() -> str:
    """Return the current trace ID.

    Returns:
        Active trace ID hex string, or a freshly generated one if no
        trace is active (safe to call anywhere, will never raise).
    """
    ctx = _trace_ctx.get()
    return ctx.trace_id if ctx else uuid.uuid4().hex


def finish_trace() -> None:
    """Log the completed trace and clear the context variable.

    Should be called at the end of each request (in middleware).
    """
    ctx = _trace_ctx.get()
    if ctx is None:
        return

    logger.info(
        "Request trace complete",
        extra={"extra": ctx.to_log_dict()},
    )
    _trace_ctx.set(None)


def set_trace_user(user_id: str) -> None:
    """Attach an authenticated user ID to the current trace.

    Call this after authentication succeeds so all subsequent log
    entries for the request include the user ID.

    Args:
        user_id: The authenticated user's ID.
    """
    ctx = _trace_ctx.get()
    if ctx is not None:
        ctx.user_id = user_id
