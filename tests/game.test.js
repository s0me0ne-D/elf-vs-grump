// The rules without a browser: a careful bot must be able to win, a careless one must lose.
import test from 'node:test';
import assert from 'node:assert/strict';
import { Game } from '../js/game.js';
import { HIDES, PRANKS, ROUND, SPOTS } from '../js/level.js';

const DT = 1 / 30;
const quiet = () => ({ toast() {}, sync() {}, end(g) { this.ended = g.over; } });
const make = () => new Game(quiet());
const run = (g, seconds, each = () => {}) => { for (let t = 0; t < seconds && !g.over; t += DT) { each(g); g.update(DT); } };
const tree = { ...HIDES[0], kind: 'hide' };

// Works while the grump is in the kitchen, otherwise sits behind the tree.
function careful(g) {
  const e = g.elf, away = g.grump.state === 'away' && g.grump.left > 3.2;
  if (e.stun > 0 || e.busy || e.joy > 0) return;
  if (!away) { if (!e.hide && e.goal?.kind !== 'hide') g.order(tree, true); return; }
  if (e.goal && e.goal.kind !== 'hide') return;
  const all = g.targets(), ready = all.find((t) => t.kind === 'prank' && g.items.includes(t.item));
  const next = ready || all.filter((t) => t.kind === 'search').sort((a, b) => Math.abs(a.at - e.x) - Math.abs(b.at - e.x))[0];
  if (next) g.order(next, true); else if (!e.hide) g.order(tree, true);
}

test('a careful elf wins every time, without losing a heart', () => {
  const times = [];
  for (let i = 0; i < 40; i++) {
    const g = make();
    run(g, 900, careful);
    assert.equal(g.over, 'won');
    assert.equal(g.hearts, 3);
    assert.equal(g.litCount, PRANKS.length);
    times.push(g.time);
  }
  times.sort((a, b) => a - b);
  console.log(`time to win: fastest ${times[0].toFixed(0)} s, median ${times[20].toFixed(0)} s, slowest ${times.at(-1).toFixed(0)} s`);
});

test('standing in the open gets the elf caught three times and ends the game', () => {
  const g = make();
  run(g, 900, (s) => { if (s.elf.hide) s.order({ kind: 'walk', at: 800 }, false); });
  assert.equal(g.over, 'lost');
  assert.equal(g.hearts, 0);
});

test('a hidden elf is never noticed', () => {
  const g = make();
  g.order(tree, true);
  run(g, 240);
  assert.equal(g.hearts, 3);
  assert.equal(g.over, null);
});

test('tiptoeing past the sleeping grump works, running wakes him', () => {
  for (const [loud, hearts] of [[false, 3], [true, 2]]) {
    const g = make();
    g.order(tree, true);
    run(g, 60, (s) => { if (s.grump.state === 'doze' && !s.began) { s.began = true; s.order({ kind: 'walk', at: 1000 }, loud); } if (s.began && s.grump.state === 'doze' && s.elf.x > 900) s.order({ kind: 'walk', at: 500 }, loud); if (s.began && s.grump.left < 4 && s.grump.state === 'doze' && !s.elf.hide) s.order(tree, loud); });
    assert.equal(g.hearts, hearts, loud ? 'running' : 'tiptoeing');
  }
});

test('all four items are always in the room and the grump visits every prank', () => {
  for (let i = 0; i < 50; i++) assert.deepEqual(Object.values(make().stash).sort(), ['bells', 'coal', 'cookie', 'dust', 'hat', 'paint']);
  assert.equal(SPOTS.length, 6);
  assert.deepEqual(ROUND.filter((r) => r.prank).map((r) => r.prank).sort(), PRANKS.map((p) => p.id).sort());
});

test('after catching the elf the grump carries on with his round', () => {
  const g = make();
  let caught = false;
  const stops = new Set();
  run(g, 200, (s) => { if (s.hearts < 3) { caught = true; stops.add(s.grump.state); if (!s.elf.hide && !(s.elf.stun > 0)) s.order(tree, true); } });
  assert.ok(caught);
  for (const s of ['doze', 'warm', 'away', 'walk']) assert.ok(stops.has(s), s);
});

test('the picture keeps moving after the last heart and after the win', () => {
  for (const play of [careful, (s) => { if (s.elf.hide) s.order({ kind: 'walk', at: 800 }, false); }]) {
    const g = make();
    run(g, 900, play);
    assert.ok(g.over);
    for (let t = 0; t < 6; t += DT) g.update(DT);
    assert.match(g.grump.anim, g.over === 'won' ? /happy/ : /angry/);
  }
});
