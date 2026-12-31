// START: loads materials, connects rules, sound, screen and picture, and guards the frame rate.
import * as rules from './rules.js';
import { A, ear } from './audio.js';
import { makeMaterials } from './textures.js';
import { createWorld, QUALITY } from './world.js';
import * as ui from './ui.js';
const { G, connect, step } = rules, $ = id => document.getElementById(id), par = new URLSearchParams(location.search), tick = () => new Promise(r => setTimeout(r, 0));
const STEPS = [[0, 'Finding a candle'], [.14, 'Looking for the matches'], [.3, 'The first match breaks'], [.42, 'Lighting the candle'], [.6, 'Listening at the door'], [.76, 'Finding your courage'], [.93, 'Reaching for the handle']];
function loading(k) { const p = Math.round(k * 100); $('loadText').textContent = STEPS.findLast(s => k >= s[0])[1]; $('loadBar').setAttribute('aria-valuenow', p); $('loadBar').firstElementChild.style.transform = `scaleX(${k})`; $('loading').classList.toggle('lit', k >= .42); return tick(); }
async function boot() {
  await loading(.03);
  const M = await makeMaterials(k => loading(.05 + k * .7)); await loading(.78);
  let world = null; const onEvent = (ev, v) => { if (ev === 'world') world.rebuild(); else if (ev === 'door') world.door(v); else if (ev === 'gust') world.gust(); else ui.onEvent(ev, v); };
  connect({ A, say: ui.say, onState: ui.onState, onEvent, aimPoint: ui.aimPoint, turn: ui.turn }); rules.newWorld(); rules.setDoor('hall', true, true); G.doors.hall.swing = 1; world = createWorld($('game'), M); world.rebuild();
  let level = par.has('q') ? +par.get('q') : matchMedia('(pointer:coarse)').matches ? 2 : 1; const fit = () => world.resize(innerWidth, innerHeight); world.setQuality(level); fit(); addEventListener('resize', fit); await loading(.94); await world.warm(); await loading(1); ui.view.thumbs = world.thumbs(); ui.ready();
  $('game').addEventListener('webglcontextlost', e => { e.preventDefault(); $('error').textContent = 'The graphics card stopped. Please reload the page.'; $('error').hidden = false; });
  const goal = matchMedia('(pointer:coarse)').matches ? 1000 / 30 : 1000 / 60; let sum = 0, n = 0, slow = 0; // quality drops by itself: 60 fps on desktop, 30 on phones
  const watch = ms => { if (par.has('q')) return; sum += Math.min(ms, 1500); if (++n < 45 && (sum < 3000 || n < 3)) return; const avg = sum / n; sum = n = 0; slow = avg > goal * 1.22 ? slow + 1 : 0; if (slow >= 2 && level < QUALITY.length - 1) { level = Math.min(QUALITY.length - 1, level + (avg > goal * 2.5 ? 2 : 1)); slow = -2; world.setQuality(level); } };
  let last = performance.now(), T = 0; const run = dt => { T += dt; ear.yaw = ui.look.yaw; ui.tick(G.paused ? 0 : dt); if (G.paused) return; step(dt, ui.onEnd); if (['DIED'].includes(G.state) || G.ended) return; world.sync(dt, ui.look, T, ui.view.target); world.draw(); };
  const frame = now => { const ms = now - last; last = now; if (!par.has('still')) { run(Math.min(.04, ms / 1000)); if (!G.paused && !document.hidden) watch(ms); } requestAnimationFrame(frame); }; requestAnimationFrame(frame);
  if (par.has('test')) window.T = { G, A, world, ui, run, rules, level: () => level };
}
boot().catch(e => { console.error(e); $('loading').hidden = true; $('error').textContent = /webgl/i.test(e.message) ? 'This browser does not support WebGL 2, and this game needs it.' : 'Loading failed. Please reload the page.'; $('error').hidden = false; });
