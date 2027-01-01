// CAMERA: omgevingsocclusie, zichtbare lichtbundel in de nevel, scherptediepte, bloom, ACES, vignet en korrel.
import * as THREE from 'three';
const VS = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const AUX = `#include <packing>
varying vec2 v; uniform sampler2D tD,tS; uniform mat4 iP,iV,lM; uniform vec3 cam,lP,lD,lC; uniform float lCos,time,near,far,haze; uniform int aoN,volN; uniform vec2 px;
float hash(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
vec3 vp(vec2 u){float d=texture2D(tD,u).x;vec4 q=iP*vec4(vec3(u,d)*2.-1.,1.);return q.xyz/q.w;}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec4 h=vec4(0.,1.,57.,58.)+dot(i,vec3(1.,57.,113.));vec4 a=fract(sin(h)*43758.5453),b=fract(sin(h+113.)*43758.5453);vec4 m=mix(a,b,f.z);return mix(mix(m.x,m.y,f.x),mix(m.z,m.w,f.x),f.y);}
void main(){vec3 p=vp(v);float z=-p.z,j=hash(gl_FragCoord.xy),ao=0.;
 if(aoN>0&&z<20.){vec3 dx=vp(v+vec2(px.x,0.))-p,dx2=p-vp(v-vec2(px.x,0.)),dy=vp(v+vec2(0.,px.y))-p,dy2=p-vp(v-vec2(0.,px.y));vec3 n=normalize(cross(abs(dx.z)<abs(dx2.z)?dx:dx2,abs(dy.z)<abs(dy2.z)?dy:dy2));float R=.42,sr=R/z*.8;
  for(int i=0;i<16;i++){if(i>=aoN)break;float f=(float(i)+j)/float(aoN),a=(float(i)+j)*2.39996*1.;vec2 o=vec2(cos(a),sin(a)*1.6)*f*sr;vec3 q=vp(v+o)-p;float l=length(q)+.0001;ao+=max(0.,dot(n,q)/l-.12)*smoothstep(R*1.6,0.,l);}ao=1.-clamp(ao/float(aoN)*2.3,0.,.85);if(z<.35)ao=1.;}else ao=1.;
 vec3 vol=vec3(0.);
 if(volN>0&&lC.r>0.){vec3 w=(iV*vec4(p,1.)).xyz-cam;float L=min(length(w),11.);vec3 d=normalize(w);float s=L/float(volN);
  for(int i=0;i<20;i++){if(i>=volN)break;float t=(float(i)+j)*s;vec3 q=cam+d*t,l=q-lP;float r=length(l);float c=dot(l/r,lD);float cone=smoothstep(lCos,mix(lCos,1.,.55),c);if(cone<=0.)continue;
   vec4 sc=lM*vec4(q,1.);vec3 u=sc.xyz/sc.w;float sh=step(u.z-.002,unpackRGBAToDepth(texture2D(tS,u.xy)));float n=.35+.9*n3(q*1.7+vec3(time*.09,-time*.05,time*.06))*n3(q*4.3-vec3(0.,time*.12,0.))*2.;vol+=lC*cone*sh*n*s/(1.+r*r*.7);}
  vol*=haze;}
 gl_FragColor=vec4(vol,ao);}`;
const BLUR = `varying vec2 v;uniform sampler2D tA,tD;uniform vec2 px;uniform float near,far;float lz(vec2 u){float d=texture2D(tD,u).x;return near*far/(far-d*(far-near));}
void main(){float z=lz(v),W=0.;vec4 s=vec4(0.);for(int y=-2;y<=1;y++)for(int x=-2;x<=1;x++){vec2 u=v+(vec2(x,y)+.5)*px;float w=1./(.02+abs(lz(u)-z)/z);s+=texture2D(tA,u)*w;W+=w;}gl_FragColor=s/W;}`;
// ok(): a calculation without an answer (NaN) in one pixel would spread through the glow and turn the whole picture black, which is what iPhones do
const OK = 'vec3 ok(vec3 c){uvec3 b=floatBitsToUint(c)&0x7f800000u;return b.x==0x7f800000u||b.y==0x7f800000u||b.z==0x7f800000u?vec3(0.):c;}';
const DOWN = `varying vec2 v;uniform sampler2D t;uniform vec2 px;uniform float first;${OK}void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,i==0||i==2?-1.:1.);vec3 s=min(ok(texture2D(t,v+o*px).rgb),vec3(30.));if(first>.5){float l=max(s.r,max(s.g,s.b));s*=max(0.,l-.9)/max(l,.001);}c+=s;}gl_FragColor=vec4(c*.25,1.);}`;
const UP = `varying vec2 v;uniform sampler2D t;uniform vec2 px;void main(){vec3 c=texture2D(t,v).rgb*4.;for(int i=0;i<4;i++){float a=float(i)*1.5708;c+=texture2D(t,v+vec2(cos(a),sin(a))*px*1.5).rgb*2.;c+=texture2D(t,v+vec2(cos(a+.785),sin(a+.785))*px*2.).rgb;}gl_FragColor=vec4(c/16.,1.);}`;
const FINAL = `varying vec2 v;uniform sampler2D tC,tA,tB,tD;uniform vec2 px;uniform float near,far,exposure,time,focus,ap,vig,panic,pulse,aspect,aoK,white,grain;uniform int dofN;
float lz(vec2 u){float d=texture2D(tD,u).x;return near*far/(far-d*(far-near));}float coc(float z){return clamp(ap*abs(1./focus-1./z)*1.,0.,1.);}
${OK}
vec3 get(vec2 u){vec4 a=texture2D(tA,u);return ok(texture2D(tC,u).rgb)*mix(1.,a.a,aoK)+a.rgb;}
vec3 aces(vec3 c){c=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*c;vec3 a=c*(c+.0245786)-.000090537,b=c*(.983729*c+.432951)+.238081;c=a/b;return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*c,0.,1.);}
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){vec2 c=v-.5;float r2=dot(c*vec2(aspect,1.)/max(aspect,1.)*1.25,c*vec2(aspect,1.)/max(aspect,1.)*1.25);vec2 ca=c*r2*(.006+panic*.014);vec3 col;
 float z=lz(v),k=coc(z);if(z<.7)k*=.22;if(dofN>0){vec3 s=get(v);float W=1.;float jit=h(v+fract(time))*6.283;for(int i=0;i<20;i++){if(i>=dofN)break;float a=float(i)*2.39996+jit,r=sqrt((float(i)+.5)/float(dofN));vec2 o=vec2(cos(a),sin(a)*aspect)*r*.0125;float zs=lz(v+o),ks=coc(zs);if(zs<.7)ks*=.22;float w=smoothstep(r-.25,r+.05,zs<z?ks:min(k,ks+.001)*1.);s+=get(v+o)*w;W+=w;}col=s/W;}else col=get(v);
 if(k<.1){col.r=mix(col.r,get(v+ca).r,1.);col.b=mix(col.b,get(v-ca).b,1.);}
 col+=texture2D(tB,v).rgb*.055;col*=exposure;float l=dot(col,vec3(.3,.6,.1));col=mix(vec3(l),col,1.-panic*.35);
 float vg=1.-smoothstep(.09,.62,r2*(1.+panic*1.3))*vig;col*=vg;col+=vec3(.055,.002,.0)*panic*(.3+pulse)*smoothstep(.08,.5,r2);
 col=aces(col*1.5);col=pow(col,vec3(1./2.2));float g=h(gl_FragCoord.xy*.7+fract(time*7.13)*97.)-.5;col+=g*grain*(1.15-l);col=mix(col,vec3(.84,.87,.92),white);gl_FragColor=vec4(col,1.);}`;
export function createPost(renderer, camera) {
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), sc = new THREE.Scene(); sc.add(quad); quad.frustumCulled = false; const u = v => ({ value: v }), mk = (f, uni) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: f, uniforms: uni, depthTest: false, depthWrite: false }), v2 = () => u(new THREE.Vector2());
  const nf = { near: u(camera.near), far: u(camera.far) }, aux = mk(AUX, { ...nf, tD: u(null), tS: u(null), iP: u(new THREE.Matrix4()), iV: u(new THREE.Matrix4()), lM: u(new THREE.Matrix4()), cam: u(new THREE.Vector3()), lP: u(new THREE.Vector3()), lD: u(new THREE.Vector3()), lC: u(new THREE.Color()), lCos: u(.86), time: u(0), haze: u(.00033), aoN: u(10), volN: u(12), px: v2() });
  const blur = mk(BLUR, { ...nf, tA: u(null), tD: u(null), px: v2() }), down = mk(DOWN, { t: u(null), px: v2(), first: u(0) }), up = mk(UP, { t: u(null), px: v2() }); up.blending = THREE.AdditiveBlending; up.transparent = true;
  const fin = mk(FINAL, { ...nf, tC: u(null), tA: u(null), tB: u(null), tD: u(null), px: v2(), exposure: u(1), time: u(0), focus: u(4), ap: u(.16), vig: u(.85), panic: u(0), pulse: u(0), aspect: u(1), aoK: u(.9), white: u(0), grain: u(.045), dofN: u(14) });
  let main, a1, a2, chain = []; const rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(Math.max(1, w | 0), Math.max(1, h | 0), { type: THREE.HalfFloatType, depthBuffer: false, ...o }), pass = (m, t) => { quad.material = m; renderer.setRenderTarget(t); renderer.render(sc, cam); };
  function dispose() { if (!main) return; main.depthTexture.dispose(); for (const t of [main, a1, a2, ...chain]) t.dispose(); }
  return { u: fin.uniforms, aux: aux.uniforms, resize(w, h, q) { dispose(); w *= q.scale; h *= q.scale; const dt = new THREE.DepthTexture(w | 0, h | 0, THREE.UnsignedIntType); main = rt(w, h, { depthBuffer: true, depthTexture: dt, samples: q.msaa }); a1 = rt(w / 2, h / 2); a2 = rt(w / 2, h / 2); chain = [1, 2, 3, 4, 5].map(i => rt(w / 2 ** i, h / 2 ** i)); fin.uniforms.aspect.value = w / h; aux.uniforms.aoN.value = q.ao; aux.uniforms.volN.value = q.vol; fin.uniforms.dofN.value = q.dof; fin.uniforms.tC.value = main.texture; fin.uniforms.tD.value = aux.uniforms.tD.value = blur.uniforms.tD.value = dt; aux.uniforms.px.value.set(1 / w, 1 / h); blur.uniforms.px.value.set(2 / w, 2 / h); fin.uniforms.tB.value = chain[0].texture; },
    render(scene, light, on) { renderer.setRenderTarget(main); renderer.clear(); renderer.render(scene, camera); const A = aux.uniforms; A.iP.value.copy(camera.projectionMatrixInverse); A.iV.value.copy(camera.matrixWorld); A.cam.value.setFromMatrixPosition(camera.matrixWorld); A.tS.value = light.shadow.map?.texture ?? null; A.lM.value.copy(light.shadow.matrix); light.getWorldPosition(A.lP.value); A.lD.value.copy(light.target.position).sub(A.lP.value).normalize(); A.lC.value.copy(light.color).multiplyScalar(light.intensity * on); A.time.value = fin.uniforms.time.value;
      const old = renderer.autoClear; renderer.autoClear = false; pass(aux, a1); blur.uniforms.tA.value = a1.texture; pass(blur, a2); fin.uniforms.tA.value = a2.texture; let s = main; chain.forEach((c, i) => { down.uniforms.t.value = s.texture; down.uniforms.px.value.set(.5 / c.width, .5 / c.height); down.uniforms.first.value = i ? 0 : 1; pass(down, c); s = c; }); for (let i = chain.length - 1; i > 0; i--) { up.uniforms.t.value = chain[i].texture; up.uniforms.px.value.set(1 / chain[i].width, 1 / chain[i].height); pass(up, chain[i - 1]); } pass(fin, null); renderer.autoClear = old; } };
}
