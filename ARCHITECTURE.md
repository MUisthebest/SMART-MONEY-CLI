# SmartMoney Claude Integration Architecture

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Claude Desktop                         │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  Claude Chat                                          │  │
│  │  "Add 50k food expense"                               │  │
│  └──────────────────────┬────────────────────────────────┘  │
└─────────────────────────┼────────────────────────────────────┘
                          │
                          │ MCP Protocol
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    MCP Server                               │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  FastMCP Instance                                     │  │
│  │  - login()                                            │  │
│  │  - add_expense()                                      │  │
│  │  - list_transactions()                                │  │
│  │  - (More tools...)                                    │  │
│  └──────────────────────┬────────────────────────────────┘  │
│                          │                                   │
│  mcp_server/server.py    │ Import                           │
└──────────────────────────┼─────────────────────────────────-┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              SmartMoney CLI Tool                            │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  SmartMoneyAPI Client                                 │  │
│  │  - login(email, password)                             │  │
│  │  - create_transaction(amount, category, ...)          │  │
│  │  - list_transactions(page, size, ...)                 │  │
│  │  - list_projects()                                    │  │
│  │  - (50+ methods)                                      │  │
│  └──────────────────────┬────────────────────────────────┘  │
│  agent-harness/                                             │
│  cli_anything_smartmoney/                                   │
└──────────────────────────┼─────────────────────────────────-┘
                          │
                          │ HTTP REST API
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              Backend API Server                             │
│  http://localhost:8080                                      │
│  - /api/v1/auth/login                                       │
│  - /api/v1/auth/register                                    │
│  - /api/v1/transactions                                     │
│  - /api/v1/projects                                         │
│  - (More endpoints...)                                      │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 Integration Flow

### User Input → Claude Chat

```
User: "Add 50000 food expense for lunch"
   ↓
Claude Understanding
   ↓
Claude generates command:
   cli-anything-smartmoney transaction add \
     --amount 50000 \
     --category Food \
     --type EXPENSE \
     --description lunch
   ↓
MCP Server executes tool
   ↓
SmartMoneyAPI.create_transaction()
   ↓
HTTP POST to /api/v1/transactions
   ↓
Result: {"success": true, "transactionId": "tx_123"}
   ↓
Claude returns: "✓ Added 50k food expense"
```

---

## 🔄 Claude Desktop Configuration

```json
{
  "mcpServers": {
    "smartmoney": {
      "command": "python",
      "args": ["path/to/mcp_server/server.py"],
      "env": {
        "BASE_URL": "http://localhost:8080",
        "PYTHONPATH": "path/to/agent-harness"
      }
    }
  }
}
```

**When Claude starts:**
1. Reads config from `%APPDATA%\Claude\claude_desktop_config.json`
2. Spawns Python process with `server.py`
3. Connects via MCP protocol (stdio)
4. Registers tools from `@mcp.tool()` decorators
5. Makes tools available in chat

---

## 📂 Configuration Files

### 1. `.env` (Environment Config)
```env
BASE_URL=http://localhost:8080
DEBUG=false
```
Used by: CLI tool, API client

### 2. `.instructions.md` (Claude Auto-Load)
```markdown
# SmartMoney CLI Tool
Use cli-anything-smartmoney to manage finances...
```
Auto-loaded by Copilot Chat

### 3. `claude_desktop_config.json` (Claude Desktop)
```json
{
  "mcpServers": {
    "smartmoney": {...}
  }
}
```
Tells Claude how to start MCP server

### 4. `SKILL.md` (Documentation)
Full reference for all commands

---

## 🎯 Data Flow

```
┌──────────────────────┐
│  User Input          │
│  "Add transaction"   │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────────────────┐
│  Claude Chat                      │
│  - Understands intent             │
│  - Converts to CLI command        │
│  - Calls MCP tool                 │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│  MCP Server (server.py)           │
│  - Receives tool call             │
│  - Routes to correct function     │
│  - Creates SmartMoneyAPI instance │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│  SmartMoneyAPI Client             │
│  - Constructs API request         │
│  - Handles authentication         │
│  - Manages local token storage    │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│  HTTP Request                     │
│  POST /api/v1/transactions        │
│  Headers: Authorization: Bearer.. │
│  Body: {amount, category, type}   │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│  Backend API                      │
│  - Validates request              │
│  - Processes transaction          │
│  - Returns response               │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│  Response to Claude               │
│  {"success": true, ...}           │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│  User Result                      │
│  "✓ Added 50k expense"            │
└──────────────────────────────────┘
```

---

## 🔐 Authentication Flow

```
┌─────────────────────────┐
│  First Time User        │
│  Needs to Login         │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────────────────────────┐
│  Claude: login --email user@example.com     │
│                --password xxxxxx            │
└────────────┬────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────┐
│  Backend validates credentials              │
│  Returns accessToken                        │
└────────────┬────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────┐
│  CLI saves token to local storage            │
│  ~/.smartmoney/token.json                   │
└────────────┬────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────┐
│  Subsequent Commands                        │
│  Token loaded automatically                 │
│  Attached to all API requests               │
└─────────────────────────────────────────────┘
```

---

## 🛠️ Tool Registration (MCP)

**In `mcp_server/server.py`:**

```python
@mcp.tool()
def add_expense(amount: float, category: str, description: str = ""):
    """Add expense transaction."""
    return client.create_transaction(
        amount=amount,
        category=category,
        transaction_type="EXPENSE",
        description=description
    )
```

**Claude sees this as:**
```
Tool: add_expense
Parameters:
  - amount: float (required)
  - category: string (required)
  - description: string (optional)
Description: "Add expense transaction."
```

---

## 📡 MCP Protocol

### Message Flow (Simplified)

```
Claude Desktop
    ├─ stdin/stdout with MCP Server
    │
Client Connection:
    ├─ {"jsonrpc": "2.0", "method": "initialize", ...}
    └─ {"result": {"capabilities": {"tools": {...}}}}
    
Tool Call:
    ├─ {"jsonrpc": "2.0", "method": "tools/call", 
    │   "params": {"name": "add_expense", "arguments": {...}}}
    └─ {"result": {"content": [{"text": "..."}]}}
```

---

## 🎛️ Configuration Hierarchy

```
┌────────────────────────────────┐
│  system environment            │  (Python PATH, etc.)
│  variables                     │
└────────────────────────────────┘
           ↑
┌────────────────────────────────┐
│  claude_desktop_config.json    │  (MCP Server env)
│  "env" section                 │
└────────────────────────────────┘
           ↑
┌────────────────────────────────┐
│  .env file                     │  (CLI config)
│  (BASE_URL, DEBUG)             │
└────────────────────────────────┘
           ↑
┌────────────────────────────────┐
│  config.py                     │
│  (Final resolved values)       │
└────────────────────────────────┘
```

**Priority:** MCP env > .env file > Default values

---

## ✅ Integration Checklist

- [x] **CLI Tool** - 50+ commands implemented
- [x] **API Client** - Full REST API wrapper
- [x] **MCP Server** - FastMCP server with tools
- [x] **Config Files** - `.env`, `claude_desktop_config.json`
- [x] **Instructions** - `.instructions.md` auto-loaded
- [x] **Documentation** - `SKILL.md` complete
- [x] **Setup Script** - `setup_claude.ps1` automated

---

## 🚀 Ready to Deploy

All components are configured and ready for Claude integration!

**Next: Run `setup_claude.ps1` or follow `SETUP_CLAUDE.md`**
