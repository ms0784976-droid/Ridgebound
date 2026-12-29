param([string]$Stage='D:\Ridgebound_P42_3dfb548',[ValidateSet(0,8,10)][int]$Vehicle=8,
 [switch]$High,[switch]$Photos,[switch]$CameraCheck,[string]$Label,[ValidateRange(15,600)][int]$Seconds=600,
 [string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine')
$Profile=if($High){'High'}else{'HighFast'}
$Percent=100
$ErrorActionPreference='Stop'
$Quality=2
if(!(Test-Path "$Stage\Binaries\Win64\UnrealEditor-Ridgebound.dll")){throw "Missing P42 build at $Stage"}
if($CameraCheck -and !$Label){throw 'Use a unique label for automated capture'}
if($Label -and ($Label -notmatch '^\w+$' -or (Test-Path "$Stage\$Label.log"))){throw 'Choose a fresh run label'}
if(!(Select-String -Path "$Stage/Source/Ridgebound/Trail.cpp" -SimpleMatch 'P42 contact')){throw 'Wrong project'}
$env:TMP="$Stage\Intermediate"
$env:TEMP=$env:TMP
$env:UE_LocalDataCachePath="$Stage\DDC"
$options=@('-Stitched')
$settings=@('ViewDistance','AntiAliasing','Shadow','GlobalIllumination','Reflection','PostProcess','Texture','Effects','Foliage','Shading')|ForEach-Object {"sg.$($_)Quality $Quality"}
if($Label -and !$CameraCheck){
 $options+='-ResX=2560','-ResY=1440','-ForceRes'
}else{
 $options+='-ResX=1920','-ResY=1080','-ForceRes'
}
$settings+='r.Streaming.PoolSize 1536','foliage.LODDistanceScale 1','r.Shadow.MaxResolution 2048','r.Water.SingleLayer.SSR 1'
$commands=($settings+@('sg.ResolutionQuality 100','r.DynamicRes.OperationMode 0','r.ScreenPercentage 100','r.VSync 0','t.MaxFPS 0','r.VolumetricCloud 0','r.Lumen.DiffuseIndirect.Allow 0','r.Nanite 0')) -join ','
$commands+=',r.AntiAliasingMethod 2,r.TemporalAA.Quality 2,r.TemporalAA.Upsampling 1,r.Tonemapper.Sharpen 0.45'
$commands+=',r.Shadow.CSM.MaxCascades 2,r.Shadow.DistanceScale 0.62,r.Shadow.MaxCSMResolution 1536,r.VolumetricFog.GridPixelSize 16,r.VolumetricFog.GridSizeZ 48,r.SSR.Quality 1,r.AmbientOcclusionLevels 1,r.MotionBlurQuality 0,r.DepthOfFieldQuality 0,r.BloomQuality 3,r.EyeAdaptationQuality 2'
if($Profile -eq 'HighFast'){
 $commands+=',r.ShadowQuality 3,r.AmbientOcclusionLevels 0,r.SSR.Quality 0,r.Water.SingleLayer.SSR 1'
}
$commands+=",r.ScreenPercentage $Percent"

$base=@("$Stage\Ridgebound.uproject",'/Engine/Maps/Entry','-game',"-Fleet=$Vehicle","-TerrainID=0","-HabitatQuality=$Quality",'-ddc=NoZenLocalFallback','-nop4','-nosplash',"-ExecCmds=$commands")+$options
if($Photos){
 if(!$Label -or $Vehicle -ne 8){throw 'Capture with Summit and a new label'}
 & "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @base -HabitatReview -PassPhotos -RenderOffscreen -unattended -NoAsyncShaderCompile -stdout -FullStdOutLogOutput *> "$Stage\$Label.log"
 if($LASTEXITCODE -or !(Test-Path "$Stage\Saved\Review42\Wake.png")){throw 'Missing pass capture'}
 return
}
if(!$Label){
 & "$Engine\Binaries\Win64\UnrealEditor.exe" @base -FullScreen
 return
}
if($CameraCheck){
 & "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @base -HabitatReview -CameraCheck -RenderOffscreen -unattended -NoAsyncShaderCompile -stdout -FullStdOutLogOutput *> "$Stage\$Label.log"
 if($LASTEXITCODE -or (Select-String "$Stage\$Label.log" -Pattern 'Error:|failed to compile Material') -or !(Select-String "$Stage\$Label.log" -Pattern 'CameraCheck 154 ')){throw 'Camera check failed'}
 return
}
& "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @base -G32Benchmark "-G32Seconds=$Seconds" "-G32Label=$Label" -RenderOffscreen -unattended -NoScreenMessages -NoAsyncShaderCompile -stdout -FullStdOutLogOutput *> "$Stage\$Label.log"
if($LASTEXITCODE -or (Select-String "$Stage\$Label.log" -Pattern 'Error:|Failed to compile Material') -or !(Test-Path "$Stage\Saved\$Label.csv")){Get-Content "$Stage\$Label.log" -Tail 6;throw 'Drive test failed'}
Select-String "$Stage\$Label.log" -Pattern 'G3 build|G32 complete'|ForEach-Object Line
