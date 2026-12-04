$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$BackendDir = Join-Path $RootDir "backend"
$FrontendDir = Join-Path $RootDir "frontend"
$VenvDir = Join-Path $BackendDir ".venv"
$PythonExe = Join-Path $VenvDir "Scripts\python.exe"
$PipExe = Join-Path $VenvDir "Scripts\pip.exe"
$LolMateExe = Join-Path $VenvDir "Scripts\lolmate.exe"

Write-Host "==> LoLMate Windows Launcher ($RootDir)"

if (-not (Test-Path $VenvDir)) {
    Write-Host "==> Creating Python virtual environment..."
    python -m venv $VenvDir
}

Write-Host "==> Installing backend dependencies..."
& $PipExe install -q -e $BackendDir

if (-not (Test-Path (Join-Path $FrontendDir "dist"))) {
    Write-Host "==> Building frontend static UI..."
    Push-Location $FrontendDir
    npm ci
    npm run build
    Pop-Location
}

Write-Host "==> Starting LoLMate at http://127.0.0.1:8765 (Ctrl+C to stop)"
& $LolMateExe @args
