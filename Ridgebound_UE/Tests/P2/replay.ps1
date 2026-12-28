param([Parameter(Mandatory)][string]$Out)
# Run in an x64 Developer PowerShell for VS, with Node on PATH.
$ErrorActionPreference='Stop'
$Out=[IO.Path]::GetFullPath($Out)
if(Test-Path $Out){throw 'Use a new directory for evidence'}
New-Item -ItemType Directory $Out | Out-Null
Push-Location "$PSScriptRoot\..\.."
try {
 $bin=Join-Path $PWD 'Intermediate\P2'
 New-Item -Force -ItemType Directory $bin | Out-Null
 foreach($test in @('checks','experiment','contacts')){
  $cpp=if($test -eq 'contacts'){'Tests\contacts.cpp'}else{"Tests\P2\$test.cpp"}
  & cl /nologo /O2 /std:c++17 /EHsc /ISource\Ridgebound\Sim $cpp "/Fo:$bin\$test.obj" "/Fe:$bin\$test.exe"
  if($LASTEXITCODE){throw "Failed to build $test"}
  $params=@()
  if($test -eq 'experiment'){$params+=Join-Path $Out 'Recovery.csv'}
  & "$bin\$test.exe" @params | Tee-Object "$Out\$test.txt"
  if($LASTEXITCODE){throw "Failed $test"}
 }
 & node Tests/P2/migrate.cjs | Tee-Object "$Out\migration.txt"
 if($LASTEXITCODE){throw 'Migration failed'}
} finally {Pop-Location}
