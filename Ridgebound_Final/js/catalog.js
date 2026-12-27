'use strict';
// Local room samples, translations, settings and legacy profile migration.
const servers = [
  { name: 'Timber Crew', loc: 0, people: ['PINE_07', 'LOKI'], ping: 32, code: 'PINE24' },
  { name: 'Frostline', loc: 1, people: ['NORTH'], ping: 48, code: 'SNOW82' },
  { name: 'Dust Devils', loc: 2, people: ['COYOTE', 'ROOK', 'RIO'], ping: 66, code: 'MESA33' },
  { name: 'Trail Seekers', loc: 0, people: ['JUNO'], ping: 84, code: 'TRAIL4' },
];
const actions = [
  ['up', 'Navigate up', 'للأعلى'],
  ['down', 'Navigate down', 'للأسفل'],
  ['left', 'Decrease / left', 'تقليل / يسار'],
  ['right', 'Increase / right', 'زيادة / يمين'],
  ['select', 'Select', 'اختيار'],
  ['back', 'Back', 'رجوع'],
  ['previous', 'Previous tab / scene', 'التبويب أو المشهد السابق'],
  ['next', 'Next tab / scene', 'التبويب أو المشهد التالي'],
];
const defaults = {
  language: 'en',
  units: 'metric',
  resolution: 1,
  quality: 2,
  vsync: true,
  motion: true,
  master: 72,
  music: 48,
  effects: 64,
  muted: false,
  sensitivity: 48,
  controller: true,
  deadzone: 20,
  rumble: true,
  bindings: {
    up: 'ArrowUp',
    down: 'ArrowDown',
    left: 'ArrowLeft',
    right: 'ArrowRight',
    select: 'Enter',
    back: 'Escape',
    previous: 'KeyQ',
    next: 'KeyE',
  },
  name: 'DRIVER_01',
  vehicle: 0,
  scene: 0,
  lastRoom: null,
};
const resolutions = [
  [1280, 720],
  [1920, 1080],
  [2560, 1440],
  [3840, 2160],
];
const categories = {
  graphics: ['resolution', 'display', 'quality', 'vsync', 'motion'],
  audio: ['master', 'music', 'effects', 'muted'],
  controls: ['bindings', 'sensitivity', 'controller', 'deadzone', 'rumble'],
  gameplay: ['language', 'units'],
};
const labels = {
  newGame: ['New game', 'رحلة جديدة'],
  load: ['Load game', 'تحميل رحلة'],
  convoy: ['Convoy setup', 'تجهيز القافلة'],
  picker: ['Vehicle roster', 'قائمة المركبات'],
  maps: ['Map selection', 'اختيار الخريطة'],
  regionDetails: ['Region details', 'تفاصيل المنطقة'],
  missions: ['Mission selection', 'اختيار المهمة'],
  briefing: ['Mission briefing', 'إحاطة المهمة'],
  depart: ['Start journey', 'ابدأ الرحلة'],
  showcase: ['Vehicle showcase', 'معرض المركبات'],
  lead: ['Lead vehicle', 'مركبة القيادة'],
  support: ['Support vehicle', 'مركبة مرافقة'],
  change: ['Change vehicle', 'تغيير المركبة'],
  remove: ['Remove vehicle', 'إزالة المركبة'],
  add: ['Add vehicle', 'إضافة مركبة'],
  slot: ['Save slot', 'خانة حفظ'],
  empty: ['Empty slot', 'خانة فارغة'],
  createSave: ['Create save', 'إنشاء ملف حفظ'],
  saveNow: ['Save now', 'حفظ الآن'],
  saveName: ['Save name', 'اسم ملف الحفظ'],
  rename: ['Rename', 'تغيير الاسم'],
  delete: ['Delete', 'حذف'],
  resume: ['Load', 'تحميل'],
  incompatible: ['Unreadable save', 'ملف غير قابل للقراءة'],
  supply: ['Supply delivery', 'توصيل المؤن'],
  rescue: ['Rescue mission', 'مهمة إنقاذ'],
  cargo: ['Heavy cargo transport', 'نقل حمولة ثقيلة'],
  exploration: ['Exploration', 'استكشاف'],
  recovery: ['Vehicle recovery', 'انتشال مركبة'],
  terrain: ['Terrain', 'التضاريس'],
  weather: ['Weather', 'الطقس'],
  altitude: ['Elevation', 'الارتفاع'],
  distance: ['Distance', 'المسافة'],
  reward: ['Reward', 'المكافأة'],
  duration: ['Est. time', 'الزمن المقدّر'],
  recommended: ['Recommended vehicles', 'المركبات الموصى بها'],
  multiplayer: ['Multiplayer', 'اللعب الجماعي'],
  garage: ['Garage', 'المرآب'],
  settings: ['Settings', 'الإعدادات'],
  credits: ['Credits', 'الاعتمادات'],
  exit: ['Exit game', 'خروج من اللعبة'],
  select: ['Select', 'اختيار'],
  navigate: ['Navigate', 'تنقّل'],
  back: ['Back', 'رجوع'],
  cancel: ['Cancel', 'إلغاء'],
  quick: ['Quick join', 'انضمام سريع'],
  create: ['Create room', 'إنشاء غرفة'],
  find: ['Find server', 'البحث عن خادم'],
  code: ['Join with code', 'انضمام برمز'],
  leave: ['Leave room', 'مغادرة الغرفة'],
  join: ['Join room', 'انضم للغرفة'],
  lobby: ['Convoy lobby', 'غرفة الفريق'],
  preview: ['Trail preview', 'معاينة المسار'],
  graphics: ['Graphics', 'الرسومات'],
  audio: ['Audio', 'الصوت'],
  controls: ['Controls', 'التحكّم'],
  gameplay: ['Gameplay', 'اللعب'],
  resolution: ['Resolution', 'دقّة العرض'],
  display: ['Display mode', 'وضع العرض'],
  quality: ['Graphics quality', 'جودة الرسومات'],
  vsync: ['V-Sync', 'المزامنة العمودية'],
  motion: ['Camera motion', 'حركة الكاميرا'],
  master: ['Master volume', 'الصوت العام'],
  music: ['Music volume', 'الموسيقى'],
  effects: ['SFX volume', 'المؤثرات الصوتية'],
  muted: ['Mute all', 'كتم الكل'],
  bindings: ['Keyboard controls', 'مفاتيح التحكم'],
  sensitivity: ['Mouse sensitivity', 'حساسية الماوس'],
  controller: ['Controller support', 'دعم يد التحكّم'],
  rumble: ['Vibration', 'الاهتزاز'],
  deadzone: ['Stick dead zone', 'نطاق تجاهل العصا'],
  language: ['Language', 'اللغة'],
  units: ['Units', 'وحدات القياس'],
  reset: ['Reset tab', 'استعادة إعدادات التبويب'],
  driver: ['Local profile', 'ملف محلّي'],
  home: ['Main menu', 'القائمة الرئيسية'],
  active: ['Selected', 'مختارة'],
  profile: ['Driver name', 'اسم السائق'],
  vehicle: ['Vehicle', 'المركبة'],
  region: ['Region', 'المنطقة'],
  mode: ['Activity', 'النشاط'],
  capacity: ['Crew limit', 'حجم الفريق'],
  access: ['Visibility', 'خصوصية الغرفة'],
  freeroam: ['Free roam', 'تجوّل حرّ'],
  expedition: ['Expedition', 'رحلة استكشاف'],
  challenge: ['Time trial', 'سباق مع الوقت'],
  continue: ['Continue', 'متابعة'],
  start: ['Start preview', 'ابدأ المعاينة'],
  online: ['Local simulation', 'محاكاة محليّة'],
  edit: ['Edit', 'تعديل'],
  ready: ['Ready', 'جاهز'],
  unready: ['Not ready', 'غير جاهز'],
};
const STORE = 'ridgebound.menu.1';
function initialProfile() {
  const p = JSON.parse(JSON.stringify(defaults));
  try {
    const v = JSON.parse(localStorage.getItem(STORE));
    if (!v) return p;
    for (const k of Object.keys(p)) {
      if (typeof p[k] === 'boolean' && typeof v[k] === 'boolean') p[k] = v[k];
      if (typeof p[k] === 'number' && Number.isInteger(v[k])) {
        const max =
          {
            vehicle: fleet.length - 1,
            scene: regions.length - 1,
            quality: 3,
            resolution: resolutions.length - 1,
            deadzone: 80,
          }[k] ?? 100;
        if (v[k] >= 0 && v[k] <= max) p[k] = v[k];
      }
    }
    // Numeric indices keep old profiles readable. Prefer IDs after content reordering.
    if (v.vehicleId) p.vehicle = Math.max(0,fleet.findIndex(item => item.id === v.vehicleId));
    if (v.sceneId) p.scene = Math.max(0,regions.findIndex(item => item.id === v.sceneId));
    if (v.language === 'ar') p.language = 'ar';
    if (v.units === 'imperial') p.units = 'imperial';
    if (typeof v.name === 'string' && v.name.trim()) p.name = v.name.slice(0, 16);
    const keys = Object.keys(p.bindings);
    if (
      keys.every((k) => typeof v.bindings?.[k] === 'string' && /^[A-Za-z0-9]{1,24}$/.test(v.bindings[k])) &&
      new Set(keys.map((k) => v.bindings[k])).size === keys.length
    ) {
      keys.forEach((k) => (p.bindings[k] = v.bindings[k]));
    }
    const r = v.lastRoom;
    if (r?.mapId) r.loc = regions.findIndex(item => item.id === r.mapId);
    if (
      r &&
      typeof r.name === 'string' &&
      typeof r.code === 'string' &&
      /^[A-Z0-9]{6}$/.test(r.code) &&
      [2, 3, 4].includes(r.max) &&
      Number.isInteger(r.loc) &&
      regions[r.loc] &&
      Array.isArray(r.people)
    ) {
      p.lastRoom = {
        code: r.code,
        loc: r.loc,
        max: r.max,
        name: r.name.slice(0, 24),
        people: [],
        private: !!r.private,
      };
    }
  } catch {
    /* A disabled or corrupt store must never block the menu. */
  }
  return p;
}
const prefs = initialProfile();
const arabic = () => prefs.language === 'ar';
const t = (en, ar) => (arabic() ? ar : en);
const label = (key) => t(...labels[key]);
const pad = (n) => String(n).padStart(2, '0');
const wrap = (i, len) => ((i % len) + len) % len;
function escapeText(s) {
  return String(s).replace(
    /[&<>"']/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]
  );
}
const imperial = () => prefs.units === 'imperial';
const temp = (f) => (imperial() ? Math.round(f.temp * 1.8 + 32) + '°F' : f.temp + '°C');
const altitude = (f) =>
  Math.round(f.altitude * (imperial() ? 3.28084 : 1)).toLocaleString('en-US') + (imperial() ? ' ft' : ' m');
const distance = (f) => (f.distance * (imperial() ? 0.621371 : 1)).toFixed(1) + (imperial() ? ' mi' : ' km');
