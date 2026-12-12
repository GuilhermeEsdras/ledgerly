"""Lightweight database readiness probe with a short timeout and graceful fallback."""

import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeoutError
from dataclasses import dataclass
from typing import Literal

from sqlalchemy import text

from app.infrastructure.db.engine import SessionFactory

DatabaseProbeState = Literal["reachable", "warming", "unavailable"]


@dataclass(frozen=True, slots=True)
class DatabaseProbe:
    """Result of a quick PostgreSQL readiness check."""

    ok: bool
    state: DatabaseProbeState
    latency_ms: int | None = None


def probe_database(
    session_factory: SessionFactory, *, timeout_seconds: float = 1.5
) -> DatabaseProbe:
    """Measure PostgreSQL availability without blocking slow cold starts."""
    timeout = max(0.05, timeout_seconds)

    def _run_probe() -> int:
        start = time.perf_counter()
        with session_factory() as session:
            session.execute(text("SELECT 1"))
        elapsed_ms = (time.perf_counter() - start) * 1000
        return max(1, round(elapsed_ms))

    pool = ThreadPoolExecutor(max_workers=1)
    future = pool.submit(_run_probe)
    try:
        latency_ms = future.result(timeout=timeout)
        return DatabaseProbe(ok=True, state="reachable", latency_ms=latency_ms)
    except FutureTimeoutError:
        future.cancel()
        return DatabaseProbe(ok=False, state="warming", latency_ms=None)
    except Exception:
        return DatabaseProbe(ok=False, state="unavailable", latency_ms=None)
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
