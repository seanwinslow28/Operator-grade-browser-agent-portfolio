# 5) Offline evals & CI gates

**Goal:** Keep regressions loud; write `.artifacts/metrics.json`; enforce gates in CI.

**Run (mock mode)**
```powershell
$env:MOCK_EVALS="1"
python -m operator_ops.evals.offline.agent_task_eval --dataset src/operator_ops/evals/offline/datasets/samples.yaml --out .artifacts/metrics.json
python -m operator_ops.evals.check_gates --metrics .artifacts/metrics.json --gates src/operator_ops/evals/offline/gates.yaml
```
