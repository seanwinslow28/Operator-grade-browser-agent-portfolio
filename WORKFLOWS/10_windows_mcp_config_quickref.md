# Windows MCP config quick‑ref

**Claude Desktop config path (Windows):**
```
%APPDATA%\Claude\claude_desktop_config.json
```
(See: modelcontextprotocol.io → “Connect to local MCP servers”)

**Minimal example (filesystem server via npx):**
```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y","@modelcontextprotocol/server-filesystem","C:/Users/you/Desktop","C:/Users/you/Downloads"]
    }
  }
}
```

**Reload:** quit and reopen Claude Desktop.
