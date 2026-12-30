/* All geometry. Organic shapes are signed distance functions turned into meshes with surface nets; hard shapes have bevelled edges. Units: metres. */
import * as THREE from 'three';
import { RoundedBoxGeometry } from '../lib/RoundedBoxGeometry.js';
import { mergeGeometries } from '../lib/BufferGeometryUtils.js';
import { fbm, noise, srnd } from './textures.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), { hypot, min, max, abs, sin, cos, sqrt } = Math, PI = Math.PI;
const clamp = (v, a, b) => max(a, min(b, v)), sm = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x) };

/* ---------- distance functions ---------- */
const smin = (a, b, k) => { const h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * .25 }, smax = (a, b, k) => -smin(-a, -b, k);
const cap = (x, y, z, a, b, ra, rb = ra) => { const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], t = clamp(((x - a[0]) * dx + (y - a[1]) * dy + (z - a[2]) * dz) / (dx * dx + dy * dy + dz * dz), 0, 1); return hypot(x - a[0] - dx * t, y - a[1] - dy * t, z - a[2] - dz * t) - ra - (rb - ra) * t };
const ell = (x, y, z, c, r) => { const a = (x - c[0]) / r[0], b = (y - c[1]) / r[1], d = (z - c[2]) / r[2], k = hypot(a, b, d); return k < 1e-4 ? -min(...r) : k * (k - 1) / hypot(a / r[0], b / r[1], d / r[2]) };
const box = (x, y, z, c, s, r) => { const a = abs(x - c[0]) - s[0] + r, b = abs(y - c[1]) - s[1] + r, d = abs(z - c[2]) - s[2] + r; return hypot(max(a, 0), max(b, 0), max(d, 0)) + min(max(a, b, d), 0) - r };

/* surface nets */
export function net(f, lo, hi, c, uv, kleur) {
  const nx = Math.ceil((hi[0] - lo[0]) / c) + 1, ny = Math.ceil((hi[1] - lo[1]) / c) + 1, nz = Math.ceil((hi[2] - lo[2]) / c) + 1, g = new Float32Array(nx * ny * nz), id = new Int32Array(nx * ny * nz).fill(-1), at = (x, y, z) => x + nx * (y + ny * z), pos = [], nor = [], uvs = [], col = [], idx = [];
  for (let z = 0, i = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) g[i++] = f(lo[0] + x * c, lo[1] + y * c, lo[2] + z * c);
  const K = [0, 1, nx, nx + 1, nx * ny, nx * ny + 1, nx * ny + nx, nx * ny + nx + 1], E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]], e = c * .5;
  for (let z = 0; z < nz - 1; z++) for (let y = 0; y < ny - 1; y++) for (let x = 0; x < nx - 1; x++) {
    const o = at(x, y, z); let m = 0; for (let k = 0; k < 8; k++) if (g[o + K[k]] < 0) m |= 1 << k; if (!m || m === 255) continue;
    let px = 0, py = 0, pz = 0, n = 0; for (const [a, b] of E) if ((m >> a & 1) !== (m >> b & 1)) { const A = g[o + K[a]], t = A / (A - g[o + K[b]]); px += (a & 1) + ((b & 1) - (a & 1)) * t; py += (a >> 1 & 1) + ((b >> 1 & 1) - (a >> 1 & 1)) * t; pz += (a >> 2) + ((b >> 2) - (a >> 2)) * t; n++ }
    const X = lo[0] + (x + px / n) * c, Y = lo[1] + (y + py / n) * c, Z = lo[2] + (z + pz / n) * c, q = f(X, Y, Z); let a = f(X + e, Y, Z) - q, b = f(X, Y + e, Z) - q, d = f(X, Y, Z + e) - q; const l = hypot(a, b, d) || 1; a /= l; b /= l; d /= l;
    id[o] = pos.length / 3; pos.push(X, Y, Z); nor.push(a, b, d); uvs.push(...uv(X, Y, Z, a, b, d)); if (kleur) col.push(...kleur(X, Y, Z, a, b, d));
  }
  const quad = (a, b, d, e2, flip) => { if (a < 0 || b < 0 || d < 0 || e2 < 0) return; flip ? idx.push(a, d, b, a, e2, d) : idx.push(a, b, d, a, d, e2) };
  for (let z = 1; z < nz - 1; z++) for (let y = 1; y < ny - 1; y++) for (let x = 1; x < nx - 1; x++) {
    const o = at(x, y, z), s = g[o] < 0;
    if (s !== g[o + 1] < 0) quad(id[o - nx - nx * ny], id[o - nx * ny], id[o], id[o - nx], !s);
    if (s !== g[o + nx] < 0) quad(id[o - 1 - nx * ny], id[o - 1], id[o], id[o - nx * ny], !s);
    if (s !== g[o + nx * ny] < 0) quad(id[o - 1 - nx], id[o - nx], id[o], id[o - 1], !s);
  }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); G.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2)); if (kleur) G.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); G.setIndex(idx); return G;
}
const doekUV = s => (x, y, z) => [(x + (.3 - y) * Math.tanh(x / .04)) * s, z * s];

/* box-projected UVs in metres, so every hard part has the same texel density */
export function uvBox(g, s = 2, ox = srnd() * 9, oy = srnd() * 9, grain = 'y') {
  g = g.index ? g.toNonIndexed() : g; const p = g.attributes.position, n = g.attributes.normal, u = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i += 3) { const a = abs(n.getX(i) + n.getX(i + 1) + n.getX(i + 2)), b = abs(n.getY(i) + n.getY(i + 1) + n.getY(i + 2)), c = abs(n.getZ(i) + n.getZ(i + 1) + n.getZ(i + 2)), m = a > b && a > c ? 0 : b > c ? 1 : 2;
    for (let k = i; k < i + 3; k++) { const x = p.getX(k), y = p.getY(k), z = p.getZ(k); let q = m === 0 ? [z, y] : m === 1 ? [x, z] : [x, y]; if (grain === 'x') q = m === 0 ? [y, z] : m === 1 ? [z, x] : [y, x]; if (grain === 'z' && m === 0) q = [y, z]; u[k * 2] = q[0] * s + ox; u[k * 2 + 1] = q[1] * s + oy } }
  g.setAttribute('uv', new THREE.BufferAttribute(u, 2)); return g;
}
const put = (g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => g.applyMatrix4(new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), V(1, 1, 1)));
const blok = (w, h, d, r = .006, s = 2, grain = 'y') => uvBox(new RoundedBoxGeometry(w, h, d, 2, min(r, w / 2.01, h / 2.01, d / 2.01)), s, undefined, undefined, grain);
const lathe = (pts, n = 32, s = 3) => { const g = new THREE.LatheGeometry(new THREE.CatmullRomCurve3(pts.map(p => V(p[0], p[1], 0)), false, 'catmullrom', .12).getPoints(pts.length * 5).map(p => new THREE.Vector2(max(p.x, .0001), p.y)), n), u = g.attributes.uv, r = max(...pts.map(p => p[0])), h = pts.at(-1)[1] - pts[0][1]; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * r * 6.28 * s, u.getY(i) * abs(h) * s * 1.4); return g.toNonIndexed() };
const cyl = (r, r2, h, n = 20) => lathe([[0, 0], [r * .93, 0], [r, h * .02 + .001], [r2, h - h * .02 - .001], [r2 * .93, h], [0, h]], n);
export const buis = (pts, r, n = 40, m = 10, s = 4) => { const c = new THREE.CatmullRomCurve3(pts.map(p => V(...p))), g = new THREE.TubeGeometry(c, n, 1, m), p = g.attributes.position, u = g.attributes.uv, L = c.getLength(); for (let i = 0; i <= n; i++) { const o = c.getPointAt(i / n), rr = typeof r === 'function' ? r(i / n) : r; for (let j = 0; j <= m; j++) { const k = i * (m + 1) + j; p.setXYZ(k, o.x + (p.getX(k) - o.x) * rr, o.y + (p.getY(k) - o.y) * rr, o.z + (p.getZ(k) - o.z) * rr); u.setXY(k, j / m * rr * 6.28 * s, i / n * L * s) } } g.computeVertexNormals(); return g.toNonIndexed() };
const nagel = (x, y, z, r = .011) => put(uvBox(new THREE.SphereGeometry(r, 10, 6, 0, 2 * PI, 0, PI / 2).scale(1, .55, 1), 6), x, y, z);
export const samen = l => { for (const g of l) for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k); return mergeGeometries(l.map(g => g.index ? g.toNonIndexed() : g)) };
/* a hard geometry that is slightly uneven, as if made by hand */
const wobbel = (g, a, f = 7) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); p.setXYZ(i, x + a * sin(z * f + y * 3), y + a * sin(x * f * 1.3 + z * f), z + a * sin(y * f + x * 2)) } return g };

/* ---------- the body ---------- */
const vouw = (u, v, fx, fy, s) => { const n = 1 - min(1, abs(noise(u, v, fx, fy, s)) * 3.1); return n * n * n };
const plooi = (x, z, k = 1) => { const a = x * .5 + 3, b = z * .5 + 3, w = noise(a, b, 5, 5, 200) * .06; return (noise(a, b, 5, 4, 201) * .024 + vouw(a + b * .5 + w, b - a * .4 + w, 7, 4, 210) * .019 + vouw(a - b * .6 + w, b * .8 + a * .3, 9, 5, 214) * .0125 + vouw(a + w, b * .4, 19, 5, 218) * .0055) * k };
export function lichaam(hi) {
  const c = hi ? .0085 : .012, uv = doekUV(6.5), out = {};
  const romp = (x, y, z) => {
    let d = ell(x, y, z, [0, .115, -.24], [.185, .118, .23]); d = smin(d, ell(x, y, z, [0, .105, -.04], [.172, .112, .2]), .1); d = smin(d, cap(x, y, z, [-.155, .105, -.365], [.155, .105, -.365], .072), .09); d = smin(d, cap(x, y, z, [0, .125, -.4], [0, .14, -.49], .062, .058), .06);
    const riem = Math.exp(-(((z - .045) / .035) ** 2)); d += riem * .012; d -= plooi(x, z, 1 - riem * .5) + riem * .004 * sin(x * 95); return smax(d, z - .075, .02);
  };
  const benen = (x, y, z) => { const ax = abs(x); let d = cap(ax, y, z, [.085, .085, .06], [.1, .08, .36], .078, .06); d = smin(d, cap(ax, y, z, [.1, .08, .36], [.108, .07, .64], .06, .046), .04); d -= plooi(x * 1.3, z * 1.2, .8) + .003 * sin(z * 130) * sm(.52, .62, z); return max(d, z - .66, .2 - z) }; // starts under the tunic, so it never pokes through
  const rok = (lang) => (x, y, z) => {
    const e = lang ? .6 : .3, t = clamp(z / e, 0, 1), w = .165 + t * (lang ? .09 : .075), hoog = .19 - t * (lang ? .075 : .03), kuil = lang ? .035 * t * Math.exp(-((x / .045) ** 2)) : .012 * Math.exp(-((x / .05) ** 2)) * t, pl = sin(x * (58 - t * 16) + sin(z * 9) * 1.4) * .008 * sm(0, .35, t) + sin(x * 95) * .004 * (1 - t), q = abs(x) / w;
    const top = hoog * sqrt(max(.0, 1 - q ** 3.2)) - kuil + pl + noise(x * .5 + 4, z * .5 + 4, 6, 5, 220) * .02; let d = max((y - top) * .75, abs(x) - w - .012 * sin(z * 30)); d = smax(d, -(y + .005), .02); return smax(smax(d, z - e - .012 * sin(x * 22) - .006 * sin(x * 58), .012), .02 - z, .02);
  };
  out.romp = net(romp, [-.29, -.02, -.52], [.29, .29, .09], c, uv); out.benen = net(benen, [-.2, -.01, .0], [.2, .19, .68], c, uv);
  out.kort = net(rok(false), [-.3, -.02, .0], [.3, .24, .35], c, uv); out.lang = net(rok(true), [-.32, -.02, .0], [.32, .24, .66], c, uv);
  /* arm around the shoulder: x outwards, for the right side of the picture */
  const mouw = (x, y, z) => { let d = cap(x, y, z, [0, 0, 0], [.085, -.018, .235], .062, .05); d = smin(d, cap(x, y, z, [.085, -.018, .235], [.13, -.03, .43], .05, .052), .03); d -= plooi(x * 1.6 + 2, z * 1.4, .8) + .004 * sin(z * 85 + x * 30) * sm(.1, .25, z); return smax(d, -(hypot(x - .135, y + .03, z - .5) - .062), .012) };
  out.mouw = net(mouw, [-.1, -.11, -.1], [.22, .1, .48], c, uv);
  const hand = (x, y, z) => { let d = box(x, y - x * .15, z, [0, 0, .05], [.036, .0145, .044], .014); d = smin(d, cap(x, y, z, [0, .002, -.04], [0, 0, .02], .026, .025), .03);
    for (let i = 0; i < 4; i++) { const fx = -.027 + i * .018, l = [.052, .064, .06, .044][i], a = [fx, .001, .088], b = [fx * 1.12, .008, .088 + l * .52], e = [fx * 1.15, -.008, .088 + l]; d = smin(d, min(cap(x, y, z, a, b, .0098, .0088), cap(x, y, z, b, e, .0088, .0072)), .007) }
    return smin(d, min(cap(x, y, z, [-.03, -.002, .03], [-.056, .002, .062], .013, .011), cap(x, y, z, [-.056, .002, .062], [-.058, -.004, .092], .011, .0085)), .012) };
  out.hand = net(hand, [-.09, -.05, -.07], [.06, .05, .17], hi ? .0042 : .006, (x, y, z) => [x * 5, z * 5]);
  /* foot: +y = toes, +z = sole, for the right side of the picture (big toe on the inside, -x) */
  const voet = (x, y, z) => {
    let d = ell(x, y, z, [0, .012, .004], [.034, .038, .044]); d = smin(d, cap(x, y, z, [.012, .03, .006], [.016, .135, .006], .024, .026), .04); d = smin(d, cap(x, y, z, [-.004, .03, -.02], [-.012, .14, -.004], .028, .022), .04); d = smin(d, ell(x, y, z, [.001, .158, .006], [.045, .032, .021]), .035); d = smin(d, ell(x, y, z, [-.024, .152, .014], [.021, .026, .017]), .02); d = smin(d, cap(x, y, z, [0, .02, -.02], [0, .01, -.13], .036, .043), .05);
    const T = [[-.03, .2, .0155, .0145], [-.007, .206, .0092, .009], [.009, .2, .0086, .0084], [.0235, .191, .0082, .008], [.0365, .179, .008, .0078]];
    for (const [tx, ty, r] of T) d = smin(d, min(cap(x, y, z, [tx, ty - .03, .004], [tx, ty - .006, .003], r * .82), ell(x, y, z, [tx, ty, .006], [r, r * 1.15, r * 1.02])), .006);
    return d + .0012 * sin(y * 240 + x * 60) * Math.exp(-(((y - .09) / .03) ** 2)) * (z > 0 ? 1 : 0);
  };
  const vk = (x, y, z) => { const r = z > .012 && (y < .05 || y > .13) ? 1 : 0, vuil = sm(-.1, .5, fbm(x * 3 + 2, y * 3 + 2, 7, 7, 3, 230)) * (z > .005 ? .5 : .1); return [1 - vuil * .5, (r ? .9 : 1) - vuil * .52, (r ? .86 : 1) - vuil * .55] };
  out.voet = net(voet, [-.06, -.04, -.17], [.06, .235, .06], hi ? .0036 : .005, (x, y) => [x * 4, y * 4], vk);
  { const p = out.voet.attributes.position, q = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { const y = p.getY(i), z = p.getZ(i), t = max(0, y - .165), a = t * 22; q[i * 3 + 1] = t ? -(t - sin(a) / 22) * .9 : 0; q[i * 3 + 2] = t ? (1 - cos(a)) / 22 * 1.1 : 0 } out.voet.morphAttributes.position = [new THREE.BufferAttribute(q, 3)]; out.voet.morphTargetsRelative = true }
  const laars = (x, y, z) => { let d = cap(x, y, z, [0, .01, .0], [0, .19, .0], .046, .048); d = smin(d, cap(x, y, z, [0, .02, -.02], [0, .03, -.22], .054, .068), .05); d -= .004 * sin(z * 70 + y * 20) * sm(-.03, -.08, z); d = smax(d, z - .036, .008); const zool = max(hypot(max(abs(x) - .012, 0), max(abs(y - .1) - .1, 0)) - .043, abs(z - .038) - .008) - .003, hak = max(hypot(x, max(0, abs(y - .005) - .02)) - .04, abs(z - .05) - .012) - .003; return min(d, zool, hak) };
  out.laars = net(laars, [-.08, -.06, -.25], [.08, .27, .075], hi ? .0055 : .008, (x, y, z) => [x * 5, (y + z) * 5], (x, y, z) => z > .029 ? [.62, .6, .58] : [1, 1, 1]);
  const spijkers = []; for (const [x, y] of [[-.025, .06], [.025, .06], [-.032, .1], [0, .1], [.032, .1], [-.03, .14], [0, .14], [.03, .14], [-.018, .178], [.018, .178]]) spijkers.push(put(nagel(0, 0, 0, .0065), x, y, .048, PI / 2)); for (const [x, y] of [[-.02, -.01], [.02, -.01], [0, .018]]) spijkers.push(put(nagel(0, 0, 0, .006), x, y, .064, PI / 2)); out.spijkers = samen(spijkers);
  /* hood: open at the face, face towards +z, top of the head +y */
  const kap = (x, y, z) => { let d = ell(x, y, z, [0, .012, -.028], [.132, .158, .112]); d = smin(d, cap(x, y, z, [-.13, -.17, -.06], [.13, -.17, -.06], .062), .1); d -= plooi(x * 2 + 1, y * 2, .55) + .004 * sin(x * 50) * sm(-.06, -.16, y); const gat = ell(x, y, z, [0, .004, .07], [.094, .128, .13]), rand = abs(gat) - .012; d = smax(d, -gat, .014); return smin(d, max(rand, abs(d) - .012), .01) };
  out.kap = net(kap, [-.24, -.27, -.17], [.24, .2, .12], hi ? .007 : .0105, (x, y, z) => [(x + z * Math.tanh(x / .05)) * 6.5, y * 6.5]);
  const hoorn = (x, y, z) => { let d = 9; const P = [[.02, .1, -.02, .075], [.1, .19, -.03, .06], [.19, .2, -.02, .042], [.25, .13, .0, .02]]; for (let i = 0; i < 3; i++) d = smin(d, cap(abs(x), y, z, P[i], P[i + 1], P[i][3], P[i + 1][3]), .03); return d - plooi(x * 2, y * 2, .5) };
  out.nar = net(hoorn, [-.3, .0, -.14], [.3, .3, .08], c, (x, y) => [x * 6.5, y * 6.5]); out.bellen = samen([-1, 1].map(k => put(uvBox(new THREE.SphereGeometry(.019, 16, 12), 6), k * .258, .108, .003)));
  out.nek = net((x, y, z) => { let d = cap(x, y, z, [0, .1, -.62], [0, .085, -.42], .052, .062); return smin(d, ell(x, y, z, [0, .09, -.42], [.12, .055, .05]), .04) - .0025 * sin(z * 160) * sm(.12, .15, y) }, [-.16, .0, -.7], [.16, .18, -.35], .009, (x, y, z) => [x * 5, z * 5]);
  out.riem = (() => { const p = []; for (let i = 0; i <= 64; i++) { const a = i / 64 * 2 * PI; p.push([cos(a) * .181, .1 + sin(a) * (sin(a) > 0 ? .118 : .09), .046 + .004 * sin(a * 3)]) } const c2 = new THREE.CatmullRomCurve3(p.map(q => V(...q)), true), s = new THREE.Shape(); s.moveTo(-.003, -.02); s.lineTo(.004, -.018); s.lineTo(.004, .018); s.lineTo(-.003, .02); const g = new THREE.ExtrudeGeometry(s, { steps: 90, extrudePath: c2, bevelEnabled: false }); return uvBox(g, 6) })();
  out.gesp = samen([blok(.052, .009, .008, .003), blok(.052, .009, .008, .003), blok(.009, .05, .008, .003), blok(.009, .05, .008, .003), blok(.034, .005, .007, .002)].map((g, i) => put(g, [0, 0, -.022, .022, 0][i], [.022, -.022, 0, 0, 0][i], [0, 0, 0, 0, .004][i])));
  /* breastplate */
  const plaat = (x, y, z) => { const d = ell(x, y, z, [0, .112, -.215], [.214, .187 - (sqrt(x * x + .0009) - .03) * .16, .228]); const hals = hypot(x, (z + .44) * 1) - .088, arm = hypot(abs(x) - .248, z + .33) - .1; return smax(smax(smax(d, .105 - y, .01), -hals, .008), -arm, .008) - .003 * Math.exp(-((min(abs(hals - .012), abs(arm - .012)) / .006) ** 2)) };
  out.plaat = net(plaat, [-.23, .08, -.46], [.23, .33, .03], hi ? .0065 : .009, (x, y, z) => [x * 3, z * 3]); out.klink = samen([[-.13, -.12], [.13, -.12], [-.09, -.055], [.09, -.055], [0, -.04], [-.085, -.36], [.085, -.36]].map(([x, z]) => nagel(x, .112 + (.187 - abs(x) * .16) * sqrt(max(0, 1 - (x / .214) ** 2 - ((z + .215) / .228) ** 2)) - .001, z, .0085)));
  /* bandage across mask mouth and nose */
  out.zwachtel = net((x, y, z) => { const o = smin(ell(x, y, z, [0, -.012, -.01], [.104, .142, .106]), ell(x, y, z, [0, -.03, .07], [.036, .05, .05]), .045); let d = 9; for (let i = 0; i < 4; i++) { const t = y + .112 - i * .031 - x * (.18 * (i % 2 ? 1 : -1)); d = min(d, max(abs(o - .003 * (i % 2) - .002 * sin(x * 60 + i * 2)) - .0035, abs(t) - .0225)) } return d }, [-.13, -.17, -.05], [.13, .07, .15], hi ? .0045 : .0065, (x, y) => [x * 9, y * 9]);
  return out;
}
/* Carved festival masks. face +z, forehead +y. Vertex colours carry the paint. */
export function masker(k, hi) {
  const [lang, frons, lach, wang, breed] = [[.05, .3, 1, 1, 1], [.085, -.5, -.7, .5, .92], [.035, .1, 0, 1.25, 1.08], [.06, .7, .55, .6, .96]][k];
  const f = (x, y, z) => {
    const ax = abs(x) / breed; let d = ell(ax, y, z, [0, 0, 0], [.083, .118, .068]); d = smax(d, -z - .012, .012);
    d = smin(d, ell(ax, y, z, [.044, -.022, .047], [.024, .021, .017 + wang * .006]), .024); d = smin(d, cap(ax, y, z, [.012, .037 - frons * .007, .063], [.058, .037 + frons * .011, .045], .0085, .006), .014); d = smin(d, cap(ax, y, z, [0, .028, .066], [0, -.02, .068 + lang * .45], .0085, .0135), .014); d = smin(d, ell(ax, y, z, [0, -.023, .07 + lang * .42], [.018, .014, .018]), .014); d = smin(d, ell(ax, y, z, [0, -.095, .038], [.026, .02, .024]), .025);
    const mond = -.058 + lach * ax * ax * 9; d = smin(d, max(abs(hypot(max(ax - .024, 0), (y - mond)) - .0125) - .0035, abs(z - .062) - .02), .01);
    d = smax(d, -ell(ax, y, z, [.0315, .0125 + (ax - .03) * frons * .12, .062], [.0185, .0125, .034]), .005); d = smax(d, -max(hypot(max(ax - .024, 0), y - mond) - .009, .03 - z), .004);
    return d + .0011 * sin(y * 190 + sin(x * 40) * 2) * sm(.01, .03, z);
  };
  const verf = [[.86, .78, .62], [.55, .6, .5], [.82, .62, .46], [.72, .7, .66]][k];
  return net(f, [-.1, -.135, -.03], [.1, .13, .15], hi ? .0034 : .0048, (x, y) => [x * 4 + k * .31, y * 4], (x, y, z, nx, ny, nz) => {
    const ax = abs(x) / breed, mond = -.058 + lach * ax * ax * 9, dm = hypot(max(ax - .024, 0), y - mond), oog = hypot((ax - .0315) / .0185, (y - .0125) / .0125); let c = [...verf]; const m = (b, t) => { c = c.map((q, i) => q + (b[i] - q) * clamp(t, 0, 1)) };
    m([.62, .16, .1], sm(.032, .012, hypot(ax - .046, y + .022)) * .75); m([.55, .1, .07], sm(.022, .016, dm)); m([.12, .08, .06], sm(.006, 0, abs(y - .037 - (ax - .012) * frons * .4) - .003) * sm(.07, .06, ax) * .85); if (k === 1) m([.45, .5, .2], sm(.02, .05, y) * .5); if (k === 3) m([.16, .22, .34], sm(.05, .064, y) * .8);
    m([.03, .02, .02], sm(1.12, .86, oog) * sm(.06, .048, z)); m([.03, .02, .02], sm(.0098, .0075, dm) * sm(.066, .055, z)); const kier = sm(.35, -.1, nz) * .35; m([.18, .12, .07], kier); return c;
  });
}

/* ---------- tools: origin = the point that touches the body ---------- */
export function gereedschap() {
  const o = {};
  const bocht = t => [t * t * .035, t * .3, 0], schacht = buis(Array.from({ length: 9 }, (_, i) => bocht(i / 8)), t => .0032 * (1 - t * .72) + .0004, 40, 8, 12);
  const vaan = new THREE.PlaneGeometry(.075, .3, 6, 24), p = vaan.attributes.position; for (let i = 0; i < p.count; i++) { const t = p.getY(i) / .3 + .5, x = p.getX(i); p.setXYZ(i, x + t * t * .035, t * .3, -abs(x) * .28 + sin(t * 5) * .003) } vaan.computeVertexNormals(); o.veer = { schacht, vaan };
  const ring = (R, r) => { const g = new THREE.TorusGeometry(R, r, 14, 64); return uvBox(g.scale(1, 1.13, .8), 5) }, parels = []; for (let i = 0; i < 28; i++) { const a = i / 28 * 2 * PI; parels.push(put(uvBox(new THREE.SphereGeometry(.0042, 8, 6), 6), cos(a) * .086, sin(a) * .097, .004)) }
  const steel = put(lathe([[0, 0], [.009, .002], [.012, .012], [.008, .022], [.0085, .07], [.0125, .09], [.0095, .11], [.014, .128], [.008, .142], [0, .145]], 24, 6), 0, -.226, 0);
  o.spiegel = { rand: samen([ring(.082, .0085), ring(.074, .004), steel, ...parels, put(uvBox(new THREE.CylinderGeometry(.08, .08, .005, 48).scale(1, 1, 1.13), 5), 0, 0, -.005, PI / 2)]), glas: new THREE.CircleGeometry(.0735, 48).scale(1, 1.13, 1) };
  const as = [[0, .004, 0], [.012, .05, 0], [.04, .12, 0], [.09, .19, 0], [.15, .235, 0]], bel = t => .0145 + .034 * Math.pow(1 - t, 3.2);
  o.hoorn = { hout: buis(as, bel, 60, 28, 4), binnen: (() => { const g = buis(as, t => bel(t) * .93, 30, 28, 4), i = g.attributes.position; for (let k = 0; k < i.count; k += 3) { const a = [i.getX(k), i.getY(k), i.getZ(k)]; i.setXYZ(k, i.getX(k + 1), i.getY(k + 1), i.getZ(k + 1)); i.setXYZ(k + 1, ...a) } g.computeVertexNormals(); return g })(), band: samen([[.02, .0475], [.32, .0265], [.62, .0172], [.97, .0165]].map(([t, r]) => { const c = new THREE.CatmullRomCurve3(as.map(q => V(...q))), q = c.getPointAt(t), d = c.getTangentAt(t), g = new THREE.TorusGeometry(bel(t) + .0008, .0026, 10, 40); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), d)); return put(uvBox(g, 6), q.x, q.y, q.z) })) };
  const staaf = wobbel(buis([[0, 0, 0], [.004, .05, 0], [0, .2, 0], [.002, .36, 0], [0, .46, 0]], t => t < .1 ? .0022 + t * .045 : .0068, 60, 10, 6), .0012, 30), haak = buis([[.002, .07, 0], [.03, .064, 0], [.044, .04, 0], [.036, .018, 0]], t => .006 * (1 - t * .7), 20, 9, 6), draai = []; for (let k = 0; k < 4; k++) draai.push(buis(Array.from({ length: 24 }, (_, i) => { const a = i / 23 * 7 + k * PI / 2; return [cos(a) * .0065, .33 + i / 23 * .1, sin(a) * .0065] }), .0036, 40, 6, 6));
  o.pook = { ijzer: samen([staaf, haak, ...draai, put(uvBox(new THREE.TorusGeometry(.016, .004, 8, 24), 6), 0, .475, 0)]), greep: samen(Array.from({ length: 9 }, (_, i) => put(uvBox(new THREE.TorusGeometry(.0098, .0046, 7, 18), 6), 0, .342 + i * .0085, 0, PI / 2 + .12))), wol: wobbel(uvBox(new THREE.SphereGeometry(.024, 24, 16), 9), .003, 160) };
  o.zegel = { blok: put(blok(.215, .03, .13, .006, 4), 0, .015, 0), kraag: put(lathe([[0, 0], [.042, 0], [.044, .008], [.03, .014], [.026, .024], [0, .025]], 32), 0, .03, 0), knop: put(lathe([[0, 0], [.02, 0], [.024, .02], [.018, .045], [.03, .075], [.041, .105], [.036, .135], [.016, .15], [0, .151]], 36, 5), 0, .053, 0), letter: put(blok(.2, .006, .115, .002, 6), 0, -.002, 0) };
  o.bout = { hout: put(cyl(.0052, .0052, .3, 12), 0, 0, 0), ijzer: samen([put(cyl(.0075, .006, .02, 12), 0, .0, 0), put(cyl(.0062, .0062, .012, 12), 0, .292, 0)]), veren: samen([0, 1, 2].map(i => { const s = new THREE.Shape(); s.moveTo(.004, 0); s.lineTo(.024, .022); s.lineTo(.022, .075); s.lineTo(.004, .085); return uvBox(new THREE.ExtrudeGeometry(s, { depth: .0022, bevelSize: .0006, bevelThickness: .0006, bevelSegments: 1 }).rotateY(i * 2 * PI / 3).translate(0, .2, 0), 8) })) };
  const lk = (d => uvBox(new THREE.TorusGeometry(.011, .0032, 7, 16).scale(.72, 1.25, 1), 8))(); o.schakel = lk; return o;
}

/* ---------- the cellar ---------- */
export function kelder() {
  const L = { hout: [], donker: [], ijzer: [], messing: [], steen: [], was: [], leer: [], linnen: [], groen: [], bruin: [], aarde: [], boek: [], bot: [] }, a = (k, ...g) => L[k].push(...g), Y = -.86;
  /* table: five planks, breadboard ends, iron straps with bolts, sturdy legs and stretchers */
  for (let i = 0; i < 5; i++) { const w = .29, x = -.6 + i * .3; a('hout', put(wobbel(blok(w + (i % 2) * .004, .07, 2.02, .009, 1.7), .0018, 5), x, -.035 - .002 * (i % 3), 0)) }
  for (const z of [-1.055, 1.055]) a('hout', put(wobbel(blok(1.52, .074, .09, .01, 1.7, 'x'), .0015), 0, -.036, z));
  for (const z of [-.8, .82]) { a('ijzer', put(wobbel(blok(1.525, .006, .05, .0025, 3), .0012, 12), 0, .0015, z)); for (let i = 0; i < 5; i++) for (const k of [-.09, .09]) a('ijzer', nagel(-.6 + i * .3 + k, .004, z, .0115)) }
  for (const x of [-.64, .64]) for (const z of [-.9, .9]) a('donker', put(blok(.12, .8, .12, .014, 2), x, Y + .4, z)); for (const x of [-.64, .64]) a('donker', put(blok(.07, .1, 1.7, .01, 2, 'z'), x, Y + .2, 0)); a('donker', put(blok(1.3, .12, .05, .008, 2, 'x'), 0, -.13, .95), put(blok(1.3, .12, .05, .008, 2, 'x'), 0, -.13, -.95));
  /* back shelves, left */
  const S = [-1.75, -2.28]; for (const y of [-.32, .18, .68]) a('donker', put(wobbel(blok(1.35, .04, .32, .007, 2, 'x'), .002), S[0], y, S[1])); for (const x of [-2.4, -1.1]) a('donker', put(blok(.05, 1.75, .3, .008, 2), x, .02, S[1]));
  const pot = (x, y, z, r, h, soort, m) => { const g = put(lathe([[0, 0], [r * .72, 0], [r * .8, h * .03], [r * (soort ? 1 : .86), h * .35], [r * .95, h * .66], [r * .55, h * .82], [r * .5, h * .88], [r * .62, h * .97], [r * .55, h], [r * .42, h * .97]], 28, 3), x, y, z); a(m, g); if (soort) a('linnen', put(wobbel(lathe([[0, h * .055], [r * .5, h * .05], [r * .7, 0], [r * .78, -h * .1]], 26), .002, 60), x, y + h * .97, z)) };
  pot(-2.2, -.3, -2.26, .1, .24, 1, 'aarde'); pot(-1.95, -.3, -2.2, .075, .19, 0, 'groen'); pot(-1.76, -.3, -2.28, .085, .26, 1, 'aarde'); pot(-1.5, -.3, -2.22, .06, .28, 0, 'bruin'); pot(-1.36, -.3, -2.26, .055, .23, 0, 'groen'); pot(-2.2, .2, -2.24, .07, .27, 0, 'groen'); pot(-2.03, .2, -2.27, .06, .22, 0, 'bruin'); pot(-1.35, .2, -2.24, .09, .2, 1, 'aarde'); pot(-1.8, .7, -2.25, .1, .25, 1, 'aarde'); pot(-1.45, .7, -2.25, .07, .22, 0, 'groen');
  let bx = -1.86; for (const [w, h, r] of [[.05, .24, 0], [.035, .21, 0], [.06, .26, .02], [.04, .2, 0], [.05, .23, .16]]) { a('boek', put(blok(w, h, .17, .008, 3), bx + w / 2, .2 + h / 2, -2.24, 0, 0, r)); for (const q of [.2, .8]) a('messing', put(blok(w + .003, .006, .172, .002, 5), bx + w / 2, .2 + h * q, -2.24, 0, 0, r)); bx += w + .006 }
  /* barrels, right */
  const ton = (x, y, z, s, lig) => { const g = [], ij = []; for (let i = 0; i < 18; i++) { const p = []; const an = i / 18 * 2 * PI, st = new RoundedBoxGeometry(.108, .86, .03, 3, .006, 1); const b = new THREE.BoxGeometry(.112, .86, .03, 2, 14, 1), q = b.attributes.position; for (let k = 0; k < q.count; k++) { const yy = q.getY(k) / .43, R = .3 + .062 * (1 - yy * yy), sch = R / .362, ed = 1 - .02 * sm(.8, 1, abs(q.getX(k)) / .056); q.setXYZ(k, q.getX(k) * sch * .985, q.getY(k), (R + q.getZ(k)) * ed) } b.computeVertexNormals(); g.push(put(uvBox(b, 2.2), 0, 0, 0, 0, an, 0)) }
    for (const h of [-.37, -.2, .2, .37]) { const R = .318 + .062 * (1 - (h / .43) ** 2); ij.push(put(uvBox(new THREE.CylinderGeometry(R + .002, R, .042, 48, 1, true), 3), 0, h, 0), put(uvBox(new THREE.TorusGeometry(R, .003, 6, 48), 3), 0, h + .021, 0, PI / 2), put(uvBox(new THREE.TorusGeometry(R, .003, 6, 48), 3), 0, h - .021, 0, PI / 2)) } g.push(put(uvBox(new THREE.CylinderGeometry(.3, .3, .03, 40), 2), 0, .39, 0), put(uvBox(new THREE.CylinderGeometry(.3, .3, .03, 40), 2), 0, -.39, 0));
    const m = q => put(q.scale(s, s, s), x, y, z, lig ? PI / 2 : 0, 0, lig ? .3 : 0); a('donker', m(samen(g))); a('ijzer', m(samen(ij))) };
  ton(1.75, Y + .39, -2.0, .9); ton(2.05, Y + .36, -1.25, .84); ton(1.18, Y + .33, -2.2, .76); ton(1.62, Y + 1.04, -2.12, .62, true);
  /* chest, stool, bucket, broom, rope, cable-thick chain on the back wall */
  a('donker', put(blok(.75, .3, .42, .012, 2, 'x'), -1.85, Y + .16, -.75, 0, .5)); a('donker', put(uvBox(new THREE.CylinderGeometry(.209, .209, .75, 32).scale(.62, 1, 1), 2, 0, 0, 'y'), -1.85, Y + .31, -.75, 0, .5, PI / 2)); for (const q of [-.25, 0, .25]) a('ijzer', put(blok(.045, .31, .43, .004, 3), -1.85 + cos(.5) * q, Y + .16, -.75 - sin(.5) * q, 0, .5));
  a('hout', put(cyl(.19, .19, .045, 30), 1.42, Y + .44, .35)); for (let i = 0; i < 3; i++) a('donker', put(cyl(.024, .019, .46, 12), 1.42 + cos(i * 2.1) * .15, Y, .35 + sin(i * 2.1) * .15, sin(i * 2.1) * .12, 0, -cos(i * 2.1) * .12)); a('linnen', put(wobbel(blok(.26, .035, .2, .014, 3), .006, 25), 1.4, Y + .503, .33, 0, .4), put(wobbel(blok(.24, .03, .19, .012, 3), .006, 25), 1.43, Y + .535, .35, 0, .2));
  a('donker', put(lathe([[0, .01], [.13, .01], [.135, 0], [.17, .27], [.158, .27], [.125, .03], [0, .03]], 30, 2.5), -1.25, Y, .55)); for (const h of [.05, .2]) a('ijzer', put(uvBox(new THREE.TorusGeometry(.139 + h * .13, .006, 6, 40).scale(1, 1, 2.2), 4), -1.25, Y + h, .55, PI / 2)); a('ijzer', buis(Array.from({ length: 13 }, (_, i) => { const t = i / 12 * PI; return [-1.25 + cos(t) * .165, Y + .26 + sin(t) * .06, .55 + sin(t) * .16] }), .004, 30, 6));
  for (let i = 0; i < 5; i++) a('linnen', put(uvBox(new THREE.TorusGeometry(.15 - i * .006, .014, 8, 40), 7), 1.25, Y + .018 + i * .024, -1.15, PI / 2 + .05 * sin(i * 3), 0, i));
  for (const [x0, n] of [[-.55, 19], [.5, 15]]) for (let i = 0; i < n; i++) a('ijzer', put(uvBox(new THREE.TorusGeometry(.022, .0062, 7, 16).scale(.72, 1.25, 1), 6), x0 + sin(i * .7) * .004, 1.05 - i * .043, -2.53, 0, i % 2 ? PI / 2 : .1, 0));
  a('bot', put(net((x, y, z) => { let d = ell(x, y, z, [0, .02, -.015], [.07, .075, .09]); d = smin(d, box(x, y, z, [0, -.045, .045], [.038, .03, .035], .015), .03); const ax = abs(x); d = smax(d, -ell(ax, y, z, [.03, .0, .078], [.019, .018, .03]), .008); d = smax(d, -ell(ax, y, z, [.004, -.028, .085], [.009, .014, .02]), .006); return d + .0018 * sin(x * 260) * sm(-.045, -.055, y) * sm(.05, .07, z) }, [-.09, -.09, -.12], [.09, .11, .1], .006, (x, y, z) => [x * 4, (y + z) * 4]), -1.62, .79, -2.2, 0, .5));
  /* candle holders and wax, day candle, all placed by the scene */
  L.houder = samen([lathe([[0, 0], [.062, 0], [.066, .006], [.058, .012], [.02, .014], [.016, .03], [.024, .038], [.024, .05], [.019, .05], [.017, .04], [0, .04]], 36, 5), put(uvBox(new THREE.TorusGeometry(.021, .0045, 8, 24), 6), .083, .012, 0, PI / 2)]);
  L.kaars = (r, h) => { const g = net((x, y, z) => { let d = max(hypot(x, z) - r, y - h, -y); d = smax(d, -ell(x, y, z, [0, h + .004, 0], [r * .72, .012, r * .72]), .004); for (let i = 0; i < 7; i++) { const an = i * 2.4 + r * 100, l = h * (.25 + .65 * abs(sin(i * 5.3 + r * 77))); d = smin(d, cap(x, y, z, [cos(an) * r, h - .004, sin(an) * r], [cos(an) * (r + .002), h - l, sin(an) * (r + .002)], .0032, .0048), .006) } return smin(d, max(hypot(x, z) - r - .012 + .003 * sin(Math.atan2(z, x) * 5), abs(y - .003) - .004), .008) }, [-r - .02, -.004, -r - .02], [r + .02, h + .01, r + .02], .0042, (x, y, z) => [Math.atan2(z, x) * r * 3, y * 3]); return g };
  L.lont = buis([[0, 0, 0], [.001, .01, 0], [.004, .018, .001]], .0013, 8, 6);
  L.kom = lathe([[0, .004], [.04, .004], [.044, 0], [.075, .02], [.098, .055], [.104, .062], [.1, .064], [.092, .054], [.07, .026], [.04, .012], [0, .011]], 48, 5);
  /* stretcher the bodies arrive on */
  const baar = []; for (let i = 0; i < 3; i++) baar.push(put(wobbel(blok(.245, .026, 1.94, .007, 2), .0015), -.25 + i * .25, .016, -.02)); for (const z of [-.72, .1, .8]) baar.push(put(blok(.76, .02, .05, .006, 2, 'x'), 0, .004, z)); L.baar = samen(baar); L.ringen = samen([-1, 1].flatMap(x => [-.8, .8].map(z => put(uvBox(new THREE.TorusGeometry(.026, .0055, 8, 24), 5), x * .385, .03, z, 0, PI / 2 * 0, 0))));
  L.kussen = net((x, y, z) => box(x, y, z, [0, .045, 0], [.17, .035 - .05 * x * x, .1], .034) - plooi(x * 2, z * 2, .5), [-.2, -.01, -.13], [.2, .11, .13], .009, doekUV(6));
  L.bord = samen([put(wobbel(blok(.53, .014, .36, .005, 3, 'x'), .001), 0, 0, 0), ...[-.235, .235].map(x => put(blok(.03, .02, .36, .005, 3), x, -.004, 0))]);
  for (const k of Object.keys(L)) if (Array.isArray(L[k])) L[k] = L[k].length ? samen(L[k]) : null; return L;
}
