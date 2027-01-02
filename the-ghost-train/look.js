// The tunnels of The Ghost Train and how they are lit. tools/train builds every piece of tunnel once, with the light of its own candles worked out; here they are laid one behind the other while you ride, and taken up again behind you.
import * as T from 'three';
import {U,V,R,rnd,flames,sky,mist} from '../lobby/js/kit.js';
import {canvas} from '../lobby/js/textures.js';
import {unpack} from '../shared/unpack.js';
import {AIR,lit,surfaces,web} from '../shared/stone.js';
import {stuff,things} from '../shared/things.js';
import {PIECE,STEP,WAY,NAMES,FORKS,rails} from './rules.js';
export const here=f=>new URL(f,import.meta.url).href+new URL(import.meta.url).search;
const std=o=>new T.MeshStandardMaterial(o),v2=k=>new T.Vector2(k,k),clamp=(x,a,b)=>x<a?a:x>b?b:x,TR={};for(const k in PIECE)TR[k]=rails(k);
/** how far ahead and behind you pieces lie, in metres */
const AHEAD=78,BEHIND=9;
/** on the sign in front of a fork */
const SIGN={a:['BOILER|PIPES','BONE|HALL'],b:['DROWNED|TUNNEL','NARROW|SEAM']};
/** the water in the flooded tunnel: black, with the lamps in it. L = two lamps of that piece, in its own space */
const water=()=>new T.ShaderMaterial({uniforms:{t:U.t,L:{value:[V(-1.5,1.9,-3.2),V(1.5,1.9,-10.8)]},lamp:{value:V(0,0,0)},k:{value:1}},vertexShader:'varying vec3 p,e;uniform vec3 lamp;varying vec3 l;void main(){p=position;mat4 i=inverse(modelMatrix);e=(i*vec4(cameraPosition,1.)).xyz;l=(i*vec4(lamp,1.)).xyz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 p,e,l;uniform float t,k;uniform vec3 L[2];float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
 float w(vec2 q){return n2(q*2.3+vec2(t*.5,-t*.35))*.6+n2(q*5.7-vec2(t*.7,t*.4))*.28+n2(q*13.+vec2(-t,t*1.3))*.12;}
 void main(){vec2 q=p.xz;float a=w(q);vec3 n=normalize(vec3((a-w(q+vec2(.03,0.)))*2.6,1.,(a-w(q+vec2(0.,.03)))*2.6)),d=normalize(p-e),r=reflect(d,n);float f=.03+.97*pow(1.-max(0.,-dot(d,n)),5.);vec3 c=vec3(.004,.006,.006);
 for(int i=0;i<2;i++){vec3 g=L[i]-p;float s=dot(g,g);c+=vec3(1.,.55,.22)*(pow(max(0.,dot(r,g/sqrt(s))),90.)*5.+.05*max(0.,dot(r,g/sqrt(s))))*f*6./(1.+s*.25);}
 vec3 g=l-p;float s=dot(g,g);c+=vec3(1.,.72,.42)*(pow(max(0.,dot(r,g/sqrt(s))),40.)*3.+.10)*(.06+f)*k/(1.+s*.12);c+=vec3(.05,.045,.04)*f*(.5+a);
 gl_FragColor=vec4(c,1.);}`});
export async function lay(r,root){const[S,TH,B]=await Promise.all([surfaces(r,['wall','brick','floor','trim','oak','iron','coal','the-crypt/tex/bones']),things(r),unpack(here('train.bin'))]),X=B.extra,geo=B.geo,wood=(c,o={})=>[{...S.oak,color:c,...o},{grain:5.1,rough:.12}],trim=(k,c,o={},q={})=>[{normalMap:S.trim.normalMap,normalScale:v2(k),color:c,...o},{grain:2.7,rough:.1,...q}];
 const DEF={wall:[{...S.wall},{stone:1,grain:13}],brick:[{...S.brick},{stone:1,grain:6.1}],floor:[{...S.floor},{stone:1,grain:8.3,rough:.14}],trim:[{...S.trim},{stone:1,grain:3.1}],bones:[{...S.bones},{grain:5.3,rough:.1}],earth:[{...S.floor,color:'#5d4a34'},{stone:1,grain:4.1,rough:.5}],coal:[{...S.coal},{grain:3.7,rough:.1,shine:.11}],
  oak:wood('#ffffff'),red:wood('#d8301a'),cream:wood('#ffe9bd'),black:wood('#2c2b30'),iron:[{...S.iron,metalness:.35},{grain:2.3,rough:.12}],steel:[{normalMap:S.iron.normalMap,normalScale:v2(.25),color:'#aab2bd',metalness:.55,roughness:.38},{grain:2.3,rough:.1}],
  skin:[{...S.trim,color:'#ffdf9e'},{grain:3.1,rough:.14}],hair:trim(1,'#1c1713',{roughness:.92},{rough:.5}),cloth:trim(.5,'#8c877c',{roughness:.95}),leaf:trim(.2,'#1d3312',{roughness:.8}),glass:trim(.25,'#10170f',{roughness:.62}),wax:trim(.2,'#a8977a',{roughness:.62,emissive:'#6a3c14',emissiveIntensity:.3}),ember:trim(.6,'#3a1206',{roughness:1,emissive:'#ff4a0c',emissiveMap:S.brick.map,emissiveIntensity:3.2},{rough:.4})},make=(k,o={})=>{const[a,b]=DEF[k];return lit(std({...a}),{...b,...o})},M={};
 /* every piece comes back to its own beginning */const PARTS={};for(const p of B.parts){const[k,c]=p.name.split('@');if(!c)continue;geo[p.name].translate(-X.X[c],0,0);geo[p.name].computeBoundingSphere();(PARTS[c]??=[]).push([geo[p.name],M[p.mat]??=make(p.mat)])}
 const F=[],W=web(),wet=water(),fog=mist(34,[-13,13,-44,-3],.1,[9,1.5],'#8fa6c4',.13),graves=[],moon={value:V(0,1,0)},S_=sky(moon,.15);S_.frustumCulled=false;S_.renderOrder=-5;S_.visible=false;root.add(S_);
 const plane=(g,x,y,z,ry,m)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.rotation.y=ry;return o};
 /** one piece of tunnel: masonry, flames, cobwebs, and what else lies there */
 function build(name){const g=new T.Group(),m=X.mods[name]||{};g.matrixAutoUpdate=false;g.visible=false;for(const[q,k]of PARTS[name]){const o=new T.Mesh(q,k);o.receiveShadow=true;g.add(o)}
  const l=(m.flames||[]).filter(f=>f[3]<9),big=(m.flames||[]).filter(f=>f[3]>=20);g.userData.far=big;if(l.length){const f=flames(l.map(q=>[q[0],q[1]+.022,q[2]]));f.userData.big=.72;g.add(f);F.push(f)}
  for(const[x,y,z,ry,s]of m.webs||[])g.add(plane(new T.PlaneGeometry(s,s).translate(s/2,-s/2,0),x,y,z,ry,W));
  /* skulls and graves feel the nearest candles; where those are is filled in when the piece is laid */const own={uC:{value:Array.from({length:6},()=>new T.Vector4(0,-99,0,0))}},heads=m.heads||[];if(heads.length||m.graves){const t=stuff(TH.P,{near:own});for(const[x,y,z,ry,k]of heads){const o=plane(TH.geo.head,x,y+.40*k,z,ry,t);o.scale.setScalar(k);g.add(o)}const MID={stone:[1,.5],cross:[1,1],trough:[1,.5],coffin:[1,0]};for(const[k,x,y,z,ry,s,a]of m.graves||[]){const q=new T.Group(),o=new T.Mesh(TH.geo[k],t);o.position.set(-MID[k][0],k==='coffin'?.48:.42,0);q.add(o);if(k==='coffin')q.rotation.x=-1.45;q.position.set(x,y,z);q.rotation.y=ry;q.rotation.z=a;q.scale.setScalar(s);g.add(q)}g.userData.near=own}
  if(m.water){const o=new T.Mesh(new T.PlaneGeometry(3.7,PIECE[name].l).rotateX(-Math.PI/2).translate(0,m.water[0],-PIECE[name].l/2),wet);g.add(o)}if(name==='yard')g.add(fog);if(name==='fork'){const o=new T.Mesh(new T.PlaneGeometry(2.4,.46),std({transparent:true,roughness:.8}));o.position.set(0,2.09,-12.795);g.add(o);g.userData.sign=o}
  g.traverse(o=>{if(o!==g&&!o.isGroup){o.updateMatrix();o.matrixAutoUpdate=false}});root.add(g);g.userData.name=name;return g}
 const signs={};for(const k in SIGN){const t=canvas(1024,196,(c,w,h)=>{c.clearRect(0,0,w,h);c.font='700 82px "Palatino Linotype",Palatino,Georgia,serif';c.textAlign='center';c.textBaseline='middle';c.fillStyle='#f3deb0';SIGN[k].forEach((s,i)=>s.split('|').forEach((q,j)=>c.fillText(q,w*(.255+.49*i),h*(.27+.47*j))));c.globalCompositeOperation='destination-out';for(let i=0;i<700;i++){c.fillStyle=`rgba(0,0,0,${R()*.5})`;c.fillRect(R()*w,R()*h,1+R()*8,1+R()*3)}},true);signs[k]=std({map:t,transparent:true,roughness:.8,emissive:'#ffdf9e',emissiveMap:t,emissiveIntensity:.35,depthWrite:false})}
 const free={},take=n=>(free[n]??=[]).pop()||build(n);
 /* enough of everything beforehand, so that nothing has to be made while you ride */for(const[n,k]of Object.entries({start:1,brick:5,niche:2,bend:3,dip:1,crest:1,mine:4,minebend:2,bridge:3,bridgebend:1,mouthin:1,mouthout:1,bones:4,bonesend:2,pipes:5,flood:5,fork:1,exit:1,yard:1}))for(let i=0;i<k;i++)(free[n]??=[]).push(build(n));
 // ---------- laying ----------
 const line=new Map(),Q=new T.Matrix4(),E=new T.Euler(),q0=new T.Quaternion(),q1=new T.Quaternion(),p0=V(0,0,0),s0=V(1,1,1),I=new T.Matrix4();let mods=null,key='';
 const spot=(n,d,f,o)=>{const a=TR[n],i=clamp(d/STEP,0,a.length-1.001),j=i|0,k=i-j,u=a[j],v=a[j+1],l=(c)=>u[c]+(v[c]-u[c])*k;o.x=l(0)*f;o.y=l(1);o.z=l(2);o.a=l(3)*f;o.p=l(4);return o},tmp={};
 /** where the next piece begins: m = where this one begins */const end=(m,n,f)=>{const o=spot(n,1e9,f,tmp),l=PIECE[n].l-(TR[n].length-1)*STEP;return new T.Matrix4().compose(p0.set(o.x,o.y,o.z-l),q0.setFromEuler(E.set(o.p,o.a,0,'YXZ')),s0).premultiply(m)};
 const MIRROR=new T.Matrix4().makeScale(-1,1,1);
 /** puts a piece in its place */function down(id,n,f,m,way){let g=line.get(id);if(g)return g;g=take(n);line.set(id,g);g.matrix.copy(m);if(f<0&&n!=='fork')g.matrix.multiply(MIRROR);g.updateMatrixWorld(true);g.visible=true;const u=g.userData,l=X.mods[n]?.flames||[];u.fire=l.map(q=>{const v=p0.set(q[0],q[1]+.05,q[2]).applyMatrix4(g.matrix);return[v.x,v.y,v.z,q[3]]});
  if(u.near){const h=(X.mods[n].heads?.[0]||[0,0,-14]),k=l.map((q,i)=>[Math.hypot(q[0]-h[0],q[2]-h[2])/Math.sqrt(q[3]),i]).sort((a,b)=>a[0]-b[0]).slice(0,6);k.forEach(([,i],j)=>u.near.uC.value[j].set(...u.fire[i]))}
  if(u.sign)u.sign.material=signs[way]||signs.a;if(n==='yard'){moon.value.set(.10,.385,-.92).normalize().transformDirection(g.matrix);S_.visible=true}return g}
 const up=(id,g)=>{g.visible=false;if(g.userData.name==='yard')S_.visible=false;free[g.userData.name].push(g);line.delete(id)};
 const A={M,make,geo,S,X,F,TH,line,wet,moon,
  /** a new ride: everything is taken up */clear(){for(const[k,g]of[...line])up(k,g);mods=null},
  /** keeps what you can see laid out: run = the ride, s = where you are, back = how far behind you it must lie */
  show(run,s,back=BEHIND){if(mods!==run.mods){A.clear();mods=run.mods}const want=new Set();let m=I;mods.forEach((q,i)=>{q.m??=i?end(mods[i-1].m,mods[i-1].name,mods[i-1].flip):new T.Matrix4();/* the way a fork goes is only known later */if(q.f!==q.flip){q.f=q.flip;for(let j=i+1;j<mods.length;j++)mods[j].m=null}if(q.s0>s+AHEAD||q.s0+q.l<s-back)return;const id=q.way+i+(q.name==='fork'?'':q.flip);want.add(id);down(id,q.name,q.flip,q.m,q.way)});
   /* both ways behind a fork that is still to come */const k=run.fork;if(k&&k.s0<s+42){const n=mods.length;FORKS[k.way].forEach((w,i)=>{let a=end(k.m,'fork',i?-1:1);WAY[w].split(' ').slice(0,2).forEach((t,j)=>{const[,name,d]=t.match(/^([a-z]+)([<>]?)/),f=d==='>'?-1:1,id=w+(n+j)+f;want.add(id);down(id,name,f,a,w);a=end(a,name,f)})})}
   for(const[id,g]of[...line])if(!want.has(id))up(id,g)},
  /** the rails after s metres: o.p = where, o.q = which way, o.mod = the piece */
  at(s,o){const l=mods;let i=Math.min(o.i||0,l.length-1);while(i<l.length-1&&s>=l[i].s0+l[i].l)i++;while(i>0&&s<l[i].s0)i--;o.i=i;const q=l[i],d=s-q.s0,k=spot(q.name,d,q.flip,tmp);o.mod=q;if(d<0)k.z-=d;if(d>q.l){k.x-=Math.sin(k.a)*(d-q.l);k.z-=Math.cos(k.a)*(d-q.l)}o.p.set(k.x,k.y,k.z).applyMatrix4(q.m??I);o.q.setFromEuler(E.set(k.p,k.a,0,'YXZ')).premultiply(q1.setFromRotationMatrix(q.m??I));return o},
  /** how much candlelight there is here, and from which side */
  light(p,o={}){let e=0,x=0,y=0,z=0;for(const g of line.values())for(const f of g.userData.fire){const a=f[0]-p.x,b=f[1]-p.y,c=f[2]-p.z,d=a*a+b*b+c*c;if(d>70)continue;const k=f[3]/(d+.3),l=Math.sqrt(d)||1;e+=k;x+=a/l*k;y+=b/l*k;z+=c/l*k}o.e=e;o.x=e?x/e:0;o.y=e?y/e:1;o.z=e?z/e:0;return o}};return A}
export {T,U,V,R,rnd,AIR,lit,std};
