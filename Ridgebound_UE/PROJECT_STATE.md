# Ridgebound | سجل الحالة الجاري

الفرع المحلي feature/vertical-slice-p0-g1 من main عند 9bf62e3. [أرشيف الحالة 0.4.0](Evidence/P0/PROJECT_STATE_0.4.0.md). أدلة TESTS.md القديمة تاريخية. لا ترقية أو نشر أو تعديل للحفظ.

- نجح [P0](Evidence/P0/REPORT_AR.md) واختبار Unreal وقاد السائق الآلي خمس دقائق. الخطوة التالية P1 ثم قرار G1. أقرب عائق هو اختبار التصادم الرأسي ومقارنة عجلات Chaos. أداء القيادة دون الهدف.
- التشغيل الفعلي في Source/Ridgebound/Trail.cpp والمحاكاة في Sim/Drive.h وForest.h وFleet.h، والحفظ في Sim/Snapshot.h. أرشيف الويب في Play/engine.js مولّد بواسطة Tools/compile.py.
- قياسات الأصول في Evidence/Worlds/Assets.json وسجل الأداء الجديد في Evidence/P0/Driving.json. إعادة التحقق من Tests/regress_all.py. الأسعار والعقود في Ridgebound_Master وواجهة الحفظ في Ridgebound_Final. لا تعتمد مواصفات Catalog.h القديمة لكتلة Summit.

## آخر اختبار وقرار

بعد P0 نجح [مختبر G1](Evidence/P1/REPORT_AR.md) في نسخته المغلقة ونجحت اختبارات الانحدار الـ75. المقارنة محدودة بعجلات Chaos وجسر مشترك. [جدول المعايرة](Evidence/P1/Closed/Calibration.csv) و[أداة إعادة التجربة](Tests/DrivingLab/run.ps1) منفصلان عن اللعبة. تتباين نتائج الكبح على الوحل، وتتعادل السرعات القصوى وحدود تسلق المركبات، ولم تُختبر الشاحنة الثقيلة في المختبر. توقّف العمل عند بوابة G1. الخطوة التالية قرار المستخدم بشأن A قبل أي P2. لا تغييرات على خرائط اللعب.
