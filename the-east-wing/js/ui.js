// SCREEN AND INPUT: subtitles, prompt, bag, notes, map, documents, puzzles, mouse, keys and touch.
import { G, keys, stick, solve, leads, heal, start, setPause, lastSave, nearest, toggleLamp, toggleLighter, shoot, clamp, DOORS, N, cell0, rectOf, passage, kind, GW, C, TAU } from './rules.js';
import { ROOMS, ITEMS, DOCS, OATH, ENDINGS } from './story.js';
import { A } from './audio.js';
const $ = id => document.getElementById(id), B = document.body, el = (tag, o = {}, ...kids) => { const e = Object.assign(document.createElement(tag), o); e.append(...kids); return e; };
export const look = { yaw: -Math.PI / 2, pitch: -.05, reduced: matchMedia('(prefers-reduced-motion:reduce)').matches }, view = { target: null, thumbs: {} };
let lineT = 0, open = null, hadLock = false, edge = 0, last = '';
const touch = () => B.classList.contains('touch'), cv = $('game'), unlock = () => { hadLock = false; if (document.pointerLockElement) document.exitPointerLock(); };
const lock = () => { if (touch()) return; try { cv.requestPointerLock()?.catch?.(() => {}); } catch { /* refused: looking works without it */ } };
export function say(txt, dur = 3.2) { $('line').textContent = txt; $('line').className = 'on'; lineT = dur; }

/* ---------- screens ---------- */
const only = id => { for (const s of document.querySelectorAll('.screen')) s.classList.toggle('on', s.id === id); open = id; };
function show(id) { only(id); setPause(true, true); unlock(); $(id).scrollTop = 0; ($(id).querySelector('.close') || $(id)).focus?.({ preventScroll: true }); }
export function close() { if (!open || !['reader', 'bag', 'puzzle', 'pause'].includes(open)) return; only(null); document.activeElement?.blur(); setPause(false); lock(); }
export function onState(s) { B.classList.toggle('playing', s === 'PLAYING'); if (s === 'PLAYING') { only(null); document.activeElement?.blur(); look.yaw = G.p.a; look.pitch = -.05; hud(); } else { $('line').className = ''; $('prompt').className = ''; unlock(); } if (s === 'DIED') only('over'); for (const n of ['hum', 'dyn', 'brand']) if (A[n]) A.set(A[n].gain, 0); if (A.amb && s !== 'PLAYING') for (const n of ['amb', 'sfx']) A.set(A[n].gain, 1, .01); }
export function onEnd() {
  if (G.state === 'DIED') { $('again').textContent = lastSave() ? 'Back to the guest book' : 'Try again'; only('over'); return; }
  const e = ENDINGS[G.ending], m = Math.floor(G.t / 60), box = $('ending'); box.querySelector('h2').textContent = e.t; box.querySelector('.text').textContent = e.x; box.querySelector('ul').replaceChildren(...[['Time in the house', `${m} min ${Math.round(G.t % 60)} s`], ['Documents read', `${G.docs.size} of ${Object.keys(DOCS).length}`], ['Guest book signed', G.saves === 1 ? 'once' : `${G.saves} times`], ['The house moved', G.shift === 1 ? 'once' : `${G.shift} times`], ['Mr Rook got close', G.m.attacks === 1 ? 'once' : `${G.m.attacks} times`]].map(([a, b]) => el('li', {}, a, el('b', { textContent: b })))); only('ending');
}
export function hud() { $('ammo').replaceChildren(...Array.from({ length: G.items.has('pistol') ? G.p.ammo : 0 }, () => el('i'))); $('tShoot').hidden = !G.items.has('pistol'); }
export function onEvent(ev, v) {
  if (ev === 'pause') { if (v) { only('pause'); unlock(); } if (A.ctx) A.ctx[v ? 'suspend' : 'resume'](); }
  else if (ev === 'hud') hud(); else if (ev === 'item') { hud(); say('You took the ' + ITEMS[v].n.toLowerCase() + '.', 3); } else if (ev === 'doc') readDoc(v); else if (ev === 'puzzle') openPuzzle(v); else if (ev === 'danger') say(G.items.has('pistol') && G.p.ammo ? "Light him, or fire!" : 'Light him!', .9);
}
function readDoc(id) { const d = DOCS[id], r = $('reader'); r.querySelector('h2').textContent = d.t; r.querySelector('.by').textContent = d.by; r.querySelector('.text').textContent = d.x; r.querySelector('article').scrollTop = 0; show('reader'); }

/* ---------- bag, notes, map ---------- */
let sel = null;
export function openBag(tab = 'items') { if (G.state !== 'PLAYING') return; A.paper(); for (const t of ['items', 'notes', 'map']) $(t).hidden = t !== tab; for (const b of document.querySelectorAll('[data-tab]')) b.setAttribute('aria-current', b.dataset.tab === tab); ({ items: drawItems, notes: drawNotes, map: drawMap })[tab](); if (open !== 'bag') show('bag'); }
function drawItems() {
  const p = G.p, c = $('cond'), hp = p.hp; c.className = 'h' + hp; c.querySelector('b').textContent = ['', 'Shaking badly', 'Shaken', 'Fine'][hp]; let d = 'M0 20'; const n = [0, 7, 5, 3][hp]; for (let i = 0; i < n; i++) { const x = (i + .4) * 200 / n; d += `L${x} 20l3 -4l3 4l2 5l4 -${10 + hp * 6}l4 ${16 + hp * 6}l3 -11`; } c.querySelector('path').setAttribute('d', d + 'L200 20');
  const list = [...G.items].map(i => [i, 0]); if (p.salts) list.push(['salts', p.salts]); if (p.ammo) list.push(['flare', p.ammo]); if (!list.some(l => l[0] === sel)) sel = list[0]?.[0] || null;
  $('grid').replaceChildren(...list.map(([i, k]) => { const b = el('button', { onclick() { sel = i; drawItems(); } }, el('img', { src: view.thumbs[i] || '', alt: ITEMS[i].n }), ...(k ? [el('span', { textContent: '× ' + k })] : [])); b.setAttribute('aria-pressed', i === sel); return b; })); $('about').textContent = sel ? ITEMS[sel].n + '\n' + ITEMS[sel].d : ''; const u = $('useItem'); u.hidden = !(sel === 'salts' || sel === 'plan'); u.textContent = sel === 'plan' ? 'Look at it' : 'Breathe in'; u.onclick = () => { if (sel === 'plan') openBag('map'); else { heal(); drawItems(); } };
}
function drawNotes() { $('leads').replaceChildren(...leads().map(([t, done]) => el('li', { textContent: t, className: done ? 'done' : '' }))); $('docs').replaceChildren(...[...G.docs].map(d => el('li', {}, el('button', { textContent: DOCS[d].t, onclick: () => readDoc(d) })))); if (!G.docs.size) $('docs').append(el('li', { textContent: 'Nothing yet. People leave letters everywhere in this house.' })); }
function drawMap() {
  const c = $('map').firstElementChild.getContext('2d'), S = 900 / 34, plan = G.items.has('plan'), seen = (i, j) => G.seen.has(i + ',' + j); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = '#d6c394'; c.fillRect(0, 0, 900, 900); for (let i = 0; i < 60; i++) { c.fillStyle = 'rgba(110,70,20,.045)'; c.beginPath(); c.arc((i * 397) % 900, (i * 613) % 900, 20 + (i * 37) % 90, 0, TAU); c.fill(); } c.setTransform(S, 0, 0, S, 0, 0); c.lineWidth = .16;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (seen(i, j) && kind[(cell0(j) / C + 1) * GW + cell0(i) / C + 1] === 9) { const x = cell0(i), y = cell0(j); c.fillStyle = '#efe3c0'; c.fillRect(x, y, 2, 2); [0, 1, 2, 3].forEach(k => { if (passage(i, j, k)) c.fillRect(x + [2, 0, -.5, 0][k], y + [0, 2, 0, -.5][k], k % 2 ? 2 : .5, k % 2 ? .5 : 2); }); }
  const label = (t, x, y) => { c.fillStyle = '#3b2510'; c.textAlign = 'center'; const w = t.split(' '), two = w.length > 1; c.font = '.98px Georgia'; (two ? [w.slice(0, -1).join(' '), w.at(-1)] : [t]).forEach((q, i) => c.fillText(q, x, y + (two ? i * 1.1 - .2 : .35))); };
  for (const [id, r] of Object.entries(ROOMS)) { let v = false; for (let j = r.j; j < r.j + r.h; j++) for (let i = r.i; i < r.i + r.w; i++) v ||= seen(i, j); if (!v && !plan) continue; const [x0, y0, x1, y1] = rectOf(r); c.fillStyle = r.safe ? '#a9bf97' : v ? '#efe3c0' : '#dccb9f'; c.fillRect(x0, y0, x1 - x0, y1 - y0); c.strokeStyle = '#4b3015'; c.strokeRect(x0, y0, x1 - x0, y1 - y0); if (id === 'gallery') { c.save(); c.font = '.98px Georgia'; c.fillStyle = '#3b2510'; c.textAlign = 'center'; c.fillText(r.n, (x0 + x1) / 2, (y0 + y1) / 2 + .35); c.restore(); } else label(r.n, (x0 + x1) / 2, (y0 + y1) / 2); }
  for (const [id, d] of Object.entries(DOORS)) if (plan || seen(...d.a) || seen(...d.b)) { c.fillStyle = G.doors[id].unlocked ? '#8a5a20' : '#a3231a'; const m = .3; c.fillRect(d.r[0] + (d.horizontal ? m : 0), d.r[1] + (d.horizontal ? 0 : m), d.horizontal ? 1 - 2 * m : 1, d.horizontal ? 1 : 1 - 2 * m); }
  const p = G.p; c.save(); c.translate(p.x, p.y); c.rotate(p.a); c.fillStyle = '#a3231a'; c.beginPath(); c.moveTo(.95, 0); c.lineTo(-.6, .6); c.lineTo(-.3, 0); c.lineTo(-.6, -.6); c.fill(); c.restore(); if (G.shift) { c.fillStyle = '#6a4d28'; c.font = 'italic .85px Georgia'; c.textAlign = 'left'; c.fillText(plan ? 'The corridors have moved. Your old lines are gone.' : '', 1, 33.75); }
}

/* ---------- puzzles ---------- */
const P = {
  clock(b) { let h = 11, m = 40; const NS = 'http://www.w3.org/2000/svg', s = document.createElementNS(NS, 'svg'); s.setAttribute('viewBox', '-100 -100 200 200'); s.setAttribute('class', 'clock'); s.innerHTML = '<circle r="97" fill="#7a5524"/><circle r="88" fill="#d9caa4"/>' + ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].map((n, i) => `<text transform="rotate(${i * 30}) translate(0 -66)" text-anchor="middle" font-size="16" fill="#1b130c" font-family="Georgia">${n}</text>`).join('') + '<path id="hh" d="M-4 10L0 -46L4 10z" fill="#15100c"/><path id="mh" d="M-3 14L0 -72L3 14z" fill="#15100c"/><circle r="6" fill="#7a5524"/>'; const draw = () => { s.querySelector('#hh').setAttribute('transform', `rotate(${(h % 12 + m / 60) * 30})`); s.querySelector('#mh').setAttribute('transform', `rotate(${m * 6})`); hl.textContent = 'Hour'; ml.textContent = 'Minute'; A.lock(); }, hl = el('b'), ml = el('b'), bt = (t, f, l) => { const q = el('button', { textContent: t, onclick() { f(); draw(); } }); q.setAttribute('aria-label', l); return q; };
    b.append(s, el('div', { className: 'steps' }, el('div', {}, bt('−', () => h = (h + 11) % 12, 'Hour back'), hl, bt('+', () => h = (h + 1) % 12, 'Hour forward')), el('div', {}, bt('−', () => m = (m + 55) % 60, 'Minute back'), ml, bt('+', () => m = (m + 5) % 60, 'Minute forward'))), el('button', { className: 'main', id: 'clockOk', textContent: 'Let go of the hands', onclick: () => solve.clock(h, m) ? close() : hint('Tick. Tick. Nothing. It is not that hour.') })); draw(); return ['The library clock', 'It runs, but the hands move freely. Somebody sets it often.']; },
  piano(b) { const got = [], k = el('div', { className: 'keys' }); for (const n of ['C', 'D', 'E', 'F', 'G', 'A', 'B', 'c']) { const q = el('button', { textContent: n.toUpperCase() }); q.dataset.n = n; q.onclick = () => { A.note(n); q.classList.add('down'); setTimeout(() => q.classList.remove('down'), 160); got.push(n); if (got.length >= 5 && solve.piano(got)) setTimeout(() => { close(); A.song(.2); }, 700); else if (got.length % 5 === 0) hint('The house listens. That is not the song.'); }; k.append(q); } b.append(k); const has = G.items.has('sheet'); return ['The piano', has ? 'The Finding Song stands on the music rest: E – G – A – G – D.' : 'An old upright, perfectly in tune. You do not know what to play.']; },
  safe(b) { const d = [0, 0, 0, 0], w = el('div', { className: 'dials' }); d.forEach((_, i) => { const n = el('b', { textContent: 0 }), t = k => () => { d[i] = (d[i] + k + 10) % 10; n.textContent = d[i]; A.click(); }, u = el('button', { textContent: '▲', onclick: t(1) }), v = el('button', { textContent: '▼', onclick: t(-1) }); u.setAttribute('aria-label', `Digit ${i + 1} up`); v.setAttribute('aria-label', `Digit ${i + 1} down`); w.append(el('div', {}, u, n, v)); }); b.append(w, el('button', { className: 'main', id: 'safeOk', textContent: 'Turn the handle', onclick: () => solve.safe(d.join('')) ? close() : hint('It does not move. The Captain would laugh.') })); return ["The Captain's safe", 'Four digits. Polished by one thumb.']; },
  oath(b) { const ans = [-1, -1, -1, -1], w = el('div', { className: 'oath' }); OATH.forEach((q, i) => { const ord = [0, 1, 2, 3].sort((x, y) => (x * 7 + i * 5 + G.seed) % 11 - (y * 7 + i * 5 + G.seed) % 11), t = el('button', { textContent: '…' }); let k = -1; t.onclick = () => { k = (k + 1) % 4; ans[i] = ord[k]; t.textContent = q.o[ord[k]]; A.paper(); }; w.append(el('div', {}, q.q, t)); }); b.append(w, el('button', { className: 'main', id: 'oathOk', textContent: 'Write it down', onclick: () => ans.includes(-1) ? hint('The page is not complete yet.') : solve.oath(ans) ? openPuzzle('choice') : close() })); return ['The unfinished page', 'The ink runs when you hesitate. Tap a line to change it. You need the truth, not a guess.']; },
  choice(b) { b.append(el('button', { className: 'main', id: 'release', textContent: '"Everyone is safe. You can go."', onclick() { only(null); setPause(false); solve.choice('release'); } }), el('button', { className: 'main', id: 'stay', textContent: '"Everyone is safe. You can stay, if you want to."', onclick() { only(null); setPause(false); solve.choice('stay'); } })); return ['He is listening', 'Behind the stone the breathing has stopped. You came in from outside. You are the one who can tell him.']; }
};
const hint = t => { $('puzzle').querySelector('.hint').textContent = t; };
function openPuzzle(id) { const b = $('puzzle').querySelector('.body'); b.replaceChildren(); const [t, h] = P[id](b); $('puzzle').querySelector('h2').textContent = t; hint(h); show('puzzle'); }

/* ---------- arrow buttons for touch: each finger holds one button and may slide to another ---------- */
const pad = $('pad'), held = new Map();
let running = false;
const padKey = e => { const b = document.elementFromPoint(e.clientX, e.clientY)?.closest('#pad button'); return b ? b.dataset.k : ''; };
const showPad = () => { const on = new Set(held.values()); for (const b of pad.children) if (b.dataset.k !== 'run') b.classList.toggle('held', on.has(b.dataset.k)); };
const letGo = () => { if (!held.size) return; held.clear(); stick.mx = stick.my = 0; showPad(); };
pad.addEventListener('pointerdown', e => { const k = padKey(e); e.preventDefault(); if (!k || !playing()) return; if (k === 'run') { running = !running; pad.querySelector('[data-k=run]').setAttribute('aria-pressed', running); return; } pad.setPointerCapture(e.pointerId); held.set(e.pointerId, k); showPad(); });
pad.addEventListener('pointermove', e => { if (!held.has(e.pointerId)) return; const k = padKey(e); held.set(e.pointerId, k === 'run' ? '' : k); showPad(); });
for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) pad.addEventListener(n, e => { if (held.delete(e.pointerId)) { if (!held.size) stick.mx = stick.my = 0; showPad(); } });
function padTick(dt, play) {
  if (!held.size) return; if (!play) return letGo(); const on = new Set(held.values()), fwd = on.has('up') - on.has('down');
  stick.mx = 0; stick.my = -fwd * (running && fwd > 0 ? 1 : .92); look.yaw += (on.has('right') - on.has('left')) * dt * 1.9; // above .93 the rules see running
}

/* ---------- per frame ---------- */
export function tick(dt) {
  if (lineT > 0 && (lineT -= dt) <= 0) $('line').className = ''; const play = G.state === 'PLAYING' && !G.paused; view.target = play && G.shiftT <= 0 ? nearest(look.yaw) : null; const t = view.target ? view.target.label() : ''; if (t !== last) { last = t; $('prompt').className = t ? 'on' : ''; if (t) $('prompt').lastElementChild.textContent = t; $('tUse').hidden = !t; }
  padTick(dt, play); if (edge && !document.pointerLockElement && play && !touch()) look.yaw += edge * dt * 2.4;
}
export function aimPoint() { const d = look.pitch < -.06 ? Math.min(12, 1.62 / Math.tan(-look.pitch)) : 12; return { x: G.p.x + Math.cos(look.yaw) * d, y: G.p.y + Math.sin(look.yaw) * d }; }
export const turn = (dx, dy) => { const c = Math.cos(look.yaw), s = Math.sin(look.yaw); return [-dy * c - dx * s, -dy * s + dx * c]; };
const playing = () => G.state === 'PLAYING' && !G.paused, rotate = (dx, dy, k) => { look.yaw += dx * k; look.pitch = clamp(look.pitch - dy * k, -1.25, .6); }, use = () => { if (playing() && view.target) view.target.use(); };

addEventListener('keydown', e => {
  if (['Space', 'Tab', 'ArrowUp', 'ArrowDown'].includes(e.code) && playing()) e.preventDefault(); if (e.repeat) return;
  if (e.code === 'Escape' || e.code === 'KeyP') { if (open === 'pause' || ['reader', 'bag', 'puzzle'].includes(open)) close(); else setPause(true); return; }
  if (!playing()) { if (open === 'bag' && (e.code === 'Tab' || e.code === 'KeyM' || e.code === 'KeyI')) { e.preventDefault(); close(); } else if (open === 'reader' && e.code === 'KeyE') close(); else if (open === 'pause' && e.code === 'Enter') close(); return; }
  keys[e.code] = true; ({ KeyE: use, Enter: use, KeyF: toggleLamp, Digit1: toggleLighter, KeyH: heal, Tab: () => openBag('items'), KeyI: () => openBag('items'), KeyN: () => openBag('notes'), KeyM: () => openBag('map') })[e.code]?.();
});
addEventListener('keyup', e => { keys[e.code] = false; });
addEventListener('blur', () => { if (playing()) setPause(true); }); document.addEventListener('visibilitychange', () => { if (document.hidden && playing()) setPause(true); });
document.addEventListener('pointerlockchange', () => { const l = !!document.pointerLockElement; if (hadLock && !l && playing()) setPause(true); hadLock = l; });
addEventListener('contextmenu', e => e.preventDefault());
addEventListener('mousemove', e => { if (touch() || !playing()) return; rotate(e.movementX, e.movementY, .0023); const x = e.clientX / innerWidth; edge = x < .05 ? -1 : x > .95 ? 1 : 0; });
cv.addEventListener('mousedown', e => { if (!playing() || touch()) return; if (!document.pointerLockElement) { lock(); if (hadLock) return; } if (e.button === 0) shoot(); if (e.button === 2) toggleLamp(); });
for (const b of document.querySelectorAll('.close')) b.onclick = close; $('pause').onclick = close; for (const b of document.querySelectorAll('[data-tab]')) b.onclick = () => openBag(b.dataset.tab);
export function ready() { const go = s => () => { start(s && lastSave()); lock(); }, sv = !!lastSave(); $('loading').hidden = true; $('new').hidden = $('new').disabled = false; $('new').textContent = sv ? 'New game' : 'Open the door'; $('new').onclick = $('fresh').onclick = $('back').onclick = go(false); $('continue').hidden = !sv; $('continue').onclick = $('again').onclick = go(true); }
if (matchMedia('(pointer:coarse)').matches) B.classList.add('touch'); const T = {};
cv.addEventListener('touchstart', e => { B.classList.add('touch'); e.preventDefault(); for (const t of e.changedTouches) T[t.identifier] = { x: t.clientX, y: t.clientY, left: t.clientX < innerWidth / 2 }; }, { passive: false });
cv.addEventListener('touchmove', e => { e.preventDefault(); for (const t of e.changedTouches) { const o = T[t.identifier]; if (!o) continue; const dx = t.clientX - o.x, dy = t.clientY - o.y; if (o.left) { const l = Math.hypot(dx, dy), k = Math.min(1, l / 64) / (l || 1); stick.mx = dx * k; stick.my = dy * k; } else { if (playing()) rotate(dx, dy, .0062); o.x = t.clientX; o.y = t.clientY; } } }, { passive: false });
for (const n of ['touchend', 'touchcancel']) cv.addEventListener(n, e => { for (const t of e.changedTouches) { if (T[t.identifier]?.left) stick.mx = stick.my = 0; delete T[t.identifier]; } });
$('buttons').addEventListener('pointerdown', e => { const k = e.target.dataset.k; if (!k || !playing()) return; e.preventDefault(); ({ use, lamp: toggleLamp, lighter: toggleLighter, shoot, bag: () => openBag('items'), crank: () => { stick.dyn = true; } })[k](); });
for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => { stick.dyn = false; });
