param([Parameter(Mandatory)][string]$Stage,[Parameter(Mandatory)][string]$Python,
      [string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine',[switch]$Rebuild)
$ErrorActionPreference='Stop'
$u=(Resolve-Path "$PSScriptRoot\..\..").Path
$project=Join-Path $Stage 'Ridgebound.uproject'
if(!$Rebuild){
 if(Test-Path $Stage){throw 'Choose a new lab directory'}
 New-Item -ItemType Directory "$Stage\Intermediate","$Stage\Content" | Out-Null
 & $Python -c "import tarfile,subprocess,sys; p=subprocess.Popen(['git','-C',sys.argv[1],'archive','HEAD','Source','Config','Ridgebound.uproject'],stdout=subprocess.PIPE); tarfile.open(fileobj=p.stdout,mode='r|').extractall(sys.argv[2],filter='data');sys.exit(p.wait())" $u $Stage
 if($LASTEXITCODE){throw 'Archive failed'}
 & $Python "$PSScriptRoot\stage.py" $Stage
 if($LASTEXITCODE){throw 'Lab setup failed'}
}else{
 if(!(Test-Path "$Stage\Saved\G1\Lab.json") -or (Test-Path "$Stage\.git")){throw 'Expected staged lab'}
 if(Test-Path "$Stage\Saved\G1\Runs.csv"){
  $previous=Join-Path $Stage ('Saved\Archive'+(Get-Date -Format yyyyMMdd-HHmmssfff))
  New-Item -ItemType Directory $previous|Out-Null
  Copy-Item "$Stage\Saved\G1\*.csv" $previous
 }
 Copy-Item "$PSScriptRoot\LabSpike.cpp" "$Stage\Source\Ridgebound"
}
$env:TMP="$Stage\Intermediate"
$env:TEMP=$env:TMP
$env:UE_LocalDataCachePath="$Stage\DDC"
$tag=Get-Date -Format 'yyyyMMdd-HHmmss'
& "$Engine\Build\BatchFiles\Build.bat" RidgeboundEditor Win64 Development "-Project=$project" -WaitMutex -MaxParallelActions=2 -NoUBA *> "$Stage\Build$tag.log"
if($LASTEXITCODE){Get-Content "$Stage\Build$tag.log" -Tail 25;throw 'Lab build failed'}
& "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" $project -unattended -nop4 -nosplash -nullrhi -nosound -stdout -FullStdOutLogOutput -ddc=NoZenLocalFallback '-ExecCmds=Automation RunTests Ridgebound.G1.DrivingLab' '-TestExit=Automation Test Queue Empty' "-ReportExportPath=$Stage\Saved\Verify$tag" *> "$Stage\Lab$tag.log"
if($LASTEXITCODE){Get-Content "$Stage\Lab$tag.log" -Tail 12;throw 'Editor failed'}
$summary=Get-Content "$Stage\Saved\Verify$tag\index.json" -Raw|ConvertFrom-Json
if($summary.failed -ne 0 -or $summary.succeeded -ne 1){throw 'Lab acceptance failed'}
Select-String -Path "$Stage\Lab$tag.log" -Pattern 'Lab height misses|Result=\{Success'|ForEach-Object Line
