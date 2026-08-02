# smartmoney-agent.ps1
# Script tong hop: tu login neu can, chon kich ban, chay agent, hien report.
#
# Cach dung:
#   .\smartmoney-agent.ps1                              # Menu chon kich ban
#   .\smartmoney-agent.ps1 -Playbook adaptive-review    # Chay thang
#   .\smartmoney-agent.ps1 -Playbook smart-budget -Params @{month=9; year=2026}

param(
    [string]$Playbook = "",
    [hashtable]$Params = @{},
    [switch]$DryRun,
    [switch]$SkipLogin
)

Set-Location -Path $PSScriptRoot
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Host "  LOI: Khong tim thay $python" -ForegroundColor Red
    Write-Host "  Chay truoc: python -m venv .venv" -ForegroundColor Yellow
    exit 1
}

function Run-CLI {
    param([string[]]$CliArgs)
    & $python -m cli_anything_smartmoney.cli @CliArgs
}

# --- Buoc 1: Kiem tra JWT truc tiep tu file token ---

function Test-Token {
    $credsFile = Join-Path $env:USERPROFILE ".config\smartmoney\credentials.json"

    if (-not (Test-Path $credsFile)) {
        Write-Host "  Token: chua co file credentials." -ForegroundColor Yellow
        return $false
    }

    try {
        $creds = Get-Content $credsFile -Raw | ConvertFrom-Json
        $token = $creds.access_token
    } catch {
        Write-Host "  Token: file credentials hong." -ForegroundColor Yellow
        return $false
    }

    if (-not $token) {
        Write-Host "  Token: file credentials khong co access_token." -ForegroundColor Yellow
        return $false
    }

    try {
        $parts = $token.Split(".")
        $payload = $parts[1]
        switch ($payload.Length % 4) {
            2 { $payload += "==" }
            3 { $payload += "=" }
        }
        $decoded = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($payload))
        $jwt = $decoded | ConvertFrom-Json

        $exp = $jwt.exp
        $now = [int]([DateTimeOffset]::UtcNow.ToUnixTimeSeconds())

        if ($exp -le $now) {
            Write-Host "  Token: JWT da het han." -ForegroundColor Yellow
            return $false
        }

        $remaining = $exp - $now
        $minutes = [math]::Floor($remaining / 60)
        $email = if ($jwt.email) { $jwt.email } else { "user" }
        Write-Host "  Token: OK ($email, con $minutes phut)" -ForegroundColor Green
        return $true
    } catch {
        Write-Host "  Token: co file, khong doc duoc exp. Thu ket noi backend..." -ForegroundColor DarkGray
        return $true
    }
}

if (-not $SkipLogin) {
    Write-Host ""
    $hasToken = Test-Token

    if (-not $hasToken) {
        Write-Host "  Dang mo trinh duyet de dang nhap..." -ForegroundColor Cyan
        Write-Host ""
        Run-CLI @("login")
        Write-Host ""

        $hasToken = Test-Token
        if (-not $hasToken) {
            Write-Host ""
            Write-Host "  LOI: Van chua co token hop le sau khi login." -ForegroundColor Red
            Write-Host "  Kiem tra FRONTEND_URL trong .env va thu lai." -ForegroundColor Yellow
            exit 1
        }
    }
}

# --- Buoc 2: Chon kich ban ---

$playbooks = @(
    @{
        Name = "adaptive-review"
        Desc = "Agent tu quet tai chinh, trigger phan tich, doc goi y, tu accept, xac minh"
        DefaultParams = @{}
    },
    @{
        Name = "full-health-check"
        Desc = "Tong kiem tra suc khoe tai chinh: profile + income + weekly + analytics + insights + projects"
        DefaultParams = @{}
    },
    @{
        Name = "smart-budget"
        Desc = "Tu tinh va tao ngan sach thang moi tu income + lich su chi tieu"
        DefaultParams = @{ month="$((Get-Date).AddMonths(1).Month)"; year="$((Get-Date).AddMonths(1).Year)" }
    },
    @{
        Name = "project-lifecycle"
        Desc = "Tao project ca nhan, gop quy, xem lai thong tin du an"
        DefaultParams = @{ name="Quy Ca Nhan"; target="5000000"; deadline="2027-06-01"; amount="500000" }
    },
    @{
        Name = "monthly-review"
        Desc = "Soat thang: thu-chi, ngan sach, danh sach project"
        DefaultParams = @{ year="$((Get-Date).Year)"; month="$((Get-Date).Month)" }
    },
    @{
        Name = "log-expense"
        Desc = "Ghi mot khoan chi roi doc lai 5 giao dich gan nhat"
        DefaultParams = @{}
    }
)

if (-not $Playbook) {
    Write-Host ""
    Write-Host "=============================================" -ForegroundColor Cyan
    Write-Host "  SMARTMONEY AGENT - CHON KICH BAN"            -ForegroundColor Cyan
    Write-Host "=============================================" -ForegroundColor Cyan
    Write-Host ""

    for ($i = 0; $i -lt $playbooks.Count; $i++) {
        $p = $playbooks[$i]
        Write-Host "  [$($i+1)] $($p.Name)" -ForegroundColor Yellow -NoNewline
        Write-Host " - $($p.Desc)" -ForegroundColor Gray
    }
    Write-Host "  [0] Thoat" -ForegroundColor DarkGray
    Write-Host ""

    $choice = Read-Host "  Chon (1-$($playbooks.Count))"
    if ($choice -eq "0" -or -not $choice) { exit 0 }

    $idx = [int]$choice - 1
    if ($idx -lt 0 -or $idx -ge $playbooks.Count) {
        Write-Host "  Lua chon khong hop le." -ForegroundColor Red
        exit 1
    }

    $selected = $playbooks[$idx]
    $Playbook = $selected.Name

    if ($Params.Count -eq 0 -and $selected.DefaultParams.Count -gt 0) {
        Write-Host ""
        Write-Host "  Tham so mac dinh:" -ForegroundColor DarkGray
        foreach ($k in $selected.DefaultParams.Keys) {
            Write-Host "    $k = $($selected.DefaultParams[$k])" -ForegroundColor DarkGray
        }
        $useDefault = Read-Host "  Dung mac dinh? (Y/n)"
        if ($useDefault -ne "n" -and $useDefault -ne "N") {
            $Params = $selected.DefaultParams
        } else {
            Write-Host "  Nhap tham so (Enter de bo qua):" -ForegroundColor Cyan
            foreach ($k in $selected.DefaultParams.Keys) {
                $val = Read-Host "    $k [$($selected.DefaultParams[$k])]"
                if ($val) { $Params[$k] = $val }
                else { $Params[$k] = $selected.DefaultParams[$k] }
            }
        }
    }
}

# --- Buoc 3: Chay agent ---

Write-Host ""
Write-Host "=============================================" -ForegroundColor Cyan
Write-Host "  CHAY: $Playbook"                              -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan

if ($Params.Count -gt 0) {
    Write-Host "  Tham so:" -ForegroundColor DarkGray
    foreach ($k in $Params.Keys) {
        Write-Host "    $k = $($Params[$k])" -ForegroundColor DarkGray
    }
}
if ($DryRun) {
    Write-Host "  CHE DO: DRY-RUN (khong goi backend)" -ForegroundColor Yellow
}
Write-Host ""

$agentArgs = @("-m", "cli_anything_smartmoney.cli", "agent", "run", $Playbook)
foreach ($k in $Params.Keys) {
    $agentArgs += "--param"
    $agentArgs += "$k=$($Params[$k])"
}
if ($DryRun) { $agentArgs += "--dry-run" }

& $python @agentArgs
$exitCode = $LASTEXITCODE

# --- Buoc 4: Hien report ---

$runsDir = Join-Path $PSScriptRoot "smartmoney_runs"
if (Test-Path $runsDir) {
    $latest = Get-ChildItem -Path $runsDir -Directory |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1

    if ($latest) {
        Write-Host ""
        Write-Host "=============================================" -ForegroundColor Cyan
        Write-Host "  REPORT: $($latest.Name)" -ForegroundColor Cyan
        Write-Host "=============================================" -ForegroundColor Cyan
        Write-Host ""

        $report = Join-Path $latest.FullName "report.md"
        if (Test-Path $report) {
            Get-Content $report -Encoding UTF8
        }

        Write-Host ""
        $fullPath = $latest.FullName
        Write-Host "  Thu muc: $fullPath" -ForegroundColor DarkGray
        Write-Host "  Mo VS Code: code $fullPath" -ForegroundColor DarkGray
    }
}

Write-Host ""
if ($exitCode -eq 0) {
    Write-Host "  HOAN TAT." -ForegroundColor Green
} else {
    Write-Host "  THAT BAI (exit $exitCode)." -ForegroundColor Red
}

exit $exitCode