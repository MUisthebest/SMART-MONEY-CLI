# SmartMoney CLI — Claude MCP Integration

A Python-based financial management tool integrated with Claude Desktop via the Model Context Protocol (MCP). Claude interacts directly with the SmartMoney backend through MCP tools — no manual CLI commands needed.

## Quick Start

### Option 1: Automated Setup (Recommended)

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup_claude.ps1
```

### Option 2: Manual Setup

```powershell
# 1. Install dependencies
pip install mcp fastmcp python-dotenv requests pytz

# 2. Install the agent-harness package
cd agent-harness
pip install -e .
cd ..

# 3. Configure Claude Desktop
#    Copy mcp_server/claude_desktop_config.json to %APPDATA%\Claude\claude_desktop_config.json
#    Update the absolute paths inside that file to match your system

# 4. Restart Claude Desktop
```

## How It Works

Claude communicates with the SmartMoney backend through a FastMCP server. When you chat with Claude, it calls MCP tools that map directly to backend REST API calls.

```
Claude Desktop
    │  MCP Protocol (stdio)
    ▼
mcp_server/server.py   (FastMCP + asyncio + ThreadPoolExecutor)
    │  Python import
    ▼
agent-harness/cli_anything_smartmoney/
    ├── api_client.py    SmartMoneyAPI — HTTP REST client
    ├── validators.py    Client-side input validation
    └── storage/         JWT token persistence
    │  HTTP REST
    ▼
Backend API  (http://localhost:8080)
```

## Available MCP Tools

### Authentication
| Tool | Description |
|------|-------------|
| `login` | Browser-based OAuth 2.0 Device Flow — credentials never pass through Claude |
| `logout` | Clear saved token |
| `register` | Create a new account |
| `verify_email` | Verify email with OTP |
| `forgot_password` | Request password-reset OTP |
| `verify_otp` | Verify password-reset OTP |
| `reset_password` | Set new password with reset token |
| `google_login` | Login with a Google ID token |

### Profile & Notifications
| Tool | Description |
|------|-------------|
| `get_profile` | Get current user profile |
| `update_profile` | Update name or phone number |
| `enable_notification` | Enable push/email notifications |
| `disable_notification` | Disable notifications |
| `notification_status` | Check current notification settings |

### User Income
| Tool | Description |
|------|-------------|
| `get_user_income` | Fetch income settings |
| `create_user_income` | Set income for the first time (required before creating projects) |
| `update_user_income` | Update income values |
| `delete_user_income` | Remove income record |

### Financial Profile
| Tool | Description |
|------|-------------|
| `get_financial_profile` | Get lifestyle profile used for AI budget recommendations |
| `create_financial_profile` | Create lifestyle profile |
| `update_financial_profile` | Update lifestyle profile |
| `delete_financial_profile` | Remove lifestyle profile |

### Budgets
| Tool | Description |
|------|-------------|
| `list_budgets` | List all budgets for a given month and year |
| `get_budget` | Get a specific budget by ID |
| `create_budget` | Create a budget for one category |
| `create_bulk_budgets` | Set multiple category budgets at once |
| `update_budget` | Update amount limit or spent value |
| `delete_budget` | Delete a budget |

### Transactions
| Tool | Description |
|------|-------------|
| `create_transaction` | Add an income or expense transaction |
| `list_transactions` | List transactions with optional filters |
| `get_transaction` | Get a specific transaction by ID |
| `update_transaction` | Modify a transaction |
| `delete_transaction` | Delete a transaction |
| `transaction_analytics` | Get spending analytics for a year or month |

### Projects
| Tool | Description |
|------|-------------|
| `check_project_constraints` | Validate project parameters before creation |
| `create_project` | Create a savings project |
| `list_projects` | List all projects |
| `get_project` | Get project details by ID |
| `update_project` | Update a project |
| `delete_project` | Delete a project |

### Project Contributions
| Tool | Description |
|------|-------------|
| `add_project_contribution` | Add money to a project |
| `list_project_contributions` | List all contributions for a project |
| `get_project_contribution_summary` | Get contribution stats and progress |

### Project Members
| Tool | Description |
|------|-------------|
| `invite_project_member` | Invite a collaborator by email |
| `accept_project_invite` | Accept a project invitation |
| `remove_project_member` | Remove a project member |

### Project Tracking
| Tool | Description |
|------|-------------|
| `create_project_tracking` | Initialize a tracking record |
| `get_project_tracking` | Get the tracking record |
| `update_project_tracking` | Update tracking data |
| `delete_project_tracking` | Delete the tracking record |
| `get_project_history` | Get the full tracking history |

## Configuration

### `.env` (project root)

```env
BASE_URL=http://localhost:8080
DEBUG=false
```

### `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "smartmoney": {
      "command": "python",
      "args": ["C:\\path\\to\\SMART-MONEY-CLI\\mcp_server\\server.py"],
      "env": {
        "BASE_URL": "http://localhost:8080",
        "PYTHONPATH": "C:\\path\\to\\SMART-MONEY-CLI\\agent-harness"
      }
    }
  }
}
```

## Usage Examples

Chat with Claude naturally — it selects and calls the right MCP tool automatically:

```
"Login to SmartMoney"
→ Calls login() — opens browser for secure OAuth login

"Add a 50000 food expense for lunch"
→ Calls create_transaction(amount=50000, category="FOOD",
    transaction_type="EXPENSE", description="lunch")

"Show my transactions"
→ Calls list_transactions(page=0, size=10)

"Create a vacation savings project targeting 5 million by December 31"
→ Calls create_project(name="Vacation", target_amount=5000000,
    deadline="2026-12-31", priority="MEDIUM")

"Set monthly budgets: 2M food, 1M transport, 500k entertainment"
→ Calls create_bulk_budgets(month=6, year=2026,
    food=2000000, transportation=1000000, entertainment=500000)
```

## File Structure

```
SMART-MONEY-CLI/
├── .env                              # Environment variables
├── .instructions.md                  # Auto-loaded context for Claude Code
├── setup_claude.ps1                  # Automated setup script
│
├── agent-harness/
│   ├── setup.py
│   └── cli_anything_smartmoney/
│       ├── __init__.py
│       ├── cli.py                    # CLI entry point
│       ├── api_client.py             # SmartMoneyAPI REST client
│       ├── config.py                 # Config loader (.env)
│       └── storage/
│           └── __init__.py           # JWT token persistence
│
├── mcp_server/
│   ├── server.py                     # FastMCP server — all MCP tool definitions
│   ├── auth.py                       # OAuth 2.0 Device Flow handler
│   ├── requirements.txt
│   └── claude_desktop_config.json    # Claude Desktop config template
│
└── skills/
    └── cli-anything-smartmoney/
        └── SKILL.md                  # Skill documentation
```

## Requirements

- Python 3.8+
- Claude Desktop (latest version)
- Backend API running at `http://localhost:8080`
- ~200 MB disk space (including virtualenv)

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Claude doesn't see SmartMoney tools | Restart Claude Desktop; verify config file path and absolute paths |
| `ModuleNotFoundError: cli_anything_smartmoney` | Run `pip install -e agent-harness` |
| `Cannot connect to SmartMoney backend` | Start the backend API server on port 8080 |
| `mcp.server.fastmcp not found` | Run `pip install mcp fastmcp` |
| Login fails or times out | Retry; check that a browser popup is not being blocked |

For detailed setup instructions, see **SETUP_CODE.md**.
For architecture details, see **ARCHITECTURE.md**.

---

Last Updated: June 2026
