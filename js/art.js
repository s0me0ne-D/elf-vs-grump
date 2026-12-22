// Loads the pre-rendered pictures and draws them. No 3D happens in the browser.
import { ROOM, ROOMS } from './house.js';

const load = (src) => new Promise((ok, fail) => {
  const i = new Image();
  i.onload = () => ok(i);
  i.onerror = () => fail(new Error('Could not load ' + src));
  i.src = src;
});
const json = async (src) => {
  const r = await fetch(src);
  if (!r.ok) throw new Error('Could not load ' + src);
  return r.json();
};

// sprites: the characters; img: pictures every room shares; rooms: each room's own pictures, its data and its finished picture `scene`.
export const art = { sprites: {}, img: {}, icons: {}, rooms: {} };

export async function loadArt(progress) {
  const [meta, ...own] = await Promise.all([json('assets/art.json'), ...ROOMS.map((r) => json(`assets/${r.id}/room.json`))]);
  const jobs = [];
  const want = (src, keep) => jobs.push(() => load(`assets/${src}.webp`).then(keep));
  art.meta = meta;
  for (const [name, s] of Object.entries(meta.sprites)) want(name, (img) => { art.sprites[name] = { ...s, img }; });
  for (const f of ['fire', 'magic', 'eave', 'snowbank']) want(f, (img) => { art.img[f] = img; });
  ROOMS.forEach((r, i) => {
    const a = art.rooms[r.id] = { ...own[i], img: {}, cut: {} };
    for (const f of ['dark', 'lit', ...Object.keys(a.masks).map((m) => 'mask_' + m), ...a.patches.map((p) => p.file)]) want(`${r.id}/${f}`, (img) => { a.img[f] = img; });
  });
  let done = 0;
  await Promise.all(jobs.map((j) => j().then(() => progress(++done / jobs.length))));
  for (const r of ROOMS) {
    const a = art.rooms[r.id];
    a.scale = a.img.dark.width / r.w;
    a.scene = canvas(a.img.dark.width, a.img.dark.height);
    for (const [k, [x, y, s]] of Object.entries(r.crops)) {
      const c = art.icons[k] = canvas(96, 96);
      c.getContext('2d').drawImage(a.img.dark, x * a.scale, y * a.scale, s * a.scale, s * a.scale, 0, 0, 96, 96);
    }
  }
  const face = art.icons.face = canvas(96, 96), s = art.sprites.grump_walk, [sx, sy, w] = s.frames[0];
  face.getContext('2d').drawImage(s.img, sx + w * 0.16, sy, w * 0.72, w * 0.72, 0, 2, 96, 96);
}

export function canvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return c;
}

// A room's picture for the current state: dark plate, changed objects, then each lit part fading in.
let tmp;
export function composeRoom(room, state) {
  const a = art.rooms[room.id], { scene, img, patches, scale: r } = a, g = scene.getContext('2d'), W = scene.width, H = scene.height, light = state.light[room.id];
  const patch = (to, lit) => patches.filter((p) => p.lit === lit && state.changed[p.id]).forEach((p) => to.drawImage(img[p.file], p.x * r, p.y * r, p.w * r, p.h * r));
  g.drawImage(img.dark, 0, 0);
  patch(g, 0);
  a.cut = {};
  if (!light.some((v) => v > 0)) return;
  tmp ||= canvas(ROOM.w * 1.2, ROOM.h * 1.2);
  const t = tmp.getContext('2d'), n = light.length, fade = t.createLinearGradient(0, 0, W, 0), soft = 0.2 / n;
  t.globalCompositeOperation = 'copy';
  t.drawImage(img.lit, 0, 0);
  t.globalCompositeOperation = 'source-over';
  patch(t, 1);
  for (let i = 0; i < n; i++) {
    const c = `rgba(0,0,0,${light[i]})`;
    fade.addColorStop(i ? i / n + soft : 0, c);
    fade.addColorStop(i < n - 1 ? (i + 1) / n - soft : 1, c);
  }
  t.globalCompositeOperation = 'destination-in';
  t.fillStyle = fade;
  t.fillRect(0, 0, W, H);
  g.drawImage(tmp, 0, 0, W, H, 0, 0, W, H);
}

// Furniture cut out of the current room picture, drawn over somebody who is behind it.
export function drawCutout(g, room, name) {
  const a = art.rooms[room.id], [x, y, w, h] = a.masks[name], r = a.scale;
  if (!a.cut[name]) {
    const c = a.cut[name] = canvas(Math.round(w * r), Math.round(h * r)), k = c.getContext('2d');
    k.drawImage(a.img['mask_' + name], 0, 0, c.width, c.height);
    k.globalCompositeOperation = 'source-in';
    k.drawImage(a.scene, -x * r, -y * r);
  }
  g.drawImage(a.cut[name], x, y, w, h);
}

export function frameOf(name, time) {
  const s = art.sprites[name], i = Math.floor(time * s.fps);
  return s.loop ? i % s.frames.length : Math.min(i, s.frames.length - 1);
}

export function drawSprite(g, name, time, x, y, { flip = false, scale = 1, alpha = 1, speed = 1 } = {}) {
  const s = art.sprites[name], [sx, sy, w, h, dx, dy] = s.frames[frameOf(name, time * speed)];
  g.save();
  g.globalAlpha = alpha;
  g.translate(x, y);
  g.scale(flip ? -scale : scale, scale);
  g.drawImage(s.img, sx, sy, w, h, dx, dy, w, h);
  g.restore();
}

const dots = {};
export function glow(g, x, y, r, color, alpha) {
  if (!dots[color]) {
    const c = canvas(64, 64), k = c.getContext('2d'), q = k.createRadialGradient(32, 32, 0, 32, 32, 32);
    q.addColorStop(0, `rgba(${color},1)`);
    q.addColorStop(0.25, `rgba(${color},.45)`);
    q.addColorStop(1, `rgba(${color},0)`);
    k.fillStyle = q;
    k.fillRect(0, 0, 64, 64);
    dots[color] = c;
  }
  g.globalAlpha = Math.max(0, Math.min(1, alpha));
  g.drawImage(dots[color], x - r, y - r, r * 2, r * 2);
}
