# إعادة اختبار القيادة المتصلة

من مجلد Ridgebound_UE افتح Developer PowerShell لمعمارية x64 مع UE 5.8 وPython مجهّز بـ NumPy وPillow وNode. استخدم مجلداً جديداً ومصدر Content المحلي المولّد في G3.1. يحتفظ المشروع التجريبي بحفظ مستقل في Saved ولا ينقل حفظ النسخة السابقة.

```powershell
$py=(Get-Command python).Source
$v='D:\Ridgebound_G32_Replay'
$out='Evidence/G32Replay'
& $py Tests/regress_all.py "$out/before"
if($LASTEXITCODE){throw 'baseline'}
.\Tests\G3\prepare.ps1 -Stage $v -Content 'D:\Ridgebound_G31_bf30c7e\Content' -Python $py
.\Tests\G32\build.ps1 -Stage $v -Python $py
.\Tests\G32\run.ps1 -Stage $v -Map 0 -Label BDrive
.\Tests\G32\run.ps1 -Stage $v -Map 1 -Label WDrive
& $py Tests/G32/analyze.py $v $out BDrive WDrive
if($LASTEXITCODE){throw 'telemetry'}
& $py Tests/G32/probe.py $v
if($LASTEXITCODE){throw 'probe'}
cl /nologo /O2 /std:c++17 /EHsc /ISource\Ridgebound\Sim Intermediate\G3Probe\check.cpp /Fo:Intermediate\G3Probe\check.obj /Fe:Intermediate\G3Probe\check.exe
if($LASTEXITCODE){throw 'compile'}
.\Intermediate\G3Probe\check.exe > "$out/Patch.csv"
if($LASTEXITCODE){throw 'terrain'}
& $py Tests/G32/summary.py $out
if($LASTEXITCODE){throw 'validation'}
& $py Tests/regress_all.py "$out/after"
if($LASTEXITCODE){throw 'regression'}
```

للقيادة اليدوية شغّل run.ps1 بلا Label مع Map يساوي 0 أو 1. يستخدم الاختبار الآلي Label ويقود من المنشرة إلى التسليم عبر المخاضة. يمنع التحميل والحفظ في وضع القياس فقط. يستخدم الاختبار نفس المحاكاة ويدخل دواسات وتوجيهاً وونشاً عبر Drive. يعيد بدء مهمة بعد اكتمال التسليم. لا يقيس زمن ضغطات المستخدم أو واقعية إمساك عجلة تحكم.

يمكن اختبار الكاميرا باستخدام ‎-CameraCheck -Label Camera0. انسخ الصور من Saved/CameraCheck قبل تشغيل خريطة أخرى. لا تشغّل إلا نسخة واحدة أثناء القياس. لا تنقل الأصول إلى المستودع. لتحضير مصدر Content آخر راجع Tests/G31/README_AR.md.
