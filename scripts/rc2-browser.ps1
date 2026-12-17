$ErrorActionPreference = 'Stop'
$env:JANSEVA_ISOLATED_QA='1'
$env:JANSEVA_AUDIT_DIR='rc2-local'
if ($env:JANSEVA_FINAL_CHECKS -eq '1') {
    $env:JANSEVA_AUDIT_DIR='final-local'
    $env:JANSEVA_COPILOT_ONLY='1'
}
$image = docker inspect janseva-backend --format '{{.Image}}'
if ($LASTEXITCODE) { throw 'Missing JanSeva image' }
$id = docker run --rm -d --name janseva-rc2-qa -p 127.0.0.1:18060:8060 --add-host host.docker.internal:host-gateway -e DATABASE_URL=sqlite:////tmp/qa.db -e OLLAMA_BASE_URL=http://host.docker.internal:11434 -e OLLAMA_COMPLEX_MODEL=qwen2.5:3b -e OLLAMA_CHAT_MODEL=qwen2.5:3b -e OLLAMA_ENABLED=true $image
if ($LASTEXITCODE) { throw 'QA startup failed' }
try {
    for ($i=0; $i -lt 60; $i++) {
        curl.exe --max-time 2 -fs http://127.0.0.1:18060/ready
        if (!$LASTEXITCODE) {break}
        Start-Sleep 2
    }
    if ($LASTEXITCODE) { throw 'QA not ready' }
    $ErrorActionPreference='Continue'
    foreach ($test in 'tests/e2e/verify_v6_rc2.py','scripts/verify_v4_1_visual_contrast.py') {
        if ($env:JANSEVA_COPILOT_ONLY -eq '1' -and $test -like '*contrast*') {continue}
        $name=[IO.Path]::GetFileNameWithoutExtension($test)
        if ($env:JANSEVA_COPILOT_ONLY -eq '1') {$name='copilot'}
        if ($env:JANSEVA_FINAL_CHECKS -eq '1') {$name='final-checks'}
        backend\.venv\Scripts\python.exe $test *> "evidence/rc2-$name.log"
        "$name $LASTEXITCODE"
        if ($LASTEXITCODE) {throw "Failed $name"}
    }
} finally {
    docker stop $id
}
