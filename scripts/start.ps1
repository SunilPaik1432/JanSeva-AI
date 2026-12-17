$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$PidFile = "$Root\.janseva-pids.json"

if (-not (Test-Path "$Root\.env")) {
    Copy-Item "$Root\.env.example" "$Root\.env"
}
if (-not (Test-Path "$Root\backend\.env")) {
    Copy-Item "$Root\.env.example" "$Root\backend\.env"
}

# Start Backend directly via python.exe (Port 8060)
$BackendProc = Start-Process -FilePath "$Root\backend\.venv\Scripts\python.exe" `
    -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8060" `
    -WorkingDirectory "$Root\backend" `
    -PassThru -WindowStyle Hidden

# Start Frontend directly via node.exe (Port 3060) so PID tracking is exact
$FrontendProc = Start-Process -FilePath "node" `
    -ArgumentList "node_modules\next\dist\bin\next", "start", "-p", "3060" `
    -WorkingDirectory "$Root\frontend" `
    -PassThru -WindowStyle Hidden

@{
    backend_pid = $BackendProc.Id
    frontend_pid = $FrontendProc.Id
} | ConvertTo-Json | Set-Content $PidFile

Write-Host "Waiting for JanSeva AI backend (127.0.0.1:8060) and frontend (127.0.0.1:3060)..."
$Health = $null
for ($i = 0; $i -lt 30; $i++) {
    try {
        $Health = Invoke-RestMethod -Uri "http://127.0.0.1:8060/api/health" -TimeoutSec 2
        if ($Health.status -eq "ok") { break }
    } catch {
        Start-Sleep -Seconds 1
    }
}
if (!$Health -or $Health.status -ne "ok") {
    throw "Backend failed to respond at http://127.0.0.1:8060/api/health within 30s"
}

for ($i = 0; $i -lt 20; $i++) {
    try {
        $FrontResp = Invoke-WebRequest -Uri "http://127.0.0.1:3060" -UseBasicParsing -TimeoutSec 2
        if ($FrontResp.StatusCode -eq 200) { break }
    } catch {
        Start-Sleep -Seconds 1
    }
}

if (!$FrontResp -or $FrontResp.StatusCode -ne 200) {throw "JanSeva frontend failed to respond"}
Write-Host "Backend Health: $($Health.status) | DB: $($Health.database.dialect) | Ollama: $($Health.ollama.available)" -ForegroundColor Green
Write-Host "JanSeva AI Frontend: http://localhost:3060" -ForegroundColor Cyan
Write-Host "JanSeva AI API Docs: http://localhost:8060/docs" -ForegroundColor Cyan
