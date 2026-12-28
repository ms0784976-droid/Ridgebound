param([string]$Stage,[string]$Label,[int]$Map,[ValidateSet("Reference","AA","High","High60","HighFast")][string]$Profile='High',
 [ValidateRange(50,100)][int]$Percent=100,[ValidateRange(1,12)][int]$Cycles=1,
 [string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine')
$ErrorActionPreference='Stop'
$Quality=2
$Stitched=$true
if($Label -notmatch '^\w+$' -or (Test-Path "$Stage\$Label.log")){throw 'Choose a fresh run label'}
if($Stitched -and (Select-String -Path "$Stage/Source/Ridgebound/Trail.cpp" -SimpleMatch 'if(v< -63 || v>=63)continue;')){throw 'Rebuild the adaptive outer band before benchmarking'}
$env:TMP="$Stage\Intermediate"
$env:TEMP=$env:TMP
$env:UE_LocalDataCachePath="$Stage\DDC"
$options=@()
if($Stitched){$options+='-Stitched'}
$settings=@('ViewDistance','AntiAliasing','Shadow','GlobalIllumination','Reflection','PostProcess','Texture','Effects','Foliage','Shading')|ForEach-Object {"sg.$($_)Quality $Quality"}
$options+='-ResX=2560','-ResY=1440'
$settings+='r.Streaming.PoolSize 1536','foliage.LODDistanceScale 1','r.Shadow.MaxResolution 2048','r.Water.SingleLayer.SSR 1'
$commands=($settings+@('sg.ResolutionQuality 100','r.DynamicRes.OperationMode 0','r.ScreenPercentage 100','r.VSync 0','t.MaxFPS 0','r.VolumetricCloud 0','r.Lumen.DiffuseIndirect.Allow 0','r.Nanite 0')) -join ','
if($Profile -ne 'Reference'){
 $commands+=',r.AntiAliasingMethod 2,r.TemporalAA.Quality 2,r.TemporalAA.Upsampling 1,r.Tonemapper.Sharpen 0.45'
}
if($Profile -in 'High','High60','HighFast'){
 $commands+=',r.Shadow.CSM.MaxCascades 2,r.Shadow.DistanceScale 0.62,r.Shadow.MaxCSMResolution 1536,r.VolumetricFog.GridPixelSize 16,r.VolumetricFog.GridSizeZ 48,r.SSR.Quality 1,r.AmbientOcclusionLevels 1,r.MotionBlurQuality 0,r.DepthOfFieldQuality 0,r.BloomQuality 3,r.EyeAdaptationQuality 2'
}
if($Profile -eq 'High60'){
 $commands+=',r.Shadow.MaxCSMResolution 1280,r.ShadowQuality 4,r.VolumetricFog.GridPixelSize 20,r.AmbientOcclusionMaxQuality 40,r.LightShaftQuality 0'
}
if($Profile -eq 'HighFast'){
 $commands+=',r.ShadowQuality 3,r.AmbientOcclusionLevels 0,r.SSR.Quality 0,r.Water.SingleLayer.SSR 1'
}
$commands+=",r.ScreenPercentage $Percent"
$options+="-G31Cycles=$Cycles"
& "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$Stage\Ridgebound.uproject" /Engine/Maps/Entry -game -Fleet=8 "-TerrainID=$Map" "-HabitatQuality=$Quality" -HabitatReview -WheelHUD -G3Drive "-G3Label=$Label" -RenderOffscreen -ForceRes @options -unattended -nop4 -nosplash -nosound -ddc=NoZenLocalFallback -NoScreenMessages -NoAsyncShaderCompile "-ExecCmds=$commands" '-trace=frame,gpu,bookmark' "-tracefile=$Stage\$Label.utrace" -stdout -FullStdOutLogOutput *> "$Stage\$Label.log"
if($LASTEXITCODE -or (Select-String -Path "$Stage\$Label.log" -Pattern 'Error:|Failed to compile Material') -or !(Test-Path "$Stage\Saved\G3\$Label\Ford.png") -or !(Test-Path "$Stage\Saved\G3\$Label\Road.png")){Get-Content "$Stage\$Label.log" -Tail 8;throw 'Invalid G3.1 output'}
Select-String -Path "$Stage\$Label.log" -Pattern 'G3 build|G3 measured|Error:' |ForEach-Object Line
