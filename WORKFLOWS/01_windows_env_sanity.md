# 0) Windows env sanity & baseline artifacts

**Goal:** Create venv, install browsers, run headful `local-expense` to generate `.artifacts/run-*` with `audit.jsonl`, `screens/`, and (on close) `videos/`.

**Claude Code / Cursor — PowerShell**

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
python -m pip install -U pip wheel
pip install -r requirements.txt
python -m playwright install chromium

$env:PYTHONPATH = (Get-Location).Path + "\src"

# Run headful; pause at approval
python -m operator_ops.cli run-scenario --name local-expense --headful

# In a second terminal: approve then re-run
python -m operator_ops.cli approvals --list
python -m operator_ops.cli approvals --approve <approval_id>
python -m operator_ops.cli run-scenario --name local-expense --headful
```
**Notes:** If PowerShell blocks activation, run `Get-ExecutionPolicy -List` and consider `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (see Microsoft docs in SOURCES.md).
