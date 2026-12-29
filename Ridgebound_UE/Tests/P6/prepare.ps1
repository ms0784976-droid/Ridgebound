param([string]$Stage,[string]$Base,[string]$Python,[string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine')
$ErrorActionPreference='Stop'
if((Test-Path $Stage) -or !(Test-Path "$Base\Source\Ridgebound\Dispatch.cpp")){throw 'Choose a new folder and a working P5 base'}
New-Item -ItemType Directory "$Stage\Intermediate","$Stage\Saved","$Stage\Logs","$Stage\DDC" | Out-Null
foreach($folder in 'Source','Config','Content'){
 robocopy "$Base\$folder" "$Stage\$folder" /E /NFL /NDL /NJH /NJS /R:1 /W:1
 if($LASTEXITCODE -ge 8){throw "Copy $folder"}
}
Copy-Item "$Base\Ridgebound.uproject" "$Stage\"
foreach($pack in 'P42','P43'){Copy-Item -LiteralPath "$Base\Saved\$pack" -Destination "$Stage\Content\$pack" -Recurse}
$env:TMP=$env:TEMP="$Stage\Intermediate"
$env:UE_LocalDataCachePath="$Stage\DDC"
Add-Content "$Stage\Config\DefaultGame.ini" '
+DirectoriesToAlwaysStageAsUFS=(Path="P42")
+DirectoriesToAlwaysStageAsUFS=(Path="P43")
bShareMaterialShaderCode=True
bSharedMaterialNativeLibraries=True
bIncludeDebugFiles=False'
$ini="$Stage\Config\DefaultEngine.ini"
$cfg=Get-Content $ini -Raw
$cfg=$cfg.Split('[/Script/AndroidFileServerEditor.AndroidFileServerRuntimeSettings]')[0]
$cfg=$cfg.Replace('r.ContactShadows=1','r.ContactShadows=0
r.PSOPrecaching=1
r.ShaderPipelineCache.Enabled=1
r.Streaming.PoolSize=1536
r.Shadow.CSM.MaxCascades=2
r.Shadow.DistanceScale=0.60
r.Shadow.MaxCSMResolution=1536
r.VolumetricFog.GridPixelSize=16
r.VolumetricFog.GridSizeZ=48
r.VolumetricCloud=0
r.Tonemapper.Sharpen=0.45
r.TemporalAA.Quality=2').Replace('r.AntiAliasingMethod=4','r.AntiAliasingMethod=2').Replace('r.SSR.Quality=3','r.SSR.Quality=1')
$cfg | Set-Content $ini
$log="$Stage\Logs\Editor.log"
& "$Engine\Build\BatchFiles\Build.bat" RidgeboundEditor Win64 Development "-Project=$Stage\Ridgebound.uproject" -WaitMutex -MaxParallelActions=1 -NoUBA -NoPCH *> $log
Get-Content $log -Tail 7
if($LASTEXITCODE){throw 'Editor build failed'}
& "$PSScriptRoot\cook.ps1" -Stage $Stage -Engine $Engine
exit $LASTEXITCODE
