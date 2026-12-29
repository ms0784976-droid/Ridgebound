# Ridgebound | سجل الحالة الجاري

الفرع المحلي feature/p6-win64 مبني على feature/p5-delivery عند 2cacb47. [أرشيف الحالة 0.4.0](Evidence/P0/PROJECT_STATE_0.4.0.md). سجلات TESTS.md تاريخية. لم تُرفع التعديلات.

## الحالة الحالية P6

[تشغيل Summit](Play_P6_Summit_K4.cmd) من Win64 Shipping على D. مصدر التغييرات في Tests/P6 فوق نسخة P5 المولدة. نجح التغليف والتشغيل واختبار الانحدار. اجتاز Development هدف الأداء في Blackpine ونجح استئناف العقود الثلاثة. أقرب عائق هو تعثر إنشاء PSO عند البداية. يلي ذلك اختبار Shipping اليدوي والتحضير لاختبار P7. الأقسام التالية تسجل المراحل السابقة وحدودها وقت الاختبار.

- [P0 والعتاد](Evidence/P0/REPORT_AR.md) و[قرار G1 وحدود المقارنة](Evidence/P1/REPORT_AR.md) و[معايرة P2](Evidence/P2/REPORT_AR.md). قياسات القيادة الأخيرة في [تقرير P6](Evidence/P6/REPORT_AR.md).
- التشغيل الفعلي في Source/Ridgebound/Trail.cpp والمحاكاة في Sim/Drive.h وForest.h وFleet.h، والحفظ في Sim/Snapshot.h. أرشيف الويب في Play/engine.js مولّد بواسطة Tools/compile.py.
- قياسات الأصول في Evidence/Worlds/Assets.json وسجل الأداء الجديد في Evidence/P0/Driving.json. إعادة التحقق من Tests/regress_all.py. الأسعار والعقود في Ridgebound_Master وواجهة الحفظ في Ridgebound_Final. لا تعتمد مواصفات Catalog.h القديمة لكتلة Summit.

## آخر اختبار وقرار

نسخة [P5](Evidence/P5/REPORT_AR.md) على D:/Ridgebound_P5_60132ea. [Summit](Play_P5_Summit_K4.cmd) و[Asterion](Play_P5_Asterion_S5.cmd) و[Larch](Play_P5_Larch_U2.cmd). [الرحلات المصورة](Evidence/P5/Review.html) و[حالة العقود](Evidence/P5/Sessions.json) و[اختبار التلف](Evidence/P5/Saves.txt). نجحت [الانحدارات](Evidence/P5/after/results.json) و[اختبارات النواة](Evidence/P5/checks.csv) و[قبول Unreal](Evidence/P5/Acceptance.json) و[قياس High في Blackpine](Evidence/P5/High/Metrics.json). هبوط الأداء الموضعي في المياه والجسرين واختبار يد التحكم الفعلية والتغليف ما زالت مفتوحة. الخطوة التالية P6.

## تجربة Whitefall السابقة

نسخة [Whitefall P4.3](Evidence/P43/REPORT_AR.md) في D:/Ridgebound_P43_45d0b52. [تشغيل Summit High](Play_P43_High_Summit_K4.cmd) و[الصور](Evidence/P43/Compare.html) و[الرحلات الست](Evidence/P43/course.txt) و[أداء Unreal](Evidence/P43/Metrics.json) و[الانحدارات](Evidence/P43/after/results.json). اكتمل القياس الآلي. لم نقس إحساس القيادة أو الاستئناف يدوياً. أُضيفت العقود في P5.

## تجربة Blackpine السابقة

نسخة Blackpine المحلية في D:/Ridgebound_P42_3dfb548. [Summit](Play_P42_Summit_K4.cmd) أو [Summit High](Play_P42_High_Summit_K4.cmd) و[المقارنة](Evidence/P42/Compare.html). نجحت [الرحلات الست](Evidence/P42/course.txt) و[الانحدارات](Evidence/P42/after/results.json) و[قبول Unreal](Evidence/P42/Acceptance.json) وقياسات [High](Evidence/P42/High/Metrics.json) و[HighFast](Evidence/P42/Metrics.json). آخر تحقق في [التقرير](Evidence/P42/REPORT_AR.md). تهبط المخاضة تحت الهدف على High وتحتاج صعوبة Larch من السكون إلى تجربة اللاعب. تبقى [P4.1](Evidence/P41/REPORT_AR.md) وحفظها منفصلين. انتقل العمل بعدها إلى Whitefall.

## تجربة الإطارات السابقة

[السرعة والانزلاق والإطارات](Evidence/Tires/REPORT_AR.md) في b28aa2b و73fa31e. نجح Blackpine.Acceptance واختبار العرض و75 عملية انحدار و84 حالة تصادم. شغّل Play_Tires_Blackpine_K4.cmd من مجلد العمل. المشروع D:/Ridgebound_Tires01 بحفظ مستقل. تظل القيادة البشرية الطويلة ومعايرة الانزلاق عند حد النموذج غير مُجرَّبة. سبقت هذه التجربة اختبار دمج الأرض.

## مراجعة القيادة السابقة

[مراجعة القيادة والماوس والوحل](Evidence/DriveUX/REPORT_AR.md) في f2d2d56 و08adce6. اجتاز البناء الأخير Blackpine.Acceptance واختبار إدخال الكاميرا. نجحت 75 عملية انحدار و18 حالة وحل. التشغيل المحلي عبر Play_Drive_Blackpine_K4.cmd من مجلد العمل على D:/Ridgebound_DriveUX01 بحفظ مستقل. الخطوة التالية تجربة الماوس والقيادة الفعلية وقياس التوقفات خارج التقاط الصور. بقي قرار G2 مفتوحاً.

## مرجع P3

[تقرير P3](Evidence/P3/REPORT_AR.md) و[بيانات 60 صدمة](Evidence/P3/Clear/crash.csv). نجحت [اختبارات الانحدار الـ75](Evidence/P3/verified/results.json) و[اختبارات المنشرة](Evidence/P3/Clear/yard.csv) و[المختبر](Evidence/P3/Lab/Acceptance.json). حفظ v4 يرحّل v2 وv3. النواة في Sim/Impact.h وSim/ImpactWorld.inl وSim/Drive.h. أعد الاختبار من Developer PowerShell عبر Tests/P3/replay.ps1 مع -Out ومجلد جديد.

تشغيل النسخة السابقة من D:/Ridgebound_P3_Play في UnrealEditor. اضغط F4 لتجربة الحاجز، وH للوقوف وT للإصلاح وF3 للقياسات. لا تزال القيادة اليدوية والصوت على السماعات واهتزاز يد التحكم والتغليف غير مُجرَّبة.

## بوابة G2

[نتيجة المقارنة](Evidence/G2/REPORT_AR.md) و[المخطط التفاعلي](Evidence/G2/Compare.html). نجحت [اختبارات الانحدار بعد التجربة](Evidence/G2/after/results.json) وقياسات [Unreal](Evidence/G2/Measured/Metrics.json) و[عكس الترتيب](Evidence/G2/Reverse/Metrics.json). لم يجتز أي سطح منفرد حد 3 سم في جميع العينات. حافظ التقسيم التكيفي على دقة الممر، وأعطت عينة المتر نتائج أدق في بقية المساحة. لم تتغير خرائط اللعب. اعتُمدت تجربة الاتصال ونُفّذت في G2.1 وتلاها اختبار G3 أعلاه.
