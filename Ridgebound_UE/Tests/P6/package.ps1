param([string]$Stage,[string]$Base,[string]$Python,[ValidateSet('Development','Shipping')][string]$Mode='Development',[string]$Label='Dev',[switch]$OnlyBuild,[switch]$OnlyStage,[string]$Engine='C:\Program Files\Epic Games\UE_5.8\Engine')
$ErrorActionPreference='Stop'
if(!(Test-Path "$Stage\Content\P43\Whitefall.r16") -or (Test-Path "$Stage\.git") -or $Label -notmatch '^\w+$'){throw 'Use the standalone P6 stage and a new label'}
$env:TMP=$env:TEMP="$Stage\Intermediate"
$env:UE_LOGS="$Stage\Logs\Automation"
$env:DOTNET_CLI_HOME="$Stage\Intermediate"
$archive="$Stage\Releases\$Label"
if(Test-Path $archive){throw 'Do not overwrite the previous release'}
if(!$OnlyStage){
 & $Python "$PSScriptRoot\stage.py" $Base $Stage
 if($LASTEXITCODE){throw 'Preparation failed'}
 if(!(Test-Path "$Stage\Content\Distance")){
  & $Python "$PSScriptRoot\lod.py" "$Base\Content\S5Drive" "$Stage\Content\Distance"
  if($LASTEXITCODE){throw 'LOD build failed'}
 }
 $log="$Stage\Logs\Build$Label.log"
 & "$Engine\Build\BatchFiles\Build.bat" Ridgebound Win64 $Mode "-Project=$Stage\Ridgebound.uproject" -WaitMutex -MaxParallelActions=1 -NoUBA -NoPCH *> $log
 Get-Content $log -Tail 6
 if($LASTEXITCODE){throw 'Game build failed'}
}
if($OnlyBuild){return}
if(!(Select-String "$Stage\Logs\LocalCook.log" -Pattern 'Success - 0 error')){throw 'Finish the cook first'}
$ini="$Stage/Config/DefaultEngine.ini"
$cfg=Get-Content $ini -Raw
$cfg.Replace("r.PSOPrecaching=1","r.PSOPrecaching=0") | Set-Content $ini
$log="$Stage\Logs\Archive$Label.log"
& "$Engine\Build\BatchFiles\RunUAT.bat" -nocompile -nocompileuat BuildCookRun "-project=$Stage\Ridgebound.uproject" -noP4 -unattended -platform=Win64 "-clientconfig=$Mode" -target=Ridgebound -map=/Engine/Maps/Entry -skipbuild -skipbuildeditor -skipcook -stage -pak -skipiostore -nodebuginfo -package -archive "-archivedirectory=$archive" -utf8output *> $log
Get-Content $log -Tail 9
if($LASTEXITCODE -or !(Test-Path "$archive\Windows\Ridgebound.exe")){throw "Archive failed. Read $log"}
