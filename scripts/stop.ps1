$Root = Split-Path -Parent $PSScriptRoot
$PidFile = "$Root\.janseva-pids.json"

# Only act on processes launched by this checkout. Never scan and kill by port alone.
$ErrorActionPreference = "Stop"
if (!(Test-Path -LiteralPath $PidFile)) { return }
$tracked = Get-Content -LiteralPath $PidFile -Raw | ConvertFrom-Json
foreach ($kind in "frontend","backend") {
    $processId = [int]$tracked.("${kind}_pid")
    if ($processId -le 0) { continue }
    $instance = Get-CimInstance Win32_Process -Filter "ProcessId=$processId"
    if (!$instance) { continue }
    $valid = if ($kind -eq "backend") {
        $instance.CommandLine -like "*$Root\backend\.venv\Scripts\python.exe* -m uvicorn app.main:app --host 127.0.0.1 --port 8060*"
    } else {
        $instance.Name -eq "node.exe" -and $instance.CommandLine -like "*node_modules\next\dist\bin\next start -p 3060*"
    }
    if (!$valid) { throw "JanSeva PID $processId no longer matches its expected command. Leaving it untouched." }
    & taskkill /PID $processId /T /F | Out-Null
    if ($LASTEXITCODE) {throw "Could not stop JanSeva $kind"}
}
Remove-Item -LiteralPath $PidFile -Force
Write-Host "Stopped the tracked JanSeva processes."