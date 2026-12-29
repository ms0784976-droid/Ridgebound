param([string]$Stage,[string]$Label='Dev',[int]$Run=6,[int]$Fleet=8,[int]$Job=0,
 [ValidateSet('Drive','Resume','Verify','High','Medium')][string]$Test='Drive',[switch]$Blue,[switch]$Mixer)
$ErrorActionPreference='Stop'
if($Label -notmatch '^\w+$'){throw 'Bad label'}
$dir="$Stage/Releases/$Label/Windows"
$name="$Test$Run"
$log="$Stage/Logs/$name.log"
if(Test-Path $log){throw 'Use a fresh Run'}
$flags="/Engine/Maps/Entry -game -Contract=$Job -Fleet=$Fleet -Stitched -RenderOffscreen -ForceRes -unattended -NoScreenMessages -abslog=$log -UserDir=$Stage/Data$Run"
if($Test -eq 'High'){$flags+=' -ResX=2560 -ResY=1440'}else{$flags+=' -ResX=1920 -ResY=1080'}
if($Test -in 'High','Medium'){
 $flags+=" -G32Benchmark -G32Label=$name -G32Seconds=620"
 if($Test -eq 'Medium'){$flags+=' -Medium -HabitatQuality=1'}
}else{
 $flags+=" -P5Proof -ProofRun=$Run"
 if($Blue){$flags+=' -Blue -English'}
 if($Test -ne 'Drive'){$flags+=" -$($Test)Proof"}elseif($Mixer){$flags+=' -MixerProof -ZoomProof -ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0'}
}
$watch=[System.Diagnostics.Stopwatch]::StartNew()
$p=Start-Process "$dir/Ridgebound.exe" -WorkingDirectory $dir -ArgumentList $flags -PassThru -WindowStyle Hidden -Wait
"$name exit=$($p.ExitCode) wall=$($watch.Elapsed.TotalSeconds)"
Select-String $log -Pattern 'Error:|P5 open|P5 verified|P6 scene|P6 distance|G32 complete|LogExit: Exiting'|Select-Object -Last 10 -ExpandProperty Line
if($p.ExitCode -or !(Select-String $log -Pattern 'LogExit: Exiting') -or (Select-String $log -Pattern 'Error:')){throw "Inspect $log"}
