'use strict';
/* RIDGEBOUND · UI state and view components
   Routes render markup. Commands below own all mutations and transitions.
   The input adapters in js/input.js route keyboard, pointer and gamepad to the same commands. */
const ui = {
  page: 'splash',
  cursor: 0,
  modal: null,
  tab: 0,
  selected: prefs.vehicle,
  room: null,
  ready: false,
  form: { loc: 0, access: 0, capacity: 4 },
  list: servers.slice(),
  timer: 0,
  remap: '',
  returnTo: 'briefing',
  from: 'main',
  hidden: false,
  source: 'keyboard',
};
const menuKeys = ['newGame', 'load', 'multiplayer', 'garage', 'settings', 'credits', 'exit'];
const mpKeys = ['quick', 'create', 'find', 'code', 'back'];
const screenEl = $('#screen'),
  overlay = $('#overlay');
const bdi = (value) => `<bdi>${escapeText(value)}</bdi>`;
const keycap = (key) => `<kbd dir="ltr">${escapeText(key)}</kbd>`;
const slashes = '<i class="slashes" aria-hidden="true"></i>';
const keyName = (code) =>
  ({
    ArrowUp: '↑',
    ArrowDown: '↓',
    ArrowLeft: '←',
    ArrowRight: '→',
    Escape: 'Esc',
    Enter: 'Enter',
    Space: 'Space',
    Backspace: 'Bksp',
  })[code] || code.replace(/^(Key|Digit|Numpad)/, '');
const padNames = {
  save: 'X', profile: 'Y', returnHome: 'Y',
  up: '↑',
  down: '↓',
  left: '←',
  right: '→',
  select: 'A',
  back: 'B',
  previous: 'LB',
  next: 'RB',
};
const hotkey = (act) => keycap(ui.source === 'pad' ? padNames[act] : act === 'save' ? 'F5' : act === 'returnHome' ? 'Home' : keyName(prefs.bindings[act]));
const settingTab = () => Object.keys(categories)[ui.tab];
const inRoom = () => ui.page === 'lobby' || (ui.page === 'preview' && ui.returnTo === 'lobby');
// Keep the home scene and showcase photographs independent of the route.
function backdrop() {
  if (ui.page === 'garage') return vehicleArt(fleet[ui.selected]);
  if (ui.page === 'picker') return vehicleArt(fleet[ui.cursor] || vehicleById(trip.convoy[trip.editing] || trip.convoy[0]));
  if (ui.page === 'convoy') return vehicleArt(vehicleById(trip.convoy[0]));
  if (inRoom()) return regionArt(regions[ui.room.loc]);
  if (ui.page === 'create') return regionArt(regions[ui.form.loc]);
  if (['regionDetails','missions','briefing','loading','preview'].includes(ui.page)) return regionArt(selectedMap());
  if (ui.page === 'maps' || ui.page === 'load') return regionArt(regions[prefs.scene]);
  return vehicleArt(vehicleById(regions[prefs.scene].scene));
}
// Common widgets and navigation hints.
function logo() {
  return `<div class="logo" dir="ltr"><img src="assets/ui/ridgebound.svg" alt="Ridgebound">
    <div class="subtitle">Off-Road Convoy Simulator</div></div>`;
}
function profile() {
  return `<button class="profile" data-cmd="profile" title="${label('edit')}" aria-label="${label('profile')}">
    <div class="driver-copy"><strong>${bdi(prefs.name)}</strong><small><i></i>${label('driver')}</small></div>
    <div class="badge"><img src="assets/ui/mark.svg" alt=""></div></button>`;
}
function menu(keys) {
  const glyph = { newGame: 'play', create: 'add', find: 'search', exit: 'power' };
  return `<nav class="menu">${keys
    .map(
      (k) => `
    <button data-nav data-cmd="${k}" class="menuItem">
      <i class="swipe" aria-hidden="true"></i>
      <span class="itemIcon">${icon(glyph[k] || k, 35)}</span>
      <span class="itemLabel">${label(k)}</span>
      <span class="endArrow">${icon('next', 27)}</span>
    </button>`
    )
    .join('')}</nav>`;
}
function iconButton(cmd, glyph, text, size = 26) {
  return `<button class="iconButton" data-cmd="${cmd}" aria-label="${text}" title="${text}">${icon(glyph, size)}</button>`;
}
function soundButton() {
  return iconButton(
    'mute',
    prefs.muted ? 'mute' : 'audio',
    prefs.muted ? t('Unmute', 'شغّل الصوت') : label('muted')
  );
}
function displayButton() {
  return iconButton(
    'fullscreen',
    document.fullscreenElement ? 'shrink' : 'expand',
    document.fullscreenElement ? t('Windowed', 'نافذة') : t('Fullscreen', 'ملء الشاشة')
  );
}
function scenePicker() {
  const f = regions[prefs.scene];
  return `<div class="scenePicker" dir="ltr">
    <div class="sceneInfo">
      <div class="sceneTitle">${icon('pin', 23)}${bdi(t(...f.place))}</div>
      <div class="weather">${icon(f.weather, 20)} ${bdi(t(...f.forecast))} · <bdi dir="ltr">${temp(f)}</bdi><i></i>${icon('peak', 20)} ${altitude(f)}</div>
    </div>
    <div class="sceneButtons">
      ${iconButton('prevScene', 'prev', t('Previous scene', 'المشهد السابق'))}
      <div class="segments">${regions.map((x, i) => `<i class="${i === prefs.scene ? 'lit' : ''}"></i>`).join('')}</div>
      ${iconButton('nextScene', 'next', t('Next scene', 'المشهد التالي'))}
    </div>
  </div>`;
}
function hint(keys, text, cmd = '') {
  const tag = cmd ? 'button' : 'span';
  return `<${tag} class="hint" ${cmd ? 'data-cmd="' + cmd + '"' : ''}><span class="keyset" dir="ltr">${keys.map(hotkey).join('')}</span>${text}</${tag}>`;
}
function footer() {
  let prompts = '';
  const pg = ui.page;
  if (pg === 'splash') prompts = '<span class="version" dir="ltr">V 0.2.0</span>';
  else if (pg === 'preview') {
    prompts = hint(['select'], ui.hidden ? t('Show HUD','إظهار الواجهة') : t('Hide HUD','إخفاء الواجهة'), 'hud');
    if (!inRoom()) prompts += hint(['save'],label('saveNow'),'saveNow') +
      hint(['returnHome'],label('home'),'returnHome');
    prompts += hint(['back'],label('back'),'back');
  } else {
    if (!['credits','quick','garage','loading','regionDetails'].includes(pg))
      prompts += hint(['up','down'],label('navigate'));
    if (['garage','create','settings','main','maps','convoy'].includes(pg))
      prompts += hint(['left','right'],pg === 'garage' ? label('vehicle') : pg === 'main' ? label('region') : t('Change','تغيير'));
    if (pg === 'code' && ui.source === 'pad') prompts += hint(['profile'],t('Use code','استخدام الرمز'),'example');
    if (pg === 'main' && ui.source === 'pad') prompts += hint(['profile'],label('profile'),'profile');
    if (pg === 'settings') prompts += hint(['previous', 'next'], t('Tabs', 'التبويبات'));
    if (!['credits','quick','settings','garage','loading'].includes(pg)) prompts += hint(['select'],label('select'),'select');
    if (pg !== 'main') prompts += hint(['back'], ['quick','loading'].includes(pg) ? label('cancel') : label('back'),'back');
  }
  return `<footer class="${pg === 'splash' ? 'opening' : ''}"><div class="hintList">${prompts}</div>
    <div class="utility">${soundButton()}<i></i>${displayButton()}</div></footer>`;
}
function head(title, parent = label('home'), target = 'back') {
  return `<header class="subhead"><button data-cmd="${target}" class="crumb">${icon('back', 22)}${parent}</button>
    <h1>${title}</h1></header>`;
}
function primary(cmd, text, glyph = 'go') {
  return `<button data-cmd="${cmd}" data-nav data-glyph="${glyph}" class="primary">${text}${icon(glyph, 27)}</button>`;
}
function secondary(cmd, text, glyph = 'back') {
  return `<button data-cmd="${cmd}" data-nav class="secondary">${icon(glyph, 23)}${text}</button>`;
}
function eyebrow(text) {
  return `<div class="eyebrow">${slashes}${text}</div>`;
}
function stat(glyph, key, value) {
  return `<div class="stat">${icon(glyph, 26)}<span>${key}</span><strong>${bdi(value)}</strong></div>`;
}
// Front end, vehicle selection, and solo preview.
function splashView() {
  return `<section class="splashLayout">${logo()}
    <button data-nav data-cmd="start" class="start"><span>${t('Press any key', 'اضغط أي زر')}</span>${icon('go', 32)}</button>
    </section>`;
}
function mainView() {
  return `${profile()}<section class="homeLayout">${logo()}${menu(menuKeys)}</section>${scenePicker()}`;
}
function garageView() {
  const i = ui.selected, f = fleet[i];
  return `<section class="side garageView">${head(label('garage'))}
    <div class="vehicleBar">${eyebrow(label('showcase'))}<small dir="ltr">${pad(i+1)} / ${pad(fleet.length)}</small></div>
    <div class="filmstrip scroll" dir="ltr">
      ${fleet.map((v,k) => `<button class="thumb ${i===k?'current':''}" data-cmd="vehicle:${k}" aria-label="${v.name}" aria-pressed="${i===k}"><img loading="lazy" src="${vehicleArt(v)}" alt=""></button>`).join('')}
    </div>
    <div class="vehicleHead" dir="ltr">${iconButton('prevCar','prev',t('Previous vehicle','المركبة السابقة'))}<h2>${f.name}</h2>${iconButton('nextCar','next',t('Next vehicle','المركبة التالية'))}</div>
    <div class="stats">
      ${stat('vehicle', t('Vehicle class', 'فئة المركبة'), t(...f.type))}
      ${stat('engine', t('Engine type', 'نوع المحرك'), f.engine)}
      ${stat('gauge', t('Horsepower', 'القوة'), f.power + ' hp')}
      ${stat('refresh', t('Torque', 'العزم'), torque(f))}
      ${stat('drive', t('Drivetrain', 'نظام الدفع'), f.drive)}
      ${stat('peak', t('Ground clearance', 'الخلوص الأرضي'), clearance(f))}
    </div>
    <p>${t(...f.description)}</p></section>
    <div class="modelViewport" role="img" aria-label="${f.name}"></div>`;
}
function row(id, name, value, extra = '') {
  return `<div class="option" data-nav data-item="${id}">
    <span>${name}</span><div class="choices" dir="ltr">
    ${iconButton('change:' + id + ':-1', 'prev', t('Previous', 'السابق') + ' · ' + name, 21)}
    <button class="choice" data-cmd="change:${id}:1">${bdi(value)}</button>
    ${iconButton('change:' + id + ':1', 'next', t('Next', 'التالي') + ' · ' + name, 21)}</div>${extra}</div>`;
}
function previewView() {
  if (!inRoom()) return journeyPreview();
  const r = regions[ui.room.loc];
  return `<section class="previewView">${eyebrow(label('preview'))}<h1>${t(...r.place)}</h1>
    <div class="inlineData">${label('multiplayer')}<i></i>${label('online')}<i></i>${bdi(ui.room.name)}</div></section>
    <button class="hudRestore" data-cmd="hud" aria-label="${t('Show HUD','إظهار الواجهة')}"></button>`;
}

// Local convoy simulation. No network client is involved.
function multiplayerView() {
  return `<section class="side mpView">${head(label('multiplayer'))}
    ${eyebrow(label('online'))}${menu(mpKeys)}</section>`;
}
function mpHead(id) {
  return head(label(id), label('multiplayer')) + eyebrow(label('online'));
}
function quickView() {
  return `<section class="side">${mpHead('quick')}
    <div class="scan"><div class="signal">${icon('signal', 64)}</div>
    <h2>${t('Matching crews', 'جارٍ البحث عن فريق')}</h2>
    <p>${t('Looking for an open seat…', 'نبحث عن مقعد شاغر…')}</p><div class="scanLine"></div></div>
    ${secondary('back', label('cancel'), 'close')}</section>`;
}
function createView() {
  const f = ui.form;
  return `<section class="side">${mpHead('create')}<div class="setup">
    ${row('region', label('region'), t(...regions[f.loc].place))}
    ${row('access', label('access'), f.access ? t('Code only', 'برمز فقط') : t('Public', 'عامة'))}
    ${row('capacity', label('capacity'), f.capacity + ' ' + t('drivers', 'سائقين'))}
    </div><p class="setupHint">${t('A six-character code will be saved on this device.', 'يُحفظ رمز الغرفة المكوّن من ستة أحرف وأرقام على هذا الجهاز.')}</p>
    ${primary('host', label('create'), 'add')}</section>`;
}
function findView() {
  const list = prefs.lastRoom && !prefs.lastRoom.private ? [prefs.lastRoom, ...ui.list] : ui.list;
  return `<section class="side findView">${mpHead('find')}
    <div class="serverList">
    ${list
      .map(
        (r) => `<button class="serverRow" data-nav data-cmd="join:${r.code}">
      <div><strong>${bdi(r.name)}</strong><small>${t(...regions[r.loc].place)}</small></div>
      <span>${icon('multiplayer', 21)}${r.people.length + (r === prefs.lastRoom ? 1 : 0)}/${r.max || 4}</span>
      <span>${icon('signal', 21)}${r.ping || 0} ms</span>${icon('next', 20)}</button>`
      )
      .join('')}</div>
    ${secondary('refresh', t('Refresh list', 'تحديث القائمة'), 'refresh')}</section>`;
}
function padEntryHint() {
  return `<div class="padHelp">${t('↑ ↓ Letter   /   → Add   /   ← Delete   /   A Confirm', '↑ ↓ حرف   /   → إضافة   /   ← حذف   /   A تأكيد')}</div>`;
}
function codeView() {
  const example = prefs.lastRoom?.code || servers[0].code;
  return `<section class="side codeView">${mpHead('code')}
    <p>${t('Enter the six-character room code.', 'اكتب رمز الغرفة المكوّن من ست خانات.')}</p>
    <input id="roomCode" dir="ltr" aria-label="${label('code')}" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="6" placeholder="······">
    ${padEntryHint()}<div id="validation" role="alert"></div>
    ${primary('joinCode', label('join'))}
    <button class="sample" data-nav data-cmd="example">${prefs.lastRoom ? t('Use last code', 'آخر رمز') : t('Try a sample code', 'تجربة رمز نموذجي')} <b dir="ltr">${example}</b></button></section>`;
}
function lobbyView() {
  const r = ui.room;
  const players = [prefs.name, ...r.people],
    size = r.max || 4;
  return `<section class="side lobbyView">${head(label('lobby'), label('multiplayer'))}
    ${eyebrow(t(...regions[r.loc].place))}<h2>${bdi(r.name)}</h2>
    <div class="invite"><span>${t('Room code', 'رمز الغرفة')}</span><strong><bdi dir="ltr">${r.code}</bdi></strong></div>
    <div class="roster">
      ${Array.from(
        { length: size },
        (_, i) => `
        <div class="player ${players[i] ? '' : 'empty'}">${icon(players[i] ? 'user' : 'add', 24)}<strong>${bdi(players[i] || t('Open seat', 'مقعد شاغر'))}</strong>
        <small>${i === 0 ? t('You', 'أنت') : ''}</small><span class="${i === 0 && !ui.ready ? 'wait' : ''}">${players[i] ? label(i === 0 && !ui.ready ? 'unready' : 'ready') : ''}</span></div>`
      ).join('')}
    </div>
    ${ui.ready ? primary('preview', label('start'), 'play') : primary('ready', t('Ready up', 'أنا جاهز'), 'check')}
    <div class="lobbyFoot">${ui.ready ? secondary('ready', label('unready'), 'close') : ''}${secondary('back', label('leave'), 'exit')}</div></section>`;
}
// Settings use the catalog to generate rows in a fixed order.
function controlRow(k) {
  const name = label(k),
    v = prefs[k];
  if (k === 'bindings')
    return `<button data-item="bindings" data-nav class="option" data-cmd="bindings">${name}<span class="editkeys">${label('edit')}${icon('next', 21)}</span></button>`;
  if (typeof v === 'number' && !['quality', 'resolution'].includes(k)) {
    const max = k === 'deadzone' ? 80 : 100;
    return `<label data-item="${k}" class="option slider" data-nav><span>${name}</span>
      <div class="range" dir="ltr"><input type="range" min="0" max="${max}" value="${v}" aria-label="${name}" data-range="${k}" style="--fill:${(v / max) * 100}%">
      <output>${v}%</output></div></label>`;
  }
  const options = {
    resolution: resolutions[prefs.resolution].join(' × '),
    display: document.fullscreenElement ? t('Fullscreen', 'ملء الشاشة') : t('Windowed', 'نافذة'),
    quality: [t('Low', 'منخفضة'), t('Medium', 'متوسطة'), t('High', 'عالية'), t('Ultra', 'فائقة')][
      prefs.quality
    ],
    language: arabic() ? 'العربية' : 'English',
    units: imperial() ? t('Imperial', 'أمريكي') : t('Metric', 'متري'),
  };
  return row(k, name, options[k] || (v ? t('On', 'مفعّل') : t('Off', 'متوقف')));
}
function settingNote() {
  const connected = typeof getPad === 'function' && getPad();
  return {
    graphics: t(
      'Resolution scales the artwork. V-Sync previews display-timed effects or a 30 FPS timer.',
      'تحدد الدقة حجم رسم الخلفية. عند إيقاف المزامنة تعمل المؤثرات بمعدل 30 إطاراً في الثانية.'
    ),
    audio: t(
      'Timber   /   Menu theme',
      'Timber   /   موسيقى القائمة'
    ),
    controls: connected
      ? t('Controller connected • D-pad / A / B / LB / RB', 'يد متّصلة • الأسهم / A / B / LB / RB')
      : t(
          'No controller detected. Press a button on your connected gamepad.',
          'لم تُكتشف يد تحكّم. صِلها واضغط أي زر عليها.'
        ),
    gameplay: t(
      'Units update distance, altitude, temperature and vehicle specifications.',
      'تؤثر الوحدات في عرض المسافة والارتفاع ودرجة الحرارة ومواصفات المركبة.'
    ),
  }[settingTab()];
}
function settingsView() {
  return `<section class="side settingsView">${head(label('settings'))}
    <div class="tabs">${Object.keys(categories)
      .map(
        (k, i) =>
          `<button class="tab ${i === ui.tab ? 'current' : ''}" aria-pressed="${i === ui.tab}" data-cmd="tab:${i}">${icon(k, 24)}${label(k)}</button>`
      )
      .join('')}</div>
    <div class="options">${categories[settingTab()].map(controlRow).join('')}</div>
    <div class="settingNote">${settingNote()}</div>
    <div class="saveInfo">${secondary('reset', label('reset'), 'refresh')}<span>${icon('check', 18)}${storeWarning ? t('Session only', 'لهذه الجلسة فقط') : t('Auto-save', 'حفظ تلقائي')}</span></div>
    </section>`;
}
function bindingsView() {
  return `<section class="side bindingsView">${head(label('bindings'), label('settings'))}
    <div class="keyRows">${actions.map(([id, en, ar]) => `<button data-nav data-cmd="bind:${id}" class="option">${t(en, ar)}${keycap(keyName(prefs.bindings[id]))}</button>`).join('')}</div>
    ${secondary('resetKeys', t('Restore keys', 'استعادة الأزرار'), 'refresh')}
    </section>`;
}
function creditsView() {
  return `<section class="side creditsView">${head(label('credits'))}
    ${logo()}<dl>
      <dt>${t('Menu theme', 'موسيقى القائمة')}</dt><dd>Timber</dd>
      <dt>${t('Instrument recordings', 'تسجيلات الآلات')}</dt><dd>Versilian Studios · CC0</dd>
      <dt>${t('Typefaces', 'الخطوط')}</dt><dd>Barlow Condensed · Inter · Noto Sans Arabic</dd>
    </dl>
    ${secondary('back', label('home'))}</section>`;
}
function endedView() {
  return `<section class="endedView">${logo()}<p>${t('Session ended. You can close this tab.', 'انتهت الجلسة. يمكنك الآن إغلاق علامة التبويب.')}</p>
    ${primary('title', t('Return to title', 'العودة إلى البداية'), 'back')}</section>`;
}
// Screen registry, focus restoration and modal layer.
const views = {
  splash: splashView,
  main: mainView,
  ...expeditionViews,
  garage: garageView,
  preview: previewView,
  multiplayer: multiplayerView,
  quick: quickView,
  create: createView,
  find: findView,
  code: codeView,
  lobby: lobbyView,
  settings: settingsView,
  bindings: bindingsView,
  credits: creditsView,
  ended: endedView,
};
const navItems = () => [...(ui.modal ? overlay : screenEl).querySelectorAll('[data-nav]')];
function highlight(index, beep = false) {
  const els = navItems();
  const pos = wrap(index, els.length || 1);
  if (beep && ui.cursor !== pos) sound.cue();
  ui.cursor = pos;
  if (!ui.modal) journeyFocus(pos);
  els.forEach((el, i) => el.classList.toggle('focused', pos === i));
  const active = els[pos];
  if (active?.parentElement.classList.contains('scroll')) reveal(active);
}
// Scroll inside scaled lists without moving the game viewport.
function reveal(el) {
  const parent = el.parentElement;
  const a = el.getBoundingClientRect(), p = parent.getBoundingClientRect();
  const scale = p.width / parent.offsetWidth;
  if (a.bottom > p.bottom + 1) parent.scrollTop += (a.bottom - p.bottom) / scale;
  if (a.top < p.top - 1) parent.scrollTop -= (p.top - a.top) / scale;
  if (a.right > p.right + 1) parent.scrollLeft += (a.right - p.right) / scale;
  if (a.left < p.left - 1) parent.scrollLeft -= (p.left - a.left) / scale;
}
function render(animate = false) {
  root.lang = prefs.language;
  root.dataset.page = ui.page;
  root.dataset.hud = ui.hidden ? 'hidden' : 'shown';
  screenEl.dir = arabic() ? 'rtl' : 'ltr';
  overlay.dir = screenEl.dir;
  world.show(backdrop());
  screenEl.innerHTML = views[ui.page]() + (ui.page === 'ended' ? '' : footer());
  screenEl.classList.remove('enter');
  if (animate) {
    void screenEl.offsetWidth;
    screenEl.classList.add('enter');
  }
  if (!ui.modal) highlight(ui.cursor);
  if (ui.page === 'garage') reveal($('.thumb.current'));
  if (ui.page === 'code') $('#roomCode').focus({ preventScroll: true });
}
function go(page, index = 0) {
  clearTimeout(ui.timer);
  $('#toast').classList.remove('show');
  if (ui.modal) closeModal();
  if (page === 'load') trip.slotAction = false;
  ui.page = page;
  ui.cursor = index;
  ui.hidden = false;
  render(true);
}
function home(item) {
  go('main', Math.max(0, menuKeys.indexOf(item)));
}
function modal(type) {
  const info = {
    delete: [label('delete'), t('Permanently delete this save?', 'هل تريد حذف ملف الحفظ نهائياً؟') + ' ' +
      bdi(trip.snapshot?.name || slotLabel(trip.selectedSlot)), label('delete')],
    rename: [label('saveName'), t('Enter a name for this journey.', 'أدخل اسماً لهذه الرحلة.'), t('Save','حفظ')],
    exit: [
      label('exit'),
      t(
        'End this session? Your local settings will be kept.',
        'هل تريد إنهاء الجلسة؟ ستبقى إعداداتك محفوظة على الجهاز.'
      ),
      label('exit'),
    ],
    reset: [
      label('reset'),
      t('Restore the defaults for this tab?', 'هل تريد استعادة القيم الأصلية لهذا التبويب؟'),
      t('Reset', 'استعادة'),
    ],
    profile: [
      label('profile'),
      t('Choose a local callsign.', 'اختر اسم السائق على هذا الجهاز.'),
      t('Save', 'حفظ'),
    ],
    bind: [
      label('bindings'),
      t(
        'Press a new key. Conflicts swap automatically. Esc cancels.',
        'اضغط مفتاحاً جديداً. إذا كان مستخدماً، يتم تبادل المفتاحين تلقائياً. اضغط Esc للإلغاء.'
      ),
    ],
  }[type];
  ui.modal = type;
  screenEl.inert = true;
  overlay.hidden = false;
  overlay.innerHTML = `<div class="dialog" role="dialog" aria-modal="true" aria-labelledby="dialogTitle">
    ${eyebrow('RIDGEBOUND')}<h2 id="dialogTitle">${info[0]}</h2><p>${info[1]}</p>
    ${['rename','profile'].includes(type) ? `<input id="nameField" dir="auto" aria-label="${info[0]}" autocomplete="off" maxlength="${type==='rename'?32:16}" value="${escapeText(type==='rename'?trip.snapshot.name:prefs.name)}">` : ''}
    ${['rename','profile'].includes(type) ? padEntryHint() : ''}
    ${type === 'bind' ? `<div class="waitingKey">${keycap(keyName(prefs.bindings[ui.remap]))}</div>` : ''}
    <div class="dialogButtons">${secondary('cancel', label('cancel'), 'close')}${info[2] ? primary('accept', info[2], type === 'exit' ? 'power' : 'check') : ''}</div></div>`;
  ui.prior = ui.cursor;
  highlight(['rename','profile'].includes(type) ? 1 : 0);
  if (['rename','profile'].includes(type)) $('#nameField').select();
  else navItems()[0].focus({ preventScroll: true });
}
function closeModal() {
  ui.modal = null;
  overlay.hidden = true;
  overlay.innerHTML = '';
  screenEl.inert = false;
  highlight(ui.prior || 0);
}

// Commands update preferences immediately. Display mode always follows the browser.
function applySetting(key) {
  save();
  sound.levels();
  if (['resolution', 'quality'].includes(key)) world.refresh();
  if (categories.graphics.includes(key)) world.configure();
}
function accept() {
  if (['delete','rename'].includes(ui.modal)) return manageFile(ui.modal);
  if (ui.modal === 'exit') {
    sound.stop(true);
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    go('ended');
    return;
  }
  if (ui.modal === 'profile') {
    const name = $('#nameField').value.trim();
    if (!name) {
      toast(t('Enter a name first.', 'أدخل اسماً أولاً.'));
      $('#nameField').focus();
      return;
    }
    prefs.name = name.slice(0, 16);
    save();
  }
  if (ui.modal === 'reset') {
    for (const k of categories[settingTab()]) {
      if (k === 'display') {
        if (document.fullscreenElement) fullscreen();
        continue;
      }
      prefs[k] = k === 'bindings' ? { ...defaults.bindings } : defaults[k];
    }
    applySetting('quality');
    toast(t('Defaults restored', 'استُعيدت الإعدادات الأصلية'));
  }
  closeModal();
  render();
}
function back() {
  if (ui.modal) {
    closeModal();
    return;
  }
  if (Object.hasOwn(expeditionViews,ui.page) || (ui.page === 'preview' && !inRoom())) return journeyBack();
  switch (ui.page) {
    case 'main':
      modal('exit');
      break;
    case 'bindings':
      go('settings');
      break;
    case 'quick':
    case 'create':
    case 'find':
    case 'code':
      go('multiplayer', mpKeys.indexOf(ui.page));
      break;
    case 'lobby':
      ui.room = null;
      go('multiplayer', mpKeys.indexOf(ui.from));
      break;
    case 'preview':
      go('lobby');
      break;
    case 'splash':
    case 'ended':
      break;
    default:
      home(ui.page);
  }
}
function selectTab(index) {
  ui.tab = wrap(index, Object.keys(categories).length);
  ui.cursor = 0;
  render();
}
function rotate(d) {
  if (ui.modal) return;
  switch (ui.page) {
    case 'main':
      prefs.scene = wrap(prefs.scene + d, regions.length);
      save();
      render();
      break;
    case 'garage':
      ui.selected = wrap(ui.selected + d, fleet.length);
      render();
      break;
    case 'settings':
      selectTab(ui.tab + d);
      break;
  }
}
function change(id, delta) {
  const v = prefs[id];
  switch (id) {
    case 'region':
      ui.form.loc = wrap(ui.form.loc + delta, regions.length);
      break;
    case 'access':
      ui.form.access = 1 - ui.form.access;
      break;
    case 'capacity':
      ui.form.capacity = 2 + wrap(ui.form.capacity - 2 + delta, 3);
      break;
    case 'display':
      fullscreen();
      return;
    case 'bindings':
      go('bindings');
      return;
    default:
      if (id === 'language') prefs.language = arabic() ? 'en' : 'ar';
      else if (id === 'units') prefs.units = imperial() ? 'metric' : 'imperial';
      else if (id === 'resolution') prefs.resolution = wrap(v + delta, resolutions.length);
      else if (id === 'quality') prefs.quality = wrap(v + delta, 4);
      else if (typeof v === 'boolean') prefs[id] = !v;
      else if (typeof v === 'number')
        prefs[id] = Math.min(id === 'deadzone' ? 80 : 100, Math.max(0, v + 5 * delta));
      else return;
      applySetting(id);
      if (id === 'rumble' && prefs.rumble) rumble();
  }
  render();
}
function openRoom(r) {
  ui.from = ui.page;
  ui.room = { ...r, people: r.people.slice() };
  ui.ready = false;
  go('lobby');
}
function host() {
  const alphabet = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
  let code;
  do {
    code = Array.from({ length: 6 }, () => alphabet[Math.floor(Math.random() * alphabet.length)]).join('');
  } while (servers.some((room) => room.code === code) || prefs.lastRoom?.code === code);
  prefs.lastRoom = {
    name: prefs.name + ' / 4×4',
    loc: ui.form.loc,
    max: ui.form.capacity,
    code,
    private: !!ui.form.access,
    people: [],
  };
  save();
  openRoom(prefs.lastRoom);
}
function join(code) {
  const room = code === prefs.lastRoom?.code ? prefs.lastRoom : servers.find((r) => r.code === code);
  if (room) openRoom(room);
  else if ($('#validation')) {
    $('#validation').textContent =
      code.length !== 6
        ? t('Use exactly six letters or digits.', 'يجب أن يتكوّن الرمز من ست خانات.')
        : t('Room not found. Try the sample below.', 'تعذّر العثور على الغرفة. جرّب الرمز أدناه.');
    $('#roomCode').select();
  }
}
// data-cmd uses either an action ID or action:field:direction.
function command(raw) {
  if (!raw) return;
  const [cmd, arg, n] = raw.split(':');
  if (cmd === 'select') {
    navigate('select');
    return;
  }
  if (ui.modal && !['cancel', 'accept', 'back'].includes(cmd)) return;
  if (['back', 'cancel'].includes(cmd)) {
    sound.cue('back');
    back();
    return;
  }
  const cue = { change:'step', start:'ignite', preview:'ignite', tab:'tab', nextScene:'tab',
    prevScene:'tab', vehicle:'vehicle', nextCar:'vehicle', prevCar:'vehicle', removeCar:'vehicle' };
  if (!['assign','depart','resume'].includes(cmd)) sound.cue(cue[cmd] || 'confirm');
  if (Object.hasOwn(journeyCommands,cmd)) return journeyCommands[cmd](Number(arg));
  switch (cmd) {
    case 'start':
      go('main');
      break;
    case 'title':
      sound.stop(false);
      go('splash');
      break;
    case 'profile':
    case 'reset':
    case 'exit':
      modal(cmd);
      break;
    case 'accept':
      accept();
      break;
    case 'mute':
      prefs.muted = !prefs.muted;
      applySetting('muted');
      if (ui.page === 'settings' && settingTab() === 'audio') render();
      else $('.utility [data-cmd="mute"]').outerHTML = soundButton();
      if (!prefs.muted) sound.cue('confirm');
      break;
    case 'fullscreen':
      fullscreen();
      break;
    case 'nextScene':
    case 'nextCar':
      rotate(1);
      break;
    case 'prevScene':
    case 'prevCar':
      rotate(-1);
      break;
    case 'preview':
      ui.returnTo = ui.page;
      go('preview');
      break;
    case 'returnHome':
      if (ui.page === 'preview' && !inRoom()) {
        pauseJourney();
        home(ui.returnTo === 'load' ? 'load' : 'newGame');
      }
      break;
    case 'hud':
      ui.hidden = !ui.hidden;
      root.dataset.hud = ui.hidden ? 'hidden' : 'shown';
      if (!ui.hidden) $('footer').outerHTML = footer();
      break;
    case 'garage':
      ui.selected = prefs.vehicle;
      go('garage');
      break;
    case 'vehicle':
      ui.selected = +arg;
      render();
      break;
    case 'multiplayer':
    case 'credits':
    case 'code':
    case 'find':
      go(cmd);
      break;
    case 'quick':
      go('quick');
      ui.timer = setTimeout(() => {
        if (ui.page === 'quick') openRoom(servers.find((r) => r.loc === prefs.scene) || servers[0]);
      }, 2300);
      break;
    case 'create':
      ui.form = { loc: prefs.scene, access: 0, capacity: 4 };
      go('create');
      break;
    case 'host':
      host();
      break;
    case 'refresh':
      ui.list = ui.list
        .map((r) => ({ ...r, ping: Math.round(22 + Math.random() * 85) }))
        .sort((a, b) => a.ping - b.ping);
      render();
      toast(t('Server list updated', 'حُدّثت قائمة الخوادم'));
      break;
    case 'join':
      join(arg);
      break;
    case 'joinCode':
      join($('#roomCode').value);
      break;
    case 'example':
      $('#roomCode').value = prefs.lastRoom?.code || servers[0].code;
      $('#validation').textContent = '';
      $('#roomCode').focus();
      highlight(0);
      break;
    case 'ready':
      ui.ready = !ui.ready;
      ui.cursor = 0;
      render();
      break;
    case 'settings':
      ui.tab = 0;
      go('settings');
      break;
    case 'tab':
      selectTab(+arg);
      break;
    case 'bindings':
      go('bindings');
      break;
    case 'bind':
      ui.remap = arg;
      modal('bind');
      break;
    case 'resetKeys':
      prefs.bindings = { ...defaults.bindings };
      save();
      render();
      toast(t('Keys restored', 'استُعيدت المفاتيح الأصلية'));
      break;
    case 'change':
      change(arg, +n);
      break;
  }
}
document.addEventListener('fullscreenchange', () => {
  if (ui.page === 'settings' && settingTab() === 'graphics' && !ui.modal) render();
  else if ($('.utility [data-cmd="fullscreen"]'))
    $('.utility [data-cmd="fullscreen"]').outerHTML = displayButton();
});
render(true);
