# Operator‑Grade Browser Agent — Claude Code Context Pack
_Last updated: 2025-09-16_

This pack contains **authoritative, up‑to‑date sources** for every subsystem in the project, plus troubleshooting tips for Windows.

## Playwright (Python)
- Screenshots — https://playwright.dev/python/docs/screenshots
- Videos (saved on context close) — https://playwright.dev/python/docs/videos
- Page API reference — https://playwright.dev/python/docs/api/class-page

## LangGraph
- Overview — https://docs.langchain.com/oss/python/langgraph/overview
- Why LangGraph — https://langchain-ai.github.io/langgraph/concepts/why-langgraph/
- Reference (open source) — https://langchain-ai.github.io/langgraph/reference/

## Langfuse v3 (Python)
- SDK Overview — https://langfuse.com/docs/sdk/python/example
- Decorators / Instrumentation — https://langfuse.com/docs/sdk/python/decorators
- SDKs overview — https://langfuse.com/docs/sdk/overview

## MCP + Claude
- Connect local servers (includes Windows config path) — https://modelcontextprotocol.io/docs/develop/connect-local-servers
- Tools concept — https://modelcontextprotocol.io/docs/concepts/tools
- MCP Spec (2025‑06‑18) — https://modelcontextprotocol.io/specification/2025-06-18
- Claude Code MCP docs — https://docs.anthropic.com/en/docs/claude-code/mcp

## FastMCP (Pythonic MCP server)
- Docs — https://gofastmcp.com/
- PyPI — https://pypi.org/project/fastmcp/

## Web UI stack
- FastAPI — https://fastapi.tiangolo.com/
- Jinja2 — https://jinja.palletsprojects.com/
- Uvicorn — https://www.uvicorn.org/

## CLI
- Typer — https://typer.tiangolo.com/

## Artifacts & Media
- JSON Lines — https://jsonlines.org/
- FFmpeg — https://ffmpeg.org/ffmpeg.html

## CI
- GitHub Actions — https://docs.github.com/actions

---
### Troubleshooting (Windows)
- Claude Desktop config path: `%APPDATA%\Claude\claude_desktop_config.json`
- Execution policy for venv activation: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
- Videos save on **context close**; call MCP `close_session` or exit the process.
