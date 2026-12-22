// Rules of the game: the elf, the grump and his round, pranks, hiding and being caught.
import { STAGE, SPOTS, ITEMS, EXTRAS, PRANKS, HIDES, ROUND } from './level.js';
import { sfx, setTension } from './audio.js';

const ELF_WALK = 185, ELF_RUN = 340, GRUMP_WALK = 104, LEFT = 70, RIGHT = 1530;
const shuffle = (a) => a.map((v) => [Math.random(), v]).sort((p, q) => p[0] - q[0]).map((p) => p[1]);

export class Game {
  constructor(ui) {
    this.ui = ui;
    this.time = 0;
    this.hearts = 3;
    this.score = 0;
    this.chain = 0;
    this.items = [];
    this.found = {};
    this.pranks = Object.fromEntries(PRANKS.map((p) => [p.id, 'idle'])); // idle, set, done
    this.light = PRANKS.map(() => 0);
    this.changed = {};
    this.dirty = true;
    this.over = null;
    this.stash = Object.fromEntries(shuffle(SPOTS).map((s, i) => [s.id, i < 4 ? Object.keys(ITEMS)[i] : EXTRAS[i - 4].id]));
    this.elf = { x: 480, y: STAGE.floor, dir: 1, anim: 'elf_idle', t: 0, goal: null, run: false, hide: null, hop: 0, safe: 0, busy: null };
    this.grump = { x: RIGHT + 330, dir: -1, anim: 'grump_walk', t: 0, stop: ROUND.length - 1, state: 'away', left: ROUND.at(-1).time + 3, seen: 0, say: null };
    this.fx = [];
  }

  // ---------------------------------------------------------------- player input
  order(target, run) {
    const e = this.elf;
    if (this.over || e.stun > 0) return;
    e.busy = null;
    e.run = run;
    if (e.hide && target.kind === 'hide' && target.id === e.hide.id) return;
    if (e.hide) this.leaveHide();
    e.goal = { ...target, x: Math.max(LEFT, Math.min(RIGHT, target.at)) };
  }

  steer(dir, run) {
    const e = this.elf;
    if (this.over || e.stun > 0) return;
    if (dir && e.hide) this.leaveHide();
    if (dir) { e.goal = { kind: 'steer', x: dir > 0 ? RIGHT : LEFT }; e.run = run; e.busy = null; } else if (e.goal?.kind === 'steer') e.goal = null;
  }

  // What the action key would do from here.
  nearest() {
    const all = [...this.targets()].filter((t) => Math.abs(t.at - this.elf.x) < 95);
    return all.sort((a, b) => Math.abs(a.at - this.elf.x) - Math.abs(b.at - this.elf.x))[0];
  }

  targets() {
    return [
      ...PRANKS.filter((p) => this.pranks[p.id] === 'idle').map((p) => ({ ...p, kind: 'prank' })),
      ...SPOTS.filter((s) => !this.found[s.id]).map((s) => ({ ...s, kind: 'search' })),
      ...HIDES.map((h) => ({ ...h, kind: 'hide' })),
    ];
  }

  leaveHide() {
    const e = this.elf;
    e.x = e.hide.at;
    e.hide = null;
    e.hop = 0.22;
  }

  // ---------------------------------------------------------------- one step of time
  update(dt) {
    this.time += dt;
    this.moveElf(dt);
    this.moveGrump(dt);
    if (!this.over) this.watch(dt);
    this.light.forEach((v, i) => {
      const goal = this.litCount > i ? 1 : 0;
      if (v !== goal) { this.light[i] = Math.min(goal, v + dt * 0.9); this.dirty = true; }
    });
    for (const p of this.fx) { p.life -= dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += (p.g || 0) * dt; }
    this.fx = this.fx.filter((p) => p.life > 0);
  }

  get litCount() { return Object.values(this.pranks).filter((p) => p === 'done').length; }

  moveElf(dt) {
    const e = this.elf;
    e.t += dt;
    e.hop = Math.max(0, e.hop - dt);
    e.safe = Math.max(0, e.safe - dt);
    e.moving = false;
    if (e.stun > 0) {
      e.stun -= dt;
      if (e.stun <= 0 && !this.over) { e.safe = 5; this.order({ ...HIDES[0], kind: 'hide' }, true); }
      return;
    }
    if (this.over) return;
    if (e.busy) {
      e.busy.left -= dt;
      if (e.busy.left <= 0) { const b = e.busy; e.busy = null; b.then(); }
      return this.act('elf_search');
    }
    if (e.joy > 0) { e.joy -= dt; return this.act('elf_joy'); }
    if (e.goal && !e.hide) {
      const d = e.goal.x - e.x, v = (e.run ? ELF_RUN : ELF_WALK) * dt;
      if (Math.abs(d) > v) {
        e.dir = Math.sign(d);
        e.x += e.dir * v;
        e.moving = true;
        this.act('elf_walk');
        e.steps = (e.steps || 0) + v;
        if (e.steps > (e.run ? 62 : 42)) { e.steps = 0; sfx.step(e.run); if (e.run) this.puff(e.x - e.dir * 20, STAGE.floor - 6, 2); }
        return;
      }
      e.x = e.goal.x;
      const g = e.goal;
      e.goal = null;
      this.arrive(g);
      return;
    }
    this.act('elf_idle');
  }

  act(anim) { const e = this.elf; if (e.anim !== anim) { e.anim = anim; e.t = 0; } }

  arrive(g) {
    const e = this.elf;
    if (g.kind === 'hide') {
      if (g.id === 'chair' && this.grump.state === 'doze') return this.ui.toast('Too risky. He is sitting right there!');
      return this.tuck(g);
    }
    if (g.kind === 'search') {
      e.dir = g.x < e.x - 5 ? -1 : 1;
      sfx.rustle();
      e.busy = { left: 1.5, total: 1.5, then: () => this.find(g) };
    }
    if (g.kind === 'prank') {
      if (!this.items.includes(g.item)) return this.ui.toast(g.need);
      if (g.id === 'chair' && this.grump.state === 'doze') return this.ui.toast('Not while he is sitting on it!');
      e.busy = { left: 1.3, total: 1.3, then: () => this.setPrank(g) };
      sfx.rustle();
    }
  }

  tuck(h) {
    const e = this.elf;
    e.hide = h;
    e.x = h.at;
    e.dir = 1;
    e.hop = 0.22;
    e.goal = null;
    this.act('elf_idle');
    if (h.id === 'tree') sfx.rustle();
  }

  find(s) {
    this.found[s.id] = true;
    const what = this.stash[s.id];
    if (ITEMS[what]) {
      this.items.push(what);
      this.ui.toast(ITEMS[what].found, what);
      sfx.found();
      if (what === 'bells') sfx.jingle();
      this.sparks(s.x, s.y, 12);
      this.score += 50;
    } else {
      const extra = EXTRAS.find((x) => x.id === what);
      this.ui.toast(extra.text);
      if (what === 'cookie') { this.hearts = Math.min(3, this.hearts + 1); this.score += 100; sfx.found(); } else sfx.thud();
    }
    this.ui.sync(this);
  }

  setPrank(p) {
    this.items = this.items.filter((i) => i !== p.item);
    this.pranks[p.id] = 'set';
    if (p.id === 'portrait' || p.id === 'sign') { this.changed[p.id] = true; this.dirty = true; }
    this.elf.joy = 0.75;
    sfx.set();
    this.sparks(p.x, p.y, 16);
    this.ui.toast(p.set);
    this.ui.sync(this);
  }

  // ---------------------------------------------------------------- the grump
  moveGrump(dt) {
    const g = this.grump, stop = ROUND[g.stop];
    g.t += dt;
    const show = (a) => { if (g.anim !== a) { g.anim = a; g.t = 0; } };
    if (g.state === 'happy' && this.over) return;
    if (g.state === 'walk') {
      const d = stop.go - g.x, v = GRUMP_WALK * dt;
      show('grump_walk');
      if (Math.abs(d) > v) {
        g.dir = Math.sign(d);
        g.x += g.dir * v;
        g.steps = (g.steps || 0) + v;
        if (g.steps > 44) { g.steps = 0; if (g.x < STAGE.w + 60) sfx.thud(); }
        return;
      }
      g.x = stop.go;
      g.left = stop.time;
      g.state = stop.does;
      if (stop.prank && this.pranks[stop.prank] === 'set') return this.trigger(PRANKS.find((p) => p.id === stop.prank));
      if (stop.does === 'away') { this.chain = 0; this.ui.toast('He is off to the kitchen for more cocoa.'); }
      return;
    }
    g.left -= dt;
    if (g.state === 'doze') {
      show('grump_doze');
      g.snore = (g.snore || 0) - dt;
      if (g.snore <= 0) { g.snore = 2.4; sfx.snore(); this.fx.push({ type: 'z', x: 1408, y: 400, vx: 12, vy: -34, life: 2.2, max: 2.2 }); }
    } else if (g.state === 'warm') show('grump_warm');
    else if (g.state === 'away') { g.x = STAGE.w + 290; } else if (g.queue) {
      show(g.queue[0].anim);
    }
    if (g.left > 0 || this.over) return;
    if (g.queue) {
      const last = g.queue.shift();
      if (last.after) last.after();
      if (this.over) return;
      if (g.queue.length) { const q = g.queue[0]; g.left = q.time; if (q.start) q.start(); show(q.anim); return; }
      g.queue = null;
    }
    g.state = 'walk';
    g.stop = (g.stop + 1) % ROUND.length;
    if (g.stop === 0) { g.x = STAGE.w + 250; sfx.grumble(3); this.ui.toast('Footsteps! He is coming back.'); }
  }

  play(...queue) {
    const g = this.grump;
    g.state = 'react';
    g.queue = queue;
    g.left = queue[0].time;
    queue[0].start?.();
    g.anim = queue[0].anim;
    g.t = 0;
  }

  say(text, time) { this.grump.say = { text, until: this.time + time }; }

  trigger(p) {
    const g = this.grump;
    this.chain++;
    const points = 200 * this.chain;
    g.dir = 1;
    this.play(
      { anim: 'grump_shock', time: 1.25, start: () => {
        this.say(p.shout, 2.9);
        sfx.gasp();
        if (p.id === 'chair') { sfx.jingle(16, 0.09); for (let i = 0; i < 9; i++) this.fx.push({ type: 'note', x: g.x + (Math.random() - 0.5) * 200, y: 620, vx: (Math.random() - 0.5) * 120, vy: -130 - Math.random() * 120, g: 60, life: 1.7, max: 1.7, n: i }); }
        if (p.id === 'fire') { this.magic = true; sfx.sparkle(); this.sparks(797, 640, 40, 260); }
        if (p.id === 'portrait' || p.id === 'sign') sfx.sparkle();
      } },
      { anim: 'grump_angry', time: 1.9, start: () => sfx.grumble(9) },
      { anim: 'grump_happy', time: 2.3, start: () => {
        this.pranks[p.id] = 'done';
        this.score += points;
        this.say(p.melt, 2.4);
        sfx.lights();
        this.fx.push({ type: 'text', text: `+${points}${this.chain > 1 ? `  chain x${this.chain}` : ''}`, x: g.x, y: 380, vx: 0, vy: -40, life: 1.8, max: 1.8 });
        this.ui.sync(this);
      }, after: () => { if (this.litCount === PRANKS.length) this.finish(true); } },
    );
  }

  // ---------------------------------------------------------------- does he notice?
  watch(dt) {
    const e = this.elf, g = this.grump, near = Math.abs(e.x - g.x), loud = e.run && e.moving;
    let rate = 0;
    if (!e.hide && e.safe <= 0 && !(e.stun > 0)) {
      if (g.state === 'walk' && g.x < STAGE.w + 20) {
        const ahead = (e.x - g.x) * g.dir;
        if (ahead > -70) rate = near < 520 ? 2.6 : 1.5; else if (loud && near < 460) rate = 1.6; else if (near < 130) rate = 1.2;
      } else if (g.state === 'warm') {
        if (loud && near < 640) rate = 1.7; else if (near < 135) rate = 0.8;
      } else if (g.state === 'doze') {
        if (loud && near < 760) rate = 1.1; else if (near < 100) rate = 0.45;
      }
    }
    g.seen = Math.max(0, Math.min(1, g.seen + (rate ? rate : -0.7) * dt));
    setTension(g.state === 'walk' && g.x < STAGE.w + 200 ? 1 : 0);
    if (g.seen >= 1) this.caught();
  }

  caught() {
    const e = this.elf, g = this.grump;
    g.seen = 0;
    this.hearts--;
    this.chain = 0;
    e.busy = e.goal = null;
    e.joy = 0;
    e.stun = 1.5;
    e.safe = 4;
    this.act('elf_shock');
    sfx.caught();
    sfx.jingle(10, 0.07);
    g.dir = e.x > g.x ? -1 : 1; // the angry pose looks to the left
    const back = { state: g.state === 'doze' ? 'walk' : g.state, stop: g.stop, left: g.left };
    this.play({ anim: 'grump_angry', time: 2.2, start: () => { sfx.grumble(10); this.say(['An ELF! In MY house!', 'Out! Out! OUT!', 'I see those bells!'][this.hearts] || 'Out!', 2.2); }, after: () => {
      if (this.hearts <= 0) return;
      if (back.state === 'walk') g.stop = (back.stop + ROUND.length - (g.x === ROUND[back.stop].go ? 0 : 1)) % ROUND.length;
    } });
    this.ui.sync(this);
    if (this.hearts <= 0) this.finish(false);
  }

  finish(won) {
    this.over = won ? 'won' : 'lost';
    this.elf.hide = null;
    if (won) {
      sfx.win();
      this.elf.x = Math.max(LEFT + 60, Math.min(this.elf.x, this.grump.x - 260));
      this.act('elf_joy');
      this.grump.state = 'happy';
      this.grump.queue = null;
      this.grump.anim = 'grump_happy';
      this.score += this.hearts * 150 + Math.max(0, Math.round(300 - this.time));
    }
    setTimeout(() => this.ui.end(this), won ? 3600 : 2300);
  }

  // ---------------------------------------------------------------- little effects
  sparks(x, y, n, up = 150) {
    for (let i = 0; i < n; i++) {
      const a = Math.random() * 6.28, v = 30 + Math.random() * 120, life = 0.6 + Math.random() * 0.9;
      this.fx.push({ type: 'spark', x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - up * Math.random(), g: 160, life, max: life, n: i });
    }
  }

  puff(x, y, n) { for (let i = 0; i < n; i++) this.fx.push({ type: 'puff', x, y, vx: (Math.random() - 0.5) * 40, vy: -12 - Math.random() * 20, life: 0.5, max: 0.5 }); }
}
