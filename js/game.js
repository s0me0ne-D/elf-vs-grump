// Rules of the game: the elf, the grump and his round, pranks, hiding and being caught.
import { ROOM, ROOMS, SPOTS, ITEMS, EXTRAS, PRANKS, HIDES, STAIRS, ROUND, WALK, START, STAR_TIME, roomAt } from './house.js';
import { TURN } from './stairs.js';
import { sfx, setTension } from './audio.js';

const ELF_WALK = 185, ELF_RUN = 340, GRUMP_WALK = 104;
const CLIMB = { walk: 2, run: 1.4, grump: 3.6 }; // seconds on the stairs
const OWL = { stir: 0.55, wake: 1.25, awake: 18 }; // seconds of running that bother the owl, and how long it stays awake
const KINDS = Object.keys(ITEMS);

// What he notices at a stop: `loud` running within `far` pixels, and anyone at all within `near`.
const SENSES = {
  doze: { far: 760, loud: 1.1, near: 100, close: 0.45 },
  nap: { far: 760, loud: 1.1, near: 100, close: 0.45 },
  warm: { far: 640, loud: 1.7, near: 135, close: 0.62 },
  stir: { far: 430, loud: 1.3, near: 120, close: 0.62 },
  sip: { far: 760, loud: 1.7, near: 350, close: 1.1 },
};
const asleep = (state) => state === 'doze' || state === 'nap';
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
    this.light = Object.fromEntries(ROOMS.map((r) => [r.id, r.pranks.length ? r.pranks.map(() => 0) : [0]])); // each room lights up part by part
    this.magic = {};
    this.changed = {};
    this.dirty = {}; // rooms whose picture has to be put together again
    this.over = null;
    this.stash = Object.fromEntries(shuffle(SPOTS).map((s, i) => [s.id, KINDS[i] || EXTRAS[(i - KINDS.length) % EXTRAS.length].id]));
    this.elf = { x: START.elf, floor: 0, dir: 1, anim: 'elf_idle', t: 0, goal: null, run: false, hide: null, hop: 0, safe: 0, busy: null };
    const stop = ROUND[START.stop];
    this.grump = { x: stop.go, floor: stop.floor, dir: 1, anim: 'grump_' + stop.does, t: 0, stop: START.stop, state: stop.does, left: START.wait, seen: 0, say: null };
    this.owl = { noise: 0, awake: 0 };
    this.fx = [];
  }

  room(who) { return roomAt(who.x, who.floor); }
  together() { return this.room(this.elf) === this.room(this.grump); }
  // How far a place on a floor can be walked to, and where its floorboards are.
  reach(x, floor = this.elf.floor) { const [a, b] = WALK[floor]; return Math.max(a, Math.min(b, x)); }
  ground(who) { return this.room(who).y + ROOM.floor; }
  // Where the grump is heading: his next stop, or the owl that called him.
  aim() { return this.grump.errand || ROUND[this.grump.stop]; }

  // ---------------------------------------------------------------- player input
  order(target, run) {
    const e = this.elf;
    if (this.over || e.stun > 0) return;
    e.busy = null;
    e.run = run;
    if (e.hide && target.kind === 'hide' && target.id === e.hide.id) return;
    if (e.hide) this.leaveHide();
    e.goal = this.route(target);
  }

  // The way to a place on the other floor leads over the stairs.
  route(target) {
    const e = this.elf, floor = e.stair ? e.stair.to : e.floor;
    if (target.kind === 'stairs' && target.floor === floor) return { kind: 'stairs', x: target.at, to: 1 - floor };
    const to = target.floor ?? floor, x = this.reach(target.at, to);
    return to === floor ? { ...target, x } : { kind: 'stairs', x: STAIRS[floor].at, to, then: { ...target, x } };
  }

  steer(dir, run) {
    const e = this.elf;
    if (this.over || e.stun > 0) return;
    if (dir && e.hide) this.leaveHide();
    if (dir) { e.goal = { kind: 'steer', x: this.reach(dir * Infinity, e.stair ? e.stair.to : e.floor) }; e.run = run; e.busy = null; } else if (e.goal?.kind === 'steer') e.goal = null;
  }

  // What the action key would do from here.
  nearest() {
    const all = this.targets().filter((t) => t.floor === this.elf.floor && Math.abs(t.at - this.elf.x) < 95);
    return all.sort((a, b) => Math.abs(a.at - this.elf.x) - Math.abs(b.at - this.elf.x))[0];
  }

  targets() {
    return [
      ...PRANKS.filter((p) => this.pranks[p.id] === 'idle').map((p) => ({ ...p, kind: 'prank' })),
      ...SPOTS.filter((s) => !this.found[s.id]).map((s) => ({ ...s, kind: 'search' })),
      ...HIDES.map((h) => ({ ...h, kind: 'hide' })),
      ...STAIRS.map((s) => ({ ...s, kind: 'stairs' })),
    ];
  }

  // What the hint button says: the next useful step in plain words, and the place it is about.
  advice() {
    const here = this.room(this.elf), all = this.targets(), close = (a, b) => (b.room === here.id) - (a.room === here.id) || Math.abs(a.at - this.elf.x) - Math.abs(b.at - this.elf.x);
    const where = (t) => (t.room === here.id ? '' : ` in ${ROOMS.find((r) => r.id === t.room).title}`);
    const ready = all.filter((t) => t.kind === 'prank' && this.items.includes(t.item)).sort(close)[0], look = all.filter((t) => t.kind === 'search').sort(close)[0];
    if (ready) return { target: ready, text: `You have: ${ITEMS[ready.item].name}. Click ${ready.name}${where(ready)} to use it there.` };
    if (look && this.litCount + Object.values(this.pranks).filter((p) => p === 'set').length < PRANKS.length) return { target: look, text: `You need things for your pranks. Click ${look.name}${where(look)} to search it.` };
    return { target: null, text: 'All pranks are set. Hide, and let him find your surprises.' };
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
    if (!this.over) { this.watch(dt); this.listen(dt); }
    for (const r of ROOMS) {
      const light = this.light[r.id], done = r.pranks.filter((p) => this.pranks[p.id] === 'done').length;
      light.forEach((v, i) => {
        const goal = r.pranks.length ? (done > i ? 1 : 0) : this.litCount / PRANKS.length;
        if (v < goal) { light[i] = Math.min(goal, v + dt * 0.9); this.dirty[r.id] = true; }
      });
    }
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
      if (e.stun <= 0 && !this.over) { e.safe = 5; const h = this.refuge(); if (h) this.order({ ...h, kind: 'hide' }, true); }
      return;
    }
    if (this.over) return;
    if (e.stair) { this.climb(e, dt, e.run ? CLIMB.run : CLIMB.walk, 'elf'); return; }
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
        if (e.steps > (e.run ? 62 : 42)) { e.steps = 0; sfx.step(e.run); if (e.run) this.puff(e.x - e.dir * 20, this.ground(e) - 6, 2); }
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

  // One step on the stairs. `u` is the height (see stairs.js), `to` the floor at the end. True when the climb is over.
  climb(who, dt, time, name) {
    const s = who.stair, before = Math.floor(s.u * 7);
    s.u = Math.max(0, Math.min(1, s.u + ((s.to ? 1 : -1) * dt) / time));
    who.floor = s.u > TURN ? 1 : 0;
    who.x = STAIRS[0].at;
    const anim = `${name}_${(s.u > TURN) === (s.to === 1) ? 'down' : 'up'}`; // in the hall he goes up with his back to us, on the landing he comes out facing us
    if (who.anim !== anim) { who.anim = anim; who.t = 0; }
    if (Math.floor(s.u * 7) !== before) name === 'elf' ? sfx.step(who.run) : sfx.thud();
    if (s.u !== s.to) return false;
    who.floor = s.to;
    who.stair = null;
    return true;
  }

  // The closest free hiding place that does not lead past the grump.
  refuge() {
    const e = this.elf, g = this.grump, free = HIDES.filter((h) => h.floor === e.floor && h.not !== g.state && this.aim().does !== h.not);
    const past = (h) => (Math.sign(h.at - e.x) === Math.sign(g.x - e.x) && Math.abs(h.at - e.x) > Math.abs(g.x - e.x) ? 1500 : 0);
    return free.sort((a, b) => Math.abs(a.at - e.x) + past(a) - Math.abs(b.at - e.x) - past(b))[0];
  }

  act(anim) { const e = this.elf; if (e.anim !== anim) { e.anim = anim; e.t = 0; } }

  arrive(g) {
    const e = this.elf;
    if (g.kind === 'stairs') {
      const m = this.grump;
      if (m.stair && m.stair.to !== g.to) return this.ui.toast('He is on the stairs!');
      e.stair = { u: 1 - g.to, to: g.to };
      e.goal = g.then || null;
      return;
    }
    if (g.kind === 'hide') {
      if (g.not && this.grump.state === g.not) return this.ui.toast('Too risky. He is sitting right there!');
      return this.tuck(g);
    }
    if (g.kind === 'search') {
      e.dir = g.x < e.x - 5 ? -1 : 1;
      sfx.rustle();
      e.busy = { left: 1.5, total: 1.5, then: () => this.find(g) };
    }
    if (g.kind === 'prank') {
      if (!this.items.includes(g.item)) return this.ui.toast(g.need);
      if (g.not && this.grump.state === g.not) return this.ui.toast('Not while he is sitting on it!');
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
    if (h.sound) sfx[h.sound]();
  }

  find(s) {
    this.found[s.id] = true;
    const what = this.stash[s.id];
    if (ITEMS[what]) {
      this.items.push(what);
      this.ui.toast(ITEMS[what].found);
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
    if (p.shows) { this.changed[p.id] = true; this.dirty[p.room] = true; }
    this.elf.joy = 0.75;
    sfx.set();
    this.sparks(p.x, p.y, 16);
    this.ui.toast(p.set);
    this.ui.sync(this);
  }

  // ---------------------------------------------------------------- the grump
  moveGrump(dt) {
    const g = this.grump, stop = this.aim();
    g.t += dt;
    const show = (a) => { if (g.anim !== a) { g.anim = a; g.t = 0; } };
    if (g.state === 'happy' && this.over) return;
    if (g.stair) { this.climb(g, dt, CLIMB.grump, 'grump'); return; }
    if (g.state === 'walk') {
      const other = stop.floor !== g.floor, d = (other ? STAIRS[g.floor].at : stop.go) - g.x, v = GRUMP_WALK * dt;
      show('grump_walk');
      if (other && Math.abs(d) <= v) {
        const e = this.elf;
        if (e.stair && e.stair.to !== stop.floor) { g.t -= dt; return; } // the elf is on the stairs, coming towards him
        g.stair = { u: g.floor, to: stop.floor };
        if (e.floor === stop.floor) { sfx.grumble(3); this.ui.toast(stop.floor ? 'Footsteps on the stairs! He is coming up.' : 'Footsteps on the stairs! He is coming down.'); }
        return;
      }
      if (Math.abs(d) > v) {
        const from = this.room(g);
        g.dir = Math.sign(d);
        g.x += g.dir * v;
        g.steps = (g.steps || 0) + v;
        if (g.steps > 44) { g.steps = 0; if (Math.abs(g.x - this.elf.x) < 1500 && g.floor === this.elf.floor) sfx.thud(); }
        this.announce(from, stop);
        return;
      }
      g.x = stop.go;
      g.left = stop.time;
      g.state = stop.does;
      if (g.stop === 0 && !g.errand) this.chain = 0;
      if (stop.prank && this.pranks[stop.prank] === 'set') this.trigger(PRANKS.find((p) => p.id === stop.prank));
      return;
    }
    g.left -= dt;
    if (asleep(g.state)) {
      show('grump_' + g.state);
      g.snore = (g.snore || 0) - dt;
      if (g.snore <= 0) {
        const r = this.room(g), [x, y] = r.fixed[g.state].z;
        g.snore = 2.4;
        if (this.together()) sfx.snore();
        this.fx.push({ type: 'z', x: r.x + x, y: r.y + y, vx: 12, vy: -34, life: 2.2, max: 2.2 });
      }
    } else if (g.queue) show(g.queue[0].anim); else show('grump_' + g.state);
    if (g.left > 0 || this.over) return;
    if (g.queue) {
      const last = g.queue.shift();
      if (last.after) last.after();
      if (this.over) return;
      if (g.queue.length) { const q = g.queue[0]; g.left = q.time; if (q.start) q.start(); show(q.anim); return; }
      g.queue = null;
    } else if (g.errand) { // nobody here: back to the round
      g.errand = null;
      g.state = 'walk';
      return;
    }
    g.state = 'walk';
    g.stop = (g.stop + 1) % ROUND.length;
  }

  // Tells the player when the grump is about to walk in, and when he has gone to another room.
  announce(from, stop) {
    const g = this.grump, mine = this.room(this.elf), soon = roomAt(g.x + g.dir * GRUMP_WALK * 2.4, g.floor);
    if (soon === mine && from !== mine && stop.room === mine.id) {
      if (g.warned !== g.stop) { g.warned = g.stop; sfx.grumble(3); this.ui.toast('Footsteps! He is coming in.'); }
    } else if (from === mine && this.room(g) !== mine && stop.room !== mine.id) this.ui.toast(`He is off to ${ROOMS.find((r) => r.id === stop.room).title}.`);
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
        this.react(p);
      } },
      { anim: 'grump_angry', time: 1.9, start: () => sfx.grumble(9) },
      { anim: 'grump_happy', time: 2.3, start: () => {
        this.pranks[p.id] = 'done';
        this.score += points;
        this.say(p.melt, 2.4);
        sfx.lights();
        this.fx.push({ type: 'text', text: `+${points}${this.chain > 1 ? `  chain x${this.chain}` : ''}`, x: g.x, y: this.ground(g) - 461, vx: 0, vy: -40, life: 1.8, max: 1.8 });
        this.ui.sync(this);
      }, after: () => { if (this.litCount === PRANKS.length) this.finish(true); } },
    );
  }

  // Sounds and sparkle of a prank that has just worked.
  react(p) {
    const notes = (x, y, n) => { for (let i = 0; i < n; i++) this.fx.push({ type: 'note', x: x + (Math.random() - 0.5) * 200, y, vx: (Math.random() - 0.5) * 120, vy: -130 - Math.random() * 120, g: 60, life: 1.7, max: 1.7, n: i }); };
    if (p.effect === 'jingle') { sfx.jingle(16, 0.09); notes(this.grump.x, this.ground(this.grump) - 221, 9); }
    if (p.effect === 'magic') {
      const r = ROOMS.find((k) => k.id === p.room), [x, y] = r.fire.sparks;
      this.magic[p.room] = true;
      sfx.sparkle();
      this.sparks(r.x + x, r.y + y, 40, 260);
    }
    if (p.effect === 'whistle') { sfx.whistle(); notes(p.x - 60, p.y, 9); }
    if (p.effect === 'cuckoo') { sfx.cuckoo(); this.sparks(p.x, p.y - 30, 18); }
    if (p.effect === 'strum') { sfx.strum(); notes(p.x, p.y, 9); }
    if (p.effect === 'ring') { sfx.ring(); this.sparks(p.x, p.y - 30, 18); }
    if (p.effect === 'squeak') { sfx.squeak(); this.sparks(p.x, p.y, 18); }
    if (p.effect === 'giggle') { sfx.giggle(); this.sparks(p.x, p.y, 18); }
    if (p.effect === 'sparkle') { sfx.sparkle(); this.sparks(p.x, p.y, 18); }
  }

  // ---------------------------------------------------------------- does the owl notice?
  listen(dt) {
    const e = this.elf, g = this.grump, o = this.owl, r = ROOMS.find((k) => k.owl), near = this.room(e) === r && !e.stair;
    if (o.awake > 0) {
      o.awake -= dt;
      if (o.awake <= 0) { this.changed.owl = false; this.dirty[r.id] = true; }
      return;
    }
    o.noise = Math.max(0, o.noise + (near && e.run && e.moving && e.safe <= 0 ? dt : -dt * 0.4));
    if (o.noise < 0.1) o.warned = false;
    if (o.noise > OWL.stir && !o.warned) { o.warned = true; sfx.rustle(); this.ui.toast('The owl ruffles its feathers. Tiptoe!'); }
    if (o.noise < OWL.wake) return;
    Object.assign(o, { noise: 0, awake: OWL.awake, warned: false });
    this.changed.owl = this.dirty[r.id] = true;
    sfx.hoot();
    for (let i = 0; i < 4; i++) this.fx.push({ type: 'note', x: r.x + r.owl.x, y: r.y + r.owl.y, vx: 60 + i * 50, vy: -90 - i * 25, g: 40, life: 1.5, max: 1.5, n: i });
    if (this.room(g) === r) return this.ui.toast('Hoo-HOO! The owl is awake.');
    this.ui.toast('Hoo-HOO! The owl calls the grump. Hide!');
    g.errand = { go: r.x + r.owl.check, floor: r.floor, room: r.id, does: 'sip', time: 5, icon: 'owl' };
    if (g.state !== 'react') g.state = 'walk';
  }

  // ---------------------------------------------------------------- does he notice?
  watch(dt) {
    const e = this.elf, g = this.grump, near = Math.abs(e.x - g.x), loud = e.run && e.moving, here = this.together() && !e.stair && !g.stair;
    let rate = 0;
    if (here && !e.hide && e.safe <= 0 && !(e.stun > 0)) {
      const sense = SENSES[g.state];
      if (g.state === 'walk') {
        const ahead = (e.x - g.x) * g.dir;
        if (ahead > -70) rate = near < 520 ? 2.6 : 1.5; else if (loud && near < 460) rate = 1.6; else if (near < 130) rate = 1.2;
      } else if (sense) rate = loud && near < sense.far ? sense.loud : near < sense.near ? sense.close : 0;
    }
    g.seen = Math.max(0, Math.min(1, g.seen + (rate ? rate : -0.7) * dt));
    setTension(here && g.state === 'walk' ? 1 : 0);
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
    const back = { state: asleep(g.state) || g.errand ? 'walk' : g.state, stop: g.stop };
    g.errand = null;
    this.play({ anim: 'grump_angry', time: 2.2, start: () => { sfx.grumble(10); this.say(['An ELF! In MY house!', 'Out! Out! OUT!', 'I see those bells!'][this.hearts] || 'Out!', 2.2); }, after: () => {
      if (this.hearts <= 0) return;
      if (back.state === 'walk') g.stop = (back.stop + ROUND.length - (g.x === ROUND[back.stop].go ? 0 : 1)) % ROUND.length;
    } });
    this.ui.sync(this);
    if (this.hearts <= 0) this.finish(false);
  }

  finish(won) {
    this.over = won ? 'won' : 'lost';
    this.elf.hide = this.elf.stair = null;
    if (won) {
      sfx.win();
      this.elf.floor = this.grump.floor;
      this.elf.x = this.reach(this.grump.x + (this.grump.x > ROOM.w / 2 + this.room(this.grump).x ? -290 : 290)); // the elf comes to hug him
      this.elf.dir = Math.sign(this.grump.x - this.elf.x);
      this.act('elf_joy');
      this.grump.state = 'happy';
      this.grump.queue = null;
      this.grump.anim = 'grump_happy';
      this.score += this.hearts * 150 + Math.max(0, Math.round(2 * (STAR_TIME - this.time)));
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
