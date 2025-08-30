# Operator‑Grade Browser Agent (with Guardrails, Approvals, Audit & MCP)

This repo is a production‑style **browser operator** scaffold that automates GUI tasks while staying **safe, auditable, and measurable**.

- **Playwright (Python)** for real browser control (screenshots, videos, traces).
- **LangGraph** state machine: `plan → browse → act → verify → finalize`.
- **Guardrails**: domain allowlist, sensitive‑action detection, **human approvals**.
- **Audit trail**: JSONL logs + per‑step screenshots + optional Playwright video.
- **Langfuse‑ready tracing** (no‑op if keys are absent).
- **MCP server** so Claude Desktop/Code (or other hosts) can call safe browser tools.
- **Local demo pages** to try flows offline (no real purchases).
- **Offline evals + CI gates** (mock mode works without any API keys).

> Use this as your **flagship portfolio project**. The defaults showcase responsible autonomy: approvals for purchases/PII, replayable steps, clear metrics, and eval gates.

---

## Quickstart

```bash
# 1) Create venv & install deps
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# Playwright browsers
python -m playwright install

# 2) (Optional) enable tracing
export LANGFUSE_PUBLIC_KEY=pk_...
export LANGFUSE_SECRET_KEY=sk_...
export LANGFUSE_HOST=https://cloud.langfuse.com

# 3) Run the **local expense** demo scenario
python -m operator_ops.cli run-scenario --name local-expense --headful

# 4) Approve the pending purchase (human-in-the-loop)
python -m operator_ops.cli approvals --list
python -m operator_ops.cli approvals --approve <approval_id>

# 5) Re-run to complete the purchase step (now approved)
python -m operator_ops.cli run-scenario --name local-expense --headful

# 6) Offline evals + gates (mock green by default)
export MOCK_EVALS=1
python -m operator_ops.evals.offline.agent_task_eval --dataset src/operator_ops/evals/offline/datasets/samples.yaml --out .artifacts/metrics.json
python -m operator_ops.evals.check_gates --metrics .artifacts/metrics.json --gates src/operator_ops/evals/offline/gates.yaml
```

Artifacts for each run are saved in `.artifacts/run-<timestamp>/` with `audit.jsonl`, screenshots, and (if enabled) a video in `videos/`.

---

## MCP Server (optional)

Expose these safe tools to Claude Code/Desktop or other MCP hosts:

- `open_url(url)` (allowlisted domains only)
- `fill(selector, value)`
- `click(selector)` (blocked on risky actions unless approved)
- `extract_text(selector)`
- `screenshot(path)`

```bash
# In a second terminal (venv activated)
python mcp_server/server.py  # stdio server
# Or dev mode with Inspector (requires mcp[cli])
python -m mcp dev mcp_server/server.py
```

Then attach from Claude Desktop and ask it to call the `browser-ops` server tools.

---

## Folder map

- `src/operator_ops/agent/graph/*` — LangGraph nodes and state
- `src/operator_ops/browser/*` — Playwright session + action wrappers
- `src/operator_ops/policy/*` — allowlist and guardrails
- `src/operator_ops/approvals/*` — local approval queue
- `src/operator_ops/evals/*` — offline evals + gates
- `static/*` — local demo pages (expense form & "receipt" page)
- `mcp_server/server.py` — MCP server exposing safe browser tools
- `system_card_operator.md` — prefilled 1‑pager you can ship in your portfolio

---

## Design choices

- **Safety first**: actions with **financial impact or PII** require explicit human approval.
- **Observability**: every step is logged with params and DOM context; screenshots by default; videos optional.
- **Policy‑driven**: domains and risky actions are centrally configured in YAML.
- **Portability**: the same tools are available via MCP for Claude Code/Desktop.

© 2025 – You. MIT License.
