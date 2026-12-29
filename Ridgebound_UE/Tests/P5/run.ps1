param([string]$Stage='D:\Ridgebound_P5_60132ea',[ValidateSet(0,8,10)][int]$Vehicle=8,
 [ValidateRange(0,2)][int]$Contract=0,[switch]$Fast,[switch]$Measure,[switch]$English,
 [ValidateRange(0,100000)][int]$ProofRun=0,[ValidateSet('Drive','Resume','Verify')][string]$Phase='Drive',[switch]$Blue,
 [string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine')
$Profile=if($Fast){'HighFast'}else{'High'}
$Percent=100
$ErrorActionPreference='Stop'
$Quality=2
if(!(Test-Path "$Stage\Binaries\Win64\UnrealEditor-Ridgebound.dll")){throw "Missing P5 build at $Stage"}
$Label="Run_" + $ProofRun + "_" + $Vehicle + "_" + $Contract + "_" + $Phase
if($ProofRun -and (Test-Path "$Stage\$Label.log")){throw 'Use a fresh proof number'}
if(!(Select-String -Path "$Stage/Source/Ridgebound/Trail.cpp" -SimpleMatch 'P5Proof')){throw 'Wrong project'}
$env:TMP="$Stage\Intermediate"
$env:TEMP=$env:TMP
$env:UE_LocalDataCachePath="$Stage\DDC"
if(!$ProofRun -and !$Measure -and !$PSBoundParameters.ContainsKey('Contract')){
 $folder="$Stage\Saved\SaveGames"
 if(Test-Path $folder){
  $last=Get-ChildItem -LiteralPath $folder -File -Filter "P5_*_${Vehicle}_?_?.sav" |
   Where-Object Name -Match "^P5_(pine-supply|ice-supply|ice-explore)_${Vehicle}_[1-5]_[AB]\.sav$" |
   Sort-Object LastWriteTimeUtc -Descending |Select-Object -First 1
  if($last){$Contract=@('pine-supply','ice-supply','ice-explore').IndexOf($last.Name.Split('_')[1])}
 }
}
$options=@('-Stitched')
$settings=@('ViewDistance','AntiAliasing','Shadow','GlobalIllumination','Reflection','PostProcess','Texture','Effects','Foliage','Shading')|ForEach-Object {"sg.$($_)Quality $Quality"}
if($Measure){
 if($ProofRun -or $Vehicle -ne 8 -or $Contract -eq 2){throw 'Measure a Summit supply route only'}
 $options+='-ResX=2560','-ResY=1440','-ForceRes'
}else{$options+='-ResX=1920','-ResY=1080','-ForceRes'}
if($Fast){$options+='-Fast'}
if($English){$options+='-English'}
$settings+='r.Streaming.PoolSize 1536','foliage.LODDistanceScale 1','r.Shadow.MaxResolution 2048','r.Water.SingleLayer.SSR 1'
$commands=($settings+@('sg.ResolutionQuality 100','r.DynamicRes.OperationMode 0','r.ScreenPercentage 100','r.VSync 0','t.MaxFPS 0','r.VolumetricCloud 0','r.Lumen.DiffuseIndirect.Allow 0','r.Nanite 0')) -join ','
$commands+=',r.AntiAliasingMethod 2,r.TemporalAA.Quality 2,r.TemporalAA.Upsampling 1,r.Tonemapper.Sharpen 0.45'
$commands+=',r.Shadow.CSM.MaxCascades 2,r.Shadow.DistanceScale 0.62,r.Shadow.MaxCSMResolution 1536,r.VolumetricFog.GridPixelSize 16,r.VolumetricFog.GridSizeZ 48,r.SSR.Quality 1,r.AmbientOcclusionLevels 1,r.MotionBlurQuality 0,r.DepthOfFieldQuality 0,r.BloomQuality 3,r.EyeAdaptationQuality 2'
if($Profile -eq 'HighFast'){
 $commands+=',r.ShadowQuality 3,r.AmbientOcclusionLevels 0,r.SSR.Quality 0,r.Water.SingleLayer.SSR 1'
}
$commands+=",r.ScreenPercentage $Percent"

$base=@("$Stage\Ridgebound.uproject",'/Engine/Maps/Entry','-game',"-Fleet=$Vehicle","-Contract=$Contract","-HabitatQuality=$Quality",'-ddc=NoZenLocalFallback','-nop4','-nosplash',"-ExecCmds=$commands")+$options
if($Measure){
 $tag="P5Drive_${Contract}_$Profile"
 if(Test-Path "$Stage\$tag.log"){throw 'Use a fresh stage for repeat measurements'}
 & "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @base -G32Benchmark -G32Seconds=620 "-G32Label=$tag" -RenderOffscreen -unattended -NoScreenMessages -NoAsyncShaderCompile -stdout -FullStdOutLogOutput *> "$Stage\$tag.log"
 if($LASTEXITCODE -or !(Select-String "$Stage\$tag.log" -Pattern 'G32 complete laps=2')){throw 'Benchmark failed'}
 exit 0
}
if(!$ProofRun){
 & "$Engine\Binaries\Win64\UnrealEditor.exe" @base -FullScreen
 exit $LASTEXITCODE
}
if($Phase -eq 'Resume'){$base+='-ResumeProof'}
if($Phase -eq 'Verify'){$base+='-VerifyProof'}
if($Blue){$base+='-Blue'}
& "$Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @base -P5Proof "-ProofRun=$ProofRun" -RenderOffscreen -unattended -NoScreenMessages -NoAsyncShaderCompile -stdout -FullStdOutLogOutput *> "$Stage\$Label.log"
$rc=$LASTEXITCODE
Select-String "$Stage\$Label.log" -Pattern 'P5 open|P5 verified|P5 photo .*Verified|Error:'|Select-Object -Last 5 -ExpandProperty Line
$expect=if($Phase -eq 'Verify'){'P5 photo .*Verified'}else{'P5 verified'}
if($rc -or (Select-String "$Stage\$Label.log" -Pattern 'Error:|Failed to compile Material') -or !(Select-String "$Stage\$Label.log" -Pattern $expect)){throw 'Proof incomplete'}
