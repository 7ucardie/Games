/* PBR texture sets made in code. Each set is one height field, so colour, normal and roughness always agree. */
import * as THREE from 'three';

let seed = 1;
export const srnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
export const reseed = n => { seed = n };
const fr = x => x - Math.floor(x), sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x) }, lerp = (a, b, t) => a + (b - a) * t;
const hash = (x, y, s) => { let h = x * 374761393 + y * 668265263 + s * 1274126177 | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296 };
/* tileable gradient noise; fx, fy = cells per tile; result about -0.7..0.7 */
export function noise(u, v, fx, fy = fx, s = 0) {
  const x = u * fx, y = v * fy, xi = Math.floor(x), yi = Math.floor(y), a = x - xi, b = y - yi, w = a * a * a * (a * (a * 6 - 15) + 10), z = b * b * b * (b * (b * 6 - 15) + 10);
  const g = (i, j) => { const h = hash(((xi + i) % fx + fx) % fx, ((yi + j) % fy + fy) % fy, s) * 6.2832; return Math.cos(h) * (a - i) + Math.sin(h) * (b - j) };
  return lerp(lerp(g(0, 0), g(1, 0), w), lerp(g(0, 1), g(1, 1), w), z);
}
export function fbm(u, v, fx, fy = fx, oct = 4, s = 0) { let r = 0, a = 1; for (let i = 0; i < oct; i++) { r += a * noise(u, v, fx << i, fy << i, s + i); a *= .5 } return r }
/* tileable cells: returns [distance to nearest border, cell id] */
function cells(u, v, n, s, jit = .8) {
  const x = u * n, y = v * n, xi = Math.floor(x), yi = Math.floor(y); let d1 = 9, d2 = 9, id = 0;
  for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) {
    const cx = ((xi + i) % n + n) % n, cy = ((yi + j) % n + n) % n, d = Math.hypot(xi + i + .5 + (hash(cx, cy, s) - .5) * jit - x, yi + j + .5 + (hash(cx, cy, s + 1) - .5) * jit - y);
    if (d < d1) { d2 = d1; d1 = d; id = hash(cx, cy, s + 2) } else if (d < d2) d2 = d;
  }
  return [d2 - d1, id];
}
const hex = h => [h >> 16 & 255, h >> 8 & 255, h & 255];
const mix3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

/* f(u,v) -> [height, [r,g,b], roughness, metalness?] ; strength = normal strength */
function make(size, strength, f) {
  const n = size * size, H = new Float32Array(n), C = new Uint8Array(n * 4), N = new Uint8Array(n * 4), M = new Uint8Array(n * 4);
  for (let y = 0, i = 0; y < size; y++) for (let x = 0; x < size; x++, i++) {
    const [h, c, r, m = 1] = f(x / size, y / size); H[i] = h; C[i * 4] = c[0]; C[i * 4 + 1] = c[1]; C[i * 4 + 2] = c[2]; C[i * 4 + 3] = 255;
    M[i * 4] = 255; M[i * 4 + 1] = Math.min(1, Math.max(.03, r)) * 255; M[i * 4 + 2] = m * 255; M[i * 4 + 3] = 255;
  }
  const k = strength * size / 512;
  for (let y = 0, i = 0; y < size; y++) for (let x = 0; x < size; x++, i++) {
    const dx = (H[y * size + (x + 1) % size] - H[y * size + (x + size - 1) % size]) * k, dy = (H[(y + 1) % size * size + x] - H[(y + size - 1) % size * size + x]) * k, l = 127.5 / Math.hypot(dx, dy, 1);
    N[i * 4] = 127.5 - dx * l; N[i * 4 + 1] = 127.5 - dy * l; N[i * 4 + 2] = 127.5 + l; N[i * 4 + 3] = 255;
  }
  const tex = (d, srgb) => { const t = new THREE.DataTexture(d, size, size); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t };
  const orm = tex(M); return { map: tex(C, true), normalMap: tex(N), roughnessMap: orm, metalnessMap: orm };
}
/* random straight scratches as a height mask */
function scratches(size, count, len) {
  const a = new Float32Array(size * size);
  for (let k = 0; k < count; k++) { let x = srnd() * size, y = srnd() * size; const t = srnd() * 6.283, dx = Math.cos(t), dy = Math.sin(t), l = srnd() * len * size, s = .3 + srnd() * .7;
    for (let i = 0; i < l; i++) { x += dx; y += dy; a[((y | 0) % size + size) % size * size + ((x | 0) % size + size) % size] = s * Math.sin(i / l * 3.14) } }
  return (u, v) => a[(v * size | 0) * size + (u * size | 0)];
}

export const RECIPES = {
  steen(z) { // coursed rubble wall, damp and sooty
    const rij = 7, br = Array.from({ length: rij }, (_, r) => { const n = 3 + (hash(r, 1, 5) * 2 | 0), c = []; let x = hash(r, 2, 5); for (let i = 0; i < n; i++) { c.push(x); x += (1 + (hash(r, i, 7) - .5) * .5) / n } return c.map(q => fr(q)).sort((a, b) => a - b) });
    const A = hex(0x8b8378), B = hex(0x5d5954), mort = hex(0x4a4138), moss = hex(0x3f4a2a);
    return make(z, 20, (u, v) => {
      const wu = u + noise(u, v, 9, 9, 3) * .02, wv = v + noise(u, v, 7, 7, 4) * .025, y = fr(wv) * rij, r = Math.floor(y), c = br[r], x = fr(wu); let i = c.findIndex(q => q > x), a, b;
      if (i < 0) { a = c[c.length - 1]; b = c[0] + 1 } else { b = c[i]; a = i ? c[i - 1] : c[c.length - 1] - 1 }
      const d = Math.min((x - a) * 7, (b - x) * 7, y - r, r + 1 - y), id = hash(r, i, 11), n = fbm(u, v, 12, 12, 5, 8), e = sm(.03, .16, d + n * .05), damp = sm(-.1, .45, fbm(u, v, 3, 3, 3, 20));
      let k = mix3(mort, mix3(A, B, id * .8 + n * .5), e); const s = .72 + id * .3 + n * .45; k = k.map(q => q * s * (1 - damp * .28)); k = mix3(k, moss, sm(.25, .6, fbm(u, v, 6, 6, 4, 31)) * .45);
      return [e * (.55 + id * .25) + n * .16, k, .93 - damp * .3 - n * .1];
    });
  },
  vloer(z) { // flagstones with puddles in the low spots
    const A = hex(0x82796d), B = hex(0x5c564f), mort = hex(0x37312a);
    return make(z, 20, (u, v) => {
      const [d0, id] = cells(u + noise(u, v, 8, 8, 2) * .012, v + noise(u, v, 8, 8, 3) * .012, 4, 9, .55), n = fbm(u, v, 14, 14, 5, 40), e = sm(.02, .1, d0 + n * .02), laag = fbm(u, v, 2, 2, 3, 50), nat = sm(.02, .16, laag + (1 - e) * .16 - n * .05);
      let k = mix3(mort, mix3(A, B, id), e).map(q => q * (.75 + n * .5 + id * .2)); k = k.map(q => q * (1 - nat * .5));
      const h = e * (.5 + id * .12) + n * .1; return [lerp(h, .18, nat * .92), k, lerp(.86 - n * .15, .06, nat)];
    });
  },
  hout(z) { // old oak, grain along v
    const A = hex(0x94785a), B = hex(0x4a3524), kr = scratches(z, 90, .22);
    return make(z, 4, (u, v) => {
      const kn = Math.exp(-(((u - .3) * 16) ** 2 + ((v - .37) * 6) ** 2)), w = u + noise(u, v, 3, 1, 1) * .09 + kn * .05, ring = fr(w * 9 + noise(u, v, 4, 2, 2) * .7), nerf = Math.abs(noise(w, v, 70, 3, 5)), por = sm(.22, .5, noise(u, v, 150, 6, 7)), vlek = sm(.05, .5, fbm(u, v, 3, 3, 4, 9)), s = kr(u, v);
      const t = Math.min(1, sm(0, .85, ring) * .5 + nerf * .7 + por * .35 + kn * .8); let k = mix3(A, B, t).map(q => q * (1 - vlek * .38)); k = mix3(k, hex(0xb39a78), s * .4);
      return [(1 - t) * .5 - por * .35 - s * .5 + fbm(u, v, 6, 3, 3, 13) * .3, k, .62 + t * .2 - vlek * .2 + s * .1];
    });
  },
  ijzer(z) { // forged iron, rust in the pits, bright scratches
    const kr = scratches(z, 160, .16), A = hex(0x8a8781), R1 = hex(0x6a3417), R2 = hex(0x3a2013);
    return make(z, 9, (u, v) => {
      const ham = cells(u, v, 11, 60)[0], n = fbm(u, v, 9, 9, 5, 61), rust = sm(.16, .75, fbm(u, v, 5, 5, 5, 66) + n * .3), s = kr(u, v), k = mix3(A.map(q => q * (.72 + n * .35)), mix3(R1, R2, sm(-.3, .4, n)), rust);
      return [sm(0, .6, ham) * .07 + n * .2 + rust * .12 - s * .2, mix3(k, [190, 188, 182], s * .6), .42 + rust * .45 + n * .15 - s * .15, 1 - rust * .85];
    });
  },
  messing(z) { // tarnished brass
    const kr = scratches(z, 220, .12), A = hex(0xc99a4b), T = hex(0x4c3a1c);
    return make(z, 5, (u, v) => { const n = fbm(u, v, 6, 6, 5, 70), a = sm(-.05, .55, n), s = kr(u, v); return [n * .12 - s * .2, mix3(mix3(A, T, a * .75), [235, 195, 120], s * .5), .26 + a * .4 - s * .05, 1 - a * .25] });
  },
  staal(z) { const kr = scratches(z, 300, .2); return make(z, 4, (u, v) => { const n = fbm(u, v, 5, 5, 5, 75), d = sm(.15, .6, n), s = kr(u, v); return [n * .15 - s * .2 + sm(0, .4, cells(u, v, 8, 76)[0]) * .12, mix3([172, 174, 176], [70, 58, 48], d * .7).map(q => q + s * 25), .24 + d * .42 + s * .08, 1 - d * .4] }) },
  linnen(z) { // coarse weave with slubs, creases and stains; tinted by the material colour
    const T = 64;
    return make(z, 3.2, (u, v) => {
      const a = u * T + noise(u, v, 24, 8, 80) * .35, b = v * T + noise(u, v, 8, 24, 81) * .35, over = (Math.floor(a) + Math.floor(b)) & 1, x = Math.sin(fr(a) * 3.14), y = Math.sin(fr(b) * 3.14), h = over ? x * .9 + y * .3 : y * .9 + x * .3, slub = noise(u, v, 60, 5, 82) + noise(u, v, 5, 60, 83), vlek = sm(.12, .6, fbm(u, v, 3, 3, 5, 84)), kreuk = fbm(u, v, 5, 5, 4, 85);
      const c = 176 + h * 42 + slub * 26 + kreuk * 16; return [h * .5 + slub * .25 + kreuk * .35, [c, c * .975, c * .93].map((q, i) => q * (1 - vlek * [.12, .16, .22][i])), .93 - h * .06];
    });
  },
  leer(z) { const A = hex(0x6b452a), B = hex(0x2c1a0f); return make(z, 8, (u, v) => { const c = cells(u, v, 26, 90)[0], n = fbm(u, v, 5, 5, 5, 91), e = sm(0, .35, c), slijt = sm(.1, .5, n); return [e * .4 + n * .5, mix3(mix3(B, A, e * .6 + .25), hex(0x9a7148), slijt * .45), .62 - e * .12 + slijt * .2] }) },
  huid(z) { return make(z, 1.7, (u, v) => { const p = cells(u, v, 58, 95)[0], l = cells(u, v, 17, 97)[0], n = fbm(u, v, 5, 5, 5, 96), rood = sm(0, .5, fbm(u, v, 3, 3, 4, 98)), c = 214 + n * 40; return [sm(0, .3, p) * .22 + sm(0, .12, l) * .2 + n * .4, [c, c * (.93 - rood * .07), c * (.9 - rood * .09)], .56 + n * .16 - sm(.2, .6, p) * .08] }) },
  verf(z) { // painted lime wood: grain through thin paint, chips. Tinted by vertex colours
    const kr = scratches(z, 60, .1); return make(z, 7, (u, v) => { const g = Math.abs(noise(u, v, 40, 4, 100)), n = fbm(u, v, 7, 7, 5, 101), chip = sm(.27, .36, n + g * .3), craq = 1 - sm(0, .07, cells(u, v, 44, 102)[0]), s = kr(u, v), c = 222 - g * 60 + n * 30 - craq * 22; return [.5 - chip * .5 - g * .2 - craq * .12 - s * .3, mix3([c, c * .98, c * .94], [112, 78, 46], Math.min(1, chip + s * .6)), .46 + chip * .35 + g * .2 + craq * .2] });
  }
};

/* ---------- drawn canvases ---------- */
export function canvasTex(w, h, draw, srgb = true) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t }
export const mistTex = () => canvasTex(256, 256, (g, w) => {
  const r = g.createRadialGradient(w / 2, w * .56, 8, w / 2, w * .52, w * .47); r.addColorStop(0, '#fff'); r.addColorStop(.55, '#ffffffd8'); r.addColorStop(1, '#fff0'); g.fillStyle = r; g.fillRect(0, 0, w, w);
  g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 420; i++) { g.fillStyle = `rgba(0,0,0,${srnd() * .3})`; g.beginPath(); g.arc(srnd() * w, srnd() * w, .6 + srnd() * 2, 0, 7); g.fill() }
  for (let i = 0; i < 9; i++) { let x = 50 + srnd() * 156, y = 90 + srnd() * 50; const l = 25 + srnd() * 70; for (let k = 0; k < l; k++) { g.fillStyle = '#0009'; g.beginPath(); g.arc(x += (srnd() - .5) * .8, y++, 1.6 + (k > l - 5 ? 1.2 : 0), 0, 7); g.fill() } }
});
export const veerTex = p => canvasTex(128, 512, (g, w, h) => {
  g.clearRect(0, 0, w, h); const col = p ? ['#1f6a54', '#2c8a5e', '#154a4c', '#6c8a2c'] : ['#efe9dc', '#ddd5c4', '#cfc6b2', '#f7f3ea'];
  for (let i = 0; i < 1500; i++) { const t = srnd(), y = 14 + t * 400, br = Math.min(1, t * 7) * (1 - t * .25) * (w * .44), k = srnd() < .5 ? -1 : 1; if (Math.sin(t * 31 + k) > .985) continue; g.strokeStyle = col[srnd() * 4 | 0]; g.lineWidth = 1.3; g.globalAlpha = .75; g.beginPath(); g.moveTo(w / 2, y + 26); g.quadraticCurveTo(w / 2 + k * br * .55, y + 16, w / 2 + k * br * (.92 + srnd() * .1), y - 12); g.stroke() }
  for (let i = 0; i < 90; i++) { g.strokeStyle = p ? '#4c7a4a' : '#fff'; g.globalAlpha = .4; g.beginPath(); g.moveTo(w / 2, 430 + srnd() * 25); g.lineTo(w / 2 + (srnd() - .5) * 60, 415 + srnd() * 50); g.stroke() }
  g.globalAlpha = 1; if (p) for (const [r, c] of [[34, '#b98a2c'], [25, '#2a9a9a'], [15, '#1c2f73']]) { g.fillStyle = c; g.beginPath(); g.ellipse(w / 2, 92, r, r * 1.35, 0, 0, 7); g.fill() }
});
export const softTex = () => canvasTex(64, 64, (g, w) => { const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, '#fff'); r.addColorStop(.4, '#fff7'); r.addColorStop(1, '#fff0'); g.fillStyle = r; g.fillRect(0, 0, w, w) });

/* The deed. Redrawn per body, and again when the seal hits it. */
export function akteTex() {
  const t = canvasTex(768, 512, () => {}), c = t.image, g = c.getContext('2d'), bg = document.createElement('canvas'); bg.width = 768; bg.height = 512; const b = bg.getContext('2d'), im = b.createImageData(768, 512);
  for (let y = 0, i = 0; y < 512; y++) for (let x = 0; x < 768; x++, i += 4) { const n = fbm(x / 768, y / 512, 6, 4, 5, 120), r = Math.min(x, y, 767 - x, 511 - y) / 60, s = 1 - Math.max(0, 1 - r) * .3 - Math.max(0, n) * .25, k = noise(x / 768, y / 512, 160, 110, 121) * 10; im.data[i] = 226 * s + k; im.data[i + 1] = 201 * s + k; im.data[i + 2] = 154 * s + k; im.data[i + 3] = 255 }
  b.putImageData(im, 0, 0);
  t.schrijf = (naam, stempel) => {
    g.drawImage(bg, 0, 0); g.fillStyle = '#24140b'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.font = '700 66px "Grenze Gotisch",serif'; g.fillText('Deed of examination', 384, 92); g.font = '600 44px "Grenze",serif'; g.fillText(naam, 384, 158);
    g.strokeStyle = '#5b432699'; g.lineWidth = 2; for (let y = 178; y < 480; y += 48) { g.beginPath(); g.moveTo(60, y); g.lineTo(708, y + 2); g.stroke() }
    g.strokeStyle = '#24140b88'; g.lineWidth = 2.5; for (let y = 210; y < 470; y += 48) { let x = 70; g.beginPath(); g.moveTo(x, y); while (x < (y > 420 ? 400 : 690)) { x += 5 + hash(x | 0, y, 3) * 9; g.lineTo(x, y + (hash(x | 0, y, 4) - .5) * 19) } g.stroke() }
    if (stempel) {
      const kl = stempel.levend ? '#3c5416' : '#8a1712', tx = stempel.levend ? 'Alive' : 'Dead'; g.save(); g.translate(384 + (stempel.x || 0) * 200, 320); g.rotate(stempel.levend ? .09 : -.11); g.globalCompositeOperation = 'multiply'; g.strokeStyle = g.fillStyle = kl; g.lineWidth = 15; g.beginPath(); g.roundRect(-240, -92, 480, 184, 24); g.stroke(); g.lineWidth = 4; g.beginPath(); g.roundRect(-220, -72, 440, 144, 14); g.stroke();
      g.font = '700 150px "Grenze Gotisch",serif'; g.textBaseline = 'middle'; g.fillText(tx, 0, 8); g.globalCompositeOperation = 'source-over'; for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(222,196,148,${.25 + Math.random() * .6})`; g.beginPath(); g.arc((Math.random() - .5) * 500, (Math.random() - .5) * 200, Math.random() * 3.4, 0, 7); g.fill() } g.restore();
    }
    t.needsUpdate = true;
  };
  return t;
}
