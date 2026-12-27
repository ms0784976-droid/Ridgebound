> هذا سجل النسخة السابقة 0.4.0. لقيادة Asterion S5 وقراءة نتائج اختبارات الإصدار 02 راجع [دليل التجربة](../START_HERE_AR.html) وملف S5_AR.md في جذر الحزمة.

# بناء رحلة بلاك باين على Windows

الخيار المباشر هو فتح [دليل التشغيل](../START_HERE_AR.html) ثم تشغيل START_UE_5_8.cmd من المستكشف. للأوامر الاختيارية استعمل PowerShell 7 من مجلد `Ridgebound_UE` مع [بيئة C++ المتوافقة مع Unreal Engine 5.8](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine?application_version=5.8). جهّز Visual Studio 2026 أو Visual Studio 2022 بإصدار 17.14 فأحدث مع حزمة تطوير الألعاب بلغة C++ وMSVC وWindows SDK. أغلق المحرر قبل البناء. لا تثبّت الأداة برامج ولا تغيّر سياسة تشغيل السكربتات.

```powershell
.\Tools\Unreal.ps1 Diagnose
.\Tools\Unreal.ps1 Build
.\Tools\Unreal.ps1 Test
.\Tools\Unreal.ps1 Run
.\Tools\Unreal.ps1 Package
```

اختر الأمر المطلوب فقط. يفحص `Diagnose` المسارات المعروفة دون تشغيل المحرر. غياب المادة قبل البناء الأول متوقع. إذا كان المحرك في مسار مختلف أضف إلى أي أمر مثلاً `-EngineRoot 'D:\Epic Games\UE_5.8'` أو عيّن متغير الجلسة `UE_5_8_ROOT`. يسجّل التشخيص ما وجد فعلاً، ويبقى نجاح التجميع هو اختبار توافق الأدوات.

- يبني `Build` هدف `RidgeboundEditor Win64 Development` ثم يشغّل [أمر Python داخل المحرر دون واجهة](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python?application_version=5.8). ينشئ `prepare_material.py` المادة `/Game/Ridgebound/M_Trail` بإضاءة Default Lit ووجهين مع توصيل لون الرؤوس باللون الأساسي. ثم تستورد أداة surfaces.py صور المواد وتُنشئ 17 مادة داخل /Game/Ridgebound/Look06. يحتاج هذا الإجراء إلى PythonScriptPlugin في المحرر فقط. يحافظ على مخطط المادة إذا كانت موجودة. راجع التوصيل يدوياً عند تعديلها.
- يشغّل `Test` اختبارات منطق الرحلة والهندسة داخل محرر دون رسم. يتطلب نجاح الاختبار وجود تقرير تحت `Saved/Acceptance` يعرض حالة ناجحة. اختبر الرسم والقيادة يدوياً كذلك.
- ينفّذ `Run` البناء والتحضير ثم يفتح نافذة اللعب باستخدام `-game` وخريطة `/Engine/Maps/Entry` وينتظر الإغلاق. هذه تجربة تعتمد على المحرر المثبّت.
- ينفّذ `Package` البناء والتحضير ثم [BuildCookRun](https://dev.epicgames.com/documentation/en-us/unreal-engine/build-operations-cooking-packaging-deploying-and-running-projects-in-unreal-engine?application_version=5.8) لإنتاج نسخة تطوير Win64 في مجلد جديد تحت `Saved/Packages`. احرص على تضمين `/Game/Ridgebound` ضمن المجلدات المعدّة للطهي في إعدادات التغليف. احتفظ بكامل مجلد التوزيع عند النقل.

افتح النسخة المستقلة على الجهاز المستهدف وتحقق من ظهور ألوان الشاحنة والطريق، ثم أتمّ رحلة وحمّل الحفظ بعد الخروج. راجع `Saved/Logs` عند الإخفاق. وجود الملف التنفيذي وحده لا يثبت صلاحية اللعب.
