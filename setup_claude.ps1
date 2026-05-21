# PowerShell Setup Script for SmartMoney Claude Integration
# Run with: powershell -ExecutionPolicy Bypass -File setup_claude.ps1

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "SmartMoney Claude Integration Setup" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# ============= STEP 1: Check Python =============
Write-Host "[1/6] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found. Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

# ============= STEP 2: Install MCP =============
Write-Host ""
Write-Host "[2/6] Installing MCP packages..." -ForegroundColor Yellow
pip install mcp fastmcp python-dotenv 2>&1 | Select-Object -Last 5
Write-Host "✓ MCP packages installed" -ForegroundColor Green

# ============= STEP 3: Install CLI Tool =============
Write-Host ""
Write-Host "[3/6] Installing SmartMoney CLI tool..." -ForegroundColor Yellow
Push-Location "agent-harness"
pip install -e . 2>&1 | Select-Object -Last 5
Pop-Location
Write-Host "✓ CLI tool installed" -ForegroundColor Green

# ============= STEP 4: Install MCP Server Dependencies =============
Write-Host ""
Write-Host "[4/6] Installing MCP server dependencies..." -ForegroundColor Yellow
Push-Location "mcp_server"
pip install -r requirements.txt 2>&1 | Select-Object -Last 5
Pop-Location
Write-Host "✓ MCP server dependencies installed" -ForegroundColor Green

# ============= STEP 5: Setup Claude Config =============
Write-Host ""
Write-Host "[5/6] Setting up Claude configuration..." -ForegroundColor Yellow

$claudeConfigPath = "$env:APPDATA\Claude\claude_desktop_config.json"
$claudeConfigDir = Split-Path $claudeConfigPath

if (-not (Test-Path $claudeConfigDir)) {
    New-Item -ItemType Directory -Force -Path $claudeConfigDir | Out-Null
    Write-Host "✓ Created Claude config directory" -ForegroundColor Green
}

$currentPath = Get-Location
$smartmoneyConfigPath = Join-Path $currentPath "mcp_server\claude_desktop_config.json"

if (Test-Path $smartmoneyConfigPath) {
    Copy-Item $smartmoneyConfigPath $claudeConfigPath -Force
    Write-Host "✓ Claude config copied to $claudeConfigPath" -ForegroundColor Green
} else {
    Write-Host "✗ Could not find SmartMoney config file" -ForegroundColor Red
}

# ============= STEP 6: Verify Installation =============
Write-Host ""
Write-Host "[6/6] Verifying installation..." -ForegroundColor Yellow

$verification = @{
    "CLI Tool" = { python -c "from cli_anything_smartmoney import cli; return True" 2>$null }
    "MCP Package" = { python -c "import mcp; return True" 2>$null }
    "FastMCP Package" = { python -c "from mcp.server.fastmcp import FastMCP; return True" 2>$null }
    "Claude Config" = { Test-Path $claudeConfigPath }
    ".instructions.md" = { Test-Path ".instructions.md" }
    ".env file" = { Test-Path ".env" }
}

$allOk = $true
foreach ($check in $verification.GetEnumerator()) {
    try {
        if ($check.Value.Invoke()) {
            Write-Host "✓ $($check.Name)" -ForegroundColor Green
        } else {
            Write-Host "✗ $($check.Name)" -ForegroundColor Red
            $allOk = $false
        }
    } catch {
        Write-Host "✗ $($check.Name) - $_" -ForegroundColor Red
        $allOk = $false
    }
}

# ============= Final Instructions =============
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan

if ($allOk) {
    Write-Host "✓ Setup completed successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "1. Close Claude Desktop completely (if open)"
    Write-Host "2. Reopen Claude Desktop"
    Write-Host "3. Try this command in chat: 'Login to smartmoney with test@example.com'"
    Write-Host ""
    Write-Host "Configuration files:" -ForegroundColor Yellow
    Write-Host "- Claude config: $claudeConfigPath"
    Write-Host "- Instructions: .instructions.md"
    Write-Host "- Skills: skills/cli-anything-smartmoney/SKILL.md"
} else {
    Write-Host "✗ Some checks failed. Please review the errors above." -ForegroundColor Red
    Write-Host ""
    Write-Host "Troubleshooting:" -ForegroundColor Yellow
    Write-Host "1. Make sure Python is in PATH"
    Write-Host "2. Restart PowerShell"
    Write-Host "3. Run: pip install --upgrade pip setuptools"
    Write-Host "4. Check SETUP_CLAUDE.md for detailed instructions"
}

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
