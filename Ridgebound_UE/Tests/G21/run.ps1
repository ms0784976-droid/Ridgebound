param([Parameter(Mandatory)][string]$Stage,[Parameter(Mandatory)][string]$Python,
      [string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine',[switch]$Rebuild,[switch]$Prepare,[switch]$Reverse)
$ErrorActionPreference='Stop'
$u=(Resolve-Path "$PSScriptRoot\..\..").Path
$project=Join-Path $Stage 'Ridgebound.uproject'
if(!(Test-Path "$Stage\Saved\G2\Whitefall.r16")){throw 'Prepare the isolated G2 stage first'}
$tag=Get-Date -Format 'yyyyMMdd-HHmmss'
& $Python "$PSScriptRoot\lab.py" $Stage
if($LASTEXITCODE){throw 'Lab generation failed'}
$env:TMP="$Stage\Intermediate"
$env:TEMP=$env:TMP
$env:UE_LocalDataCachePath="$Stage\DDC"
& "$Engine\Build\BatchFiles\Build.bat" RidgeboundEditor Win64 Development "-Project=$project" -WaitMutex -NoUBTMakefiles -MaxParallelActions=2 -NoUBA *> "$Stage\Build$tag.log"
if($LASTEXITCODE){Get-Content "$Stage\Build$tag.log" -Tail 25;throw 'G2 build failed'}
if($Prepare){return}
$options=@()
if($Reverse){$options+='-G2Reverse'}
& "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" $project @options -unattended -nop4 -nosplash -nosound -stdout -FullStdOutLogOutput -ddc=NoZenLocalFallback -RenderOffscreen -ForceRes -ResX=1280 -ResY=720 -NoScreenMessages "-G2Tag=$tag" '-ExecCmds=Automation RunTests Ridgebound.G2.Terrain' '-TestExit=Automation Test Queue Empty' "-ReportExportPath=$Stage\Saved\Verify$tag" *> "$Stage\Test$tag.log"
if($LASTEXITCODE){Get-Content "$Stage\Test$tag.log" -Tail 12;throw 'Editor failed'}
$summary=Get-Content "$Stage\Saved\Verify$tag\index.json" -Raw|ConvertFrom-Json
if($summary.failed -ne 0 -or $summary.succeeded -ne 1){throw 'G2 failed'}
Select-String "$Stage\Test$tag.log" -Pattern 'G2 result|Result=\{Success'|ForEach-Object Line
