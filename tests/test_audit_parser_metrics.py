import json
from pathlib import Path

from operator_ops.evals.offline.audit_parser import parse_audit


def test_audit_parser_synthetic(tmp_path: Path):
    audit = tmp_path / "audit.jsonl"
    lines = [
        {"ts": 1, "kind": "open_url"},
        {"ts": 2, "kind": "fill"},
        {"ts": 3, "kind": "approval_needed"},
        {"ts": 5, "kind": "click"},
        {"ts": 6, "kind": "extract_text"},
    ]
    audit.write_text("\n".join(json.dumps(x) for x in lines), encoding="utf-8")
    m = parse_audit(audit)
    assert 0.0 <= m["action_coverage"] <= 1.0
    assert m["tool_precision"] >= 0.5
    assert m["tool_recall"] >= 0.5
    # Parser may return None or numeric value for approval roundtrip
    assert m["approval_roundtrip_ms"] is None or isinstance(
        m["approval_roundtrip_ms"], (int, float)
    )
