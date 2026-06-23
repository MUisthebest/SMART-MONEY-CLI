# SmartMoney MCP — System Architecture

## Overview

The system connects Claude Desktop to a Spring Boot backend through an MCP (Model Context Protocol) server written in Python. Claude calls MCP tools, which are async wrappers that execute HTTP requests against the backend via the `SmartMoneyAPI` client.

---

## Component Diagram

```
┌──────────────────────────────────────────────────────────┐
│                     Claude Desktop                       │
│   "Add 50000 food expense for lunch"                     │
└──────────────────────────┬───────────────────────────────┘
                           │  MCP Protocol (JSON-RPC / stdio)
                           ▼
┌──────────────────────────────────────────────────────────┐
│              mcp_server/server.py                        │
│                                                          │
│   FastMCP instance  +  asyncio  +  ThreadPoolExecutor   │
│                                                          │
│   MCP tools (async):                                     │
│     Auth:         login, logout, register, ...           │
│     Profile:      get_profile, update_profile            │
│     Notifications: enable/disable/status                 │
│     Income:       get/create/update/delete_user_income   │
│     Fin. Profile: get/create/update/delete               │
│     Budgets:      list/get/create/bulk/update/delete     │
│     Transactions: create/list/get/update/delete/analytics│
│     Projects:     create/list/get/update/delete + check  │
│     Contributions: add/list/summary                      │
│     Members:      invite/accept/remove                   │
│     Tracking:     create/get/update/delete/history       │
└──────────────────────────┬───────────────────────────────┘
                           │  Python import
                           ▼
┌──────────────────────────────────────────────────────────┐
│         agent-harness/cli_anything_smartmoney/           │
│                                                          │
│   api_client.py  — SmartMoneyAPI                         │
│     Full HTTP client for all backend endpoints           │
│     Manages Bearer token header                          │
│     Uses Asia/Ho_Chi_Minh timezone for timestamps        │
│                                                          │
│   validators.py  — Input validation (client-side)        │
│     ProjectValidator   (constraints, priority conflict)  │
│     IncomeValidator    (net/usable income rules)         │
│     BudgetValidator    (category, amount, bulk rules)    │
│     FinancialProfileValidator  (enum checks)             │
│                                                          │
│   storage/__init__.py  — JWT token persistence           │
│     save_token / load_token / clear_token                │
│     Stored at ~/.config/smartmoney/credentials.json      │
│                                                          │
│   config.py  — .env loader                               │
│     BASE_URL (default: http://localhost:8080)            │
│     DEBUG                                                │
└──────────────────────────┬───────────────────────────────┘
                           │  HTTP REST (requests, 15 s timeout)
                           ▼
┌──────────────────────────────────────────────────────────┐
│              Backend API  (Spring Boot)                  │
│              http://localhost:8080                        │
│                                                          │
│   /api/v1/auth/*                                         │
│   /api/v1/user-income/me                                 │
│   /api/v1/user-financial-profile                         │
│   /api/v1/budgets  +  /api/v1/budgets/bulk               │
│   /api/v1/transactions  +  /api/v1/transactions/analytics│
│   /api/v1/projects  +  /api/v1/projects/{id}/*           │
└──────────────────────────────────────────────────────────┘
```

---

## Request Flow

```
User (Claude chat)
    │
    │  "Add 50000 food expense for lunch"
    ▼
Claude (natural language understanding)
    │
    │  selects tool: create_transaction
    │  arguments: {amount: 50000, category: "FOOD",
    │              transaction_type: "EXPENSE", description: "lunch"}
    ▼
server.py — @mcp.tool() async create_transaction(...)
    │
    │  await _run(lambda: _api().create_transaction(...))
    │  _run() dispatches to ThreadPoolExecutor
    ▼
SmartMoneyAPI.create_transaction(...)
    │
    │  POST /api/v1/transactions
    │  Authorization: Bearer <token>
    │  Body: {amount, category, type, description, date}
    ▼
Backend API
    │
    │  {"success": true, "data": {...}}
    ▼
Response back to Claude → "Added 50,000 food expense for lunch."
```

---

## Authentication Flow

Login uses **OAuth 2.0 Device Flow** — credentials are entered in the browser and never pass through Claude or the MCP layer.

```
User: "Login to SmartMoney"
    │
    ▼
login() MCP tool
    │
    │  calls device_flow_login() from mcp_server/auth.py
    │  Opens browser for user to authenticate
    ▼
Browser — User enters credentials on SmartMoney login page
    │
    ▼
auth.py receives access token
    │
    │  save_token(access_token)
    │  → ~/.config/smartmoney/credentials.json
    ▼
Subsequent MCP tool calls:
    _api() loads token via load_token()
    Attaches "Authorization: Bearer <token>" to all requests
```

---

## Async Execution Model

All MCP tools are `async` functions. Blocking HTTP calls run in a `ThreadPoolExecutor` (8 workers) to avoid blocking the asyncio event loop.

```python
_executor = ThreadPoolExecutor(max_workers=8)

async def _run(fn) -> dict:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(_executor, lambda: _safe(fn))

def _safe(fn) -> dict:
    try:
        return fn()
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "Cannot connect to backend..."}
    except requests.exceptions.Timeout:
        return {"success": False, "error": "Request timed out after 15s."}
    except Exception as exc:
        return {"success": False, "error": str(exc)}
```

All HTTP requests have a 15-second timeout enforced via a patched `requests.Session.request`.

---

## Validation Layer

Client-side validators run before any HTTP call to catch obvious errors early and return user-friendly messages:

| Validator | Covers |
|-----------|--------|
| `IncomeValidator` | `net_income >= 0`, `usable_income <= net_income`, currency length |
| `FinancialProfileValidator` | All 9 profile enum fields |
| `BudgetValidator` | Category enum, amount > 0, month 1–12, bulk dedup, over-allocation warning |
| `ProjectValidator` | Name length, deadline format/range (max 60 months), priority uniqueness, max 3 active projects, income prerequisite |

---

## Project Constraints (enforced by ProjectValidator)

| Constraint | Value |
|-----------|-------|
| Max active projects | 3 |
| Max deadline | 60 months from today |
| Priority uniqueness | Each active project must have a unique priority (LOW / MEDIUM / HIGH) |
| Income prerequisite | `net_income` and `usable_income` must be set before creating a project |
| Max project name | 120 characters |
| Max description | 500 characters |

---

## Transaction & Budget Categories

```
FOOD | CLOTHING | UTILITIES | TRANSPORTATION | ENTERTAINMENT
HEALTH | SHOPPING | EDUCATION | OTHER
```

Transaction types: `INCOME` | `EXPENSE`

---

## Financial Profile Enums

| Field | Valid values |
|-------|-------------|
| `role` | `BUSINESS_OWNER`, `FREELANCER`, `OFFICE_WORKER`, `STUDENT` |
| `living_status` | `DORM`, `OWN_HOUSE`, `RENT_ROOM`, `WITH_FAMILY` |
| `income_level` | `HIGH`, `LOW`, `MEDIUM` |
| `transport_mode` | `BUS`, `CAR`, `MOTORBIKE`, `RIDE_HAILING` |
| `spending_style` | `BALANCED`, `FRUGAL`, `SPENDER` |
| `work_style` | `HYBRID`, `NONE`, `ONSITE`, `PART_TIME`, `REMOTE` |
| `family_status` | `MARRIED`, `SINGLE` |
| `study_intensity` | `COURSE_HEAVY`, `NORMAL` |
| `health_need` | `HIGH`, `LOW`, `NORMAL` |

---

## Configuration Hierarchy

```
System environment variables
        ↑  overridden by
claude_desktop_config.json  "env" section  (PYTHONPATH, BASE_URL)
        ↑  overridden by
.env file  (BASE_URL, DEBUG)
        ↑  resolved by
config.py  →  BASE_URL, DEBUG used throughout
```

Priority: MCP env config > `.env` file > default values in `config.py`.

---

## MCP Protocol Details

Claude Desktop spawns the MCP server as a child process and communicates over stdio using JSON-RPC 2.0:

```
Claude Desktop  ←──stdin/stdout──→  python mcp_server/server.py
```

Initialization:
```json
{"jsonrpc":"2.0","method":"initialize","params":{"capabilities":{}}}
```

Tool call:
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "create_transaction",
    "arguments": {"amount": 50000, "category": "FOOD",
                  "transaction_type": "EXPENSE", "description": "lunch"}
  }
}
```
