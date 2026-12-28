# Run from a VS x64 developer shell on a clean checkout, using a new stage.
param([Parameter(Mandatory)][string]$Stage,
      [Parameter(Mandatory)][string]$Content,
      [Parameter(Mandatory)][string]$Python)
$ErrorActionPreference='Stop'
Push-Location "$PSScriptRoot\..\.."
try {
    $Stage=[IO.Path]::GetFullPath($Stage)
    $dest="$Stage\Saved\G31Results"
    & .\Tests\G3\prepare.ps1 -Stage $Stage -Content $Content -Python $Python
    New-Item -ItemType Directory $dest | Out-Null
    $names=[Collections.Generic.List[string]]::new()
    function Invoke-RidgeMeasurement([string]$Label,[string]$Profile='High',[int]$Cycles=1,[int]$Percent=100){
        & .\Tests\G31\run.ps1 -Stage $Stage -Label $Label -Map ([int]($Label[0] -eq 'W')) -Profile $Profile -Cycles $Cycles -Percent $Percent
        $names.Add($Label)
    }
    Invoke-RidgeMeasurement BReference Reference
    Invoke-RidgeMeasurement BAA AA
    Invoke-RidgeMeasurement BProfile
    Invoke-RidgeMeasurement WReference Reference
    & .\Tests\G31\build.ps1 -Stage $Stage -Python $Python
    Invoke-RidgeMeasurement BNative
    Invoke-RidgeMeasurement WNative
    Invoke-RidgeMeasurement BLong High 8
    Invoke-RidgeMeasurement WLong High 8
    Invoke-RidgeMeasurement BHigh60 High60 8
    Invoke-RidgeMeasurement BFast HighFast 8
    Invoke-RidgeMeasurement BScale High 8 95
    & $Python Tests/G31/probe.py $Stage
    if($LASTEXITCODE){throw 'Stage integrity failed'}
    & cl.exe /nologo /O2 /std:c++17 /EHsc /ISource\Ridgebound\Sim Intermediate\G3Probe\check.cpp /Fo:Intermediate\G3Probe\check.obj /Fe:Intermediate\G3Probe\check.exe
    if($LASTEXITCODE){throw 'Probe compilation failed'}
    & .\Intermediate\G3Probe\check.exe > "$dest\Patch.csv"
    if($LASTEXITCODE){throw 'Terrain mismatch'}
    & $Python Tests/G31/analyze.py $Stage $dest @names
    if($LASTEXITCODE){throw 'Replay comparison failed'}
    Copy-Item Evidence/G31/Compare.html $dest
} finally {
    Pop-Location
}
