# SmartMoney MCP — Configuration Summary

## Integration Methods

| Method | Setup Time | Best For |
|--------|-----------|----------|
| **Claude Desktop (MCP)** | ~5 min | Daily use — full tool integration |
| **Claude Code (Skills)** | ~1 min | Development workflow |
| **Auto-instructions** | 0 min | Quick reference via `.instructions.md` |

---

## Quick Setup (5 Minutes)

```powershell
# 1. Install Python packages
pip install mcp fastmcp python-dotenv requests pytz

# 2. Install the CLI package
cd agent-harness
pip install -e .
cd ..

# 3. Install MCP server requirements
pip install -r mcp_server/requirements.txt

# 4. Copy Claude Desktop config (edit paths first!)
copy mcp_server\claude_desktop_config.json %APPDATA%\Claude\claude_desktop_config.json

# 5. Restart Claude Desktop
```

---

## Prepared Files

| File | Purpose | Status |
|------|---------|--------|
| `.instructions.md` | Auto-loaded by Claude Code | Ready |
| `skills/cli-anything-smartmoney/SKILL.md` | Skill documentation | Ready |
| `mcp_server/server.py` | MCP server (40+ tools) | Ready |
| `mcp_server/auth.py` | OAuth 2.0 Device Flow login | Ready |
| `mcp_server/claude_desktop_config.json` | Config template to copy | Ready |
| `mcp_server/requirements.txt` | MCP server dependencies | Ready |
| `.env` | Environment config | Create if missing |

---

## Claude Desktop Config

**Path:** `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "smartmoney": {
      "command": "python",
      "args": ["C:\\<absolute-path>\\mcp_server\\server.py"],
      "env": {
        "BASE_URL": "http://localhost:8080",
        "DEBUG": "false",
        "PYTHONPATH": "C:\\<absolute-path>\\agent-harness"
      }
    }
  }
}
```

Replace `<absolute-path>` with the actual path to the `SMART-MONEY-CLI` folder on your machine.

---

## `.env` File

```env
BASE_URL=http://localhost:8080
DEBUG=false
```

---

## MCP Tool Groups

| Group | Tools |
|-------|-------|
| **Auth** | login, logout, register, verify_email, forgot_password, verify_otp, reset_password, google_login |
| **Profile** | get_profile, update_profile |
| **Notifications** | enable_notification, disable_notification, notification_status |
| **User Income** | get_user_income, create_user_income, update_user_income, delete_user_income |
| **Financial Profile** | get_financial_profile, create_financial_profile, update_financial_profile, delete_financial_profile |
| **Budgets** | list_budgets, get_budget, create_budget, create_bulk_budgets, update_budget, delete_budget |
| **Transactions** | create_transaction, list_transactions, get_transaction, update_transaction, delete_transaction, transaction_analytics |
| **Projects** | check_project_constraints, create_project, list_projects, get_project, update_project, delete_project |
| **Contributions** | add_project_contribution, list_project_contributions, get_project_contribution_summary |
| **Members** | invite_project_member, accept_project_invite, remove_project_member |
| **Tracking** | create_project_tracking, get_project_tracking, update_project_tracking, delete_project_tracking, get_project_history |

---

## Key Valid Values

**Transaction & budget categories:**
`FOOD` | `CLOTHING` | `UTILITIES` | `TRANSPORTATION` | `ENTERTAINMENT` | `HEALTH` | `SHOPPING` | `EDUCATION` | `OTHER`

**Transaction types:** `INCOME` | `EXPENSE`

**Project priority:** `LOW` | `MEDIUM` | `HIGH` (each active project must have a unique priority)

**Project constraints:**
- Maximum 3 active projects at a time
- Deadline: today to 60 months from now (format: `YYYY-MM-DD`)
- User income must be set before creating a project

---

## Common Issues & Fixes

| Issue | Fix |
|-------|-----|
| Module not found | `pip install -e agent-harness` |
| MCP not recognized | `pip install mcp fastmcp` |
| Claude can't find MCP server | Check absolute paths in config; restart Claude |
| API connection refused | Start backend on `:8080`; check `BASE_URL` in `.env` |
| 401 Unauthorized | Re-login; token expired |

---

## Verify Setup

```powershell
# Python packages installed?
python -c "import mcp; from mcp.server.fastmcp import FastMCP; print('MCP OK')"

# CLI package installed?
python -c "from cli_anything_smartmoney.api_client import SmartMoneyAPI; print('CLI OK')"

# Config exists?
Test-Path "$env:APPDATA\Claude\claude_desktop_config.json"

# MCP server starts without errors?
python mcp_server/server.py
# (Ctrl+C to stop)
```

---

## Documentation Map

| File | Content |
|------|---------|
| **README.md** | Project overview, tool list, quick start |
| **ARCHITECTURE.md** | System design, data flow, async model |
| **CLAUDE_INTEGRATION.md** | All 3 integration methods with setup steps |
| **CONFIG_SUMMARY.md** | This file — quick reference |
| **SETUP_CODE.md** | Detailed step-by-step installation guide |
| **QUICK_REF.md** | Developer cheat sheet |
| **SKILL.md** | Full CLI and tool reference |
