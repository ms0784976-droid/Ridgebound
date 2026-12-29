# P6 | أول نسخة Win64 مستقلة

على الفرع المحلي feature/p6-win64 فوق 2cacb47. ملفات التشغيل في D:/Ridgebound_P6_2cacb47/Releases/Ship/Windows. ابدأ من Play_P6_Summit_K4.cmd. يتوفر Asterion وLarch من المجلد نفسه. تحفظ الاختصارات تحت %LOCALAPPDATA%/RidgeboundP6. تحتاج إلى المجلد كاملاً. [بصمات الملفات وأحجامها](Shipping.sha256.txt). لا رفع خارجي.

## القياس

Windows 11، Core i7-11800H، RAM 16GB، RTX 3050 Ti Laptop 4096 MiB، تعريف 621.47. Unreal 5.8، DX12 SM5، Summit، Blackpine، رسم خارج الشاشة بنسبة 100% دون VSync أو Lumen. لكل تشغيل 10 ثوان إحماء ثم 620 ثانية تشمل توصيلين على الخطين وبداية الثالث. سجّل Tick وقت الجدار لكل إطار وعدادات RHI. الذاكرة UsedLocal تخص العملية. لا تتضمن النتائج زمن بدء التشغيل.

|الجلسة|الإطارات|متوسط FPS|p50 ms|p95 ms|p99 ms|أطول ms|فوق 100 ms|ذروة MiB|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|[P5 High 1440p من المحرر](../P5/High/Metrics.json)|37962|61.23|16.35|17.83|18.36|34.40|0|1383.06|
|[P6 High 1440p Development](High/Metrics.json)|42865|69.14|14.49|15.93|16.45|18.77|0|1213.00|
|[P6 Medium 1080p Development](Medium/Metrics.json)|68343|110.23|9.11|9.96|10.25|18.69|0|954.31|

نجح الهدفان. معدل المحاكاة أثناء القياس 119.999 و120.000 Hz. على High بلغ متوسط المخاضة 61.16 والجسرين 63.93 و65.70 إطاراً/ث. تتضمن [High](High/Frames.csv) و[Medium](Medium/Frames.csv) عينات الإطارات وملفات Sections.csv التفصيل حسب المسافة. تغيّر نوع البناء وجودة الظل والإقصاء معاً، لذلك يصعب عزل مكسب كل تغيير. متوسط الاستدعاءات 667 و591 ومتوسط primitives نحو 2.707 و2.675 مليون. قياس Shipping وWhitefall والجلسات المرئية على الشاشة وUnreal Insights غير مُجرَّب.

## التنفيذ والمقايضات

- تُنشئ [stage.py](../../Tests/P6/stage.py) نسخة مستقلة من مصدر P5. أُدرجت مدخلات R16 والطين في Pak. بقيت النواة والحفظ دون تعديل. أُبقي تجميع النباتات وخُفّضت مسافات إقصاء بعضها. High يستخدم TAA وظل 3 وSSR 1 دون AO، وMedium ظل 2 دون SSR. تضعف ظلال التماس وقد يظهر تبدّل عند البعد.
- [LOD.csv](LOD.csv) و[حدود التبسيط](LOD.json) لثماني مركبات. يبقى المستويان في الذاكرة، وتستبعد عملية الرفع الأوجه الصفرية. يتحول العرض بعد 9.3 م ويعود تحت 8.6 م. تحقق الاختبار من الانتقال البعيد في Summit. لم نقس مكسبه منفرداً. لم نرفع دقة خامات الأسطول القديم.
- صوت إجرائي أصلي من [sound.inl](../../Tests/P6/sound.inl) يستجيب للدوران والحمل والانزلاق والسطح دون تسجيلات خارجية. كان تسجيل النافذة المخفية الأول صامتاً. أعدنا الاختبار مع UnfocusedVolumeMultiplier=1 للعملية فقط. [المزيج](Scenes/RidgeboundMix.wav) ستيريو 48000 Hz لمدة 3.43 ثانية وذروة 0.066 دون قص. الاستماع على السماعات وتقييم المتعة ويد التحكم غير مُجرَّب.

## تحقق قابل للإعادة

من Ridgebound_UE، استخدم PowerShell ومتغيرات Base لمشروع P5 المولّد وStage لمجلد جديد وPython لمفسّر يدعم numpy وPillow. [تعليمات P5](../../Tests/P5/README_AR.md). السجلات الكاملة محلياً في D:/Ridgebound_P6_2cacb47/Logs. [مقتطفات البناء والإخفاقات](Build.txt).

|الاختبار|الأمر أو المدخل|النتيجة|
|---|---|---|
|قبل وبعد|python Tests/regress_all.py Evidence/P6/<new>|0 لكل من [قبل](before/results.json) و[بعد](after/results.json)، 75 عملية لكل جولة، route وperimeter للأسطول الكامل وcoupling وR16 والحفظ والكتالوج. أقصى خطأ 1.1768 سم|
|MSVC C++17 بالملفات المولدة|Tests/P41/regression.cpp وTests/P5/contract.cpp وTests/P6/verify_lod.cpp|0 لكل منها، [56 تركيبة](checks.csv) و[18 رحلة](contract.csv) و8 نماذج|
|Editor ثم Cook|Tests/P6/prepare.ps1 -Base $Base -Stage $Stage|البناء 0. فشل Zen بسبب مساحة C وفشلت إعادة Cook بالرمز 3 لنفاد الذاكرة الافتراضية. نجح cook.ps1 بالرمز 0 على D بثلاث عمليات دون تحذيرات|
|التغليف|Tests/P6/package.ps1 -Base $Base -Stage $Stage -Python $Python -Label DevC ثم -Mode Shipping -Label Ship|0 لكليهما. استعملنا -OnlyStage بعد بناء Development لتعديل إعدادات الرسم|
|القياس|Tests/P6/run.ps1 -Stage $Stage -Label DevC -Test High -Run 11 ثم Medium مع 12. python Tests/P6/analyze.py $Stage <out> High11 أو Medium12|0 للتشغيلين والتحليلين|
|اختبار مغلّف|run.ps1 مع Drive ثم Resume ثم Verify لكل مجموعة. Run 13 Fleet 8 Job 0 مع Mixer، 9/0/1 مع Blue، 10/10/2. python Tests/P6/proof.py $Stage <out> 13 9 10|0 لكل عملية. [الصور والتسجيل](Scenes/Proof.json) و[الغابة](Scenes/pine-supply_8_2.png) و[الثلج](Scenes/ice-supply_0_5.png). عادت الأرصدة 7800 و10400 و8700 بعد إغلاقين لكل عقد|
|Shipping|Ridgebound-Win64-Shipping.exe -windowed -ResX=1280 -ResY=720 -UserDir=D:/Ridgebound_P6_2cacb47/SmokeShip -unattended -Fleet=8|استجابت نافذة UnrealWindow في تشغيلين. أغلقت برسالة WM_CLOSE. رمز الأول غير متاح والثاني 0. ملفا A/B بحجم 17673 بايت لكل منهما وتحدّث A بعد التشغيل الثاني. التوصيل الكامل في Shipping غير مُجرَّب|

## المخاطر المتبقية

1. فشل إنشاء PSO برمز 80070057 في Dev وDevB حتى بعد تعطيل تحضير المكوّنات. رفض مدقق السجل النسختين برمز 1. احتفظنا بمكتبة المظللات المجمعة وعطّلنا PSOPrecaching في DevC وShipping. اختفى الخطأ وسجّل Unreal في Drive8 بلوغ 50 تعثراً في إنشاء PSO عند البدء. استغرق LoadMap في ذلك التشغيل 4.61 ثانية وفي Drive13 نحو 2.09 ثانية. لا تضمن قياسات ما بعد الإحماء سلاسة أول تشغيل.
2. يلزم تجربة يدوية على شاشة وصوت وجهاز نظيف قبل اختبار اللاعبين. قياس التشغيل على جهاز ثانٍ وهدف إكمال 4 من 5 غير مُجرَّب. لم نبدأ P7.
