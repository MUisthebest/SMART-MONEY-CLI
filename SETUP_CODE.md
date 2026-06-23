# SMART-MONEY-CLI — Complete Setup Guide

Full installation and configuration documentation for SMART-MONEY-CLI with Claude Desktop MCP integration.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [System Architecture](#system-architecture)
3. [Prerequisites](#prerequisites)
4. [Installation](#installation)
5. [Configuration](#configuration)
6. [Testing & Verification](#testing--verification)
7. [Troubleshooting](#troubleshooting)
8. [File Structure](#file-structure)
9. [MCP Tool Reference](#mcp-tool-reference)

---

## Project Overview

**SMART-MONEY-CLI** integrates Claude Desktop with a SmartMoney financial management backend through the Model Context Protocol (MCP). Claude calls MCP tools that map directly to REST API calls — no manual CLI commands needed.

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| **MCP Server** | Bridges Claude ↔ SmartMoneyAPI | `mcp_server/server.py` |
| **Auth handler** | OAuth 2.0 Device Flow login | `mcp_server/auth.py` |
| **API Client** | HTTP REST client for backend | `agent-harness/cli_anything_smartmoney/api_client.py` |
| **Validators** | Client-side input validation | `agent-harness/cli_anything_smartmoney/validators.py` |
| **Token storage** | JWT persistence | `agent-harness/cli_anything_smartmoney/storage/` |
| **Config** | `.env` loader | `agent-harness/cli_anything_smartmoney/config.py` |

### Capabilities

```
Login / register / password reset (browser-based OAuth)
Profile management
Notification preferences
User income & financial lifestyle profile
Category budgets (single and bulk)
Transaction tracking (add, list, update, delete, analytics)
Savings projects (create, manage, track progress)
Team collaboration (invite members, accept invites)
```

---

## System Architecture

```
Claude Desktop Chat
    │  MCP Protocol (stdio, JSON-RPC)
    ▼
mcp_server/server.py  (FastMCP + asyncio + ThreadPoolExecutor)
    │  Python import
    ▼
agent-harness/cli_anything_smartmoney/
    ├── api_client.py     SmartMoneyAPI — wraps all backend endpoints
    ├── validators.py     Pre-flight validation (projects, budgets, income, profile)
    ├── config.py         BASE_URL and DEBUG from .env
    └── storage/          Token save/load/clear
    │  HTTP REST (15 s timeout)
    ▼
Backend API  http://localhost:8080
    /api/v1/auth/*
    /api/v1/user-income/me
    /api/v1/user-financial-profile
    /api/v1/budgets  +  /api/v1/budgets/bulk
    /api/v1/transactions  +  analytics
    /api/v1/projects  +  contributions, members, tracking
```

---

## Prerequisites

### System Requirements

- **OS:** Windows (PowerShell 5.0+), macOS, or Linux
- **Python:** 3.8 or higher
- **Disk Space:** ~200 MB (including virtualenv)
- **Backend:** SmartMoney API running on `http://localhost:8080`

### Software Requirements

- Python 3.8+ with pip
- Claude Desktop (latest version)
- Git (optional, for cloning)

### Verify Prerequisites

```powershell
python --version        # must be 3.8+
pip --version
$PSVersionTable.PSVersion   # Windows: must be 5.0+
```

---

## Installation

### Method 1: Automated Setup (Recommended)

```powershell
cd SMART-MONEY-CLI
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup_claude.ps1
```

The script:
1. Verifies Python installation
2. Installs `mcp`, `fastmcp`, `python-dotenv`, `requests`, `pytz`
3. Installs the CLI package (`pip install -e agent-harness`)
4. Installs MCP server requirements
5. Copies and configures `claude_desktop_config.json`
6. Verifies all imports

---

### Method 2: Manual Step-by-Step

#### Step 1 — (Optional) Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

#### Step 2 — Install core packages

```powershell
pip install mcp fastmcp python-dotenv requests pytz
```

#### Step 3 — Install the CLI package

```powershell
cd agent-harness
pip install -e .
cd ..
```

Verify:
```powershell
python -c "from cli_anything_smartmoney.api_client import SmartMoneyAPI; print('OK')"
```

#### Step 4 — Install MCP server requirements

```powershell
pip install -r mcp_server/requirements.txt
```

#### Step 5 — Create the `.env` file

```env
BASE_URL=http://localhost:8080
DEBUG=false
```

#### Step 6 — Configure Claude Desktop

Get absolute paths:
```powershell
(Get-Item "mcp_server\server.py").FullName
(Get-Item "agent-harness").FullName
```

Copy the template:
```powershell
$claudeDir = "$env:APPDATA\Claude"
if (-not (Test-Path $claudeDir)) { New-Item -ItemType Directory -Force -Path $claudeDir | Out-Null }
Copy-Item "mcp_server\claude_desktop_config.json" "$claudeDir\claude_desktop_config.json" -Force
```

Edit `%APPDATA%\Claude\claude_desktop_config.json` with the absolute paths:

```json
{
  "mcpServers": {
    "smartmoney": {
      "command": "python",
      "args": ["C:\\Users\\YourName\\...\\mcp_server\\server.py"],
      "env": {
        "BASE_URL": "http://localhost:8080",
        "DEBUG": "false",
        "PYTHONPATH": "C:\\Users\\YourName\\...\\agent-harness"
      }
    }
  }
}
```

#### Step 7 — Restart Claude Desktop

Close Claude Desktop completely (including from the system tray), then reopen it.

---

## Configuration

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `BASE_URL` | `http://localhost:8080` | Backend API base URL |
| `DEBUG` | `false` | Enable verbose logging |
| `PYTHONPATH` | — | Set to the `agent-harness` directory (in MCP config) |

### Claude Desktop Config Fields

| Field | Description |
|-------|-------------|
| `command` | Python interpreter (`python` or full path) |
| `args[0]` | Absolute path to `mcp_server/server.py` |
| `env.BASE_URL` | API server URL |
| `env.PYTHONPATH` | Absolute path to `agent-harness/` |
| `env.DEBUG` | `"true"` or `"false"` |

---

## Testing & Verification

### Quick Verification

```powershell
# FastMCP installed?
python -c "from mcp.server.fastmcp import FastMCP; print('FastMCP OK')"

# CLI package installed?
python -c "from cli_anything_smartmoney.api_client import SmartMoneyAPI; print('CLI OK')"

# Config file exists?
Test-Path "$env:APPDATA\Claude\claude_desktop_config.json"

# MCP server starts without errors?
python mcp_server/server.py   # Ctrl+C to stop
```

### Test in Claude Desktop

After restarting Claude Desktop, test these prompts:

```
1. "Login to SmartMoney"
   → Browser opens for OAuth login

2. "Show my profile"
   → Returns user name, email, phone

3. "Add a 50000 food expense for lunch"
   → Creates EXPENSE transaction

4. "List my transactions"
   → Returns paginated transaction list

5. "Show my spending analytics for 2026"
   → Returns analytics summary
```

### Test API Connectivity

```powershell
python -c "
import requests
try:
    r = requests.get('http://localhost:8080/api/v1/auth/me', timeout=5)
    print(f'Backend reachable, status: {r.status_code}')
except Exception as e:
    print(f'Backend not reachable: {e}')
"
```

---

## Troubleshooting

### Python Not Found

```powershell
Get-Command python
# If missing, add Python to PATH and restart PowerShell
```

---

### ModuleNotFoundError: cli_anything_smartmoney

```powershell
cd agent-harness
pip uninstall cli-anything-smartmoney -y
pip install -e .
python -c "from cli_anything_smartmoney.api_client import SmartMoneyAPI; print('OK')"
```

Ensure `PYTHONPATH` in `claude_desktop_config.json` points to the `agent-harness` folder.

---

### ModuleNotFoundError: mcp.server.fastmcp

```powershell
pip uninstall mcp fastmcp -y
pip install mcp fastmcp
python -c "from mcp.server.fastmcp import FastMCP; print('OK')"
```

---

### Claude Cannot Connect to MCP Server

```powershell
# 1. Verify config exists
Test-Path "$env:APPDATA\Claude\claude_desktop_config.json"

# 2. Read config and check paths
Get-Content "$env:APPDATA\Claude\claude_desktop_config.json"

# 3. Verify the paths actually exist
Test-Path "C:\<your-path>\mcp_server\server.py"
Test-Path "C:\<your-path>\agent-harness"

# 4. Fully close Claude (Task Manager) and reopen
# 5. Check logs
Get-ChildItem "$env:APPDATA\Claude\logs\" | Sort-Object LastWriteTime -Descending | Select-Object -First 3
```

---

### API Connection Refused

```powershell
# Check if backend is running on port 8080
Get-NetTCPConnection -LocalPort 8080 -ErrorAction SilentlyContinue

# Test connectivity
Invoke-WebRequest -Uri "http://localhost:8080/api/v1/auth/me" -ErrorAction SilentlyContinue
```

Start your Spring Boot backend server if it is not running.

---

### 401 Unauthorized

The stored access token has expired. In Claude chat:
```
"Login to SmartMoney"
```

---

### PowerShell Execution Policy

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup_claude.ps1
```

---

## File Structure

```
SMART-MONEY-CLI/
│
├── .env                               # Environment variables
├── .instructions.md                   # Auto-loaded by Claude Code
├── .gitattributes
├── setup_claude.ps1                   # Automated setup script
├── README.md                          # Project overview
├── ARCHITECTURE.md                    # System architecture
├── CLAUDE_INTEGRATION.md              # Integration guide (3 methods)
├── CONFIG_SUMMARY.md                  # Quick reference
├── QUICK_REF.md                       # Developer cheat sheet
├── SETUP_CLAUDE.md                    # Step-by-step Claude setup
├── SETUP_CODE.md                      # This file
│
├── agent-harness/
│   ├── setup.py
│   └── cli_anything_smartmoney/
│       ├── __init__.py
│       ├── cli.py                     # CLI entry point
│       ├── api_client.py              # SmartMoneyAPI — full HTTP client
│       ├── config.py                  # .env loader (BASE_URL, DEBUG)
│       └── storage/
│           └── __init__.py            # save_token / load_token / clear_token
│
├── mcp_server/
│   ├── server.py                      # FastMCP server — all MCP tool definitions
│   ├── auth.py                        # OAuth 2.0 Device Flow handler
│   ├── requirements.txt               # mcp, fastmcp, requests, click, python-dotenv
│   └── claude_desktop_config.json     # Config template to copy
│
└── skills/
    └── cli-anything-smartmoney/
        ├── SKILL.md                   # Full skill documentation
        ├── config.json
        ├── cli-anything-smartmoney.cmd
        └── bin/
            └── cli-anything-smartmoney/
                └── cli-anything-smartmoney.ps1
```

---

## MCP Tool Reference

All tools are exposed by `mcp_server/server.py` and called by Claude automatically.

### Authentication

| Tool | Parameters | Description |
|------|-----------|-------------|
| `login` | — | Browser OAuth 2.0 Device Flow |
| `logout` | — | Clear token and log out |
| `register` | `fullname`, `email`, `password` | Create new account |
| `verify_email` | `email`, `otp` | Verify email OTP |
| `forgot_password` | `email` | Request reset OTP |
| `verify_otp` | `email`, `otp` | Verify reset OTP |
| `reset_password` | `new_password`, `reset_token` | Set new password |
| `google_login` | `id_token` | Login with Google ID token |

### Profile & Notifications

| Tool | Parameters | Description |
|------|-----------|-------------|
| `get_profile` | — | Get current user profile |
| `update_profile` | `fullname?`, `phone?` | Update profile fields |
| `enable_notification` | — | Enable notifications |
| `disable_notification` | — | Disable notifications |
| `notification_status` | — | Get notification settings |

### User Income

| Tool | Parameters | Description |
|------|-----------|-------------|
| `get_user_income` | — | Fetch income record |
| `create_user_income` | `net_income`, `usable_income`, `currency?`, `calculation_note?`, `auto_invest_surplus?` | Create income (first time) |
| `update_user_income` | All fields optional | Update income record |
| `delete_user_income` | — | Remove income record |

### Financial Profile

| Tool | Parameters | Description |
|------|-----------|-------------|
| `get_financial_profile` | — | Fetch lifestyle profile |
| `create_financial_profile` | 9 enum fields (all required) | Create lifestyle profile |
| `update_financial_profile` | 9 enum fields (all required) | Update lifestyle profile |
| `delete_financial_profile` | — | Remove profile |

### Budgets

| Tool | Parameters | Description |
|------|-----------|-------------|
| `list_budgets` | `month`, `year` | List budgets for a month |
| `get_budget` | `budget_id` | Get one budget by ID |
| `create_budget` | `category`, `amount_limit`, `month`, `year` | Create one budget |
| `create_bulk_budgets` | `month`, `year`, category amounts (optional) | Create multiple budgets |
| `update_budget` | `budget_id`, `amount_limit?`, `spent?` | Update a budget |
| `delete_budget` | `budget_id` | Delete a budget |

### Transactions

| Tool | Parameters | Description |
|------|-----------|-------------|
| `create_transaction` | `amount`, `category`, `transaction_type`, `description` | Add transaction |
| `list_transactions` | `page?`, `size?`, `category?`, `transaction_type?` | List transactions |
| `get_transaction` | `transaction_id` | Get one transaction |
| `update_transaction` | `transaction_id`, optional fields | Update transaction |
| `delete_transaction` | `transaction_id` | Delete transaction |
| `transaction_analytics` | `year`, `month?` | Get analytics |

### Projects

| Tool | Parameters | Description |
|------|-----------|-------------|
| `check_project_constraints` | name, target_amount, deadline, priority?, currency?, description? | Validate before creating |
| `create_project` | name, target_amount, deadline, project_type?, description?, priority?, currency? | Create project |
| `list_projects` | — | List all projects |
| `get_project` | `project_id` | Get project details |
| `update_project` | `project_id`, optional fields | Update project |
| `delete_project` | `project_id` | Delete project |

### Contributions, Members, Tracking

| Tool | Parameters | Description |
|------|-----------|-------------|
| `add_project_contribution` | `project_id`, `amount`, `note?` | Add contribution |
| `list_project_contributions` | `project_id` | List contributions |
| `get_project_contribution_summary` | `project_id` | Get summary stats |
| `invite_project_member` | `project_id`, `email` | Invite member |
| `accept_project_invite` | `project_id` | Accept invitation |
| `remove_project_member` | `project_id`, `user_id` | Remove member |
| `create_project_tracking` | `project_id`, `money_saved`, `current_month` | Init tracking |
| `get_project_tracking` | `project_id` | Get tracking record |
| `update_project_tracking` | `project_id`, `money_saved?`, `current_month?` | Update tracking |
| `delete_project_tracking` | `project_id` | Delete tracking |
| `get_project_history` | `project_id` | Full tracking history |

---

## Quick Recovery

If something breaks:

```powershell
# Reinstall everything
pip uninstall mcp fastmcp cli-anything-smartmoney -y
pip install mcp fastmcp python-dotenv requests pytz
cd agent-harness; pip install -e .; cd ..

# Re-run setup
.\setup_claude.ps1

# Restart Claude Desktop
```

---

**Last Updated:** June 2026
**Status:** Complete and Tested
**Compatibility:** Windows / macOS / Linux, Python 3.8+, Claude Desktop
