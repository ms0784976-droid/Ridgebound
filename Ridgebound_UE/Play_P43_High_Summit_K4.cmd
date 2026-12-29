@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0Tests\P43\run.ps1" -High -Vehicle 8
if errorlevel 1 pause
