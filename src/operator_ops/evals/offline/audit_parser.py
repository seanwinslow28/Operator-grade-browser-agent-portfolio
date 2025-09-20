# src/operator_ops/evals/offline/audit_parser.py
from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pathlib import Path


def parse_audit(audit_path: Path) -> dict[str, Any]:
    lines = [
        json.loads(x) for x in audit_path.read_text(encoding="utf-8").splitlines() if x.strip()
    ]
    kinds = [r.get("kind") for r in lines]
    planned = (
        set([r["planned_kind"] for r in lines if r.get("planned_kind")])
        if any("planned_kind" in r for r in lines)
        else set()
    )
    executed = set([k for k in kinds if k in {"open_url", "fill", "click", "extract_text"}])

    # Coverage = fraction of planned actions executed; if no explicit plan, use unique executed kinds as proxy
    denom = len(planned) or len(executed) or 1
    action_coverage = len(executed & planned) / denom if planned else 1.0

    # Precision/recall: treat executed kinds as predictions vs planned kinds as ground truth (coarse)
    inter = len(executed & planned) if planned else len(executed)
    tool_precision = inter / (len(executed) or 1)
    tool_recall = inter / (len(planned) or 1) if planned else 1.0

    # Approval roundtrip: first approval_needed to first approved click
    t_need = next(
        (r["ts"] for r in lines if r.get("kind") == "approval_needed" and "ts" in r), None
    )
    t_click = next((r["ts"] for r in lines if r.get("kind") == "click" and "ts" in r), None)
    approval_roundtrip_ms = (
        (t_click - t_need) if (t_need and t_click and t_click >= t_need) else None
    )

    return {
        "action_coverage": round(action_coverage, 3),
        "tool_precision": round(tool_precision, 3),
        "tool_recall": round(tool_recall, 3),
        "approval_roundtrip_ms": approval_roundtrip_ms,
    }
