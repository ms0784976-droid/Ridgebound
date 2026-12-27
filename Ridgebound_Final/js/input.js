'use strict';
/* All input methods share the focused row and dispatch the same commands. */
function inputSource(type) {
  if (ui.source === type) return;
  ui.source = type;
  root.dataset.input = type;
  if ($('footer')) $('footer').outerHTML = footer();
}
function navigate(action) {
  if (ui.page === 'splash') {
    command('start');
    return;
  }
  if (ui.page === 'ended') {
    if (action === 'select' || action === 'back') command('title');
    return;
  }
  if (action === 'back') {
    command('back');
    return;
  }
  if (ui.source === 'pad' && ui.page === 'code' && action === 'profile') return command('example');
  if (ui.source === 'pad' && padEntry(action)) return;
  if (!ui.modal && action === 'save' && ui.page === 'preview' && !inRoom()) return command('saveNow');
  if (!ui.modal && action === 'profile' && ui.page === 'preview' && !inRoom()) return command('returnHome');
  if (!ui.modal && action === 'profile' && ui.page === 'main') return command('profile');
  if (!ui.modal && ui.page === 'preview' && action === 'select') {
    command('hud');
    return;
  }
  const items = navItems(),
    active = items[ui.cursor];
  const d = ['up', 'left', 'previous'].includes(action) ? -1 : 1;
  const horizontal = ['left','right'].includes(action);
  if (!ui.modal && ui.page === 'garage' && ['up','down','select'].includes(action)) {
    rotate(d);
    sound.cue('vehicle');
    return;
  }
  if (!ui.modal && horizontal && ['convoy','maps','load','missions','picker','briefing'].includes(ui.page)) {
    highlight(ui.cursor + (arabic() ? -d : d),true);
    return;
  }
  if (action === 'up' || action === 'down' || (ui.modal && ['left', 'right'].includes(action))) {
    highlight(ui.cursor + d, true);
    return;
  }
  if (action === 'select') {
    if (ui.source === 'pad' && $('#nameField')) return command('accept');
    if (active?.dataset.cmd) command(active.dataset.cmd);
    else if (active?.dataset.item) {
      if (active.querySelector('input[type=range]')) sound.cue('confirm');
      else command('change:' + active.dataset.item + ':1');
    }
    return;
  }
  if (ui.modal) return;
  if (['previous', 'next'].includes(action)) {
    if (['main','garage','settings'].includes(ui.page)) {
      rotate(d);
      sound.cue(ui.page === 'garage' ? 'vehicle':'tab');
    } else if (['maps','convoy','picker','missions','load'].includes(ui.page)) {
      highlight(ui.cursor + d,true);
    }
    return;
  }
  if (action === 'left' || action === 'right') {
    if (active?.dataset.item && active.dataset.item !== 'bindings')
      command('change:' + active.dataset.item + ':' + d);
    else if (['garage', 'main', 'settings'].includes(ui.page)) {
      rotate(d);
      sound.cue(ui.page === 'garage' ? 'vehicle':'tab');
    }
  }
}
function assignKey(code) {
  const map = prefs.bindings;
  const existing = Object.keys(map).find((k) => map[k] === code);
  if (existing) map[existing] = map[ui.remap];
  map[ui.remap] = code;
  save();
  closeModal();
  render();
  sound.cue('confirm');
}
let tabbing = false;
document.addEventListener('keydown', (e) => {
  if (e.altKey || e.metaKey || e.ctrlKey || e.isComposing) return;
  sound.start();
  inputSource('keyboard');
  const code = e.code;
  if (code === 'Tab') {
    tabbing = true;
    return;
  }
  if (ui.modal === 'bind') {
    e.preventDefault();
    if (e.repeat) return;
    if (code === 'Escape') {
      command('cancel');
      return;
    }
    if (
      !/^(Key[A-Z]|Digit[0-9]|Arrow(Up|Down|Right|Left)|Numpad[0-9]|Escape|Space|Enter|Backspace|Minus|Equal|BracketLeft|BracketRight|Comma|Period|Slash|Semicolon|Quote)$/.test(
        code
      )
    ) {
      toast(t('Choose a letter, number, arrow or standard key.', 'اختر حرفاً أو رقماً أو سهماً أو مفتاحاً عادياً.'));
      return;
    }
    assignKey(code);
    return;
  }
  const typing = e.target.matches('input:not([type=range])');
  if (typing) {
    if (!ui.modal && ui.page === 'code' && ['ArrowDown', 'ArrowUp'].includes(code)) {
      e.preventDefault();
      e.target.blur();
      highlight(code === 'ArrowDown' ? 1 : 0, true);
      return;
    }
    if (code === 'Enter' || code === 'NumpadEnter') {
      e.preventDefault();
      if (!e.repeat) command(ui.modal ? 'accept' : 'joinCode');
    } else if (code === 'Escape') {
      e.preventDefault();
      command('back');
    }
    return;
  }
  if (tabbing && e.target.matches('button') && ['Space', 'Enter', 'NumpadEnter'].includes(code)) {
    e.preventDefault();
    if (!e.repeat) e.target.click();
    return;
  }
  tabbing = false;
  if (ui.page === 'splash') {
    if (code.match(/^(Shift|Control|Alt|Meta|CapsLock|F\d+$)/)) return;
    e.preventDefault();
    if (!e.repeat) command('start');
    return;
  }
  if (['F5','Home'].includes(code) && ui.page === 'preview' && !inRoom()) {
    e.preventDefault();
    if (!e.repeat) navigate(code === 'F5' ? 'save' : 'profile');
    return;
  }
  const action =
    Object.keys(prefs.bindings).find((k) => prefs.bindings[k] === code) ||
    { NumpadEnter: 'select', Space: 'select', KeyW: 'up', KeyS: 'down', KeyA: 'left', KeyD: 'right' }[code];
  if (!action) return;
  e.preventDefault();
  if (e.repeat && !['up', 'down', 'left', 'right'].includes(action)) return;
  if (e.target.matches('button')) e.target.blur();
  navigate(action);
});
document.addEventListener('focusin', ({ target }) => {
  if (tabbing && target.closest('[data-nav]')) highlight(navItems().indexOf(target.closest('[data-nav]')));
});
let previousX = -1,
  previousY = -1;
document.addEventListener('pointermove', (e) => {
  if (e.clientX === previousX && e.clientY === previousY) return;
  previousX = e.clientX;
  previousY = e.clientY;
  tabbing = false;
  if (e.pointerType === 'touch' || e.buttons) return;
  const row = e.target.closest('[data-nav]');
  if (row) {
    const i = navItems().indexOf(row);
    // Keep a confirmed save fixed while crossing the list to reach its actions.
    if (!ui.modal && ui.page === 'load' && trip.slotAction && row.matches('.fileRow')) return;
    if (i !== -1 && ui.cursor !== i) highlight(i, true);
  }
});
document.addEventListener('pointerover', (e) => {
  const button = e.target.closest('button[data-cmd]');
  if (!button || button.closest('[data-nav]') || button.contains(e.relatedTarget) || e.pointerType === 'touch') return;
  sound.cue('step');
});
document.addEventListener('pointerdown', (e) => {
  tabbing = false;
  sound.start();
  const row = e.target.closest('[data-nav]');
  if (row && !row.classList.contains('focused')) highlight(navItems().indexOf(row));
});
document.addEventListener('click', (e) => {
  const b = e.target.closest('[data-cmd]');
  if (b) {
    command(b.dataset.cmd);
    return;
  }
  if (ui.modal) {
    if (e.target === overlay) command('cancel');
    return;
  }
  if (ui.page === 'splash') {
    command('start');
    return;
  }
  const field = e.target.closest('[data-item]');
  if (field && !field.classList.contains('slider')) command('change:' + field.dataset.item + ':1');
});
document.addEventListener('input', (e) => {
  const input = e.target;
  if (input.id === 'roomCode') {
    input.value = input.value.toUpperCase().replace(/[^A-Z0-9]/g, '');
    $('#validation').textContent = '';
    highlight(0);
    return;
  }
  if (!input.dataset.range) return;
  const k = input.dataset.range;
  prefs[k] = Number(input.value);
  input.style.setProperty('--fill', (100 * input.value) / input.max + '%');
  input.nextElementSibling.textContent = input.value + '%';
  applySetting(k);
  sound.cue();
});
document.addEventListener('change', (e) => {
  if (e.target.dataset.range) sound.cue('confirm');
});
// Controller text entry: up/down cycle a character, right appends a position,
// left deletes it. A confirms. Physical keyboard and paste remain available.
function padEntry(action) {
  const field = ui.modal ? $('#nameField') : $('#roomCode');
  if (!field || !['up','down','left','right'].includes(action)) return false;
  const alphabet = field.id === 'roomCode' ? 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    : 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_- ' + (arabic()?'ابتثجحخدذرزسشصضطظعغفقكلمنهوي':'');
  let value = field.value;
  if (field.selectionStart === 0 && field.selectionEnd === value.length) value = '';
  if (action === 'left') value = value.slice(0,-1);
  else if (action === 'right') value += 'A';
  else {
    const index = alphabet.indexOf(value.slice(-1));
    value = value.slice(0,-1) + alphabet[wrap(value ? index+(action==='up'?1:-1):0,alphabet.length)];
  }
  field.value = value.slice(0,field.maxLength);
  field.focus();
  field.setSelectionRange(field.value.length, field.value.length);
  if ($('#validation')) { $('#validation').textContent = ''; highlight(0); }
  sound.cue();
  return true;
}
function getPad() {
  try {
    return Array.from(navigator.getGamepads?.() || []).find((p) => p?.connected);
  } catch {
    return null;
  }
}
function rumble() {
  const actuator = getPad()?.vibrationActuator;
  if (prefs.controller && prefs.rumble && actuator?.playEffect) {
    try {
      actuator
        .playEffect('dual-rumble', { duration: 75, strongMagnitude: 0.13, weakMagnitude: 0.22 })
        .catch(() => {});
    } catch {}
  }
}
let held = {},
  padLive = false;
function poll() {
  if (document.hidden) return;
  const pad = getPad();
  if (!!pad !== padLive) {
    padLive = !!pad;
    if (!padLive) inputSource('keyboard');
    if (ui.page === 'settings' && settingTab() === 'controls') $('.settingNote').textContent = settingNote();
  }
  if (!prefs.controller || !pad) {
    held = {};
    return;
  }
  const [x, y] = pad.axes,
    limit = prefs.deadzone / 100;
  const press = (i) => !!pad.buttons[i]?.pressed;
  const keys = {
    up: press(12) || y < -limit,
    down: press(13) || y > limit,
    left: press(14) || x < -limit,
    right: press(15) || x > limit,
    previous: press(4),
    next: press(5),
    select: press(0) || press(9),
    save: press(2),
    profile: press(3),
    back: press(1),
  };
  const time = performance.now();
  for (const [k, on] of Object.entries(keys)) {
    if (!on) {
      delete held[k];
      continue;
    }
    const repeat = ['up', 'down', 'left', 'right'].includes(k);
    if (!held[k] || (repeat && time > held[k])) {
      held[k] = time + (held[k] ? 145 : 370);
      inputSource('pad');
      sound.start();
      if (k === 'select') rumble();
      navigate(k);
    }
  }
}
setInterval(poll, 40);
