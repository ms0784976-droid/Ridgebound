@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0Tests\P41\run.ps1" -Vehicle 10
if errorlevel 1 pause
