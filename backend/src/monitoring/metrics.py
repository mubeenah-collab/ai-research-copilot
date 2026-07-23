"""
Metrics Collection — Monitoring Layer.

Thread-safe in-memory metrics store for tracking application performance.

Tracked metrics:
  api_latency_ms        : HTTP response time per endpoint
  ai_response_time_ms   : Time for Gemini to generate a response
  retrieval_time_ms     : Time for ChromaDB semantic retrieval
  embedding_time_ms     : Time to generate embeddings
  document_processing_ms: Time to process/ingest a document

Tracked counters:
  requests.total        : Total HTTP requests
  requests.errors       : Total HTTP 4xx/5xx responses
  token_usage.{model}.prompt     : Cumulative prompt tokens used
  token_usage.{model}.completion : Cumulative completion tokens used

Architecture note:
  This is a simple single-process in-memory store suitable for
  development and single-instance deployments. For production at
  scale, replace with Prometheus client + Grafana or OpenTelemetry.

Usage:
    from src.monitoring.metrics import metrics

    # As a context manager (auto-times and records):
    with metrics.measure("retrieval_time_ms", {"collection": "docs"}):
        results = await chroma.query(...)

    # Record token usage after an LLM call:
    metrics.record_token_usage(
        prompt_tokens=512,
        completion_tokens=256,
        model="gemini-1.5-pro",
    )
"""
from __future__ import annotations

import time
from collections import defaultdict
from contextlib import contextmanager
from dataclasses import dataclass, field
from threading import Lock
from typing import Generator, Optional

from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


@dataclass
class MetricSample:
    """A single timed measurement with metadata labels."""
    value_ms: float
    timestamp: float = field(default_factory=time.monotonic)
    labels: dict[str, str] = field(default_factory=dict)


class MetricsCollector:
    """Thread-safe in-memory metrics store.

    Maintains a sliding window of samples (evicted after `retention_seconds`)
    and a set of monotonically increasing counters.
    """

    def __init__(self, retention_seconds: int = 3600) -> None:
        self._lock = Lock()
        self._retention = retention_seconds
        self._samples: dict[str, list[MetricSample]] = defaultdict(list)
        self._counters: dict[str, int] = defaultdict(int)

    # ── Timer Context Manager ─────────────────────────────────────────────────

    @contextmanager
    def measure(
        self,
        metric_name: str,
        labels: Optional[dict[str, str]] = None,
    ) -> Generator[None, None, None]:
        """Context manager that records execution time for the enclosed block.

        Args:
            metric_name: Name of the metric (e.g. "retrieval_time_ms").
            labels:      Optional key/value tags (e.g. {"endpoint": "/chat"}).

        Example:
            with metrics.measure("ai_response_time_ms", {"model": "gemini-1.5-pro"}):
                response = await llm.generate(prompt)
        """
        start = time.monotonic()
        try:
            yield
        finally:
            elapsed_ms = (time.monotonic() - start) * 1000
            self.record(metric_name, elapsed_ms, labels)

    # ── Recording ─────────────────────────────────────────────────────────────

    def record(
        self,
        metric_name: str,
        value_ms: float,
        labels: Optional[dict[str, str]] = None,
    ) -> None:
        """Record a timing measurement for a named metric.

        Args:
            metric_name: Metric identifier.
            value_ms:    Duration in milliseconds.
            labels:      Optional metadata tags.
        """
        sample = MetricSample(value_ms=value_ms, labels=labels or {})
        with self._lock:
            self._samples[metric_name].append(sample)
            self._evict_stale(metric_name)

    def increment(self, name: str, amount: int = 1) -> None:
        """Increment a named counter.

        Args:
            name:   Counter name (e.g. "requests.total").
            amount: Amount to increment by (default 1).
        """
        with self._lock:
            self._counters[name] += amount

    def record_token_usage(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model: str = "gemini-1.5-pro",
    ) -> None:
        """Record LLM token consumption for a single API call.

        Args:
            prompt_tokens:     Number of input/prompt tokens used.
            completion_tokens: Number of output/completion tokens generated.
            model:             Model identifier for grouping.
        """
        with self._lock:
            self._counters[f"token_usage.{model}.prompt"] += prompt_tokens
            self._counters[f"token_usage.{model}.completion"] += completion_tokens
            self._counters[f"token_usage.{model}.total"] += prompt_tokens + completion_tokens

        logger.debug(
            "Token usage recorded",
            extra={
                "extra": {
                    "model": model,
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                }
            },
        )

    # ── Query ─────────────────────────────────────────────────────────────────

    def get_summary(self, metric_name: str) -> dict[str, float | int]:
        """Compute statistical summary for a named metric.

        Returns:
            Dict with count, avg_ms, min_ms, max_ms, p50_ms, p95_ms, p99_ms.
            Empty dict if no samples recorded.
        """
        with self._lock:
            samples = self._samples.get(metric_name, [])
            if not samples:
                return {}
            values = sorted(s.value_ms for s in samples)
            n = len(values)
            return {
                "count": n,
                "avg_ms": round(sum(values) / n, 2),
                "min_ms": round(values[0], 2),
                "max_ms": round(values[-1], 2),
                "p50_ms": round(values[max(0, int(n * 0.50) - 1)], 2),
                "p95_ms": round(values[max(0, int(n * 0.95) - 1)], 2),
                "p99_ms": round(values[max(0, int(n * 0.99) - 1)], 2),
            }

    def get_snapshot(self) -> dict:
        """Return a complete metrics snapshot suitable for a /metrics endpoint.

        Returns:
            Dict with 'timings' (per-metric summaries) and 'counters'.
        """
        with self._lock:
            metric_names = list(self._samples.keys())
            counters = dict(self._counters)

        return {
            "timings": {name: self.get_summary(name) for name in metric_names},
            "counters": counters,
        }

    def reset(self) -> None:
        """Clear all samples and counters. Primarily for testing."""
        with self._lock:
            self._samples.clear()
            self._counters.clear()

    # ── Housekeeping ──────────────────────────────────────────────────────────

    def _evict_stale(self, metric_name: str) -> None:
        """Remove samples outside the retention window. Must be called under lock."""
        cutoff = time.monotonic() - self._retention
        self._samples[metric_name] = [
            s for s in self._samples[metric_name] if s.timestamp > cutoff
        ]


# ── Global singleton ──────────────────────────────────────────────────────────
# Import and use this object directly:
#   from src.monitoring.metrics import metrics
metrics = MetricsCollector()
