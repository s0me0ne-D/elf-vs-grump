// All sound is synthesised in the browser, so there are no audio files to download.
let ctx, master, music, noiseBuffer, timer, bar = 0, nextBar = 0, tense = 0;
export const sound = { on: true };

export function startAudio() {
  if (ctx) return ctx.resume();
  ctx = new (window.AudioContext || window.webkitAudioContext)();
  master = ctx.createGain();
  master.gain.value = sound.on ? 0.8 : 0;
  master.connect(ctx.destination);
  music = ctx.createGain();
  music.gain.value = 0.26;
  music.connect(master);
  noiseBuffer = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
  const d = noiseBuffer.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  nextBar = ctx.currentTime + 0.1;
  timer = setInterval(schedule, 200);
}

export function setSound(on) {
  sound.on = on;
  if (master) master.gain.setTargetAtTime(on ? 0.8 : 0, ctx.currentTime, 0.05);
}

export function pauseAudio(p) {
  if (!ctx) return;
  if (p) { clearInterval(timer); ctx.suspend(); } else { ctx.resume(); clearInterval(timer); timer = setInterval(schedule, 200); }
}

export function setTension(v) { tense = v; }

const hz = (n) => 440 * 2 ** ((n - 69) / 12);

function tone(freq, t, len, { type = 'sine', gain = 0.2, to, out = master, attack = 0.004 } = {}) {
  const o = ctx.createOscillator(), g = ctx.createGain();
  o.type = type;
  o.frequency.setValueAtTime(freq, t);
  if (to) o.frequency.exponentialRampToValueAtTime(to, t + len);
  g.gain.setValueAtTime(0, t);
  g.gain.linearRampToValueAtTime(gain, t + attack);
  g.gain.exponentialRampToValueAtTime(0.0001, t + len);
  o.connect(g).connect(out);
  o.start(t);
  o.stop(t + len + 0.02);
}

function noise(t, len, freq, q, gain, to) {
  const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  s.buffer = noiseBuffer;
  f.type = 'bandpass';
  f.frequency.setValueAtTime(freq, t);
  if (to) f.frequency.exponentialRampToValueAtTime(to, t + len);
  f.Q.value = q;
  g.gain.setValueAtTime(gain, t);
  g.gain.exponentialRampToValueAtTime(0.0001, t + len);
  s.connect(f).connect(g).connect(master);
  s.start(t, Math.random() * 0.5);
  s.stop(t + len);
}

// Music box: the four-note bell figure of the Ukrainian New Year song "Shchedryk" (Mykola Leontovych, 1916).
const FIGURE = [[0, 0], [1, -1], [1.5, 0], [2, -3]];
const BASS = [55, 53, 51, 50, 55, 53, 51, 50, 48, 50, 51, 53, 55, 50, 43, 43];
function box(n, t, gain) {
  tone(hz(n), t, 1.1, { gain, out: music });
  tone(hz(n) * 4.02, t, 0.25, { gain: gain * 0.22, out: music });
}
function schedule() {
  while (nextBar < ctx.currentTime + 0.5) {
    const beat = tense ? 0.31 : 0.4, i = bar % 16;
    if (i < 14) for (const [b, n] of FIGURE) box((i >= 8 && i < 12 ? 82 : 70) + 12 + n, nextBar + b * beat, 0.34);
    tone(hz(BASS[i]), nextBar, beat * 2.8, { type: 'triangle', gain: 0.36, out: music, attack: 0.02 });
    if (i % 4 > 1) tone(hz(BASS[i] + 12 + (i % 2 ? 4 : 3)), nextBar + beat, beat * 1.6, { gain: 0.14, out: music, attack: 0.03 });
    if (tense) for (let k = 0; k < 3; k++) tone(58, nextBar + k * beat, 0.16, { gain: 0.5, to: 40, out: music });
    nextBar += beat * 3;
    bar++;
  }
}

export const sfx = {
  jingle(n = 7, gain = 0.05) {
    if (!ctx) return;
    for (let i = 0; i < n; i++) {
      const t = ctx.currentTime + i * 0.055 + Math.random() * 0.03, f = 2300 + Math.random() * 1700;
      tone(f, t, 0.4, { gain });
      tone(f * 1.51, t, 0.22, { gain: gain * 0.6 });
    }
  },
  step(loud) { if (ctx) noise(ctx.currentTime, 0.07, loud ? 420 : 900, 1.2, loud ? 0.35 : 0.05); },
  thud() { if (!ctx) return; const t = ctx.currentTime; tone(90, t, 0.16, { gain: 0.3, to: 45 }); noise(t, 0.08, 180, 1, 0.2); },
  rustle() { if (ctx) for (let i = 0; i < 4; i++) noise(ctx.currentTime + i * 0.11, 0.09, 2600 + Math.random() * 1500, 0.8, 0.09); },
  found() { if (ctx) [76, 81, 85, 88].forEach((n, i) => tone(hz(n), ctx.currentTime + i * 0.07, 0.45, { gain: 0.16, type: 'triangle' })); },
  set() { if (ctx) [69, 74].forEach((n, i) => tone(hz(n), ctx.currentTime + i * 0.09, 0.3, { gain: 0.18, type: 'triangle' })); },
  gasp() { if (!ctx) return; const t = ctx.currentTime; noise(t, 0.28, 700, 3, 0.5, 2200); tone(210, t, 0.3, { type: 'triangle', gain: 0.25, to: 520 }); },
  grumble(n = 5) {
    if (!ctx) return;
    for (let i = 0; i < n; i++) {
      const t = ctx.currentTime + i * 0.17, f = 85 + Math.random() * 45;
      tone(f, t, 0.15, { type: 'sawtooth', gain: 0.10, to: f * (0.8 + Math.random() * 0.5), attack: 0.02 });
      noise(t, 0.12, 380 + Math.random() * 300, 4, 0.18);
    }
  },
  // The kettle's carol: the first notes of "Shchedryk" on a breathy whistle.
  whistle() { if (ctx) [0, -1, 0, -3, 0, -1, 0, -3].forEach((n, i) => { const t = ctx.currentTime + i * 0.17; tone(hz(94 + n), t, 0.2, { gain: 0.1, attack: 0.03 }); noise(t, 0.16, hz(94 + n), 14, 0.35); }); },
  cuckoo() { if (ctx) for (let k = 0; k < 3; k++) [76, 72].forEach((n, i) => { const t = ctx.currentTime + k * 0.62 + i * 0.25; tone(hz(n), t, 0.27, { gain: 0.24, attack: 0.03 }); tone(hz(n) * 2, t, 0.2, { gain: 0.05, attack: 0.03 }); }); },
  giggle() { if (ctx) for (let k = 0; k < 9; k++) tone(hz(86 + (k * 5) % 9), ctx.currentTime + k * 0.09, 0.08, { type: 'triangle', gain: 0.12, to: hz(91 + (k * 5) % 9) }); },
  strum() { if (ctx) [[67, 72, 76, 81], [69, 72, 77, 81], [67, 71, 74, 79], [67, 72, 76, 84]].forEach((chord, k) => chord.forEach((n, i) => { const t = ctx.currentTime + k * 0.42 + i * 0.028; tone(hz(n), t, 0.55, { type: 'triangle', gain: 0.13 }); tone(hz(n) * 2, t, 0.16, { gain: 0.05 }); })); },
  ring() { if (ctx) for (let i = 0; i < 22; i++) { const t = ctx.currentTime + i * 0.065; tone(i % 2 ? 2093 : 1760, t, 0.12, { gain: 0.08 }); tone(i % 2 ? 3140 : 2640, t, 0.07, { gain: 0.04 }); } },
  squeak() { if (ctx) [0, 0.24, 0.62].forEach((d, i) => { const t = ctx.currentTime + d; tone(640, t, 0.09, { type: 'triangle', gain: 0.16, to: 1150 + i * 90, attack: 0.01 }); tone(1100, t + 0.09, 0.09, { type: 'triangle', gain: 0.12, to: 700 }); }); },
  hoot() { if (ctx) [[0, 0.16], [0.3, 0.5], [1.0, 0.16], [1.3, 0.5]].forEach(([d, len]) => { const t = ctx.currentTime + d; tone(392, t, len, { gain: 0.3, to: 349, attack: 0.04 }); tone(784, t, len * 0.8, { gain: 0.04, to: 698, attack: 0.04 }); noise(t, len, 420, 6, 0.1); }); },
  snore() { if (ctx) noise(ctx.currentTime, 1.1, 170, 5, 0.22, 330); },
  caught() { if (ctx) [64, 63, 62, 57].forEach((n, i) => tone(hz(n), ctx.currentTime + i * 0.13, 0.3, { type: 'square', gain: 0.07 })); },
  sparkle() { if (ctx) for (let i = 0; i < 14; i++) tone(hz(84 + Math.floor(Math.random() * 20)), ctx.currentTime + i * 0.05, 0.3, { gain: 0.06 }); },
  lights() { if (ctx) [70, 74, 77, 82, 86].forEach((n, i) => tone(hz(n), ctx.currentTime + i * 0.09, 0.9, { gain: 0.15, type: 'triangle' })); },
  win() { if (ctx) [70, 74, 77, 82, 77, 82, 86, 89].forEach((n, i) => { tone(hz(n), ctx.currentTime + i * 0.14, 1.1, { gain: 0.16, type: 'triangle' }); tone(hz(n) * 2, ctx.currentTime + i * 0.14, 0.7, { gain: 0.06 }); }); },
};
