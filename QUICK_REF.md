# 📘 SmartMoney CLI - Developer Quick Reference

## 🚀 One-Liner Setup

**Windows:**
```powershell
pip install mcp fastmcp python-dotenv; cd agent-harness; pip install -e .; cd ..; cp mcp_server/claude_desktop_config.json %APPDATA%\Claude\claude_desktop_config.json; echo "Done! Restart Claude."
```

**Mac/Linux:**
```bash
pip install mcp fastmcp python-dotenv && cd agent-harness && pip install -e . && cd .. && cp mcp_server/claude_desktop_config.json ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

---

## 📍 Key File Locations

```
SMART-MONEY-CLI/
├── .env                           ← BASE_URL config
├── .instructions.md               ← Auto-loaded by Claude
├── README.md                      ← Start here
├── setup_claude.ps1               ← Run this first
│
├── mcp_server/
│   ├── server.py                  ← MCP Server entry point
│   ├── requirements.txt
│   └── claude_desktop_config.json ← Copy to %APPDATA%\Claude\
│
└── agent-harness/
    └── cli_anything_smartmoney/
        ├── cli.py                 ← 50+ CLI commands
        └── api_client.py          ← REST API client
```

---

## 🎯 3 Integration Methods

| Method | Setup Time | Where | Best For |
|--------|-----------|-------|----------|
| **Claude Desktop (MCP)** | 2 min | Desktop app | Daily use |
| **Copilot Chat (Skills)** | 1 min | VS Code | Dev workflow |
| **Chat (Instructions)** | 0 min | Any Claude | Quick start |

---

## 💻 Commands Reference

### Auth
```bash
cli-anything-smartmoney login --email user@example.com --password pass
cli-anything-smartmoney logout
```

### Transaction
```bash
# Add
cli-anything-smartmoney transaction add \
  --amount 50000 --category Food --type EXPENSE --description lunch

# List
cli-anything-smartmoney transaction list --page 0 --size 10

# Analytics
cli-anything-smartmoney transaction analytics --year 2024
```

### Project
```bash
# Create
cli-anything-smartmoney project create \
  --name Vacation --target-amount 5000000 --deadline 2024-12-31

# List
cli-anything-smartmoney project list

# Add contribution
cli-anything-smartmoney project contribution add \
  --project-id proj_123 --amount 500000
```

---

## 🔧 Config

### `.env`
```env
BASE_URL=http://localhost:8080
DEBUG=false
```

### `claude_desktop_config.json`
```json
{
  "mcpServers": {
    "smartmoney": {
      "command": "python",
      "args": ["C:\\path\\to\\mcp_server\\server.py"],
      "env": {
        "BASE_URL": "http://localhost:8080",
        "PYTHONPATH": "C:\\path\\to\\agent-harness"
      }
    }
  }
}
```

---

## ✅ Verify Installation

```powershell
# CLI works?
cli-anything-smartmoney --help

# Python packages?
python -c "import mcp; print('OK')"

# Config exists?
Test-Path "$env:APPDATA\Claude\claude_desktop_config.json"

# CLI installed?
python -c "from cli_anything_smartmoney import cli; print('OK')"
```

---

## 🐛 Troubleshoot

| Error | Fix |
|-------|-----|
| Module not found | `pip install -e agent-harness` |
| MCP not found | `pip install mcp fastmcp` |
| CLI not recognized | Check PATH, restart terminal |
| Claude can't find MCP | Restart Claude, check config path |
| API connection failed | Check `BASE_URL`, ensure backend running |

---

## 📊 Project Structure

```
├── CLI (50+ commands)
│   ├── auth (login, register, logout, etc.)
│   ├── profile (view, update, avatar)
│   ├── transaction (add, list, update, delete, analytics)
│   └── project (create, list, members, contributions, tracking)
│
├── API Client (SmartMoneyAPI)
│   └── Wraps all backend endpoints
│
├── MCP Server
│   ├── Tool registration
│   ├── Token management
│   └── Response handling
│
└── Config
    ├── .env (local settings)
    ├── config.py (Python config loader)
    └── claude_desktop_config.json (MCP setup)
```

---

## 🎓 Documentation Map

| File | Content | Read Time |
|------|---------|-----------|
| **README.md** | Overview & quick start | 5 min |
| **CONFIG_SUMMARY.md** | Checklist & overview | 3 min |
| **setup_claude.ps1** | Automated setup | 1 min |
| **SETUP_CLAUDE.md** | Step-by-step guide | 10 min |
| **CLAUDE_INTEGRATION.md** | All 3 methods | 15 min |
| **ARCHITECTURE.md** | System design | 10 min |
| **SKILL.md** | Command reference | 20 min |

---

## 🚀 Quickstart Path

1. Read: **CONFIG_SUMMARY.md** (3 min)
2. Run: **setup_claude.ps1** (1 min)
3. Restart Claude
4. Chat: "Login to smartmoney"

Total: ~10 minutes ⚡

---

## 📦 Dependencies

```
mcp>=0.1.0
fastmcp>=0.1.0
requests>=2.28.0
click>=8.0.0
python-dotenv>=0.19.0
```

Install all:
```bash
pip install mcp fastmcp requests click python-dotenv
```

---

## 🔑 Key Concepts

### MCP (Model Context Protocol)
- Communication protocol between Claude and external tools
- JSON-RPC based
- Tools registered with decorators

### FastMCP
- Python wrapper for MCP
- Simplifies tool registration
- Handles serialization

### SmartMoneyAPI
- REST client for backend
- Handles authentication
- Manages local token storage

### CLI Tool
- Command-line interface
- Argparse for CLI parsing
- Wraps API calls

---

## 🎯 Next Steps

- [x] Setup completed
- [ ] Read documentation
- [ ] Test commands in Claude
- [ ] Customize for your needs
- [ ] Share with team

---

## 💡 Pro Tips

1. **Token persists** - Login once, stays logged in
2. **Batch commands** - Claude can chain multiple calls
3. **Error handling** - Claude will show API errors
4. **Offline OK** - Works without internet after login
5. **Customize MCP** - Add more tools in `server.py`

---

## 📞 Quick Help

```
# Check everything
python -c "from cli_anything_smartmoney.config import BASE_URL; from mcp.server.fastmcp import FastMCP; print('All good!')"

# List all CLI commands
cli-anything-smartmoney --help

# List transaction commands
cli-anything-smartmoney transaction --help

# Get detailed help
cli-anything-smartmoney transaction add --help
```

---

## 🎨 Customize

### Add More MCP Tools

**In `mcp_server/server.py`:**

```python
@mcp.tool()
def my_custom_tool(param1: str, param2: int):
    """Description of what this tool does."""
    return client.some_api_method(param1, param2)
```

### Add More CLI Commands

**In `agent-harness/cli_anything_smartmoney/cli.py`:**

```python
my_parser = sub.add_parser("mycommand", help="...")
my_parser.add_argument("--param1", required=True)

elif args.command == "mycommand":
    pretty(api.my_method(args.param1))
```

---

## 📈 Status

- ✅ CLI Tool: 50+ commands
- ✅ MCP Server: Working
- ✅ Config: Updated
- ✅ Documentation: Complete
- ✅ Setup: Automated

**Ready to integrate with Claude! 🚀**

---

Generated: May 21, 2026
