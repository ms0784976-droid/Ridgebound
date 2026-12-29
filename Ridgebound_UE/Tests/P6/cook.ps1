param([string]$Stage,[string]$Base,[string]$Python,[string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine')
$ErrorActionPreference='Stop'
if(!(Test-Path "$Stage\Logs\Editor.log") -or (Test-Path "$Stage\.git")){throw 'Use the dedicated P6 stage'}
$env:TMP=$env:TEMP="$Stage\Intermediate"
if(Test-Path "$Stage/Logs/LocalCook.log"){Move-Item -LiteralPath "$Stage/Logs/LocalCook.log" -Destination "$Stage/Logs/Cook-$(Get-Date -Format yyyyMMddHHmmss).log"}
Add-Content "$Stage\Config\DefaultGame.ini" '
bUseZenStore=False
bUseIoStore=False'
& "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$Stage\Ridgebound.uproject" -CoreLimit=4 -PhysicalCoreLimit=2 -run=cook -SkipZenStore "-LocalDataCachePath=$Stage\DDC" -targetplatform=Windows -map=/Engine/Maps/Entry -unattended -nop4 -nosplash -nullrhi -nosound -stdout -FullStdOutLogOutput -ddc=NoZenLocalFallback "-CookDir=$Stage\Content\Ridgebound" *> "$Stage\Logs\LocalCook.log"
$rc=$LASTEXITCODE
Select-String "$Stage\Logs\LocalCook.log" -Pattern 'Error:|Success -|Cook complete'|Select-Object -Last 8 -ExpandProperty Line
exit $rc
