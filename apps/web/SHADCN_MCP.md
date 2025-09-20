# shadcn/ui MCP Server Configuration

## Run the MCP Server

```bash
# Basic usage
npx @jpisnice/shadcn-ui-mcp-server

# With higher rate limit (optional)
npx @jpisnice/shadcn-ui-mcp-server --github-api-key ghp_xxx
```

## Claude Desktop Configuration (Windows)

Add this to `%APPDATA%\Claude\claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "shadcn": {
      "command": "npx",
      "args": ["@jpisnice/shadcn-ui-mcp-server"]
    }
  }
}
```

## Example Requests to Claude

- "Generate a shadcn DataTable for approvals with filters and a right-side Sheet detail."
- "Give me a shadcn Audit Timeline block with compact items and timestamps."
- "Create a shadcn card grid for displaying browser automation metrics."
- "Build a shadcn form for configuring policy rules with validation."
- "Generate a shadcn command palette for quick actions."

## Available Components via MCP

The MCP server provides access to:
- All shadcn/ui components
- Pre-built blocks and patterns
- Example implementations
- Best practices and usage tips

## Integration with This Project

Components are already installed in `apps/web/src/components/ui/`:
- button, card, dialog, tabs, badge, separator
- progress, table, sheet, input, textarea
- switch, scroll-area, tooltip, sonner

The MCP server can help generate new compound components combining these primitives.
