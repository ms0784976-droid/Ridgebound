# VS x64 developer shell. Run before deployment; no regeneration of project assets.
param([string]$Python,[string]$Stage,[switch]$Geometry)
$ErrorActionPreference='Stop'
$u=(Resolve-Path "$PSScriptRoot\..\..").Path
Push-Location $u
try{
 if(!$Geometry){
  & $Python Tests/P42/sim.py
  if($LASTEXITCODE){throw 'Demo simulation generation failed'}
 }
 else{
  & $Python Tests/P42/probe.py $Stage
  if($LASTEXITCODE){throw 'Stage mismatch'}
 }
 Push-Location Intermediate/P42
 try{
  if($Geometry){
   & cl.exe /nologo /O2 /std:c++17 /EHsc /ISim check.cpp
   if($LASTEXITCODE){throw 'Surface check compile'}
   & .\check.exe > Patch.csv
   if($LASTEXITCODE){throw 'Surface check'}
  }else{
   foreach($test in 'course','regression','bog'){
    $suite=if($test -eq 'bog'){'P42'}else{'P41'}
    $output=if($test -eq 'course'){'course.txt'}elseif($test -eq 'regression'){'checks.csv'}else{'bog.csv'}
    & cl.exe /nologo /O2 /std:c++17 /EHsc /ISim "..\..\Tests\$suite\$test.cpp"
    if($LASTEXITCODE){throw "Failed to build $test"}
    & ".\$test.exe" > $output
    if($LASTEXITCODE){throw "Failed $test"}
   }
  }
 }finally{Pop-Location}
}finally{Pop-Location}
