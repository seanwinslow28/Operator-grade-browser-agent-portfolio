# 4) MCP server — connect from Claude Desktop (Windows)

**Goal:** Expose safe tools to clients with enforced approvals.

**Steps**
1. Ensure `mcp_server/server.py` exports: `open_url`, `fill`, `click(kind?, amount_usd?)`, `extract_text`, `screenshot` with policy/approval checks.
2. Start the server:
```powershell
. .\.venv\Scripts\Activate.ps1
$env:PYTHONPATH=(Get-Location).Path+"\src"
python mcp_server/server.py
```
3. Edit `%APPDATA%\Claude\claude_desktop_config.json` (see SOURCES.md) to register your server.
4. Test from Claude Desktop: open local form → fill → try purchase click → see Approval → approve in CLI → re-run succeeds.
