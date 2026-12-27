'use strict';
const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const root = document.documentElement;
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
let notificationTimer;
function toast(text) {
  const el = $('#toast');
  el.textContent = text;
  el.classList.add('show');
  clearTimeout(notificationTimer);
  notificationTimer = setTimeout(() => el.classList.remove('show'), 2800);
}
let storeWarning = false;
function save() {
  try {
    localStorage.setItem(STORE, JSON.stringify({
      ...prefs, vehicleId: fleet[prefs.vehicle].id, sceneId: regions[prefs.scene].id,
      lastRoom: prefs.lastRoom ? {...prefs.lastRoom, mapId: regions[prefs.lastRoom.loc].id} : null
    }));
    storeWarning = false;
  } catch {
    if (!storeWarning)
      toast(
        t(
          'Storage unavailable. Changes last until this tab closes.',
          'الحفظ غير متاح. ستبقى التغييرات حتى إغلاق التبويب.'
        )
      );
    storeWarning = true;
  }
}

// Native media plays the bundled files even when the menu runs from file://.
// Two voices per cue let a second tap overlap the first without growing the pool.
const sound = (() => {
  const music = $('#music');
  const cues = new Map();
  for (const name of ['step', 'confirm', 'back', 'tab', 'vehicle', 'ignite']) {
    const url = 'assets/audio/UI_' + name + '.wav';
    cues.set(name, [new Audio(url), new Audio(url)]);
  }
  const voices = [...cues.values()].flat();
  let activated = false, ended = false, previous = -Infinity;

  // Apply menu changes to active sounds as well as the next button press.
  function levels() {
    const master = prefs.muted || ended ? 0 : prefs.master / 100;
    music.volume = (master * prefs.music) / 100;
    for (const audio of voices) audio.volume = (master * prefs.effects) / 100;
  }

  // A denied autoplay request can be retried on the next keyboard or pointer event.
  function start() {
    if (ended || document.hidden) return;
    activated = true;
    if (music.paused) music.play().catch(() => {});
  }

  // Limit repeated ticks while dragging a slider or moving across many rows.
  function cue(kind = 'step') {
    const pair = cues.get(kind);
    if (!pair || !activated || ended || document.hidden || !pair[0].volume) return;
    const now = performance.now();
    if (kind === 'step' && now - previous < 62) return;
    previous = now;
    const audio = pair.shift();
    pair.push(audio);
    audio.currentTime = 0;
    audio.play().catch(() => {});
  }

  // Never replay stale interface sounds when the tab becomes visible again.
  function pause() {
    music.pause();
    for (const audio of voices) audio.pause();
  }

  // Ending the session rewinds the score. Hiding the tab preserves its position.
  function stop(value) {
    ended = value;
    levels();
    if (ended) {
      pause();
      music.currentTime = 0;
    } else start();
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) pause();
    else if (activated) start();
  });
  levels();
  return { levels, start, cue, stop };
})();

// Art is drawn only on load or a resolution change. Two canvases crossfade.
// Native display size and the UI stay independent of the image render target.
const world = (() => {
  const camera = $('#camera'),
    layer = $('#pictures'),
    air = $('#air'),
    pen = air.getContext('2d');
  // Keep the full-resolution decode cache bounded when the roster grows.
  const images = new Map();
  function imageFor(path) {
    if (!images.has(path)) {
      if (images.size >= 4) images.delete(images.keys().next().value);
      const image = new Image();
      image.src = path;
      images.set(path, image);
    }
    return images.get(path);
  }
  let current = -1,
    stamp = 0,
    px = 0,
    py = 0,
    x = 0,
    y = 0,
    frame = 0,
    timer = 0,
    last = 0;
  const particles = Array.from({ length: 116 }, () => ({
    x: Math.random(),
    y: Math.random(),
    z: 0.3 + Math.random(),
    seed: Math.random() * 60,
  }));
  let viewportWidth = 0,
    viewportHeight = 0;
  function fit() {
    if (viewportWidth === innerWidth && viewportHeight === innerHeight) return;
    viewportWidth = innerWidth;
    viewportHeight = innerHeight;
    $('#stage').style.setProperty('--fit', Math.min(innerWidth / 1920, innerHeight / 1080));
    const wide = innerWidth / innerHeight > 16 / 9;
    const w = wide ? innerWidth : (innerHeight * 16) / 9;
    const h = (w * 9) / 16;
    camera.style.width = w + 'px';
    camera.style.height = h + 'px';
    air.width = Math.min(1920, innerWidth);
    air.height = Math.min(1080, innerHeight);
  }
  async function show(index, force = false) {
    fit();
    if (current === index && !force) return;
    current = index;
    const local = ++stamp,
      img = imageFor(index);
    try {
      await img.decode();
    } catch {
      if (local === stamp) toast(t('Scene unavailable', 'صورة المشهد غير متاحة'));
      return;
    }
    if (local !== stamp) return;
    const canvas = document.createElement('canvas');
    [canvas.width, canvas.height] = resolutions[prefs.resolution];
    canvas.dataset.art = index;
    const c = canvas.getContext('2d', { alpha: false });
    c.imageSmoothingQuality = ['low', 'medium', 'high', 'high'][prefs.quality];
    c.drawImage(img, 0, 0, canvas.width, canvas.height);
    // Bound GPU memory when a direction key is held at 4K.
    while (layer.childElementCount > 1) layer.firstElementChild.remove();
    const old = [...layer.children];
    layer.append(canvas);
    if (!old.length || force || reduced.matches) {
      old.forEach((el) => el.remove());
      canvas.className = 'visible';
      return;
    }
    requestAnimationFrame(() => requestAnimationFrame(() => (canvas.className = 'visible')));
    setTimeout(() => old.forEach((el) => el.remove()), 780);
  }
  function draw(now) {
    if (document.hidden) return;
    const dt = Math.min((now - last) / 1000, 0.1);
    last = now;
    const move = prefs.motion && !reduced.matches;
    if (!move) x = y = 0;
    const factor = move ? prefs.sensitivity / 100 : 0;
    x += (px * factor - x) * Math.min(1, dt * 3);
    y += (py * factor - y) * Math.min(1, dt * 3);
    camera.style.transform =
      'translate3d(' + (-50 + x * 1.18) + '%,' + (-50 + y * 1.2) + '%,0) scale(' + (move ? 1.025 : 1) + ')';
    const w = air.width,
      h = air.height,
      time = now / 1000;
    pen.clearRect(0, 0, w, h);
    const climate = regions.find(r => regionArt(r) === current)?.weather;
    const snow = climate === 'snow' || (!climate && String(current).includes('whitefall'));
    const rain = climate === 'rain';
    const count = [0, 24, 52, 94][prefs.quality] + (snow && prefs.quality > 0 ? 20 : 0);
    if (!reduced.matches && count) {
      pen.fillStyle = snow ? '#ecf8ff' : '#ffde96';
      pen.strokeStyle = '#dce6e1';
      for (let i = 0; i < count; i++) {
        const p = particles[i];
        const ax = (p.x + time * 0.009 * p.z + Math.sin(time * 0.45 + p.seed) * 0.01) % 1.03;
        const ay = wrap(p.y + time * (snow ? 0.054 : -0.011) * p.z, 1.03);
        pen.globalAlpha = (snow ? 0.52 : 0.37) * (0.58 + 0.42 * Math.sin(p.seed + time * p.z));
        pen.beginPath();
        if (rain) {
          const x0 = ax * w, y0 = wrap(p.y + time * p.z * .83, 1.03) * h;
          pen.globalAlpha *= .55;
          pen.moveTo(x0,y0);
          pen.lineTo(x0 - 2 * p.z,y0 + 14 * p.z);
          pen.stroke();
          continue;
        }
        pen.arc((ax - 0.015) * w, (ay - 0.015) * h, ((snow ? 1.9 : 1.48) * p.z * w) / 1700, 0, Math.PI * 2);
        pen.fill();
      }
    }
    if (reduced.matches) return;
    if (prefs.vsync) frame = requestAnimationFrame(draw);
    else timer = setTimeout(() => draw(performance.now()), 1000 / 30);
  }
  function schedule() {
    clearTimeout(timer);
    cancelAnimationFrame(frame);
    if (!document.hidden) draw(performance.now());
  }
  function configure() {
    root.dataset.quality = prefs.quality;
    root.dataset.motion = prefs.motion ? 'on' : 'off';
    schedule();
  }
  addEventListener('resize', fit);
  addEventListener(
    'pointermove',
    (e) => {
      px = 0.5 - e.clientX / innerWidth;
      py = 0.5 - e.clientY / innerHeight;
    },
    { passive: true }
  );
  document.addEventListener('visibilitychange', schedule);
  reduced.addEventListener?.('change', schedule);
  fit();
  configure();
  return { show, configure, refresh: () => show(current, true) };
})();

async function fullscreen() {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else if (document.fullscreenEnabled) await root.requestFullscreen();
    else throw new Error('Unavailable');
  } catch {
    toast(
      t(
        'Fullscreen unavailable here. Try F11 in a desktop browser.',
        'ملء الشاشة غير متاح هنا. جرّب F11 على الكمبيوتر.'
      )
    );
  }
}
