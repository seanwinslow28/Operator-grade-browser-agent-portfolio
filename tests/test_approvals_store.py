from pathlib import Path

from operator_ops.approvals import store as store


def test_approvals_status_history(tmp_path: Path, monkeypatch):
    # Point store to a temp JSONL
    if hasattr(store, "_STORE"):
        monkeypatch.setattr(store, "_STORE", tmp_path / "approvals.jsonl", raising=False)

    aid = "appr-test-1"
    store.upsert_approval(
        {"approval_id": aid, "status": "pending", "action": {"kind": "purchase", "amount": 5.0}}
    )
    store.upsert_approval({"approval_id": aid, "status": "approved", "note": "ok"})

    items = store.list_all() if hasattr(store, "list_all") else []
    rec = next((x for x in items if x.get("approval_id") == aid), None)
    assert rec is not None
    hist = rec.get("status_history") or []
    assert len(hist) >= 2
    assert hist[-1]["status"] == "approved"
