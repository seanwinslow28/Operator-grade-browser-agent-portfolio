from __future__ import annotations
import json, uuid, pathlib, time
from typing import Dict, Any, List

APPROVALS = pathlib.Path(__file__).resolve().parents[2] / ".artifacts" / "approvals.jsonl"
APPROVALS.parent.mkdir(parents=True, exist_ok=True)

def add_pending(action: Dict[str, Any]) -> str:
    rec = {"id": str(uuid.uuid4()), "status": "pending", "ts": time.time(), "action": action}
    with APPROVALS.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec["id"]

def list_all() -> List[Dict[str, Any]]:
    if not APPROVALS.exists():
        return []
    return [json.loads(x) for x in APPROVALS.read_text().splitlines() if x.strip()]

def approve(approval_id: str) -> bool:
    items = list_all()
    changed = False
    for it in items:
        if it["id"] == approval_id:
            it["status"] = "approved"
            changed = True
    APPROVALS.write_text("\n".join(json.dumps(x) for x in items))
    return changed

def is_approved(action: Dict[str, Any]) -> bool:
    # naive: match by action stringification
    key = json.dumps(action, sort_keys=True)
    for it in list_all():
        if it["status"] == "approved" and json.dumps(it["action"], sort_keys=True) == key:
            return True
    return False
