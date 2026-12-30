$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$py = '.\.venv\Scripts\python.exe'
if (!(Test-Path $py)) {
    $found = $false
    foreach ($candidate in @($env:TG_PYTHON, 'py', 'python')) {
        if (!$candidate) { continue }
        $options = @()
        if ($candidate -eq 'py') { $options = @('-3.12') }
        try {
            & $candidate @options -c "import sys; sys.exit(sys.version_info[:2] != (3,12))"
            if ($LASTEXITCODE -ne 0) { continue }
            & $candidate @options -m venv .venv
            if ($LASTEXITCODE -eq 0) { $found = $true; break }
        } catch { continue }
    }
    if (!$found) { throw 'Install Python 3.12 from python.org and enable the Python launcher.' }
}
& $py -c "import sys; sys.exit(sys.version_info[:2] != (3,12))"
if ($LASTEXITCODE -ne 0) { throw 'The existing .venv must use Python 3.12.' }
& $py -m pip install --disable-pip-version-check -r requirements-dev.txt
if ($LASTEXITCODE -ne 0) { throw 'Install failed. Check internet access and retry setup.bat.' }
Write-Host 'Ready. Start run.bat to open the local lab.'
