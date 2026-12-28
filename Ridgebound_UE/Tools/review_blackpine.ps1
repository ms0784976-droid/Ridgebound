# Run after preparing materials and meshes in a development copy.
param(
    [string]$Editor='C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe',
    [string]$ProjectRoot=(Split-Path $PSScriptRoot),
    [string]$Python='python'
)
$ErrorActionPreference='Stop'
$project=Join-Path $ProjectRoot 'Ridgebound.uproject'
$common=@($project,'-game','-RenderOffscreen','-ForceRes','-ResX=1600','-ResY=900','-Fleet=8','-HabitatReview','-unattended','-nop4','-nosplash','-nosound','-stdout','-FullStdOutLogOutput','-ddc=NoZenLocalFallback','-NoAsyncShaderCompile','-NoScreenMessages')
foreach($i in 0,1,2,3){
    foreach($side in 'Before','After'){
        $options=@("-TerrainID=$i")
        if($side -eq 'Before'){$options+='-HabitatBaseline'}
        & $Editor @common @options > (Join-Path $ProjectRoot "$side$i.log") 2>&1
        if($LASTEXITCODE){throw "$side$i failed"}
    }
}
& $Editor @common -TerrainID=0 -HabitatClose -HabitatQuality=3 > (Join-Path $ProjectRoot 'Close.log') 2>&1
if($LASTEXITCODE){throw 'Close cameras failed'}
& $Python (Join-Path $PSScriptRoot '../Tests/blackpine_review.py') $ProjectRoot
if($LASTEXITCODE){throw 'Check acceptance report, import metadata and camera logs'}
