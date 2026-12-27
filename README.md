# Ridgebound · Habitat

محاكي قيادة قوافل على الطرق الوعرة، مع 14 مركبة وأربع مناطق. هذا المستودع يضم ملفات المشروع القابلة للتعديل وأصوله.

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
