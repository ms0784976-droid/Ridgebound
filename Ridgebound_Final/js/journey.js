'use strict';
/* Journey screens share the existing focus manager and command dispatcher.
   Draft choices stay separate from the read-only garage and persisted records. */
const trip = {
  convoy: [null, null, null], editing: 0, mapId: '', missionId: '',
  slot: -1, record: null, selectedSlot: 0, snapshot: null, slotAction: false,
  runningSince: null, error: false
};
const expeditionViews = {
  convoy: convoyView, picker: pickerView, maps: mapsView, regionDetails: regionDetailsView,
  missions: missionsView, briefing: briefingView, load: loadView, loading: loadingView
};
const selectedMap = () => regionById(trip.mapId);
const selectedMission = () => missionById(trip.missionId);
const role = (i) => i ? label('support') + ' ' + pad(i) : label('lead');
const torque = (v) => imperial() ? Math.round(v.torque * 0.737562) + ' lb-ft' : v.torque + ' Nm';
const clearance = (v) => imperial() ? (v.clearance / 25.4).toFixed(1) + ' in' : v.clearance + ' mm';
const vehicleNames = (ids) => ids.filter(Boolean).map(id => vehicleById(id).name).join('  /  ');
const routeTime = (m) => m.duration ? m.duration + t(' min', ' د') : t('Open', 'مفتوح');
const reward = (m) => m.reward ? m.reward.toLocaleString('en-US') + ' CR' : '—';
const slotLabel = (n) => label('slot') + ' ' + pad(n + 1);
const routeIcon = (kind) => ({freeroam:'map',challenge:'timer'})[kind] || kind;
function difficulty(level) {
  return `<span class="difficulty level${level}"><span dir="ltr">${[1,2,3,4].map(n =>
    `<i class="${n <= level ? 'on' : ''}"></i>`).join('')}</span>${t(...difficultyNames[level - 1])}</span>`;
}
// Fixed four-stage itinerary. Detail screens retain the parent stage.
function itinerary(page, stage, parent) {
  const names = [t('Convoy','القافلة'), t('Map','الخريطة'), t('Mission','المهمة'), t('Briefing','الإحاطة')];
  return `<div class="tripHeader">${head(label(page), label(parent))}
    <ol class="steps">${names.map((s,i) => `<li class="${i===stage?'here':i<stage?'done':''}">
    <b>${i < stage ? icon('check',18) : pad(i+1)}</b>${s}</li>`).join('')}</ol></div>`;
}
function specGrid(v) {
  return `<div class="vehicleSpecs">
    ${stat('gauge', t('Horsepower','القوة'), v.power + ' hp')}
    ${stat('engine', t('Torque','العزم'), torque(v))}
    ${stat('drive', t('Drivetrain','نظام الدفع'), v.drive)}</div>`;
}
function convoyView() {
  const members = trip.convoy.filter(Boolean);
  return `<section class="full convoyScreen">${itinerary('convoy',0,trip.from==='load'?'load':'home')}
    <div class="railTitle">${eyebrow(t('Convoy preview','معاينة القافلة'))}
    <span>${icon('vehicle',24)} <bdi dir="ltr">${members.length} / 3</bdi></span></div>
    <div class="slots">${trip.convoy.map((id,i) => {
      const v = vehicleById(id);
      return `<button class="slot frame ${v?'':'vacant'}" data-nav data-cmd="editSlot:${i}">
        <span class="role">${icon(i?'vehicle':'exploration',25)} ${role(i)}</span>
        ${v ? `<div class="carPhoto"><img loading="lazy" src="${vehicleArt(v)}" alt=""></div>
        <div class="slotInfo"><small>${t(...v.type)}</small><h2 dir="ltr">${v.name}</h2>${specGrid(v)}</div>
        <span class="cardAction">${icon('swap',23)} ${label('change')}</span>` :
        `<div class="emptyMark">${icon('add',51)}<b>${label('add')}</b>
        <small>${i ? t('Optional','اختياري') : t('Required','مطلوب')}</small></div>`}
      </button>`;
    }).join('')}</div>
    <div class="actionLine"><p>${members.length === 1 ?
      t('Travel solo or add up to two support vehicles.', 'انطلق بمفردك أو أضف ما يصل إلى مركبتين مرافقتين.') :
      bdi(vehicleNames(trip.convoy))}</p>${primary('toMaps',label('continue'))}</div></section>`;
}
function pickerView() {
  const slot = trip.editing;
  return `<section class="side picker">${head(label('picker'),label('convoy'))}
    ${eyebrow(role(slot))}<div class="pickList scroll">${fleet.map((v,i) => {
      const pos = trip.convoy.indexOf(v.id);
      const swap = pos !== -1 && pos !== slot;
      const blocked = swap && !trip.convoy[slot];
      const action = blocked ? t('In convoy','ضمن القافلة') : swap ? t('Swap','تبديل') : pos===slot ? t('Keep','إبقاء') : label('add');
      return `<button class="pick ${blocked?'blocked':''}" data-nav data-cmd="assign:${i}" aria-disabled="${blocked}">
        <div class="carPhoto"><img loading="lazy" src="${vehicleArt(v)}" alt=""></div>
        <div><strong dir="ltr">${v.name}</strong><small>${t(...v.type)}</small></div>
        <span>${action} ${icon(blocked || pos===slot ? 'check' : swap ? 'swap':'add',22)}</span>
      </button>`;
    }).join('')}</div>
    <div id="pickDetail"></div>
    ${slot && trip.convoy[slot] ? secondary('removeCar',label('remove'),'close') : ''}
    </section>`;
}
function previewVehicle(i) {
  const v = fleet[i];
  if (!v || $('#pickDetail').dataset.vehicle === v.id) return;
  $('#pickDetail').dataset.vehicle = v.id;
  world.show(vehicleArt(v));
  $('#pickDetail').innerHTML = `<h2 dir="ltr">${v.name}</h2>${specGrid(v)}<p>${t(...v.description)}</p>`;
}
// An occupied destination allows a swap. Adding to an empty slot cannot move the lead out.
function assignVehicle(index) {
  const i = trip.editing, id = fleet[index].id, other = trip.convoy.indexOf(id);
  if (other !== -1 && other !== i) {
    if (!trip.convoy[i]) return toast(t('Already in this convoy', 'المركبة موجودة في القافلة'));
    trip.convoy[other] = trip.convoy[i];
  }
  trip.convoy[i] = id;
  prefs.vehicle = fleet.findIndex(v => v.id === trip.convoy[0]);
  save();
  sound.cue('vehicle');
  go('convoy', i);
}
// Isolate Latin units and signed numbers inside right-to-left strings.
const numeric = (value) => arabic() ? '\u2066' + value + '\u2069' : value;
function mapFacts(r) {
  return `<div class="facts">
    ${stat('peak',label('terrain'),t(...r.ground))}
    ${stat(r.weather,label('weather'),t(...r.forecast) + '  ·  ' + numeric(temp(r)))}
    ${stat('pin',label('altitude'),altitude(r))}
    ${stat('route',t('Trail network','شبكة الطرق'),distance(r))}</div>`;
}
function mapsView() {
  return `<section class="full">${itinerary('maps',1,'convoy')}
    <div class="mapGrid scroll">${regions.map((r,i) =>
      `<button data-nav class="mapCard frame" data-cmd="openMap:${i}">
        <img loading="lazy" src="${regionArt(r)}" alt=""><div class="mapShade"></div>
        <div class="mapTop"><span dir="ltr">${icon('map',25)} ${pad(i+1)}</span>${difficulty(r.difficulty)}</div>
        <div class="mapCopy"><h2>${t(...r.place)}</h2><p>${t(...r.description)}</p>
        ${mapFacts(r)}<div class="cardAction">${t('View region','عرض المنطقة')} ${icon('go',24)}</div></div>
      </button>`).join('')}</div></section>`;
}
function regionDetailsView() {
  const r = selectedMap();
  return `<section class="full">${itinerary('regionDetails',1,'maps')}
    <div class="detailCopy">${difficulty(r.difficulty)}<h2>${t(...r.place)}</h2>
    <p>${t(...r.description)}</p>${mapFacts(r)}
    <article>${eyebrow(t('Trail advisory','حالة المسار'))}<p>${t(...r.advisory)}</p></article>
    ${primary('toMissions',label('missions'))}</div></section>`;
}
function missionStats(m) {
  return `<div class="missionStats">${stat('route',label('distance'),distance(m))}
    ${stat('timer',m.kind==='challenge'?t('Time limit','المهلة'):label('duration'),routeTime(m))}
    ${stat('gameplay',label('reward'),reward(m))}</div>`;
}
function missionsView() {
  const r = selectedMap();
  return `<section class="full">${itinerary('missions',2,'regionDetails')}
    <div class="railTitle">${eyebrow(t(...r.place))}<span>${icon(r.weather,24)} ${numeric(temp(r))} · ${numeric(altitude(r))}</span></div>
    <div class="split"><div class="missionList scroll">${routesFor(r.id).map((m,i) =>
      `<button data-nav data-cmd="brief:${i}" class="missionRow">
        ${icon(routeIcon(m.kind),35)}<div><strong>${t(...m.title)}</strong><small>${bdi(distance(m))} · ${bdi(routeTime(m))}</small></div>
        ${difficulty(m.difficulty)}${icon('next',21)}</button>`).join('')}</div>
    <div id="contract"></div></div></section>`;
}
function previewMission(i) {
  const r = selectedMap(), m = routesFor(r.id)[i];
  if (!m || $('#contract').dataset.mission === m.id) return;
  $('#contract').dataset.mission = m.id;
  $('#contract').innerHTML = `<div class="contractHero"><img src="${regionArt(r)}" alt="">
    <div>${eyebrow(label(m.kind))}<h2>${t(...m.title)}</h2></div></div>
    <div class="contractCopy"><p>${t(...m.description)}</p>${missionStats(m)}
    <div class="suggest">${icon('vehicle',26)} ${label('recommended')}<bdi>${vehicleNames(m.recommended)}</bdi></div>
    <button class="openBrief" data-cmd="brief:${i}">${label('briefing')} ${icon('go',24)}</button></div>`;
}
function lineup(ids) {
  return `<div class="lineup">${ids.map((id,i) => {
    const v = vehicleById(id);
    return `<div class="member"><div class="carPhoto">${v ? `<img src="${vehicleArt(v)}" alt="">` : icon('vehicle',42)}</div>
      <div><small>${role(i)}</small><strong dir="ltr">${v?.name || '—'}</strong>
      ${v ? `<span dir="ltr">${v.power} hp · ${v.drive}</span>` : ''}</div></div>`;
  }).join('')}</div>`;
}
function briefingView() {
  const r = selectedMap(), m = selectedMission();
  return `<section class="full">${itinerary('briefing',3,'missions')}
    <article class="briefingHero"><img src="${regionArt(r)}" alt=""><div class="briefingCopy">
      <div class="missionTop">${eyebrow(t(...r.place))} ${difficulty(m.difficulty)}</div>
      <h2>${t(...m.title)}</h2><p>${t(...m.description)}</p>${missionStats(m)}</div>
      <div class="conditions">${icon(r.weather)}${t(...r.forecast)} · ${numeric(temp(r))}
        <i></i>${icon('peak')} ${t(...r.ground)} · ${numeric(altitude(r))}</div></article>
    ${lineup(trip.convoy)}
    <div class="actionLine launch">${primary('depart',label('depart'),'play')}
      ${secondary('back',label('back'))}<span>${trip.slot >= 0 ? slotLabel(trip.slot) : t('No free save slots','لا توجد خانات حفظ شاغرة')}</span></div>
    </section>`;
}
function loadingView() {
  return `<section class="previewView loading">${eyebrow(t('Preparing route','جارٍ تجهيز المسار'))}
    <h1>${t(...selectedMap().place)}</h1><div class="scanLine"></div></section>`;
}
function journeyPreview() {
  const m = selectedMission(), r = selectedMap();
  return `<section class="previewView soloPreview">${eyebrow(label('preview'))}
    <h1>${t(...r.place)}</h1>
    <div class="inlineData">${icon(routeIcon(m.kind))} ${t(...m.title)}<i></i>${numeric(distance(m))}<i></i>${icon(r.weather)} ${numeric(temp(r))}</div>
    <div class="inlineData">${icon('vehicle')}${bdi(vehicleNames(trip.convoy))}</div>
    <div class="fileStatus">${saveStatus()}</div></section>
    <button class="hudRestore" data-cmd="hud" aria-label="${t('Show HUD','إظهار الواجهة')}"></button>`;
}

// The slot browser previews on focus. Confirm moves into a separate group of actions.
function playtime(seconds) {
  return [Math.floor(seconds / 3600), Math.floor(seconds / 60) % 60, Math.floor(seconds) % 60].map(pad).join(':');
}
function dateStamp(ms) {
  return new Date(ms).toLocaleString(arabic()?'ar-EG':'en-GB',
    { day:'2-digit', month:'short', year:'numeric', hour:'2-digit', minute:'2-digit' });
}
function loadView() {
  const list = saves.list();
  return `<section class="full loadScreen"><div class="tripHeader">${head(label('load'))}
    <div class="storageLabel">${icon('load')} ${saves.available() ?
      t('Local storage','التخزين المحلي') : t('Storage unavailable','التخزين غير متاح')} · <bdi dir="ltr">${list.filter(Boolean).length} / ${saves.count}</bdi></div></div>
    <div class="saveGrid"><div class="fileList scroll">${list.map((s,i) => {
      const r = s && !s.invalid && regionById(s.mapId);
      return `<button data-nav class="fileRow" data-cmd="file:${i}">
        <b dir="ltr">${pad(i+1)}</b><div class="miniMap">${r?`<img src="${regionArt(r)}" alt="">`:icon(s?'close':'add',37)}</div>
        <div><strong>${r?bdi(s.name):label(s?'incompatible':'empty')}</strong>
        <small>${r?dateStamp(s.updatedAt):s?t('Check save version','تحقق من إصدار الملف'):label('createSave')}</small></div>${icon('next',24)}</button>`;
    }).join('')}</div><div id="saveDetails"></div></div></section>`;
}
function showSlot(i) {
  if (i < 0 || i >= saves.count) return;
  trip.selectedSlot = i;
  const s = trip.snapshot = saves.read(i);
  $$('.fileRow').forEach((el,j) => el.classList.toggle('current',j===i));
  const panel = $('#saveDetails');
  if (!s || s.invalid) {
    panel.innerHTML = `<div class="noFile">${icon(s?'load':'map',72)}${eyebrow(slotLabel(i))}
      <h2>${label(s?'incompatible':'empty')}</h2>
      <p>${s?t('This file cannot be loaded in this version. Delete it only if you no longer need it.',
        'لا يمكن قراءة الملف في هذا الإصدار. احذفه فقط إذا لم تعد بحاجة إليه.') :
        t('Set up a convoy and a route. Your first save is created when you start the journey.',
        'جهّز قافلة واختر مساراً. يُنشأ أول ملف حفظ عند بدء الرحلة.')}</p>
      ${s ? secondary('delete',label('delete'),'trash') : primary('createSave',label('createSave'),'add')}</div>`;
    return;
  }
  const r = regionById(s.mapId), m = missionById(s.missionId);
  panel.innerHTML = `<div class="contractHero"><img src="${regionArt(r)}" alt="">
    <div>${eyebrow(slotLabel(i))}<h2>${bdi(s.name)}</h2></div></div>
    <div class="fileInfo">${stat('map',label('region'),t(...r.place))}
    ${stat('gameplay',t('Last mission','آخر مهمة'),t(...m.title))}
    ${stat('timer',t('Play time','وقت اللعب'),playtime(s.playSeconds))}
    ${stat('load',t('Last save','آخر حفظ'),dateStamp(s.updatedAt))}
    ${stat('garage',t('Unlocked vehicles','المركبات المتاحة'),s.unlocked.length)}
    ${stat('gauge',t('Progress','التقدم'),s.progress + '%')}
    <div class="suggest">${icon('vehicle',25)} ${bdi(vehicleNames(s.convoy))}</div>
    <div class="fileActions">${primary('resume',label('resume'),'play')}${secondary('rename',label('rename'),'edit')}
      ${secondary('delete',label('delete'),'trash')}</div></div>`;
}
function storageError(error) {
  toast(error.code === 'conflict' ? t('Slot changed in another tab. Reopen the save list.',
    'تغيّر الملف في تبويب آخر. أعد فتح قائمة الحفظ.') :
    t('Could not save changes. Check local storage.', 'تعذّر حفظ التغييرات. تحقق من التخزين المحلي.'));
}
function manageFile(type) {
  const i = trip.selectedSlot, s = trip.snapshot;
  try {
    if (type === 'delete') saves.remove(i,s.revision);
    else {
      const name = $('#nameField').value.trim();
      if (!name) return toast(t('Enter a name first.', 'أدخل اسماً أولاً.'));
      saves.write(i,{...s,name},s.revision);
    }
    go('load',i);
    toast(type === 'delete' ? t('Save deleted','حُذف الملف') : t('Save renamed','تغيّر اسم الملف'));
  } catch (error) {
    go('load',i);
    storageError(error);
  }
}
// Only time spent in a visible solo preview contributes to the save.
function saveStatus() {
  if (trip.slot < 0 || trip.error) return t('Unsaved preview', 'معاينة غير محفوظة');
  return icon('check',21) + slotLabel(trip.slot) + ' · ' + bdi(trip.record.name);
}
function commitJourney(manual = false) {
  if (trip.runningSince !== null) {
    const now = performance.now();
    trip.record.playSeconds += (now - trip.runningSince) / 1000;
    trip.runningSince = now;
  }
  if (trip.slot < 0) {
    if (!manual) return;
    trip.slot = saves.list().indexOf(null);
    if (trip.slot >= 0) trip.record.name = prefs.name + ' / ' + pad(trip.slot + 1);
  }
  if (trip.slot < 0) {
    toast(t('All slots are full. No save was overwritten.', 'الخانات ممتلئة. لم يُستبدل أي ملف.'));
    return;
  }
  try {
    trip.record = saves.write(trip.slot, trip.record, trip.record.revision ?? null);
    trip.error = false;
    if (manual) toast(t('Journey saved', 'حُفظت الرحلة'));
  } catch (error) {
    trip.error = true;
    storageError(error);
  }
  if ($('.fileStatus')) $('.fileStatus').innerHTML = saveStatus();
}
function pauseJourney() {
  if (trip.runningSince === null) return;
  commitJourney();
  trip.runningSince = null;
}
function resumeClock() {
  if (!document.hidden && ui.page === 'preview' && !inRoom() && trip.runningSince === null)
    trip.runningSince = performance.now();
}
document.addEventListener('visibilitychange', () => document.hidden ? pauseJourney() : resumeClock());
addEventListener('pagehide', pauseJourney);
addEventListener('pageshow', resumeClock);
setInterval(() => { if (trip.runningSince !== null && !trip.error) commitJourney(); }, 15000);

function beginJourney(slot = saves.list().indexOf(null), from = 'main') {
  Object.assign(trip, { slot, from, convoy: [fleet[prefs.vehicle].id,null,null],
    mapId: '', missionId: '', record: null, error: false });
  go('convoy');
}
function loadJourney() {
  const s = saves.read(trip.selectedSlot);
  if (!s || s.invalid || s.revision !== trip.snapshot?.revision) {
    go('load',trip.selectedSlot);
    return storageError({code:'conflict'});
  }
  Object.assign(trip,{convoy:[...s.convoy],mapId:s.mapId,missionId:s.missionId,record:s,
    slot:trip.selectedSlot,from:'load',error:false});
  depart(true);
}
// Decode the actual route and roster pictures before revealing the preview. Back cancels.
async function depart(loaded = false) {
  const returnPage = loaded ? 'load' : 'briefing';
  ui.returnTo = returnPage;
  go('loading');
  const request = trip.request = {};
  const images = [regionArt(selectedMap()), ...trip.convoy.filter(Boolean).map(id => vehicleArt(vehicleById(id)))];
  try {
    await Promise.all(images.map(src => { const img = new Image(); img.src = src; return img.decode(); }));
  } catch {
    if (trip.request === request && ui.page === 'loading') {
      back();
      toast(t('Route image unavailable', 'صورة المسار غير متاحة'));
    }
    return;
  }
  if (trip.request !== request || ui.page !== 'loading') return;
  if (!loaded) {
    trip.record = {
      name: prefs.name + ' / ' + pad(trip.slot + 1), playSeconds: 0,
      progress: 0, unlocked: fleet.map(v => v.id), ...trip.record,
      convoy: [...trip.convoy], mapId: trip.mapId, missionId: trip.missionId
    };
  }
  sound.cue('ignite');
  go('preview');
  resumeClock();
  if (!loaded) commitJourney(true);
}
function journeyBack() {
  switch (ui.page) {
    case 'convoy': return trip.from === 'load' ? go('load',trip.selectedSlot) : home('newGame');
    case 'picker': return go('convoy',trip.editing);
    case 'maps': return go('convoy',3);
    case 'regionDetails': return go('maps',regions.indexOf(selectedMap()));
    case 'missions': return go('regionDetails');
    case 'briefing': return go('missions',routesFor(trip.mapId).indexOf(selectedMission()));
    case 'loading':
    case 'preview':
      pauseJourney();
      return ui.returnTo === 'load' ? go('load',trip.selectedSlot) : go('briefing');
    case 'load': return ui.cursor >= saves.count ? highlight(trip.selectedSlot) : home('load');
  }
}
function journeyFocus(index) {
  switch (ui.page) {
    case 'picker': return previewVehicle(index);
    case 'missions': return previewMission(index);
    case 'load':
      trip.slotAction = index >= saves.count;
      if (index < saves.count && (index !== trip.selectedSlot || !$('#saveDetails').children.length)) showSlot(index);
  }
}
const journeyCommands = {
  newGame: () => beginJourney(),
  editSlot(index) {
    trip.editing = index;
    const current = trip.convoy[index];
    const choice = fleet.findIndex(v => current ? v.id === current : !trip.convoy.includes(v.id));
    go('picker', Math.max(0,choice));
  },
  assign: assignVehicle,
  removeCar() {
    if (trip.editing > 0) trip.convoy[trip.editing] = null;
    go('convoy',trip.editing);
  },
  toMaps: () => go('maps', Math.max(0,regions.indexOf(selectedMap()))),
  openMap(index) {
    if (trip.mapId !== regions[index].id) trip.missionId = '';
    trip.mapId = regions[index].id;
    go('regionDetails');
  },
  toMissions: () => go('missions',Math.max(0,routesFor(trip.mapId).indexOf(selectedMission()))),
  brief(index) {
    trip.missionId = routesFor(trip.mapId)[index].id;
    go('briefing');
  },
  depart: () => depart(),
  load: () => go('load'),
  file(index) { showSlot(index); highlight(saves.count); },
  createSave: () => beginJourney(trip.selectedSlot,'load'),
  resume: loadJourney,
  rename: () => modal('rename'),
  delete: () => modal('delete'),
  saveNow: () => commitJourney(true)
};
