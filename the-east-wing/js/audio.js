// SOUND. Everything is synthesised; the listener turns with your view.
import { G, los, rnd } from './rules.js';
export const ear = { yaw: -Math.PI / 2 };
/* ============================================================
   5. AUDIO: alles gesynthetiseerd, HRTF voor binauraal effect
   ============================================================ */
export const A = {
  ctx: null,
  init() {
    if (this.ctx) return;
    const x = this.ctx = new AudioContext();
    this.master = x.createGain(); this.master.gain.value = .9;
    const lim = x.createDynamicsCompressor(); lim.threshold.value = -10; lim.ratio.value = 12; lim.attack.value = .002;
    this.master.connect(lim).connect(x.destination);
    this.amb = this.bus(1); this.sfx = this.bus(1); this.hart = this.bus(1);
    const b = this.noise = x.createBuffer(1, x.sampleRate * 2, x.sampleRate), d = b.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    // ambient_drone: 40-65 Hz met trage LFO
    const dg = this.drone = x.createGain(); dg.gain.value = 0; /* silence is the default; the drone means he is close */ dg.connect(this.amb);
    const lfo = x.createOscillator(), lg = x.createGain(); lfo.frequency.value = .06; lg.gain.value = 9; lfo.connect(lg); lfo.start();
    for (const f of [51, 52.3]) { const o = x.createOscillator(); o.frequency.value = f; lg.connect(o.frequency); o.connect(dg); o.start(); }
    // wind
    this.wind = this.loop(this.amb, 'bandpass', 320, 1.2, 0);
    // zoemen van de zaklamp
    const h = x.createOscillator(), hf = x.createBiquadFilter(); h.type = 'sawtooth'; h.frequency.value = 118; hf.type = 'bandpass'; hf.frequency.value = 1150; hf.Q.value = 3;
    this.hum = x.createGain(); this.hum.gain.value = 0; h.connect(hf).connect(this.hum).connect(this.amb); h.start();
    // dynamo
    const dy = this.dynOsc = x.createOscillator(), df = x.createBiquadFilter(); dy.type = 'sawtooth'; dy.frequency.value = 90; df.type = 'bandpass'; df.frequency.value = 800; df.Q.value = 2;
    this.dyn = x.createGain(); this.dyn.gain.value = 0; dy.connect(df).connect(this.dyn).connect(this.sfx); dy.start();
    this.brand = this.loop(this.sfx, 'highpass', 1800, .5, 0);
  },
  bus(v) { const g = this.ctx.createGain(); g.gain.value = v; g.connect(this.master); return g; },
  loop(to, type, f, q, vol) {
    const x = this.ctx, s = x.createBufferSource(), fl = x.createBiquadFilter(), g = x.createGain();
    s.buffer = this.noise; s.loop = true; fl.type = type; fl.frequency.value = f; fl.Q.value = q; g.gain.value = vol; s.connect(fl).connect(g).connect(to); s.start(); g.f = fl; return g;
  },
  set(p, v, t = .08) { p.setTargetAtTime(v, this.ctx.currentTime, t); },
  // Uitgang op een plek in de wereld; achter een muur klinkt het gedempt
  pos(x, y) {
    if (x === undefined) return this.sfx;
    const c = this.ctx, p = c.createPanner(), f = c.createBiquadFilter();
    p.panningModel = 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = 1.6; p.rolloffFactor = .9;
    const dx = x - G.p.x, dz = y - G.p.y;
    const c0 = Math.cos(ear.yaw), s0 = Math.sin(ear.yaw); // rechts en voren vanuit de kijkrichting
    p.positionX.value = dz * c0 - dx * s0; p.positionZ.value = -(dx * c0 + dz * s0) || .01;
    f.type = 'lowpass'; f.frequency.value = los(G.p.x, G.p.y, x, y) ? 16000 : 950;
    f.connect(p).connect(this.sfx); return f;
  },
  env(g, vol, a, d, t) { g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(Math.max(vol, .0002), t + a); g.gain.exponentialRampToValueAtTime(.0001, t + a + d); },
  tone(o) { // {type,f,f2,vol,a,d,at,out,filter,q}
    const x = this.ctx, t = x.currentTime + (o.at || 0), s = x.createOscillator(), g = x.createGain();
    s.type = o.type || 'sine'; s.frequency.setValueAtTime(o.f, t); if (o.f2) s.frequency.exponentialRampToValueAtTime(o.f2, t + (o.a || .005) + o.d);
    this.env(g, o.vol, o.a || .005, o.d, t); let n = s;
    if (o.filter) { const f = x.createBiquadFilter(); f.type = o.filter; f.frequency.value = o.ff; f.Q.value = o.q || 1; n = s.connect(f); }
    n.connect(g).connect(o.out || this.sfx); s.start(t); s.stop(t + (o.a || .005) + o.d + .05);
  },
  hiss(o) { // gefilterde ruis {type,f,f2,q,vol,a,d,at,out}
    const x = this.ctx, t = x.currentTime + (o.at || 0), s = x.createBufferSource(), f = x.createBiquadFilter(), g = x.createGain();
    s.buffer = this.noise; s.loop = true; f.type = o.type || 'bandpass'; f.frequency.setValueAtTime(o.f, t); if (o.f2) f.frequency.exponentialRampToValueAtTime(o.f2, t + (o.a || .004) + o.d); f.Q.value = o.q || 1;
    this.env(g, o.vol, o.a || .004, o.d, t); s.connect(f).connect(g).connect(o.out || this.sfx); s.start(t, rnd(1.5)); s.stop(t + (o.a || .004) + o.d + .05);
  },
  heartbeat(k) { for (const [at, v] of [[0, 1], [.16, .7]]) { this.tone({ f: 55, f2: 45, vol: k * v, a: .012, d: .16, at, out: this.hart }); this.tone({ f: 110, f2: 80, vol: k * v * .16, a: .008, d: .07, at, out: this.hart }); } },
  breath(k, inn, len) { this.hiss({ f: inn ? 700 : 1100, f2: inn ? 1500 : 480, q: 1.6, vol: k, a: len * .45, d: len * .5, out: this.hart }); },
  creak(x, y, v = .5) { const o = this.pos(x, y), f = rnd(70, 130); for (let i = 0; i < 2 + rnd(2); i++) this.tone({ type: 'sawtooth', f: f * rnd(.9, 1.3), f2: f * rnd(1.3, 2.1), vol: v, a: .06, d: rnd(.12, .4), at: i * rnd(.12, .22), filter: 'bandpass', ff: rnd(500, 1000), q: 7, out: o }); },
  drag(x, y) { const o = this.pos(x, y); this.hiss({ f: 380, f2: 210, q: 1.4, vol: .4, a: .25, d: .5, out: o }); },
  clatter(x, y) { const o = this.pos(x, y); let t = 0; for (let i = 0; i < 6; i++) { this.hiss({ f: rnd(1800, 3800), q: 5, vol: 1.5 * Math.pow(.62, i), d: .05, at: t, out: o }); t += .13 * Math.pow(.8, i) + rnd(.03); } },
  thud(x, y) { const o = this.pos(x, y); this.tone({ f: 120, f2: 50, vol: .8, d: .16, out: o }); this.hiss({ f: 500, q: 1, vol: .6, d: .08, out: o }); },
  twitch(x, y) { const o = this.pos(x, y); for (let i = 0; i < 4; i++) this.hiss({ f: rnd(900, 2200), q: 8, vol: .8, d: .03, at: i * .06 + rnd(.02), out: o }); this.tone({ type: 'sawtooth', f: 62, f2: 48, vol: .3, a: .05, d: .3, filter: 'lowpass', ff: 420, out: o }); },
  click() { this.hiss({ type: 'highpass', f: 4200, vol: .32, d: .018 }); this.hiss({ type: 'highpass', f: 2600, vol: .16, d: .014, at: .035 }); },
  foot: 0,
  step(run) { // a shoe on old boards: heel, then toe, never twice the same
    const v = (run ? 2.8 : 1.8) * rnd(.8, 1.15), side = this.ctx.createStereoPanner(), toe = run ? .055 : rnd(.085, .11), k = rnd(.9, 1.12); side.pan.value = (this.foot ^= 1) ? .16 : -.16; side.connect(this.sfx);
    this.hiss({ type: 'lowpass', f: 1500 * k, f2: 420, vol: .13 * v, a: .002, d: .035, out: side }); this.tone({ f: 172 * k, f2: 118, vol: .06 * v, a: .002, d: .05, out: side }); this.tone({ f: 415 * k, f2: 330, vol: .018 * v, a: .001, d: .03, out: side });
    this.hiss({ f: 1100 * k, f2: 700, q: .7, vol: .055 * v, a: .008, d: .045, at: toe, out: side }); if (rnd() < .05) this.creak(undefined, undefined, .05);
  },
  shriek(x, y) { const o = this.pos(x, y); for (const f of [410, 623, 871]) this.tone({ type: 'sawtooth', f, f2: f * 2.3, vol: .4, a: .04, d: .8, filter: 'bandpass', ff: 1900, q: 1.2, out: o }); this.hiss({ f: 2600, f2: 900, q: .8, vol: .9, a: .03, d: .8, out: o }); },
  puffAt(x, y) { this.hiss({ f: 800, f2: 180, vol: .5, a: .02, d: .3, out: this.pos(x, y) }); },
  doorMove(x, y, open) { const o = this.pos(x, y); for (let i = 0; i < 4; i++) this.tone({ type: 'sawtooth', f: rnd(90, 150), f2: rnd(130, 260), vol: .32, a: .05, d: .22, at: i * .13, filter: 'bandpass', ff: rnd(600, 1300), q: 8, out: o }); this.tone({ f: open ? 90 : 120, f2: 45, vol: open ? .3 : .8, d: .2, at: open ? 0 : .5, out: o }); },
  paper() { for (let i = 0; i < 3; i++) this.hiss({ f: rnd(2500, 5000), q: 1, vol: .12, a: .03, d: .09, at: i * .08 }); },
  stone() { this.hiss({ type: 'lowpass', f: 300, f2: 120, vol: .9, a: .2, d: 1.1 }); this.tone({ f: 60, f2: 34, vol: .8, d: .7, at: .9 }); },
  groan(k = .8) { for (const f of [41, 55, 63]) this.tone({ type: 'sawtooth', f, f2: f * rnd(.6, 1.5), vol: .5 * k, a: 1.1, d: 1.9, filter: 'lowpass', ff: 260 }); this.hiss({ type: 'lowpass', f: 180, f2: 90, vol: .8 * k, a: .9, d: 2 }); },
  note(n, at = 0, v = .3) { const f = { C: 261.6, D: 293.7, E: 329.6, F: 349.2, G: 392, A: 440, B: 493.9, c: 523.3 }[n]; for (const [m, k, d] of [[1, 1, 1.9], [2, .4, 1.2], [3, .16, .7], [4.02, .07, .4]]) this.tone({ f: f * m * 1.002, vol: v * k, a: .004, d, at }); this.hiss({ f: 1800, q: 2, vol: v * .12, d: .03, at }); },
  song(v = .3) { ['E', 'G', 'A', 'G', 'D'].forEach((n, i) => this.note(n, i * .62 + .1, v)); },
  chime() { for (let i = 0; i < 3; i++) for (const [m, k] of [[1, 1], [2.76, .5], [5.4, .22]]) this.tone({ f: 196 * m, vol: .3 * k, a: .004, d: 2.2 / m, at: i * .9 }); },
  end() { [[196, 0], [246.9, .4], [293.7, .8], [392, 1.4], [493.9, 2.2]].forEach(([f, at]) => { this.tone({ f, vol: .16, a: 1.4, d: 5, at }); this.tone({ f: f / 2, vol: .12, a: 1.8, d: 5, at }); }); },
  safe(k, dt) { this.safeT = (this.safeT ?? 1) - dt; if (!k) { this.safeT = Math.max(this.safeT, .6); return; } if (this.safeT > 0) return; this.safeN = ((this.safeN ?? -1) + 1) % 16; const n = ['E', null, 'G', null, 'A', null, 'G', null, 'D', null, null, null, 'E', 'D', 'C', null][this.safeN]; if (n) this.note(n, 0, .055); this.safeT = .62; }, // the Finding Song, played by the house
  scream(k = 1) { for (const f of [97, 311, 466, 698, 987]) this.tone({ type: 'sawtooth', f, f2: f * rnd(.5, 1.6), vol: .34 * k, a: .008, d: 1.3 }); this.hiss({ f: 1900, f2: 500, q: .5, vol: 1.2 * k, a: .005, d: 1.4 }); this.tone({ f: 70, f2: 28, vol: k, d: 1.2 }); },
  rat(x, y) { const o = this.pos(x, y); for (let i = 0; i < 3; i++) this.tone({ f: rnd(2500, 3300), f2: rnd(3400, 4300), vol: .13, d: .05, at: i * .11, out: o }); },
  knock(x, y) { const o = this.pos(x, y); for (let i = 0; i < 3; i++) this.tone({ f: 95, f2: 60, vol: 1, d: .14, at: i * .34, out: o }); },
  key() { for (let i = 0; i < 5; i++) this.tone({ type: 'triangle', f: rnd(2200, 4600), vol: .1, d: .18, at: i * .06 }); },
  lock() { this.hiss({ f: 1700, q: 6, vol: .45, d: .04 }); this.tone({ type: 'square', f: 210, f2: 120, vol: .06, d: .05 }); },
  door() { this.tone({ f: 80, f2: 38, vol: .9, d: .5 }); this.creak(undefined, undefined, .5); this.hiss({ f: 260, f2: 800, q: .6, vol: .3, a: .6, d: 2 }); },
  flint() { for (let i = 0; i < 2; i++) this.hiss({ type: 'highpass', f: 3500, vol: .3, d: .05, at: i * .16 }); this.hiss({ f: 500, f2: 300, vol: .18, a: .05, d: .3, at: .2 }); },
  puff() { this.hiss({ f: 900, f2: 200, vol: .3, a: .02, d: .25 }); },
  flare() { this.hiss({ f: 500, f2: 3500, q: .7, vol: 1, d: .5 }); this.tone({ f: 160, f2: 40, vol: .9, d: .25 }); },
  gust() { const g = this.wind.gain, t = this.ctx.currentTime; g.cancelScheduledValues(t); g.setTargetAtTime(.13, t, .5); g.setTargetAtTime(0, t + 1.8, .9); }
};
