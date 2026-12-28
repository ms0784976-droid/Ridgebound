# Ridgebound | سجل الحالة الجاري

الفرع المحلي feature/g32-drive مبني على feature/g31-high عند 06d6730. [أرشيف الحالة 0.4.0](Evidence/P0/PROJECT_STATE_0.4.0.md). سجلات TESTS.md تاريخية. لم تُرفع التعديلات.

- [P0 والعتاد](Evidence/P0/REPORT_AR.md) و[قرار G1 وحدود المقارنة](Evidence/P1/REPORT_AR.md) و[معايرة P2](Evidence/P2/REPORT_AR.md). قياسات القيادة الأخيرة في [تقرير G3.2](Evidence/G32/REPORT_AR.md).
- التشغيل الفعلي في Source/Ridgebound/Trail.cpp والمحاكاة في Sim/Drive.h وForest.h وFleet.h، والحفظ في Sim/Snapshot.h. أرشيف الويب في Play/engine.js مولّد بواسطة Tools/compile.py.
- قياسات الأصول في Evidence/Worlds/Assets.json وسجل الأداء الجديد في Evidence/P0/Driving.json. إعادة التحقق من Tests/regress_all.py. الأسعار والعقود في Ridgebound_Master وواجهة الحفظ في Ridgebound_Final. لا تعتمد مواصفات Catalog.h القديمة لكتلة Summit.

## آخر اختبار وقرار

دُمجت [تجربة G3.1](Evidence/G31/REPORT_AR.md) في مشروع تطوير مستقل D:/Ridgebound_G32_06d6730. للقيادة شغّل [Blackpine](Play_G32_Blackpine_K4.cmd) أو [Whitefall](Play_G32_Whitefall_K4.cmd). نجحت [جلستا القيادة](Evidence/G32/REPORT_AR.md) و[الانحدار](Evidence/G32/after/results.json) و[القبول](Evidence/G32/Acceptance.json) وفحص وصل الأرض والكاميرا. [مقارنة المقاطع](Evidence/G32/Sectors.html). لم يتغيّر Play_Tires. ما زال تحميل كامل الأرض عند بدء اللعب عائقاً أمام التوسعة، وتحتاج خامة المنشرة إلى مراجعة. الخطوة التالية تجربة القيادة البشرية وتقييم التدفق قبل توسعة P4.

## تجربة الإطارات السابقة

[السرعة والانزلاق والإطارات](Evidence/Tires/REPORT_AR.md) في b28aa2b و73fa31e. نجح Blackpine.Acceptance واختبار العرض و75 عملية انحدار و84 حالة تصادم. شغّل Play_Tires_Blackpine_K4.cmd من مجلد العمل. المشروع D:/Ridgebound_Tires01 بحفظ مستقل. تظل القيادة البشرية الطويلة ومعايرة الانزلاق عند حد النموذج غير مُجرَّبة. سبقت هذه التجربة اختبار دمج الأرض.

## مراجعة القيادة السابقة

[مراجعة القيادة والماوس والوحل](Evidence/DriveUX/REPORT_AR.md) في f2d2d56 و08adce6. اجتاز البناء الأخير Blackpine.Acceptance واختبار إدخال الكاميرا. نجحت 75 عملية انحدار و18 حالة وحل. التشغيل المحلي عبر Play_Drive_Blackpine_K4.cmd من مجلد العمل على D:/Ridgebound_DriveUX01 بحفظ مستقل. الخطوة التالية تجربة الماوس والقيادة الفعلية وقياس التوقفات خارج التقاط الصور. بقي قرار G2 مفتوحاً.

## مرجع P3

[تقرير P3](Evidence/P3/REPORT_AR.md) و[بيانات 60 صدمة](Evidence/P3/Clear/crash.csv). نجحت [اختبارات الانحدار الـ75](Evidence/P3/verified/results.json) و[اختبارات المنشرة](Evidence/P3/Clear/yard.csv) و[المختبر](Evidence/P3/Lab/Acceptance.json). حفظ v4 يرحّل v2 وv3. النواة في Sim/Impact.h وSim/ImpactWorld.inl وSim/Drive.h. أعد الاختبار من Developer PowerShell عبر Tests/P3/replay.ps1 مع -Out ومجلد جديد.

تشغيل النسخة السابقة من D:/Ridgebound_P3_Play في UnrealEditor. اضغط F4 لتجربة الحاجز، وH للوقوف وT للإصلاح وF3 للقياسات. لا تزال القيادة اليدوية والصوت على السماعات واهتزاز يد التحكم والتغليف غير مُجرَّبة.

## بوابة G2

[نتيجة المقارنة](Evidence/G2/REPORT_AR.md) و[المخطط التفاعلي](Evidence/G2/Compare.html). نجحت [اختبارات الانحدار بعد التجربة](Evidence/G2/after/results.json) وقياسات [Unreal](Evidence/G2/Measured/Metrics.json) و[عكس الترتيب](Evidence/G2/Reverse/Metrics.json). لم يجتز أي سطح منفرد حد 3 سم في جميع العينات. حافظ التقسيم التكيفي على دقة الممر، وأعطت عينة المتر نتائج أدق في بقية المساحة. لم تتغير خرائط اللعب. اعتُمدت تجربة الاتصال ونُفّذت في G2.1 وتلاها اختبار G3 أعلاه.
