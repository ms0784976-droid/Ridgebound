param([string]$Stage,[string]$Label,[int]$Map,[int]$Quality=2,[switch]$Stitched,
 [string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine')
$ErrorActionPreference='Stop'
if($Label -notmatch '^\w+$' -or (Test-Path "$Stage\$Label.log")){throw 'Choose a fresh run label'}
if($Stitched -and (Select-String -Path "$Stage/Source/Ridgebound/Trail.cpp" -SimpleMatch 'if(v< -63 || v>=63)continue;')){throw 'Rebuild the adaptive outer band before benchmarking'}
$env:TMP="$Stage\Intermediate"
$env:TEMP=$env:TMP
$env:UE_LocalDataCachePath="$Stage\DDC"
$options=@()
if($Stitched){$options+='-Stitched'}
$settings=@('ViewDistance','AntiAliasing','Shadow','GlobalIllumination','Reflection','PostProcess','Texture','Effects','Foliage','Shading')|ForEach-Object {"sg.$($_)Quality $Quality"}
if($Quality -eq 2){
 $options+='-ResX=2560','-ResY=1440'
 $settings+='r.Streaming.PoolSize 1536','foliage.LODDistanceScale 1','r.Shadow.MaxResolution 2048','r.Water.SingleLayer.SSR 1'
}else{
 $options+='-ResX=1920','-ResY=1080'
 $settings+='r.Streaming.PoolSize 1152','foliage.LODDistanceScale 0.82','r.Shadow.MaxResolution 1024','r.Water.SingleLayer.SSR 0'
}
$commands=($settings+@('sg.ResolutionQuality 100','r.DynamicRes.OperationMode 0','r.ScreenPercentage 100','r.VSync 0','t.MaxFPS 0','r.VolumetricCloud 0','r.Lumen.DiffuseIndirect.Allow 0','r.Nanite 0')) -join ','
& "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$Stage\Ridgebound.uproject" /Engine/Maps/Entry -game -Fleet=8 "-TerrainID=$Map" "-HabitatQuality=$Quality" -HabitatReview -WheelHUD -G3Drive "-G3Label=$Label" -RenderOffscreen -ForceRes @options -unattended -nop4 -nosplash -nosound -ddc=NoZenLocalFallback -NoScreenMessages -NoAsyncShaderCompile "-ExecCmds=$commands" '-trace=frame,gpu,bookmark' "-tracefile=$Stage\$Label.utrace" -stdout -FullStdOutLogOutput *> "$Stage\$Label.log"
if($LASTEXITCODE -or !(Test-Path "$Stage\Saved\G3\$Label\Road.png")){Get-Content "$Stage\$Label.log" -Tail 8;throw 'Missing G3 output'}
Select-String -Path "$Stage\$Label.log" -Pattern 'G3 build|G3 measured|Error:' |ForEach-Object Line
