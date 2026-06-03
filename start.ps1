# JobCheck 一键启动脚本 (Windows PowerShell)
# 需要: Python 3.11+ / 3.12  +  Node.js 18+

Write-Host "=== JobCheck Start ===" -ForegroundColor Cyan

$PYTHON = if (Get-Command "py" -ErrorAction SilentlyContinue) { "py" } else { "python" }
$PYTHON_ARGS = if ($PYTHON -eq "py") { @("-3.12") } else { @() }

# 1. 安装后端依赖
Write-Host "[1/3] Installing backend dependencies..." -ForegroundColor Yellow
Set-Location backend

if (-not (Test-Path ".venv")) {
    & $PYTHON @PYTHON_ARGS -m venv .venv
}
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -q
python -m playwright install chromium 2>&1 | Out-Null
Write-Host "  Playwright Chromium ready" -ForegroundColor Gray

if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
}

# 2. 启动后端（新窗口）
Write-Host "[2/3] Starting FastAPI backend (port 8000)..." -ForegroundColor Yellow
$backendDir = $PWD.Path
Start-Process powershell -ArgumentList "-NoExit", "-Command", `
    "Set-Location '$backendDir'; .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

Set-Location ..

# 3. 安装前端依赖（同步，必须装完再启动）
Write-Host "[3/3] Installing frontend dependencies..." -ForegroundColor Yellow
Set-Location frontend

npm install --legacy-peer-deps
if ($LASTEXITCODE -ne 0) {
    Write-Host "  npm install 失败，已中止前端启动。请检查 Node.js 版本与网络。" -ForegroundColor Red
    Set-Location ..
    exit 1
}

# 校验关键依赖确实就位（避免装一半就启动导致样式不生效）
if (-not (Test-Path "node_modules\next") -or -not (Test-Path "node_modules\tailwindcss")) {
    Write-Host "  依赖缺失（next / tailwindcss 未安装），已中止。请重试 npm install。" -ForegroundColor Red
    Set-Location ..
    exit 1
}
Write-Host "  Frontend dependencies ready" -ForegroundColor Gray

# 清理可能损坏的旧构建缓存（上次样式丢失的根因）
if (Test-Path ".next") {
    Remove-Item ".next" -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host "  Cleared stale .next cache" -ForegroundColor Gray
}

# 依赖确认就位后，再在新窗口启动 dev server
Write-Host "  Starting frontend (port 3000)..." -ForegroundColor Yellow
$frontendDir = $PWD.Path
Start-Process powershell -ArgumentList "-NoExit", "-Command", `
    "Set-Location '$frontendDir'; npm run dev"
Set-Location ..

Write-Host ""
Write-Host "=== Startup Complete ===" -ForegroundColor Green
Write-Host "Frontend : http://localhost:3000" -ForegroundColor Cyan
Write-Host "API Docs : http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "Database : backend/jobcheck.db  (SQLite, no setup needed)" -ForegroundColor Gray
