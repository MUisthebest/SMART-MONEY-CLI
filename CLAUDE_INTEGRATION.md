# Tích Hợp SmartMoney Skill Vào Claude

## 1. Claude Desktop (Cách Dễ Nhất)

### Setup MCP Server

Skill đã có MCP server ready. Chỉ cần config file `claude_desktop_config.json`:

**Đường dẫn:**
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`  
- **Linux:** `~/.config/Claude/claude_desktop_config.json`

**Nội dung cần thêm:**

```json
{
  "mcpServers": {
    "smartmoney": {
      "command": "python",
      "args": [
        "C:\\Users\\ASUS\\Documents\\GitHub\\SMART-MONEY-CLI\\mcp_server\\server.py"
      ],
      "env": {
        "BASE_URL": "http://localhost:8080"
      }
    }
  }
}
```

### Chạy MCP Server

```bash
# Cài dependencies
cd mcp_server
pip install -r requirements.txt

# Khởi động server (Claude sẽ tự gọi)
python server.py
```

---

## 2. Codebase/VS Code Copilot Chat (Sử Dụng Skills)

### Cách A: Sử Dụng Skill File

Skill file (`SKILL.md`) đã được setup đúng format. Đặt nó vào thư mục mặc định:

**Thư mục Skills:**
```
~/.vscode/extensions/github.copilot-chat-*/assets/skills/
```

hoặc trong workspace:
```
.vscode/skills/cli-anything-smartmoney/SKILL.md
```

### Cách B: Dùng Instructions File (.instructions.md)

Tạo `.instructions.md` ở gốc workspace để Claude tự động biết cách dùng CLI:

```bash
# Tạo file
echo "# SmartMoney CLI Integration

Use cli-anything-smartmoney command to:
- Manage finances
- Track transactions
- Create projects
- View analytics

Always authenticate first with: cli-anything-smartmoney login

Base URL: http://localhost:8080
" > .instructions.md
```

---

## 3. Copilot Chat dengan Custom Instructions

### Option A: Workspace Settings (.vscode/settings.json)

```json
{
  "copilot.chat.contextSettings": {
    "includeInlineChat": true,
    "includeExplorer": true,
    "includeEditors": true
  },
  "[markdown]": {
    "files.exclude": {
      "**/SKILL.md": false
    }
  }
}
```

### Option B: Agent Customization (.vscode/.agent.md)

```markdown
---
applyTo:
  - codepath: "skills/cli-anything-smartmoney/**"
    includes: "*.md"
---

# SmartMoney Agent

## Purpose
Assist with SmartMoney CLI commands for finance management.

## Tools
- CLI command executor
- Transaction management
- Project tracking
- Analytics

## Instructions
1. Always verify authentication before running commands
2. Use appropriate command formats from SKILL.md
3. Provide examples when needed
```

---

## Complete Setup Guide

### Step 1: Cài Đặt CLI Tool

```bash
cd agent-harness
pip install -e .
```

### Step 2: Cài Đặt MCP Dependencies

```bash
cd mcp_server
pip install mcp
```

### Step 3: Config Claude Desktop

Sửa file config của Claude:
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
        "DEBUG": "false"
      }
    }
  }
}
```

### Step 4: Restart Claude Desktop

- Đóng Claude Desktop hoàn toàn
- Mở lại - MCP Server sẽ tự động kết nối

### Step 5: Test trong Chat

```
Tôi muốn login vào SmartMoney
email: user@example.com
password: mypassword
```

Claude sẽ tự động gọi: `cli-anything-smartmoney login --email user@example.com --password mypassword`

---

## File Structure Hiện Tại

```
SMART-MONEY-CLI/
├── .env                              # Config base_url
├── .instructions.md                  # (tạo) Hướng dẫn cho Claude
├── agent-harness/
│   ├── cli_anything_smartmoney/
│   │   ├── cli.py                   # CLI commands (đã update)
│   │   ├── api_client.py
│   │   └── config.py
│   └── setup.py
├── mcp_server/
│   ├── server.py                    # MCP server (tích hợp Claude)
│   ├── requirements.txt
│   └── claude_desktop_config.json   # Config file
└── skills/
    └── cli-anything-smartmoney/
        └── SKILL.md                 # Skill documentation (đã update)
```

---

## Các Environment Variables Cần

```env
# .env file
BASE_URL=http://localhost:8080
DEBUG=false

# Hoặc trong claude_desktop_config.json
"env": {
  "BASE_URL": "http://localhost:8080",
  "DEBUG": "false"
}
```

---

## Troubleshooting

### Claude không nhận MCP Server?
1. Kiểm tra đường dẫn trong config đúng chưa
2. Restart Claude Desktop
3. Kiểm tra Python installed đúng

### CLI commands không chạy?
1. Kiểm tra `.env` file có `BASE_URL` không
2. Kiểm tra API server running (`http://localhost:8080`)
3. Kiểm tra token được lưu đúng

### Import error?
```bash
cd agent-harness
pip install -e .
```

---

## Quick Integration Checklist

- [ ] Sửa đường dẫn trong `claude_desktop_config.json`
- [ ] Cài `mcp` package: `pip install mcp`
- [ ] Cài CLI tool: `pip install -e agent-harness`
- [ ] Config `.env` với `BASE_URL`
- [ ] Restart Claude Desktop
- [ ] Test command trong chat: `login --email test@test.com`

---

## Ví Dụ Chat Commands

```
Claude: Tôi sẽ giúp bạn thêm giao dịch
>>> cli-anything-smartmoney transaction add --amount 50000 --category "Food" --type EXPENSE --description "lunch"

Claude: Tôi sẽ tạo project mới
>>> cli-anything-smartmoney project create --name "Vacation" --target-amount 5000000 --deadline "2024-12-31"

Claude: Xem analytics năm 2024
>>> cli-anything-smartmoney transaction analytics --year 2024
```
