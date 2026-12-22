// The rules without a browser: a careful bot must be able to win, a careless one must lose.
import test from 'node:test';
import assert from 'node:assert/strict';
import { Game } from '../js/game.js';
import { HIDES, ITEMS, PRANKS, ROOMS, ROUND, SPOTS, STAR_TIME, WALK, roomAt } from '../js/house.js';

const DT = 1 / 30, GRUMP = 104, RUN = 340, WALKING = 185;
const quiet = () => ({ toast() {}, sync() {}, end() {} });
const make = () => new Game(quiet());
const run = (g, seconds, each = () => {}) => { for (let t = 0; t < seconds && !g.over; t += DT) { each(g); g.update(DT); } };
const hide = (id) => ({ ...HIDES.find((h) => h.id === id), kind: 'hide' });
const tree = hide('tree');

// Seconds until the grump walks into a room, from his known round.
function eta(g, room) {
  const m = g.grump;
  if (roomAt(m.x, m.floor) === room) return 0;
  let t = m.state === 'walk' ? 0 : m.left, x = m.x, i = m.state === 'walk' ? m.stop : (m.stop + 1) % ROUND.length;
  for (let n = 0; n < ROUND.length; n++, i = (i + 1) % ROUND.length) {
    const to = ROUND[i].go, door = x < room.x ? room.x : room.x + room.w;
    if ((x - door) * (to - door) <= 0) return t + Math.abs(door - x) / GRUMP;
    t += Math.abs(to - x) / GRUMP + ROUND[i].time;
    x = to;
  }
  return t;
}

// Works in the room without the grump, hides when he comes, and slips out behind his back.
function careful(g) {
  const e = g.elf, m = g.grump, here = g.room(e), left = eta(g, here);
  if (e.stun > 0 || e.busy || e.joy > 0) return;
  if (g.leaving && e.goal && here.id === g.leaving) return;
  g.leaving = null;
  const all = g.targets(), jobs = all.filter((t) => (t.kind === 'prank' && g.items.includes(t.item)) || t.kind === 'search');
  const near = (a, b) => Math.abs(a.at - e.x) - Math.abs(b.at - e.x), long = (t) => Math.abs(t.at - e.x) / RUN + 2.6;
  if (left < 2.5) {
    if (left > 0 || !e.hide) {
      const safe = HIDES.filter((h) => h.room === here.id && h.not !== ROUND[m.stop].does).sort(near)[0];
      if (safe && !e.hide && e.goal?.kind !== 'hide') g.order({ ...safe, kind: 'hide' }, true);
      if (!safe && !e.goal) g.order({ kind: 'walk', at: m.x < e.x ? e.x + 600 : e.x - 600 }, true);
      return;
    }
    // He is in here and has not seen the elf: leave on tiptoe while he naps, or when he has gone past.
    const out = here.id === 'living' ? 1700 : 2050, back = ['doze', 'warm', 'stir'].includes(m.state);
    const clear = Math.sign(out - e.x) !== Math.sign(m.x - e.x) && Math.abs(m.x - e.x) > 420;
    if (jobs.some((j) => j.room !== here.id) && m.left > (Math.abs(out - e.x) - 300) / WALKING && back && (clear || m.state === 'doze' || m.left > 6)) {
      g.order({ kind: 'walk', at: out }, false);
      g.leaving = here.id;
    }
    return;
  }
  if (e.goal) return;
  const mine = jobs.filter((t) => t.room === here.id && long(t) + 2.5 < left).sort((a, b) => (b.kind === 'prank') - (a.kind === 'prank') || near(a, b))[0];
  if (mine) return g.order(mine, true);
  const other = jobs.filter((t) => t.room !== here.id && eta(g, ROOMS.find((r) => r.id === t.room)) > long(t) + 4 && left > 0).sort(near)[0];
  if (other) return g.order(other, true);
  if (!e.hide) { const h = HIDES.filter((q) => q.room === here.id && !q.not).sort(near)[0]; if (h) g.order({ ...h, kind: 'hide' }, true); else g.order({ kind: 'walk', at: m.x < e.x ? 2400 : 1500 }, true); }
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
    Object.assign(g.elf, { x: h.at });
    g.order({ ...h, kind: 'hide' }, false);
    run(g, 260);
    assert.equal(g.hearts, 3, h.id);
  }
});

test('the grump sees nobody through a wall', () => {
  const g = make();
  g.elf.x = ROOMS[0].x + 1400;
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
  run(g, 260, (s) => { if (s.hearts < 3) { caught = true; stops.add(s.grump.state).add(s.room(s.grump).id); if (!s.elf.hide && !(s.elf.stun > 0)) s.order(tree, true); } });
  assert.ok(caught);
  for (const s of ['doze', 'warm', 'stir', 'sip', 'walk', 'living', 'hall', 'kitchen']) assert.ok(stops.has(s), s);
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
