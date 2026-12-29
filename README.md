# Ridgebound · Habitat

محاكي قيادة قوافل على الطرق الوعرة، مع 14 مركبة وأربع مناطق. هذا المستودع يضم ملفات المشروع القابلة للتعديل وأصوله.

## اللعب على Windows 64-bit

[تنزيل Ridgebound P6 للعب](https://github.com/ms0784976-droid/Ridgebound/releases/download/p6-win64/Ridgebound-P6-Win64.zip) · [مشروع Unreal 5.8 المولّد](https://github.com/ms0784976-droid/Ridgebound/releases/download/p6-win64/Ridgebound-P6-UE58.zip) · [تقرير الاختبار](Ridgebound_UE/Evidence/P6/REPORT_AR.md)

فك ضغط ملف Win64 بالكامل وافتح مجلد Windows. شغّل Play_P6_Summit_K4.cmd للبدء في Blackpine أو اختر Asterion أو Larch لتجربة Whitefall. اضغط E للتحميل واستمر بالضغط على Tab لمراجعة الأزرار. تعمل النسخة التجريبية دون محرر Unreal.

## تشغيل المشروع

1. انسخ المستودع إلى مسار قصير على جهازك وانتظر اكتمال التنزيل.
2. افتح `Worlds.html` محليًا للقيادة في المتصفح، أو `Habitat.html` لمقارنة الرسوم وفتح لقطات 4K.
3. لتشغيل مشروع Unreal Engine 5.8 على Windows، جهّز أدوات بناء C++ وWindows SDK ثم شغّل `Ridgebound_UE/START_UE_5_8.cmd`. راجع [دليل التشغيل والبيئة](HABITAT_AR.md) و[نتائج الفحص](TESTS.md). يحتاج البناء داخل المحرك إلى اختبار على جهاز مجهز به.

```sh
git clone https://github.com/ms0784976-droid/Ridgebound.git
cd Ridgebound
```

## العمل المشترك

ابدأ كل مهمة من فرع جديد بعد تحديث main. اتفقوا على من يحرر كل ملف Blender أو Unreal ثنائي لتجنب تعارضات الدمج.

```sh
git switch main
git pull --ff-only
git switch -c feature/blackpine-lighting
```

بعد مراجعة تغييراتك باستخدام `git status`، أضف الملفات المقصودة فقط، ثم ارفع الفرع وافتح طلب دمج على GitHub. ملفات الحفظ الشخصية ومجلدات البناء المؤقتة مستبعدة.

[المركبات](FLEET_AR.md) · [الخرائط ومصادر الأصول](WORLDS_AR.md) · [المواد والنباتات](HABITAT_AR.md)
