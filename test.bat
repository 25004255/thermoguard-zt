@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0scripts\test.ps1"
if errorlevel 1 (
 echo Command failed. See docs\troubleshooting.md
 pause
 exit /b 1
)
