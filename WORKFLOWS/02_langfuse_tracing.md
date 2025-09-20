# 1) Langfuse v3 tracing (planner/browser/verifier spans)

**Goal:** Instrument planner, verify, and browser actions (`open_url`, `fill`, `click`, `extract_text`) with v3 spans/events.

**Claude Code / Cursor — steps**
1. Edit `src/operator_ops/instrumentation/tracing.py` to expose:
   - `get_tracer()` (singleton client)
   - `trace_event(name, data)`
   - `span(name)` context manager with `add_tag()` and `.end()`
   - No-op cleanly if `LANGFUSE_*` env not set.
2. Wrap calls in:
   - `src/operator_ops/agent/nodes.py` → `planner()`, `verify()`
   - `src/operator_ops/browser/actions.py` → the four ops
3. Test:
```powershell
$env:LANGFUSE_PUBLIC_KEY="..."
$env:LANGFUSE_SECRET_KEY="..."
$env:LANGFUSE_HOST="https://cloud.langfuse.com"
python -m operator_ops.cli run-scenario --name local-expense --headful
```
**Accept:** Spans + events visible in Langfuse; timings & params (redacted) captured.
