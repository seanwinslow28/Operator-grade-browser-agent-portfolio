param(
  [string]$PythonVersion = "3.11",
  [string]$AdminUser = "admin",
  [int]$Port = 8787,
  [switch]$DryRun = $true
)

Write-Host "== Operator-Grade Browser Agent: Windows Setup ==" -ForegroundColor Cyan

# 1) venv + deps
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
python -m pip install -U pip wheel
pip install -r requirements.txt
python -m playwright install chromium

# 2) env
$env:PYTHONPATH = (Get-Location).Path + "\src"

# 3) JWT secret + admin user
$secret = Read-Host -Prompt "Enter WEBUI_JWT_SECRET (blank = auto-generate)"
if ([string]::IsNullOrWhiteSpace($secret)) {
  $secret = ([Guid]::NewGuid().ToString("N") + [Guid]::NewGuid().ToString("N")).Substring(0,48)
}
$env:WEBUI_JWT_SECRET = $secret

$secPwd = Read-Host -Prompt "Enter password for admin user '$AdminUser'" -AsSecureString
$BSTR = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secPwd)
$pwd = [Runtime.InteropServices.Marshal]::PtrToStringAuto($BSTR)
$env:ADMIN_USER = $AdminUser
$env:ADMIN_PASS = $pwd
python -c "import os; from operator_ops.webui.auth import create_user; create_user(os.environ['ADMIN_USER'], os.environ['ADMIN_PASS'], role='admin')"
Write-Host "Created/updated Web UI user '$AdminUser' (admin)" -ForegroundColor Green

# 4) Optional cache TTL (30s default). Press Enter to keep default.
$ttl = Read-Host -Prompt "Set OPERATOR_CACHE_TTL in seconds (blank = 30)"
if (-not [string]::IsNullOrWhiteSpace($ttl)) { $env:OPERATOR_CACHE_TTL = $ttl } else { $env:OPERATOR_CACHE_TTL = "30" }

# 5) Start Web UI in a new window
$uiCmd = "$env:PYTHONPATH='$(Get-Location)\src'; $env:WEBUI_JWT_SECRET='$secret'; python -m operator_ops.cli webui --host 127.0.0.1 --port $Port"
Start-Process -FilePath "powershell" -ArgumentList "-NoExit","-Command",$uiCmd

# 6) Launch browser to the UI
Start-Sleep -Seconds 3
Start-Process "http://127.0.0.1:$Port"

# 7) Run a headful scenario (dry-run by default)
if ($DryRun) {
  python -m operator_ops.cli run-scenario --name local-expense --headful --dry-run
} else {
  python -m operator_ops.cli run-scenario --name local-expense --headful
}

Write-Host "`nDone. Login at http://127.0.0.1:$Port (user: $AdminUser)" -ForegroundColor Cyan
Write-Host "Approve in Web UI → check /runs for screenshots & inline video." -ForegroundColor Cyan
