$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$py = (Resolve-Path '.\.venv\Scripts\python.exe' -ErrorAction SilentlyContinue).Path
if (!$py) { throw 'Run setup.bat first.' }
$port = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,8000)
try { $port.Start() } catch { throw 'Port 8000 is busy. Check http://127.0.0.1:8000 or stop the other server.' } finally { $port.Stop() }
Write-Host 'Open http://127.0.0.1:8000 in your browser. Press Ctrl+C to stop.'
& $py -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
exit $LASTEXITCODE
