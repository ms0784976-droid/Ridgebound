# Blackpine P4.1

هذه نسخة تطوير منفصلة لممر Blackpine فقط. اختر مجلداً جديداً للاختبار ولا توجّه أدوات البناء إلى مشروعك الرئيسي. يلزم Developer PowerShell x64 مع VS 2022 وUnreal 5.8 وPython 3 مع NumPy وPillow وNode ومجلد Content المحلي من G3.2. نفّذ من Ridgebound_UE.

```powershell
$py=(Get-Command python).Source
$z='D:\Ridgebound_P41_Replay'
$v='D:\Ridgebound_G32_06d6730'
$out='Evidence/P41Replay'
& $py Tests/regress_all.py "$out/before"
if($LASTEXITCODE){throw 'baseline'}
.\Tests\P41\verify.ps1 -Python $py
.\Tests\G3\prepare.ps1 -Stage $z -Content "$v\Content" -Python $py
New-Item -ItemType Directory "$z\Saved\P41" -ErrorAction Stop
.\Tests\P41\build.ps1 -Stage $z -Python $py
.\Tests\P41\verify.ps1 -Python $py -Geometry -Stage $z
.\Tests\P41\run.ps1 -Stage $z -Photos -Label Photos
.\Tests\P41\run.ps1 -Stage $z -Label HighDrive
& $py Tests/P41/analyze.py $z $out
if($LASTEXITCODE){throw 'drive'}
.\Tests\P41\run.ps1 -Stage $z -Label Camera -CameraCheck
& $py Tests/regress_all.py "$out/after"
if($LASTEXITCODE){throw 'regression'}
```

لتشغيل القيادة الحرة استخدم run.ps1 مع ‎-Stage و‎-Vehicle بقيمة 8 أو 0 أو 10 دون Label. اختصارات اللعب المرفقة تشير إلى D:\Ridgebound_P41_7f1dbc8. اختبارات القيادة الآلية تستخدم Label جديداً دائماً وتمنع كتابة الحفظ. أما التشغيل اليدوي فيحفظ داخل المشروع التجريبي. لا تنسخ ملفات الحفظ إلى نسخة أخرى.

يولّد course.cpp حقلي الارتفاع والوحل في Intermediate/P41 من دوال المشروع ويفحص عبور المركبات والحواجز والحفظ. تقرأ نسخة Unreal الملفات من Saved/P41. يطابق probe.py ملفات المرحلة قبل فحص البلاطات. يمدد automation.py نهاية الطريق ومسافة مسح المشهد والمهلة بالنسبة نفسها تقريباً، ويحتفظ بشروط اختبار التسليم والحمولة والبوابات والحفظ. لا يعدّل اختبارات الشجرة الأصلية.

تُحفظ الصور في Saved/FinalPhotos. لا تعِد إنشاء Graph.py أو مواد المرحلة فوق أصول يدوية. المواد مشتقة من خامات المشروع. لتحصل على مرجع قبل التوسعة استخدم Tests/G31/run.ps1 مع ‎-Stage $v -Profile HighFast -Map 0 -Label P41Reference. المقارنة التفاعلية في Evidence/P41 وشيفرة فحصها check_compare.cjs.
