// THE RULES. Maze, doors, items, puzzles, the pursuer, health and saving. Metres on a flat plane (x, y).
// Knows nothing about Three.js, the screen or input devices. Everything that goes out runs through connect().
import { ROOMS, ITEMS, DOCS, PORTRAITS, OATH } from './story.js';
let A, say, onState, onEvent, aimPoint, turn;
export function connect(hooks) { ({ A, say, onState, onEvent, aimPoint, turn } = hooks); }

export const TAU = Math.PI * 2, clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, hyp = Math.hypot, dist = (a, b) => hyp(a.x - b.x, a.y - b.y);
export const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a), pick = a => a[Math.floor(Math.random() * a.length)];
export const angDiff = (a, b) => { let d = (a - b) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
const seeded = s => () => (s = (s * 16807) % 2147483647) / 2147483647;

/* ============================================================
   1. THE MAP. A lattice of 11 x 11 cells: 2 m of floor, 1 m of wall. Rooms never move, corridors do.
   ============================================================ */
export const N = 11, C = .5, MW = 34, MH = 34, GW = MW / C, GH = MH / C, cell0 = i => 1 + 3 * i;
export const rectOf = r => [cell0(r.i), cell0(r.j), cell0(r.i) + 3 * r.w - 1, cell0(r.j) + 3 * r.h - 1];
export const DOORS = { // a = cell in the room, b = corridor cell in front of it
  hall:       { room: 'hall', a: [5, 9], b: [5, 8] },
  linen:      { room: 'linen', a: [8, 9], b: [8, 8], safe: true },
  infirmary:  { room: 'infirmary', a: [1, 9], b: [2, 9], safe: true },
  library:    { room: 'library', a: [2, 7], b: [3, 7] },
  kitchen:    { room: 'kitchen', a: [1, 2], b: [1, 3] },
  galleryW:   { room: 'gallery', a: [3, 4], b: [2, 4], arch: true },
  galleryE:   { room: 'gallery', a: [7, 4], b: [8, 4], arch: true },
  music:      { room: 'music', a: [8, 6], b: [7, 6] },
  cabin:      { room: 'cabin', a: [9, 1], b: [9, 2], lock: 'cabinkey' },
  foundation: { room: 'foundation', a: [5, 2], b: [5, 3], lock: 'medals' }
};
for (const [id, d] of Object.entries(DOORS)) { // opening of 1 m in the wall between both cells
  const [ax, ay] = d.a, [bx, by] = d.b, h = ay === by; d.id = id; d.horizontal = h;
  d.r = h ? [cell0(Math.max(ax, bx)) - 1, cell0(ay) + .5, cell0(Math.max(ax, bx)), cell0(ay) + 1.5] : [cell0(ax) + .5, cell0(Math.max(ay, by)) - 1, cell0(ax) + 1.5, cell0(Math.max(ay, by))];
  d.x = (d.r[0] + d.r[2]) / 2; d.y = (d.r[1] + d.r[3]) / 2;
}
export const FURN = [ // x, y, w, d, kind, tall (blocks light as well)
  [14, 30, 1, 1, 'zuil', 1], [19, 30, 1, 1, 'zuil', 1], [13, 28.5, .5, 1.5, 'bank', 0], [20.5, 29, .5, 1.5, 'bank', 0],
  [29, 30, 1, 1.5, 'haard', 1], [25, 31.5, 1, 1.5, 'linnen', 1], [28, 28.5, 1, 1, 'stoel', 0], [27, 32, 1, 1, 'lessenaar', 0],
  [1, 28, 1, 2, 'bed', 0], [1, 31, 1, 2, 'bed', 0], [2.5, 32, 1.5, 1, 'kast', 1], [4.5, 32, 1, 1, 'lessenaar', 0],
  [1, 19, 3.5, 1, 'boeken', 1], [5, 19, 4, 1, 'boeken', 1], [3, 21.5, 3.5, 1, 'boeken', 1], [1, 23.5, 1, 1.5, 'klok', 1], [5, 25.5, 2.5, 1.5, 'bureau', 0], [1.5, 26, 1, 1, 'stoel', 0],
  [2, 4, 5.5, 1, 'aanrecht', 0], [2, 6.5, 3, 1.5, 'tafel', 0], [8, 6.5, 1, 2, 'kast', 1], [1, 8, 1, 1, 'ton', 0],
  [28, 18.5, 2.5, 1.5, 'piano', 0], [26, 17, 1, 1, 'zuil', 1], [31.5, 17, 1, 1, 'zuil', 1], [26, 22, 1, 1, 'zuil', 1], [31.5, 22, 1, 1, 'zuil', 1], [29, 22.5, 1, 1, 'stoel', 0],
  [27, 2, 2.5, 1.5, 'bureau', 0], [32, 1, 1, 1, 'kluis', 0], [25, 1, 1.5, 1.5, 'krat', 1], [25, 4.5, 1, 1, 'ton', 0], [32, 4, 1, 2, 'kast', 1],
  [14, 3, 1, 1, 'steenzuil', 1], [19, 3, 1, 1, 'steenzuil', 1], [14, 6, 1, 1, 'steenzuil', 1], [19, 6, 1, 1, 'steenzuil', 1], [16.5, 2.5, 1, 1, 'lessenaar', 0]
];
export const solid = new Uint8Array(GW * GH), opaque = new Uint8Array(GW * GH), kind = new Int8Array(GW * GH); // kind: -1 wall, 0..8 room, 9 corridor, 10 door
const fillG = (g, x0, y0, x1, y1, v) => { for (let y = Math.round(y0 / C); y < Math.round(y1 / C); y++) for (let x = Math.round(x0 / C); x < Math.round(x1 / C); x++) g[y * GW + x] = v; };
export const at = (g, x, y) => { const i = Math.floor(x / C), j = Math.floor(y / C); return i < 0 || j < 0 || i >= GW || j >= GH ? 1 : g[j * GW + i]; };
export const blocked = (x, y, r) => at(solid, x - r, y - r) || at(solid, x + r, y - r) || at(solid, x - r, y + r) || at(solid, x + r, y + r);
export function los(ax, ay, bx, by, g = opaque) { const d = hyp(bx - ax, by - ay), n = Math.ceil(d / .1); for (let i = 1; i < n; i++) if (at(g, lerp(ax, bx, i / n), lerp(ay, by, i / n))) return false; return true; }

const roomIds = Object.keys(ROOMS), roomAt = new Int8Array(N * N).fill(-1);
roomIds.forEach((id, k) => { const r = ROOMS[id]; for (let j = r.j; j < r.j + r.h; j++) for (let i = r.i; i < r.i + r.w; i++) roomAt[j * N + i] = k; });
const free = (i, j) => i >= 0 && j >= 0 && i < N && j < N && roomAt[j * N + i] < 0, DIR = [[1, 0], [0, 1], [-1, 0], [0, -1]];
export const maze = { open: new Set(), candles: [], deco: [], loot: [], ends: [] }; // open: 'i,j,k' = passage from cell to the right (0) or down (1)
export const passage = (i, j, k) => { const [dx, dy] = DIR[k]; return maze.open.has(k < 2 ? `${i},${j},${k}` : `${i + dx},${j + dy},${k - 2}`); };
const openUp = (i, j, k) => { const [dx, dy] = DIR[k]; maze.open.add(k < 2 ? `${i},${j},${k}` : `${i + dx},${j + dy},${k - 2}`); };
const doorOn = (i, j) => Object.values(DOORS).filter(d => d.b[0] === i && d.b[1] === j).map(d => DIR.findIndex(([x, y]) => x === Math.sign(d.a[0] - i) && y === Math.sign(d.a[1] - j)));

export function buildMaze(seed) {
  const R = seeded(seed % 2147483646 + 1); for (let i = 0; i < 5; i++) R(); maze.open.clear(); maze.candles.length = maze.deco.length = maze.loot.length = maze.ends.length = 0;
  const seen = new Set(['5,8']), stack = [[5, 8]];
  while (stack.length) { const [i, j] = stack[stack.length - 1], o = DIR.map((d, k) => [i + d[0], j + d[1], k]).filter(([x, y]) => free(x, y) && !seen.has(x + ',' + y)); if (!o.length) { stack.pop(); continue; } const [x, y, k] = o[Math.floor(R() * o.length)]; openUp(i, j, k); seen.add(x + ',' + y); stack.push([x, y]); }
  const cells = [...seen].map(s => s.split(',').map(Number)), exits = (i, j) => DIR.filter((_, k) => passage(i, j, k)).length;
  for (const [i, j] of cells) if (exits(i, j) === 1 && R() < .72) { const o = DIR.map((d, k) => [i + d[0], j + d[1], k]).filter(([x, y, k]) => free(x, y) && !passage(i, j, k)); if (o.length) openUp(i, j, o[Math.floor(R() * o.length)][2]); } // loops, so you can shake it off
  solid.fill(1); opaque.fill(1); kind.fill(-1);
  roomIds.forEach((id, k) => { const q = rectOf(ROOMS[id]); fillG(solid, ...q, 0); fillG(opaque, ...q, 0); fillG(kind, ...q, k); });
  for (const [i, j] of cells) { const x = cell0(i), y = cell0(j), f = (a, b, c, d) => { fillG(solid, a, b, c, d, 0); fillG(opaque, a, b, c, d, 0); fillG(kind, a, b, c, d, 9); }; f(x, y, x + 2, y + 2); if (passage(i, j, 0)) f(x + 2, y, x + 3, y + 2); if (passage(i, j, 1)) f(x, y + 2, x + 2, y + 3); }
  for (const [x, y, w, d, , tall] of FURN) { fillG(solid, x, y, x + w, y + d, 1); if (tall) fillG(opaque, x, y, x + w, y + d, 1); }
  for (const d of Object.values(DOORS)) { fillG(kind, ...d.r, 10); setDoor(d.id, d.arch || G.doors[d.id]?.open, true); }
  // candles and pictures on blind walls
  for (const [i, j] of cells) { const x = cell0(i) + 1, y = cell0(j) + 1, used = doorOn(i, j), walls = [0, 1, 2, 3].filter(k => !passage(i, j, k) && !used.includes(k) && !(k === 2 && i === 0) && !(k === 3 && j === 0)).sort(() => R() - .5); if (exits(i, j) === 1 && !used.length) maze.ends.push([x, y]);
    if (walls.length && R() < .6) { const [dx, dy] = DIR[walls.shift()]; maze.candles.push({ x: x + dx * .82, y: y + dy * .82, nx: -dx, ny: -dy, h: 1.72, i: 1, on: true, k: 1, back: 0 }); }
    if (walls.length && R() < .55) { const [dx, dy] = DIR[walls[0]]; maze.deco.push({ x: x + dx, y: y + dy, nx: -dx, ny: -dy, v: Math.floor(R() * 7) }); } }
  for (const c of ROOMLIGHTS) maze.candles.push({ ...c, room: true, on: true, k: 1, back: 0 });
  const far = cells.filter(([i, j]) => hyp(i - 5, j - 8) > 3 && !doorOn(i, j).length).sort(() => R() - .5); LOOT.forEach((id, n) => { const e = maze.ends[n] || [cell0(far[n][0]) + 1, cell0(far[n][1]) + 1]; maze.loot.push({ id: 'loot' + n, item: id, x: e[0], y: e[1] }); });
}
const L = (x, y, nx, ny, h = 1.72, i = 1, c) => ({ x, y, nx, ny, h, i, c });
export const ROOMLIGHTS = [L(15, 28.18, 0, 1), L(19, 28.18, 0, 1), L(14.6, 32.82, 0, -1), L(19.4, 32.82, 0, -1), L(28.85, 30.75, -1, 0, .55, 2.6, 'fire'), L(25.18, 30.3, 1, 0), L(4.9, 28.18, 0, 1), L(1.18, 30.5, 1, 0),
  L(8.82, 21.2, -1, 0), L(5.45, 25.95, 0, 1, 1.15, .7, 'lamp'), L(1.18, 25.7, 1, 0), L(1.18, 5.6, 1, 0), L(8.82, 5.4, -1, 0), L(3.6, 7.2, 0, 1, 1.05, .8, 'lamp'), L(12, 13.18, 0, 1), L(16, 14.82, 0, -1), L(20, 13.18, 0, 1), L(23, 14.82, 0, -1),
  L(28.35, 18.9, 0, 1, 1.35, 1, 'lamp'), L(25.18, 17.6, 1, 0), L(32.82, 21.2, -1, 0), L(27, 23.82, 0, -1), L(28.9, 2.5, 0, 1, 1.15, .8, 'lamp'), L(26.8, 5.82, 0, -1), L(15.2, 1.2, 0, 1, 1.5), L(18.8, 1.2, 0, 1, 1.5)];
const LOOT = ['flare', 'salts', 'flare'];

/* ============================================================
   2. STATE
   ============================================================ */
export const POSES = [[-1.9, -.5, 1.2, .9, -2.75, -.5, 2.65, .8, .35], [-.6, -.9, 2.2, -.4, 3.3, .7, 2.5, -.9, -.6], [-2.3, 1.1, .7, -1.2, -2.5, -1, 2.95, -.4, .7], [-1, 1.3, 1.6, .6, -2.95, 1, 2.6, 1.1, -.25]];
export const REACH = [-.25, -.15, 1, -1.5, -2.7, .9, 2.9, -.3, 0], RANGE = 11, HALF = Math.PI / 6;
export const G = { state: 'TITLE', t: 0, paused: false, doors: {}, p: null, m: null };
export const keys = {}, stick = { mx: 0, my: 0, dyn: false };
const SAVE = 'the-east-wing-save' + (() => { try { const p = JSON.parse(localStorage.getItem('haunted-house'))?.player; return p ? '@' + p : ''; } catch { return ''; } })(); // one saved game per player name
export const readSave = () => { try { return JSON.parse(localStorage.getItem(SAVE)); } catch { return null; } };
export function newWorld(s) { // s = saved game, or nothing for a new one
  Object.assign(G, { t: s?.t || 0, seed: s?.seed || Math.floor(rnd(1, 2e9)), shift: s?.shift || 0, saves: s?.saves || 0, ended: false, ending: null, shake: 0, pulse: 0, heart: 0, breathT: 1, breathIn: true, envT: 9, spikeT: 0, stepT: 0, endT: 0, shiftT: 0, hurt: 0, flare: null, rats: [], lines: [], eyes: null, gust: 0, black: 0,
    items: new Set(s?.items || []), docs: new Set(s?.docs || []), flags: { ...(s?.flags || {}) }, taken: new Set(s?.taken || []), seen: new Set(s?.seen || []), doors: Object.fromEntries(Object.keys(DOORS).map(k => [k, { open: !!DOORS[k].arch, unlocked: !DOORS[k].lock || !!s?.unlocked?.includes(k), swing: 0 }])),
    p: { x: s?.x ?? 17, y: s?.y ?? 31.9, a: s?.a ?? -Math.PI / 2, bpm: 70, maxBpm: 70, batt: s?.batt ?? 1, lamp: true, out: 0, lighter: false, hp: s?.hp ?? 3, ammo: s?.ammo || 0, salts: s?.salts || 0, dynamo: false, walk: 0, run: false, aim: 0 } });
  G.m = { type: 'ROOK', x: 17, y: 25.9, a: .5, cur: POSES[0].slice(), pose: POSES[0], lit: false, darkT: 0, mode: 'SLEEP', timer: 0, goal: null, twitch: 0, stun: 0, crawl: 0, lunge: 0, cool: 0, dist: 0, creak: 1, phase: 0, field: null, fieldT: 0, bang: 0, attacks: 0, sleepT: 0 };
  buildMaze(G.seed + G.shift * 7919); if (G.shift) wake();
  if (!s) G.lines = [[1.2, 'The door to the Grand Hall was right behind you.'], [5.5, 'There is wallpaper there now.']];
}
export function setState(s) { G.state = s; G.endT = 0; onState(s); }
export function start(s) { A.init(); newWorld(s); onEvent('world'); setState('PLAYING'); setPause(false); }
export function setPause(v, quiet) { if (v && G.state !== 'PLAYING') return; G.paused = v; for (const k in keys) keys[k] = false; stick.mx = stick.my = 0; stick.dyn = false; onEvent('pause', v && !quiet); }
export function save() {
  const p = G.p, s = { v: 1, t: G.t, seed: G.seed, shift: G.shift, saves: ++G.saves, items: [...G.items], docs: [...G.docs], flags: G.flags, taken: [...G.taken], seen: [...G.seen], unlocked: Object.keys(G.doors).filter(k => G.doors[k].unlocked && DOORS[k].lock), x: p.x, y: p.y, a: p.a, batt: p.batt, hp: p.hp, ammo: p.ammo, salts: p.salts };
  try { localStorage.setItem(SAVE, JSON.stringify(s)); G.lastSave = s; return true; } catch { G.lastSave = s; return false; }
}
export const lastSave = () => readSave() || G.lastSave;

/* ============================================================
   3. DOORS, LIGHT AND TOOLS
   ============================================================ */
export function setDoor(id, open, quiet) { const d = DOORS[id], s = G.doors[id]; if (s) s.open = !!open; fillG(solid, ...d.r, open ? 0 : 1); fillG(opaque, ...d.r, open ? 0 : 1); if (!quiet) { A.doorMove(d.x, d.y, open); onEvent('door', id); } }
const inDoor = (o, d, m = .3) => o.x > d.r[0] - m && o.x < d.r[2] + m && o.y > d.r[1] - m && o.y < d.r[3] + m;
export const lampOn = () => G.p.lamp && G.p.batt > 0 && G.p.out <= 0, lampRange = () => RANGE * (.62 + .38 * G.p.batt);
export function toggleLamp() { const p = G.p; A.click(); if (!p.lamp && p.batt <= 0) { say('The battery is flat. Crank it.'); return; } p.lamp = !p.lamp; if (p.lamp) p.lighter = false; }
export function toggleLighter() { const p = G.p; if (p.lighter) { p.lighter = false; A.puff(); } else { p.lighter = true; if (p.lamp) A.click(); p.lamp = false; A.flint(); } }
export function shoot() {
  const p = G.p; if (!G.items.has('pistol')) return; if (!p.ammo) { A.click(); say('Click. Empty.', 1.5); return; } p.ammo--; A.flare(); G.shake = .25; p.aim = .7; hear(p.x, p.y, 1);
  G.flare = { x: p.x + Math.cos(p.a) * .3, y: p.y + Math.sin(p.a) * .3, vx: Math.cos(p.a) * 13, vy: Math.sin(p.a) * 13, left: clamp(hyp(G.aim.x - p.x, G.aim.y - p.y), 1.5, 8), t: 8 }; if (G.m.lunge > 0) stun(8); onEvent('hud');
}
export function heal() { const p = G.p; if (!p.salts) return false; if (p.hp >= 3) { say('You are fine. As fine as anyone here.', 2); return false; } p.salts--; p.hp++; A.breath(.3, true, .8); onEvent('hud'); return true; }
export function litAt(x, y) { // only your own light counts: he puts out the candles himself
  const p = G.p, d = hyp(x - p.x, y - p.y);
  if (lampOn() && d < lampRange() * .88 && Math.abs(angDiff(Math.atan2(y - p.y, x - p.x), p.a)) < HALF && los(p.x, p.y, x, y)) return true;
  if (p.lighter && d < 2.3 && los(p.x, p.y, x, y)) return true;
  return !!G.flare && hyp(x - G.flare.x, y - G.flare.y) < 5.5 && los(G.flare.x, G.flare.y, x, y);
}
export function tryMove(o, dx, dy, r) { let ok = false; if (dx && !blocked(o.x + dx, o.y, r)) { o.x += dx; ok = true; } if (dy && !blocked(o.x, o.y + dy, r)) { o.y += dy; ok = true; } return ok; }

/* ============================================================
   4. THINGS YOU CAN TOUCH
   ============================================================ */
const has = i => G.items.has(i), fl = () => G.flags, MEDALS = ['raven', 'rose', 'anchor'], got = (id, txt) => { G.items.add(id); A.key(); onEvent('item', id); if (txt) say(txt, 4); }, read = id => { G.docs.add(id); A.paper(); onEvent('doc', id); };
const doc = (id, x, y, h, label) => ({ id: 'doc_' + id, x, y, h, label: () => (G.docs.has(id) ? 'Read again: ' : 'Read: ') + (label || DOCS[id].t), use: () => read(id) });
const item = (id, n, x, y, h, o = {}) => ({ id: 'it_' + (o.key || id), item: id, x, y, h, when: () => !G.taken.has(o.key || id) && (!o.when || o.when()), label: () => 'Take the ' + n, use() { G.taken.add(o.key || id); if (id === 'flare') { G.p.ammo++; A.click(); say('One flare cartridge.', 2); onEvent('hud'); } else if (id === 'salts') { G.p.salts++; A.click(); say('Smelling salts. Press H to use them.', 3); onEvent('hud'); } else got(id); if (o.then) o.then(); } });
const look = (id, x, y, h, label, txt, r) => ({ id, x, y, h, r, label: () => label, use: () => say(typeof txt === 'function' ? txt() : txt, 5) });
export const THINGS = [
  look('front', 17, 32.95, 1.3, 'Look for the door', 'Wallpaper. It is still a little warm.'),
  item('plan', 'floor plan', 13.3, 29.6, .8), doc('rules', 13.3, 28.9, .8), look('mirrorhall', 20.7, 29.7, .8, 'Look at the vase', 'Fresh flowers. The card says: "For whoever comes next."'),
  { id: 'book1', x: 27.5, y: 32.2, h: 1.1, label: () => 'Sign the guest book (save)', use: sign }, { id: 'book2', x: 5, y: 32.2, h: 1.1, label: () => 'Sign the guest book (save)', use: sign },
  doc('linen', 25.6, 32.2, 1.2), item('salts', 'smelling salts', 25.7, 31.8, .85, { key: 'salts1' }), look('fire', 28.8, 30.75, .6, 'Warm your hands', 'The fire leans towards you. It is only being polite.'),
  doc('doctor', 1.6, 31.4, .62), item('sheetA', 'torn sheet of music', 1.6, 32.4, .62, { then: join }), item('pistol', 'signal pistol', 1.6, 28.9, .62, { then() { G.p.ammo++; onEvent('hud'); say('A signal pistol with one flare. Left mouse button to fire.', 5); } }), item('salts', 'smelling salts', 1.6, 29.5, .62, { key: 'salts2' }),
  doc('chronicle', 6.2, 26.4, .86), { id: 'clock', x: 1.9, y: 24.25, h: 1.7, label: () => fl().clock ? 'The clock has stopped at a quarter past three' : 'Set the clock', use: () => fl().clock ? say('It ticks once. It sounds relieved.') : onEvent('puzzle', 'clock') }, item('raven', 'raven medallion', 2, 24.3, .5, { when: () => fl().clock, then: medal }),
  doc('cook', 2.6, 7.1, .8), item('cabinkey', 'brass key', 7.4, 4.3, 1.15), item('flare', 'flare cartridge', 4.4, 7.4, .8, { key: 'flare1' }), look('sink', 3, 4.6, .95, 'Turn off the tap', 'You turn it off. It turns itself on again, a bit quieter.'),
  ...PORTRAITS.map(([n, t], i) => ({ id: 'por' + i, x: 11.6 + i * 2.7, y: i % 2 ? 14.9 : 13.1, h: 1.6, r: 1.7, label: () => i === 3 && !G.taken.has('sheetB') ? 'Look behind Captain Grimsby' : n, use() { say(t, 5); if (i === 3 && !G.taken.has('sheetB')) { G.taken.add('sheetB'); got('sheetB', 'Half a sheet of music, tucked behind the frame.'); join(); } } })),
  doc('letter', 29.5, 19.38, 1.1), { id: 'piano', x: 29, y: 20, h: .8, label: () => fl().piano ? 'The piano is humming to itself' : 'Play the piano', use: () => fl().piano ? say('It plays the last note back to you.') : onEvent('puzzle', 'piano') }, item('rose', 'rose medallion', 28.5, 19.6, .95, { when: () => fl().piano, then: medal }),
  doc('log', 28.2, 2.9, .86), { id: 'safe', x: 32.3, y: 1.9, h: .7, label: () => fl().safe ? 'The safe is open' : 'Open the safe', use: () => fl().safe ? say('Empty, apart from the smell of rope.') : onEvent('puzzle', 'safe') }, item('anchor', 'anchor medallion', 32.2, 1.8, .5, { when: () => fl().safe, then: medal }), { ...doc('confession', 32.6, 1.8, .85), when: () => fl().safe }, item('flare', 'flare cartridge', 26.7, 2.2, .86, { key: 'flare2' }),
  doc('mason', 14.5, 7.15, 1.1), look('wall', 17, 1.1, 1.4, 'Put your ear to the wall', 'Breathing. Slow, patient. It stops when you stop.', 2.2), { id: 'oath', x: 17, y: 3.3, h: 1.1, label: () => fl().oath ? 'Speak to him' : 'Read the unfinished page', use: () => onEvent('puzzle', fl().oath ? 'choice' : 'oath') }
];
function sign() { hear(G.p.x, G.p.y, 0); const ok = save(); A.paper(); say(ok ? 'You sign the guest book. The ink dries at once. Game saved.' : 'Saved for this visit only. Your browser does not keep it.', 4); }
function join() { if (has('sheetA') && has('sheetB')) { G.items.delete('sheetA'); G.items.delete('sheetB'); got('sheet', 'The two halves fit. The Finding Song.'); } }
const medals = () => MEDALS.filter(m => has(m) || fl()['in_' + m]).length;
function medal() { G.shiftT = 3.2; if (medals() === 1) G.firstShift = true; }
export const doorThing = id => { const d = DOORS[id], s = G.doors[id]; return { id: 'door_' + id, x: d.x, y: d.y, h: 1.1, r: 1.6, door: true, label: () => !s.unlocked ? (d.lock === 'medals' ? (MEDALS.some(has) ? 'Put in the medallions' : 'Three empty sockets') : has(d.lock) ? 'Unlock the door' : 'Try the door') : s.open ? 'Close the door' : 'Open: ' + ROOMS[d.room].n, use: () => useDoor(id) }; };
function useDoor(id) {
  const d = DOORS[id], s = G.doors[id];
  if (!s.unlocked) {
    if (d.lock === 'medals') { const now = MEDALS.filter(has); if (!now.length) { A.lock(); say('Three sockets: a raven, a rose and an anchor. It is warm to the touch.', 4); return; } for (const m of now) { G.items.delete(m); fl()['in_' + m] = 1; } A.stone(); onEvent('door', id); const n = MEDALS.filter(m => fl()['in_' + m]).length; if (n < 3) { say(n === 1 ? 'One seal turns. Two to go.' : 'Two seals turn. One to go.', 3); return; } s.unlocked = true; setDoor(id, true); say('Something behind the door has stopped breathing. It is listening.', 5); return; }
    if (!has(d.lock)) { A.lock(); say(id === 'cabin' ? 'Locked. A brass plate: "Capt. J. Grimsby. Knock first."' : 'Locked.', 3); return; }
    s.unlocked = true; G.items.delete(d.lock); A.lock(); A.key(); say('The key turns, and stays in the lock.', 3); setDoor(id, true); return;
  }
  if (s.open && (inDoor(G.p, d) || inDoor(G.m, d, .5))) return; setDoor(id, !s.open);
}
const rookThing = { id: 'rook', r: 1.7, h: .3, label: () => 'Examine the body', use: () => { say('A man with a flour sack over his head. No pulse. His hands are warm.', 5); fl().rook = 1; } };
export function nearest(yaw) { // what are you looking at, within reach?
  const p = G.p; let best = null, bs = 9; const test = o => { if (o.when && !o.when()) return; const d = hyp(o.x - p.x, o.y - p.y), a = Math.abs(angDiff(Math.atan2(o.y - p.y, o.x - p.x), yaw)); if (d > (o.r || 1.55) || (d > .5 && a > .75)) return; const k = Math.max(0, d - .7) / d; if (!o.door && !los(p.x, p.y, lerp(p.x, o.x, k), lerp(p.y, o.y, k))) return; const s = d * .6 + a * 1.6 + (o.door ? .25 : 0); if (s < bs) { bs = s; best = o; } };
  THINGS.forEach(test); for (const id in DOORS) if (!DOORS[id].arch) test(doorThing(id)); for (const l of maze.loot) test({ ...item(l.item, ITEMS[l.item].n.toLowerCase(), l.x, l.y, .1, { key: l.id }), r: 1.4 }); if (G.m.mode === 'SLEEP') test({ ...rookThing, x: G.m.x, y: G.m.y }); return best;
}
/* answers */
export const solve = {
  clock(h, m) { if (h % 12 !== 3 || m !== 15) return false; fl().clock = 1; A.chime(); say('The clock stops for one breath. A drawer slides open in its foot.', 5); onEvent('solved', 'clock'); return true; },
  piano(notes) { if (notes.slice(-5).join('') !== 'EGAGD') return false; fl().piano = 1; say('Far away, someone stops calling. A panel opens under the music stand.', 5); onEvent('solved', 'piano'); return true; },
  safe(code) { if (code !== '1867') { A.lock(); return false; } fl().safe = 1; A.stone(); say('The year she came back. The safe opens.', 4); onEvent('solved', 'safe'); return true; },
  oath(ans) { if (ans.some(a => a !== 0)) { G.shake = .5; A.groan(); fl().wrong = (fl().wrong || 0) + 1; for (const c of maze.candles) if (c.room && hyp(c.x - 17, c.y - 5) < 9) snuff(c, 20); const m = G.m; if (m.mode !== 'SLEEP' && m.stun <= 0) { m.mode = 'HUNT'; m.timer = 14; m.goal = { x: 17, y: 4 }; m.field = null; } say('The wall shudders. That is not how it went. And somebody heard it.', 5); return false; } fl().oath = 1; A.chime(); say('The page is dry, for the first time in six centuries. He is listening.', 5); onEvent('solved', 'oath'); return true; },
  choice(k) { G.ending = k; setState('ENDING'); A.set(A.amb.gain, .2, 2); A.end(); }
};
export function leads() { // the notebook: what you know, never the answer itself
  const f = fl(), d = i => G.docs.has(i), o = []; const add = (c, t, done) => { if (c) o.push([t, !!done]); };
  add(true, 'The front door is gone. There must be another way out of this wing.', f.oath);
  add(true, G.doors.foundation.unlocked ? 'The Foundation is open. Someone is behind the last wall.' : `The door in the north needs three medallions. ${MEDALS.filter(m => f['in_' + m] || has(m)).length} of 3 found.`, G.doors.foundation.unlocked);
  add(d('cook') || f.clock, 'Rook hides something in the library clock. It opens at the hour of the last stone.', f.clock);
  add(d('letter') || has('sheetA') || has('sheetB') || has('sheet') || f.piano, has('sheet') || f.piano ? 'The song is complete. The piano is in the Music Room.' : 'Lady Mourne tore a song in two: one half with the doctor, one behind a portrait.', f.piano);
  add(d('cook') || G.doors.cabin.unlocked || has('cabinkey'), has('cabinkey') ? "You have the brass key. The Captain's Room is in the north-east." : "The Captain's Room, north-east. The key hangs in the kitchen.", G.doors.cabin.unlocked);
  add(d('log') || f.safe, 'The safe opens with the year Lady Mourne came back. Her portrait may know.', f.safe);
  add(d('confession'), 'Rook lies down when light falls on him. He puts out candles before he comes.', false);
  add(G.doors.foundation.unlocked, 'The page in the Foundation is unfinished. Who, how, what, and why it never stopped.', f.oath); return o;
}

/* ============================================================
   5. THE STEWARD
   ============================================================ */
const passable = n => !solid[n] || (kind[n] === 10 && rookDoor(n)); let doorCells = null;
function rookDoor(n) { if (!doorCells) { doorCells = {}; for (const d of Object.values(DOORS)) for (let y = d.r[1] / C; y < d.r[3] / C; y++) for (let x = d.r[0] / C; x < d.r[2] / C; x++) doorCells[Math.round(y) * GW + Math.round(x)] = d; } const d = doorCells[n]; return d && !d.safe && G.doors[d.id].unlocked ? d : null; }
export function neighbours(c, ok = n => !solid[n]) { const out = []; for (const dy of [-1, 0, 1]) for (const dx of [-1, 0, 1]) if ((dx || dy) && ok(c + dy * GW + dx) && !(dx && dy && (!ok(c + dx) || !ok(c + dy * GW)))) out.push([dx, dy, c + dy * GW + dx]); return out; }
export function flowField(gx, gy, ok) { const D = new Float32Array(GW * GH).fill(1e9), s = Math.floor(gy / C) * GW + Math.floor(gx / C); if (solid[s] && !(ok && ok(s))) return D; const q = [s]; D[s] = 0; for (const c of q) for (const [dx, dy, n] of neighbours(c, ok)) { const edge = solid[n + 1] || solid[n - 1] || solid[n + GW] || solid[n - GW], v = D[c] + (dx && dy ? 1.414 : 1) * (edge ? 2 : 1); if (v < D[n] - .001) { D[n] = v; q.push(n); } } return D; }
export const roomOf = o => { const k = at(kind, o.x, o.y); return k >= 0 && k < 9 ? roomIds[k] : null; }, isSafe = o => !!ROOMS[roomOf(o)]?.safe;
function snuff(c, back) { if (!c.on) return; c.on = false; c.back = back; A.puffAt(c.x, c.y); }
function wake() { // somewhere far away from you
  const m = G.m, D = flowField(G.p.x, G.p.y, passable), o = []; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (free(i, j)) { const x = cell0(i) + 1, y = cell0(j) + 1, d = D[Math.floor(y / C) * GW + Math.floor(x / C)]; if (d < 1e8) o.push([d, x, y]); } o.sort((a, b) => b[0] - a[0]); const q = o[Math.floor(rnd(Math.min(6, o.length)))]; Object.assign(m, { x: q[1], y: q[2], mode: 'ROAM', goal: null, timer: rnd(3, 6), field: null, lunge: 0, stun: 0, cool: 0 });
}
function hear(x, y, level) { const m = G.m; if (m.mode === 'SLEEP' || m.stun > 0 || m.lunge > 0 || !level || isSafe(G.p)) return; if (hyp(x - m.x, y - m.y) < 4 + level * 11) { m.goal = { x, y }; m.field = null; m.timer = 9; if (m.mode !== 'HUNT') { m.mode = 'HUNT'; if (m.lit) return; A.creak(m.x, m.y, .5); } } }
function stun(t) { const m = G.m; if (m.mode === 'SLEEP' || m.stun > 0) return; const push = m.lunge > 0; m.stun = t; m.lunge = 0; m.mode = 'ROAM'; m.goal = null; m.cool = 2; m.twitch = 1.2; A.shriek(m.x, m.y); if (push) { const a = Math.atan2(m.y - G.p.y, m.x - G.p.x); for (let i = 0; i < 8; i++) tryMove(m, Math.cos(a) * .15, Math.sin(a) * .15, .15); } }
function moveRook(gx, gy, speed, dt) {
  const m = G.m; let tx = gx, ty = gy; m.fieldT -= dt;
  if (!(hyp(gx - m.x, gy - m.y) < 3 && los(m.x, m.y, gx, gy, solid))) { if (!m.field || m.fieldT <= 0) { m.field = flowField(gx, gy, passable); m.fieldT = .5; } const i = Math.floor(m.x / C), j = Math.floor(m.y / C), c = j * GW + i; let best = m.field[c], bn = -1; for (const [dx, dy, n] of neighbours(c, passable)) if (m.field[n] < best) { best = m.field[n]; bn = n; tx = (i + dx + .5) * C; ty = (j + dy + .5) * C; }
    if (bn >= 0 && solid[bn]) { const d = rookDoor(bn); m.bang += dt; if (m.bang > .1 && Math.floor(m.bang * 1.6) !== Math.floor((m.bang - dt) * 1.6)) { A.knock(d.x, d.y); G.shake = Math.max(G.shake, dist(m, G.p) < 7 ? .08 : 0); } if (m.bang > 1.9) { m.bang = 0; setDoor(d.id, true); } return; } }
  m.bang = 0; const a = Math.atan2(ty - m.y, tx - m.x), d = hyp(tx - m.x, ty - m.y); if (d < .02) return; m.a += angDiff(a, m.a) * clamp(dt * 5); const s = Math.min(d, speed * dt), ox = m.x, oy = m.y; tryMove(m, Math.cos(a) * s, Math.sin(a) * s, .1); const r = hyp(m.x - ox, m.y - oy); m.dist += r; m.phase += r * 5; m.crawl = .15;
  if ((m.creak -= dt) <= 0) { rnd() < .5 ? A.drag(m.x, m.y) : A.creak(m.x, m.y, .5); m.creak = rnd(.8, 1.7); if (dist(m, G.p) < 9) spike(); }
}
function updateRook(dt) {
  const m = G.m, p = G.p, d = dist(m, p); m.twitch = Math.max(0, m.twitch - dt); m.crawl = Math.max(0, m.crawl - dt); m.cool = Math.max(0, m.cool - dt); const was = m.lit, c = Math.cos(m.a), s = Math.sin(m.a); m.lit = !(!p.lighter && !G.flare && Math.abs(angDiff(Math.atan2(m.y - p.y, m.x - p.x), p.a)) > 1.25) /* behind your back your own beam does not count */ && [[0, 0], [.75, 0], [-.85, 0], [.3, .45], [.3, -.45]].some(([u, v]) => litAt(m.x + c * u - s * v, m.y + s * u + c * v));
  if (m.mode === 'SLEEP') return;
  for (const q of maze.candles) { const e = hyp(q.x - m.x, q.y - m.y); if (q.on && e < 4.2 && !m.lit && los(m.x, m.y, q.x + q.nx * .3, q.y + q.ny * .3)) snuff(q, rnd(18, 30)); else if (!q.on && e > 8 && (q.back -= dt) <= 0) { q.on = true; } }
  if (m.stun > 0) { m.stun -= dt; if (rnd() < dt * 3) m.twitch = .2; return; }
  if (m.lit) { if (!was) { if (m.crawl > 0) m.pose = d < 4.5 && rnd() < .55 ? REACH : pick(POSES); if (m.lunge > 0) { m.lunge = 0; m.cool = 1.2; m.pose = REACH; } m.cur = m.pose.slice(); if (d < 7) spike(); } m.darkT = 0; return; }
  m.darkT += dt; const n = medals(), safe = isSafe(p), burst = p.lamp && p.out > 0 ? 2.4 : 1;
  if (m.lunge > 0) { m.lunge -= dt; m.a += angDiff(Math.atan2(p.y - m.y, p.x - m.x), m.a) * clamp(dt * 6); moveRook(p.x, p.y, 3.25, dt); G.shake = Math.max(G.shake, .1); if (d > 3.4 || safe) { m.lunge = 0; m.cool = 1; } else if (m.lunge < .55 && d < .8) strike(); else if (m.lunge <= 0) { m.cool = .6; if (d < 1.25) strike(); } return; }
  if (d < 1.4 && !safe && m.cool <= 0 && m.darkT > .2 && los(m.x, m.y, p.x, p.y)) { m.lunge = .9; m.attacks++; A.shriek(m.x, m.y); p.bpm = Math.min(180, p.bpm + 40); onEvent('danger'); return; }
  if (!safe && d < (p.lamp || p.lighter ? 8 : 4.5) && los(m.x, m.y, p.x, p.y)) { m.mode = 'HUNT'; m.goal = { x: p.x, y: p.y }; m.timer = 8; }
  m.timer -= dt; const sp = (m.mode === 'HUNT' ? 1.75 + .13 * n : 1 + .1 * n) * burst;
  if (m.mode === 'HUNT' && safe) { m.mode = 'ROAM'; m.goal = null; m.timer = 0; }
  if (m.goal) { moveRook(m.goal.x, m.goal.y, sp, dt); if (hyp(m.goal.x - m.x, m.goal.y - m.y) < .45 || m.timer < -26) { m.goal = null; m.timer = m.mode === 'HUNT' ? rnd(1, 2) : rnd(1, 4); m.pose = pick(POSES); m.mode = 'ROAM'; } }
  else if (m.timer <= 0) { // wander, usually in your direction
    const o = []; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (free(i, j)) { const x = cell0(i) + 1, y = cell0(j) + 1, e = hyp(x - p.x, y - p.y); if (safe ? e > 9 : e < 13 - n * 2 && e > 2) o.push({ x, y }); } m.goal = pick(o) || null; m.timer = 0; m.field = null; }
  const q = Math.sin(m.phase), k = Math.cos(m.phase), T = m.crawl > 0 ? [-.55 + q * .5, -.2 + k * .5, .55 + q * .5, .2 + k * .5, -2.7 - q * .3, .7 * k, 2.7 - q * .3, .7 * k, q * .2] : m.pose; for (let i = 0; i < 9; i++) m.cur[i] += angDiff(T[i], m.cur[i]) * clamp(dt * 9);
}
function strike() {
  const p = G.p; p.hp--; G.hurt = 1; onEvent('hud'); if (p.hp <= 0) { setState('JUMPSCARE'); A.scream(); return; }
  A.scream(.5); G.m.lunge = .1; stun(6); G.shake = .6; onEvent('hit'); say(p.hp === 1 ? 'He got hold of the lamp. You pulled harder. Not again.' : 'You tear yourself loose. Run.', 3.5);
}

/* ============================================================
   6. HEARTBEAT, HOUSE AND THE REST
   ============================================================ */
function spike() { if (G.spikeT > 0) return; G.spikeT = 6; G.p.bpm = Math.min(180, G.p.bpm + 15); }
function ambience(dt) { if ((G.envT -= dt) > 0) return; G.envT = rnd(9, 20); const p = G.p, safe = isSafe(p); let x, y, n = 0; do { x = p.x + rnd(-8, 8); y = p.y + rnd(-8, 8); } while (at(solid, x, y) && ++n < 40); if (n >= 40) return; const r = rnd(); if (r < .35) { A.creak(x, y, .4); if (!safe) spike(); } else if (r < .5) { A.knock(x, y); if (!safe) spike(); } else if (r < .7) { A.rat(x, y); G.rats.push({ x, y, a: rnd(TAU), t: rnd(2, 5), s: 0 }); } else if (r < .85) A.groan(.35); else { A.gust(); onEvent('gust'); if (rnd() < .5) G.gust = .9; } }
function updateShift(dt) { // the house rearranges itself while the lights are out
  if (G.shiftT <= 0) { G.black = Math.max(0, G.black - dt * 1.4); return; } const o = G.shiftT; G.shiftT -= dt; G.shake = Math.max(G.shake, .22); if (o > 3) { A.groan(1); say('The house is moving.', 3); } G.black = clamp(G.black + dt * 2.2);
  if (o > 1.2 && G.shiftT <= 1.2) { G.shift++; for (const id in DOORS) if (!DOORS[id].arch && id !== 'foundation' && !inDoor(G.p, DOORS[id])) G.doors[id].open = false; const seen = [...G.seen].filter(s => { const [i, j] = s.split(',').map(Number); return !free(i, j); }); G.seen = new Set(seen); buildMaze(G.seed + G.shift * 7919); const first = G.m.mode === 'SLEEP'; wake(); onEvent('world'); if (first) G.lines.push([G.t + 3.5, 'Somewhere outside, someone gets up off the floor.']); }
}
export function update(dt) {
  G.t += dt; while (G.lines.length && G.t > G.lines[0][0]) say(G.lines.shift()[1], 4); updateShift(dt); updatePlayer(dt); updateLamp(dt); updateFlare(dt); updateRats(dt); for (const k in G.doors) { const s = G.doors[k]; s.swing += clamp((s.open ? 1 : 0) - s.swing, -dt * 1.9, dt * 1.9); } if (G.shiftT <= 0) updateRook(dt); if (G.state !== 'PLAYING') return; ambience(dt); updatePanic(dt);
  const p = G.p, i = Math.floor((p.x - .5) / 3), j = Math.floor((p.y - .5) / 3); G.seen.add(i + ',' + j); G.hurt = Math.max(0, G.hurt - dt * .5); p.aim = Math.max(0, p.aim - dt);
}
function updatePlayer(dt) {
  const p = G.p; G.aim = aimPoint(); const jit = p.bpm > 130 ? (p.bpm - 130) / 50 : 0, want = Math.atan2(G.aim.y - p.y, G.aim.x - p.x); p.a += angDiff(want, p.a) * clamp(dt * 16); p.a += (Math.sin(G.t * 31) + Math.sin(G.t * 47.3)) * jit * .012;
  let dx = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0) + stick.mx, dy = (keys.KeyS || keys.ArrowDown ? 1 : 0) - (keys.KeyW || keys.ArrowUp ? 1 : 0) + stick.my; [dx, dy] = turn(dx, dy); let l = hyp(dx, dy); if (l > 1) { dx /= l; dy /= l; l = 1; }
  const dyn = p.dynamo = (keys.Space || stick.dyn) && p.batt < 1, run = p.run = l > .1 && !dyn && !!(keys.ShiftLeft || keys.ShiftRight || hyp(stick.mx, stick.my) > .93), over = dist(G.m, p) < .65, sp = (run ? 3.7 : 2.15) * (dyn ? .35 : 1) * (over ? .5 : 1) * (p.hp === 1 ? .9 : 1);
  if (l > .05) { tryMove(p, dx * sp * dt, dy * sp * dt, .22); for (const d of Object.values(DOORS)) { const along = d.horizontal ? p.x - d.x : p.y - d.y, off = d.horizontal ? p.y - d.y : p.x - d.x, go = d.horizontal ? dx : dy; if (Math.abs(along) < 1.1 && Math.abs(off) < .62 && Math.abs(go) > .4 && (Math.abs(along) < .5 || go * along < 0)) { const n = clamp(-off, -1.4 * dt, 1.4 * dt); d.horizontal ? tryMove(p, 0, n, .22) : tryMove(p, n, 0, .22); } } // doors guide you to the middle
    p.walk += sp * l * dt; if ((G.stepT -= sp * l * dt) <= 0) { G.stepT = run ? 1.3 : 1; A.step(run); if (run) hear(p.x, p.y, .45); } if (run && p.lighter) { p.lighter = false; A.puff(); say('The flame blows out.', 2); } }
}
function updateLamp(dt) {
  const p = G.p, dyn = p.dynamo; A.set(A.dyn.gain, dyn ? .22 + .1 * Math.sin(G.t * 38) : 0, .03); A.set(A.dynOsc.frequency, dyn ? 150 + 60 * Math.sin(G.t * 19) : 70, .05); if (dyn) { p.batt = Math.min(1, p.batt + dt * .15); if ((G.dynT = (G.dynT || 0) - dt) <= 0) { G.dynT = .5; hear(p.x, p.y, .8); A.lock(); } }
  if (p.lamp && p.batt > 0) { p.batt = Math.max(0, p.batt - dt * .0075); if (!p.batt) { A.click(); say('The lamp dies. Crank it: hold Space.', 3); } if (p.out > 0) p.out -= dt; else if (rnd() < dt * (p.batt < .22 ? 1.1 - p.batt * 3 : 0) + dt * (p.bpm > 165 ? .3 : 0)) { p.out = rnd(.07, .45); A.click(); } } else p.out = 0;
  A.set(A.hum.gain, lampOn() && p.batt < .22 ? (.22 - p.batt) * .12 : 0, .02); if (G.gust > 0 && (G.gust -= dt) <= 0 && p.lighter) { p.lighter = false; A.puff(); say('A draught. The flame is gone.', 2); }
}
function updateFlare(dt) { const f = G.flare; if (!f) return; f.t -= dt; const m = G.m, nx = f.x + f.vx * dt, ny = f.y + f.vy * dt; if (f.left > 0) { if (at(solid, nx, ny)) f.left = 0; else { f.x = nx; f.y = ny; f.left -= 13 * dt; if (hyp(nx - m.x, ny - m.y) < .6) f.left = 0; } } if (f.t > 2 && hyp(m.x - f.x, m.y - f.y) < 4 && los(f.x, f.y, m.x, m.y)) stun(8); A.set(A.brand.gain, .11 * clamp(f.t / 2), .05); if (f.t <= 0) { G.flare = null; A.set(A.brand.gain, 0); } }
function updateRats(dt) { for (const r of G.rats) { r.t -= dt; r.s += dt; const nx = r.x + Math.cos(r.a) * 3 * dt, ny = r.y + Math.sin(r.a) * 3 * dt; if (at(solid, nx, ny)) r.a += rnd(1.5, 4); else { r.x = nx; r.y = ny; } r.a += rnd(-4, 4) * dt; } G.rats = G.rats.filter(r => r.t > 0); }
export const candleLight = (x, y) => maze.candles.some(c => c.on && hyp(c.x - x, c.y - y) < 4 && los(c.x + c.nx * .3, c.y + c.ny * .3, x, y));
function updatePanic(dt) {
  const p = G.p, m = G.m, safe = isSafe(p), light = lampOn() || p.lighter || !!G.flare || candleLight(p.x, p.y), d = dist(m, p), prox = m.mode === 'SLEEP' ? clamp((3 - d) / 3) * .4 : clamp((7 - d) / 6);
  let rate = (light ? 0 : 5) + (safe ? 0 : prox * 10) + (p.run ? 2 : 0); if (rate < 1.5) rate = safe ? -14 : -5; p.bpm = clamp(p.bpm + rate * dt, 70 + (3 - p.hp) * 14, 180); p.maxBpm = Math.max(p.maxBpm, p.bpm); G.spikeT -= dt; const pk = (p.bpm - 70) / 110; G.pulse = Math.max(0, G.pulse - dt * 4); G.heart += p.bpm / 60 * dt; if (G.heart >= 1) { G.heart -= 1; G.pulse = 1; if (!safe && pk > .2) A.heartbeat((pk - .2) * 1.2); }
  A.set(A.drone.gain, safe || m.mode === 'SLEEP' ? 0 : prox * .17, 1.2); A.set(A.amb.gain, p.bpm > 160 ? .3 : 1, .5); A.set(A.sfx.gain, p.bpm > 160 ? .6 : 1, .5); A.safe(safe ? 1 : 0, dt); if ((G.breathT -= dt) <= 0) { const len = lerp(1.7, .5, pk); if (pk > .25) A.breath((pk - .25) * .28, G.breathIn, len); G.breathIn = !G.breathIn; G.breathT = len * (G.breathIn ? 1.25 : 1.02); } G.shake = Math.max(0, G.shake - dt * .5);
}
export function step(dt, onEnd) { // one tick of the whole game
  if (G.paused) return; if (G.state === 'PLAYING') update(dt); else { G.endT += dt; if (G.state === 'TITLE') G.t += dt; if (G.state === 'JUMPSCARE' && G.endT > 1.7) { setState('DIED'); onEnd(); } if (G.state === 'ENDING' && G.endT > 4.5 && !G.ended) { G.ended = true; onEnd(); } }
}
{ // self-check: every seed must leave all doors reachable, and all things within reach
  newWorld(); for (let s = 1; s < 40; s++) { G.shift = 0; buildMaze(s * 99991); const D = flowField(17, 31.9, n => !solid[n] || kind[n] === 10), g = (x, y) => D[Math.floor(y / C) * GW + Math.floor(x / C)] < 1e9; for (const d of Object.values(DOORS)) console.assert(g(cell0(d.b[0]) + 1, cell0(d.b[1]) + 1) && g(cell0(d.a[0]) + 1, cell0(d.a[1]) + 1), 'unreachable door', d.id, s); if (s === 1) for (const t of [...THINGS, ...maze.loot]) { let ok = false; for (let a = 0; a < 6.3; a += .3) for (const r of [0, .5, .9, 1.2]) ok ||= g(t.x + Math.cos(a) * r, t.y + Math.sin(a) * r); console.assert(ok, 'out of reach', t.id); } }
}
