# موسيقى Ridgebound ومؤثرات الواجهة

مقطوعة **Timber** ترتيب موسيقي جديد للقائمة. مدتها 96 ثانية بإيقاع 12/8. تبدأ بأوتار منقورة وهارمونيكا، ثم تدخل الوتريات والبوق والطبول تدريجياً. صُممت نهاية المقطوعة للعودة إلى بدايتها.

## مصادر التسجيلات والترخيص

جميع التسجيلات التي بُنيت منها المقطوعة والمؤثرات الستة منشورة تحت [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). يسمح الترخيص باستخدام تلك العينات وتعديلها وتوزيعها ضمن الألعاب التجارية دون رسوم أو شرط نسب. نذكر أصحاب التسجيلات هنا للتوثيق. ينطبق هذا البيان على مصادر الصوت فقط، ولا يغيّر حقوق اللعبة أو الصور أو الشعار أو الخطوط.

- توفر مكتبة [Versilian Community Sample Library](https://github.com/sgossner/VCSL/tree/c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e) من Versilian Studios تسجيلات Strumstick وFolk Harp وGrand Piano Kawai وHohner Special 20، إضافة إلى الآلات الإيقاعية المستخدمة في المؤثرات. [بيان الترخيص في المستودع](https://github.com/sgossner/VCSL/blob/c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e/README.md).
- توفر مكتبة [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) من Versilian Studios تسجيلات التشيلو والفيولا والكونترباص والبوق الفرنسي. التسجيل من Sam Gossner وSimon Dalzell، وتقطيع العينات من Elan Hickler / Soundemote. [الإصدار المستخدم](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e).

## الملفات المحلية

يحمل مجلد `assets/audio` المقطوعة بصيغة MP3 والمؤثرات بصيغة WAV. يحتوي `UMG/Audio` النسخة غير المضغوطة للمقطوعة باسم `MUS_Timber.wav` ونسخاً مطابقة للمؤثرات. ملفات WAV ثنائية القناة بتردد 44.1 kHz وعمق 16 بت PCM. لا يحتاج التشغيل إلى أي طلبات خارجية.

| الملف | الاستخدام | مصدر الخامة ومعالجتها |
| --- | --- | --- |
| `timber.mp3` | حلقة القائمة | أوتار منقورة وهارمونيكا وبيانو ووتريات وبوق مع Frame Drum وBass Drum وShaker وSuspended Cymbal. موازنة الطبقات مع صدى ستيريو خفيف |
| `UI_step.wav` | التنقل والتحويم | 99 مللي ثانية من Woodblock وRatchet وFrame Drum مكتوم |
| `UI_confirm.wav` | التأكيد | نقرتان متتاليتان مع Cajon وBrake Drum وFrame Drum |
| `UI_back.wav` | الرجوع | ضربتان خشبيتان بمستويين لحنيين متناقصين مع Shaker وFrame Drum |
| `UI_tab.wav` | تبديل التبويب | حركة قصيرة من Shaker وCajon مع تعشيق خفيف ونقرة خشبية |
| `UI_vehicle.wav` | تغيير مركبة القافلة | حركة Ratchet متبوعة بطرقة معدنية على Brake Drum مع Woodblock وCajon وBass Drum |
| `UI_ignite.wav` | بدء الرحلة | تعشيق المركبة ثم ضربة منخفضة وطبقة من البوق والوتريات والصنج |

## سلوك التشغيل

يتولى `sound.start()` بدء الموسيقى بعد التفاعل. يختار `sound.cue(kind)` إحدى قناتين لكل مؤثر كي لا تقطع النقرة التالية ذيل السابقة. تُهمل نقرات التحويم المتلاحقة خلال 62 مللي ثانية. يضبط `sound.levels()` مستوى كل قناة بحسب حاصل ضرب المستوى العام ومستوى القناة مع أولوية للكتم. يوقف إخفاء الصفحة جميع الأصوات ويحفظ موضع الموسيقى. يعيد `sound.stop(true)` المقطوعة لبدايتها عند إنهاء الجلسة، ويتيح `sound.stop(false)` التشغيل مجدداً.
