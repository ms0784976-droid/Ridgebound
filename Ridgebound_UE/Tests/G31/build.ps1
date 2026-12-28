param([string]$Stage,[string]$Python,[string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine')
$ErrorActionPreference='Stop'
$env:TMP="$Stage\Intermediate"
$env:TEMP=$env:TMP
& $Python "$PSScriptRoot\..\G3\instrument.py" $Stage
if($LASTEXITCODE){throw 'Stage generation failed'}
& $Python "$PSScriptRoot\stage.py" $Stage
if($LASTEXITCODE){throw 'G31 stage failed'}
$log="$Stage\Lab$(Get-Date -Format HHmmss).log"
& "$Engine\Build\BatchFiles\Build.bat" RidgeboundEditor Win64 Development "-Project=$Stage\Ridgebound.uproject" -WaitMutex -MaxParallelActions=2 -NoUBA *> $log
if($LASTEXITCODE){Get-Content $log -Tail 24;throw 'Lab build failed'}
Get-Content $log -Tail 3

$env:UE_LocalDataCachePath="$Stage\DDC"
$log="$Stage\Materials$(Get-Date -Format HHmmss).log"
$script="$Stage\Saved\G3\Graphs.py"
& "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$Stage\Ridgebound.uproject" -run=pythonscript "-script=$script" -unattended -nop4 -nosplash -nullrhi -nosound -stdout -FullStdOutLogOutput -ddc=NoZenLocalFallback *> $log
$result=$LASTEXITCODE
Select-String -Path $log -Pattern 'G31 generated|Error:|Success -'|Select-Object -Last 10 -ExpandProperty Line
if($result){throw 'Graph generation failed'}
