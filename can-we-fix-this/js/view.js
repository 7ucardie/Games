// 3D-weergave. Kent geen spelregels: leest de toestand en vertaalt schermpunten naar de 400x320-ruimte en terug.
import * as T from 'three';
import {Reflector} from 'three/addons/objects/Reflector.js';
import * as M from './models.js';
import {canvas,pcb,radial} from './textures.js';
import {Post} from './post.js';
const $=i=>document.getElementById(i),R=Math.random,rnd=(a,b)=>a+R()*(b-a),lerp=T.MathUtils.lerp,V3=(x,y,z)=>new T.Vector3(x,y,z);
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,TILT=-.36,FOV=38;
const C0=V3(0,2,0),rest=new T.Matrix4().compose(C0,new T.Quaternion().setFromAxisAngle(V3(1,0,0),TILT),V3(1,1,1)),restI=rest.clone().invert();
let r,scene,cam,post,W=1,H=1,ppu=100,dist=7,level,ratio=1,dev=null,pose='',poseT=0,open=0,openTo=0,mirror,cust,custPos=0,deco,time=0,look=V3(),shadowKey,fx,icons=[];
const mt=new T.Matrix4(),qq=new T.Quaternion(),sc=V3();
let G0='';
const rig=new T.Group(),tools=[],toolRoot=new T.Group(),tags=$('tags'),stamp={};let toolAt=V3(0,0,0),rings=[],lines,pts,solids,stand;

/* ---------- licht en ruimte ---------- */
function build(){
 scene=new T.Scene();scene.background=new T.Color('#050608');scene.fog=new T.FogExp2('#0a0d12',.022);cam=new T.PerspectiveCamera(FOV,1,.1,80);
 M.initMaterials();deco=M.props(scene);scene.add(rig);rig.position.copy(C0);rig.rotation.x=TILT;
 const key=shadowKey=new T.SpotLight('#ffdcb0',760,30,.55,.8,2);key.position.set(-3.6,8.2,6.4);key.target.position.set(.2,1.4,0);key.castShadow=true;key.shadow.bias=-.0004;key.shadow.normalBias=.02;key.shadow.radius=5;key.shadow.camera.near=3;key.shadow.camera.far=18;scene.add(key,key.target);
 const cool=new T.SpotLight('#5b9dff',300,24,.8,1,2);cool.position.set(5.5,5.6,-3.5);cool.target.position.set(0,1.6,0);scene.add(cool,cool.target);
 const neon=new T.PointLight('#ff2f58',34,12,2);neon.position.set(-2.75,2.2,-5.2);scene.add(neon);
 const wash=new T.SpotLight('#ffc58a',260,22,1.1,1,2);wash.position.set(-1,8.5,-1.5);wash.target.position.set(-1.5,2.5,-6);scene.add(wash,wash.target);
 // hanglamp met lichtkegel in de mist
 const lamp=M.pendant();lamp.position.set(-3.7,5.7,-2.6);scene.add(lamp);const ls=new T.SpotLight('#ffb765',330,14,.72,.6,2);ls.position.set(-3.7,5.6,-2.6);ls.target.position.set(-3.7,0,-2.4);scene.add(ls,ls.target);
 const cone=new T.Mesh(new T.CylinderGeometry(.7,3.9,5.4,48,1,true),new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{t:{value:0}},
  vertexShader:'varying vec3 n,e;varying float y;varying vec3 w;void main(){y=uv.y;vec4 p=modelViewMatrix*vec4(position,1.);w=position;n=normalMatrix*normal;e=-p.xyz;gl_Position=projectionMatrix*p;}',
  fragmentShader:'varying vec3 n,e,w;varying float y;uniform float t;void main(){float f=pow(abs(dot(normalize(n),normalize(e))),2.2);float s=.75+.25*sin(w.x*1.7+t*.3+sin(w.y*2.-t*.4)*1.3)*sin(w.z*2.1-t*.2);gl_FragColor=vec4(vec3(1.,.62,.3)*f*y*y*.2*s,1.);}'}));cone.position.set(-3.7,2.95,-2.6);cone.name='fx';scene.add(cone);deco.cone=cone;
 // raam met regen en stadslicht
 const win=new T.Group();win.position.set(3.7,4.5,-6.05);const glass=deco.rain=new T.ShaderMaterial({uniforms:{t:{value:0}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec2 u;uniform float t;
  float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  vec3 city(vec2 p){vec3 c=mix(vec3(.012,.02,.045),vec3(.05,.035,.06),smoothstep(.75,.1,p.y));for(int i=0;i<16;i++){float f=float(i);vec2 q=vec2(h(vec2(f,1.)),.1+h(vec2(f,2.))*.6);float r=.03+.05*h(vec2(f,3.)),d=length((p-q)*vec2(1.35,1.));vec3 k=h(vec2(f,4.))<.45?vec3(1.,.5,.14):h(vec2(f,5.))<.5?vec3(.2,.5,1.):vec3(1.,.12,.25);c+=k*smoothstep(r,r*.82,d)*(.3+.5*smoothstep(r*.6,r,d))*(.7+.3*sin(t*f*.13));}return c;}
  vec3 drop(vec2 p,float n,float s){vec2 g=p*vec2(n*2.2,n);float c=floor(g.x);g.y+=t*s*(.4+h(vec2(c,7.)))+h(vec2(c,3.))*9.;vec2 i=floor(g),f=fract(g)-.5;float a=h(i);vec2 o=vec2((a-.5)*.6,(fract(a*7.)-.5)*.4);vec2 d=(f-o)*vec2(1.,.62);float m=smoothstep(.2,.06,length(d))*step(.45,a);return vec3(d*m,m);}
  void main(){vec3 a=drop(u,9.,.55),b=drop(u+.37,17.,.0),c=drop(u+.71,31.,.0);vec2 o=(a.xy+b.xy*.8+c.xy*.6)*-1.9;vec3 k=city(u+o);float m=max(a.z,max(b.z,c.z));k*=.8+m*.9;k+=pow(m,3.)*.03;gl_FragColor=vec4(k*2.2,1.);}`});
 win.add(new T.Mesh(new T.PlaneGeometry(5,4.4),glass));const fr=M.materials().pl('#2a2521');for(const[x,y,w,h]of[[0,2.25,5.4,.24],[0,-2.25,5.6,.3],[-2.55,0,.24,4.6],[2.55,0,.24,4.6],[0,0,.13,4.4],[0,.6,5,.1]]){const b=new T.Mesh(M.box(w,h,.28,.03),fr);b.position.set(x,y,.08);b.receiveShadow=true;win.add(b)}scene.add(win);
 // neonletters
 const nt=canvas(1024,384,(c,w,h)=>{c.textAlign='center';c.lineJoin='round';c.font='italic bold 215px "Brush Script MT","Segoe Script",cursive,Georgia';for(const[l,k]of[[26,'#ff103040'],[14,'#ff2048a0'],[6,'#ffd0d8']]){c.lineWidth=l;c.strokeStyle=k;c.strokeText('Reparatie',w/2,h*.64)}});
 const sign=deco.sign=new T.Mesh(new T.PlaneGeometry(4.3,1.6),new T.MeshBasicMaterial({map:nt,transparent:true,blending:T.AdditiveBlending,depthWrite:false,color:new T.Color(3.4,3.4,3.4)}));sign.position.set(-2.9,1.75,-6.05);scene.add(sign);
 // klant
 cust=M.customer();cust.position.set(1.95,2.05,-3.5);scene.add(cust);
 // standaard waar het apparaat tegen leunt
 const m=M.materials();stand=new T.Group();const lip=new T.Mesh(M.box(2.3,.07,1,.03),m.dark),lp=new T.Mesh(M.box(2.3,.16,.06,.02),m.rubber);lp.position.set(0,.06,.5);const post1=new T.Mesh(new T.CylinderGeometry(.09,.12,1,24),m.steel),foot=new T.Mesh(M.box(2.1,.09,1.5,.04),m.dark);stand.add(lip,lp);stand.userData={lip,lp};for(const o of[lip,lp,post1,foot])o.castShadow=o.receiveShadow=true;rig.add(stand);foot.position.set(0,.1,-.1);post1.position.set(0,.3,-.2);scene.add(post1,foot);
 // natte plekken: echte spiegeling van de scène, vervormd en alleen waar het nat is
 mirror=new Reflector(new T.PlaneGeometry(13,8),{textureWidth:512,textureHeight:512,multisample:0,clipBias:.002,shader:{name:'wet',uniforms:{color:{value:null},tDiffuse:{value:null},textureMatrix:{value:null},t:{value:0}},
  vertexShader:'uniform mat4 textureMatrix;varying vec4 q;varying vec3 w,e;void main(){q=textureMatrix*vec4(position,1.);vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;e=cameraPosition-p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
  fragmentShader:`uniform sampler2D tDiffuse;varying vec4 q;varying vec3 w,e;
  float h(vec2 p){vec3 k=fract(vec3(p.xyx)*.1031);k+=dot(k,k.yzx+33.33);return fract((k.x+k.y)*k.z);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  float b(vec2 p){return n(p)*.55+n(p*2.1+3.)*.28+n(p*4.3+7.)*.17;}
  void main(){float s=b(w.xz*.8+2.6),pud=smoothstep(.57,.6,s+.22*smoothstep(1.3,.2,length(w.xz-vec2(-2.35,.55)))+.16*smoothstep(1.5,.3,length(w.xz-vec2(2.5,2.1))));float ed=pud*(1.-smoothstep(.6,.66,s));
   vec2 u=q.xy/q.w;vec2 j=vec2(n(w.xz*7.),n(w.xz*7.+9.))-.5;vec3 c=vec3(0.);for(int i=0;i<8;i++){float a=float(i)*2.4;c+=min(texture2D(tDiffuse,u+j*.006+vec2(cos(a),sin(a))*sqrt(float(i)/8.)*mix(.03,.0022,pud)).rgb,vec3(5.));}c/=8.;
   float f=.035+.965*pow(1.-max(normalize(e).y,0.),5.);float k=mix(.16*f+.015,min(1.,f*1.6+.1),pud);gl_FragColor=vec4(c*k+vec3(.01,.006,.003)*ed,k*.5+pud*.42);}`}});
 mirror.rotation.x=-Math.PI/2;mirror.position.set(0,.066,1.2);Object.assign(mirror.material,{transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor});scene.add(mirror);
 // los licht voor vonken, vuur, bliksem
 fx=new T.PointLight('#ffa040',0,9,2);scene.add(fx);
 for(let i=0;i<4;i++){const g=M.tool(i);g.quaternion.setFromUnitVectors(V3(0,1,0),V3(i===3?.75:.62,.6,.55).normalize());g.scale.setScalar(i===3?.55:.92);g.visible=false;tools.push(g);toolRoot.add(g)}scene.add(toolRoot);
 const st=canvas(512,256,(c,w,h)=>{c.strokeStyle=c.fillStyle='#b3180f';c.lineWidth=15;c.strokeRect(16,16,w-32,h-32);c.lineWidth=4;c.strokeRect(32,32,w-64,h-64);c.textAlign='center';c.font='900 130px Impact,"Arial Black",Arial';c.fillText('R.I.P.',w/2,150);c.font='bold 41px Impact,Arial';c.fillText('BEYOND REPAIR',w/2,208);c.globalCompositeOperation='destination-out';for(let i=0;i<900;i++){c.globalAlpha=R()*.8;c.beginPath();c.arc(R()*w,R()*h,R()*R()*5,0,7);c.fill()}});
 stamp.m=new T.Mesh(new T.PlaneGeometry(2.7,1.35),new T.MeshStandardMaterial({map:st,transparent:true,roughness:.5,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-6,emissive:'#b3180f',emissiveMap:st,emissiveIntensity:.35}));stamp.m.visible=false;stamp.m.rotation.z=.2;rig.add(stamp.m);
 for(let i=0;i<4;i++){const q=new T.Mesh(new T.TorusGeometry(.17,.014,8,36),new T.MeshBasicMaterial({color:new T.Color(4,2.4,.5),transparent:true}));q.visible=false;rig.add(q);rings.push(q)}
 particles();bake();
}
/** globale belichting: legt de werkplaats zelf vast als omgevingslicht, twee keer voor een extra weerkaatsing */
function bake(){const g=new T.PMREMGenerator(r),hide=[mirror,cust,toolRoot,rig,deco.cone,pts,lines],old=hide.map(o=>o.visible);hide.forEach(o=>o.visible=false);let e=null;
 for(let i=0;i<2;i++){const n=g.fromScene(scene,.02,.1,60,{position:V3(0,2.4,1.5)});e?.dispose();e=n;scene.environment=n.texture;scene.environmentIntensity=2.1}
 hide.forEach((o,i)=>o.visible=old[i]);g.dispose()}

/* ---------- deeltjes: rook, schuim, vuur (punten), vonken en bliksem (lijnen), schroeven en brokstukken (botsend) ---------- */
const MAXP=420,MAXL=700,P=[],B=[];
function particles(){
 const g=new T.BufferGeometry();for(const[n,k]of[['position',3],['d',4],['s',2]])g.setAttribute(n,new T.BufferAttribute(new Float32Array(MAXP*k),k).setUsage(T.DynamicDrawUsage));
 pts=new T.Points(g,new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,uniforms:{k:{value:1},fxp:{value:V3()},fxc:{value:new T.Color()}},
  vertexShader:'attribute vec4 d;attribute vec2 s;varying vec4 v;varying float a;varying vec3 l;uniform float k;uniform vec3 fxp,fxc;void main(){v=d;a=s.y;vec4 p=modelViewMatrix*vec4(position,1.);l=fxc*.02/(.4+dot(position-fxp,position-fxp));gl_PointSize=min(s.x*k/-p.z,400.);gl_Position=projectionMatrix*p;}',
  fragmentShader:`varying vec4 v;varying float a;varying vec3 l;float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  void main(){vec2 p=gl_PointCoord-.5;float c=cos(a),s=sin(a);p=mat2(c,-s,s,c)*p;float r=length(p)*2.,m=n(p*5.+v.w*37.)*.6+n(p*11.+v.w*71.)*.4,q=v.y;if(r>1.)discard;
   if(v.x<.5){float e=smoothstep(1.,.1,r+(m-.5)*.9)*q*.42;vec3 k=vec3(.055,.056,.062)*(1.1+(-p.y-p.x)*1.3)+l*.6;gl_FragColor=vec4(k*e,e);}
   else if(v.x<1.5){float e=smoothstep(1.,.15,r+(m-.5)*.7)*q*.6;vec3 k=vec3(.62,.67,.72)*(.75+(-p.y-p.x)*.8)*(.7+m*.5)+l;gl_FragColor=vec4(k*e,e);}
   else{float e=smoothstep(.95,.05,r+(m-.45)*1.3+(1.-q)*.6);vec3 k=mix(vec3(1.,.09,.01),vec3(1.,.55,.13),smoothstep(.1,.6,e*q))+vec3(.6,.5,.25)*smoothstep(.6,1.,e*q);gl_FragColor=vec4(k*e*4.6*smoothstep(0.,.25,q),e*.12);}}`}));pts.frustumCulled=false;scene.add(pts);
 const lg=new T.BufferGeometry();for(const n of['position','color'])lg.setAttribute(n,new T.BufferAttribute(new Float32Array(MAXL*6),3).setUsage(T.DynamicDrawUsage));
 lines=new T.LineSegments(lg,new T.LineBasicMaterial({vertexColors:true,transparent:true,blending:T.AdditiveBlending,depthWrite:false}));lines.frustumCulled=false;scene.add(lines);
 const m=M.materials();solids=[new T.InstancedMesh(new T.CylinderGeometry(.025,.02,.18,10),m.steel,24),new T.InstancedMesh(M.box(.2,.13,.05,.012),m.std({roughness:.75}),40)];solids.forEach(s=>{s.castShadow=true;s.frustumCulled=false;s.count=0;scene.add(s)});
}
const colors={'#fff':[9,9,9],'#ffe36b':[10,6.500,1.6],'#ffb02e':[11,4.200,.6],'#9fe8ff':[3,8,12]};
/** zelfde aanroep als het oude 2D-canvas: plaats en snelheid in schermpixels */
export function emit(k,x,y,vx,vy,life,rad,col){
 const u=1/ppu,o=unproject(x,y,openTo&&k!=='foam'?.28:.62),v=V3(vx*u,-vy*u,k==='spark'?rnd(-1,2.2):rnd(-.2,.8));
 if(k==='screw'||k==='bit'){B.push({k,p:o,v:V3(v.x*.8,v.y*.55,rnd(.8,2.6)),q:new T.Quaternion().random(),w:V3(rnd(-12,12),rnd(-12,12),rnd(-12,12)),life:k==='screw'?6:4,s:k==='bit'?rad/9:1,col:col&&new T.Color(col)});if(B.length>60)B.shift();return}
 if(P.length>=MAXP)P.shift();P.push({k,p:o,v,life,max:life,r:rad*u*(k==='spark'?1:k==='fire'?4.2:4.6),c:colors[col],a:R()*6,w:rnd(-1.2,1.2),n:R()});
}
function stepFx(dt,G){
 let n=0,l=0;const a=pts.geometry.attributes,L=lines.geometry.attributes,seg=(p,q,c,f=1,g=f)=>{if(l>=MAXL*2)return;L.position.setXYZ(l,p.x,p.y,p.z);L.color.setXYZ(l++,c[0]*f,c[1]*f,c[2]*f);L.position.setXYZ(l,q.x,q.y,q.z);L.color.setXYZ(l++,c[0]*g,c[1]*g,c[2]*g)};
 for(let i=P.length;i--;){const p=P[i];p.life-=dt;if(p.life<=0){P.splice(i,1);continue}const q=p.life/p.max;p.a+=p.w*dt;
  if(p.k==='spark'){p.v.y-=7*dt;if(p.p.y<.09&&p.v.y<0){p.v.y*=-.45;p.v.x*=.7;p.v.z*=.7}const t=p.p.clone();p.p.addScaledVector(p.v,dt);sc.copy(p.p).addScaledVector(p.v,-.03);seg(p.p,sc,p.c,Math.min(1,q*2),0);continue}
  p.v.multiplyScalar(Math.max(0,1-1.5*dt));if(p.k!=='foam')p.v.y+=dt*(p.k==='fire'?1.6:.5);p.p.addScaledVector(p.v,dt);if(p.p.y<.12)p.p.y=.12;
  const z=p.r*(p.k==='fire'?.45+q*.75:1.9-q);a.position.setXYZ(n,p.p.x,p.p.y,p.p.z);a.d.setXYZW(n,p.k==='smoke'?0:p.k==='foam'?1:2,p.k==='fire'?q:Math.min(1,q*1.4)*Math.min(1,(p.max-p.life)*9),0,p.n);a.s.setXY(n++,z,p.a)}
 if(G.arc>0)for(const c of deco.clips){const s=c.localToWorld(V3(0,.42,0)),e=C0.clone().add(V3(rnd(-.5,.5),rnd(-.5,.5),.8));for(let k=0;k<4;k++){let p=s;for(let i=1;i<=14;i++){const q=s.clone().lerp(e,i/14);if(i<14)q.add(V3(rnd(-.17,.17),rnd(-.17,.17),rnd(-.17,.17)));seg(p,q,[5,12,22]);p=q}}}
 for(const k of['position','d','s'])a[k].needsUpdate=true;pts.geometry.setDrawRange(0,n);L.position.needsUpdate=L.color.needsUpdate=true;lines.geometry.setDrawRange(0,l);
 const cnt=[0,0];for(let i=B.length;i--;){const b=B[i];b.life-=dt;if(b.life<=0){B.splice(i,1);continue}b.v.y-=9.8*dt;b.p.addScaledVector(b.v,dt);const g=.09;if(b.p.y<g){b.p.y=g;const hit=-b.v.y;b.v.y=hit>.5?hit*.38:0;b.v.x*=.72;b.v.z*=.72;b.w.multiplyScalar(hit>.5?.6:.1)}
  const w=b.w.length();if(w>.05)b.q.premultiply(qq.setFromAxisAngle(sc.copy(b.w).divideScalar(w),w*dt));const j=b.k==='bit'?1:0,s=solids[j];if(cnt[j]>=s.instanceMatrix.count)continue;s.setMatrixAt(cnt[j],mt.compose(b.p,b.q,sc.setScalar(b.s*Math.min(1,b.life*3))));if(j)s.setColorAt(cnt[j],b.col);cnt[j]++}
 solids.forEach((s,j)=>{s.count=cnt[j];s.instanceMatrix.needsUpdate=true;if(s.instanceColor)s.instanceColor.needsUpdate=true});
}

/* ---------- schermpunt <-> apparaatruimte ---------- */
const ray=new T.Raycaster(),nd=new T.Vector2(),base=new T.PerspectiveCamera();
function unproject(x,y,z){nd.set(x/W*2-1,1-y/H*2);ray.setFromCamera(nd,base);const o=ray.ray.origin.clone().applyMatrix4(restI),d=ray.ray.direction.clone().transformDirection(restI);return o.addScaledVector(d,(z-o.z)/d.z).applyMatrix4(rest)}
export const toDev=(x,y)=>{const p=unproject(x,y,openTo?.15:.5).applyMatrix4(restI);return[p.x*100+200,160-p.y*100]};
export const at=c=>{const p=V3(M.sx(c.x),M.sy(c.y),openTo?.15:.5).applyMatrix4(rest).project(base);return[(p.x+1)*W/2,(1-p.y)*H/2]};

/* ---------- apparaat ---------- */
/** GPU-geheugen vrijgeven; three laadt gedeelde stukken zo nodig zelf opnieuw */
const free=o=>o.traverse(k=>{if(!k.isMesh)return;k.geometry.dispose();for(const n of['map','bumpMap','emissiveMap'])if(k.material[n]?.isCanvasTexture)k.material[n].dispose()});
export function device(d,names){
 if(dev){if(stamp.m.parent!==rig)rig.add(stamp.m);rig.remove(dev.g);free(dev.g)}
 const D=d.D,m=M.device(d.id,D);dev={...m,d,parts:[]};const[x,y,w,h]=D.pcb,t=pcb(D,d.comps,names),mat=M.materials();
 const b=new T.Mesh(M.box(w/100,h/100,.06,.01),mat.std({color:'#14452b',roughness:.6})),f=new T.Mesh(new T.PlaneGeometry(w/100,h/100),mat.phy({...t,bumpScale:2.2,roughness:.42,metalness:.12,clearcoat:.5,clearcoatRoughness:.3}));
 b.position.set(M.sx(x+w/2),M.sy(y+h/2),-.031);f.position.set(b.position.x,b.position.y,.002);b.receiveShadow=f.receiveShadow=true;dev.g.add(b,f);rig.add(dev.g);
 stand.position.set(0,-dev.bottom-.05,0);const zd=dev.depth+.5;stand.userData.lip.scale.z=zd;stand.userData.lip.position.z=.45-zd/2;
 open=openTo=0;stamp.m.visible=false;tags.innerHTML=d.comps.map(()=>'<div><b></b><i></i><u></u></div>').join('');d.comps.forEach((c,i)=>{c.tag=tags.children[i];part(c)});
}
export function part(c){
 const i=dev.d.comps.indexOf(c),o=dev.parts[i],key=[c.f==='melt',c.f==='loose',c.f==='charged',c.isNew&&!c.f&&!c.fire].join();
 if(!o||o.key!==key){if(o){dev.g.remove(o);free(o)}const p=M.part(c.t,{melt:c.f==='melt',loose:c.f==='loose',charged:c.f==='charged',isNew:c.isNew&&!c.f&&!c.fire});p.key=key;p.position.set(M.sx(c.x),M.sy(c.y-7),0);dev.g.add(p);dev.parts[i]=p}
 const b=c.tag.firstChild;b.textContent=c.known===null?'':c.known+'V';b.className=c.known===0?'dead':c.known>50?'hot':'ok';
}
export function screws(d,shut){d.screws.forEach((s,i)=>{const m=dev.screws[i];if(s&&!m.visible)m.userData.spin=1;m.visible=!!s});openTo=shut?0:1}
export function setPose(p){pose=p;poseT=0}
export function hitStamp(){stamp.m.visible=true;stamp.t=0;stamp.m.position.z=openTo?.45:dev.z+.12}
export function person(c){const u=cust.userData;u.coat.color.set(c.top).multiplyScalar(.5);u.skin.color.set(c.skin);custPos=1}

/* ---------- camera en maat ---------- */
export function resize(){
 W=innerWidth;H=innerHeight;const b=$('bench').getBoundingClientRect(),S=$('app').offsetHeight/H||1;ppu=Math.min(b.width/4.35,(b.height-34)/3.75);
 dist=H/(2*Math.tan(FOV*Math.PI/360)*ppu)+.5;for(const c of[cam,base]){c.fov=FOV;c.near=.1;c.far=90;c.aspect=W/H;c.setViewOffset(W,H,W/2-(b.left+b.width/2),H/2-(b.top+b.height/2+12),W,H)}
 aim(base,0,0);const dpr=Math.min(devicePixelRatio||1,[.75,1,1.25,1.5][level])*ratio;r.setPixelRatio(dpr);r.setSize(W,H);post.size(W*dpr|0,H*dpr|0,level);pts.material.uniforms.k.value=H*dpr/(2*Math.tan(FOV*Math.PI/360))}
function aim(c,x,y){const e=.4;c.position.set(x,2+Math.sin(e)*dist+y,Math.cos(e)*dist);c.lookAt(sc.copy(C0).setX(c===cam&&G0==='MENU'&&W>900?-1.35:0));c.updateMatrixWorld()}
export function quality(q){level=q;const s=q>1?2048:1024;if(shadowKey.shadow.mapSize.x!==s){shadowKey.shadow.mapSize.set(s,s);shadowKey.shadow.map?.dispose();shadowKey.shadow.map=null}mirror.visible=q>1;resize()}
let slow=0,seen=0;
function adapt(ms){if(document.hidden||ms>400)return;if(++seen<90)return;slow=lerp(slow,ms,.04);if(slow<27)return;slow=14;seen=0;if(level>0)quality(level-1);else if(ratio>.6){ratio-=.15;resize()}}

/* ---------- per frame ---------- */
const tm=V3(),lidRest=new T.Matrix4(),pA=V3(),qA=new T.Quaternion(),q0=new T.Quaternion();
export function frame(dt,real,G,show,teach){
 time+=dt;poseT+=dt;G0=G.st;adapt(real*1000);
 // camera: traag meekijken, ademhaling, klap
 const mx=calm||!G.mouse?0:(G.x/W-.5),my=calm||!G.mouse?0:(G.y/H-.5);look.x=lerp(look.x,mx*.42,1-Math.exp(-dt*3));look.y=lerp(look.y,-my*.24,1-Math.exp(-dt*3));
 const menu=G.st==='MENU'&&!calm,s=calm?0:G.shake*.012;aim(cam,look.x+(menu?Math.sin(time*.23)*1.5:Math.sin(time*.7)*.018)+rnd(-s,s),look.y+(menu?Math.sin(time*.31)*.35:Math.sin(time*1.1)*.012)+rnd(-s,s));
 // apparaathouding
 if(dev){const g=dev.g;g.visible=pose!=='gone';g.position.set(0,0,0);g.rotation.set(0,0,0);const t=poseT;
  if(pose===''){const k=Math.min(1,t/.3);g.position.y=(1-k*k)*4;g.rotation.z=(1-k)*.25;if(t>.3){const j=Math.exp(-(t-.3)*11)*Math.sin((t-.3)*34);g.position.y=Math.abs(j)*.13;g.rotation.z=j*.03}}
  else if(pose==='out'||pose==='on'){const k=Math.max(0,pose==='on'?t-1.05:t)/.35;if(pose==='on'&&t<1.05&&!calm){g.position.y=Math.abs(Math.sin(t*12.5))*.12*(1.05-t);g.rotation.z=Math.sin(t*25)*.03*(1.05-t)}if(k>0){g.position.x=k*k*8.5;g.rotation.y=k*.5}g.visible=k<1.4}
  else if(pose==='bin'){const k=Math.max(0,t-.45)/.42;g.position.set(k*3.2,Math.sin(Math.min(1,k)*2.2)*1.1-k*k*4.2,k*2);g.rotation.set(k*1.2,0,-k*2.1);g.visible=k<1.5}
  // kap: van de bak naar plat op de werkbank
  open=lerp(open,openTo,1-Math.exp(-dt*(openTo?9:16)));if(Math.abs(open-openTo)<.002)open=openTo;
  const L=dev.lid;if(open>0){tm.set(4.7,.02-dev.F,1.3);qA.setFromEuler(new T.Euler(-Math.PI/2,0,.35));lidRest.compose(tm.set(4.75,.1-dev.F,1.2),qA,sc.setScalar(1)).premultiply(restI);lidRest.decompose(pA,qA,sc);L.position.copy(pA).multiplyScalar(open);L.position.z+=Math.sin(open*Math.PI)*1.5;L.quaternion.copy(q0).slerp(qA,open)}else{L.position.set(0,0,0);L.quaternion.identity()}
  for(const m of dev.screws)if(m.userData.spin>0){m.userData.spin-=dt*5;const k=Math.max(0,m.userData.spin);m.position.z=dev.z-.005+k*.5;m.rotation.z+=dt*30*(k>0)}
  for(const q of dev.scr)q.material.emissiveIntensity=pose==='on'?(t<.12?R()*3:1.5+.25*Math.sin(t*30)):0;
  dev.g.updateMatrixWorld()}
 if(stamp.m.visible){stamp.t+=dt;const k=Math.min(1,stamp.t/.12);stamp.m.scale.setScalar(2.4-1.4*k);if(stamp.t>.12&&stamp.m.parent!==dev.g)dev.g.attach(stamp.m)}else if(stamp.m.parent!==rig){rig.add(stamp.m);stamp.m.rotation.set(0,0,.2);stamp.m.position.set(0,0,1)}
 // onderdelen: gloed, schuim, hitte
 let hot=null,burning=0;const shut=openTo===0||pose!=='';
 if(dev)dev.d.comps.forEach((c,i)=>{const p=dev.parts[i],f=p.userData.foam;f.visible=c.foam>.03;f.scale.set(.6+c.foam*.4,.6+c.foam*.4,Math.max(.01,Math.min(1,c.foam*1.2)));if(c.fire){hot=c;burning=1}
  if(c.f==='charged'&&p.children[1])p.children.forEach(m=>{if(m.material?.emissiveIntensity&&m!==f)m.visible=Math.sin(time*9)>-.4});
  const t=c.tag;t.style.display=shut||(!c.heat&&c.known===null&&!c.p)?'none':'';if(!shut){const[x,y]=at({x:c.x,y:c.y-46});t.style.transform=`translate(${x}px,${y}px) translate(-50%,-50%)`;t.children[1].style.width=(c.heat>12?Math.min(100,c.heat)*.6:0)+'px';t.children[1].className=c.heat>70?'hot':'';t.children[2].style.width=(c.f&&c.p>0?c.p*60:0)+'px'}});
 M.materials().char.emissiveIntensity=2.2+Math.sin(time*5)*.5+burning*3;
 rings.forEach((q,i)=>{const on=dev&&pose===''&&(teach==='in'?dev.d.screws[i]:teach==='out'?!dev.d.screws[i]:0);q.visible=!!on;if(on){const[x,y]=dev.d.D.scr[i];q.position.set(M.sx(x),M.sy(y),openTo?dev.F+.03:dev.z+.03);q.scale.setScalar(1+Math.sin(time*5)*.1);q.material.opacity=.65+Math.sin(time*5)*.3}});
 // gereedschap in de hand
 tools.forEach((t,i)=>t.visible=show&&i===G.tool);if(show){const press=G.down?0:.22,z=G.tool===3?1.15:openTo?.2:dev?dev.z:.5;tm.copy(unproject(G.x,G.y,z+press));if(!toolRoot.userData.on)toolAt.copy(tm);toolAt.lerp(tm,1-Math.exp(-dt*32));toolRoot.position.copy(toolAt);if(G.tool===0&&G.down)tools[0].children.forEach(m=>m.rotation.y+=dt*9);if(G.tool>1&&G.down&&!calm)toolRoot.position.add(sc.set(rnd(-1,1),rnd(-1,1),0).multiplyScalar(.006))}toolRoot.userData.on=show;
 // effectlicht volgt wat er gebeurt
 let I=0;if(G.arc>0){I=rnd(7,16);fx.color.set('#7cc4ff');fx.position.copy(C0).add(sc.set(0,-.4,1.8))}else if(hot){I=rnd(5,9);fx.color.set('#ff7a22');fx.position.copy(sc.set(M.sx(hot.x),M.sy(hot.y)+.3,1.1).applyMatrix4(rest))}else if(pose==='gone'&&poseT<.8){I=110*(1-poseT/.8);fx.color.set('#ffb050');fx.position.copy(C0).add(sc.set(0,.3,1.5))}else if(pose==='on'&&poseT<1.2){I=14;fx.color.set('#b6ff8a');fx.position.copy(C0).add(sc.set(0,0,1.9))}else{const k=P.find(p=>p.k==='spark');if(k){I=rnd(1,6);fx.color.set('#ffc070');fx.position.copy(k.p).z+=.5}}
 fx.intensity=I;pts.material.uniforms.fxp.value.copy(fx.position);pts.material.uniforms.fxc.value.copy(fx.color).multiplyScalar(I);
 // klant: ongeduld is lichaamstaal
 if(G.cust){const c=G.cust,a=c.happy?0:1-Math.max(0,c.pat/c.max),u=cust.userData;custPos=lerp(custPos,pose==='out'||pose==='on'&&poseT>1||pose==='bin'?1:0,1-Math.exp(-dt*5));cust.position.set(1.95+custPos*3.5,2.05+Math.sin(time*1.4)*.015+(c.happy?Math.abs(Math.sin(time*9))*.09:0),-3.5+a*.55);cust.rotation.set(a*.16,-.3+Math.sin(time*(.6+a*5))*(.05+a*.03)+custPos*.8,Math.sin(time*(1+a*9))*a*.025);u.brow.forEach((b,i)=>b.rotation.z=(i?-1:1)*(c.happy?.2:-a*.4));u.mouth.rotation.z=c.happy?Math.PI:0;u.mouth.position.y=c.happy?1.62:1.56}
 cust.visible=!!G.cust&&G.st!=='MENU';
 deco.rain.uniforms.t.value=time;deco.cone.material.uniforms.t.value=time;deco.sign.material.color.setScalar(Math.sin(time*.9)>.985?1.1:3.2+Math.sin(time*50)*.12);
 stepFx(dt,G);post.render(scene,cam,cam.position.distanceTo(C0)-.4,time);
}
/** alle materiaalvarianten vooraf compileren, zodat het spel niet hapert bij de eerste klant */
async function warm(){const g=new T.Group();for(const t of['battery','fuse','capacitor_hv'])for(const o of[{melt:1},{charged:1},{isNew:1}])g.add(M.part(t,o));for(const t of tools)t.visible=true;scene.add(g);await r.compileAsync(scene,cam);for(const t of tools)t.visible=false;scene.remove(g);free(g)}
/** foto's van het gereedschap voor de knoppen */
function photos(){const rt=new T.WebGLRenderTarget(192,192,{samples:4}),c=new T.PerspectiveCamera(24,1,.1,30),s=new T.Scene(),px=new Uint8Array(192*192*4);s.environment=scene.environment;s.environmentIntensity=3.5;const l=new T.DirectionalLight('#ffe6c8',4.5);l.position.set(-2,4,5);s.add(l);
 for(let i=0;i<4;i++){const g=M.tool(i);if(i!==3)g.rotation.z=-.78;s.add(g);const b=new T.Box3();g.updateMatrixWorld(true);(i===1||i===2?g.children.slice(0,-1):g.children).forEach(m=>b.expandByObject(m));if(i===1||i===2)g.children.at(-1).visible=false;const m=b.getCenter(V3()),z=Math.max(...b.getSize(V3()).toArray().slice(0,2));c.position.set(m.x,m.y,m.z+z*2.55);c.lookAt(m);r.setRenderTarget(rt);r.setClearColor(0,0);r.clear();r.render(s,c);r.readRenderTargetPixels(rt,0,0,192,192,px);s.remove(g);
  const e=document.createElement('canvas');e.width=e.height=192;const x=e.getContext('2d'),d=x.createImageData(192,192);for(let y=0;y<192;y++)for(let k=0;k<192;k++){const a=((191-y)*192+k)*4,o=(y*192+k)*4;for(let j=0;j<3;j++)d.data[o+j]=255*Math.pow(px[a+j]/255,1/2.2);d.data[o+3]=px[a+3]}x.putImageData(d,0,0);icons.push(e.toDataURL())}
 r.setRenderTarget(null);rt.dispose()}
export const icon=i=>`<img src="${icons[i]}" alt="" draggable="false">`;
export async function init(){
 r=new T.WebGLRenderer({canvas:$('gl'),antialias:false,powerPreference:'high-performance'});r.toneMapping=T.NoToneMapping;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.info.autoReset=true;
 build();post=new Post(r);photos();
 const g=r.getContext(),x=g.getExtension('WEBGL_debug_renderer_info'),gpu=x?g.getParameter(x.UNMASKED_RENDERER_WEBGL):'',small=matchMedia('(pointer:coarse)').matches||Math.min(innerWidth,innerHeight)<500;quality(/swiftshader|llvmpipe|software/i.test(gpu)?0:small?1:3);
 addEventListener('resize',resize);new ResizeObserver(resize).observe($('bench'));
 await warm();
 return{renderer:r,scene,quality,get level(){return level},get slow(){return slow},rig,look:()=>cam};
}
