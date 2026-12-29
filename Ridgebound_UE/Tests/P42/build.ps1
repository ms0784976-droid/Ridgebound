param([switch]$MaterialsOnly,[string]$Stage,[string]$Python,[string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine')
$ErrorActionPreference='Stop'
if(!(Test-Path "$Stage\Saved\P41") -or (Test-Path "$Stage\.git")){throw 'Select a dedicated P41 stage'}
$env:TMP="$Stage\Intermediate"
$env:TEMP=$env:TMP
if(!$MaterialsOnly){
& $Python "$PSScriptRoot\..\G3\instrument.py" $Stage
if($LASTEXITCODE){throw 'Stage generation failed'}
& $Python "$PSScriptRoot\..\G31\stage.py" $Stage
if($LASTEXITCODE){throw 'G31 stage failed'}
& $Python "$PSScriptRoot\..\G32\extend.py" $Stage
if($LASTEXITCODE){throw 'G32 stage failed'}
if(!(Test-Path "$Stage\Saved\P42")){throw 'Use a fresh P42 stage'}
& $Python "$PSScriptRoot\..\P41\stage.py" $Stage
if($LASTEXITCODE){throw 'P41 generation failed'}
& $Python "$PSScriptRoot\stage.py" $Stage
if($LASTEXITCODE){throw 'Pass generation failed'}
$log="$Stage\Lab$(Get-Date -Format HHmmss).log"
& "$Engine\Build\BatchFiles\Build.bat" RidgeboundEditor Win64 Development "-Project=$Stage\Ridgebound.uproject" -WaitMutex -MaxParallelActions=1 -NoUBA *> $log
if($LASTEXITCODE){Get-Content $log -Tail 24;throw 'Lab build failed'}
Get-Content $log -Tail 3
}

$env:UE_LocalDataCachePath="$Stage\DDC"
$log="$Stage\Materials$(Get-Date -Format HHmmss).log"
$script="$Stage\Saved\P42\Graph.py"
& "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$Stage\Ridgebound.uproject" -run=pythonscript "-script=$script" -unattended -nop4 -nosplash -nullrhi -nosound -stdout -FullStdOutLogOutput -ddc=NoZenLocalFallback *> $log
$result=$LASTEXITCODE
Select-String -Path $log -Pattern 'G31 generated|Error:|Success -'|Select-Object -Last 10 -ExpandProperty Line
if($result){throw 'Graph generation failed'}
