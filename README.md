# SmartMoney CLI - Claude Integration

Tích hợp hoàn chỉnh SmartMoney CLI vào Claude Desktop và Codebase sử dụng MCP (Model Context Protocol).

## 🎯 Quick Start

### Option 1: Automatic Setup (Recommended)
```powershell
# Windows PowerShell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup_claude.ps1
```

### Option 2: Manual Setup
1. `pip install mcp fastmcp python-dotenv`
2. `cd agent-harness && pip install -e .`
3. Copy `mcp_server/claude_desktop_config.json` to `%APPDATA%\Claude\claude_desktop_config.json`
4. Restart Claude Desktop

## 📚 Documentation

| File | Purpose |
|------|---------|
| **CONFIG_SUMMARY.md** | Quick reference & checklist |
| **CLAUDE_INTEGRATION.md** | Complete integration guide (3 methods) |
| **SETUP_CLAUDE.md** | Detailed step-by-step instructions |
| **setup_claude.ps1** | Automated setup script |
| **SKILL.md** | Full command documentation |
| **.instructions.md** | Claude auto-loads this |

## 🚀 Usage

Once setup, chat with Claude:

```
You: Login to smartmoney with email@example.com
Claude: cli-anything-smartmoney login --email email@example.com --password ...

You: Add 50000 food expense
Claude: cli-anything-smartmoney transaction add --amount 50000 --category Food --type EXPENSE ...

You: Show my transactions this month
Claude: cli-anything-smartmoney transaction list --page 0 --size 10
```

## 📋 What's Included

✅ **MCP Server** - `mcp_server/server.py`
✅ **CLI Tool** - `agent-harness/cli_anything_smartmoney/`
✅ **Skills** - `skills/cli-anything-smartmoney/SKILL.md`
✅ **Config Files** - `.env`, `.instructions.md`, `claude_desktop_config.json`
✅ **Setup Script** - `setup_claude.ps1`
✅ **Documentation** - Multiple guides

## 🛠️ Requirements

- Python 3.8+
- Claude Desktop
- pip / pip3
- ~50MB disk space

## 🔧 Configuration

### Environment Variables (`.env`)
```env
BASE_URL=http://localhost:8080
DEBUG=false
```

### Claude Config (`%APPDATA%\Claude\claude_desktop_config.json`)
```json
{
  "mcpServers": {
    "smartmoney": {
      "command": "python",
      "args": ["C:\\...\\mcp_server\\server.py"],
      "env": {
        "BASE_URL": "http://localhost:8080",
        "PYTHONPATH": "C:\\...\\agent-harness"
      }
    }
  }
}
```

## 📖 Command Examples

### Authentication
```bash
cli-anything-smartmoney login --email user@example.com --password pass
cli-anything-smartmoney logout
```

### Transactions
```bash
cli-anything-smartmoney transaction add --amount 50000 --category Food --type EXPENSE --description lunch
cli-anything-smartmoney transaction list --page 0 --size 10
cli-anything-smartmoney transaction analytics --year 2024 --month 5
```

### Projects
```bash
cli-anything-smartmoney project create --name Vacation --target-amount 5000000 --deadline 2024-12-31
cli-anything-smartmoney project list
cli-anything-smartmoney project contribution add --project-id proj_123 --amount 500000
```

## 🐛 Troubleshooting

### Claude doesn't recognize commands?
1. Check if MCP server is running
2. Restart Claude Desktop
3. Check logs: `%APPDATA%\Claude\logs\`

### "Module not found" error?
1. Run: `pip install -e agent-harness`
2. Check PYTHONPATH in config

### API connection refused?
1. Make sure backend API is running on `http://localhost:8080`
2. Update `BASE_URL` in `.env`

For detailed help, see **SETUP_CLAUDE.md**

## 📁 File Structure

```
SMART-MONEY-CLI/
├── .env                           # Config
├── .instructions.md               # Auto-loaded by Claude
├── setup_claude.ps1               # Setup script
├── CONFIG_SUMMARY.md              # Quick reference
├── CLAUDE_INTEGRATION.md          # Full guide
├── SETUP_CLAUDE.md                # Detailed steps
│
├── agent-harness/
│   ├── cli_anything_smartmoney/
│   │   ├── cli.py                # Main CLI with 50+ commands
│   │   ├── api_client.py         # API client
│   │   ├── config.py
│   │   └── storage/
│   └── setup.py
│
├── mcp_server/
│   ├── server.py                 # MCP server (Claude integration)
│   ├── requirements.txt
│   └── claude_desktop_config.json # Config template
│
└── skills/
    └── cli-anything-smartmoney/
        └── SKILL.md              # Complete documentation
```

## 🎓 Learning Path

1. Start with: **CONFIG_SUMMARY.md** (5 min read)
2. Setup: **setup_claude.ps1** (auto) or **SETUP_CLAUDE.md** (manual)
3. Reference: **SKILL.md** (command docs)
4. Deep dive: **CLAUDE_INTEGRATION.md** (architecture)

## 🤝 Integration Methods

### 1. Claude Desktop (MCP Server) ⭐ Recommended
- Fastest setup
- Full integration
- Native support

### 2. Codebase/Copilot Chat (Skills)
- Use SKILL.md directly
- File-based integration

### 3. Chat Instructions (Auto)
- `.instructions.md` loaded automatically
- No setup needed

## ✅ Verification

```powershell
# Check CLI works
cli-anything-smartmoney --help

# Check MCP server
python mcp_server/server.py

# Check config
type %APPDATA%\Claude\claude_desktop_config.json
```

## 📞 Support

- 🐛 Issues? Check **SETUP_CLAUDE.md** troubleshooting
- 📚 Commands? See **SKILL.md**
- 🔧 Setup? Run **setup_claude.ps1**
- 💡 Ideas? See **CLAUDE_INTEGRATION.md**

## 🔗 Links

- [MCP Protocol](https://modelcontextprotocol.io/)
- [Claude Desktop](https://www.anthropic.com/claude/desktop)
- [SmartMoney Documentation](./SKILL.md)

---

**Status:** ✅ Ready for Integration

Last Updated: May 21, 2026
