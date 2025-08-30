from __future__ import annotations
import os, contextlib
from typing import Any, Dict

Langfuse = None
with contextlib.suppress(Exception):
    from langfuse import Langfuse  # v3

def get_tracer():
    if Langfuse and os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY"):
        return Langfuse(
            public_key=os.environ["LANGFUSE_PUBLIC_KEY"],
            secret_key=os.environ["LANGFUSE_SECRET_KEY"],
            host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com"),
        )
    return None

def trace(event: str, data: Dict | None = None) -> None:
    tracer = get_tracer()
    if tracer:
        tracer.create_event(
            name=event,
            input=data or {},
            metadata={"source": "browser_agent"}
        )
    else:
        print(f"[TRACE] {event}: {data or {}}")
