# إعادة قياس G3

من جذر Ridgebound_UE استخدم Developer PowerShell لـ VS x64. اختر مجلد مرحلة غير موجود على قرص واسع، ومرّر مصدر Content المحلي الذي أنشأته أدوات اللعبة ويضم مواد الإطارات. يحتاج Python إلى NumPy وPillow. استعمل نسخة الشيفرة الموافقة للفرع مع مصدر الأصول نفسه. لا تُعد توليد التضاريس.

```powershell
$stage='D:\Ridgebound_G3_replay'
$python=(Get-Command python).Source
.\Tests\G3\prepare.ps1 -Stage $stage -Content 'D:\Ridgebound_Tires01\Content' -Python $python
& $python Tests/G3/check_patch.py $stage
cl /nologo /O2 /std:c++17 /EHsc /ISource\Ridgebound\Sim Intermediate\G3Probe\check.cpp /Fo:Intermediate\G3Probe\check.obj /Fe:Intermediate\G3Probe\check.exe
$results='Evidence/G3/replay'
New-Item -ItemType Directory $results -ErrorAction Stop
& .\Intermediate\G3Probe\check.exe > "$results/FullProbe.csv"
if($LASTEXITCODE){throw 'Patch failed'}
$labels='BHS3','BHC3','WHC3','WHS3','BMS3','WMS3'
foreach($id in $labels){
 .\Tests\G3\run.ps1 -Stage $stage -Label $id -Map ([int]($id[0] -eq 'W')) -Quality (1+[int]($id[1] -eq 'H')) -Stitched:($id[2] -eq 'S')
}
& $python Tests/G3/analyze.py $stage $labels --out $results
```

يقرأ برنامج التحليل صور Unreal وملفات CSV ويشترط تطابق سلسلة الموضع والسرعة والغوص والماء المسجلة لكل خريطة، مع مطابقة مثلثات الرقعة لفحص C++. افتح ملفات utrace من جذر مجلد المرحلة في Unreal Insights. كل تشغيل له اسم مستقل. يحتفظ المجلد الأصلي بنتائجه. لم تُجرّب إعادة إنشاء المرحلة بالطريقة المختصرة في prepare.ps1 من الصفر بعد تجميع خطوات التشغيل الأصلية فيه.
