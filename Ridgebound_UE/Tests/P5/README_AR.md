# تشغيل وبناء P5

ابدأ من Ridgebound_UE في Developer PowerShell 7 x64. يلزم VS 2022 وUnreal 5.8 وPython مع NumPy وPillow وNode. يعتمد البناء على مشروع P4.3 المحلي بمحتوى P4.2 وP4.3 المولّد. لا تكفي نسخة Git وحدها. اختر مجلداً جديداً واستخدم نسخة عمل نظيفة قبل إعادة إنشاء Intermediate/P5. لا تشغّل الاختبارات على ملفات حفظ اللعب.

~~~powershell
$py=(Get-Command python).Source
$h='D:\Ridgebound_P43_45d0b52'
$b='D:\Ridgebound_P5_Replay'
$out='Evidence/P5Replay'
if((Test-Path $b) -or (Test-Path $out)){throw 'Use fresh paths'}
& $py Tests/regress_all.py "$out/before"
if($LASTEXITCODE){throw 'baseline'}
& $py Tests/P5/core.py
if($LASTEXITCODE){throw 'simulation'}
Push-Location Intermediate/P5
try{
 foreach($case in 'P5\contract','P41\regression'){
  $name=Split-Path $case -Leaf
  & cl.exe /nologo /O2 /std:c++17 /EHsc /utf-8 /ISim /I. "..\..\Tests\$case.cpp"
  if($LASTEXITCODE){throw 'compile'}
  $file=if($name -eq 'contract'){'contract.csv'}else{'checks.csv'}
  & ".\$name.exe" > $file
  if($LASTEXITCODE){throw $case}
 }
}finally{Pop-Location}
.\Tests\P5\build.ps1 -Fresh -Stage $b -Base $h -Python $py
& $py Tests/regress_all.py "$out/after"
if($LASTEXITCODE){throw 'regression'}
foreach($job in 0,1,2){
 $car=@(8,0,10)[$job]
 $extra=@()
 if($job -eq 1){$extra=@('-English','-Blue')}
 foreach($phase in 'Drive','Resume','Verify'){
  & powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File Tests/P5/run.ps1 -Stage $b -Contract $job -Vehicle $car -ProofRun 2 -Phase $phase @extra
  if($LASTEXITCODE){throw $phase}
 }
}
& $py Tests/P5/check_saves.py $b 2 --clone 3
if($LASTEXITCODE){throw 'fixture'}
.\Tests\P5\run.ps1 -Stage $b -Contract 0 -Vehicle 8 -ProofRun 3 -Phase Verify
.\Tests\P5\run.ps1 -Stage $b -Measure -Contract 0
& $py Tests/P43/analyze.py $b "$out/High" P5Drive_0_High
~~~

تستعمل جولات التحقق أسماء P5_Test منفصلة، وتكتب صوراً داخل Saved/Proof2. كل جولة تنفذ 12 خطوة ثابتة لكل إطار باستخدام دواسة ومقود وفرامل وونش. لا تستخدم قياس الوقت الحقيقي في هذه الجولات. في وضع Measure تعمل حلقة القيادة بزمن الإطار الفعلي ولا تكتب حفظاً. يستعمل المحلل اسم ascent للمقطع عند 1750 م وهو موضع مستنقع Blackpine.

لفحص التسجيل المحلي عند جمعه، يشغّل evidence.py مع مسار المشروع ورقم الجولة بعد حفظ أحداث before وafter. يجمع الأدلة تحت Evidence/P5، فشغّله في نسخة عمل منفصلة عند التكرار. يشغّل node Tests/P5/gallery.cjs اختبار التنقل في المعرض. يُشغّل اختبار المحرر باسم Ridgebound.Blackpine.Acceptance عبر NullRHI.

للتجربة اليدوية شغّل أحد ملفات Play_P5 أو استخدم run.ps1 مع ‎-Vehicle و‎-Contract دون ProofRun أو Measure. عند غياب Contract يبحث المشغّل عن آخر عقد لهذه المركبة بحسب وقت تعديل ملفات الحفظ الفعلية. ‎-Fast يخفف الظلال ويعطل AO وSSR العام. لا تُنقل ملفات حفظ مراحل التحقق السابقة إلى P5.
