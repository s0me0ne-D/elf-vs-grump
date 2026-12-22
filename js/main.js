// Page glue: input, camera, drawing order, screens. The rules live in game.js.
import { ROOM, ROOMS, HOUSE, STOREY, FLOORS, SPOTS, ITEMS, PRANKS, ROUND, HINTS, STAR_TIME, START } from './house.js';
import { art, loadArt, composeRoom, drawCutout, drawSprite, glow, canvas } from './art.js';
import { onStairs, arch } from './stairs.js';
import { startAudio, setSound, pauseAudio, sound } from './audio.js';
import { Game } from './game.js';

const $ = (id) => document.getElementById(id);
const stage = $('stage'), g = stage.getContext('2d');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const keys = new Set();
const read = (k) => { try { return localStorage.getItem('elf-vs-grump-' + k); } catch { return null; } };
const write = (k, v) => { try { localStorage.setItem('elf-vs-grump-' + k, v); } catch { /* private window: nothing is kept */ } };
let game = null, running = false, hover = null, hintUntil = 0, hinted = null, last = 0;

// ---------------------------------------------------------------- camera
// It shows the elf's room as a whole and as much of the neighbouring rooms as fits. `s` is page pixels per house pixel.
const view = { s: 1, w: 0, h: 0, left: 0, top: 0, cx: 0, cy: 0, zoom: +read('zoom') || 0 };
const fit = () => Math.min(view.w / ROOM.w, view.h / ROOM.h);
const farthest = () => Math.min(1, Math.min(view.w / (HOUSE.w + 120), view.h / (HOUSE.h + 160)) / fit());
// Small windows start close to the room, big ones show more of the house. The mouse wheel changes it.
const usual = () => Math.max(farthest(), Math.min(0.94, 1.03 - view.w / 7800));
function zoomTo(z) {
  view.zoom = Math.max(farthest(), Math.min(1.7, z));
  write('zoom', view.zoom.toFixed(3));
}
function aim(dt) {
  const e = game?.elf || { x: START.elf, floor: 0 }, r = game ? game.room(e) : ROOMS[0];
  const z = Math.max(farthest(), view.zoom || usual()), s = fit() * z;
  view.s += (s - view.s) * (dt ? 1 - Math.exp(-dt * 9) : 1);
  const w = view.w / view.s, h = view.h / view.s;
  const keep = (v, lo, hi, size) => { const a = lo + size / 2, b = hi - size / 2; return Math.max(Math.min(a, b), Math.min(Math.max(a, b), v)); };
  let x = keep(e.x, r.x, r.x + r.w, w), y = keep(r.y + 560, r.y, r.y + r.h, h);
  x = w > HOUSE.w + 120 ? HOUSE.x + HOUSE.w / 2 : keep(x, HOUSE.x - 60, HOUSE.x + HOUSE.w + 60, w);
  y = keep(y, HOUSE.y - 240, HOUSE.y + HOUSE.h + 140, h);
  const k = dt && !calm ? 1 - Math.exp(-dt * 4.5) : 1;
  view.cx += (x - view.cx) * k;
  view.cy += (y - view.cy) * k;
}
function resize() {
  const box = $('room').getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2, 2000 / box.width);
  Object.assign(view, { w: box.width, h: box.height, left: box.left, top: box.top });
  Object.assign(stage.style, { width: box.width + 'px', height: box.height + 'px', left: box.left + 'px', top: box.top + 'px' });
  $('game').style.setProperty('--top', box.top + 'px');
  stage.width = Math.round(box.width * dpr);
  stage.height = Math.round(box.height * dpr);
  aim(0);
  if (art.rooms.living?.scene) render(0);
}
const toHouse = (e) => ({ x: (e.clientX - view.left - view.w / 2) / view.s + view.cx, y: (e.clientY - view.top - view.h / 2) / view.s + view.cy });
const toPage = (x, y) => [(x - view.cx) * view.s + view.left + view.w / 2, (y - view.cy) * view.s + view.top + view.h / 2];
// Marks drawn in the picture grow when the room is small, so they stay readable.
const mark = () => Math.max(1, Math.min(2.4, 0.5 / view.s));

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
  const p = toHouse(e), t = pick(p), now = performance.now();
  const run = now - lastClick.time < 380 && Math.abs(p.x - lastClick.x) < 90;
  lastClick = { time: now, x: p.x };
  const floor = p.y < -22 ? 1 : 0;
  game.order(t || { kind: 'walk', at: p.x, floor }, run);
  if (!t) game.fx.push({ type: 'ring', x: game.reach(p.x, floor), y: ROOM.floor - floor * STOREY, vx: 0, vy: 0, life: 0.5, max: 0.5 });
});
stage.addEventListener('pointermove', (e) => {
  if (!running) return;
  hover = pick(toHouse(e));
  stage.classList.toggle('can', !!hover);
});
stage.addEventListener('pointerleave', () => { hover = null; });
stage.addEventListener('wheel', (e) => { e.preventDefault(); zoomTo((view.zoom || usual()) * Math.exp(-Math.max(-60, Math.min(60, e.deltaY * (e.deltaMode ? 16 : 1))) * 0.0022)); }, { passive: false });
addEventListener('keydown', (e) => {
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const k = e.key.toLowerCase();
  if (k === 'p' || k === 'escape') return togglePause();
  if (k === 'm') return $('mute').click();
  if (k === '+' || k === '=' || k === '-') return zoomTo((view.zoom || usual()) * (k === '-' ? 0.88 : 1.14));
  if (!running) return;
  if (['arrowleft', 'arrowright', 'a', 'd', 'shift'].includes(k)) { keys.add(k); steer(); e.preventDefault(); }
  if (e.repeat) return;
  if (k === 'q') $('hint').click();
  if ((k === 'e' || k === ' ' || k === 'enter') && e.target.tagName !== 'BUTTON') { const t = game.nearest(); if (t) game.order(t, false); e.preventDefault(); }
  if (k === 'arrowup' || k === 'w' || ((k === 'arrowdown' || k === 's') && game.elf.floor)) { const up = k === 'arrowup' || k === 'w'; if (up !== !!game.elf.floor) game.order(game.targets().find((t) => t.kind === 'stairs' && t.floor === game.elf.floor), keys.has('shift')); e.preventDefault(); }
  else if (k === 'h' || k === 'arrowdown' || k === 's') { const h = game.refuge(); if (h) game.order({ ...h, kind: 'hide' }, keys.has('shift')); }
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
  toast(text, seconds = 1.6 + text.length * 0.045) {
    const t = $('toast');
    t.textContent = text;
    t.classList.add('on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => t.classList.remove('on'), seconds * 1000);
  },
  sync(s) {
    $('hearts').innerHTML = [0, 1, 2].map((i) => `<svg viewBox="0 0 24 24" class="${i < s.hearts ? '' : 'gone'}"><path fill="${i < s.hearts ? '#d8402f' : '#4a3a34'}" stroke="#f3e6c6" stroke-width="1.4" stroke-dasharray="2.4 1.6" d="M12 20.5C5.5 15.6 2.8 12.300 2.800 8.700 2.800 5.900 4.900 4 7.300 4 9.200 4 11 5 12 7c1-2 2.800-3 4.700-3 2.400 0 4.500 1.900 4.500 4.700 0 3.600-2.700 6.900-9.200 11.800z"/></svg>`).join('');
    $('hearts').setAttribute('aria-label', `${s.hearts} of 3 hearts`);
    $('score').textContent = s.score;
    [...$('cozy').querySelectorAll('i')].forEach((b, i) => b.classList.toggle('on', i < s.litCount));
    $('cozy').setAttribute('aria-label', `${s.litCount} of ${PRANKS.length} pranks done`);
    const now = s.items.join();
    if ($('pack').dataset.has !== now) {
      $('pack').dataset.has = now;
      $('pack').className = s.items.length > 5 ? 'full' : '';
      $('pack').innerHTML = Array.from({ length: Math.max(4, s.items.length) }, (_, i) => { const k = s.items[i]; return k ? `<b class="has"><img src="assets/item_${k}.webp" alt="${ITEMS[k].name}" title="${ITEMS[k].name}"></b>` : '<b></b>'; }).join('');
    }
  },
  end(s) {
    running = false;
    const won = s.over === 'won', stars = won ? 1 + (s.hearts === 3) + (s.time < STAR_TIME) : 0, best = Math.max(s.score, +(read('best') || 0));
    if (won) write('best', best);
    show(won ? 'Merry Christmas, Grump!' : 'Out in the snow', won
      ? `All ${PRANKS.length} pranks in ${clock(s.time)}. Score ${s.score}, best ${best}. ${s.hearts < 3 ? 'Stay unseen for another star.' : s.time >= STAR_TIME ? `Finish within ${clock(STAR_TIME)} for another star.` : 'A perfect visit.'}`
      : 'He found you three times. The presents have moved, so take another look around.', 'Play again', stars, won);
  },
};
const clock = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;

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

let hintTimers = [], failed = false;
function begin() {
  if (failed) return location.reload();
  startAudio();
  if (!game || game.over) {
    game = new Game(ui);
    ROOMS.forEach((r) => composeRoom(r, game));
    hintTimers.forEach(clearTimeout);
    if (!read('seen-stairs')) { hintTimers = HINTS.map((h, i) => setTimeout(() => running && ui.toast(h), 700 + i * 6500)); write('seen-stairs', 1); } else hintTimers = [setTimeout(() => ui.toast('He is stirring his cocoa in the kitchen. Be quick!'), 600)];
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
  const { text, target } = game.advice();
  hintUntil = performance.now() + 9000;
  hinted = target;
  hintTimers.forEach(clearTimeout);
  ui.toast(text, 7);
  stage.focus({ preventScroll: true });
});
$('mute').addEventListener('click', () => { setSound(!sound.on); $('mute').textContent = sound.on ? 'Sound on' : 'Sound off'; write('mute', sound.on ? '' : 1); stage.focus({ preventScroll: true }); });
document.addEventListener('visibilitychange', () => { if (document.hidden && running) togglePause(); });

// ---------------------------------------------------------------- drawing
const GLOWS = ['255,176,59', '255,91,64', '69,208,186', '255,216,107', '233,80,120'];
const flakes = Array.from({ length: 34 }, () => ({ x: Math.random(), y: Math.random(), v: 0.05 + Math.random() * 0.09, s: 0.7 + Math.random() * 1.6, p: Math.random() * 6 }));

function render(dt) {
  const s = game, now = performance.now() / 1000, W = stage.width, k = (W / view.w) * view.s;
  if (s) for (const r of ROOMS) if (s.dirty[r.id]) { composeRoom(r, s); s.dirty[r.id] = false; }
  const x0 = view.cx - view.w / 2 / view.s, y0 = view.cy - view.h / 2 / view.s, seen = (r) => r.x < x0 + W / k && r.x + r.w > x0 && r.y < y0 + stage.height / k && r.y + r.h > y0;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalAlpha = 1;
  g.globalCompositeOperation = 'source-over';
  g.imageSmoothingQuality = 'high';
  g.fillStyle = '#0a1424';
  g.fillRect(0, 0, W, stage.height);
  g.setTransform(k, 0, 0, k, -x0 * k, -y0 * k);
  outside(now, x0, y0, W / k, stage.height / k);
  if (s) { deepen(s.grump, dt); s.grump.top = [s.grump.x, s.ground(s.grump) - 440]; }
  for (const r of ROOMS) if (seen(r)) drawRoom(r, s, now);
  if (!s) return;
  spots(now, s, x0, y0, W / k, stage.height / k);
  if (s.elf.busy) { const e = s.elf; ring(e.x, s.ground(e) - 409, 21 * mark(), 1 - e.busy.left / e.busy.total, '#dd9c2f'); }
  drawPlan(s, s.grump, x0, y0, W / k, stage.height / k);
  effects(s);
  overlays(s, s.grump);
}

// One room: its picture, what moves in it, whoever is in it, and what stands in front of them.
function drawRoom(r, s, now) {
  const a = art.rooms[r.id];
  g.save();
  g.translate(r.x, r.y);
  g.beginPath();
  g.rect(0, 0, r.w, r.h);
  g.clip();
  g.drawImage(a.scene, 0, 0, r.w, r.h);
  if (r.panes) snow(now, r.panes);
  if (r.fire) fire(now, r.fire, s?.magic[r.id]);
  if (r.steam) steam(now, r.steam, s);
  if (s) {
    bulbs(now, s.light[r.id], a.bulbs, r.w);
    const e = s.elf, m = s.grump, hidden = e.hide && e.hide.room === r.id;
    if (hidden) drawHidden(r, e);
    const ahead = e.stair && (!m.stair || onStairs(e.stair.u).scale < onStairs(m.stair.u).scale); // whoever is deeper in the room comes first
    if (ahead) climber(r, e);
    if (m.stair) climber(r, m); else if (m.floor === r.floor && Math.abs(m.x - r.x - r.w / 2) < r.w / 2 + 300) drawGrump(r, m);
    if (e.stair) { if (!ahead) climber(r, e); } else if (!e.hide && e.floor === r.floor && Math.abs(e.x - r.x - r.w / 2) < r.w / 2 + 200) {
      const x = e.x - r.x, up = e.hop > 0 ? Math.sin((e.hop / 0.22) * Math.PI) * 26 : 0;
      shadow(x, ROOM.floor, 74);
      drawSprite(g, e.anim, e.t, x, ROOM.floor - up, { flip: e.dir < 0, speed: e.anim === 'elf_walk' && e.run ? 1.6 : 1, alpha: e.safe > 0 && !(e.stun > 0) && Math.sin(now * 16) > 0 ? 0.6 : 1 });
    }
  }
  if (r.front) drawCutout(g, r, r.front);
  g.restore();
}

// Somebody between the floors. Behind the arch of the landing only the opening shows him.
function climber(r, who) {
  const p = onStairs(who.stair.u);
  if (p.room !== r.id) return;
  g.save();
  if (p.behind) { arch(g); g.clip(); }
  if (!p.behind) shadow(r.w / 2, p.y, (who === game.grump ? 158 : 74) * p.scale);
  drawSprite(g, who.anim, who.t, r.w / 2, p.y, { scale: p.scale, alpha: p.alpha, speed: who.run ? 1.4 : 1 });
  g.restore();
  who.top = [r.x + r.w / 2, r.y + p.y - 440 * p.scale];
}

function drawHidden(r, e) {
  const h = e.hide, up = e.hop > 0 ? Math.sin((e.hop / 0.22) * Math.PI) * 26 : 0;
  drawSprite(g, 'elf_idle', e.t, h.hx - r.x, h.hy - r.y - up, { scale: h.scale || 0.8 });
  drawCutout(g, r, h.id);
}

function shadow(x, y, r) {
  g.save();
  g.translate(x, y + 2);
  g.scale(1, 0.2);
  glow(g, 0, 0, r * 1.7, '14,6,3', 0.95);
  g.restore();
  g.globalAlpha = 1;
}

// With his back to the room he stands a little deeper in it.
function deepen(m, dt) { m.deep = (m.deep || 0) + ((m.state === 'warm' || m.state === 'stir' ? 1 : 0) - (m.deep || 0)) * Math.min(1, dt * 5); }

function drawGrump(r, m) {
  const y = ROOM.floor - 34 * m.deep, scale = 1 - 0.05 * m.deep;
  if (m.anim === 'grump_doze' || m.anim === 'grump_nap') {
    const f = r.fixed?.[m.state];
    if (!f) return;
    drawSprite(g, m.anim, m.t, 0, f.y);
    m.top = [r.x + f.x, r.y + f.top];
  } else {
    shadow(m.x - r.x, y, 158 * scale);
    drawSprite(g, m.anim, m.t, m.x - r.x, y, { flip: m.dir < 0, scale });
    m.top = [m.x, r.y + y - 440];
  }
}

// Where he is off to next, in a paper circle above his head. When he is out of view, the circle waits at the edge of the picture
// on his side, with his face in it.
function drawPlan(s, m, x0, y0, w, h) {
  if (s.over) return;
  const u = mark(), walks = m.state === 'walk', next = walks || m.errand ? s.aim() : ROUND[(m.stop + 1) % ROUND.length];
  const wait = walks ? 0 : Math.max(0, m.left) / s.aim().time, react = m.state === 'react', [tx, ty] = m.top, body = ty + 250;
  if (m.x < x0 - 40 || m.x > x0 + w + 40 || body < y0 || body > y0 + h) {
    const edge = 62 * u, x = Math.max(x0 + edge, Math.min(x0 + w - edge, m.x)), y = Math.max(y0 + edge, Math.min(y0 + h - edge, body)), turn = Math.atan2(body - y, m.x - x);
    g.globalAlpha = 0.96;
    g.fillStyle = '#f3e6c6';
    g.save();
    g.translate(x, y);
    g.rotate(turn);
    g.beginPath();
    g.moveTo(57 * u, 0);
    g.lineTo(34 * u, -17 * u);
    g.lineTo(34 * u, 17 * u);
    g.fill();
    g.restore();
    disc(x, y, 40 * u, art.icons.face, react ? 0 : wait);
    if (!react) disc(x + (x > x0 + w / 2 ? -34 : 34) * u, y + (y > y0 + h / 2 ? -40 : 40) * u, 24 * u, art.icons[next.icon]);
    return;
  }
  if (react) return;
  const x = tx, y = Math.max(y0 + 60 * u, ty - 40 * u);
  disc(x, y, 37 * u, art.icons[next.icon], wait);
  if (m.seen > 0.02) {
    g.fillStyle = m.seen > 0.6 ? '#a8322a' : '#dd9c2f';
    g.beginPath();
    g.arc(x + 33 * u, y - 27 * u, (13 + 13 * m.seen) * u, 0, 7);
    g.fill();
    write2(m.seen > 0.6 ? '!' : '?', x + 33 * u, y - 26 * u, (20 + 14 * m.seen) * u, '#f3e6c6');
  }
}

function disc(x, y, r, pic, wait = 0) {
  g.globalAlpha = 0.96;
  g.fillStyle = '#f3e6c6';
  g.beginPath();
  g.arc(x, y, r, 0, 7);
  g.fill();
  g.save();
  g.beginPath();
  g.arc(x, y, r * 0.84, 0, 7);
  g.clip();
  if (pic) g.drawImage(pic, x - r * 0.84, y - r * 0.84, r * 1.68, r * 1.68);
  g.restore();
  if (wait) { g.strokeStyle = '#a8322a'; g.lineWidth = r * 0.135; g.beginPath(); g.arc(x, y, r * 0.945, -1.571, -1.571 + 6.283 * Math.min(1, wait)); g.stroke(); }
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

function fire(now, at, magic) {
  const f = art.meta.fire, i = Math.floor(now * 11) % f.n, [x, y, r] = at.glow;
  g.save();
  if (at.clip) { g.beginPath(); g.rect(...at.clip); g.clip(); }
  g.globalCompositeOperation = 'lighter';
  g.drawImage(magic ? art.img.magic : art.img.fire, (i % f.cols) * f.w, Math.floor(i / f.cols) * f.h, f.w, f.h, at.x, at.y, at.w, at.h);
  g.restore();
  if (at.bars) { g.fillStyle = '#120c09'; for (const b of at.bars) g.fillRect(b - 1.2, at.clip[1], 2.4, at.clip[3]); }
  const flick = calm ? 0.5 : 0.5 + 0.25 * Math.sin(now * 7.3) + 0.25 * Math.sin(now * 11.9);
  g.globalCompositeOperation = 'lighter';
  glow(g, x, y, r, magic ? GLOWS[Math.floor(now * 1.5) % 5] : '255,120,40', 0.12 + 0.07 * flick);
  g.globalAlpha = 1;
  g.globalCompositeOperation = 'source-over';
}

// Slow puffs over the pots. `with` makes a puff wait for its prank.
function steam(now, list, s) {
  for (const p of list) {
    if (p.with && !s?.changed[p.with]) continue;
    for (let i = 0; i < 6; i++) {
      const t = (now * 0.22 + i / 6) % 1, x = p.x + Math.sin(now * 0.9 + i * 2.1) * p.size * 0.5 * t;
      glow(g, x, p.y - t * p.size * 3.4, p.size * (0.45 + 0.9 * t), '236,224,206', 0.24 * Math.sin(t * Math.PI));
    }
  }
  g.globalAlpha = 1;
}

function snow(now, panes) {
  const x0 = Math.min(...panes.map((p) => p[0])), y0 = Math.min(...panes.map((p) => p[1])), w = Math.max(...panes.map((p) => p[0] + p[2])) - x0, h = Math.max(...panes.map((p) => p[1] + p[3])) - y0;
  g.save();
  g.beginPath();
  for (const p of panes) g.rect(...p);
  g.clip();
  fall(now, x0, y0, w, h, 1);
  g.restore();
}
function fall(now, x0, y0, w, h, size) {
  g.fillStyle = '#eef4ff';
  g.globalAlpha = 0.75;
  for (const f of flakes) {
    g.beginPath();
    g.arc(x0 + ((f.x + 0.03 * Math.sin(now * 0.8 + f.p) + 1) % 1) * w, y0 + ((f.y + now * f.v) % 1) * h, f.s * size, 0, 7);
    g.fill();
  }
  g.globalAlpha = 1;
}

// Around the house: the winter night, the roof edge above and the snow below.
function outside(now, x0, y0, w, h) {
  const { x, y, w: W, h: H } = HOUSE;
  if (y0 < y || x0 < x || x0 + w > x + W || y0 + h > y + H) fall(now, x0, y0, w, h, 2.4);
  const strip = (img, from, to, sy) => {
    const a = Math.max(from, x0), b = Math.min(to, x0 + w);
    if (a >= b) return;
    g.save();
    g.beginPath();
    g.rect(a, sy, b - a, img.height);
    g.clip();
    for (let i = Math.floor((a - x) / img.width); x + i * img.width < b; i++) g.drawImage(img, x + i * img.width, sy);
    g.restore();
  };
  for (const f of FLOORS) strip(art.img.eave, f.roof[0], f.roof[1], f.y - 300);
  strip(art.img.snowbank, -Infinity, Infinity, y + H);
  // The outer posts are the ones of the hall, the beam between the storeys is the edge of the living room floor.
  const post = 56, { scene, scale } = art.rooms.hall, beam = art.rooms.living.scene, tall = scene.height;
  FLOORS.forEach((f, i) => {
    g.drawImage(scene, 0, 0, post * scale, tall, f.x - post, f.y, post, ROOM.h);
    if (!i) g.drawImage(scene, scene.width - post * scale, 0, post * scale, tall, f.x + f.w, f.y, post, ROOM.h);
    if (i) for (let k = 0; k < 2; k++) { const len = Math.min(ROOM.w, f.w + post - k * ROOM.w); g.drawImage(beam, 0, beam.height * 0.981, len * art.rooms.living.scale, beam.height * 0.019, f.x - post + k * ROOM.w, f.y + ROOM.h, len, STOREY - ROOM.h); }
  });
  const below = y + H + 239;
  if (y0 + h > below) {
    const shade = g.createLinearGradient(0, below, 0, below + 700);
    shade.addColorStop(0, '#525a70');
    shade.addColorStop(1, '#0a1424');
    g.fillStyle = shade;
    g.fillRect(x0, below, w, y0 + h - below);
  }
}

function bulbs(now, light, list, w) {
  g.globalCompositeOperation = 'lighter';
  list.forEach(([x, y], i) => {
    const v = light[Math.max(0, Math.min(light.length - 1, Math.floor((x / w) * light.length)))];
    if (v > 0) glow(g, x, y, 34, GLOWS[i % 5], v * (0.32 + (calm ? 0 : 0.22 * Math.sin(now * 2.2 + i * 2.1))));
  });
  g.globalCompositeOperation = 'source-over';
  g.globalAlpha = 1;
}

// Places worth a click: a faint twinkle in the elf's room, more under the mouse, and rings and an arrow after the hint button.
function spots(now, s, x0, y0, w, h) {
  const all = performance.now() < hintUntil, near = s.nearest(), here = s.room(s.elf).id, u = mark();
  const same = (a, b) => a && a.id === b.id && a.kind === b.kind;
  g.globalCompositeOperation = 'lighter';
  for (const t of s.targets()) {
    const search = t.kind === 'search', k = same(hover, t) ? 1 : all && (search || same(hinted, t)) ? 0.95 : same(near, t) ? 0.5 : search && t.room === here ? 0.3 : 0;
    if (!k) continue;
    if (k === 0.3) { // two slow stars that light up in turn at new places
      for (let i = 0; i < 2; i++) { const p = now * 0.55 + i * 0.5 + t.x * 0.013, n = Math.floor(p), q = Math.sin((p - n) * Math.PI), a = n * 2.4 + i * 3; star(t.x + Math.cos(a) * t.r * 0.55, t.y + Math.sin(a) * t.r * 0.45, 26 * q * u, q); }
      continue;
    }
    glow(g, t.x, t.y, t.r * 1.35, '255,214,130', k * (all ? 0.12 : 0.3 + 0.1 * Math.sin(now * 5)));
    for (let i = 0; i < 5; i++) { const a = now * 0.9 + i * 1.257, q = 0.5 + 0.5 * Math.sin(now * 4 + i * 2); glow(g, t.x + Math.cos(a) * t.r * 0.8, t.y + Math.sin(a) * t.r * 0.62, 7 + 7 * q, '255,240,200', k * q); }
  }
  g.globalCompositeOperation = 'source-over';
  g.globalAlpha = 1;
  if (!all) return;
  for (const t of s.targets()) if (t.kind === 'search' && !same(hinted, t)) circle(t.x, t.y, t.r * (0.9 + 0.05 * Math.sin(now * 5)), 4 * u, '#ffd27a');
  const t = hinted && s.targets().find((q) => same(hinted, q));
  if (!t) return;
  const edge = 70 * u, x = Math.max(x0 + edge, Math.min(x0 + w - edge, t.x)), y = Math.max(y0 + edge * 1.6, Math.min(y0 + h - edge, t.y)), away = Math.abs(x - t.x) > t.r || Math.abs(y - t.y) > t.r;
  if (!away) circle(t.x, t.y, t.r * (1 + 0.07 * Math.sin(now * 6)), 8 * u, '#ff7a5c');
  pointer(x, y - (away ? 0 : t.r + 26 * u), away ? Math.atan2(t.y - y, t.x - x) : Math.PI / 2, u, 12 * Math.abs(Math.sin(now * 4)) * u);
}

function star(x, y, r, alpha) {
  glow(g, x, y, r * 1.3, '255,214,130', alpha * 0.7);
  g.globalAlpha = alpha;
  g.fillStyle = '#fff3cf';
  g.beginPath();
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, q = i % 2 ? r * 0.16 : r; g.lineTo(x + Math.sin(a) * q, y - Math.cos(a) * q); }
  g.fill();
}

function circle(x, y, r, width, color) {
  for (const [w, c] of [[width * 2, '#0b1a16aa'], [width, color]]) { g.lineWidth = w; g.strokeStyle = c; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); }
}

// A big arrow with its tip near x, y, bouncing along its own direction.
function pointer(x, y, turn, u, bounce) {
  g.save();
  g.translate(x, y);
  g.rotate(turn);
  g.translate(-bounce, 0);
  g.scale(u, u);
  g.beginPath();
  [[14, 0], [-22, -34], [-22, -14], [-62, -14], [-62, 14], [-22, 14], [-22, 34]].forEach(([a, b]) => g.lineTo(a, b));
  g.closePath();
  g.lineJoin = 'round';
  g.lineWidth = 9;
  g.strokeStyle = '#1b0e09';
  g.stroke();
  g.fillStyle = '#ff7a5c';
  g.fill();
  g.restore();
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
    const half = say.offsetWidth / 2 + 8, [x, y] = toPage(...m.top);
    say.style.left = Math.max(half, Math.min(innerWidth - half, x)) + 'px';
    say.style.top = Math.max(say.offsetHeight + 4, y) + 'px';
  }
  const lab = $('label');
  lab.hidden = !(running && hover);
  if (hover && running) {
    lab.textContent = hover.kind === 'hide' ? `Hide behind ${hover.name}` : hover.kind === 'search' ? `Search ${hover.name}` : hover.name[0].toUpperCase() + hover.name.slice(1);
    const half = lab.offsetWidth / 2 + 8, [x, y] = toPage(hover.x, hover.y - hover.r * 0.8);
    lab.style.left = Math.max(half, Math.min(innerWidth - half, x)) + 'px';
    lab.style.top = Math.max(view.top + lab.offsetHeight, y) + 'px';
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
  aim(dt);
  render(dt);
}

// ---------------------------------------------------------------- start
addEventListener('resize', resize);
if (read('mute')) { setSound(false); $('mute').textContent = 'Sound off'; }
$('cozy').querySelector('span').insertAdjacentHTML('afterend', PRANKS.map(() => '<i></i>').join(''));
loadArt((p) => { if (!failed) $('play').textContent = `Loading ${Math.round(p * 100)}%`; }).then(() => {
  const blank = { light: Object.fromEntries(ROOMS.map((r) => [r.id, [0]])), changed: {} };
  ROOMS.forEach((r) => composeRoom(r, blank));
  resize();
  $('play').disabled = false;
  $('play').textContent = 'Sneak in';
  $('play').focus({ preventScroll: true });
  requestAnimationFrame(loop);
}).catch((e) => { failed = true; $('lead').textContent = `${e.message}. Check the connection and reload the page.`; $('play').textContent = 'Reload'; $('play').disabled = false; });

if (location.hash === '#debug') Object.defineProperty(window, 'debug', { get: () => ({ game, view, SPOTS, ROOMS }) });
