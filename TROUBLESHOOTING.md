# Troubleshooting (Windows-first)

- PowerShell: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` then `Get-ExecutionPolicy -List`
- MCP server not visible: check `%APPDATA%\Claude\claude_desktop_config.json`, restart Claude Desktop, see logs under `%APPDATA%\Claude\logs`
- Playwright videos: ensure browser context closes (use MCP `close_session`)
- Policy reload: `python -m operator_ops.cli policy-reload` or MCP `policy_reload {}`
