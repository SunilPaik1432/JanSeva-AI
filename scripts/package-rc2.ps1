param([ValidateSet('rc2','rc2-final','cloud-rc','security-rc')][string]$Candidate='rc2')
# Run at repository root. Package working source, never repository metadata or runtime data.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$dest=Join-Path (Resolve-Path release) "JanSeva-AI-v6.0.0-$Candidate.zip"
if (Test-Path -LiteralPath $dest) {throw 'Archive already exists, preserve it.'}
$files=git ls-files -co --exclude-standard
if ($LASTEXITCODE) {throw 'Cannot inventory source'}
$selected=$files | Where-Object {
  $_ -match '^(backend/(app/|tests/|alembic/|Dockerfile$|\.dockerignore$|alembic.ini$|pytest.ini$|requirements.txt$)|frontend/(src/|public/|[^/]+$)|docs/|scripts/|sdk/|extensions/|deployment/|tests/|\.github/workflows/|[^/]+$)' -and
  $_ -notmatch '(^|/)(\.env($|\.)|\.vault|\.git/|(node_modules|backups|uploads|reports|evidence|__pycache__|\.venv)/)' -and
  $_ -match '(Dockerfile|LICENSE|\.(py|md|yml|json|tsv|tsx|ts|yaml|ps1|mjs|gitignore|dockerignore|ini|mako|txt|conf|html|js|svg|css))$' -and
  (Test-Path -LiteralPath $_ -PathType Leaf)
}
foreach ($template in '.env.example','frontend/.env.example') {
  if (Select-String -Path $template -Pattern '^(HOSTED_AI_API_KEY|S3_SECRET_ACCESS_KEY|S3_ACCESS_KEY_ID)=.+|://[^/]+:[^/]+@') {throw 'Check template credentials'}
  $selected += $template
}
$zip=[IO.Compression.ZipFile]::Open($dest,'Create')
try {
  foreach($f in $selected) {
    $item=Get-Item -LiteralPath $f -Force
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {throw "Unexpected link: $f"}
    [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip,$item.FullName,$f)
  }
} finally {$zip.Dispose()}
$zip=[IO.Compression.ZipFile]::OpenRead($dest)
try {
  foreach($f in ($files | Where-Object { $_ -match '^backend/(app|alembic)/.*[.]py$' })){
    if (!$zip.GetEntry($f)) {throw "Missing source $f"}
  }
  foreach($f in 'backend/alembic/versions/007_v6_rc2_ai.py','frontend/src/lib/i18n.ts','docs/V6_PROGRESS.json','frontend/package-lock.json','render.yaml','docker-compose.yml'){
    if (!$zip.GetEntry($f)) {throw "Missing $f"}
  }
  foreach($entry in $zip.Entries){
    $stream=$entry.Open()
    try {
      $hash=(Get-FileHash -InputStream $stream -Algorithm SHA256).Hash
      if($hash -ne (Get-FileHash -LiteralPath $entry.FullName -Algorithm SHA256).Hash){throw "Mismatch: $($entry.FullName)"}
    } finally {$stream.Dispose()}
  }
  "Verified $($zip.Entries.Count) files"
} finally {$zip.Dispose()}
$sum=(Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash.ToLowerInvariant()
"$sum  $([IO.Path]::GetFileName($dest))" | Set-Content -LiteralPath "$dest.sha256" -Encoding ascii
$sum
