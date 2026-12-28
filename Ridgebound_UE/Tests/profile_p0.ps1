# Run once per clean git archive after Tools/Unreal.ps1 Test.
param([Parameter(Mandatory)][string]$Stage,[Parameter(Mandatory)][string]$Python,
 [string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine')
$ErrorActionPreference='Stop'
$stagePath=(Resolve-Path $Stage).Path
$project=Join-Path $stagePath Ridgebound.uproject
$editor=Join-Path $Engine Binaries\Win64\UnrealEditor-Cmd.exe
$run=Join-Path $stagePath 'Saved\P0'
if(Test-Path $run){throw "Use a new stage for this run"}
New-Item -ItemType Directory $run|Out-Null
& $Python "$PSScriptRoot\p0_driver.py" $stagePath
if($LASTEXITCODE){throw 'Harness setup failed'}
& "$Engine\Build\BatchFiles\Build.bat" RidgeboundEditor Win64 Development "-Project=$project" -WaitMutex -MaxParallelActions=2 -NoUBA
if($LASTEXITCODE){throw 'Harness build failed'}
$settings=@('ViewDistance','AntiAliasing','Shadow','GlobalIllumination','Reflection','PostProcess','Texture','Effects','Foliage','Shading')|ForEach-Object {"sg.$($_)Quality 2"}
$commands=($settings+@('sg.ResolutionQuality 100','r.DynamicRes.OperationMode 0','r.ScreenPercentage 100','r.VSync 0','t.MaxFPS 0','r.Streaming.PoolSize 1536','foliage.LODDistanceScale 1','r.Shadow.MaxResolution 2048','r.Water.SingleLayer.SSR 1','r.VolumetricCloud 0','r.Lumen.DiffuseIndirect.Allow 1','stat unit','stat gpu')) -join ','
& $editor $project /Engine/Maps/Entry -game -P0Drive -Fleet=8 -TerrainID=0 -HabitatQuality=2 -RenderOffscreen -ForceRes -ResX=2560 -ResY=1440 -nop4 -nosplash -unattended -nosound -ddc=NoZenLocalFallback "-ExecCmds=$commands" '-trace=frame,bookmark,gpu' "-tracefile=$run\Driving.utrace" "-abslog=$run\Driving.log"
if($LASTEXITCODE -or !(Test-Path "$stagePath\Saved\Driving.csv") -or !(Test-Path "$run\Driving.utrace")){throw 'Missing driving evidence'}
