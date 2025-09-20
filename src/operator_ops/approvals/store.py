from __future__ import annotations

import json
import threading
import time
import uuid
from pathlib import Path
from typing import Any

_STORE = Path(__file__).resolve().parents[2] / ".artifacts" / "approvals.jsonl"
_LOCK = threading.Lock()


def _ensure_store():
    _STORE.parent.mkdir(parents=True, exist_ok=True)
    if not _STORE.exists():
        _STORE.write_text("", encoding="utf-8")


def upsert_approval(rec: dict) -> None:
    """
    Idempotent write by approval_id. Maintains status_history = [{status, at, note?}].
    """
    _ensure_store()
    with _LOCK:
        items = []
        by_id = {}
        for line in _STORE.read_text(encoding="utf-8").splitlines():
            try:
                obj = json.loads(line)
                if "approval_id" in obj:
                    by_id[obj["approval_id"]] = obj
                elif "id" in obj:  # Support old format
                    by_id[obj["id"]] = obj
                else:
                    items.append(obj)
            except Exception:
                continue
        aid = rec.get("approval_id") or rec.get("id")
        if not aid:
            aid = str(uuid.uuid4())
            rec["approval_id"] = aid
        prev = by_id.get(aid, {})
        hist = prev.get("status_history", [])
        status = rec.get("status", prev.get("status", "pending"))
        if not hist or hist[-1].get("status") != status:
            hist.append({"status": status, "at": int(time.time() * 1000), "note": rec.get("note")})
        merged = {**prev, **rec, "approval_id": aid, "status": status, "status_history": hist}
        by_id[aid] = merged
        # write back
        lines = [json.dumps(v, ensure_ascii=False) for v in (list(by_id.values()) + items)]
        _STORE.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def add_pending(action: dict[str, Any]) -> str:
    rec = {
        "approval_id": str(uuid.uuid4()),
        "status": "pending",
        "ts": time.time(),
        "action": action,
    }
    upsert_approval(rec)
    return rec["approval_id"]


def list_all() -> list[dict[str, Any]]:
    _ensure_store()
    if not _STORE.exists():
        return []
    items = []
    for line in _STORE.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                items.append(json.loads(line))
            except Exception:
                continue
    return items


def approve(approval_id: str, note: str = "") -> bool:
    items = list_all()
    for it in items:
        aid = it.get("approval_id") or it.get("id")
        if aid == approval_id:
            it["status"] = "approved"
            if note:
                it["note"] = note
            upsert_approval(it)
            return True
    return False


def reject(approval_id: str, reason: str = "") -> bool:
    items = list_all()
    for it in items:
        aid = it.get("approval_id") or it.get("id")
        if aid == approval_id:
            it["status"] = "rejected"
            if reason:
                it["reason"] = reason
            upsert_approval(it)
            return True
    return False


def is_approved(action: dict[str, Any]) -> bool:
    # naive: match by action stringification
    key = json.dumps(action, sort_keys=True)
    for it in list_all():
        if it["status"] == "approved" and json.dumps(it.get("action", {}), sort_keys=True) == key:
            return True
    return False


# Backwards compatibility
APPROVALS = _STORE
