// The rules without a browser: a careful bot must be able to win, a careless one must lose.
import test from 'node:test';
import assert from 'node:assert/strict';
import { Game } from '../js/game.js';
import { HIDES, ITEMS, PRANKS, ROOMS, ROUND, SPOTS, STAIRS, STAR_TIME, WALK, roomAt } from '../js/house.js';

const DT = 1 / 30, GRUMP = 104, RUN = 340, WALKING = 185;
const quiet = () => ({ toast() {}, sync() {}, end() {} });
const make = () => new Game(quiet());
const run = (g, seconds, each = () => {}) => { for (let t = 0; t < seconds && !g.over; t += DT) { each(g); g.update(DT); } };
const hide = (id) => ({ ...HIDES.find((h) => h.id === id), kind: 'hide' });
const tree = hide('tree');

// The grump's way from one place to another: [floor, from, to] walks and the stairs between them.
const way = (x, floor, to) => (floor === to.floor ? [[floor, x, to.go]] : [[floor, x, STAIRS[floor].at], null, [to.floor, STAIRS[to.floor].at, to.go]]);

// Seconds until the grump walks into a room, from his known round.
function eta(g, room) {
  const m = g.grump;
  if (g.room(m) === room && !(m.stair && m.stair.to !== room.floor)) return 0;
  let { x, floor } = m, t = 0, i = m.stop;
  const visit = [];
  if (m.errand) visit.push(m.errand);
  if (m.stair) { floor = m.stair.to; t = Math.abs(m.stair.to - m.stair.u) * 3.6; if (g.room({ x, floor }) === room) return t; }
  if (m.state !== 'walk') { t += m.left + (m.queue || []).slice(1).reduce((a, q) => a + q.time, 0); if (!m.errand) i++; }
  for (let n = 0; n < ROUND.length; n++, i++) visit.push(ROUND[i % ROUND.length]);
  for (const to of visit) {
    for (const leg of way(x, floor, to)) {
      if (!leg) { t += 3.6; if (Math.abs(STAIRS[to.floor].at - room.x - room.w / 2) < room.w / 2 && room.floor === to.floor) return t; continue; }
      const [f, a, b] = leg, door = a < room.x ? room.x : room.x + room.w;
      if (f === room.floor && (a - door) * (b - door) <= 0) return t + Math.abs(door - a) / GRUMP;
      t += Math.abs(b - a) / GRUMP;
    }
    t += to.time;
    x = to.go;
    floor = to.floor;
  }
  return t;
}

// Works in the room without the grump, hides when he comes, and slips out behind his back. On tiptoe where the owl sleeps.
function careful(g) {
  const e = g.elf, m = g.grump, here = g.room(e), left = eta(g, here);
  if (e.stun > 0 || e.busy || e.joy > 0 || e.stair) return;
  if (g.leaving && e.goal && here.id === g.leaving) return;
  g.leaving = null;
  const room = (t) => ROOMS.find((r) => r.id === t.room), quietly = (t) => here.owl || room(t)?.owl;
  const go = (t, fast = true) => g.order(t, fast && !here.owl);
  const far = (t) => (t.floor === e.floor ? Math.abs(t.at - e.x) : Math.abs(STAIRS[0].at - e.x) + Math.abs(STAIRS[0].at - t.at) + 500);
  const all = g.targets(), jobs = all.filter((t) => (t.kind === 'prank' && g.items.includes(t.item)) || t.kind === 'search');
  const near = (a, b) => far(a) - far(b), long = (t) => far(t) / (quietly(t) ? WALKING : RUN) + 2.6;
  if (here.owl && e.run && e.goal) e.run = false;
  if (left < (here.owl ? 4.5 : 2.5)) {
    if (left > 0 || !e.hide) {
      const safe = HIDES.filter((h) => h.room === here.id && h.not !== g.aim().does).sort(near)[0];
      if (safe && !e.hide && e.goal?.kind !== 'hide') go({ ...safe, kind: 'hide' });
      if (!safe && !e.goal) go(m.stair || m.floor !== e.floor ? { kind: 'walk', at: 1300, floor: e.floor } : { kind: 'stairs', floor: e.floor, at: STAIRS[0].at });
      return;
    }
    // He is in here and has not seen the elf: leave on tiptoe while he naps, or when he has gone past.
    const out = { living: 1700, kitchen: 2050, bedroom: 1700 }[here.id], back = ['doze', 'nap', 'warm', 'stir'].includes(m.state);
    const clear = Math.sign(out - e.x) !== Math.sign(m.x - e.x) && Math.abs(m.x - e.x) > 420;
    if (jobs.some((j) => j.room !== here.id) && m.left > (Math.abs(out - e.x) - 300) / WALKING && back && (clear || m.state === 'doze' || m.state === 'nap' || m.left > 6)) {
      g.order({ kind: 'walk', at: out, floor: e.floor }, false);
      g.leaving = here.id;
    }
    return;
  }
  if (e.goal) return;
  const mine = jobs.filter((t) => t.room === here.id && long(t) + 2.5 < left).sort((a, b) => (b.kind === 'prank') - (a.kind === 'prank') || near(a, b))[0];
  if (mine) return go(mine);
  const other = jobs.filter((t) => t.room !== here.id && eta(g, room(t)) > long(t) + 4 && left > 0).sort(near)[0];
  if (other) return go(other);
  if (e.hide) return;
  const h = HIDES.filter((q) => q.room === here.id && !q.not).sort(near)[0];
  if (h) go({ ...h, kind: 'hide' }); else go({ kind: 'walk', at: m.floor === 1 || m.x > e.x ? 1300 : 2500, floor: 0 });
}

test('a careful elf wins nearly every time', () => {
  const times = [], hearts = [];
  for (let i = 0; i < 60; i++) {
    const g = make();
    run(g, 1500, careful);
    assert.ok(g.over, `still playing after 25 minutes, ${g.litCount} pranks done`);
    if (g.over === 'won') { times.push(g.time); hearts.push(g.hearts); assert.equal(g.litCount, PRANKS.length); }
  }
  times.sort((a, b) => a - b);
  console.log(`won ${times.length} of 60, ${hearts.filter((h) => h === 3).length} unseen; fastest ${times[0].toFixed(0)} s, median ${times[times.length >> 1].toFixed(0)} s, slowest ${times.at(-1).toFixed(0)} s, star at ${STAR_TIME} s`);
  assert.ok(times.length >= 57);
});

test('standing in the open gets the elf caught three times and ends the game', () => {
  const g = make();
  run(g, 900, (s) => { if (s.elf.hide) s.order({ kind: 'walk', at: 800 }, false); });
  assert.equal(g.over, 'lost');
  assert.equal(g.hearts, 0);
});

test('a hidden elf is never noticed, in any hiding place', () => {
  for (const h of HIDES) {
    const g = make();
    Object.assign(g.elf, { x: h.at, floor: h.floor });
    g.order({ ...h, kind: 'hide' }, false);
    run(g, 420);
    assert.equal(g.hearts, 3, h.id);
  }
});

test('the grump sees nobody through a wall', () => {
  const g = make();
  g.elf.x = 1400;
  run(g, 14 + 25, (s) => s.order({ kind: 'walk', at: s.elf.x > 1000 ? 300 : 1400 }, true));
  assert.equal(g.room(g.grump).id, 'kitchen');
  assert.equal(g.grump.seen, 0);
});

test('tiptoeing past the sleeping grump works, running wakes him', () => {
  for (const [loud, hearts] of [[false, 3], [true, 2]]) {
    const g = make();
    g.order(tree, true);
    run(g, 200, (s) => { if (s.grump.state === 'doze' && !s.began) { s.began = true; s.order({ kind: 'walk', at: 1750 }, loud); } if (s.began && s.elf.x > 1700) s.over = 'out'; });
    assert.equal(g.hearts, hearts, loud ? 'running' : 'tiptoeing');
  }
});

test('the owl sleeps through tiptoeing, but running makes it call the grump', () => {
  for (const loud of [false, true]) {
    const g = make();
    Object.assign(g.elf, { x: 1300, floor: 1 });
    let came = 99;
    run(g, 45, (s) => { if (!s.elf.goal && !s.elf.hide) s.order(s.elf.x > 1000 && s.owl.awake <= 0 ? { kind: 'walk', at: 700 } : hide('screen'), loud); if (s.room(s.grump).id === 'bedroom') came = Math.min(came, s.time); });
    assert.equal(!!g.changed.owl || came < 40, loud);
    assert.equal(came < 40, loud);
    assert.equal(g.hearts, 3);
    if (loud) { run(g, 30); assert.equal(g.grump.errand, null); assert.equal(g.changed.owl, false); }
  }
});

test('the stairs take the elf to the other floor and on to his goal, and never past the grump', () => {
  const g = make();
  g.order({ ...PRANKS.find((p) => p.id === 'mirror'), kind: 'prank' }, true);
  run(g, 20);
  assert.equal(g.elf.floor, 1);
  assert.equal(g.elf.x, 985);
  const h = make(), foot = STAIRS[0].at;
  Object.assign(h.elf, { x: foot, floor: 1 });
  Object.assign(h.grump, { x: foot + 30, state: 'walk', stop: ROUND.findIndex((r) => r.room === 'bedroom') });
  run(h, 1);
  assert.ok(h.grump.stair);
  h.order({ kind: 'walk', at: 300, floor: 0 }, false);
  run(h, 0.5);
  assert.equal(h.elf.floor, 1);
  assert.ok(!h.elf.stair);
});

test('every item is hidden somewhere and every prank has its item and its stop', () => {
  assert.equal(new Set([...SPOTS, ...PRANKS].map((s) => s.id)).size, SPOTS.length + PRANKS.length);
  for (let i = 0; i < 50; i++) assert.ok(Object.keys(ITEMS).every((k) => Object.values(make().stash).includes(k)));
  assert.deepEqual(PRANKS.map((p) => p.item).sort(), Object.keys(ITEMS).sort());
  assert.deepEqual(ROUND.map((r) => r.prank).sort(), PRANKS.map((p) => p.id).sort());
  for (const t of [...SPOTS, ...PRANKS, ...HIDES]) { assert.equal(roomAt(t.at, t.floor).id, t.room); assert.ok(t.at >= WALK[t.floor][0] && t.at <= WALK[t.floor][1]); }
});

test('after catching the elf the grump carries on with his round', () => {
  const g = make(), stops = new Set();
  let caught = false;
  run(g, 600, (s) => { if (s.hearts < 3) { caught = true; stops.add(s.grump.state).add(s.room(s.grump).id); if (!s.elf.hide && !(s.elf.stun > 0)) s.order(tree, true); } });
  assert.ok(caught);
  for (const s of ['doze', 'nap', 'warm', 'stir', 'sip', 'walk', 'living', 'hall', 'kitchen', 'bedroom', 'landing']) assert.ok(stops.has(s), s);
});

test('the picture keeps moving after the last heart and after the win', () => {
  for (const play of [careful, (s) => { if (s.elf.hide) s.order({ kind: 'walk', at: 800 }, false); }]) {
    const g = make();
    run(g, 1500, play);
    assert.ok(g.over);
    for (let t = 0; t < 6; t += DT) g.update(DT);
    assert.match(g.grump.anim, g.over === 'won' ? /happy/ : /angry/);
    assert.ok(g.over === 'lost' || Math.abs(g.elf.x - g.grump.x) < 400);
  }
});

test('a click on either end of the stairs, from either floor and at any moment, never leaves the elf stuck', () => {
  const ends = STAIRS.map((s) => ({ ...s, kind: 'stairs' }));
  for (const from of [0, 1]) for (const first of ends) for (const second of [null, ...ends]) for (const after of [0.3, 1, 2.5]) {
    const g = make();
    g.grump.left = Infinity;
    Object.assign(g.elf, { floor: from, x: 1700 });
    g.order(first, false);
    run(g, after);
    if (second) g.order(second, false);
    run(g, 12);
    assert.equal(g.elf.stair ?? null, null);
    if (!second) assert.equal(g.elf.floor, 1 - from);
  }
});

test('wherever a player clicks, the elf can always walk on', () => {
  const pick = (a) => a[Math.floor(Math.random() * a.length)];
  for (let n = 0; n < 60; n++) {
    const g = make();
    let next = 0, stairs = 0;
    run(g, 90, () => {
      const e = g.elf;
      stairs = e.stair ? stairs + DT : 0;
      assert.ok(stairs < 4 && Number.isFinite(e.x) && (e.floor === 0 || e.floor === 1), JSON.stringify(e));
      if (g.time < next) return;
      next = g.time + Math.random() * 2.5;
      const floor = pick([0, 1]), all = g.targets(), key = Math.random();
      if (key < 0.15) g.steer(pick([-1, 0, 1]), key < 0.05);
      else g.order(key < 0.4 ? pick(all.filter((t) => t.kind === 'stairs')) : key < 0.8 ? pick(all) : { kind: 'walk', floor, at: Math.random() * 3752 }, Math.random() < 0.3);
    });
    if (g.over) continue;
    g.hearts = 9; // being found on the way does not matter here
    g.steer(0);
    run(g, 3);
    const to = { kind: 'walk', floor: 1 - g.elf.floor, at: 900 };
    run(g, 60, () => { if (!g.elf.goal && !g.elf.stair) g.order(to, false); });
    run(g, 40, () => { if (g.elf.floor !== to.floor || Math.abs(g.elf.x - 900) > 1) { if (!g.elf.goal && !g.elf.stair) g.order(to, false); } });
    assert.ok(g.elf.floor === to.floor, JSON.stringify(g.elf));
  }
});
