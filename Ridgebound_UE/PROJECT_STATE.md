# Ridgebound | سجل الحالة الجاري

الفرع المحلي feature/p2-wheel-physics يتفرع من عمل P0 وP1 بعد اعتماد A. [أرشيف الحالة 0.4.0](Evidence/P0/PROJECT_STATE_0.4.0.md). سجلات TESTS.md تاريخية. لم تُرفع التعديلات.

- [P0 والعتاد](Evidence/P0/REPORT_AR.md) و[قرار G1 وحدود المقارنة](Evidence/P1/REPORT_AR.md) و[المعايرة الحالية P2](Evidence/P2/REPORT_AR.md). لم يُعد قياس الأداء الرسومي بعد P0.
- التشغيل الفعلي في Source/Ridgebound/Trail.cpp والمحاكاة في Sim/Drive.h وForest.h وFleet.h، والحفظ في Sim/Snapshot.h. أرشيف الويب في Play/engine.js مولّد بواسطة Tools/compile.py.
- قياسات الأصول في Evidence/Worlds/Assets.json وسجل الأداء الجديد في Evidence/P0/Driving.json. إعادة التحقق من Tests/regress_all.py. الأسعار والعقود في Ridgebound_Master وواجهة الحفظ في Ridgebound_Final. لا تعتمد مواصفات Catalog.h القديمة لكتلة Summit.

## آخر اختبار وقرار

نجحت [عمليات الانحدار الـ75](Evidence/P2/release/results.json) و[قبول Unreal](Evidence/P2/Acceptance.json) و[إعادة المختبر](Evidence/P2/AWD/Acceptance.json) وتشغيل K4 في الخريطتين. حفظ v3 يقرأ v2. مرجع المعايرة Sim/Tire.h وSim/WheelForces.inl و[جدول المركبات](Evidence/P2/FinalLab/Calibration.csv). الاختبار المحلي من D:/Ridgebound_P2_Play باستخدام UnrealEditor، ثم F3 للوحة وF7 لتمرين Blackpine على المركبات الثلاث.

أقرب قرار هو اعتماد صعوبة الطين خصوصًا Larch بالدفع الخلفي. لم يبدأ P3. التصادم الرأسي ما زال في المختبر. تطابق أرض التوصيل المباشر مع R16 وميزانية الأداء بانتظار G2 وG3. القيادة البشرية والصوت والتغليف غير مُجرَّب.
