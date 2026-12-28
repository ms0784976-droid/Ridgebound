param([Parameter(Mandatory)][string]$Stage,[Parameter(Mandatory)][string]$Python,
      [string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine',[switch]$Rebuild,[switch]$Prepare,[switch]$Reverse)
$ErrorActionPreference='Stop'
$u=(Resolve-Path "$PSScriptRoot\..\..").Path
$project=Join-Path $Stage 'Ridgebound.uproject'
if(!$Rebuild){
 if(Test-Path $Stage){throw 'Choose a new lab directory'}
 New-Item -ItemType Directory "$Stage\Intermediate","$Stage\Content" | Out-Null
 & $Python -c "import tarfile,subprocess,sys; p=subprocess.Popen(['git','-C',sys.argv[1],'archive','HEAD','Source','Config','Ridgebound.uproject'],stdout=subprocess.PIPE); tarfile.open(fileobj=p.stdout,mode='r|').extractall(sys.argv[2],filter='data');sys.exit(p.wait())" $u $Stage
 if($LASTEXITCODE){throw 'Archive failed'}

 $cs="$Stage\Source\Ridgebound\Ridgebound.Build.cs"
 (Get-Content $cs -Raw).Replace('"ProceduralMeshComponent"','"ProceduralMeshComponent","Landscape","UnrealEd","PhysicsCore","RenderCore","RHI"') | Set-Content $cs
 New-Item -ItemType Directory "$Stage\Saved\G2" | Out-Null
 foreach($region in 'Blackpine','Whitefall'){
  Copy-Item "$u\Worlds\$region\$region.r16" "$Stage\Saved\G2"
 }
} elseif(!(Test-Path "$Stage\Saved\G2\Whitefall.r16") -or (Test-Path "$Stage\.git")){throw 'Require isolated G2 stage'}
$tag=Get-Date -Format 'yyyyMMdd-HHmmss'
if(!$Prepare){
 Copy-Item "$PSScriptRoot\TerrainLab.cpp" "$Stage\Source\Ridgebound"
}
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
