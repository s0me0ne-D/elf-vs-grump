// Loads the pre-rendered pictures and draws them. No 3D happens in the browser.
import { STAGE, ICON_CROPS } from './level.js';

const load = (src) => new Promise((ok, fail) => {
  const i = new Image();
  i.onload = () => ok(i);
  i.onerror = () => fail(new Error('Could not load ' + src));
  i.src = src;
});

export const art = { sprites: {}, img: {}, icons: {} };

export async function loadArt(progress) {
  const meta = await (await fetch('assets/art.json')).json();
  const files = ['dark', 'lit', 'fire', 'magic', 'mask_tree', 'mask_chair', ...meta.patches.map((p) => p.file)];
  const sheets = Object.entries(meta.sprites);
  let done = 0;
  const tick = (p) => p.then((v) => { progress(++done / (files.length + sheets.length)); return v; });
  await Promise.all([
    ...files.map((f) => tick(load(`assets/${f}.webp`)).then((i) => { art.img[f] = i; })),
    ...sheets.map(([name, s]) => tick(load(`assets/${name}.webp`)).then((img) => { art.sprites[name] = { ...s, img }; })),
  ]);
  art.meta = meta;
  art.scene = canvas(meta.plate[0], meta.plate[1]);
  art.cut = {};
  for (const [k, [x, y, s]] of Object.entries(ICON_CROPS)) {
    const c = canvas(96, 96), r = meta.plate[0] / STAGE.w;
    c.getContext('2d').drawImage(art.img.dark, x * r, y * r, s * r, s * r, 0, 0, 96, 96);
    art.icons[k] = c;
  }
}

export function canvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return c;
}

// The room picture for the current state: dark plate, changed objects, then each lit quarter fading in.
let tmp;
export function composeScene(state) {
  const { scene, img, meta } = art, g = scene.getContext('2d'), W = scene.width, H = scene.height, r = W / STAGE.w;
  g.globalAlpha = 1;
  g.drawImage(img.dark, 0, 0);
  const patch = (lit) => meta.patches.filter((p) => p.lit === lit && state.changed[p.id])
    .forEach((p) => (lit ? tmp.getContext('2d') : g).drawImage(img[p.file], p.x * r, p.y * r, p.w * r, p.h * r));
  patch(0);
  if (state.light.some((v) => v > 0)) {
    tmp ||= canvas(W, H);
    const t = tmp.getContext('2d');
    t.globalCompositeOperation = 'source-over';
    t.drawImage(img.lit, 0, 0);
    patch(1);
    const n = state.light.length, fade = t.createLinearGradient(0, 0, W, 0), soft = 0.05;
    for (let i = 0; i < n; i++) {
      const c = `rgba(0,0,0,${state.light[i]})`;
      fade.addColorStop(i ? i / n + soft : 0, c);
      fade.addColorStop(i < n - 1 ? (i + 1) / n - soft : 1, c);
    }
    t.globalCompositeOperation = 'destination-in';
    t.fillStyle = fade;
    t.fillRect(0, 0, W, H);
    g.drawImage(tmp, 0, 0);
  }
  art.cut = {};
}

// Furniture cut out of the current room picture, drawn over an elf who hides behind it.
export function cutout(name) {
  if (!art.cut[name]) {
    const c = canvas(art.scene.width, art.scene.height), g = c.getContext('2d');
    g.drawImage(art.img['mask_' + name], 0, 0, c.width, c.height);
    g.globalCompositeOperation = 'source-in';
    g.drawImage(art.scene, 0, 0);
    art.cut[name] = c;
  }
  return art.cut[name];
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
