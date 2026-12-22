// Page glue: input, camera, drawing order, screens. The rules live in game.js.
import { STAGE, SPOTS, ITEMS, PRANKS, ROUND, HINTS } from './level.js';
import { art, loadArt, composeScene, cutout, drawSprite, glow } from './art.js';
import { startAudio, setSound, pauseAudio, sound } from './audio.js';
import { Game } from './game.js';

const $ = (id) => document.getElementById(id);
const stage = $('stage'), g = stage.getContext('2d');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const keys = new Set();
let game = null, running = false, view = { s: 1, x: 0, y: 0 }, hover = null, hintUntil = 0, last = 0;

// ---------------------------------------------------------------- layout
// The whole room is always in view: it fits the space that the style sheet leaves beside the panel.
function resize() {
  const box = $('room').getBoundingClientRect(), s = Math.min(box.width / STAGE.w, box.height / STAGE.h);
  const cw = STAGE.w * s, ch = STAGE.h * s, dpr = Math.min(devicePixelRatio || 1, 2, 1920 / cw);
  view = { s, x: box.left + (box.width - cw) / 2, y: box.top + (box.height - ch) / 2 };
  Object.assign(stage.style, { width: cw + 'px', height: ch + 'px', left: view.x + 'px', top: view.y + 'px' });
  $('game').style.setProperty('--top', view.y + 'px');
  stage.width = Math.round(cw * dpr);
  stage.height = Math.round(ch * dpr);
  if (art.scene) render(0);
}
const toStage = (e) => ({ x: (e.clientX - view.x) / view.s, y: (e.clientY - view.y) / view.s });
const toPage = (x, y) => [x * view.s + view.x, y * view.s + view.y];
// Marks drawn in the picture grow in small windows, so they stay readable.
const mark = () => Math.max(1, Math.min(2, 0.5 / view.s));

// ---------------------------------------------------------------- input
function pick(p) {
  const hit = game.targets().map((t) => ({ t, d: Math.hypot(p.x - t.x, p.y - t.y) / t.r })).filter((h) => h.d < 1).sort((a, b) => a.d - b.d)[0];
  return hit?.t;
}
let lastClick = { time: 0, x: 0 };
stage.addEventListener('pointerdown', (e) => {
  if (!running) return;
  e.preventDefault();
  stage.focus({ preventScroll: true });
  const p = toStage(e), t = pick(p), now = performance.now();
  const run = now - lastClick.time < 380 && Math.abs(p.x - lastClick.x) < 90;
  lastClick = { time: now, x: p.x };
  game.order(t || { kind: 'walk', at: p.x }, run);
  if (!t) game.fx.push({ type: 'ring', x: Math.max(70, Math.min(1530, p.x)), y: STAGE.floor, vx: 0, vy: 0, life: 0.5, max: 0.5 });
});
stage.addEventListener('pointermove', (e) => {
  if (!running) return;
  hover = pick(toStage(e));
  stage.classList.toggle('can', !!hover);
});
stage.addEventListener('pointerleave', () => { hover = null; });
addEventListener('keydown', (e) => {
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const k = e.key.toLowerCase();
  if (k === 'p' || k === 'escape') return togglePause();
  if (k === 'm') return $('mute').click();
  if (!running) return;
  if (['arrowleft', 'arrowright', 'a', 'd', 'shift'].includes(k)) { keys.add(k); steer(); e.preventDefault(); }
  if (e.repeat) return;
  if (k === 'q') $('hint').click();
  if ((k === 'e' || k === ' ' || k === 'enter') && e.target.tagName !== 'BUTTON') { const t = game.nearest(); if (t) game.order(t, false); e.preventDefault(); }
  if (k === 'h' || k === 'arrowdown') game.order(game.targets().filter((t) => t.kind === 'hide').sort((a, b) => Math.abs(a.at - game.elf.x) - Math.abs(b.at - game.elf.x))[0], keys.has('shift'));
});
addEventListener('keyup', (e) => { if (keys.delete(e.key.toLowerCase()) && running) steer(); });
addEventListener('blur', () => { keys.clear(); if (running) steer(); });
function steer() {
  const l = keys.has('arrowleft') || keys.has('a'), r = keys.has('arrowright') || keys.has('d');
  game.steer(l === r ? 0 : r ? 1 : -1, keys.has('shift'));
}

// ---------------------------------------------------------------- what the rules ask the page to show
let toastTimer;
const ui = {
  toast(text, item) {
    const t = $('toast');
    t.textContent = text;
    t.classList.add('on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => t.classList.remove('on'), 1600 + text.length * 45);
    if (item) this.sync(game);
  },
  sync(s) {
    $('hearts').innerHTML = [0, 1, 2].map((i) => `<svg viewBox="0 0 24 24" class="${i < s.hearts ? '' : 'gone'}"><path fill="${i < s.hearts ? '#d8402f' : '#4a3a34'}" stroke="#f3e6c6" stroke-width="1.4" stroke-dasharray="2.4 1.6" d="M12 20.5C5.5 15.6 2.8 12.300 2.800 8.700 2.800 5.900 4.900 4 7.300 4 9.200 4 11 5 12 7c1-2 2.800-3 4.700-3 2.400 0 4.500 1.900 4.500 4.700 0 3.600-2.700 6.900-9.200 11.800z"/></svg>`).join('');
    $('hearts').setAttribute('aria-label', `${s.hearts} of 3 hearts`);
    $('score').textContent = s.score;
    [...$('cozy').querySelectorAll('i')].forEach((b, i) => b.classList.toggle('on', i < s.litCount));
    $('cozy').setAttribute('aria-label', `${s.litCount} of 4 pranks done`);
    const now = s.items.join();
    if ($('pack').dataset.has !== now) {
      $('pack').dataset.has = now;
      $('pack').innerHTML = [0, 1, 2, 3].map((i) => { const k = s.items[i]; return k ? `<b class="has"><img src="assets/item_${k}.webp" alt="${ITEMS[k].name}"></b>` : '<b></b>'; }).join('');
    }
  },
  end(s) {
    running = false;
    const won = s.over === 'won', stars = won ? 1 + (s.hearts === 3) + (s.time < 210) : 0, best = Math.max(s.score, +(read('best') || 0));
    if (won) write('best', best);
    show(won ? 'Merry Christmas, Grump!' : 'Out in the snow', won
      ? `Four pranks in ${Math.floor(s.time / 60)}:${String(Math.floor(s.time % 60)).padStart(2, '0')}. Score ${s.score}, best ${best}. ${s.hearts < 3 ? 'Stay unseen for another star.' : s.time >= 210 ? 'Finish within 3:30 for another star.' : 'A perfect visit.'}`
      : 'He found you three times. The presents have moved, so take another look around.', 'Play again', stars, won);
  },
};
const read = (k) => { try { return localStorage.getItem('elf-vs-grump-' + k); } catch { return null; } };
const write = (k, v) => { try { localStorage.setItem('elf-vs-grump-' + k, v); } catch { /* private window: nothing is kept */ } };

function show(title, text, button, stars = 0, withStars = false) {
  $('screen').hidden = false;
  $('screen').querySelector('h1').textContent = title;
  $('lead').textContent = text;
  $('play').textContent = button;
  $('play').disabled = false;
  $('keys').hidden = withStars;
  $('stars').hidden = !withStars;
  $('stars').innerHTML = [0, 1, 2].map((i) => `<svg viewBox="0 0 24 24" class="${i < stars ? 'on' : ''}" style="animation-delay:${i * 0.25}s"><path fill="${i < stars ? '#f0b03c' : '#24443a'}" stroke="#f3e6c6" stroke-width="1" d="M12 2.200l2.900 6.300 6.900.8-5.100 4.700 1.400 6.800L12 17.400l-6.100 3.400 1.400-6.800L2.200 9.300l6.900-.8z"/></svg>`).join('');
  $('stars').setAttribute('aria-label', `${stars} of 3 stars`);
  $('over').hidden = true;
  $('say').hidden = $('label').hidden = true;
  $('play').focus({ preventScroll: true });
}

let hintTimers = [];
function begin() {
  startAudio();
  if (!game || game.over) {
    game = new Game(ui);
    composeScene(game);
    hintTimers.forEach(clearTimeout);
    if (!read('seen')) { hintTimers = HINTS.map((h, i) => setTimeout(() => running && ui.toast(h), 700 + i * 6500)); write('seen', 1); } else hintTimers = [setTimeout(() => ui.toast('He is in the kitchen. Be quick!'), 600)];
    hintUntil = performance.now() + 4500;
  } else pauseAudio(false);
  $('screen').hidden = true;
  $('over').hidden = false;
  $('pack').dataset.has = 'x';
  ui.sync(game);
  running = true;
  keys.clear();
  stage.focus({ preventScroll: true });
}
function togglePause() {
  if (running) {
    if (game.over) return;
    running = false;
    pauseAudio(true);
    show('Paused', 'The grump is frozen mid-grumble.', 'Carry on');
  } else if (game && !game.over) begin();
}
$('play').addEventListener('click', begin);
$('pause').addEventListener('click', togglePause);
$('hint').addEventListener('click', () => {
  hintUntil = performance.now() + 3000;
  const ready = game.items.map((i) => PRANKS.find((p) => p.item === i))[0], left = game.targets().filter((t) => t.kind === 'search').length;
  ui.toast(ready ? `${ITEMS[ready.item].name}? Try ${ready.name}.` : left ? 'The glowing spots are worth a look.' : 'All set. Hide and let him find your surprises.');
  stage.focus({ preventScroll: true });
});
$('mute').addEventListener('click', () => { setSound(!sound.on); $('mute').textContent = sound.on ? 'Sound on' : 'Sound off'; write('mute', sound.on ? '' : 1); stage.focus({ preventScroll: true }); });
document.addEventListener('visibilitychange', () => { if (document.hidden && running) togglePause(); });

// ---------------------------------------------------------------- drawing
const GLOWS = ['255,176,59', '255,91,64', '69,208,186', '255,216,107', '233,80,120'];
const flakes = Array.from({ length: 34 }, () => ({ x: Math.random(), y: Math.random(), v: 0.05 + Math.random() * 0.09, s: 0.7 + Math.random() * 1.6, p: Math.random() * 6 }));

function render(dt) {
  const s = game, now = performance.now() / 1000, k = stage.width / STAGE.w;
  if (s?.dirty) { composeScene(s); s.dirty = false; }
  g.setTransform(k, 0, 0, k, 0, 0);
  g.globalAlpha = 1;
  g.globalCompositeOperation = 'source-over';
  g.drawImage(art.scene, 0, 0, STAGE.w, STAGE.h);
  snow(now);
  fire(now, s?.magic);
  if (!s) return;
  bulbs(now, s);

  const e = s.elf, m = s.grump;
  if (e.hide) {
    const h = e.hide, up = e.hop > 0 ? Math.sin((e.hop / 0.22) * Math.PI) * 26 : 0;
    drawSprite(g, 'elf_idle', e.t, h.hx, h.hy - up, { scale: 0.80 });
    g.drawImage(cutout(h.id), 0, 0, STAGE.w, STAGE.h);
  }
  spots(now, s);
  drawGrump(s, m, dt);
  if (!e.hide) {
    const up = e.hop > 0 ? Math.sin((e.hop / 0.22) * Math.PI) * 26 : 0;
    shadow(e.x, STAGE.floor, 74);
    const fast = e.anim === 'elf_walk' && e.run ? 1.6 : 1;
    drawSprite(g, e.anim, e.t, e.x, STAGE.floor - up, { flip: e.dir < 0, speed: fast, alpha: e.safe > 0 && e.stun <= 0 && Math.sin(now * 16) > 0 ? 0.6 : 1 });
  }
  if (e.busy) ring(e.x, 432, 21 * mark(), 1 - e.busy.left / e.busy.total, '#dd9c2f');
  effects(s);
  overlays(s, m);
}

function shadow(x, y, r) {
  g.save();
  g.translate(x, y + 2);
  g.scale(1, 0.2);
  glow(g, 0, 0, r * 1.7, '14,6,3', 0.95);
  g.restore();
  g.globalAlpha = 1;
}

function drawGrump(s, m, dt) {
  m.deep = (m.deep || 0) + ((m.state === 'warm' ? 1 : 0) - (m.deep || 0)) * Math.min(1, dt * 5);
  const y = STAGE.floor - 34 * m.deep, scale = 1 - 0.05 * m.deep;
  let top = y - 440, x = m.x;
  if (m.anim === 'grump_doze') { drawSprite(g, m.anim, m.t, 0, 14); top = 352; x = 1330; } else if (x < STAGE.w + 280) {
    shadow(x, y, 158 * scale);
    drawSprite(g, m.anim, m.t, x, y, { flip: m.dir < 0, scale });
  }
  m.top = [x, top];
  if (s.over || m.state === 'react') return;
  // where he is off to next, in a paper circle; it peeks in from the edge while he is away
  const next = m.state === 'walk' ? ROUND[m.stop] : ROUND[(m.stop + 1) % ROUND.length], u = mark(), bx = Math.min(x + (m.state === 'away' ? -400 : 0), STAGE.w - 22 - 38 * u), by = m.state === 'away' ? 455 : Math.max(96, top - 40 * u);
  const pic = next.icon === 'mug' ? art.img.mug : art.icons[next.icon];
  g.globalAlpha = 0.96;
  g.fillStyle = '#f3e6c6';
  g.beginPath();
  g.arc(bx, by, 37 * u, 0, 7);
  g.fill();
  g.save();
  g.beginPath();
  g.arc(bx, by, 31 * u, 0, 7);
  g.clip();
  if (pic) g.drawImage(pic, bx - 31 * u, by - 31 * u, 62 * u, 62 * u);
  g.restore();
  const wait = m.state === 'walk' ? 0 : Math.max(0, m.left) / ROUND[m.stop].time;
  if (wait) { g.strokeStyle = '#a8322a'; g.lineWidth = 5 * u; g.beginPath(); g.arc(bx, by, 35 * u, -1.571, -1.571 + 6.283 * Math.min(1, wait)); g.stroke(); }
  if (m.seen > 0.02) {
    g.fillStyle = m.seen > 0.6 ? '#a8322a' : '#dd9c2f';
    g.beginPath();
    g.arc(bx + 33 * u, by - 27 * u, (13 + 13 * m.seen) * u, 0, 7);
    g.fill();
    write2(m.seen > 0.6 ? '!' : '?', bx + 33 * u, by - 26 * u, (20 + 14 * m.seen) * u, '#f3e6c6');
  }
  g.globalAlpha = 1;
}

function write2(text, x, y, size, color) {
  g.font = `${size}px Underdog, serif`;
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.lineJoin = 'round';
  g.lineWidth = size * 0.22;
  g.strokeStyle = '#1b0e09';
  g.strokeText(text, x, y);
  g.fillStyle = color;
  g.fillText(text, x, y);
}

function ring(x, y, r, part, color) {
  g.globalAlpha = 1;
  g.lineWidth = 7;
  g.strokeStyle = '#0b1a16cc';
  g.beginPath();
  g.arc(x, y, r, 0, 7);
  g.stroke();
  g.lineWidth = 5;
  g.strokeStyle = color;
  g.beginPath();
  g.arc(x, y, r, -1.571, -1.571 + part * 6.283);
  g.stroke();
}

function fire(now, magic) {
  const f = art.meta.fire, i = Math.floor(now * 11) % f.n, sheet = magic ? art.img.magic : art.img.fire;
  g.globalCompositeOperation = 'lighter';
  g.drawImage(sheet, (i % f.cols) * f.w, Math.floor(i / f.cols) * f.h, f.w, f.h, f.x, f.y, f.w, f.h);
  const flick = calm ? 0.5 : 0.5 + 0.25 * Math.sin(now * 7.3) + 0.25 * Math.sin(now * 11.9);
  const tint = magic ? GLOWS[Math.floor(now * 1.5) % 5] : '255,120,40';
  glow(g, 797, 705, 250, tint, 0.12 + 0.07 * flick);
  g.globalAlpha = 1;
  g.globalCompositeOperation = 'source-over';
}

function snow(now) {
  const W = art.meta.panes;
  g.save();
  g.beginPath();
  for (const [x, y, w, h] of W) g.rect(x, y, w, h);
  g.clip();
  g.fillStyle = '#eef4ff';
  const x0 = W[0][0], y0 = W[0][1], w = W[1][0] + W[1][2] - x0, h = W[2][1] + W[2][3] - y0;
  for (const f of flakes) {
    const y = (f.y + now * f.v) % 1;
    g.globalAlpha = 0.75;
    g.beginPath();
    g.arc(x0 + ((f.x + 0.03 * Math.sin(now * 0.8 + f.p)) % 1) * w, y0 + y * h, f.s, 0, 7);
    g.fill();
  }
  g.restore();
  g.globalAlpha = 1;
}

function bulbs(now, s) {
  g.globalCompositeOperation = 'lighter';
  art.meta.bulbs.forEach(([x, y], i) => {
    const v = s.light[Math.min(3, Math.floor((x / STAGE.w) * 4))];
    if (v > 0) glow(g, x, y, 34, GLOWS[i % 5], v * (0.32 + (calm ? 0 : 0.22 * Math.sin(now * 2.2 + i * 2.1))));
  });
  g.globalCompositeOperation = 'source-over';
  g.globalAlpha = 1;
}

// A soft shimmer on places worth a click: on hover, with the hint button, and at the very start.
function spots(now, s) {
  const all = performance.now() < hintUntil, near = s.nearest();
  g.globalCompositeOperation = 'lighter';
  for (const t of s.targets()) {
    const on = hover?.id === t.id && hover.kind === t.kind, k = on ? 1 : all && t.kind === 'search' ? 0.75 : near?.id === t.id && near.kind === t.kind ? 0.5 : 0;
    if (!k) continue;
    glow(g, t.x, t.y, t.r * 1.35, '255,214,130', k * (0.26 + 0.08 * Math.sin(now * 5)));
    for (let i = 0; i < 5; i++) { const a = now * 0.9 + i * 1.257, q = 0.5 + 0.5 * Math.sin(now * 4 + i * 2); glow(g, t.x + Math.cos(a) * t.r * 0.8, t.y + Math.sin(a) * t.r * 0.62, 6 + 6 * q, '255,240,200', k * q); }
  }
  g.globalCompositeOperation = 'source-over';
  g.globalAlpha = 1;
}

function effects(s) {
  for (const p of s.fx) {
    const a = p.life / p.max;
    if (p.type === 'spark') { g.globalCompositeOperation = 'lighter'; glow(g, p.x, p.y, 13, GLOWS[p.n % 5], a); glow(g, p.x, p.y, 5, '255,250,225', a); g.globalCompositeOperation = 'source-over'; }
    if (p.type === 'puff') glow(g, p.x, p.y, 30 - 16 * a, '205,180,150', a * 0.35);
    if (p.type === 'z') { g.globalAlpha = Math.min(1, a * 1.6); write2('z', p.x + Math.sin(p.life * 4) * 8, p.y, 48 - 22 * a, '#cfe0ff'); }
    if (p.type === 'note') { g.globalAlpha = Math.min(1, a * 2); write2(p.n % 2 ? '\u266a' : '\u266b', p.x, p.y, 40, ['#ffb03b', '#ff7a5c', '#5fdcc7'][p.n % 3]); }
    if (p.type === 'text') { g.globalAlpha = Math.min(1, a * 2.5); write2(p.text, p.x, p.y, 44 * Math.min(1.5, mark()), '#ffd27a'); }
    if (p.type === 'ring') { g.globalAlpha = a * 0.8; g.strokeStyle = '#f3e6c6'; g.lineWidth = 3; g.beginPath(); g.ellipse(p.x, p.y, 34 * (1.2 - a), 9 * (1.2 - a), 0, 0, 7); g.stroke(); }
    g.globalAlpha = 1;
  }
}

// Text over the picture is real page text, so it stays sharp at any size.
function overlays(s, m) {
  const say = $('say'), on = running && m.say && m.say.until > s.time;
  say.hidden = !on;
  if (on) {
    if (say.textContent !== m.say.text) say.textContent = m.say.text;
    say.style.fontSize = Math.max(14, Math.min(21, 28 * view.s)) + 'px';
    const half = say.offsetWidth / 2 + 8, [x, y] = toPage(m.top[0], m.top[1] + 24);
    say.style.left = Math.max(half, Math.min(innerWidth - half, x)) + 'px';
    say.style.top = Math.max(say.offsetHeight + 4, y) + 'px';
  }
  const lab = $('label');
  lab.hidden = !(running && hover);
  if (hover && running) {
    lab.textContent = hover.kind === 'hide' ? `Hide behind ${hover.name}` : hover.kind === 'search' ? `Search ${hover.name}` : hover.name[0].toUpperCase() + hover.name.slice(1);
    const half = lab.offsetWidth / 2 + 8, [x, y] = toPage(hover.x, hover.y - hover.r * 0.8);
    lab.style.left = Math.max(half, Math.min(innerWidth - half, x)) + 'px';
    lab.style.top = Math.max(view.y + lab.offsetHeight, y) + 'px';
  }
}

// About 30 pictures a second are enough for hand-made animation, and it halves the work for the device.
function loop(t) {
  requestAnimationFrame(loop);
  const gap = t - last;
  if (document.hidden || gap < (running ? 31 : 95)) return;
  last = t;
  const dt = Math.min(0.1, gap / 1000);
  if (running) game.update(dt);
  render(dt);
}

// ---------------------------------------------------------------- start
addEventListener('resize', resize);
if (read('mute')) { setSound(false); $('mute').textContent = 'Sound off'; }
loadArt((p) => { $('play').textContent = `Loading ${Math.round(p * 100)}%`; }).then(async () => {
  art.img.mug = await new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = 'assets/item_mug.webp'; });
  composeScene({ light: [0, 0, 0, 0], changed: {} });
  resize();
  $('play').disabled = false;
  $('play').textContent = 'Sneak in';
  $('play').focus({ preventScroll: true });
  requestAnimationFrame(loop);
}).catch((e) => { $('lead').textContent = `${e.message}. Check the connection and reload the page.`; $('play').textContent = 'Reload'; $('play').disabled = false; $('play').onclick = () => location.reload(); });

if (location.hash === '#debug') Object.defineProperty(window, 'debug', { get: () => ({ game, view, SPOTS }) });
