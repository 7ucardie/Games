// Alle materialen: per oppervlak een kleur-, normaal- en ruwheidskaart uit dezelfde hoogtefunctie.
import * as THREE from 'three';
import * as LOBBY from './family/textures.js';

const perm = new Uint8Array(512); { let s = 1337; const p = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { s = (s * 16807) % 2147483647; const j = s % (i + 1); [p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) perm[i] = p[i & 255]; }
const hash = (x, y, k = 0) => perm[(perm[(x + k * 17) & 255] + y) & 255] / 255;
const sm = t => t * t * (3 - 2 * t), mix = (a, b, t) => a + (b - a) * t, cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const step = (a, b, x) => sm(cl((x - a) / (b - a)));
function noise(x, y, px, py = px, k = 0) { // tegelbaar met periode px, py
  const xi = Math.floor(x), yi = Math.floor(y), u = sm(x - xi), v = sm(y - yi), m = (a, b) => ((a % b) + b) % b;
  const x0 = m(xi, px), x1 = m(xi + 1, px), y0 = m(yi, py), y1 = m(yi + 1, py);
  return mix(mix(hash(x0, y0, k), hash(x1, y0, k), u), mix(hash(x0, y1, k), hash(x1, y1, k), u), v);
}
function fbm(u, v, p, oct = 4, k = 0) { let s = 0, a = .5; for (let i = 0; i < oct; i++) { s += a * noise(u * p, v * p, p, p, k + i); p *= 2; a *= .5; } return s / (1 - Math.pow(.5, oct)); }
const crack = (u, v, p, k) => 1 - step(0, .035, Math.abs(fbm(u, v, p, 4, k) - .5));
const scratch = (u, v, k) => step(.86, .97, noise(u * 5 + v * 3, (v * 90 + u * 14), 8, 104, k)) * step(.55, .7, noise(u * 6, v * 6, 6, 6, k + 3));

function build(size, tile, bump, f, extra = {}) {
  const n = size * size, H = new Float32Array(n), C = new Uint8ClampedArray(n * 4), N = new Uint8ClampedArray(n * 4), R = new Uint8ClampedArray(n * 4), o = { r: 0, g: 0, b: 0, h: 0, k: .7 };
  for (let y = 0, i = 0; y < size; y++) for (let x = 0; x < size; x++, i++) {
    f(x / size, y / size, o); H[i] = o.h; C[i * 4] = o.r * 255; C[i * 4 + 1] = o.g * 255; C[i * 4 + 2] = o.b * 255; C[i * 4 + 3] = 255; R[i * 4 + 1] = cl(o.k, .04, 1) * 255; R[i * 4 + 2] = 255; R[i * 4 + 3] = 255;
  }
  const s = bump * size / tile / 100;
  for (let y = 0, i = 0; y < size; y++) for (let x = 0; x < size; x++, i++) {
    const l = y * size + (x + size - 1) % size, r = y * size + (x + 1) % size, u = ((y + size - 1) % size) * size + x, d = ((y + 1) % size) * size + x;
    const nx = (H[l] - H[r]) * s, ny = (H[u] - H[d]) * s, q = 127.5 / Math.sqrt(nx * nx + ny * ny + 1);
    N[i * 4] = nx * q + 127.5; N[i * 4 + 1] = ny * q + 127.5; N[i * 4 + 2] = q + 127.5; N[i * 4 + 3] = 255;
  }
  const t = (d, srgb) => { const q = new THREE.DataTexture(new Uint8Array(d.buffer), size, size); q.wrapS = q.wrapT = THREE.RepeatWrapping; q.repeat.set(1 / tile, 1 / tile); q.magFilter = THREE.LinearFilter; q.minFilter = THREE.LinearMipmapLinearFilter; q.generateMipmaps = true; q.anisotropy = 8; if (srgb) q.colorSpace = THREE.SRGBColorSpace; q.needsUpdate = true; return q; };
  return new THREE.MeshStandardMaterial({ map: t(C, true), normalMap: t(N), roughnessMap: t(R), roughness: 1, metalness: 0, vertexColors: true, ...extra });
}
const set = (o, r, g, b, h, k) => { o.r = r; o.g = g; o.b = b; o.h = h; o.k = k; };
const rgb = (a, m) => [a[0] * m, a[1] * m, a[2] * m];

const RECIPES = {
  plank: [1024, 2, 1.5, (u, v, o) => { // 10 planken over 2 m, nerf in v
    const c = Math.floor(u * 10), fu = u * 10 - c, off = hash(c, 3), w = v + off, seg = Math.floor(w) % 1, fv = (w % 1), id = hash(c, 9 + seg);
    const g = noise(u * 160, w * 6, 160, 6, c), g2 = fbm(u, w % 1, 8, 3, 5), ring = Math.sin((u * 60 + g2 * 9) * 3.1) * .5 + .5;
    const gap = Math.min(step(0, .035, fu), step(0, .035, 1 - fu), step(0, .003, Math.min(fv, 1 - fv))), wear = step(.5, .75, fbm(u, v, 3, 4, 21)), sc = scratch(u, v, 31), dirt = fbm(u, v, 5, 4, 41);
    const nail = (Math.hypot((fu - .2) * .2, (Math.min(fv, 1 - fv) - .014) * 2) < .006 || Math.hypot((fu - .8) * .2, (Math.min(fv, 1 - fv) - .014) * 2) < .006) ? 1 : 0;
    let m = (.55 + id * .32 + g * .16 - ring * .1) * (.35 + .65 * gap) * (.72 + .4 * dirt) + wear * .06 - nail * .3; const t = rgb([.54, .335, .19], m);
    set(o, t[0] + sc * .1, t[1] + sc * .08, t[2] + sc * .06, gap * .7 + g * .1 + ring * .04 - sc * .08 - nail * .3 + id * .05, .34 + wear * .22 + dirt * .22 + (1 - gap) * .4 + sc * .25);
  }],
  parquet: [1024, 2, 1.4, (u, v, o) => { // blokparket van 0,5 m
    const bx = Math.floor(u * 4), by = Math.floor(v * 4); let a = u * 4 - bx, b = v * 4 - by; if ((bx + by) & 1) [a, b] = [b, a];
    const s = Math.floor(a * 5), fa = a * 5 - s, id = hash(bx * 5 + s, by, 7), gap = Math.min(step(0, .04, fa), step(0, .04, 1 - fa), step(0, .01, b), step(0, .01, 1 - b));
    const g = noise(a * 60 + s * 7, b * 3 + id * 20, 256, 256, 3), d = fbm(u, v, 5, 4, 12), sc = scratch(u, v, 71), t = rgb([.47, .27, .15], (.6 + id * .4 + g * .16) * (.35 + .65 * gap) * (.7 + .45 * d));
    set(o, t[0] + sc * .1, t[1] + sc * .08, t[2] + sc * .06, gap * .6 + g * .08 + id * .08 - sc * .06, .3 + d * .3 + (1 - gap) * .4 + sc * .2);
  }],
  tile: [1024, 2, 2, (u, v, o) => { // vloertegels 0,5 m, zwart-wit, barsten en vuil in de voeg
    const x = u * 4, y = v * 4, i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, e = Math.min(a, b, 1 - a, 1 - b), gr = step(.012, .03, e), id = hash(i, j, 5), dark = (i + j) & 1;
    const cr = id > .62 ? crack(u, v, 5, 8 + i) * gr : 0, d = fbm(u, v, 4, 5, 2), ve = fbm(u, v, 8, 4, 15), grime = step(.16, 0, e) * (.3 + d * .5), base = dark ? .13 + ve * .06 : .66 + ve * .16;
    const m = mix(.2, base * (1 - grime * .55) * (.75 + .35 * d), gr) * (1 - cr * .7); set(o, m, m * .97, m * (dark ? 1 : .88), gr * .8 + id * .1 - cr * .5, mix(.95, .13 + d * .3 + grime * .4, gr) + cr * .4);
  }],
  flag: [1024, 3, 3, (u, v, o) => { // kelderplavuizen
    const y = v * 5, j = Math.floor(y), x = u * 4 + hash(j, 1) * 3, i = Math.floor(x), a = x - i, b = y - j, wob = (fbm(u, v, 12, 3, 4) - .5) * .06, e = Math.min(a * .75, b * .6, (1 - a) * .75, (1 - b) * .6) + wob, gr = step(.012, .05, e), id = hash(i & 3, j, 2 + j);
    const d = fbm(u, v, 6, 5, 33), p = fbm(u, v, 40, 2, 9), m = (.2 + id * .1 + d * .22) * (.4 + .6 * gr); set(o, m, m * .97, m * .9, gr * .8 + d * .35 + p * .16 + id * .12, .55 + d * .4 - id * .1);
  }],
  wallpaper: [1024, 1.2, .6, (u, v, o) => { // damast, met vlekken, vocht en losse naden; tint komt uit de mesh
    const rep = (uu, vv) => { // slank damastmotief: blad, hart, ranken
      const a = Math.abs(((uu % 1) + 1) % 1 - .5) * 2, y = ((((vv % 1) + 1) % 1) - .5) * 2, r = Math.hypot(a * 1.35, y), t = Math.atan2(y, a), pet = .56 + .2 * Math.cos(t * 4) + .07 * Math.cos(t * 12), edge = Math.abs(r - pet);
      return Math.max(step(.05, .0, edge), step(.02, -.03, r - pet * .52) * (.55 + .45 * Math.sin(r * 60)), step(.035, .0, Math.abs(a - .62 - .2 * Math.sin(y * 4.7))) * step(1, .5, Math.abs(y)) * .8, step(.02, -.02, Math.hypot(a, Math.abs(y) - .86) - .07)); };
    const q = cl(rep(u * 5, v * 3) * (.75 + .25 * noise(u * 90, v * 90, 90))), d = fbm(u, v, 4, 5, 3), f = noise(u * 300, v * 300, 300), st = step(.58, .8, fbm(u, v, 3, 5, 77)), seam = 1 - step(0, .006, Math.min(u % .5, .5 - u % .5)), rip = step(.77, .8, fbm(u, v, 5, 5, 55));
    let m = (.4 + q * .15) * (.72 + d * .42) * (1 - st * .45) - seam * .15; const k = mix(m, .78, rip); set(o, mix(m, .62, rip), mix(m * (.98 - st * .08), .57, rip), mix(m * (.94 - st * .25), .48, rip), .5 + q * .22 + f * .05 - rip * .5 - seam * .3, mix(.72 - q * .22, .95, rip) + st * .1);
  }],
  plaster: [512, 2, 1.2, (u, v, o) => { const d = fbm(u, v, 3, 6, 1), f = fbm(u, v, 40, 2, 5), c = crack(u, v, 3, 19) * step(.45, .6, fbm(u, v, 2, 3, 8)), st = step(.55, .8, fbm(u, v, 3, 4, 60)), m = (.55 + d * .3) * (1 - c * .55); set(o, m * (1 - st * .22), m * (.96 - st * .3), m * (.87 - st * .4), .5 + d * .25 + f * .16 - c * .6, .85); }],
  metro: [512, .9, .7, (u, v, o) => { const y = v * 12, j = Math.floor(y), x = u * 6 + (j & 1) * .5, i = Math.floor(x), a = (x - i) * 2, b = y - j, e = Math.min(a, b, 2 - a, 1 - b), g = step(.03, .11, e), id = hash(i % 6, j, 4), d = fbm(u, v, 4, 4, 6), cr = id > .86 ? crack(u, v, 6, j) * g : 0, m = mix(.3, .7 + id * .1, g) * (.62 + .45 * d) * (1 - cr * .6); set(o, m, m * .98, m * .87, step(.03, .2, e) * .8 + id * .08 - cr * .4, mix(.95, .1 + d * .28, g) + cr * .3); }],
  brick: [1024, 1.6, 3, (u, v, o) => { const y = v * 20, j = Math.floor(y), x = u * 7 + (j & 1) * .5, i = Math.floor(x), a = (x - i) * 2.6, b = y - j, w = (fbm(u, v, 30, 3, 6) - .5) * .28, e = Math.min(a, b, 2.6 - a, 1 - b) + w, g = step(.06, .2, e), id = hash(i % 7, j, 3), d = fbm(u, v, 5, 5, 9), wh = step(.6, .8, fbm(u, v, 3, 5, 40)), p = noise(u * 160, v * 160, 160); let r = (.36 + id * .2) * (.6 + d * .6), q = r * (.55 + id * .12), z = r * .45; const m = .3 * (.6 + d * .5); r = mix(m, r, g); q = mix(m * .96, q, g); z = mix(m * .88, z, g); set(o, mix(r, .55, wh * .45), mix(q, .54, wh * .45), mix(z, .5, wh * .45), g * .75 + d * .25 + p * .12 + id * .1, .82 + p * .15 - wh * .05); }],
  wood: [1024, 1.4, .5, (u, v, o) => { // meubelhout, nerf langs u; licht zodat de tint werkt
    const w = fbm(u, v, 4, 3, 2), g = noise(u * 6, v * 180, 6, 180, 1), g2 = noise(u * 14, v * 60 + w * 6, 14, 256, 8), ring = Math.sin((v * 26 + w * 7) * 3.1416) * .5 + .5, sc = scratch(v, u, 11), d = fbm(u, v, 5, 5, 23), wear = step(.58, .78, d);
    const m = (.5 + g * .16 + g2 * .14 - ring * .15) * (.62 + d * .6) + sc * .04 + wear * .07; set(o, m, m * .93, m * .85, .5 + g * .14 - ring * .05 - sc * .1, .38 + (1 - d) * .25 + wear * .25 + sc * .2);
  }],
  metal: [512, .6, .6, (u, v, o) => { const d = fbm(u, v, 5, 5, 4), b = noise(u * 4, v * 220, 4, 220, 2), sc = scratch(u, v, 5) + scratch(v, u, 25), t = step(.5, .78, d), m = (.72 + b * .1) * (1 - t * .5) + sc * .12; set(o, m, m * (1 - t * .1), m * (1 - t * .22), .5 + b * .06 - sc * .1 + t * .1, .2 + t * .45 + b * .1 + sc * .15); }, { metalness: 1 }],
  cloth: [512, .5, 1.6, (u, v, o) => { const x = u * 90, y = v * 90, a = Math.abs(Math.sin(x * Math.PI)), b = Math.abs(Math.sin(y * Math.PI)), up = (Math.floor(x) + Math.floor(y)) & 1, h = up ? a : b, d = fbm(u, v, 4, 5, 3), st = step(.55, .75, fbm(u, v, 3, 4, 20)), m = (.42 + h * .3) * (.65 + d * .55) * (1 - st * .3); set(o, m, m * .97, m * .92, h * .5 + d * .3, .94); }],
  leather: [512, .7, 1.2, (u, v, o) => { const p = fbm(u, v, 34, 3, 2), c = crack(u, v, 14, 5), d = fbm(u, v, 4, 4, 8), m = (.45 + p * .2) * (.65 + d * .5) * (1 - c * .3) + step(.6, .8, d) * .1; set(o, m, m * .95, m * .9, p * .5 - c * .4, .38 + d * .25 + c * .2); }],
  skin: [1024, 1, 1.1, (u, v, o) => { // bleek, dooraderd, nat
    const d = fbm(u, v, 5, 5, 3), p = noise(u * 220, v * 220, 220), w = fbm(u, v, 30, 3, 9), ve = crack(u, v, 5, 30) * step(.4, .65, fbm(u, v, 3, 3, 44)), br = step(.58, .8, fbm(u, v, 4, 5, 70)), m = .62 + d * .26 - p * .05;
    set(o, m * (1 - ve * .3 - br * .32), m * (.88 - ve * .26 - br * .48), m * (.8 - ve * .12 - br * .36), w * .5 + p * .2 + ve * .22, .3 + d * .3 + p * .12 - br * .06);
  }],
  paper: [256, .3, .4, (u, v, o) => { const d = fbm(u, v, 3, 5, 4), l = (v * 18) % 1, ink = l > .4 && l < .62 && noise(u * 40, Math.floor(v * 18) * 3.7, 40, 256) > .4 && u > .1 && u < .9 ? 1 : 0, m = (.62 + d * .25) * (1 - ink * .6); set(o, m, m * .93, m * .76, .5, .9); }]
};
export async function makeMaterials(tick) {
  const M = {}, names = Object.keys(RECIPES), low = matchMedia('(pointer:coarse)').matches;
  for (let i = 0; i < names.length; i++) { const [s, t, b, f, e] = RECIPES[names[i]]; M[names[i]] = build(low ? s / 2 : s, t, b, f, e); M[names[i]].name = names[i]; await tick(i / names.length); }
  // straight from the lobby: damask wallpaper, checkered marble, carpet and stone
  const lob = (n, f, o = {}) => { M[n] = new THREE.MeshStandardMaterial({ ...f(), roughness: 1, vertexColors: true, ...o }); M[n].name = n; };
  lob('damask', LOBBY.damask); for (const k of ['map', 'normalMap', 'roughnessMap']) M.damask[k].repeat.set(.52, .52); await tick(.8); lob('marble', LOBBY.marble); await tick(.87); lob('carpet', LOBBY.carpet); await tick(.93); lob('stone', LOBBY.stone); return M;
}
export function rugTexture(w, h, base, line) { // geknoopt tapijt met randen en ruiten
  const c = document.createElement('canvas'), S = 128; c.width = w * S; c.height = h * S; const x = c.getContext('2d'); x.fillStyle = base; x.fillRect(0, 0, c.width, c.height);
  const R = (m, lw, col) => { x.strokeStyle = col; x.lineWidth = lw * S; x.strokeRect(m * S, m * S, c.width - 2 * m * S, c.height - 2 * m * S); };
  R(.1, .09, '#1c1216'); R(.2, .03, line); R(.36, .16, '#2b1a20'); R(.5, .03, line); x.fillStyle = line;
  const dia = (a, b, r, k = .7) => { x.beginPath(); x.moveTo(a, b - r); x.lineTo(a + r * k, b); x.lineTo(a, b + r); x.lineTo(a - r * k, b); x.fill(); }, mixc = (al, c2) => { x.globalAlpha = al; x.fillStyle = c2; };
  const bloem = (a, b, r, c1, c2) => { mixc(.8, c1); for (let i = 0; i < 4; i++) { x.save(); x.translate(a, b); x.rotate(i * Math.PI / 2 + .785); x.beginPath(); x.ellipse(0, -r * .55, r * .26, r * .5, 0, 0, 7); x.fill(); x.restore(); } mixc(.9, c2); x.beginPath(); x.arc(a, b, r * .24, 0, 7); x.fill(); };
  for (let a = .36 * S; a < c.width - .3 * S; a += .13 * S) for (const b of [.36 * S, c.height - .36 * S]) bloem(a, b, 7, line, '#7d3a30'); for (let b = .36 * S; b < c.height - .3 * S; b += .13 * S) for (const a of [.36 * S, c.width - .36 * S]) bloem(a, b, 7, line, '#7d3a30');
  for (let b = .68, j = 0; b < h - .62; b += .115, j++) for (let a = .68 + (j & 1) * .0575; a < w - .62; a += .115) { const k = (j * 7 + Math.round(a * 31)) % 5; bloem(a * S, b * S, k ? 5 : 7, k < 2 ? '#8d7448' : k < 4 ? '#5d5344' : '#80403a', '#1d1416'); }
  const n = Math.max(1, Math.round((Math.max(w, h) - 1) / 1.7)), long = h >= w; for (let i = 0; i < n; i++) { const t = (i + .5) / n, X = (long ? w / 2 : .5 + t * (w - 1)) * S, Y = (long ? .5 + t * (h - 1) : h / 2) * S, r = Math.min(w, h) * S * .27; for (const [q, cc, al] of [[1, '#1b1114', .92], [.93, line, .75], [.88, '#241519', .95], [.62, base, 1], [.55, line, .6], [.5, '#1b1114', .9]]) { mixc(al, cc); dia(X, Y, r * q, .8); } for (let k = 0; k < 10; k++) { const a = k / 10 * 6.283; bloem(X + Math.cos(a) * r * .6 * .8, Y + Math.sin(a) * r * .6, 7, line, '#80403a'); } bloem(X, Y, r * .34, line, '#80403a'); } x.globalAlpha = 1;
  const d = x.getImageData(0, 0, c.width, c.height), q = d.data; for (let j = 0, i = 0; j < c.height; j++) for (let k = 0; k < c.width; k++, i += 4) { const n = (.55 + .6 * fbm(k / c.width, j / c.height, 5, 4, 6)) * (.72 + .28 * Math.abs(Math.sin(k * 1.57)) + (Math.random() - .5) * .22) * (1 - .45 * step(.55, .75, fbm(k / c.width, j / c.height, 3, 4, 90))); q[i] *= n; q[i + 1] *= n; q[i + 2] *= n; } x.putImageData(d, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export function paintingTexture(kind) { // donkere olieverf: landschap of onherkenbaar portret
  const c = document.createElement('canvas'); c.width = 192; c.height = 256; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, kind ? '#241a12' : '#4b4a3c'); g.addColorStop(.55, kind ? '#3a2818' : '#7a6440'); g.addColorStop(1, '#120d09'); x.fillStyle = g; x.fillRect(0, 0, 192, 256);
  if (kind) { x.fillStyle = '#0f0b0a'; x.beginPath(); x.ellipse(96, 250, 78, 105, 0, 0, 7); x.fill(); x.fillStyle = '#8d6b4c'; x.beginPath(); x.ellipse(96, 108, 27, 37, 0, 0, 7); x.fill(); x.fillStyle = '#17100c'; x.beginPath(); x.ellipse(96, 86, 33, 26, 0, 3, 6.5); x.fill(); x.fillStyle = 'rgba(20,12,8,.75)'; for (let i = 0; i < 26; i++) x.fillRect(66 + Math.random() * 40, 88 + Math.random() * 44, 26, 2.500); x.fillStyle = '#b7a98a'; x.fillRect(84, 146, 24, 10); }
  else { for (let i = 0; i < 7; i++) { x.fillStyle = `rgba(${22 + i * 3},${24 + i * 2},${14 + i},.85)`; x.beginPath(); x.moveTo(0, 256); for (let a = 0; a <= 192; a += 6) x.lineTo(a, 110 + i * 20 + Math.sin(a * .04 + i * 2) * 13 + Math.random() * 7); x.lineTo(192, 256); x.fill(); } }
  for (let i = 0; i < 900; i++) { x.fillStyle = `rgba(${Math.random() < .5 ? '0,0,0' : '200,160,100'},.06)`; x.fillRect(Math.random() * 192, Math.random() * 256, 10, 1.5); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
export function canvasTex(w, h, draw, srgb = true) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
