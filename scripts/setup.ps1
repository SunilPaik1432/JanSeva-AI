$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Write-Host "Setting up JanSeva AI in $Root" -ForegroundColor Cyan

if (-not (Test-Path "$Root\.env")) {
    Copy-Item "$Root\.env.example" "$Root\.env"
    Write-Host "Created .env from .env.example"
}
if (-not (Test-Path "$Root\backend\.env")) {
    Copy-Item "$Root\.env.example" "$Root\backend\.env"
}

if (-not (Test-Path "$Root\backend\.venv")) {
    python -m venv "$Root\backend\.venv"
}
& "$Root\backend\.venv\Scripts\pip.exe" install -r "$Root\backend\requirements.txt"

Push-Location "$Root\frontend"
npm.cmd install
Pop-Location

Write-Host "JanSeva AI setup complete." -ForegroundColor Green
