$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$py = (Resolve-Path '.\.venv\Scripts\python.exe' -ErrorAction SilentlyContinue).Path
if (!$py) { throw 'Run setup.bat first.' }
& $py -m ruff check .
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& $py -m ruff format --check .
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& $py -m pytest -q
if ($LASTEXITCODE) { exit $LASTEXITCODE }
Push-Location experiments/evidence_lab
try { & $py -m unittest } finally { Pop-Location }
exit $LASTEXITCODE
