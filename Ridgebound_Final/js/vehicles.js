'use strict';
// Stable IDs are part of the save format. Artwork keys refer to assets/art/*.png.
const fleet = [
  {
    id: 'summit', art: 'blackpine', name: 'Summit K4',
    type: ['Expedition', 'استكشاف'], engine: '4.2 L  I6 • TD', drive: '4×4 • LOW',
    power: 245, torque: 610, clearance: 310,
    description: [
      'A long-range trail leader. Low gearing keeps the wheels turning steadily through deep ruts and rocky creek beds.',
      'مركبة لقيادة الرحلات الطويلة. تتيح التروس المنخفضة السير بثبات في الأخاديد العميقة ومجاري الأنهار الصخرية.'
    ]
  },
  {
    id: 'boreal', art: 'whitefall', name: 'Boreal H8',
    type: ['Heavy duty', 'نقل ثقيل'], engine: '6.2 L  V8 • TD', drive: '4×4 • LOCK',
    power: 340, torque: 860, clearance: 285,
    description: [
      'A heavy hauler with a high-torque diesel. Locking differentials help it pull a loaded trailer up steep, icy grades.',
      'ناقلة ثقيلة بمحرك ديزل عالي العزم. يساعد قفل التروس التفاضلية على جرّ مقطورة محمّلة عبر المنحدرات الجليدية.'
    ]
  },
  {
    id: 'ember', art: 'redmesa', name: 'Ember S2',
    type: ['Trail scout', 'استطلاع'], engine: '3.6 L  V6 • NA', drive: '4×4 • LOW',
    power: 284, torque: 390, clearance: 365,
    description: [
      'A nimble scout for narrow trails. Generous clearance lets it cross broken sandstone and find a line for the convoy.',
      'مركبة استطلاع رشيقة للممرات الضيقة. يساعدها ارتفاع الهيكل على اجتياز الصخور وإيجاد مسار آمن للقافلة.'
    ]
  }
];
const vehicleById = (id) => fleet.find(v => v.id === id);
const vehicleArt = (v) => 'assets/art/' + v.art + '.png';
