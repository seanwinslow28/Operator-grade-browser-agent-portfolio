# src/operator_ops/instrumentation/tracing.py
from __future__ import annotations

import os
import time
from contextlib import contextmanager
from typing import Any

try:
    # Langfuse v3 SDK import (keep soft; code must no-op if not installed/keys absent)
    from langfuse import Langfuse
except Exception:
    Langfuse = None  # type: ignore

_TRACER = None


def _enabled() -> bool:
    return (
        Langfuse is not None
        and bool(os.getenv("LANGFUSE_PUBLIC_KEY"))
        and bool(os.getenv("LANGFUSE_SECRET_KEY"))
    )


def _get_tracer():
    global _TRACER
    if not _enabled():
        return None
    if _TRACER is None:
        _TRACER = Langfuse(
            public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
            secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
            host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com"),
        )
    return _TRACER


def trace_event(name: str, data: dict[str, Any] | None = None, session_id: str | None = None):
    """Fire-and-forget event; safe no-op."""
    lf = _get_tracer()
    if not lf:
        return
    try:
        lf.event(name=name, input=data or {}, session_id=session_id)
    except Exception:
        # never break the agent because of tracing
        pass


@contextmanager
def span(name: str, metadata: dict[str, Any] | None = None, session_id: str | None = None):
    """
    Context manager for a timed span. On success/failure, ends the span.
    This uses generic v3-style APIs: lf.trace(...).end(), lf.trace.add_tags/update if available.
    Falls back to events if full span API differs; never raises.
    """
    lf = _get_tracer()
    start = time.time()
    span_obj = None
    if lf:
        try:
            span_obj = lf.trace(name=name, session_id=session_id, metadata=metadata or {})
        except Exception:
            span_obj = None
    error = None
    try:
        yield span_obj
    except Exception as e:
        error = e
        raise
    finally:
        dur_ms = int((time.time() - start) * 1000)
        if span_obj:
            try:
                if metadata:
                    # if API supports update/metadata/tags, attach duration
                    span_obj.update(metadata={**metadata, "duration_ms": dur_ms})
                span_obj.end()
            except Exception:
                pass
        else:
            # fallback: emit a simple event so we still see timing
            trace_event(f"{name}.end", {"duration_ms": dur_ms, **(metadata or {})})
        if error:
            trace_event(f"{name}.error", {"error": str(error), **(metadata or {})})
