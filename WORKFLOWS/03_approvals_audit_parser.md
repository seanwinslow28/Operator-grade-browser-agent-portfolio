# 2) Approvals hardening + offline audit parser

**Goal:** Idempotent approvals store with `status_history`; parser computes `action_coverage`, `tool_precision/recall`, `approval_roundtrip_ms`; `verify()` sets `metrics.groundedness`.

**Edits**
- `src/operator_ops/approvals/store.py`: upsert writes; append-only `status_history`; crash-safe fs writes.
- `src/operator_ops/evals/offline/audit_parser.py`: read latest `audit.jsonl` and compute metrics.
- `src/operator_ops/agent/nodes.py::verify()`: set groundedness (1.0 only if planned==executed).

**Run**
```powershell
python -m operator_ops.cli run-scenario --name local-expense --headful
python -m operator_ops.cli approvals --approve <id>
python -m operator_ops.cli run-scenario --name local-expense --headful
```
