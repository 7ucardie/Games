// CANDLELIGHT. Dozens of candles would be far too heavy as real lamps. Each one is traced over the floor plan once,
// walls and closed doors included, and stored in a small light map that every material reads.
import * as THREE from 'three';
import { maze, opaque, at, clamp } from './rules.js';
const S = 136, CELL = .25, R = 6, W = R * 2 / CELL + 1 | 0, half = THREE.DataUtils.toHalfFloat, data = new Uint16Array(S * S * 4), tex = new THREE.DataTexture(data, S, S, THREE.RGBAFormat, THREE.HalfFloatType); tex.magFilter = tex.minFilter = THREE.LinearFilter; tex.needsUpdate = true;
const uni = { cM: { value: tex }, cK: { value: 1 } }, COL = [1, .5, .19];
export function lit(s) {
  Object.assign(s.uniforms, uni); if (s.fragmentShader.includes('sampler2D cM')) return;
  s.fragmentShader = 'uniform sampler2D cM;uniform float cK;\n' + s.fragmentShader.replace('#include <lights_fragment_end>', `{vec3 cw=cameraPosition+(vec4(-vViewPosition,0.)*viewMatrix).xyz,cn=inverseTransformDirection(normal,viewMatrix);vec2 cu=(cw.xz+cn.xz*.3)/34.;vec3 cl=texture2D(cM,cu).rgb;float a=cw.y-1.65;cl*=(1./(1.+a*a*.42))*(.72+.28*abs(cn.y)*(cw.y<1.65?sign(cn.y):-sign(cn.y))+.0);irradiance+=cl*cK;
  vec3 g=vec3(texture2D(cM,cu+vec2(.012,0.)).r-texture2D(cM,cu-vec2(.012,0.)).r,0.,texture2D(cM,cu+vec2(0.,.012)).r-texture2D(cM,cu-vec2(0.,.012)).r);float gl=length(g);if(gl>.001){vec3 L=normalize(vec3(g.x,gl*.35,g.z)),V=normalize(cameraPosition-cw),H=normalize(L+V);float ro=max(material.roughness,.08),sh=2./(ro*ro)-1.;reflectedLight.directSpecular+=cl*cK*pow(max(dot(cn,H),0.),sh)*(sh+2.)*.02*mix(.04,1.,material.specularColor.r)*max(0.,dot(cn,L));}}
#include <lights_fragment_end>`);
}
export function createGlow() {
  let maps = [], sum = 1e9; const acc = new Float32Array(S * S * 3);
  const trace = c => { // distance-weighted light with hard corners, one candle
    const m = new Float32Array(W * W), ox = c.x + c.nx * .12, oy = c.y + c.ny * .12, i0 = Math.round((ox - R) / CELL), j0 = Math.round((oy - R) / CELL); for (let j = 0; j < W; j++) for (let i = 0; i < W; i++) { const x = (i0 + i + .5) * CELL, y = (j0 + j + .5) * CELL, d = Math.hypot(x - ox, y - oy); if (d > R || at(opaque, x, y)) continue; let v = 1; const n = Math.ceil(d / .2); for (let k = 1; k < n; k++) if (at(opaque, ox + (x - ox) * k / n, oy + (y - oy) * k / n)) { v = 0; break; } if (v) m[j * W + i] = (1 / (.35 + d * d * .8)) * Math.pow(1 - d / R, 1.2) * c.i; } return { m, i0, j0 };
  };
  const compose = () => { acc.fill(0); maze.candles.forEach((c, q) => { const k = c.k, o = maps[q]; if (k < .01) return; for (let j = 0; j < W; j++) { const y = o.j0 + j; if (y < 0 || y >= S) continue; for (let i = 0; i < W; i++) { const x = o.i0 + i, v = o.m[j * W + i]; if (!v || x < 0 || x >= S) continue; const a = (y * S + x) * 3; acc[a] += v * k; } } });
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const a = y * S + x; let v = acc[a * 3]; if (!v && at(opaque, (x + .5) * CELL, (y + .5) * CELL)) { let n = 0; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const w = acc[((y + dy) * S + x + dx) * 3]; if (w > 0) { v += w; n++; } } if (n) v /= n; } for (let q = 0; q < 3; q++) data[a * 4 + q] = half(Math.min(60, v * COL[q])); data[a * 4 + 3] = half(1); } tex.needsUpdate = true; };
  return {
    rebuild() { maps = maze.candles.map(trace); sum = 1e9; }, door(d) { maze.candles.forEach((c, i) => { if (Math.hypot(c.x - d.x, c.y - d.y) < R + 1) maps[i] = trace(c); }); sum = 1e9; },
    tick(dt, T, light, x, y) { let s = 0; for (const c of maze.candles) { c.k = clamp(c.k + clamp((c.on ? 1 : 0) - c.k, -dt * 3.2, dt * 1.4)); s += c.k * (1 + (c.x * 7 + c.y) % 1); } if (Math.abs(s - sum) > .02) { compose(); sum = s; } uni.cK.value = 6.5 * light * (.95 + .035 * Math.sin(T * 7.3) + .03 * Math.sin(T * 12.7 + 2)); const i = Math.floor(x / CELL), j = Math.floor(y / CELL); return clamp((acc[(j * S + i) * 3] || 0) * .5); }
  };
}

