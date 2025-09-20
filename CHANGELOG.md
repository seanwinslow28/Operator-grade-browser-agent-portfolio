# Changelog

## v1.0.0 — Initial stable release (September 16, 2025)

### 🎉 Core Features
- Operator-grade browser agent with human-in-the-loop approvals
- Domain allowlist security with hot-reload policy system
- Complete audit trail (JSONL + screenshots + video recording)
- LangGraph orchestration with state machines
- Langfuse v3 distributed tracing integration

### 🛠️ Infrastructure
- Web UI dashboard (FastAPI + Jinja2) for approvals and artifact viewing
- MCP server with 12 browser automation tools
- CI/CD with evaluation gates and quality thresholds
- Docker support with multi-stage builds and compose orchestration
- PostgreSQL backend with connection pooling

### 🚀 Developer Experience
- Doctor command for environment diagnostics
- Dry-run mode for safe testing without DOM mutations
- Portfolio kit generation with hero GIF
- Pre-commit hooks (ruff, black, isort, detect-secrets)
- Lightweight unit test suite with CI integration

### 📊 Performance & Reliability
- Retry logic with exponential backoff
- 7-strategy selector repair system
- Performance metrics with p50/p95/p99 percentiles
- Approval roundtrip tracking (~900ms average)

### 📦 Deliverables
- System Card documentation
- Interview script with metrics summary
- README with badges and hero GIF
- Comprehensive CLAUDE.md with implementation details
