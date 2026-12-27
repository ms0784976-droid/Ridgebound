# تدقيق Habitat 2 | S0 | f56fb2c

## ما يعمل فعلاً

اللقطات التسع 3840×2160 من Edge وWebGL2. يقود Tests/scenery.py مركبة Summit K4 عبر WASM ويقرأ canvas. يفحص Tests/review.py الروابط وصور المقارنة 1600×900. لا توجد لقطة Unreal مثبتة. في Ridgebound_UE/Content عدد ملفات rbm هو 14 وbin هو 4 وJSON هو 6. لا uasset أو umap، وبالتالي صفر Landscape أو مواد أو Foliage محفوظة. Trail.cpp يبني ProceduralMesh وقت اللعب، وTools/surfaces.py يولّد المواد عند تشغيله. TrailTests.cpp يطلب تحميلها ولا يثبت وجودها بمجرد وجود الاختبار.

كل R16 حجمه 32,530,178 بايت، 4033² بعينة كل متر. خمس صور 4033² هي Track وRock وWater وCover أحادية وRelief ثلاثية. التوصيل يستخدم Forest.h إجرائياً، والتجوّل يقرأ Area*.bin بعينة كل مترين 2017² مع Track. خطأ التكميم في الشريط منفصل عن فرق استيفاء مثلثات العرض.

|الخريطة|خطأ الشريط المسجّل سم|Dirt / Moss|خلايا التوصيل المستخدمة|
|---|---:|---|---|
|Blackpine|0.8823|mud leaves / forest_ground_04|10 مكونات 0،1،2،5،6،8،9،11،13،15|
|Whitefall|1.1768|snow_02 لكليهما|5 هي 0،3،5،11،14|
|Red Mesa|0.3922|red_sand لكليهما|3 هي 7،11،12|
|Tidewater|0.0472|brown_mud_03 لكليهما|6 هي 4،5،6،9،10،11|

لكل منطقة خمس طبقات أرض في land. أطوال أضلاع Albedo/Normal/Roughness بالبكسل من الملفات المستوردة وفق السكربت. Moss الإقليمي 8192/4096/4096 وDirt مثله إلا Blackpine ‏4096/4096/4096. Granite وGravel ‏4096 لكل قناة وSludge ‏1024 لكل قناة. لا ORM أو Height مستقل في هذا المسار. حزمة Detail.js للمتصفح عشر صور 2048².

## هندسة المصدر والعرض

حسب loop_triangles في Habitat.blend باستخدام Blender 5.3.1، بترتيب الخلايا من صفر. Habitat.json يعدّ polygons.

|خلية|مثلثات|خلية|مثلثات|
|---|---:|---|---:|
|0 Ponderosa|217710|8 Bracken|14740|
|1 Subalpine fir|268710|9 Meadow grass|2460|
|2 Lodgepole|176910|10 Typha|1476|
|3 Snow spruce|238250|11 Dry bunch|3316|
|4 Marsh willow|32898|12 Yucca|816|
|5 Storm snag|8898|13 Fireweed|1850|
|6 Hazel|19728|14 Snow scrub|19728|
|7 Sagebrush|19728|15 Fir bough|6806|

التشغيل يستخدم أطلس 4096². كل عشب 4 أو 6 مثلثات، وحزام الخلفية 4 للشجرة. شجرة stand جذع 28 وتاج 6 وتضاف 8 للأصناف 0–2. الخلية 15 غصن و0 أيضاً خلفية Whitefall. الصخور مجسمات في الأربع بثمانية أشكال، 42 رأساً و80 مثلثاً لكل صخرة، والحصى shale خمسة مثلثات. بعض الحصى والصخور الزخرفية خارج stand بلا تصادم مستقل.

## أدلة قابلة للمراجعة

1. [Red Mesa](Ridgebound_UE/Evidence/Habitat/UHD/M2-208.png) حواف مستقيمة وكتل متكررة. تكديس أشكال Strata محدود التفاصيل.
2. [Whitefall](Ridgebound_UE/Evidence/Habitat/UHD/M1-230.png) و[Blackpine](Ridgebound_UE/Evidence/Habitat/UHD/M0-472.png) محيط مستدير قليل الكسور، مع أوجه ظاهرة رغم خامة الصخر.
3. [المخاضة](Ridgebound_UE/Evidence/Habitat/UHD/M3-472.png) انعكاس 768×432 وتموّج وتفتيح wake حول المركز. depth لون ثابت للمنطقة في render.js ولا أخذ لعينة قاع منكسرة أو زبد مستقل لكل عجلة والضفة.
4. [الغطاء](Ridgebound_UE/Evidence/Habitat/UHD/M0-192.png) بطاقات متقاطعة حتى للقريب، ويظهر تكرار التاج في البعيد.
5. [الخروج](Ridgebound_UE/Evidence/Habitat/UHD/M0-495.png) التباين أوضح من عمق الحافة. يوجد rutShadow، ولا تكفي الصورة لتحديد الغوص الفيزيائي.
