# Ridgebound | سجل الحالة الجاري

الفرع المحلي feature/p3-impacts يتفرع من P2 بعد اعتماد A. [أرشيف الحالة 0.4.0](Evidence/P0/PROJECT_STATE_0.4.0.md). سجلات TESTS.md تاريخية. لم تُرفع التعديلات.

- [P0 والعتاد](Evidence/P0/REPORT_AR.md) و[قرار G1 وحدود المقارنة](Evidence/P1/REPORT_AR.md) و[معايرة P2](Evidence/P2/REPORT_AR.md). لم يُعد قياس الأداء الرسومي بعد P0.
- التشغيل الفعلي في Source/Ridgebound/Trail.cpp والمحاكاة في Sim/Drive.h وForest.h وFleet.h، والحفظ في Sim/Snapshot.h. أرشيف الويب في Play/engine.js مولّد بواسطة Tools/compile.py.
- قياسات الأصول في Evidence/Worlds/Assets.json وسجل الأداء الجديد في Evidence/P0/Driving.json. إعادة التحقق من Tests/regress_all.py. الأسعار والعقود في Ridgebound_Master وواجهة الحفظ في Ridgebound_Final. لا تعتمد مواصفات Catalog.h القديمة لكتلة Summit.

## آخر اختبار وقرار

[تقرير P3](Evidence/P3/REPORT_AR.md) و[بيانات 60 صدمة](Evidence/P3/Clear/crash.csv). نجحت [اختبارات الانحدار الـ75](Evidence/P3/verified/results.json) و[اختبارات المنشرة](Evidence/P3/Clear/yard.csv) و[المختبر](Evidence/P3/Lab/Acceptance.json). حفظ v4 يرحّل v2 وv3. النواة في Sim/Impact.h وSim/ImpactWorld.inl وSim/Drive.h. أعد الاختبار من Developer PowerShell عبر Tests/P3/replay.ps1 مع -Out ومجلد جديد.

التشغيل المحلي من D:/Ridgebound_P3_Play في UnrealEditor. اضغط F4 لتجربة الحاجز، وH للوقوف وT للإصلاح وF3 للقياسات. لا تزال القيادة اليدوية والصوت على السماعات واهتزاز يد التحكم والتغليف غير مُجرَّبة. أقرب قرار مراجعة قسوة الضرر والارتداد. لم يبدأ توسيع الخرائط، والخطوة التالية بوابة G2 للأرض ثم G3 للأداء قبل P4.
