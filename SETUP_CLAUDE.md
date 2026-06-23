# Setup Guide — SmartMoney MCP with Claude Desktop

Step-by-step instructions for connecting SmartMoney to Claude Desktop via MCP.

---

## Prerequisites

- Python 3.8 or higher
- pip (comes with Python)
- Claude Desktop (latest version)
- Backend API running at `http://localhost:8080`
- PowerShell 5.0+ (Windows)

Verify Python:
```powershell
python --version    # 3.8+
pip --version
```

---

## Step 1 — Install Python Packages

```powershell
pip install mcp fastmcp python-dotenv requests pytz
```

Verify:
```powershell
python -c "from mcp.server.fastmcp import FastMCP; print('FastMCP OK')"
```

---

## Step 2 — Install the CLI Package

```powershell
cd agent-harness
pip install -e .
cd ..
```

Verify:
```powershell
python -c "from cli_anything_smartmoney.api_client import SmartMoneyAPI; print('CLI package OK')"
```

---

## Step 3 — Install MCP Server Requirements

```powershell
pip install -r mcp_server/requirements.txt
```

---

## Step 4 — Create the `.env` File

Create `.env` in the project root if it does not exist:

```env
BASE_URL=http://localhost:8080
DEBUG=false
```

---

## Step 5 — Configure Claude Desktop

The config file tells Claude Desktop how to launch the MCP server.

**Config file path:**
```
%APPDATA%\Claude\claude_desktop_config.json
```

Copy the template and edit it:

```powershell
# Create the Claude config directory if needed
$claudeDir = "$env:APPDATA\Claude"
if (-not (Test-Path $claudeDir)) {
    New-Item -ItemType Directory -Force -Path $claudeDir | Out-Null
}

# Copy template
Copy-Item "mcp_server\claude_desktop_config.json" "$claudeDir\claude_desktop_config.json" -Force
```

Then open the copied file and replace the placeholder paths with absolute paths on your machine:

```json
{
  "mcpServers": {
    "smartmoney": {
      "command": "python",
      "args": [
        "C:\\Users\\YourName\\path\\to\\SMART-MONEY-CLI\\mcp_server\\server.py"
      ],
      "env": {
        "BASE_URL": "http://localhost:8080",
        "DEBUG": "false",
        "PYTHONPATH": "C:\\Users\\YourName\\path\\to\\SMART-MONEY-CLI\\agent-harness"
      }
    }
  }
}
```

To get the correct absolute path:
```powershell
(Get-Item "mcp_server\server.py").FullName
(Get-Item "agent-harness").FullName
```

---

## Step 6 — Restart Claude Desktop

Close Claude Desktop completely — including from the system tray — then reopen it.

Claude Desktop reads the config on startup and spawns the MCP server process automatically.

---

## Step 7 — Test the Connection

In Claude Desktop chat, type:
```
Login to SmartMoney
```

Expected result: Claude calls the `login` tool, which opens your browser for OAuth authentication.

If login succeeds, try:
```
Show my profile
Add a 50000 food expense for lunch
List my transactions
```

---

## Automated Setup Alternative

Instead of the steps above, run the automated setup script:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup_claude.ps1
```

The script installs dependencies, configures Claude Desktop, and verifies the installation.

---

## Troubleshooting

### Problem: Claude shows no SmartMoney tools

1. Verify the config file exists:
   ```powershell
   Test-Path "$env:APPDATA\Claude\claude_desktop_config.json"
   ```
2. Check that paths in the config are absolute and correct:
   ```powershell
   Get-Content "$env:APPDATA\Claude\claude_desktop_config.json"
   ```
3. Close Claude completely (Task Manager → end all Claude processes), then reopen.
4. Check Claude logs:
   ```powershell
   Get-ChildItem "$env:APPDATA\Claude\logs\" | Sort-Object LastWriteTime -Descending | Select-Object -First 3
   ```

---

### Problem: `ModuleNotFoundError: No module named 'cli_anything_smartmoney'`

```powershell
cd agent-harness
pip uninstall cli-anything-smartmoney -y
pip install -e .
python -c "from cli_anything_smartmoney.api_client import SmartMoneyAPI; print('OK')"
```

Also confirm `PYTHONPATH` in `claude_desktop_config.json` points to the `agent-harness` folder.

---

### Problem: `ModuleNotFoundError: No module named 'mcp'`

```powershell
pip uninstall mcp fastmcp -y
pip install mcp fastmcp
python -c "from mcp.server.fastmcp import FastMCP; print('OK')"
```

---

### Problem: `Cannot connect to SmartMoney backend`

1. Start the backend API server so it listens on `http://localhost:8080`.
2. Verify it is reachable:
   ```powershell
   Invoke-WebRequest -Uri "http://localhost:8080/api/v1/auth/me" -ErrorAction SilentlyContinue
   ```
3. If the API runs on a different port, update `BASE_URL` in `.env` and in `claude_desktop_config.json`.

---

### Problem: Login fails or times out

- The `login` tool opens a browser tab for OAuth. If no browser opens, check that a default browser is configured.
- If the browser opens but the page errors, verify the backend server is running and supports the device flow endpoint.
- Try again — the token request has a time limit.

---

### Problem: `401 Unauthorized`

The stored token has expired. Re-run:
```
In Claude: "Login to SmartMoney"
```

---

## Verification Checklist

- [ ] `python --version` shows 3.8+
- [ ] `pip install mcp fastmcp python-dotenv requests pytz` succeeded
- [ ] `pip install -e agent-harness` succeeded
- [ ] `.env` file exists with `BASE_URL`
- [ ] `claude_desktop_config.json` is at `%APPDATA%\Claude\`
- [ ] Paths inside the config are absolute and correct
- [ ] Claude Desktop has been fully restarted
- [ ] `login` tool opens browser successfully
- [ ] A simple command like `get_profile` returns data

---

## References

- MCP Documentation: https://modelcontextprotocol.io/
- Claude Desktop: https://www.anthropic.com/claude/download
