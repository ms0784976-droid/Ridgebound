param([string]$Stage,[string]$Base,[string]$Python,[switch]$Fresh,[string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine')
$ErrorActionPreference='Stop'
if($Fresh){
 if(Test-Path $Stage){throw 'Choose an empty location'}
 New-Item -ItemType Directory "$Stage\Saved\P43","$Stage\Intermediate"|Out-Null
 foreach($folder in 'Config','Source','Content'){
  robocopy "$Base\$folder" "$Stage\$folder" /E /NFL /NDL /NJH /NJS /R:1 /W:1
  if($LASTEXITCODE -ge 8){throw "Cannot copy $folder"}
 }
 Copy-Item "$Base\Ridgebound.uproject" "$Stage\"
}
$env:TMP=$env:TEMP="$Stage\Intermediate"
& $Python "$PSScriptRoot\stage.py" $Base $Stage
if($LASTEXITCODE){throw 'Stage mismatch'}
$log="$Stage\Build$(Get-Date -Format HHmmss).log"
& "$Engine\Build\BatchFiles\Build.bat" RidgeboundEditor Win64 Development "-Project=$Stage\Ridgebound.uproject" -WaitMutex -MaxParallelActions=1 -NoUBA -NoPCH *> $log
Get-Content $log -Tail 9
if($LASTEXITCODE){throw 'Build failed'}

$env:UE_LocalDataCachePath="$Stage\DDC"
$log="$Stage\Materials$(Get-Date -Format HHmmss).log"
$script="$Stage\Saved\P43\Graph.py"
& "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$Stage\Ridgebound.uproject" -run=pythonscript "-script=$script" -unattended -nop4 -nosplash -nullrhi -nosound -stdout -FullStdOutLogOutput -ddc=NoZenLocalFallback *> $log
$result=$LASTEXITCODE
Select-String -Path $log -Pattern 'G31 generated|Error:|Success -'|Select-Object -Last 10 -ExpandProperty Line
if($result){throw 'Graph generation failed'}
