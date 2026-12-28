param([string]$Stage,[string]$Python,[string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine')
$ErrorActionPreference='Stop'
$env:TMP="$Stage\Intermediate"
$env:TEMP=$env:TMP
& $Python "$PSScriptRoot\instrument.py" $Stage
if($LASTEXITCODE){throw 'Stage generation failed'}
$log="$Stage\Lab$(Get-Date -Format HHmmss).log"
& "$Engine\Build\BatchFiles\Build.bat" RidgeboundEditor Win64 Development "-Project=$Stage\Ridgebound.uproject" -WaitMutex -MaxParallelActions=2 -NoUBA *> $log
if($LASTEXITCODE){Get-Content $log -Tail 24;throw 'Lab build failed'}
Get-Content $log -Tail 3
