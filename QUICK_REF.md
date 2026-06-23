# SmartMoney MCP — Developer Quick Reference

## One-Liner Setup

```powershell
pip install mcp fastmcp python-dotenv requests pytz; cd agent-harness; pip install -e .; cd ..
```

Then copy `mcp_server/claude_desktop_config.json` to `%APPDATA%\Claude\` and update the absolute paths.

---

## Key File Locations

```
SMART-MONEY-CLI/
├── .env                            ← BASE_URL config
├── .instructions.md                ← Auto-loaded by Claude Code
├── README.md                       ← Start here
├── setup_claude.ps1                ← Run this for automated setup
│
├── mcp_server/
│   ├── server.py                   ← MCP server (all tool definitions)
│   ├── auth.py                     ← OAuth 2.0 Device Flow login
│   ├── requirements.txt
│   └── claude_desktop_config.json  ← Copy to %APPDATA%\Claude\
│
└── agent-harness/
    └── cli_anything_smartmoney/
        ├── api_client.py           ← SmartMoneyAPI REST client
        ├── validators.py           ← Client-side validation
        ├── config.py               ← .env loader
        └── storage/__init__.py     ← Token persistence
```

---

## MCP Tools Quick Reference

### Auth
```
login()                            # Browser OAuth — no passwords through Claude
logout()
register(fullname, email, password)
verify_email(email, otp)
forgot_password(email)
verify_otp(email, otp)
reset_password(new_password, reset_token)
google_login(id_token)
```

### Profile & Notifications
```
get_profile()
update_profile(fullname?, phone?)
enable_notification()
disable_notification()
notification_status()
```

### User Income
```
get_user_income()
create_user_income(net_income, usable_income, currency?, ...)
update_user_income(net_income?, usable_income?, currency?, ...)
delete_user_income()
```

### Financial Profile
```
get_financial_profile()
create_financial_profile(role, living_status, income_level,
    transport_mode, spending_style, work_style,
    family_status, study_intensity, health_need)
update_financial_profile(...)     # same fields, all required
delete_financial_profile()
```

### Budgets
```
list_budgets(month, year)
get_budget(budget_id)
create_budget(category, amount_limit, month, year)
create_bulk_budgets(month, year, food?, transportation?,
    entertainment?, health?, shopping?,
    education?, clothing?, utilities?, other?)
update_budget(budget_id, amount_limit?, spent?)
delete_budget(budget_id)
```

### Transactions
```
create_transaction(amount, category, transaction_type, description)
list_transactions(page?, size?, category?, transaction_type?)
get_transaction(transaction_id)
update_transaction(transaction_id, amount?, category?,
    transaction_type?, description?)
delete_transaction(transaction_id)
transaction_analytics(year, month?)
```

### Projects
```
check_project_constraints(name, target_amount, deadline,
    priority?, currency?, description?)
create_project(name, target_amount, deadline,
    project_type?, description?, priority?, currency?)
list_projects()
get_project(project_id)
update_project(project_id, name?, description?,
    target_amount?, deadline?, priority?)
delete_project(project_id)
```

### Contributions, Members, Tracking
```
add_project_contribution(project_id, amount, note?)
list_project_contributions(project_id)
get_project_contribution_summary(project_id)

invite_project_member(project_id, email)
accept_project_invite(project_id)
remove_project_member(project_id, user_id)

create_project_tracking(project_id, money_saved, current_month)
get_project_tracking(project_id)
update_project_tracking(project_id, money_saved?, current_month?)
delete_project_tracking(project_id)
get_project_history(project_id)
```

---

## Valid Enum Values

**Categories (transactions & budgets):**
`FOOD` `CLOTHING` `UTILITIES` `TRANSPORTATION` `ENTERTAINMENT`
`HEALTH` `SHOPPING` `EDUCATION` `OTHER`

**Transaction type:** `INCOME` | `EXPENSE`

**Project priority:** `LOW` | `MEDIUM` | `HIGH`

**Financial profile enums:**
```
role:             BUSINESS_OWNER | FREELANCER | OFFICE_WORKER | STUDENT
living_status:    DORM | OWN_HOUSE | RENT_ROOM | WITH_FAMILY
income_level:     HIGH | LOW | MEDIUM
transport_mode:   BUS | CAR | MOTORBIKE | RIDE_HAILING
spending_style:   BALANCED | FRUGAL | SPENDER
work_style:       HYBRID | NONE | ONSITE | PART_TIME | REMOTE
family_status:    MARRIED | SINGLE
study_intensity:  COURSE_HEAVY | NORMAL
health_need:      HIGH | LOW | NORMAL
```

---

## Project Business Rules

| Rule | Value |
|------|-------|
| Max active projects | 3 |
| Max deadline | 60 months from today |
| Priority uniqueness | Each active project needs a unique priority |
| Income prerequisite | `create_user_income` must be called first |
| Deadline format | `YYYY-MM-DD` |

---

## Config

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
      "args": ["C:\\<path>\\mcp_server\\server.py"],
      "env": {
        "BASE_URL": "http://localhost:8080",
        "PYTHONPATH": "C:\\<path>\\agent-harness"
      }
    }
  }
}
```

---

## Verify Installation

```powershell
# MCP packages
python -c "from mcp.server.fastmcp import FastMCP; print('FastMCP OK')"

# CLI package
python -c "from cli_anything_smartmoney.api_client import SmartMoneyAPI; print('CLI OK')"

# Config file exists
Test-Path "$env:APPDATA\Claude\claude_desktop_config.json"

# Server starts
python mcp_server/server.py   # Ctrl+C to stop
```

---

## Troubleshoot

| Error | Fix |
|-------|-----|
| `ModuleNotFoundError: cli_anything_smartmoney` | `pip install -e agent-harness` |
| `ModuleNotFoundError: mcp` | `pip install mcp fastmcp` |
| Claude can't find MCP | Restart Claude; check absolute paths in config |
| `Connection refused` | Start backend on `:8080` |
| `401 Unauthorized` | Re-run `login()` — token may have expired |
| `❌ Priority already used` | Each active project needs a unique priority |
| `❌ Max 3 active projects` | Complete or pause an existing project first |

---

## Extend the MCP Server

Add a new tool in `mcp_server/server.py`:

```python
@mcp.tool()
async def my_custom_tool(param1: str, param2: int) -> dict:
    """Description shown to Claude."""
    return await _run(lambda: _api().some_api_method(param1, param2))
```

Add a new backend method in `agent-harness/cli_anything_smartmoney/api_client.py`:

```python
def some_api_method(self, param1: str, param2: int):
    url = f"{self.base_url}/api/v1/some-endpoint"
    response = requests.post(url, headers=self._headers(), json={"p1": param1, "p2": param2})
    return response.json()
```

---

## Dependencies

```
mcp>=0.1.0
fastmcp>=0.1.0
requests>=2.28.0
python-dotenv>=0.19.0
pytz
```

---

Generated: June 2026
