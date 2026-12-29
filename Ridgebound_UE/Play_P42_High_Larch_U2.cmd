@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0Tests\P42\run.ps1" -High -Vehicle 10
if errorlevel 1 pause
