# 📖 SMART-MONEY-CLI Setup Guide

Complete setup documentation for SMART-MONEY-CLI with Claude Desktop MCP integration.

---

## 📑 Table of Contents

1. [Project Overview](#project-overview)
2. [System Architecture](#system-architecture)
3. [Prerequisites](#prerequisites)
4. [Installation Methods](#installation-methods)
5. [Configuration](#configuration)
6. [Testing & Verification](#testing--verification)
7. [Troubleshooting](#troubleshooting)
8. [File Structure](#file-structure)
9. [Command Reference](#command-reference)

---

## 🎯 Project Overview

**SMART-MONEY-CLI** is a Python-based CLI tool that integrates with Claude Desktop via the Model Context Protocol (MCP). It provides financial management capabilities through natural language commands.

### Key Components:

| Component | Purpose | Location |
|-----------|---------|----------|
| **MCP Server** | Bridges Claude ↔ CLI Tool | `mcp_server/server.py` |
| **CLI Tool** | Command-line interface for SmartMoney API | `agent-harness/cli_anything_smartmoney/` |
| **Skills** | Claude integration commands | `skills/cli-anything-smartmoney/` |
| **Config** | Environment & Claude setup | `.env`, `claude_desktop_config.json` |

### What You Can Do:

```
✓ Login/Logout from SmartMoney API
✓ Add, list, and analyze transactions
✓ Manage projects
✓ View analytics and reports
✓ All via natural language in Claude Chat
```

---

## 🏗️ System Architecture

```
┌─────────────────────────────────┐
│      Claude Desktop Chat        │
│  "Add 50k food expense"        │
└──────────────┬──────────────────┘
               │
               │ MCP Protocol
               ▼
┌─────────────────────────────────┐
│  MCP Server (FastMCP)           │
│  - login()                      │
│  - add_transaction()            │
│  - list_transactions()          │
│  - analytics()                  │
└──────────────┬──────────────────┘
               │
               │ Import & Execute
               ▼
┌─────────────────────────────────┐
│  SmartMoney CLI Tool            │
│  - SmartMoneyAPI Client         │
│  - Command handlers             │
│  - Token storage                │
└──────────────┬──────────────────┘
               │
               │ HTTP REST API
               ▼
┌─────────────────────────────────┐
│  Backend Server                 │
│  http://localhost:8080          │
│  /api/v1/auth                   │
│  /api/v1/transactions           │
│  /api/v1/projects               │
└─────────────────────────────────┘
```

### Integration Flow:

```
User Input (Chat)
    ↓
Claude Understanding
    ↓
MCP Server Tool Selection
    ↓
FastMCP Tool Execution
    ↓
SmartMoneyAPI Call
    ↓
HTTP Request to Backend
    ↓
Response → Claude → User
```

---

## 📋 Prerequisites

### System Requirements

- **OS:** Windows (with PowerShell 5.0+)
- **Python:** 3.8 or higher
- **Disk Space:** ~200MB (including dependencies)
- **RAM:** 512MB minimum
- **Internet:** Required for API calls

### Software Requirements

- ✅ Python installed and in PATH
- ✅ pip/pip3 package manager
- ✅ Claude Desktop (latest version)
- ✅ PowerShell 5.0+ (for setup script)
- ✅ Git (optional, for cloning)

### Verify Prerequisites:

```powershell
# Check Python
python --version          # Should be 3.8+
pip --version            # Should be 20.0+

# Check Claude Desktop
# Launch Claude Desktop manually to verify installation

# Check PowerShell
$PSVersionTable.PSVersion  # Should be 5.0+
```

---

## 🚀 Installation Methods

### Method 1: Automatic Setup (Recommended) ⚡

Fastest way using the automated setup script.

```powershell
# Navigate to project directory
cd C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI

# Set execution policy for this session
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# Run setup script
.\setup_claude.ps1
```

**What the script does:**
1. ✓ Verifies Python installation
2. ✓ Installs MCP packages (`mcp`, `fastmcp`, `python-dotenv`)
3. ✓ Installs CLI tool in editable mode
4. ✓ Installs MCP server dependencies
5. ✓ Configures Claude Desktop config file
6. ✓ Verifies all installations
7. ✓ Provides next steps

**Expected Output:**
```
[1/6] Checking Python installation...
✓ Python found: Python 3.x.x

[2/6] Installing MCP packages...
✓ MCP packages installed

[3/6] Installing SmartMoney CLI tool...
✓ CLI tool installed

[4/6] Installing MCP server dependencies...
✓ MCP server dependencies installed

[5/6] Setting up Claude configuration...
✓ Claude config copied

[6/6] Verifying installation...
✓ CLI Tool
✓ MCP Package
✓ FastMCP Package
✓ Claude Config
✓ .instructions.md
✓ .env file

✓ Setup completed successfully!
```

---

### Method 2: Manual Setup (Step-by-Step) 📝

For detailed control or troubleshooting.

#### Step 1: Activate Virtual Environment (Optional but Recommended)

```powershell
# Create virtual environment
python -m venv .venv

# Activate it
.\.venv\Scripts\Activate.ps1
```

#### Step 2: Install Core MCP Packages

```powershell
pip install mcp fastmcp python-dotenv
```

**Expected Output:**
```
Successfully installed mcp-x.x.x fastmcp-x.x.x python-dotenv-x.x.x
```

#### Step 3: Install SmartMoney CLI Tool

```powershell
# Navigate to agent-harness
cd agent-harness

# Install in editable mode (development)
pip install -e .

# Or install normally
pip install .
```

**Expected Output:**
```
Running setup.py develop for cli_anything_smartmoney
Successfully installed cli-anything-smartmoney
```

#### Step 4: Install MCP Server Dependencies

```powershell
# Navigate to mcp_server
cd ..\mcp_server

# Install requirements
pip install -r requirements.txt
```

**Requirements being installed:**
- `mcp>=0.1.0` - Core MCP protocol
- `fastmcp>=0.1.0` - FastMCP framework
- `click>=8.0.0` - CLI framework
- `requests>=2.28.0` - HTTP client
- `python-dotenv>=0.19.0` - Environment variables

#### Step 5: Copy Claude Configuration

```powershell
# Define paths
$claudeConfigPath = "$env:APPDATA\Claude\claude_desktop_config.json"
$claudeConfigDir = Split-Path $claudeConfigPath
$smartmoneyConfigPath = ".\mcp_server\claude_desktop_config.json"

# Create Claude config directory if needed
if (-not (Test-Path $claudeConfigDir)) {
    New-Item -ItemType Directory -Force -Path $claudeConfigDir | Out-Null
}

# Copy configuration
Copy-Item $smartmoneyConfigPath $claudeConfigPath -Force
Write-Host "✓ Configuration copied to: $claudeConfigPath"
```

#### Step 6: Verify Installation

```powershell
# Test CLI tool import
python -c "from cli_anything_smartmoney import cli; print('✓ CLI tool ready')"

# Test MCP import
python -c "import mcp; print('✓ MCP ready')"

# Test FastMCP import
python -c "from mcp.server.fastmcp import FastMCP; print('✓ FastMCP ready')"

# Verify config exists
Test-Path "$env:APPDATA\Claude\claude_desktop_config.json"
```

#### Step 7: Restart Claude Desktop

```powershell
# Close Claude Desktop completely
# Then reopen it

# Or use Windows task manager to force close
Get-Process claude -ErrorAction SilentlyContinue | Stop-Process -Force
```

---

## ⚙️ Configuration

### 1. Environment Variables (`.env`)

Create or update `.env` in project root:

```env
# API Server Configuration
BASE_URL=http://localhost:8080

# Debug Mode
DEBUG=false

# Token Storage
TOKEN_STORAGE_PATH=.tokens

# Optional: Custom User Agent
USER_AGENT=SmartMoney-CLI/1.0
```

**Environment Variables Reference:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `BASE_URL` | `http://localhost:8080` | Backend API server address |
| `DEBUG` | `false` | Enable debug logging |
| `TOKEN_STORAGE_PATH` | `.tokens` | Where to store auth tokens |
| `PYTHONPATH` | - | Set to agent-harness folder |

### 2. Claude Desktop Configuration

Located at: `%APPDATA%\Claude\claude_desktop_config.json`

**Full Configuration:**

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
        "PYTHONPATH": "C:\\Users\\ASUS\\Documents\\GitHub\\SMART-MONEY-CLI\\agent-harness",
        "TOKEN_STORAGE_PATH": "C:\\Users\\ASUS\\Documents\\GitHub\\SMART-MONEY-CLI\\.tokens"
      }
    }
  }
}
```

**Configuration Fields:**

| Field | Value | Note |
|-------|-------|------|
| `command` | `python` | Python interpreter |
| `args[0]` | Full path to `server.py` | Must be absolute path |
| `env.BASE_URL` | API server URL | Update if API is different |
| `env.PYTHONPATH` | Path to `agent-harness` | Must be absolute path |
| `env.DEBUG` | `true` or `false` | Enable for troubleshooting |

### 3. Python Path Configuration

Set PYTHONPATH for proper imports:

```powershell
# Temporary (current session only)
$env:PYTHONPATH = "C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI\agent-harness"

# Permanent (add to system environment variables)
[Environment]::SetEnvironmentVariable(
    "PYTHONPATH",
    "C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI\agent-harness",
    "User"
)
```

### 4. Token Storage Configuration

Tokens are stored in `.tokens` directory:

```
.tokens/
├── access_token
├── refresh_token
└── token_metadata.json
```

**Secure your tokens:**
```powershell
# Restrict permissions on token storage
icacls ".tokens" /grant:r "$env:USERNAME:(F)" /inheritance:r
```

---

## ✅ Testing & Verification

### Quick Verification Checklist

```powershell
# 1. Verify Python installation
python --version

# 2. Verify pip packages
pip list | Select-String "mcp|fastmcp|requests|click"

# 3. Verify CLI tool
python -c "from cli_anything_smartmoney.cli import main; print('CLI OK')"

# 4. Verify Claude config
Test-Path "$env:APPDATA\Claude\claude_desktop_config.json"

# 5. Verify .env file
Test-Path ".env"

# 6. Verify directory structure
Get-ChildItem -Path "agent-harness\cli_anything_smartmoney" | Select-Object Name
Get-ChildItem -Path "mcp_server" | Select-Object Name
```

### Manual Testing in Claude Desktop

After setup, restart Claude and test these commands:

**Test 1: Check MCP Connection**
```
In Claude Chat, type:
"Hello, can you help me with SmartMoney?"

Expected: Claude should acknowledge and be ready to help
```

**Test 2: Test Login Command**
```
"Login to smartmoney with email test@example.com and password test123"

Expected: Attempts login, shows success or error
```

**Test 3: Test Transaction Command**
```
"Add a 50000 VND food expense for lunch today"

Expected: Creates transaction or shows available options
```

**Test 4: Test List Command**
```
"Show my transactions from page 0"

Expected: Lists recent transactions or shows no transactions message
```

### Programmatic Testing

```powershell
# Test API connection
python -c "
import requests
try:
    response = requests.get('http://localhost:8080/api/v1/health')
    print(f'API Status: {response.status_code}')
except:
    print('API not accessible')
"

# Test CLI module
python -c "
from cli_anything_smartmoney.api_client import SmartMoneyAPI
client = SmartMoneyAPI(base_url='http://localhost:8080')
print('API Client initialized successfully')
"
```

---

## 🔧 Troubleshooting

### Problem 1: Python Not Found

**Error:**
```
'python' is not recognized as an internal or external command
```

**Solution:**

```powershell
# 1. Verify Python is installed
Get-Command python

# 2. Add Python to PATH (if not already)
[Environment]::SetEnvironmentVariable(
    "PATH",
    "$env:PATH;C:\Python311;C:\Python311\Scripts",
    "User"
)

# 3. Restart PowerShell and verify
python --version
```

---

### Problem 2: Module Not Found: cli_anything_smartmoney

**Error:**
```
ModuleNotFoundError: No module named 'cli_anything_smartmoney'
```

**Solution:**

```powershell
# 1. Navigate to agent-harness
cd agent-harness

# 2. Reinstall CLI tool
pip uninstall cli-anything-smartmoney -y
pip install -e .

# 3. Verify installation
pip show cli-anything-smartmoney

# 4. Test import
python -c "from cli_anything_smartmoney import cli; print('OK')"

# 5. If still failing, set PYTHONPATH explicitly
$env:PYTHONPATH = "C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI\agent-harness"
```

---

### Problem 3: mcp.server.fastmcp Not Found

**Error:**
```
ModuleNotFoundError: No module named 'mcp.server.fastmcp'
```

**Solution:**

```powershell
# 1. Reinstall MCP packages
pip uninstall mcp fastmcp -y
pip install mcp fastmcp

# 2. Verify installation
pip show mcp fastmcp

# 3. Test import
python -c "from mcp.server.fastmcp import FastMCP; print('OK')"

# 4. Check pip cache
pip cache purge

# 5. Try installing specific version
pip install mcp==0.1.0 fastmcp==0.1.0
```

---

### Problem 4: Claude Cannot Connect to MCP Server

**Error:**
```
MCP Server Connection Failed
or
MCP Server not responding
```

**Solution:**

```powershell
# 1. Verify Claude config exists
Test-Path "$env:APPDATA\Claude\claude_desktop_config.json"

# 2. Check config content
Get-Content "$env:APPDATA\Claude\claude_desktop_config.json" | ConvertFrom-Json

# 3. Verify paths are correct (full absolute paths)
# Check that python path and server.py path exist

# 4. Verify server.py is executable
Test-Path ".\mcp_server\server.py"

# 5. Restart Claude Desktop completely
#    - Close all Claude windows
#    - Close from system tray if present
#    - Wait 5 seconds
#    - Reopen Claude Desktop

# 6. Check Claude logs
Get-ChildItem "$env:APPDATA\Claude\logs\" | Sort-Object LastWriteTime -Descending | Select-Object -First 5
```

---

### Problem 5: Base URL Connection Refused

**Error:**
```
Connection refused: http://localhost:8080
or
Failed to connect to API server
```

**Solution:**

```powershell
# 1. Verify backend API is running
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8080/health" -ErrorAction Stop
    Write-Host "API is running: $($response.StatusCode)"
} catch {
    Write-Host "API is not accessible"
}

# 2. Check if port 8080 is in use
Get-NetTCPConnection -LocalPort 8080 -ErrorAction SilentlyContinue

# 3. Update BASE_URL if API is on different port
# Edit .env and claude_desktop_config.json
# Change BASE_URL to correct address (e.g., http://localhost:3000)

# 4. If API is on different machine
# Update BASE_URL to: http://<ip-address>:8080
```

---

### Problem 6: .env File Issues

**Error:**
```
FileNotFoundError: .env file not found
```

**Solution:**

```powershell
# 1. Create .env file in project root
@'
BASE_URL=http://localhost:8080
DEBUG=false
TOKEN_STORAGE_PATH=.tokens
'@ | Set-Content ".env"

# 2. Verify .env was created
Test-Path ".env"
Get-Content ".env"

# 3. Reload environment
# Restart PowerShell or Python process

# 4. Check python-dotenv is installed
pip show python-dotenv
```

---

### Problem 7: Permission Denied on setup_claude.ps1

**Error:**
```
File cannot be loaded because running scripts is disabled on this system
```

**Solution:**

```powershell
# 1. Set execution policy for current process only
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# 2. Then run setup script
.\setup_claude.ps1

# Or use full command in one line
powershell -ExecutionPolicy Bypass -File setup_claude.ps1
```

---

### Problem 8: Claude Desktop Shows No Tools

**Symptoms:**
- Claude Chat doesn't recognize SmartMoney commands
- No suggestions for transactions or login
- MCP server tools not available

**Solution:**

```powershell
# 1. Clear Claude cache
Remove-Item "$env:APPDATA\Claude\cache" -Recurse -Force -ErrorAction SilentlyContinue

# 2. Verify config has correct paths
$config = Get-Content "$env:APPDATA\Claude\claude_desktop_config.json" | ConvertFrom-Json
$config.mcpServers.smartmoney.args[0]  # Should show full path to server.py

# 3. Test if paths exist
Test-Path "C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI\mcp_server\server.py"
Test-Path "C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI\agent-harness"

# 4. Close Claude completely (check Task Manager)
# 5. Reopen Claude Desktop
# 6. Test command again
```

---

### Problem 9: API Returns 401 Unauthorized

**Error:**
```
401 Unauthorized
or
Authentication failed
```

**Solution:**

```powershell
# 1. Clear stored tokens
Remove-Item ".tokens" -Recurse -Force -ErrorAction SilentlyContinue

# 2. Login again with correct credentials
# In Claude Chat: "Login with email user@example.com and password mypassword"

# 3. Verify token storage directory
New-Item -ItemType Directory -Path ".tokens" -Force | Out-Null

# 4. Check token file exists after login
Get-ChildItem ".tokens" -Force

# 5. If tokens still invalid, check backend API
# Verify API is accepting credentials
```

---

### Problem 10: Slow Performance or Timeouts

**Symptoms:**
- Commands take a long time to execute
- Claude times out waiting for response
- Requests hang indefinitely

**Solution:**

```powershell
# 1. Check API server performance
# Time a simple health check
Measure-Command {
    Invoke-WebRequest -Uri "http://localhost:8080/health" -ErrorAction SilentlyContinue
}

# 2. Check network connectivity
Test-NetConnection -ComputerName localhost -Port 8080

# 3. Monitor system resources
# Check if CPU, Memory, or Disk is at capacity
Get-Process python | Select-Object ProcessName, Handles, WorkingSet

# 4. Restart API server if needed
# Check backend server status and restart if necessary

# 5. Check for network issues
# Test ping to API server
ping localhost

# 6. Enable DEBUG mode for logging
# Edit .env: DEBUG=true
# Check logs for bottlenecks
```

---

## 📁 File Structure

### Complete Directory Layout

```
C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI\
│
├── 📄 README.md                          # Project overview
├── 📄 SETUP_CLAUDE.md                    # Original setup guide
├── 📄 SETUP_CODE.md                      # This file - comprehensive guide
├── 📄 ARCHITECTURE.md                    # System architecture
├── 📄 CLAUDE_INTEGRATION.md              # Integration details
├── 📄 CONFIG_SUMMARY.md                  # Quick reference
├── 📄 QUICK_REF.md                       # Quick commands
├── 📄 .env                               # Environment variables
├── 📄 .instructions.md                   # Claude auto-loads this
├── 📄 .gitignore                         # Git ignore rules
│
├── 🔧 setup_claude.ps1                   # Automated setup script
│
├── 📁 agent-harness/                     # CLI Tool Package
│   ├── setup.py                          # Package setup
│   ├── 📁 cli_anything_smartmoney/       # Main package
│   │   ├── __init__.py                   # Package init
│   │   ├── cli.py                        # CLI entry point
│   │   ├── api_client.py                 # API client wrapper
│   │   ├── config.py                     # Configuration loader
│   │   └── 📁 storage/                   # Token storage
│   │       ├── __init__.py
│   │       └── token_storage.py          # Token persistence
│   └── 📁 cli_anything_smartmoney.egg-info/  # Package metadata
│
├── 📁 mcp_server/                        # MCP Server
│   ├── server.py                         # Main MCP server
│   ├── requirements.txt                  # Server dependencies
│   └── claude_desktop_config.json        # Claude config template
│
├── 📁 skills/                            # Claude Skills
│   └── 📁 cli-anything-smartmoney/
│       ├── SKILL.md                      # Skill documentation
│       ├── config.json                   # Skill config
│       ├── cli-anything-smartmoney.cmd   # Windows batch
│       └── 📁 bin/
│           └── 📁 cli-anything-smartmoney/
│               └── cli-anything-smartmoney.ps1  # PowerShell script
│
├── 📁 .tokens/                           # Token storage (auto-created)
│   ├── access_token
│   ├── refresh_token
│   └── token_metadata.json
│
└── 📁 .venv/                             # Virtual environment (optional)
    ├── Scripts/
    ├── Lib/
    └── pyvenv.cfg
```

### Key Files Explained

| File | Purpose | Content |
|------|---------|---------|
| `setup_claude.ps1` | Automated setup | PowerShell script that runs all steps |
| `.env` | Environment config | API URL, debug flag, token storage path |
| `claude_desktop_config.json` | Claude config | MCP server command and environment |
| `mcp_server/server.py` | MCP server | FastMCP tools exposed to Claude |
| `agent-harness/cli_anything_smartmoney/cli.py` | CLI entry point | Click commands |
| `agent-harness/cli_anything_smartmoney/api_client.py` | API wrapper | Requests to backend API |
| `.instructions.md` | Claude instructions | Tells Claude how to use CLI |
| `SKILL.md` | Skill definition | Alternative way to integrate with Claude |

---

## 📚 Command Reference

### CLI Commands Structure

All commands follow this pattern:

```
cli-anything-smartmoney <module> <action> [options]
```

### Authentication Commands

```bash
# Login
cli-anything-smartmoney auth login --email user@example.com --password pass123

# Logout
cli-anything-smartmoney auth logout

# Check login status
cli-anything-smartmoney auth status
```

### Transaction Commands

```bash
# Add transaction
cli-anything-smartmoney transaction add \
  --amount 50000 \
  --category Food \
  --type EXPENSE \
  --description "Lunch today"

# List transactions
cli-anything-smartmoney transaction list --page 0 --size 10

# Get transaction details
cli-anything-smartmoney transaction get --id transaction-id

# Delete transaction
cli-anything-smartmoney transaction delete --id transaction-id

# Transaction analytics
cli-anything-smartmoney transaction analytics --year 2024 --month 5
```

### Project Commands

```bash
# List projects
cli-anything-smartmoney project list

# Get project details
cli-anything-smartmoney project get --id project-id

# Create project
cli-anything-smartmoney project create --name "My Project"

# Update project
cli-anything-smartmoney project update --id project-id --name "New Name"
```

### Natural Language Examples (Claude Chat)

Claude understands and converts natural language to CLI commands:

```
📌 "Login with email test@example.com and password pass123"
   → cli-anything-smartmoney auth login --email test@example.com --password pass123

📌 "Add 50000 food expense for lunch"
   → cli-anything-smartmoney transaction add --amount 50000 --category Food --type EXPENSE --description lunch

📌 "Show transactions from page 0"
   → cli-anything-smartmoney transaction list --page 0 --size 10

📌 "What's my spending in May 2024?"
   → cli-anything-smartmoney transaction analytics --year 2024 --month 5

📌 "List all my projects"
   → cli-anything-smartmoney project list
```

---

## 🔍 Verification Checklist

After setup, verify everything is working:

- [ ] Python 3.8+ installed
- [ ] `pip install mcp fastmcp python-dotenv` successful
- [ ] `pip install -e agent-harness` successful
- [ ] `pip install -r mcp_server/requirements.txt` successful
- [ ] `.env` file exists with BASE_URL
- [ ] `claude_desktop_config.json` copied to `%APPDATA%\Claude\`
- [ ] Paths in config are absolute and correct
- [ ] Claude Desktop restarted
- [ ] Test command "Login with email test@example.com" works
- [ ] Token storage directory created (`.tokens/`)
- [ ] No error messages in Claude logs

---

## 🚨 Quick Recovery

If something goes wrong:

```powershell
# 1. Clear everything and start fresh
pip uninstall mcp fastmcp cli-anything-smartmoney -y
Remove-Item ".tokens" -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item ".env" -Force -ErrorAction SilentlyContinue

# 2. Run setup again
.\setup_claude.ps1

# 3. Restart Claude
# Close all Claude windows and reopen
```

---

## 📞 Getting Help

### Diagnostic Information to Collect

When reporting issues, gather:

```powershell
# 1. Python version
python --version

# 2. Installed packages
pip list | Select-String "mcp|fastmcp|cli"

# 3. Claude config path
$env:APPDATA\Claude\claude_desktop_config.json

# 4. Project structure
Get-ChildItem -Recurse -Depth 2 | Select-Object FullName

# 5. Recent Claude logs
Get-Content "$env:APPDATA\Claude\logs\*" | Select-Object -Last 50

# 6. Environment variables
Get-ChildItem env: | Where-Object { $_.Name -like "*PYTHON*" -or $_.Name -like "*PATH*" }
```

---

## 📖 Additional Resources

- **MCP Documentation:** https://modelcontextprotocol.io/
- **Claude Desktop:** https://www.anthropic.com/claude/download
- **FastMCP GitHub:** https://github.com/jlouis/fastmcp
- **Click (CLI Framework):** https://click.palletsprojects.com/
- **Requests Library:** https://requests.readthedocs.io/

---

## ✨ Next Steps

After successful setup:

1. **Explore Commands:** Try various transactions and project commands in Claude Chat
2. **Read QUICK_REF.md:** Quick reference for common commands
3. **Check SKILL.md:** Detailed skill documentation
4. **Read ARCHITECTURE.md:** Understand the system design
5. **Review .instructions.md:** See exactly what Claude knows about the CLI

---

**Last Updated:** May 2026
**Status:** ✅ Complete and Tested
**Compatibility:** Windows, Python 3.8+, Claude Desktop

