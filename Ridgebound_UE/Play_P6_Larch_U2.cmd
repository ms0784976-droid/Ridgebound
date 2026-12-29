@echo off
setlocal
set "root=%~dp0"
if not exist "%root%Ridgebound.exe" set "root=D:\Ridgebound_P6_2cacb47\Releases\Ship\Windows\"
if not exist "%root%Ridgebound.exe" (
 echo Place this launcher beside the P6 Ridgebound.exe
 pause
 exit /b 1
)
start "" /D "%root%." "%root%Ridgebound.exe" -Fleet=10 -Contract=2 -UserDir="%LOCALAPPDATA%\RidgeboundP6"
