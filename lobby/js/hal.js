// The hall: every door is a game. The corridor grows with games.json.
import * as T from 'three';
import * as X from './textures.js';
import {paint,canvasOf} from './portraits.js';
import {U,V,R,rnd,NOISE,alive,box,lathe,cyl,tube,ext,arch,Bouw,sky,mist,flames,mirrorFloor,ghost} from './kit.js';
export const B=2.75,STAP=5;
export function hal(tx,games,r){
 const family=paint(r);
 const n=Math.max(6,games.length+2+games.length%2),rows=Math.ceil(n/2),L=rows*STAP+5,H=5,s=new T.Scene();s.fog=new T.FogExp2('#0a0a12',.035);s.background=new T.Color('#040408');s.add(sky({value:V(-.012,.085,-1).normalize()},.062));
 const staand=w=>{const o={};for(const k in w){o[k]=w[k].clone();o[k].rotation=Math.PI/2;o[k].needsUpdate=true}return o},hout=staand(tx.wood),nk=new T.Vector2(.55,.55);
 const std=o=>new T.MeshStandardMaterial(o),muur=alive(std(tx.damask),'hal'),wood=std({...tx.wood,color:'#8a5a3c',normalScale:nk}),donker=std({...tx.wood,color:'#54382a',normalScale:nk}),vloer=std({...tx.wood,color:'#7a5038',roughness:.8,normalScale:nk}),goud=std({color:'#b98d45',metalness:.75,roughness:.55}),ijzer=std({color:'#15130f',metalness:.8,roughness:.45}),was=std({color:'#d9cfb4',roughness:.55,emissive:'#ff8a30',emissiveIntensity:.25});
 const b=new Bouw(),mz=2-L/2,fl=[],lichten=[];
 for(const k of[-1,1]){b.add(muur,box(.3,H,L+2,.5),k*(B+.15),H/2,mz);b.add(wood,box(.12,1.15,L),k*(B-.03),.57,mz);b.add(wood,box(.2,.1,L),k*(B-.05),1.18,mz);b.add(wood,box(.18,.24,L),k*(B-.05),.12,mz);b.add(wood,box(.34,.3,L),k*(B-.12),H-.12,mz);for(let z=1.4;z>2-L;z-=1)b.add(donker,box(.04,.72,.72),k*(B-.1),.65,z)}
 b.add(vloer,box(B*2,.1,L),0,-.05,mz);b.add(donker,box(B*2,.1,L),0,H+.05,mz);for(let z=1;z>2-L;z-=2.5)b.add(donker,box(B*2,.28,.3),0,H-.1,z);
 b.add(donker,box(B*2,H,.2),0,H/2,2);
 // back wall with a big window: the moon looks in
 {const q=new T.Shape();q.moveTo(-B,0);q.lineTo(B,0);q.lineTo(B,H);q.lineTo(-B,H);const h=new T.Path(arch(2.7,3.7).getPoints(14).map(p=>new T.Vector2(p.x,p.y+.85)));q.holes.push(h);b.add(muur,ext(q,.25),0,0,2-L-.1);const f=arch(3,3.95);f.holes.push(arch(2.7,3.7,T.Path));b.add(wood,ext(f,.2,.03),0,.78,2-L+.1);for(const x of[-.68,0,.68])b.add(ijzer,box(.05,3.5,.05),x,2.55,2-L+.05);for(const y of[1.7,2.6,3.5])b.add(ijzer,box(2.6,.05,.05),0,y,2-L+.05)}
 {const g=new T.PlaneGeometry(1.9,L-1.5,2,40).rotateX(-Math.PI/2),p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++){p.setY(i,.015+X.noise((p.getZ(i)+50)/9%1,p.getX(i)*.2+.4,9)*.03);u.setXY(i,u.getX(i),p.getZ(i)/1.9)}g.computeVertexNormals();b.add(std({...tx.carpet,color:'#c8a0a0'}),g,0,0,mz)}
 const deuren=[],ogen=[];
 for(let i=0;i<n;i++){const k=i%2?1:-1,z=-3-(i>>1)*STAP,g=games[i],D={i,k,z,game:g,open:0,naar:0,tril:0},ry=-k*Math.PI/2,c=g?new T.Color(g.color||'#8fd0ff'):new T.Color('#20242c');
  {const q=arch(1.75,3.15);q.holes.push(arch(1.35,2.85,T.Path));b.add(donker,ext(q,.3,.03),k*(B+.02),0,z,ry);b.add(donker,box(.34,.22,2.05),k*(B-.15),3.3,z);b.add(donker,lathe([[0,.5],[.05,.42],[.12,.3],[.06,.2],[.16,0],[0,0]],10),k*(B-.12),3.4,z)}
  const as=new T.Group();as.position.set(k*(B-.2),0,z-k*.675);as.rotation.y=ry;s.add(as);D.as=as;const a=new Bouw(),blad=std({...hout,normalScale:nk,color:g?'#96593a':'#4a3d34'});a.add(blad,ext(arch(1.33,2.83),.07,.012),-.665*-1,.01,-.03);
  if(g){a.add(donker,box(1.02,.07,.05),.665,1.33,.07);a.add(donker,box(1.02,.07,.05),.665,2.13,.07);for(const x of[.18,1.15])a.add(donker,box(.07,.87,.05),x,1.73,.07);for(const x of[.4,.93])a.add(blad,box(.4,.85,.04),x,.68,.06)}
  a.add(goud,new T.SphereGeometry(.05,16,12),1.2,1.12,.11);a.add(goud,box(.09,.24,.02),1.2,1.08,.055);for(const y of[.35,1,2.3])a.add(ijzer,box(.42,.05,.02),.24,y,.055);a.done(as);
  if(g){const img=new T.Mesh(new T.PlaneGeometry(.96,.78),new T.MeshStandardMaterial({color:'#fff',roughness:.25,emissive:'#fff',emissiveIntensity:.9}));img.position.set(.665,1.73,.062);const set=t=>{img.material.map=img.material.emissiveMap=t;img.material.needsUpdate=true};set(X.canvas(512,416,(q,W,H)=>{const r=q.createRadialGradient(W/2,H/2,20,W/2,H/2,W*.6);r.addColorStop(0,'#'+c.getHexString());r.addColorStop(1,'#08060a');q.fillStyle=r;q.fillRect(0,0,W,H);q.fillStyle='#fff';q.font='bold 250px Georgia,serif';q.textAlign='center';q.fillText(g.name[0],W/2,H*.71)}));if(g.image)new T.TextureLoader().load(g.image,t=>{t.colorSpace=T.SRGBColorSpace;const r=t.image.width/t.image.height/(.96/.78);if(r>1){t.repeat.x=1/r;t.offset.x=(1-1/r)/2}else{t.repeat.y=r;t.offset.y=(1-r)/2}set(t)});as.add(img)}
  // nameplate
  const bord=new T.Mesh(new T.PlaneGeometry(1.25,.3),std({metalness:.2,roughness:.6,map:X.canvas(768,184,(q,W,H)=>{const r=q.createLinearGradient(0,0,W,H);r.addColorStop(0,g?'#e0b868':'#5b574f');r.addColorStop(.5,g?'#a87c35':'#37342f');r.addColorStop(1,g?'#d3a653':'#4a463f');q.fillStyle=r;q.fillRect(0,0,W,H);q.strokeStyle='#1a1208';q.lineWidth=6;q.strokeRect(14,14,W-28,H-28);q.fillStyle='#160e05';q.textAlign='center';let f=84;do{q.font=`bold ${f}px Georgia,"Times New Roman",serif`;f-=4}while(q.measureText(g?g.name:'Still locked').width>W-80&&f>30);q.fillText(g?g.name:'Still locked',W/2,H/2+f*.36)}),emissive:g?'#6b4a18':'#000',emissiveIntensity:.35}));bord.position.set(k*(B-.33),3.32,z);bord.rotation.y=ry;s.add(bord);
  if(!g)for(const[y,r,w]of[[.75,.13,1.9],[1.55,-.17,2],[2.25,.08,1.8]]){b.add(donker,box(.05,.2,w),k*(B-.31),y,z,0,r*k);for(const e of[-1,1])b.add(ijzer,new T.SphereGeometry(.022,8,6),k*(B-.35),y-e*r*w*.42,z+e*w*.42)}
  // light coming from under and behind the door
  const gloed=new T.Mesh(new T.ShapeGeometry(arch(1.35,2.85)),new T.ShaderMaterial({uniforms:{t:U.t,c:{value:c.clone()},o:{value:0}},vertexShader:'varying vec2 u;void main(){u=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec2 u;uniform float t,o;uniform vec3 c;${NOISE}void main(){vec2 p=u-vec2(0.,1.4);float a=atan(p.y,p.x),r=length(p),w=fb(vec2(r*3.-t*.9,a*1.3+r*2.+t*.2));gl_FragColor=vec4(mix(c,vec3(1.),smoothstep(.9,.1,r)*.6)*(w*2.2+.5)*(.25+o*2.4),1.);}`}));gloed.position.set(k*(B-.165),.01,z);gloed.rotation.y=ry;s.add(gloed);D.gloed=gloed;
  if(g){const st=new T.Mesh(new T.PlaneGeometry(1.5,1.1),new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{t:U.t,c:{value:c}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 u;uniform float t;uniform vec3 c;void main(){float x=abs(u.x-.5)*2.;gl_FragColor=vec4(c*pow(1.-u.y,3.)*smoothstep(1.,.5,x)*(.75+.2*sin(t*2.3)),1.);}'}));st.rotation.order='YXZ';st.rotation.set(-Math.PI/2,ry+Math.PI,0);st.position.set(k*(B-.62),.045,z);s.add(st)}
  const hit=new T.Mesh(new T.PlaneGeometry(1.8,3.4),new T.MeshBasicMaterial({visible:false}));hit.position.set(k*(B-.34),1.7,z);hit.rotation.y=ry;hit.userData.deur=D;s.add(hit);D.hit=hit;deuren.push(D);
  // candle sconces
  for(const e of[-1,1]){const zz=z+e*1.32,x=k*(B-.3);b.add(ijzer,box(.05,.4,.14),k*(B-.03),1.95,zz);b.add(ijzer,tube([[k*(B-.03),1.9,zz],[k*(B-.2),1.8,zz],[x,1.98,zz]],.016,10,6));b.add(ijzer,lathe([[0,0],[.09,.02],[.1,.05],[.04,.05]],14),x,1.98,zz);b.add(was,cyl(.034,.038,.22,12),x,2.13,zz);fl.push([x,2.32,zz])}
  // portrait between the doors, with eyes that follow you
  {const pz=z-STAP/2,f=family[i%family.length],m=canvasOf(f),p=new T.Mesh(new T.PlaneGeometry(1.05,1.4),m);p.position.set(k*(B-.1),2.42,pz);p.rotation.y=ry;p.rotation.z=[.025,-.035,.015][i%3];p.receiveShadow=true;s.add(p);ogen.push({p,m,seed:i*1.7});
   const lijst=new Bouw();for(const[w,h,x,y]of[[1.3,.13,0,.76],[1.3,.13,0,-.76],[.13,1.4,.585,0],[.13,1.4,-.585,0]]){lijst.add(goud,box(w,h,.1),x,y,.03);lijst.add(goud,box(w-(w>h?.1:.07),h-(w>h?.07:.1),.13),x,y,.03)}for(const a of[-1,1])for(const e of[-1,1])lijst.add(goud,new T.SphereGeometry(.085,14,10).scale(1,1,.7),a*.585,e*.76,.06);lijst.done(p);
   const pl=new T.Mesh(new T.PlaneGeometry(.56,.1),std({roughness:.5,metalness:.3,map:X.canvas(448,80,(q,W,H)=>{q.fillStyle='#b58a42';q.fillRect(0,0,W,H);q.strokeStyle='#4a3312';q.lineWidth=4;q.strokeRect(5,5,W-10,H-10);q.fillStyle='#1c1206';q.font='bold 40px Georgia,serif';q.textAlign='center';q.fillText(f.name,W/2,54)})}));pl.position.set(0,-.76,.1);p.add(pl)}
  if(i%2===0)lichten.push(z)}
 // chandeliers
 const kroon=[];for(let r=0;r<rows;r+=2){const g=new T.Group(),c=new Bouw(),ps=[];c.add(ijzer,cyl(.015,.015,1.3,6),0,-.65,0);c.add(ijzer,lathe([[0,.2],[.05,.15],[.09,0],[.05,-.12],[.1,-.22],[0,-.34]],14),0,-1.3,0);c.add(ijzer,new T.TorusGeometry(.62,.022,8,40).rotateX(Math.PI/2),0,-1.32,0);for(let i=0;i<8;i++){const a=i*.785,x=Math.cos(a)*.62,z=Math.sin(a)*.62;c.add(ijzer,tube([[0,-1.42,0],[x*.5,-1.55,z*.5],[x,-1.32,z]],.014,8,5));c.add(ijzer,lathe([[0,0],[.06,.02],[.06,.04],[0,.04]],10),x,-1.3,z);c.add(was,cyl(.024,.028,.18,8),x,-1.18,z);ps.push([x,-1.02,z])}c.done(g);const f=flames(ps);g.add(f);g.position.set(0,H-.2,-.5-r*STAP);s.add(g);kroon.push({g,f})}
 b.done(s);const vl=flames(fl);s.add(vl);
 // light: a fixed pool that follows the visitor along the door pairs
 const pool=[0,1,2,3].map(()=>{const l=new T.PointLight('#ff9b52',0,9,1.8);s.add(l);return l});
 const maan=new T.SpotLight('#8fb0ff',70,L+18,.42,.7,1.6);maan.position.set(-1.2,6.8,2-L-7);maan.target.position.set(.4,0,2-L+11);maan.castShadow=true;maan.shadow.bias=-.0005;maan.shadow.normalBias=.03;maan.shadow.camera.near=2;s.add(maan,maan.target);s.add(new T.HemisphereLight('#3b4a6c','#3a2012',.9));
 const straal=new T.Mesh(new T.CylinderGeometry(1.1,2.3,11,36,1,true).rotateX(Math.PI/2),new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{t:U.t},vertexShader:'varying vec3 nn,e;varying vec2 u;void main(){u=uv;vec4 p=modelViewMatrix*vec4(position,1.);nn=normalMatrix*normal;e=-p.xyz;gl_Position=projectionMatrix*p;}',fragmentShader:`varying vec3 nn,e;varying vec2 u;uniform float t;${NOISE}void main(){float f=pow(abs(dot(normalize(nn),normalize(e))),2.);f*=smoothstep(2.5,7.,length(e));gl_FragColor=vec4(vec3(.35,.48,.8)*f*smoothstep(0.,.25,u.y)*smoothstep(1.,.6,u.y)*(.05+.13*fb(vec2(u.x*14.,u.y*3.+t*.06))),1.);}`}));straal.position.set(0,1.9,2-L+5);straal.rotation.x=.22;s.add(straal);
 // polished floor: a real reflection beside the carpet
 const spiegel=mirrorFloor(B*2,L,.95);spiegel.position.set(0,.006,mz);s.add(spiegel);
 const nevel=mist(Math.min(30,rows*5),[-1.8,1.8,2-L+1,0],.12,[4,.9],'#56658c',.2);s.add(nevel);
 // the resident ghost
 const geest=ghost();s.add(geest);
 let gt=-6;const wp=V(0,0,0);
 return{scene:s,deuren,L,spiegel,maan,vl,kroon,nevel,hidden:[nevel,geest,straal,spiegel],
  frame(t,dt,cam){const f=i=>1+.16*Math.sin(t*(8+i)+i*2)*Math.sin(t*3.7+i);
   const near=lichten.map(z=>[Math.abs(z-cam.position.z+2.5),z]).sort((a,b)=>a[0]-b[0]);pool.forEach((l,i)=>{const q=near[i];if(!q)return l.intensity=0;l.position.set(Math.sin(q[1])*.2,2.75,q[1]);l.intensity=24*f(q[1]&7)*Math.max(0,1-Math.max(0,q[0]-9)/5)});
   kroon.forEach(({g},i)=>{g.rotation.z=Math.sin(t*.9+i*2)*.05*U.life.value;g.rotation.x=Math.cos(t*.7+i)*.035*U.life.value});
   for(const o of ogen){o.p.worldToLocal(wp.copy(cam.position)).normalize();o.m.userData.look.value.set(T.MathUtils.clamp(wp.x*1.1,-1,1),T.MathUtils.clamp(wp.y*1.2,-.6,.6));o.m.userData.shut.value=Math.sin(t*.7+o.seed)>.992?1:0}
   for(const D of deuren){D.open+=(D.naar-D.open)*(1-Math.exp(-dt*3.2));const d=Math.abs(cam.position.z-D.z);D.tril=D.game?Math.max(0,1-d/3)*U.life.value:0;D.as.rotation.y=-D.k*Math.PI/2-D.open*1.75-D.tril*.025*Math.max(0,Math.sin(t*3.1+D.i))*(1-D.open);D.gloed.material.uniforms.o.value=D.open}
   gt+=dt;if(gt>0){geest.visible=true;const q=gt/11;geest.position.set(Math.sin(gt*.5)*.7,.12+Math.sin(gt*1.7)*.07,2-L+2.5+q*4);geest.material.uniforms.o.value=Math.sin(Math.min(1,q)*Math.PI)*.8;if(q>1){gt=-rnd(7,16);geest.visible=false}}}};
}
