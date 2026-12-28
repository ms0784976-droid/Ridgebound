# إعادة قياس G3.1 في Unreal

افتح Developer PowerShell x64 لـ VS 2022 من Ridgebound_UE. تحتاج إلى نسخة مصادر نظيفة وUE 5.8 ومجلد Content المحلي المولّد سابقاً المتضمن Summit وإطاراته ومواد الموطن، وإلى Python مع NumPy وPillow وNode. اختر مجلد مرحلة جديداً. لا تعِد استعمال المرحلة التي تحتفظ بصور القياس.

```powershell
$py=(Get-Command python).Source
$q='D:\Ridgebound_Replay_G31'
& $py Tests/regress_all.py Evidence/G31Replay/before
if($LASTEXITCODE){throw 'Regression failed'}
.\Tests\G31\replay.ps1 -Stage $q -Python $py -Content 'D:\Ridgebound_G3_4e33248\Content'
& $py Tests/regress_all.py Evidence/G31Replay/after
if($LASTEXITCODE){throw 'Regression failed'}
```

ينشئ replay.ps1 نسخة G3 مرجعية أولاً، ويختبرها ثم يبني G3.1 في النسخة نفسها. يحفظ الناتج في Saved/G31Results داخل المرحلة، مع الآثار في جذرها. كل تشغيل يتطلب اسماً جديداً. يسمح تشغيل run.ps1 وحده بعد البناء بالتقاط اختبار إضافي. مثال للخريطة الأولى

```powershell
.\Tests\G31\run.ps1 -Stage $q -Map 0 -Profile HighFast -Percent 100 -Cycles 8 -Label BExtra
```

يفرض G3Drive قيادة آلية بخطوتين لكل إطار. لا تستخدم نسخة المختبر للعب الحر أو للحفظ. تستخدم المواد خامات المشروع المحلية، وتخضع لقيود سجل أصولها. لا تستعمل أدوات التوليد فوق Content أصلي. لم يُضف تنزيل أو اعتماد خارجي.
