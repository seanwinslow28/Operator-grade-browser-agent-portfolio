from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class EvalRecord:
    task_id: str
    groundedness: float
    answer_relevance: float
    tool_precision: float
    tool_recall: float
    latency_ms: float
    cost_usd: float
    tool_error_rate: float


def aggregate(records: list[EvalRecord]) -> dict[str, Any]:
    n = max(1, len(records))

    def avg(xs):
        return sum(xs) / n

    return {
        "groundedness": avg([r.groundedness for r in records]),
        "answer_relevance": avg([r.answer_relevance for r in records]),
        "tool_precision": avg([r.tool_precision for r in records]),
        "tool_recall": avg([r.tool_recall for r in records]),
        "latency_p95_ms": max(r.latency_ms for r in records),
        "cost_per_task_usd": avg([r.cost_usd for r in records]),
        "tool_error_rate": avg([r.tool_error_rate for r in records]),
        "records": [asdict(r) for r in records],
    }
