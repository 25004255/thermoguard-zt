$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$py = (Resolve-Path '.\.venv\Scripts\python.exe' -ErrorAction SilentlyContinue).Path
if (!$py) { throw 'Run setup.bat first.' }
& $py -m benchmarks.monte_carlo
exit $LASTEXITCODE
