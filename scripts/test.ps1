$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot

Write-Host "Running Backend Pytest..." -ForegroundColor Cyan
Push-Location "$Root\backend"
& ".\.venv\Scripts\python.exe" -m pytest -v
Pop-Location

Write-Host "Running Frontend Typecheck, Vitest, and Build..." -ForegroundColor Cyan
Push-Location "$Root\frontend"
npm.cmd run typecheck
npm.cmd test
npm.cmd run build
Pop-Location
