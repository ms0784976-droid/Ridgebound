param([Parameter(Mandatory)][string]$Out)
$ErrorActionPreference='Stop'
$Out=[IO.Path]::GetFullPath($Out)
if(Test-Path $Out){throw 'Choose a new P3 evidence directory'}
New-Item -ItemType Directory $Out | Out-Null
Push-Location "$PSScriptRoot\..\.."
try {
 $bin=Join-Path $PWD 'Intermediate\P3'
 New-Item -Force -ItemType Directory $bin|Out-Null
 foreach($test in 'sweep','yard','crash'){
  & cl /nologo /O2 /std:c++17 /EHsc /ISource\Ridgebound\Sim "Tests\P3\$test.cpp" "/Fo:$bin\$test.obj" "/Fe:$bin\$test.exe"
  if($LASTEXITCODE){throw "Build failed $test"}
  & "$bin\$test.exe" | Set-Content "$Out\$test.csv"
  if($LASTEXITCODE){throw "Run failed $test"}
 }
 $rows=Import-Csv "$Out\crash.csv"
 if($rows.Count -ne 60 -or ($rows|Group-Object id,material,inputKmh).Count -ne 60){throw 'Missing cases'}
 & .\Tests\P2\replay.ps1 -Out "$Out\Legacy"
} finally {Pop-Location}
