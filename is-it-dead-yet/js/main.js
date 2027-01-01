/* Glue: rules <-> view, audio, HUD and input. */
import { createGame, CFG, TOOLS, ZONES, UPGRADES, RONDES, KAARSEN, KOM, BOUT } from './rules.js';
import { createView, K, KWALITEIT } from './scene.js';
import { Snd } from './audio.js';
/* progress is kept per player name, asked at the front door of the house */
const who=(()=>{try{return JSON.parse(localStorage.getItem('haunted-house'))?.player}catch{}})(),mine=k=>who?k+'@'+who:k;
const noteBest=(f,v)=>{try{const b=JSON.parse(localStorage.getItem('haunted-house')),p=b?.players?.[b.player];if(p&&v>(p.best?.[f]||0)){p.best={...p.best,[f]:v};localStorage.setItem('haunted-house',JSON.stringify(b))}}catch{}};

const $ = id => document.getElementById(id), coarse = matchMedia('(pointer:coarse)').matches, stil = matchMedia('(prefers-reduced-motion:reduce)').matches;
const store = { get(k) { try { return JSON.parse(localStorage.getItem(mine('is-it-dead-yet-' + k))) } catch { return null } }, set(k, v) { try { localStorage.setItem(mine('is-it-dead-yet-' + k), JSON.stringify(v)) } catch {} }, del(k) { try { localStorage.removeItem(mine('is-it-dead-yet-' + k)) } catch {} } };
const gt = n => (n < 0 ? '−' : '') + Math.abs(n), li = a => a.map(x => `<li>${x}</li>`).join('');
let view, coach = 0, zag = {};

/* ---------- hooks: everything the rules can ask of the outside world ---------- */
const game = createGame({
  snd: (n, ...a) => Snd[n]?.(...a),
  log(t) { $('log').textContent = t || '' },
  obs(l) { $('waar').innerHTML = l.length ? li(l) : '<li>Nothing examined yet.</li>'; if (coach === 1 && l.length) { coach = 2; setTimeout(() => coach === 2 && $('log').append(' Seen enough? Stamp.'), 0) } },
  hud, dag: notities, tool(id) { for (const b of $('tools').children) b.setAttribute('aria-pressed', b.dataset.t === id) },
  state(n) { schermen(n); if (n === 'DAY_SUMMARY') rapport(); if (n === 'GAME_OVER') einde() },
  lichaam(s) { $('naam').textContent = s.naam; $('verhaal').textContent = s.verhaal; const r = game.G.ronde; if (r !== 'A') { roep(RONDES[r].naam, 0, -120, '#ffd9a0') } hud() },
  roep, stof: (x, y, k, n) => view.stofwolk(x, y, n), munten: () => view.munten(), schud(n) { view.schud(n); if (n === 9) { const s = game.G.s; view.klap(); view.stempel(s.naam, { levend: s.oordeel, x: game.G.zegelX || 0 }) } },
  geest: () => view.geest(), kaars: (i, a) => view.kaars(i, a), plens: l => view.plens(l), drup() { Snd.drup(); view.drup() }, bout: () => view.boutLos(), mis: x => view.mis(x), fout: hud,
  bewaar: v => store.set('save', v), wis: () => store.del('save')
});
const { G, P, M, golf } = game;

function roep(t, x, y, kl = '#fff1d2') { if (!view) return; const p = view.naarScherm(Math.max(-130, Math.min(130, x)), Math.max(-205, y), .34), e = document.createElement('span'); e.textContent = t; e.style.cssText = `left:${Math.max(70, Math.min(innerWidth - 70, p.x))}px;top:${p.y}px;color:${kl}`; e.onanimationend = () => e.remove(); $('teksten').append(e) }
function hud() { $('dag').textContent = 'Day ' + G.day; $('goud').textContent = gt(G.goud); [...$('fouten').children].forEach((e, i) => e.classList.toggle('weg', i >= CFG.levens - G.fouten)); $('fouten').setAttribute('aria-label', G.fouten + ' of 3 mistakes') }
function notities() { const n = game.notities(); $('regelkop').textContent = 'Rules for day ' + G.day; $('regels').innerHTML = li(n.regels); $('gids').innerHTML = li(n.gids.map(([a, b]) => `<b>${a}:</b> ${b}`)); $('tarief').innerHTML = li([...n.tarief, 'Wrong verdict or poked to death: one seal lost. Three and you are out.']); $('rondes').innerHTML = li(Object.entries(RONDES).filter(([k]) => k !== 'A').map(([, r]) => `<b>${r.naam}:</b> ${r.tip}`)) }
function schermen(n) { $('menu').hidden = n !== 'MENU'; $('rapport').hidden = n !== 'DAY_SUMMARY'; $('einde').hidden = n !== 'GAME_OVER'; $('app').inert = n !== 'PLAYING'; blok(false) }
function blok(o) { $('blok').classList.toggle('open', o); $('blok').inert = !o; G.pauze = o; P.neer = P.toets = false; G.trekt = null }

/* ---------- report, shop, game over ---------- */
const post = (n, t, b) => n ? `<div class="post"><span>${n} × ${t}</span><b class="${b < 0 ? 'min' : 'plus'}">${b < 0 ? '−' : '+'}${Math.abs(n * b)}</b></div>` : '';
function rapport() {
  const d = G.d, w = G.goud - d.start, kop = d.moord ? 'The poker had a busy day' : d.begraven ? 'Something is knocking at the graveyard' : d.herberg ? 'The tavern complains about the smell' : d.juist ? 'A tidy day, by your standards' : 'Nobody knows what you did today', over = CFG.levens - G.fouten;
  $('rapportvel').innerHTML = `<h2>${kop}</h2><p>Report for day ${G.day}. ${over} ${over === 1 ? 'seal' : 'seals'} left.</p><div style="margin-top:12px">${post(d.juist, 'correct verdict', CFG.goed)}${post(d.snel, 'speed bonus', CFG.snel)}${post(d.begraven, 'buried alive', CFG.levendBegraven)}${post(d.herberg, 'corpse in the tavern', CFG.lijkInHerberg)}${post(d.moord, 'poked to death', CFG.doodGeprikt)}${post(d.beten, 'bitten by the undead', CFG.beet)}<div class="post"><span>Today’s result</span><b class="${w < 0 ? 'min' : 'plus'}">${w < 0 ? '−' : '+'}${Math.abs(w)}</b></div><div class="post tot"><span>In your purse</span><b id="beurs"></b></div></div><h3>The pedlar</h3><div id="winkel"></div><div class="rij"><button class="knop" id="door">Start day ${G.day + 1}</button></div>`;
  $('door').onclick = () => game.volgendeDag(); $('winkel').onclick = e => { const b = e.target.closest('button'); if (b && game.koop(b.dataset.u)) { winkel(); uitrusting() } }; winkel(); $('rapport').scrollTop = 0;
}
function winkel() { $('beurs').textContent = gt(G.goud) + ' gold'; $('winkel').innerHTML = UPGRADES.map(u => `<button class="koop" data-u="${u.id}" ${G.up[u.id] || G.goud < u.prijs ? 'disabled' : ''}><b>${u.naam}</b><small>${u.uitleg}</small><i>${G.up[u.id] ? 'Bought' : u.prijs + ' gold'}</i></button>`).join('') }
function einde() {
  const t = G.tot, oud = store.get('best'), rec = !oud || G.score > oud.score; if (rec) { store.set('best', { score: G.score, dag: G.day }); noteBest('is-it-dead-yet', G.score); }
  const kop = t.moord >= 2 ? 'You were the plague' : t.begraven >= 2 ? 'Too much knocking' : t.herberg >= 2 ? 'The tavern is a graveyard' : 'Three seals broken';
  $('eindvel').innerHTML = `<h2>${kop}</h2><p>The mayor is looking for a new coroner. Tonight it is your turn on the table.</p><div style="margin-top:12px">${[['Days survived', G.day], ['Correct verdicts', t.juist], ['Buried alive', t.begraven], ['Corpses in the tavern', t.herberg], ['Poked to death', t.moord], ['Times bitten', t.beten]].map(([a, b]) => `<div class="post"><span>${a}</span><b>${b}</b></div>`).join('')}<div class="post tot"><span>Score</span><b>${gt(G.score)} gold earned</b></div></div><p style="margin-top:8px">${rec ? 'A new record.' : `Your record is ${gt(oud.score)}, on day ${oud.dag}.`}</p><div class="rij"><button class="knop" id="opnieuw">Play again</button><button class="knop stil" id="naarMenu">Menu</button><a class="huis" href="../#west-wing">Back to the house</a></div>`;
  $('opnieuw').onclick = begin; $('naarMenu').onclick = () => { game.setState('MENU'); menu() }; hud();
}
function menu() { const v = store.get('save'), b = store.get('best'); $('verder').hidden = !v; if (v) $('verder').textContent = 'Continue with day ' + v.day; $('record').textContent = b ? `Record: ${gt(b.score)} gold, day ${b.dag}` : coarse ? 'With sound on you can really hear the heartbeats.' : 'Keys: 1 to 4 pick a tool, Space uses it, D dead, A alive, K candle, W water.' }
function begin() { Snd.init(); coach = 1; game.nieuwSpel(); uitrusting() }
function uitrusting() { view.zetTools(G.up); for (const [t, u] of [['feather', 'veer'], ['mirror', 'spiegel'], ['horn', 'hoorn'], ['poker', 'pook']]) $('t_' + t).firstChild.src = view.icoon(t, !!G.up[u]) }

/* ---------- input ---------- */
const cv = $('c'), sleep = { dx: 0, dy: 0, x: 0, y: 0 };
function plek(e) { const op = e.pointerType === 'touch' ? 30 : 0, p = view.naarRegels(e.clientX, e.clientY - op); if (!p) return; P.dx += Math.hypot(p.x - P.x, p.y - P.y); P.x = p.x; P.y = p.y }
const dichtbij = (e, x, y, h) => { const p = view.naarScherm(x, y, h); return Math.hypot(p.x - e.clientX, p.y - e.clientY) };
cv.addEventListener('pointerdown', e => {
  if (e.button || !e.isPrimary || G.state !== 'PLAYING' || G.pauze || !G.s) return; Snd.init(); try { cv.setPointerCapture(e.pointerId) } catch {}
  if (G.slinger) return game.laatVallen();
  if (G.bout && dichtbij(e, BOUT.x, BOUT.y, .36) < Math.max(64, innerHeight * .1)) { G.trekt = 'hand'; Object.assign(sleep, { dx: 0, dy: 0, x: e.clientX, y: e.clientY }); return }
  let i = -1, bd = 58; KAARSEN.forEach((k, n) => { const d = dichtbij(e, k.x, k.y, .13); if (d < bd && !G.kaars[n]) { bd = d; i = n } }); if (i >= 0 && game.ontsteek(i)) return;
  if (dichtbij(e, KOM.x, KOM.y, .04) < 58 && game.leegKom()) return;
  plek(e); P.dx = 0; P.neer = true; if (G.tool === 'poker') game.prik();
});
cv.addEventListener('pointermove', e => { if (!e.isPrimary || !view) return; if (G.trekt === 'hand') { sleep.dx += e.clientX - sleep.x; sleep.dy += e.clientY - sleep.y; sleep.x = e.clientX; sleep.y = e.clientY } else plek(e) });
for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) cv.addEventListener(n, e => { if (e.isPrimary) { P.neer = false; if (G.trekt === 'hand') G.trekt = null } });
cv.addEventListener('contextmenu', e => e.preventDefault());
addEventListener('keydown', e => {
  if (e.key === 'Escape' && $('blok').classList.contains('open')) return blok(false); if (G.state !== 'PLAYING' || G.pauze || e.ctrlKey || e.metaKey || e.altKey) return; const k = e.key.toLowerCase();
  if (e.code === 'Space') { e.preventDefault(); if (e.repeat) return; Snd.init(); if (G.slinger) return game.laatVallen(); if (G.bout) { G.trekt = 'toets'; return } const z = ZONES[game.zoneVan(G.tool)] || { x: 20, y: -20 }; P.x = z.x + game.lx(); P.y = z.y; P.toets = true; if (G.tool === 'poker') game.prik(); return }
  if (e.repeat) return; Snd.init(); if ('1234'.includes(k)) game.kiesTool(TOOLS[k - 1].id); else if (k === 'd') game.oordeel(false); else if (k === 'a' || k === 'l') game.oordeel(true); else if (k === 'k') game.ontsteek(G.kaars.indexOf(0)); else if (k === 'w') game.leegKom();
});
addEventListener('keyup', e => { if (e.code === 'Space') { if (G.state === 'PLAYING') e.preventDefault(); P.toets = false; if (G.trekt === 'toets') G.trekt = null } });
document.addEventListener('visibilitychange', () => { wacht = 1.5; P.neer = P.toets = false; G.trekt = null; if (Snd.ctx) document.hidden ? Snd.ctx.suspend() : Snd.ctx.resume() });
$('sDood').onclick = () => game.oordeel(false); $('sLeeft').onclick = () => game.oordeel(true); $('bNotes').onclick = () => blok(true); $('dicht').onclick = () => blok(false);
$('bGeluid').onclick = () => { Snd.init(); Snd.schakel(); $('golfjes').setAttribute('d', Snd.aan ? 'M16.5 8.5q3 3.5 0 7M19 5.5q5.5 6.5 0 13' : 'M17 9l5 6M22 9l-5 6'); $('bGeluid').setAttribute('aria-pressed', Snd.aan) };
addEventListener('pointerdown', e => { if ($('blok').classList.contains('open') && !$('blok').contains(e.target)) blok(false) }, true);
$('nieuw').onclick = begin; $('verder').onclick = () => { const v = store.get('save'); if (!v) return begin(); Snd.init(); game.hervat(v); uitrusting() };
$('tools').innerHTML = TOOLS.map((t, i) => `<button class="tool" id="t_${t.id}" data-t="${t.id}" aria-pressed="false" title="Key ${i + 1}"><img alt="">${t.naam}</button>`).join(''); $('tools').onclick = e => { const b = e.target.closest('button'); if (b) game.kiesTool(b.dataset.t) };

/* ---------- heartbeat strip ---------- */
const gc = $('golf').getContext('2d');
function strook() {
  const aan = G.state === 'PLAYING' && G.tool === 'horn' && G.actief && !G.raak?.pech; $('golf').hidden = !aan; if (!aan) return; const w = 560, h = 110; gc.fillStyle = '#e6d2a2'; gc.fillRect(0, 0, w, h); gc.strokeStyle = '#a8824a55'; gc.lineWidth = 1.5; gc.beginPath(); for (let x = 28; x < w; x += 56) { gc.moveTo(x, 0); gc.lineTo(x, h) } gc.moveTo(0, h * .58); gc.lineTo(w, h * .58); gc.stroke();
  gc.strokeStyle = '#8d1712'; gc.lineWidth = 5; gc.lineJoin = 'round'; gc.beginPath(); golf.forEach((v, i) => { const x = 8 + i / 149 * (w - 24), y = h * .58 - v * 56; i ? gc.lineTo(x, y) : gc.moveTo(x, y) }); gc.stroke(); gc.fillStyle = '#8d1712'; gc.beginPath(); gc.arc(w - 16, h * .58 - golf[149] * 56, 7, 0, 7); gc.fill();
}

/* ---------- loop and automatic quality ---------- */
let t = 0, last = 0, som = 0, n = 0, wacht = 1.5; const doel = coarse ? 1000 / 30 : 1000 / 60;
export function stapje(dt) {
  if (!G.pauze) { t += dt; demo.t += dt; demo.ogen = demo.t % 6 > 4.4 ? 1 : 0;
    if (G.trekt === 'hand') { const L = innerHeight * .26; game.trek(-sleep.dy / L, sleep.dx / L, dt); sleep.dx = sleep.dy = 0 }
    if (G.state === 'PLAYING') { Snd.feest(G.tool === 'horn' && G.actief); game.speel(dt); $('kaars').firstChild.style.transform = `scaleX(${G.tijd / G.dagDuur})`; $('kaars').classList.toggle('laat', G.tijd < 15); $('stempels').classList.toggle('mik', !!G.slinger); $('wie').style.opacity = G.s && G.s.t > 4 ? .0 : 1; strook() }
    view.update(dt, t, game) }
}
function kwaliteit(ms) { // drop one level when the average over a second and a half misses the target clearly
  if (document.hidden) { wacht = 1; return } ms = Math.min(ms, 400); if (wacht > 0) { wacht -= ms / 1000; som = n = 0; return } som += ms; if (++n && som > 1500) { const g = som / n; som = n = 0; if (g > doel * 1.22 && view.niveau > 0) { view.niveau -= g > doel * 3 ? 2 : 1; wacht = 1.2 } }
}
function lus(nu) { const ms = nu - last; last = nu; if (!api.stil) { stapje(Math.min(.05, ms / 1000 || 0)); view.render(); if (!api.vast) kwaliteit(ms) } requestAnimationFrame(lus) }
function maat() { const r = $('onder').getBoundingClientRect(), h = innerHeight; view.maat(innerWidth, h, { b: Math.min(.2, 74 / h), o: Math.min(.42, (r.height - 18) / h) }) }
const demo = game.maakLichaam('actor', true); Object.assign(demo, { fase: 'tafel', t: 5, naam: 'Osbert Backwards' }); Object.assign(demo.look, { huid: '#cfa283', kleed: 'nar', hoed: 'nar', kleur: '#7a2a22', kleur2: '#c39a45', broek: '#3c2c20', dik: 1 });
export const api = { game, get view() { return view }, stapje, stil: false, vast: false, KWALITEIT, Snd }; window.spel = api;

const fasen = 15; let af = 0; const vraag = new URLSearchParams(location.search).get('q');
try {
  view = await createView(cv, { hi: !coarse, stap: () => { $('laadbalk').firstChild.style.width = ++af / fasen * 100 + '%'; return new Promise(r => setTimeout(r)) } });
  view.zet({ zegelX: game.zegelX, demo, stil }); await document.fonts.ready; await Promise.all(['700 40px "Grenze Gotisch"', '600 20px "Grenze"'].map(f => document.fonts.load(f)));
  if (vraag) { api.vast = true } view.niveau = vraag ? +vraag : coarse ? 1 : 2; addEventListener('resize', maat); game.kiesTool('horn'); hud(); notities(); uitrusting(); maat(); view.update(.016, 0, game); await view.voorbereiden(); view.render(); $('laadtekst').hidden = $('laadbalk').hidden = true; $('start').hidden = false; menu(); document.body.classList.remove('laden'); requestAnimationFrame(q => { last = q; requestAnimationFrame(lus) }); api.klaar = true;
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); $('laadtekst').hidden = false; $('laadtekst').textContent = 'The graphics card gave up. Reload the page.'; if (G.state === 'PLAYING') blok(true) });
} catch (e) { console.error(e); $('laadtekst').textContent = 'This game needs WebGL 2, which does not work here: ' + e.message }
