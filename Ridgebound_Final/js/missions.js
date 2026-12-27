'use strict';
// Each route belongs to one map. Reward is the offer, never an automatic payment.
function route(id, mapId, kind, title, description, difficulty, distance, duration, reward, recommended) {
  return { id, mapId, kind, title, description, difficulty, distance, duration, reward, recommended };
}
const missions = [
  route('pine-supply', 'blackpine', 'supply', ['Supply delivery', 'توصيل المؤن'],
    ['Take food and fuel from the sawmill to the fire watch camp. Cross the river upstream of the damaged bridge.',
     'انقل الطعام والوقود من المنشرة إلى مخيم مراقبة الحرائق. اعبر النهر قبل الجسر المتضرر.'], 2, 12.8, 25, 1800, ['summit','boreal']),
  route('pine-rescue', 'blackpine', 'rescue', ['Rescue mission', 'مهمة إنقاذ'],
    ['Two rangers are stranded above the falls. Follow the old service trail and bring them back to the station.',
     'علق حرسان فوق الشلالات. اتبع طريق الخدمة القديم وأعدهما إلى المحطة.'], 3, 18.3, 35, 3200, ['summit','ember']),
  route('pine-logs', 'blackpine', 'cargo', ['Heavy cargo transport', 'نقل حمولة ثقيلة'],
    ['Move a load of timber to the trestle repair site. The last ascent has two tight switchbacks.',
     'انقل حمولة أخشاب إلى موقع إصلاح الجسر. يتضمن الصعود الأخير منعطفين حادين.'], 3, 20.4, 45, 4100, ['boreal']),
  route('pine-lookout', 'blackpine', 'exploration', ['Timber line', 'خط الغابة'],
    ['Reach the forest lookout before nightfall and survey the mountain pass from the tower.',
     'بلغ برج المراقبة قبل حلول الليل واستطلع الممر الجبلي من الأعلى.'], 1, 14.6, 25, 1200, ['ember','summit']),
  route('pine-tow', 'blackpine', 'recovery', ['Vehicle recovery', 'انتشال مركبة'],
    ['A survey truck has slid into a drainage ditch on the east trail. Recover it to the logging yard.',
     'انزلقت شاحنة مسح إلى خندق على الطريق الشرقي. أعدها إلى ساحة الأخشاب.'], 2, 9.5, 20, 2100, ['boreal','summit']),
  route('ice-supply', 'whitefall', 'supply', ['Cold front', 'الجبهة الباردة'],
    ['Bring supplies to the snowbound outpost. Follow the red poles along the frozen lake.',
     'انقل المؤن إلى المحطة المحاصرة بالثلوج. اتبع الأعمدة الحمراء بمحاذاة البحيرة المتجمدة.'], 3, 21.2, 40, 4400, ['boreal','summit']),
  route('ice-rescue', 'whitefall', 'rescue', ['Lost patrol', 'الدورية المفقودة'],
    ['Trace the last radio call to the north saddle. Evacuate the patrol before the next whiteout.',
     'تتبّع آخر نداء لاسلكي إلى الممر الشمالي. أخلِ الدورية قبل انعدام الرؤية.'], 4, 26.6, 55, 6200, ['summit','boreal']),
  route('ice-cargo', 'whitefall', 'cargo', ['Summit generator', 'مولّد القمة'],
    ['Haul a backup generator to the relay tower. The valley road is closed by an avalanche.',
     'انقل مولداً احتياطياً إلى برج الاتصالات. أغلق انهيار ثلجي طريق الوادي.'], 4, 29.2, 60, 7100, ['boreal']),
  route('ice-explore', 'whitefall', 'exploration', ['Glacier survey', 'مسح النهر الجليدي'],
    ['Find the three survey stakes on the glacier rim and mark a winter route to base camp.',
     'اعثر على علامات المسح الثلاث عند حافة الجليد وحدد طريقاً شتوياً إلى المخيم.'], 2, 11.8, 25, 2700, ['ember','summit']),
  route('ice-tow', 'whitefall', 'recovery', ['Frozen axle', 'محور متجمّد'],
    ['Recover a stalled plough from the lower pass. Tow it to the workshop near the reservoir.',
     'انتشل كاسحة الثلوج المتعطلة في الممر السفلي واسحبها إلى ورشة الخزان.'], 3, 16.8, 35, 4300, ['boreal','summit']),
  route('mesa-supply', 'redmesa', 'supply', ['Water run', 'نقل المياه'],
    ['Bring clean water to the field camp beyond the dry wash. Avoid the deep sand below the arch.',
     'أوصل المياه إلى المخيم الميداني بعد المجرى الجاف. تجنب الرمال العميقة أسفل القوس.'], 2, 18.2, 30, 2500, ['summit']),
  route('mesa-rescue', 'redmesa', 'rescue', ['Canyon signal', 'إشارة الوادي'],
    ['Locate the climbers at the base of the red cliffs. Bring them to the shaded landing zone.',
     'اعثر على المتسلقين أسفل الجروف الحمراء وانقلهم إلى مهبط الطائرات المظلل.'], 3, 23.4, 40, 3600, ['ember','summit']),
  route('mesa-cargo', 'redmesa', 'cargo', ['Quarry haul', 'حمولة المحجر'],
    ['Transport drilling equipment to the upper quarry. Scout the rock steps before the final climb.',
     'انقل معدات الحفر إلى المحجر العلوي. افحص الدرجات الصخرية قبل الصعود الأخير.'], 4, 31.2, 50, 5600, ['boreal','ember']),
  route('mesa-ledge', 'redmesa', 'exploration', ['High ground', 'قمّة الوادي'],
    ['Climb the west ledge and find the ridge marker overlooking the old trade route.',
     'تسلّق الحافة الغربية وابحث عن علامة القمة المطلة على طريق التجارة القديم.'], 1, 8.4, 15, 1000, ['ember']),
  route('mesa-tow', 'redmesa', 'recovery', ['Buried in sand', 'عالق في الرمال'],
    ['Free a pickup stranded in a dune hollow and lead it out along the canyon floor.',
     'حرر شاحنة صغيرة عالقة بين الكثبان وقدها إلى خارج الوادي.'], 3, 17.7, 35, 3400, ['boreal','summit']),
];
// Preserve the two non-contract activities of the original solo menu.
for (const r of regions) {
  const sample = missions.find(m => m.mapId === r.id && m.id === r.timeRoute);
  missions.push(
    route(r.id + '-free', r.id, 'freeroam', ['Free roam','تجوّل حر'],
      ['Explore the trail network at your own pace. No time limit or delivery target.',
       'استكشف شبكة الطرق على مهل دون حد زمني أو وجهة إلزامية.'], r.difficulty, r.distance, null, null, [r.scene]),
    route(r.id + '-time', r.id, 'challenge', ['Time trial','سباق مع الوقت'],
      ['Follow the ridge markers to the last checkpoint before the time limit.',
       'اتبع علامات الطريق إلى نقطة التفتيش الأخيرة قبل انتهاء الوقت.'], r.difficulty, sample?.distance ?? r.distance,
      (sample?.duration ?? 30) - 5, null, [r.scene])
  );
}
const missionById = (id) => missions.find(m => m.id === id);
const routesFor = (mapId) => missions.filter(m => m.mapId === mapId);
