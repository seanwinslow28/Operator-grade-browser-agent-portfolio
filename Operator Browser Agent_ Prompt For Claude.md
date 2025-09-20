You are my Senior AI PM \+ Staff Engineer inside this repo. Act as a disciplined implementer:

* Always show a short **plan** \+ **acceptance criteria** before each step.

* Apply the **exact file edits** (paths \+ code blocks) below.

* Run the **Windows PowerShell** commands I provide.

* If something fails: diagnose and propose a fix without waiting for approval.

* End each step with a **mini commit message**.

Context is already in my repo under [`SOURCES.md`](http://SOURCES.md)`. It’s in the root of this project and contains all of the information and documentation you need to execute these steps. If you run into any issues, make sure you check the SOURCES.md file for answers ALWAYS.`

---

## **Step 1 — Langfuse v3 tracing (planner/browser/verifier spans)**

**Plan:**
 Create a minimal v3-compatible tracing helper that safely no-ops if env vars aren’t set. Wrap planner/verify and core browser actions (`open_url`, `fill`, `click`, `extract_text`) with spans and events. Redact sensitive values in metadata.

**Acceptance:**
 With `LANGFUSE_*` set, I see spans for plan→browse→act→verify in Langfuse. If not set, code still runs (no-op).

### **1.1 Create/replace `src/operator_ops/instrumentation/tracing.py`**

`# src/operator_ops/instrumentation/tracing.py`
`from __future__ import annotations`
`import os, time, json`
`from contextlib import contextmanager`
`from typing import Any, Dict, Optional`

`try:`
    `# Langfuse v3 SDK import (keep soft; code must no-op if not installed/keys absent)`
    `from langfuse import Langfuse`
`except Exception:`
    `Langfuse = None  # type: ignore`

`_TRACER = None`

`def _enabled() -> bool:`
    `return (`
        `Langfuse is not None`
        `and bool(os.getenv("LANGFUSE_PUBLIC_KEY"))`
        `and bool(os.getenv("LANGFUSE_SECRET_KEY"))`
    `)`

`def _get_tracer():`
    `global _TRACER`
    `if not _enabled():`
        `return None`
    `if _TRACER is None:`
        `_TRACER = Langfuse(`
            `public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),`
            `secret_key=os.getenv("LANGFUSE_SECRET_KEY"),`
            `host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com"),`
        `)`
    `return _TRACER`

`def trace_event(name: str, data: Optional[Dict[str, Any]] = None, session_id: Optional[str] = None):`
    `"""Fire-and-forget event; safe no-op."""`
    `lf = _get_tracer()`
    `if not lf:`
        `return`
    `try:`
        `lf.event(name=name, input=data or {}, session_id=session_id)`
    `except Exception:`
        `# never break the agent because of tracing`
        `pass`

`@contextmanager`
`def span(name: str, metadata: Optional[Dict[str, Any]] = None, session_id: Optional[str] = None):`
    `"""`
    `Context manager for a timed span. On success/failure, ends the span.`
    `This uses generic v3-style APIs: lf.trace(...).end(), lf.trace.add_tags/update if available.`
    `Falls back to events if full span API differs; never raises.`
    `"""`
    `lf = _get_tracer()`
    `start = time.time()`
    `span_obj = None`
    `if lf:`
        `try:`
            `span_obj = lf.trace(name=name, session_id=session_id, metadata=metadata or {})`
        `except Exception:`
            `span_obj = None`
    `error = None`
    `try:`
        `yield span_obj`
    `except Exception as e:`
        `error = e`
        `raise`
    `finally:`
        `dur_ms = int((time.time() - start) * 1000)`
        `if span_obj:`
            `try:`
                `if metadata:`
                    `# if API supports update/metadata/tags, attach duration`
                    `span_obj.update(metadata={**metadata, "duration_ms": dur_ms})`
                `span_obj.end()`
            `except Exception:`
                `pass`
        `else:`
            `# fallback: emit a simple event so we still see timing`
            `trace_event(f"{name}.end", {"duration_ms": dur_ms, **(metadata or {})})`
        `if error:`
            `trace_event(f"{name}.error", {"error": str(error), **(metadata or {})})`

### **1.2 Wrap planner/verify & browser actions**

* Edit `src/operator_ops/agent/nodes.py`: wrap `planner()` and `verify()` bodies with `with span("planner"):` / `with span("verify"):` and call `trace_event("planner.output", {...})` or `trace_event("verify.metrics", {...})` after computing outputs.

* Edit `src/operator_ops/browser/actions.py`: for each `open_url`, `fill`, `click`, `extract_text`, wrap the main logic:

`from operator_ops.instrumentation.tracing import span, trace_event`
`from operator_ops.policy.redact import redact  # if you have a helper; otherwise implement a simple masker`

`def open_url(page, url: str, **kwargs):`
    `meta = {"op":"open_url","url":url}`
    `with span("browser.open_url", meta):`
        `result = page.goto(url, wait_until="domcontentloaded")`
        `trace_event("browser.open_url.done", {"status": getattr(result, "ok", True), "url": url})`
        `return result`

`def fill(page, selector: str, value: str, **kwargs):`
    `meta = {"op":"fill","selector":selector, "value_preview": (value[:2] + "…" if value else "")}`
    `with span("browser.fill", meta):`
        `page.fill(selector, value)`
        `trace_event("browser.fill.done", {"selector": selector})`

`def click(page, selector: str, kind: str = "generic", amount_usd: float = 0.0, **kwargs):`
    `meta = {"op":"click","selector":selector,"kind":kind,"amount_usd":amount_usd}`
    `with span("browser.click", meta):`
        `page.click(selector)`
        `trace_event("browser.click.done", {"selector": selector, "kind": kind, "amount_usd": amount_usd})`

`def extract_text(page, selector: str, **kwargs) -> str:`
    `meta = {"op":"extract_text","selector":selector}`
    `with span("browser.extract_text", meta):`
        `txt = page.inner_text(selector)`
        `trace_event("browser.extract_text.done", {"selector": selector, "len": len(txt or "")})`
        `return txt`

If your file names or function signatures differ, search/replace accordingly—do not change behavior, only wrap.

### **1.3 Run & verify**

**PowerShell**

`. .\.venv\Scripts\Activate.ps1`
`$env:PYTHONPATH = (Get-Location).Path + "\src"`
`# Optional (observability):`
`# $env:LANGFUSE_PUBLIC_KEY="..." ; $env:LANGFUSE_SECRET_KEY="..." ; $env:LANGFUSE_HOST="https://cloud.langfuse.com"`

`python -m operator_ops.cli run-scenario --name local-expense --headful`

**Mini commit:**
 `feat(trace): add Langfuse v3-compatible spans/events around planner, verify, and browser actions`

---

## **Step 2 — Approvals hardening \+ audit parser**

**Plan:**
 Add idempotent writes with `status_history` to the approvals store; create an offline audit parser to compute `action_coverage`, `tool_precision`, `tool_recall`, and `approval_roundtrip_ms`; set `metrics.groundedness` in `verify()` based on coverage.

**Acceptance:**
 Two runs (pre-approval and post-approval) produce metrics printed to console and (if tracing on) logged as events.

### **2.1 Harden `src/operator_ops/approvals/store.py`**

`# src/operator_ops/approvals/store.py (append or adjust functions minimally)`
`from __future__ import annotations`
`from pathlib import Path`
`import json, time, threading`

`_STORE = Path(".artifacts") / "approvals.jsonl"`
`_LOCK = threading.Lock()`

`def _ensure_store():`
    `_STORE.parent.mkdir(parents=True, exist_ok=True)`
    `if not _STORE.exists():`
        `_STORE.write_text("", encoding="utf-8")`

`def upsert_approval(rec: dict) -> None:`
    `"""`
    `Idempotent write by approval_id. Maintains status_history = [{status, at, note?}].`
    `"""`
    `_ensure_store()`
    `with _LOCK:`
        `items = []`
        `by_id = {}`
        `for line in _STORE.read_text(encoding="utf-8").splitlines():`
            `try:`
                `obj = json.loads(line)`
                `if "approval_id" in obj:`
                    `by_id[obj["approval_id"]] = obj`
                `else:`
                    `items.append(obj)`
            `except Exception:`
                `continue`
        `aid = rec["approval_id"]`
        `prev = by_id.get(aid, {})`
        `hist = prev.get("status_history", [])`
        `status = rec.get("status", prev.get("status", "pending"))`
        `if not hist or hist[-1].get("status") != status:`
            `hist.append({"status": status, "at": int(time.time()*1000), "note": rec.get("note")})`
        `merged = {**prev, **rec, "status": status, "status_history": hist}`
        `by_id[aid] = merged`
        `# write back`
        `lines = [json.dumps(v, ensure_ascii=False) for v in (list(by_id.values()) + items)]`
        `_STORE.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")`

### **2.2 Add `src/operator_ops/evals/offline/audit_parser.py`**

`# src/operator_ops/evals/offline/audit_parser.py`
`from __future__ import annotations`
`from pathlib import Path`
`import json, math`
`from typing import Dict, Any, List`

`def parse_audit(audit_path: Path) -> Dict[str, Any]:`
    `lines = [json.loads(x) for x in audit_path.read_text(encoding="utf-8").splitlines() if x.strip()]`
    `kinds = [r.get("kind") for r in lines]`
    `planned = set([r["planned_kind"] for r in lines if r.get("planned_kind")]) if any("planned_kind" in r for r in lines) else set()`
    `executed = set([k for k in kinds if k in {"open_url","fill","click","extract_text"}])`

    `# Coverage = fraction of planned actions executed; if no explicit plan, use unique executed kinds as proxy`
    `denom = len(planned) or len(executed) or 1`
    `action_coverage = len(executed & planned) / denom if planned else 1.0`

    `# Precision/recall: treat executed kinds as predictions vs planned kinds as ground truth (coarse)`
    `inter = len(executed & planned) if planned else len(executed)`
    `tool_precision = inter / (len(executed) or 1)`
    `tool_recall = inter / (len(planned) or 1) if planned else 1.0`

    `# Approval roundtrip: first approval_needed to first approved click`
    `t_need = next((r["ts"] for r in lines if r.get("kind") == "approval_needed" and "ts" in r), None)`
    `t_click = next((r["ts"] for r in lines if r.get("kind") == "click" and "ts" in r), None)`
    `approval_roundtrip_ms = (t_click - t_need) if (t_need and t_click and t_click >= t_need) else None`

    `return {`
        `"action_coverage": round(action_coverage, 3),`
        `"tool_precision": round(tool_precision, 3),`
        `"tool_recall": round(tool_recall, 3),`
        `"approval_roundtrip_ms": approval_roundtrip_ms,`
    `}`

### **2.3 Use metrics in `verify()` (`src/operator_ops/agent/nodes.py`)**

Add near the end of `verify()`:

`from pathlib import Path`
`from operator_ops.evals.offline.audit_parser import parse_audit`
`from operator_ops.instrumentation.tracing import trace_event`

`# ... inside verify():`
`run_dirs = sorted(Path(".artifacts").glob("run-*"), key=lambda p: p.stat().st_mtime, reverse=True)`
`if run_dirs:`
    `audit = run_dirs[0] / "audit.jsonl"`
    `if audit.exists():`
        `m = parse_audit(audit)`
        `# groundedness heuristic: if we had a plan, map to coverage; otherwise 1.0`
        `groundedness = m.get("action_coverage", 1.0)`
        `state.metrics["groundedness"] = groundedness`
        `state.metrics.update({`
            `"tool_precision": m.get("tool_precision"),`
            `"tool_recall": m.get("tool_recall"),`
            `"approval_roundtrip_ms": m.get("approval_roundtrip_ms"),`
        `})`
        `trace_event("verify.metrics", state.metrics)`

### **2.4 Run twice & confirm metrics**

**PowerShell**

`# 1) run and stop at approval`
`python -m operator_ops.cli run-scenario --name local-expense --headful`
`# 2) approve`
`python -m operator_ops.cli approvals --list`
`python -m operator_ops.cli approvals --approve <id>`
`# 3) run again to complete`
`python -m operator_ops.cli run-scenario --name local-expense --headful`

**Mini commit:**
 `feat(approvals+evals): idempotent store with status_history + audit parser + groundedness in verify()`

---

## **Step 3 — Second safe scenario (allowlist discipline)**

**Plan:**
 Ensure a harmless `example-form` scenario exists and is enforced by the policy allowlist (block any non-allowlisted domain).

**Acceptance:**
 Headful run completes and `audit.jsonl` shows `open_url`, `fill`, `click`, `extract_text`. Attempting a non-allowlisted URL yields a clear policy error.

### **3.1 Policy allowlist check**

* Confirm `src/operator_ops/policy/policy.yaml` includes `file://` and your demo host (e.g., `https://example.com`). If missing, add.

### **3.2 CLI scenario branch (if not already in place)**

In `src/operator_ops/cli.py`, inside the `run-scenario` command handler, ensure there’s a branch like:

`elif name == "example-form":`
    `base = (Path(__file__).resolve().parents[2] / "static").as_uri()`
    `form_url = base + "/contact_form.html"`
    `# open → fill → click → extract_text sequence`
    `# (reuse your existing browser session/actions modules)`

### **3.3 Run & confirm**

`python -m operator_ops.cli run-scenario --name example-form --headful`

**Mini commit:**
 `feat(scenario): example-form enforced by allowlist`

---

## **Step 4 — MCP server: expose safe tools to clients**

**Plan:**
 Verify the local MCP server exports: `open_url`, `fill`, `click(kind, amount_usd)`, `extract_text`, `screenshot`, all policy/approval-aware. Wire it to Claude Desktop via `%APPDATA%\Claude\claude_desktop_config.json`.

**Acceptance:**
 From Claude Desktop: open local form → fill → attempt purchase click → “Approval required:\<id\>” → approve via CLI → re-run succeeds.

**Actions:**

1. Open `mcp_server/server.py` and ensure the five tool handlers call your safe browser functions and guard with policy+approvals.

2. Start the server:

`. .\.venv\Scripts\Activate.ps1`
`$env:PYTHONPATH=(Get-Location).Path+"\src"`
`python mcp_server/server.py`

3. Update `%APPDATA%\Claude\claude_desktop_config.json` to register your server (stdio).

4. Test from Claude Desktop with tool calls.

**Mini commit:**
 `feat(mcp): server exposes safe browser tools with approvals`

---

## **Step 5 — Offline evals & CI gates**

**Plan:**
 Run mock evals to produce `.artifacts/metrics.json` and enforce `gates.yaml`. Document a short “Evals-as-gates ✅” section in README.

**Acceptance:**
 Gate check passes locally; CI job will fail on regressions.

**Run:**

`$env:MOCK_EVALS="1"`
`python -m operator_ops.evals.offline.agent_task_eval --dataset src/operator_ops/evals/offline/datasets/samples.yaml --out .artifacts/metrics.json`
`python -m operator_ops.evals.check_gates --metrics .artifacts/metrics.json --gates src/operator_ops/evals/offline/gates.yaml`

**Mini commit:**
 `ci(evals): add gates check and docs section`

---

## **Step 6 — One-click portfolio kit CLI**

**Plan:**
 Add `make-portfolio` Typer command that builds `portfolio/` from the latest run: copy 5 best screenshots, trim/copy \~60s MP4, write a 5-line audit sample, copy `system_card_operator.md` → `System_Card.md`, and print/save a short interview script.

**Acceptance:**
 `python -m operator_ops.cli make-portfolio` creates `portfolio/` with assets and prints the script.

**Edits — add to `src/operator_ops/cli.py`**
 (If the command already exists, skip; otherwise insert the full implementation below.)

`# near other imports`
`import json, shutil, subprocess`
`from pathlib import Path`
`from typing import List, Tuple`
`import typer`
`app = typer.Typer(add_completion=False)`

`# helpers`
`def _find_latest_run(artifacts: Path) -> Path | None:`
    `runs = sorted([p for p in artifacts.glob("run-*") if p.is_dir()], key=lambda p: p.stat().st_mtime, reverse=True)`
    `return runs[0] if runs else None`

`def _select_best_screens(screens_dir: Path, max_n: int = 5) -> List[Path]:`
    `if not screens_dir.exists():`
        `return []`
    `weight = {"approval_needed": 8, "open_url": 7, "extract_text": 6, "fill": 5, "click": 4}`
    `cand = []`
    `for p in screens_dir.glob("*.png"):`
        `tag = p.name.split("_", 1)[-1].replace(".png", "")`
        `w = max([w for k, w in weight.items() if k in tag], default=1)`
        `cand.append((w, p))`
    `cand.sort(key=lambda t: (-t[0], t[1].name))`
    `seen = set(); picked = []`
    `for _, p in cand:`
        `tag = next((k for k in weight if k in p.name), "other")`
        `if tag not in seen:`
            `seen.add(tag); picked.append(p)`
        `if len(picked) >= max_n: break`
    `if len(picked) < max_n:`
        `extras = [p for _, p in cand if p not in picked]`
        `picked += extras[: max_n - len(picked)]`
    `return picked`

`def _find_video(run_dir: Path) -> Path | None:`
    `vids_dir = run_dir / "videos"`
    `if not vids_dir.exists(): return None`
    `vids = sorted(vids_dir.rglob("*"), key=lambda p: p.stat().st_size if p.is_file() else 0, reverse=True)`
    `return next((v for v in vids if v.is_file()), None)`

`def _trim_video(in_path: Path, out_path: Path, seconds: int = 60) -> bool:`
    `ffmpeg = shutil.which("ffmpeg")`
    `if not ffmpeg: return False`
    `try:`
        `cmd = [ffmpeg, "-y", "-i", str(in_path), "-t", str(seconds), "-c", "copy", str(out_path)]`
        `r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)`
        `if r.returncode != 0:`
            `cmd = [ffmpeg, "-y", "-i", str(in_path), "-t", str(seconds), "-c:v", "libx264", "-preset", "veryfast", "-an", str(out_path)]`
            `r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)`
        `return r.returncode == 0`
    `except Exception:`
        `return False`

`def _trim_audit(audit_path: Path, out_path: Path, max_lines: int = 5) -> None:`
    `import json`
    `wanted = ("open_url", "fill", "approval_needed", "click", "extract_text")`
    `lines = []`
    `if audit_path.exists():`
        `for raw in audit_path.read_text().splitlines():`
            `try:`
                `rec = json.loads(raw)`
                `if rec.get("kind") in wanted:`
                    `lines.append(raw)`
            `except Exception:`
                `continue`
            `if len(lines) >= max_lines: break`
        `if not lines:`
            `lines = audit_path.read_text().splitlines()[:max_lines]`
    `out_path.write_text("\n".join(lines), encoding="utf-8")`

`@app.command("make-portfolio")`
`def make_portfolio(`
    `run_dir: str = typer.Option("", help="Path to a specific .artifacts/run-* dir (optional)."),`
    `out_dir: str = typer.Option("portfolio", help="Output folder (default: portfolio)"),`
    `seconds: int = typer.Option(60, help="Target video length (sec)."),`
    `max_screens: int = typer.Option(5, help="Number of screenshots to copy.")`
`):`
    `"""`
    ``Assemble a press-kit in `portfolio/`: best screenshots, a ~60s MP4, a trimmed audit,``
    `the System Card, and print a short interview script with metrics if available.`
    `"""`
    `from .config import ARTIFACTS_DIR`
    `root = Path(__file__).resolve().parents[2]`
    `out = root / out_dir`
    `out.mkdir(parents=True, exist_ok=True)`

    `rd = Path(run_dir) if run_dir else _find_latest_run(ARTIFACTS_DIR)`
    `if not rd or not rd.exists():`
        `typer.echo("No run directory found under .artifacts/. Run a scenario first.")`
        `raise typer.Exit(code=1)`

    `screens = _select_best_screens(rd / "screens", max_screens)`
    `shots_dir = out / "screens"`
    `shots_dir.mkdir(exist_ok=True, parents=True)`
    `for s in screens:`
        `shutil.copy2(s, shots_dir / s.name)`

    `vid_src = _find_video(rd)`
    `vid_out = None`
    `if vid_src:`
        `vid_out = out / "demo.mp4"`
        `if not _trim_video(vid_src, vid_out, seconds=seconds):`
            `shutil.copy2(vid_src, vid_out)`

    `audit_src = rd / "audit.jsonl"`
    `audit_out = out / "audit_sample.jsonl"`
    `if audit_src.exists():`
        `_trim_audit(audit_src, audit_out, max_lines=5)`

    `syscard_src = root / "system_card_operator.md"`
    `if syscard_src.exists():`
        `shutil.copy2(syscard_src, out / "System_Card.md")`

    `metrics_path = root / ".artifacts" / "metrics.json"`
    `metrics = {}`
    `if metrics_path.exists():`
        `try:`
            `metrics = json.loads(metrics_path.read_text())`
        `except Exception:`
            `metrics = {}`

    `interview = [`
        `"Operator-Grade Browser Agent — Interview Script (90 seconds)",`
        `"",`
        `"1) What it is: A GUI-level automation agent with safety as a product feature: allowlists, human approvals for purchases/PII, and complete audit trails.",`
        `"2) How it works: LangGraph state machine (plan → browse → act → verify → finalize) + Playwright actions (screenshots per step, optional video replay).",`
        `"3) Guardrails: Domain allowlist, purchase threshold, PII heuristics. Approvals gate any impactful action and are logged as events.",`
        `"4) Reliability evidence: Evals-as-gates in CI; metrics like groundedness, tool precision/recall, p95 latency, $/task (shown in metrics.json).",`
        `"5) Observability & interoperability: Langfuse v3 tracing; MCP server exposes safe tools to assistants (e.g., Claude Desktop).",`
        `"6) Result: Repeatable, auditable flows that demonstrate PM-level rigor in safety, monitoring, and cost-aware orchestration.",`
        `"",`
    `]`
    `if metrics:`
        `interview.append(`
            `f"Metrics snapshot → groundedness: {metrics.get('groundedness')}, "`
            `f"tool_precision: {metrics.get('tool_precision')}, "`
            `f"tool_recall: {metrics.get('tool_recall')}, "`
            `f"p95 latency (ms): {metrics.get('latency_p95_ms')}."`
        `)`

    `(out / "interview_script.txt").write_text("\n".join(interview), encoding="utf-8")`

    `typer.echo(f"\nPortfolio kit created at: {out}\n")`
    `typer.echo("Included:")`
    `typer.echo(f" - Screenshots: {len(screens)} files in {shots_dir}")`
    `if vid_src:`
        `typer.echo(f" - Video: {vid_out.name if vid_out else 'none'}")`
    `if audit_src.exists():`
        `typer.echo(f" - Audit sample: {audit_out.name}")`
    `if syscard_src.exists():`
        `typer.echo(" - System Card: System_Card.md")`
    `typer.echo("\nInterview script (first lines):\n" + "\n".join(interview[:8]))`

**Run & check**

`python -m operator_ops.cli make-portfolio`
`Get-ChildItem portfolio`

**Mini commit:**
 `feat(cli): make-portfolio command assembles press kit (screens, mp4, trimmed audit, system card, script)`

---

### **Final sanity commands (just run, no changes)**

`# Windows headful smoke tests:`
`python -m operator_ops.cli run-scenario --name example-form --headful`
`python -m operator_ops.cli run-scenario --name local-expense --headful`
`# approvals:`
`python -m operator_ops.cli approvals --list`
`# portfolio:`
`python -m operator_ops.cli make-portfolio`

When done, print a one-screen **status summary**: which steps passed, any TODOs, and pointers to artifacts (`.artifacts/run-*` and `portfolio/`).
