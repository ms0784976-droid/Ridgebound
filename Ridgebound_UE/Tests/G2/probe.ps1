# Run from a Developer PowerShell for VS x64. The source terrains are read-only.
$ErrorActionPreference='Stop'
Push-Location "$PSScriptRoot\..\.."
try {
 New-Item -Force -ItemType Directory Intermediate|Out-Null
 & cl /nologo /O2 /std:c++17 /EHsc /ISource\Ridgebound\Sim Tests\G2\corridor.cpp /Fo:Intermediate\corridor.obj /Fe:Intermediate\corridor.exe
 if($LASTEXITCODE){throw 'G2 probe build failed'}
 & .\Intermediate\corridor.exe > Intermediate\corridor.csv 2> Intermediate\vertices.txt
 if($LASTEXITCODE){throw 'G2 corridor probe failed'}
 Get-Content Intermediate\vertices.txt
} finally {Pop-Location}
