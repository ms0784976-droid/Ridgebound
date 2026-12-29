# إعادة تجربة Blackpine P4.2

الاختصارات في Ridgebound_UE تستخدم نسخة التطوير على D:\Ridgebound_P42_3dfb548. تحتاج إلى Unreal 5.8 والأصول المحلية المولدة. يعمل التشغيل دون Label بملء الشاشة ويطلب 1920×1080. يحمل كل مجلد مشروع ملفات حفظ مستقلة. لا تنقل حفظ P4.1 إلى مجلد التجربة. أضف ‎-High لتفعيل AO وSSR وفق إعداد High المعدّل في run.ps1. الإعداد الافتراضي HighFast هو مرجع P4.1.

## البناء المعزول

استخدم Developer PowerShell x64 مع PowerShell 7 وVS 2022 وPython مع Pillow وNumPy وNode. ابدأ من Ridgebound_UE في نسخة عمل نظيفة. احتفظ بملفات P4.1 وContent المحلية. تُعاد كتابة مخرجات Intermediate وملفات المرحلة المعزولة عند البناء. استعمل مساراً جديداً وأوقف التنفيذ عند أول خطأ. تحتاج مواد P4.1 وBlackpine المتولدة محلياً خارج Git.

~~~powershell
$ErrorActionPreference='Stop'
$py=(Get-Command python).Source
$h='D:\Ridgebound_P42_Replay'
$z='D:\Ridgebound_P41_7f1dbc8'
$out='Evidence/P42Replay'
if((Test-Path $h) -or (Test-Path $out)){throw 'Select fresh output paths'}
& $py Tests/regress_all.py "$out/before"
if($LASTEXITCODE){throw 'baseline'}
if(!(Test-Path Intermediate/P41)){
 New-Item -ItemType Directory Intermediate/P41
 Copy-Item Evidence/P41/Inputs/* Intermediate/P41/
}
.\Tests\P42\verify.ps1 -Python $py
.\Tests\G3\prepare.ps1 -Stage $h -Content "$z\Content" -Python $py
New-Item -ItemType Directory "$h\Saved\P41","$h\Saved\P42"
.\Tests\P42\build.ps1 -Stage $h -Python $py
.\Tests\P42\verify.ps1 -Python $py -Stage $h -Geometry
.\Tests\P42\run.ps1 -Stage $h -Label Photos -Photos
.\Tests\P42\run.ps1 -Stage $h -Label Drive42
& $py Tests/P41/analyze.py $h $out Drive42
if($LASTEXITCODE){throw 'metrics'}
.\Tests\P42\run.ps1 -Stage $h -Label High42 -High
& $py Tests/P42/analyze_high.py $h "$out/High" High42
if($LASTEXITCODE){throw 'High metrics'}
.\Tests\P42\run.ps1 -Stage $h -Label Camera -CameraCheck
.\Tests\P42\run.ps1 -Stage $h -Label Asterion -Vehicle 0 -Seconds 15
.\Tests\P42\run.ps1 -Stage $h -Label Larch -Vehicle 10 -Seconds 15
& $py Tests/regress_all.py "$out/after"
if($LASTEXITCODE){throw 'regression'}
~~~

يستعمل verify.ps1 مولد المسارين واختبارات P4.1 نفسها، ثم bog.cpp. ملفات الارتفاع والوحل ونتائج القيادة في Intermediate/P42. يقرأ Unreal الحقلين من Saved/P41 داخل المشروع الجديد، والصور في Saved/Review42. لتكرار قياس الوحل القديم انسخ Source/Ridgebound/Sim من مشروع P4.1 المعزول ومحتويات Evidence/P41/Inputs إلى دليل مؤقت، ثم جمّع bog.cpp من هناك باستخدام cl /O2 /std:c++17 /EHsc /ISim وشغّل bog.exe. يختبر probe.py تطابق ملفات المحاكاة والحقلين بايتاً ببايت قبل قياس البلاطات.

إذا توقف MSVC عند قراءة SharedPCH كما حصل على جهاز الاختبار، أوقف عملية البناء المعنية قبل إعادة المحاولة. بعد توليد ملفات الاستجابة بواسطة UBT أعد تجميع الملفات المتأثرة وحدها من Engine/Source، ثم أعد الربط وتوليد المواد.

~~~powershell
$engine='C:\Program Files\Epic Games\UE_5.8\Engine'
$path="$h\Intermediate\Build\Win64\x64\UnrealEditor\Development\Ridgebound"
Push-Location "$engine\Source"
try {
 foreach($unit in 'Module.Ridgebound.gen','Trail','TrailHUD','TrailTests'){
  & cl.exe "@$path\$unit.cpp.obj.rsp" /Y-
  if($LASTEXITCODE){throw $unit}
 }
 & "$engine\Build\BatchFiles\Build.bat" RidgeboundEditor Win64 Development "-Project=$h\Ridgebound.uproject" -WaitMutex -MaxParallelActions=1 -NoUBA
 if($LASTEXITCODE){throw 'link'}
}finally{Pop-Location}
.\Tests\P42\build.ps1 -Stage $h -Python $py -MaterialsOnly
~~~

لفحص الأدلة المرفقة شغّل python Tests/P42/verify.py وnode Tests/P42/check_compare.cjs. قياسات القيادة تتم عبر RenderOffscreen وتُسجّل الإطارات في Saved باسم Label. تحتاج كل جولة إلى اسم جديد. تتحقق أداة التحليل من حلقتين كاملتين على HighFast. اختبارات الثواني القصيرة تؤكد بدء التشغيل فقط.
