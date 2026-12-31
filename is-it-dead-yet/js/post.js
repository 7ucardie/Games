/* Post-processing: ambient occlusion, depth of field, bloom, ACES, vignette, grain. Three small passes plus one final pass. */
import * as THREE from 'three';

const VERT = 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }';
const AO = `precision highp float; varying vec2 u; uniform sampler2D d; uniform vec2 nf, tan2, px; 
float lin(vec2 p){ float z=texture2D(d,p).x*2.-1.; return 2.*nf.x*nf.y/(nf.y+nf.x-z*(nf.y-nf.x)); }
vec3 pos(vec2 p){ float z=lin(p); return vec3((p*2.-1.)*tan2*z,-z); }
void main(){
  vec3 P=pos(u); if(-P.z>7.){ gl_FragColor=vec4(1.); return; }
  vec3 r=pos(u+vec2(px.x,0.))-P, l=P-pos(u-vec2(px.x,0.)), t=pos(u+vec2(0.,px.y))-P, b=P-pos(u-vec2(0.,px.y));
  vec3 N=normalize(cross(abs(r.z)<abs(l.z)?r:l, abs(t.z)<abs(b.z)?t:b));
  vec2 c=mod(floor(gl_FragCoord.xy),4.); float a0=fract((c.x*4.+c.y)*.618034)*6.2832, o=0.;
  for(int i=0;i<TAPS;i++){ float f=(float(i)+.5+fract((c.y*4.+c.x)*.7548))/float(TAPS), a=a0+float(i)*2.39996; vec2 q=u+vec2(cos(a),sin(a))*f*.17/(-P.z*tan2);
    vec3 v=pos(q)-P; float m=dot(v,v); o+=max(0.,dot(v,N)/sqrt(m+1e-5)-.12)*smoothstep(.09,.0,m*1.6); }
  gl_FragColor=vec4(vec3(clamp(1.-o*2.1/float(TAPS),0.,1.)),1.); }`;
// ok(): a calculation without an answer (NaN) in one pixel would spread through the glow and turn the whole picture black, which is what iPhones do
const OK = 'vec3 ok(vec3 c){uvec3 b=floatBitsToUint(c)&0x7f800000u;return b.x==0x7f800000u||b.y==0x7f800000u||b.z==0x7f800000u?vec3(0.):c;}';
const DOWN = `varying vec2 u; uniform sampler2D t; uniform vec2 px; uniform float drempel;
${OK}
void main(){ vec3 c=vec3(0.); float w=0.; for(int i=0;i<4;i++){ vec3 s=min(ok(texture2D(t,u+px*(vec2(float(i/2),float(i-(i/2)*2))*2.-1.)).rgb),vec3(30.)); float l=1./(1.+max(s.r,max(s.g,s.b))); c+=s*l; w+=l; }
  c/=w; float b=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(c*max(0.,b-drempel)/max(b,1e-4),1.); }`;
const BLUR = `varying vec2 u; uniform sampler2D t; uniform vec2 px; void main(){ vec3 c=texture2D(t,u).rgb*.227; c+=(texture2D(t,u+px*1.385).rgb+texture2D(t,u-px*1.385).rgb)*.316; c+=(texture2D(t,u+px*3.231).rgb+texture2D(t,u-px*3.231).rgb)*.0703; gl_FragColor=vec4(c,1.); }`;
const EIND = `precision highp float; varying vec2 u; uniform sampler2D t,d,ao,b1,b2; uniform vec2 nf, px, aopx, scherp; uniform float tijd, bel, dof, flits, bloed;
float lin(float x){ float z=x*2.-1.; return 2.*nf.x*nf.y/(nf.y+nf.x-z*(nf.y-nf.x)); }
float coc(vec2 p){ float z=lin(texture2D(d,p).x); return clamp(max(scherp.x-z,0.)*1.6+max(z-scherp.y,0.)*.62,0.,1.); }
${OK}
vec3 kleur(vec2 p){ vec3 c=min(ok(texture2D(t,p).rgb),vec3(40.));
#ifdef USE_AO
  float a=(texture2D(ao,p+aopx*vec2(-1.,-1.)).r+texture2D(ao,p+aopx*vec2(1.,-1.)).r+texture2D(ao,p+aopx*vec2(-1.,1.)).r+texture2D(ao,p+aopx).r)*.25; c*=mix(vec3(.05,.035,.03),vec3(1.),a);
#endif
  return c; }
vec3 aces(vec3 v){ v=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*v; vec3 a=v*(v+.0245786)-.000090537,b=v*(.983729*v+.432951)+.238081; return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.); }
float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
void main(){
  vec3 c=kleur(u);
#ifdef USE_DOF
  float r=coc(u)*dof; float w=1.; vec3 s=c;
  for(int i=0;i<26;i++){ float f=sqrt((float(i)+.5)/26.), a=float(i)*2.39996+h(gl_FragCoord.xy)*.35; vec2 q=u+vec2(cos(a),sin(a))*f*dof*px; float cq=coc(q)*dof; float k=smoothstep(f*dof-1.5,f*dof+1.5,cq)*step(.4,cq); vec3 v=min(kleur(q),vec3(5.)); k*=1.+min(max(v.r,v.g),3.)*.25; s+=v*k; w+=k; }
  c=mix(c,s/w,smoothstep(.3,1.6,max(r,(w-1.)*.12*dof)));
#endif
  c+=texture2D(b1,u).rgb*.10+texture2D(b2,u).rgb*.17; c*=bel*(1.+flits);
  vec2 v=u-.5; float vg=1.-smoothstep(.28,.86,length(v*vec2(1.,.94)))*.72; c*=vg; c=mix(c,c*vec3(1.5,.32,.26),bloed*smoothstep(.15,.7,length(v)));
  c=aces(c*1.45); c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,.93); c=pow(c,vec3(1./2.2));
  float g=h(gl_FragCoord.xy+fract(tijd)*61.)-.5; c+=g*.032*(1.-c*.6); gl_FragColor=vec4(c,1.); }`;

export function createPost(renderer) {
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), sc = new THREE.Scene(); quad.frustumCulled = false; sc.add(quad);
  const mat = (f, uni, defines = {}) => new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: f, uniforms: Object.fromEntries(Object.entries(uni).map(([k, v]) => [k, { value: v }])), defines, depthTest: false, depthWrite: false, toneMapped: false });
  const v2 = () => new THREE.Vector2(), HF = { type: THREE.HalfFloatType, depthBuffer: false }, black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); black.needsUpdate = true;
  let rt = [], main, ao, half, b1, b1b, b2, b2b, aoM, eind; const down = mat(DOWN, { t: null, px: v2(), drempel: 0 }), blur = mat(BLUR, { t: null, px: v2() });
  const pas = (m, doel) => { quad.material = m; renderer.setRenderTarget(doel); renderer.render(sc, cam) };
  const api = {
    get main() { return main }, belichting: 1, flits: 0, bloed: 0, scherp: [1.2, 3.7],
    maat(w, h, q) { // q: quality settings
      rt.forEach(r => r.dispose()); aoM?.dispose(); eind?.dispose(); api.q = q; const mk = (a, b, o) => { const r = new THREE.WebGLRenderTarget(Math.max(1, a | 0), Math.max(1, b | 0), o); rt.push(r); return r }; rt = [];
      main = mk(w, h, { type: THREE.HalfFloatType, samples: q.msaa, depthTexture: new THREE.DepthTexture(w, h, THREE.UnsignedIntType) });
      if (q.ao) ao = mk(w / 2, h / 2, { depthBuffer: false }); half = mk(w / 4, h / 4, HF); b1 = mk(w / 4, h / 4, HF); b1b = mk(w / 4, h / 4, HF); b2 = mk(w / 16, h / 16, HF); b2b = mk(w / 16, h / 16, HF);
      aoM = mat(AO, { d: main.depthTexture, nf: v2(), tan2: v2(), px: new THREE.Vector2(2 / w, 2 / h) }, { TAPS: q.ao || 1 });
      const def = {}; if (q.ao) def.USE_AO = 1; if (q.dof) def.USE_DOF = 1;
      eind = mat(EIND, { t: main.texture, d: main.depthTexture, ao: q.ao ? ao.texture : black, b1: b1.texture, b2: b2.texture, nf: v2(), px: new THREE.Vector2(1 / w, 1 / h), aopx: new THREE.Vector2(2 / w, 2 / h), scherp: v2(), tijd: 0, bel: 1, dof: h / 95, flits: 0, bloed: 0 }, def);
    },
    render(scene, camera, tijd) {
      renderer.setRenderTarget(main); renderer.render(scene, camera); const T = Math.tan(camera.fov * Math.PI / 360);
      if (api.q.ao) { const o = aoM.uniforms; o.nf.value.set(camera.near, camera.far); o.tan2.value.set(T * camera.aspect, T); pas(aoM, ao) }
      const D = down.uniforms, B = blur.uniforms, soft = (a, b, w, h) => { B.t.value = a.texture; B.px.value.set(1 / w, 0); pas(blur, b); B.t.value = b.texture; B.px.value.set(0, 1 / h); pas(blur, a) };
      D.t.value = main.texture; D.px.value.set(1 / main.width, 1 / main.height); D.drempel.value = .9; pas(down, b1); soft(b1, b1b, b1.width, b1.height); D.t.value = b1.texture; D.px.value.set(1.5 / b1.width, 1.5 / b1.height); D.drempel.value = 0; pas(down, b2); soft(b2, b2b, b2.width, b2.height); soft(b2, b2b, b2.width / 2, b2.height / 2);
      const e = eind.uniforms; e.nf.value.set(camera.near, camera.far); e.scherp.value.set(...api.scherp); e.tijd.value = tijd; e.bel.value = api.belichting; e.flits.value = api.flits; e.bloed.value = api.bloed; pas(eind, null);
    }
  };
  return api;
}
