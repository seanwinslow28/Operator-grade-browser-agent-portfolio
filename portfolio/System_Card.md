# System Card — Operator‑Grade Browser Agent

**Version**: v0.1 (Draft)  
**Date**: YYYY‑MM‑DD  
**Owners**: <You · email>  
**Use Case**: GUI‑level automation for expense filing (demo) with human approvals  
**Models**: <primary fast>, <reasoner fallback>  
**Interfaces**: CLI, MCP (browser tools)

## 1) Intended Use & Users
- Assist users in automating repetitive browser tasks (form fill, scraping) with required approvals for impactful actions (purchases/PII).  
- Non‑goals: unsupervised purchases; bypassing auth or paywalls.

## 2) Data & Privacy
- Inputs: page HTML, form fields, user prompts. No sensitive production data in the demo.  
- Retention: audit JSONL + screenshots/videos per run stored locally by default.  
- Controls: domain allowlist; approval gate for purchases ≥ threshold; redact PII in logs.

## 3) Capabilities & Limits
- Capable: deterministic local demo flows; screenshots per step; optional videos.  
- Limits: site-specific selectors; may break on layout changes; blocked on non‑allowlisted domains.

## 4) Safety & Compliance
- Mitigations mapped to **OWASP LLM Top‑10**: prompt injection (context isolation/allowlist), insecure output handling (sanitization), excessive agency (approval gate), etc.  
- Compositional risk controls aligned to **NIST AI 600‑1** (observability, incident response, change logs).  
- Human‑in‑the‑loop for impactful actions (purchases/PII).

## 5) Evaluation Summary
- Offline evals (mock + heuristic) with gates: groundedness ≥ 0.80; tool precision ≥ 0.90; recall ≥ 0.80; p95 latency ≤ 7s.  
- See `.artifacts/metrics.json` and CI logs.

## 6) Monitoring & Incidents
- Runtime telemetry: audit.jsonl per run with timestamps, selectors, URLs, and outcomes.  
- Incident handling: disable non‑allowlisted domains; rollback by revoking approvals; kill switch is to stop the process.

## 7) Change Log
- v0.1: initial release with Playwright, approvals, MCP tools.
