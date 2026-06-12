# 🎯 Tích Hợp SmartMoney Skill Vào Claude - TÓM TẮT

## 📌 3 Cách Tích Hợp

### 1️⃣ **Claude Desktop (Recommended)**
Sử dụng MCP Server - cách tốt nhất cho Claude Desktop.

**Bước:**
1. Copy `claude_desktop_config.json` vào folder Claude config
2. Restart Claude
3. Chat: "Login to smartmoney"

**Config Path:** `%APPDATA%\Claude\claude_desktop_config.json`

---

### 2️⃣ **Codebase/Copilot Chat (Via Skills)**
Sử dụng SKILL.md file trực tiếp.

**Bước:**
1. Đưa SKILL.md vào `.vscode/skills/`
2. Hoặc để ở `skills/cli-anything-smartmoney/SKILL.md`
3. Copilot tự động load

---

### 3️⃣ **Chat Instructions (Auto)**
Claude tự động đọc `.instructions.md`

**Bước:**
1. `.instructions.md` đã tạo sẵn
2. Claude tự động biết cách dùng CLI

---

## 🚀 Quick Start (5 Phút)

### Cài Đặt Nhanh

```powershell
# 1. Cài MCP + dependencies
pip install mcp fastmcp python-dotenv

# 2. Cài CLI tool
cd agent-harness
pip install -e .

# 3. Cài MCP server requirements
cd ..\mcp_server
pip install -r requirements.txt

# 4. Config Claude (Edit file này):
# %APPDATA%\Claude\claude_desktop_config.json
# (Copy nội dung từ mcp_server/claude_desktop_config.json)

# 5. Restart Claude Desktop
```

---

## 📁 Files Đã Chuẩn Bị

| File | Mục đích | Status |
|------|---------|--------|
| `.instructions.md` | Claude auto-load | ✅ Created |
| `SKILL.md` | Skill documentation | ✅ Updated |
| `mcp_server/server.py` | MCP Server | ✅ Fixed |
| `mcp_server/claude_desktop_config.json` | Claude config | ✅ Updated |
| `CLAUDE_INTEGRATION.md` | Setup guide | ✅ Created |
| `SETUP_CLAUDE.md` | Detailed steps | ✅ Created |
| `.env` | Config | ✅ Created earlier |

---

## 🎮 Usage Examples

### Trong Claude Chat:

**Example 1: Login**
```
User: Login to SmartMoney
Claude: cli-anything-smartmoney login --email user@example.com --password pass
```

**Example 2: Add Transaction**
```
User: Add 50k food expense
Claude: cli-anything-smartmoney transaction add --amount 50000 --category Food --type EXPENSE --description food
```

**Example 3: Create Project**
```
User: Create vacation project target 5 million deadline Dec 31
Claude: cli-anything-smartmoney project create --name Vacation --target-amount 5000000 --deadline 2024-12-31
```

---

## ✅ Verification

### Test MCP Server
```powershell
# Run this in terminal
cd mcp_server
python server.py
# Should see: "Listening on stdio"
```

### Test CLI
```powershell
# Test commands
cli-anything-smartmoney --help
cli-anything-smartmoney login --help
```

### Test in Claude
1. Open Claude Desktop
2. Type: "List my SmartMoney transactions"
3. Claude should execute CLI command

---

## 🔧 Environment Variables

**`.env` file (gốc workspace):**
```env
BASE_URL=http://localhost:8080
DEBUG=false
```

**Claude config env:**
```json
"env": {
  "BASE_URL": "http://localhost:8080",
  "DEBUG": "false",
  "PYTHONPATH": "C:\\Users\\ASUS\\Documents\\GitHub\\SMART-MONEY-CLI\\agent-harness"
}
```

---

## 🐛 Common Issues & Fixes

| Issue | Cause | Fix |
|-------|-------|-----|
| Module not found | PYTHONPATH not set | Add to config env |
| Claude can't find MCP | Wrong path | Check absolute path |
| "Connection refused" | API server down | Start backend on :8080 |
| Token not saving | Permission issue | Check storage folder |

---

## 📋 Checklist

### Setup Claude Desktop
- [ ] Edit `.env` with BASE_URL
- [ ] Copy `claude_desktop_config.json` to `%APPDATA%\Claude\`
- [ ] Restart Claude completely
- [ ] Test with simple command

### Setup MCP Server
- [ ] Install `mcp`, `fastmcp`
- [ ] Install CLI tool: `pip install -e agent-harness`
- [ ] Install MCP deps: `pip install -r mcp_server/requirements.txt`
- [ ] Test: `python mcp_server/server.py`

### Verify Integration
- [ ] `.instructions.md` exists
- [ ] `SKILL.md` has all commands
- [ ] `server.py` imports correctly
- [ ] Claude chat recognizes SmartMoney

---

## 🎓 Next Steps

1. **Complete Setup** → Follow SETUP_CLAUDE.md
2. **Test Commands** → Try examples in Claude chat
3. **Add More Tools** → Expand MCP server with more methods
4. **Deploy** → Share config with team

---

## 📚 Documentation Files

- **CLAUDE_INTEGRATION.md** - Complete integration guide (3 methods)
- **SETUP_CLAUDE.md** - Step-by-step setup with troubleshooting
- **.instructions.md** - Claude auto-loads for quick reference
- **SKILL.md** - Full command documentation
- **README** (coming) - Overview

---

## 💡 Pro Tips

1. **Token Management:** Tokens auto-save after login, no need to manage
2. **Base URL:** Change `BASE_URL` in `.env` to switch servers
3. **Debugging:** Set `DEBUG=true` in .env for verbose logs
4. **Batch Commands:** Claude can chain multiple CLI commands
5. **Context:** Claude remembers login session within same chat

---

## 🔗 Resources

- [MCP Specification](https://modelcontextprotocol.io/)
- [Claude Desktop Guide](https://www.anthropic.com/claude/desktop)
- [SmartMoney CLI Docs](./SKILL.md)
- [Integration Guide](./CLAUDE_INTEGRATION.md)
