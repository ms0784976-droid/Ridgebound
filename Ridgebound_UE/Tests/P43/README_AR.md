# تجربة Whitefall P4.3

نفّذ من Ridgebound_UE في Developer PowerShell 7 x64 مع VS 2022 وUnreal 5.8 وPython مع NumPy وPillow وNode. تحتاج إلى مشروع P4.2 المعزول بمواد G31 وملفات Content المولّدة. انسخ أي تعديلات يدوية في Intermediate/P43 قبل التشغيل. استعمل مجلد تجربة جديداً ولا تحدد أصل P4.2 هدفاً للبناء.

~~~powershell
$ErrorActionPreference='Stop'
$py=(Get-Command python).Source
$h='D:\Ridgebound_P43_Replay'
$z='D:\Ridgebound_P42_3dfb548'
$out='Evidence/P43Replay'
if((Test-Path $h) -or (Test-Path $out)){throw 'Use fresh destinations'}
& $py Tests/regress_all.py "$out/before"
if($LASTEXITCODE){throw 'baseline'}
& $py Tests/P43/sim.py
if($LASTEXITCODE){throw 'simulation'}
Push-Location Intermediate/P43
try {
 foreach($file in 'course.cpp','..\..\Tests\P41\regression.cpp','..\..\Tests\P43\profile.cpp'){
  $name=[IO.Path]::GetFileNameWithoutExtension($file)
  & cl.exe /nologo /O2 /EHsc /std:c++17 /ISim $file
  if($LASTEXITCODE){throw $name}
  $target=@{course='course.txt';regression='checks.csv';profile='profile.csv'}[$name]
  & ".\$name.exe" > $target
  if($LASTEXITCODE){throw $name}
 }
}finally{Pop-Location}
.\Tests\P43\build.ps1 -Fresh -Base $z -Stage $h -Python $py
& $py Tests/P43/probe.py $h
if($LASTEXITCODE){throw 'stage mismatch'}
& cl.exe /nologo /O2 /EHsc /std:c++17 /IIntermediate\P43\Sim Intermediate\P43\check.cpp /Fo:Intermediate\P43\check.obj /Fe:Intermediate\P43\check.exe
if($LASTEXITCODE){throw 'compile probe'}
& .\Intermediate\P43\check.exe > Intermediate/P43/Patch.csv
if($LASTEXITCODE){throw 'geometry'}
.\Tests\P43\run.ps1 -Stage $h -Label SnowShots -Photos
.\Tests\P43\run.ps1 -Stage $h -Label High43 -High
& $py Tests/P43/analyze.py $h $out High43
if($LASTEXITCODE){throw 'metrics'}
.\Tests\P43\run.ps1 -Stage $h -Label Camera -CameraCheck
.\Tests\P43\run.ps1 -Stage $h -Label Larch -Seconds 15 -Vehicle 10
.\Tests\P43\run.ps1 -Stage $h -Label Asterion -Seconds 15 -Vehicle 0
& $py Tests/regress_all.py "$out/after"
if($LASTEXITCODE){throw 'regression'}
~~~

للتشغيل اليدوي احذف Label واستعمل رقم المركبة 8 أو 0 أو 10. أضف ‎-High لتفعيل AO وSSR. تحفظ اللعبة تقدمها داخل مجلد المشروع الجديد. الفحص الآلي في Unreal هو Ridgebound.Blackpine.Acceptance الموروث من المشروع الأم. افحص أدلة الإصدار الحالي عبر python Tests/P43/verify.py وnode Tests/P43/check_compare.cjs.

الملفات في Saved/P43 تحمل شبكة الارتفاع وقناع الليونة. تُقرأ كل عينة من R16 بمقياس الممر 225، وتبقى تضاريس ما بين العينات من الدالة التحليلية المشتركة. المخطط profile.csv يأخذ نقطة عند كل متر على المحور الطولي. يحسب grade20Pct فرق الارتفاع على آخر 20 خطوة مقسوماً على مجموع المسافات الأفقية الفعلية. ترتيب surface يتبع Bed في Sim، والقيمة 5 للثلج. اللقطات تحت Saved/Final43. أبقينا وسم P41 في سجل بث البلاطات وG32 في سجل الإطارات لتوافق المحلل.
