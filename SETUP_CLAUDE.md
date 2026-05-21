# Setup Script cho Claude Integration

## Windows Setup (PowerShell)

### Step 1: Kiểm tra Python
```powershell
python --version
pip --version
```

### Step 2: Cài đặt MCP Package
```powershell
pip install mcp fastmcp
```

### Step 3: Cài đặt CLI Tool
```powershell
cd C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI\agent-harness
pip install -e .
```

### Step 4: Cài đặt Dependencies MCP Server
```powershell
cd ..\mcp_server
pip install -r requirements.txt
```

### Step 5: Copy Claude Config
```powershell
# Windows AppData path
$claudeConfigPath = "$env:APPDATA\Claude\claude_desktop_config.json"

# Nếu folder chưa tồn tại
if (-not (Test-Path (Split-Path $claudeConfigPath))) {
    New-Item -ItemType Directory -Force -Path (Split-Path $claudeConfigPath) | Out-Null
}

# Copy hoặc merge config
# (Tham khảo file CLAUDE_INTEGRATION.md cho format)
```

### Step 6: Restart Claude Desktop
- Đóng Claude Desktop hoàn toàn
- Mở lại

### Step 7: Test MCP Connection
```powershell
# Trong Claude Chat, hãy thử:
# "Login to smartmoney with email test@example.com and password test123"
# Hoặc: "Add 50000 as food expense"
```

---

## Manual Config for Claude Desktop

### File Path:
```
%APPDATA%\Claude\claude_desktop_config.json
```

### Content:
```json
{
  "mcpServers": {
    "smartmoney": {
      "command": "python",
      "args": [
        "C:\\Users\\ASUS\\Documents\\GitHub\\SMART-MONEY-CLI\\mcp_server\\server.py"
      ],
      "env": {
        "BASE_URL": "http://localhost:8080",
        "DEBUG": "false",
        "PYTHONPATH": "C:\\Users\\ASUS\\Documents\\GitHub\\SMART-MONEY-CLI\\agent-harness"
      }
    }
  }
}
```

---

## Troubleshooting

### Problem: "ModuleNotFoundError: No module named 'cli_anything_smartmoney'"

**Solution:**
```powershell
cd agent-harness
pip install -e .

# Hoặc add to PYTHONPATH
$env:PYTHONPATH += ";C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI\agent-harness"
```

### Problem: "mcp.server.fastmcp not found"

**Solution:**
```powershell
pip install mcp fastmcp
```

### Problem: "Base URL connection refused"

**Solution:**
- Kiểm tra API server running: `http://localhost:8080`
- Hoặc sửa `BASE_URL` trong `.env` hoặc config

### Problem: Claude không thấy MCP server

**Solution:**
1. Kiểm tra đường dẫn file path chính xác
2. Restart Claude Desktop (đóng hẳn, mở lại)
3. Kiểm tra logs: `C:\Users\ASUS\AppData\Roaming\Claude\logs\`

---

## Test Commands

Sau khi setup, hãy test các command này trong Claude:

```
1. Simple Login:
   "Login with email bang@gmail.com and password test123"
   
2. Add Transaction:
   "Add 50000 VND food expense for lunch"
   
3. List Transactions:
   "Show my transactions from page 0"
   
4. Transaction Analytics:
   "Show me analytics for 2024"
```

---

## Quick Checklist

- [ ] Python 3.8+ installed
- [ ] pip install mcp fastmcp
- [ ] pip install -e agent-harness
- [ ] .env file exists with BASE_URL
- [ ] claude_desktop_config.json updated with correct paths
- [ ] Claude Desktop restarted
- [ ] Test command works in Chat

---

## File Locations

```
C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI\
├── .env                                    # Config
├── .instructions.md                        # Claude auto-loads this
├── CLAUDE_INTEGRATION.md                   # Setup guide
├── agent-harness/
│   ├── cli_anything_smartmoney/
│   │   ├── cli.py
│   │   ├── api_client.py
│   │   ├── config.py
│   │   └── storage/
│   └── setup.py
├── mcp_server/
│   ├── server.py                           # MCP Server
│   ├── requirements.txt
│   └── claude_desktop_config.json          # Config to copy
└── skills/
    └── cli-anything-smartmoney/
        └── SKILL.md
```

---

## Environment Setup

```powershell
# 1. Activate venv
.venv\Scripts\Activate.ps1

# 2. Set Python path
$env:PYTHONPATH = "C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI\agent-harness"

# 3. Install dependencies
pip install -e agent-harness
pip install -r mcp_server/requirements.txt

# 4. Check installation
python -c "from cli_anything_smartmoney import cli; print('OK')"
```

---

## References

- MCP Docs: https://modelcontextprotocol.io/
- Claude Desktop: https://www.anthropic.com/claude/download
- FastMCP: https://github.com/jlouis/fastmcp
