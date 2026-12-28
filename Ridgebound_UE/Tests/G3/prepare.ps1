# Create a fresh lab from committed sources and an already generated local Content directory.
param([Parameter(Mandatory)][string]$Stage,[Parameter(Mandatory)][string]$Content,
      [Parameter(Mandatory)][string]$Python)
$ErrorActionPreference='Stop'
$u=(Resolve-Path "$PSScriptRoot\..\..").Path
if(Test-Path $Stage){throw 'Select a fresh G3 lab'}
$Content=(Resolve-Path $Content).Path
if(!(Test-Path "$Content\S5Drive\Summit.rbm") -or !(Test-Path "$Content\Ridgebound\Fleet\Summit\M_S5_Pneumatic.uasset")){throw 'Generate the Summit and habitat assets first'}
New-Item -ItemType Directory "$Stage\Intermediate","$Stage\Saved\G3" | Out-Null
& $Python -c "import tarfile,subprocess,sys; p=subprocess.Popen(['git','-C',sys.argv[1],'archive','HEAD','Source','Config','Ridgebound.uproject'],stdout=subprocess.PIPE); tarfile.open(fileobj=p.stdout,mode='r|').extractall(sys.argv[2],filter='data');sys.exit(p.wait())" $u $Stage
if($LASTEXITCODE){throw 'Archive failed'}
robocopy $Content "$Stage\Content" /E /R:1 /W:1 /NFL /NDL /NJH /NJS
if($LASTEXITCODE -ge 8){throw 'Content staging failed'}
foreach($region in 'Blackpine','Whitefall'){
 Copy-Item "$u\Worlds\$region\$region.r16" "$Stage\Saved\G3"
}
& "$PSScriptRoot\build.ps1" -Stage $Stage -Python $Python
