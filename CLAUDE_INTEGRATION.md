# Integrating SmartMoney with Claude

Three ways to connect Claude to SmartMoney. **Method 1 (Claude Desktop MCP)** is recommended for full functionality.

---

## Method 1: Claude Desktop via MCP Server (Recommended)

The MCP server exposes all SmartMoney features as native Claude tools. Claude calls them automatically based on natural language.

### Setup

**1. Install dependencies**

```powershell
pip install mcp fastmcp python-dotenv requests pytz
cd agent-harness
pip install -e .
cd ..
pip install -r mcp_server/requirements.txt
```

**2. Configure Claude Desktop**

Copy `mcp_server/claude_desktop_config.json` to:
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Linux:** `~/.config/Claude/claude_desktop_config.json`

Edit the file and replace paths with absolute paths on your machine:

```json
{
  "mcpServers": {
    "smartmoney": {
      "command": "python",
      "args": [
        "C:\\Users\\YourName\\path\\to\\SMART-MONEY-CLI\\mcp_server\\server.py"
      ],
      "env": {
        "BASE_URL": "http://localhost:8080",
        "DEBUG": "false",
        "PYTHONPATH": "C:\\Users\\YourName\\path\\to\\SMART-MONEY-CLI\\agent-harness"
      }
    }
  }
}
```

**3. Restart Claude Desktop**

Close Claude Desktop completely (including from the system tray), then reopen it. The MCP server starts automatically.

**4. Test the connection**

In Claude chat, type:
```
Login to SmartMoney
```
Claude calls the `login` tool, which opens a browser for OAuth authentication.

### How the MCP server works

```
Claude Desktop
    │  MCP Protocol (stdio)
    ▼
mcp_server/server.py  (FastMCP + asyncio)
    │  Python import
    ▼
agent-harness/cli_anything_smartmoney/api_client.py
    │  HTTP REST
    ▼
Backend API (http://localhost:8080)
```

When Claude Desktop starts, it:
1. Reads `claude_desktop_config.json`
2. Spawns `python server.py` as a subprocess
3. Connects over stdio using MCP (JSON-RPC)
4. Registers all `@mcp.tool()` functions as available tools
5. Makes those tools available in every chat session

---

## Method 2: Claude Code / VS Code (via Skills)

Use the `SKILL.md` file to give Claude Code context about the CLI and MCP tools.

### Setup

Place `skills/cli-anything-smartmoney/SKILL.md` where Claude Code can find it:

```
.vscode/skills/cli-anything-smartmoney/SKILL.md
```

Or reference it directly in a Claude Code session — it contains the full command reference and will be loaded as context.

### Usage

Claude Code reads the skill and understands available commands:

```
You: Add a transaction for 50000 food expense
Claude: I'll call create_transaction with amount=50000, category=FOOD, ...
```

---

## Method 3: Auto-loaded Instructions (`.instructions.md`)

The `.instructions.md` file in the project root is automatically loaded by Claude Code when working in this directory. It gives Claude the core tool reference without any extra setup.

No configuration needed — just open the project in Claude Code and the instructions are active.

---

## Complete Setup Checklist

### One-time setup
- [ ] Python 3.8+ installed
- [ ] `pip install mcp fastmcp python-dotenv requests pytz` done
- [ ] `pip install -e agent-harness` done
- [ ] `.env` file exists with `BASE_URL=http://localhost:8080`
- [ ] `claude_desktop_config.json` copied to `%APPDATA%\Claude\` with correct absolute paths
- [ ] Claude Desktop restarted

### Per-session
- [ ] Backend API running on port 8080
- [ ] Login completed (`login` MCP tool or `cli-anything-smartmoney login`)

---

## Chat Command Examples

```
"Login to SmartMoney"
→ login()  — opens browser for secure OAuth login

"Add a 150000 transportation expense for taxi"
→ create_transaction(amount=150000, category="TRANSPORTATION",
                     transaction_type="EXPENSE", description="taxi")

"Show my transactions filtered by food"
→ list_transactions(page=0, size=10, category="FOOD")

"What did I spend in May 2026?"
→ transaction_analytics(year=2026, month=5)

"Create a vacation project targeting 10 million by December"
→ create_project(name="Vacation", target_amount=10000000,
                 deadline="2026-12-31", priority="MEDIUM")

"Set food budget to 2 million and transport to 1 million for June"
→ create_bulk_budgets(month=6, year=2026, food=2000000, transportation=1000000)

"Invite alice@example.com to my vacation project"
→ invite_project_member(project_id="...", email="alice@example.com")
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Claude shows no SmartMoney tools | Verify config path, restart Claude completely |
| Wrong path error in logs | Use absolute paths in `claude_desktop_config.json` |
| `ModuleNotFoundError` | Run `pip install -e agent-harness` and check `PYTHONPATH` |
| API connection refused | Start backend server on `:8080` |
| Login times out | Retry; ensure browser popup is allowed |
| 401 Unauthorized | Re-login; token may have expired |

Claude Desktop logs: `%APPDATA%\Claude\logs\`

---

## Environment Variables Reference

| Variable | Default | Purpose |
|----------|---------|---------|
| `BASE_URL` | `http://localhost:8080` | Backend API base URL |
| `DEBUG` | `false` | Enable verbose logging |
| `PYTHONPATH` | — | Must point to `agent-harness/` directory |
