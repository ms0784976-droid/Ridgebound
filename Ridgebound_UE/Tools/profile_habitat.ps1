# Run in a test copy with prepared materials. Requires the Editor Development target.
param(
    [string]$Editor='C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe',
    [ValidateRange(0,3)][int]$Region=0,
    [ValidateSet('Low','Medium','High','Epic')][string]$Quality='High',
    [ValidatePattern("^[a-zA-Z0-9_-]*$")][string]$RunId=(Get-Date -Format yyyyMMdd-HHmmssfff),
    [switch]$Play,
    [switch]$Baseline
)
$ErrorActionPreference='Stop'
$Project=Join-Path (Split-Path $PSScriptRoot) 'Ridgebound.uproject'
$Output=Join-Path (Split-Path $Project) 'Saved\HabitatProfile'
New-Item -ItemType Directory -Force -Path $Output | Out-Null
$Side=if($Baseline){'Before'}else{'After'}
$Name="M$Region-$Quality-$Side-$RunId"
if(Test-Path "$Output\$Name.utrace"){throw "Trace already exists: $Name"}
$Level=@('Low','Medium','High','Epic').IndexOf($Quality)
$Settings=@('ViewDistance','AntiAliasing','Shadow','GlobalIllumination','Reflection','PostProcess','Texture','Effects','Foliage','Shading') | ForEach-Object {"sg.${_}Quality $Level"}
$Settings+=@("foliage.LODDistanceScale $(@('0.65','0.82','1','1.25')[$Level])",
    "r.Streaming.PoolSize $(@(768,1152,1536,2304)[$Level])",
    "r.Shadow.MaxResolution $(@(512,1024,2048,4096)[$Level])",
    "r.Water.SingleLayer.SSR $([int]($Level -ge 2))",
    "r.VolumetricCloud $([int]($Level -eq 3))",
    "r.Lumen.DiffuseIndirect.Allow $([int]($Level -ge 2))")
if($Play){
    $Commands=$Settings -join ','
    & $Editor $Project '/Engine/Maps/Entry' -game -windowed -ResX=1600 -ResY=900 -Fleet=8 "-TerrainID=$Region" "-HabitatQuality=$Level" "-ExecCmds=$Commands" -ddc=NoZenLocalFallback
    if($LASTEXITCODE){throw "Game exited with $LASTEXITCODE"}
    return
}
$Commands=($Settings+@('stat unit','stat gpu','stat streaming')) -join ','
$Options=@($Project,'-game','-RenderOffscreen','-ForceRes','-ResX=2560','-ResY=1440','-Fleet=8',"-TerrainID=$Region","-HabitatQuality=$Level",'-HabitatReview','-unattended','-nop4','-nosplash','-nosound',"-ExecCmds=$Commands",'-trace=cpu,gpu,frame,bookmark,rendercommands,rhicommands',"-tracefile=$Output\$Name.utrace","-abslog=$Output\$Name.log")
if($Baseline){$Options+='-HabitatBaseline'}
& $Editor @Options
if($LASTEXITCODE -ne 0){throw "Unreal failed ($LASTEXITCODE)"}
if(!(Test-Path "$Output\$Name.utrace") -or (Get-Item "$Output\$Name.utrace").Length -eq 0){throw 'Missing Insights trace'}
Write-Output "$Output\$Name.utrace"
