# VS x64 developer shell. Run before deployment; no regeneration of project assets.
param([string]$Python,[string]$Stage,[switch]$Geometry)
$ErrorActionPreference='Stop'
$u=(Resolve-Path "$PSScriptRoot\..\..").Path
Push-Location $u
try{
 if(!$Geometry){
  & $Python Tests/P41/sim.py
  if($LASTEXITCODE){throw 'Demo simulation generation failed'}
  & $Python Tests/P41/automation.py
  if($LASTEXITCODE){throw 'Test generation failed'}
 }
 else{
  & $Python Tests/P41/probe.py $Stage
  if($LASTEXITCODE){throw 'Stage mismatch'}
 }
 Push-Location Intermediate/P41
 try{
  if($Geometry){
   & cl.exe /nologo /O2 /std:c++17 /EHsc /ISim check.cpp
   if($LASTEXITCODE){throw 'Surface check compile'}
   & .\check.exe > Patch.csv
   if($LASTEXITCODE){throw 'Surface check'}
  }else{
   foreach($test in 'course','regression'){
    & cl.exe /nologo /O2 /std:c++17 /EHsc /ISim "..\..\Tests\P41\$test.cpp"
    if($LASTEXITCODE){throw "Failed to build $test"}
    & ".\$test.exe" > "$test.txt"
    if($LASTEXITCODE){throw "Failed $test"}
   }
  }
 }finally{Pop-Location}
}finally{Pop-Location}
