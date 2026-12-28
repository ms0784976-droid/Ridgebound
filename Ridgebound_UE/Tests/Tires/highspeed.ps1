$ErrorActionPreference='Stop'
$src=Get-Content Tests\P3\crash.cpp -Raw
$extra=$src.Replace('{5,10,20,30,50}','{80,98}')
if($src -eq $extra){throw 'Check P3 speed list'}
$extra | Set-Content Intermediate\TireSpeed.cpp
cl /nologo /O2 /std:c++17 /EHsc /ISource\Ridgebound\Sim Intermediate\TireSpeed.cpp /Fo:Intermediate\TireSpeed.obj /Fe:Intermediate\TireSpeed.exe
if($LASTEXITCODE){throw 'Compile failed'}
$rows=& .\Intermediate\TireSpeed.exe
if($LASTEXITCODE -or $rows.Count -ne 25){throw 'Incomplete speed trials'}
$rows|Set-Content Evidence\Tires\HighSpeed.csv
