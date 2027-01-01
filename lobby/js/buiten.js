// The haunted house from outside: house, garden, fence, trees, bats.
import * as T from 'three';
import * as X from './textures.js';
import {U,V,R,rnd,NOISE,MOVE,alive,depthOf,box,lathe,cyl,tube,ext,arch,Bouw,sky,mist,bats,portal,deadTree} from './kit.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const hill=(x,z)=>{const p=X.smooth(1.5,5,Math.abs(x))*X.smooth(4,9,Math.abs(x)+Math.max(0,z-3)*.6);return(X.fbm((x+40)/80%1,(z+60)/120%1,9,4)-.42)*2.6*p+Math.max(0,Math.abs(x)-12)*.06};
export function buiten(tx,tuin=[]){
 const s=new T.Scene();s.fog=new T.FogExp2('#0a101e',.012);s.add(sky());
 const std=o=>new T.MeshStandardMaterial(o),A=o=>alive(std(o),'huis');
 const M={wall:A({...tx.siding}),roof:A({...tx.shingle}),trim:A({...tx.wood,color:'#5d6470'}),stone:A({...tx.stone}),iron:A({color:'#0c0d10',metalness:.7,roughness:.5}),red:A({...tx.carpet,color:'#a05050'})};
 const glows=[];
 const b=new Bouw(warp);function warp(v){const y=Math.max(0,v.y-1);v.x+=Math.sin(y*.34)*.2+(v.x>2?y*.018:v.x<-1.5?-y*.014:0);v.z+=Math.sin(y*.5+v.x*.4)*.09;v.y+=Math.sin(v.x*.55+1)*.012*y;return v}
 const roof=(x,y,z,w,L,h,ax)=>{const S=Math.hypot(w/2+.45,h*(1+.9/w)),a=Math.atan2(h,w/2);for(const k of[-1,1]){const g=box(.16,S,L);g.rotateZ(k*(Math.PI/2-a));g.translate(k*(w/2+.45)/2,(h-.9*h/w)/2+.05,0);if(ax==='x')g.rotateY(Math.PI/2);b.add(M.roof,g,x,y,z)}
  const c=cyl(.09,.09,L+.1,8);c.rotateX(Math.PI/2);if(ax==='x')c.rotateY(Math.PI/2);b.add(M.trim,c,x,y+h+.1,z)};
 const gable=(x,y,z,w,h,ry=0)=>{const q=new T.Shape();q.moveTo(-w/2,0);q.lineTo(w/2,0);q.lineTo(0,h);b.add(M.wall,ext(q,.2),x,y,z,ry)};
 let id=0;
 function raam(x,y,z,w,h,ry=0,eye=0,lu=true){const f=arch(w+.26,h+.2);f.holes.push(arch(w,h,T.Path));const at=(lx,ly,lz)=>[x+Math.cos(ry)*lx+Math.sin(ry)*lz,y+ly,z-Math.sin(ry)*lx+Math.cos(ry)*lz];
  b.add(M.trim,ext(f,.13,.02),...at(0,-.05,0),ry);b.add(M.trim,box(w+.5,.12,.3),...at(0,-.1,.1),ry);if(!eye){b.add(M.trim,box(.05,h*.97,.05),...at(0,h*.48,.04),ry);b.add(M.trim,box(w,.05,.05),...at(0,h*.34,.04),ry);b.add(M.trim,box(w,.05,.05),...at(0,h*.64,.04),ry)}
  if(lu)for(const k of[-1,1]){const t=box(w*.5,h*.86,.06,.6);b.add(M.trim,t,...at(k*(w*.78+.14),h*.44,.05),ry,0,k*rnd(-.02,.09));for(let i=0;i<7;i++)b.add(M.iron,box(w*.38,.02,.03),...at(k*(w*.78+.14),h*(.12+i*.1),.1),ry)}
  const g=new T.ShapeGeometry(arch(w,h),12).toNonIndexed(),p=g.attributes.position,n=p.count,u=new Float32Array(n*2),q=new Float32Array(n*2);for(let i=0;i<n;i++){u[i*2]=p.getX(i)/w+.5;u[i*2+1]=p.getY(i)/h;q[i*2]=id;q[i*2+1]=eye}g.setAttribute('uv',new T.BufferAttribute(u,2));g.setAttribute('q',new T.BufferAttribute(q,2));g.deleteAttribute('normal');id++;g.applyMatrix4(new T.Matrix4().makeRotationY(ry).setPosition(...at(0,0,.015)));const v=V(0,0,0);for(let i=0;i<n;i++){warp(v.fromBufferAttribute(p,i));p.setXYZ(i,v.x,v.y,v.z)}glows.push(g)}
 // main body, wing, tower, corner turret
 b.add(M.stone,box(10.4,1,7.4),0,.4,-3.5);b.add(M.wall,box(10,6.1,7),0,3.85,-3.5);roof(0,6.85,-3.5,7,10.7,4.3,'x');for(const k of[-1,1])gable(k*4.95+(k>0?-.1:-.1),6.9,-3.5,7,4.3,Math.PI/2);
 b.add(M.stone,box(4,1,2),-3.4,.4,.8);b.add(M.wall,box(3.7,6.8,3),-3.4,4.2,.2);roof(-3.4,7.55,-.6,3.7,5.2,3.9,'z');gable(-3.4,7.55,1.52,3.7,3.9);
 for(const k of[-1,1]){const t=box(.14,4.55,.12,.6);b.add(M.trim,t,-3.4+k*1.17,9.35,2.02,0,0,k*.445);for(let i=0;i<6;i++){const c=new T.ConeGeometry(.09,.34,5).rotateX(Math.PI);b.add(M.trim,c,-3.4+k*(.35+i*.33),11.0-i*.69,2)}}b.add(M.iron,cyl(.015,.05,1.5,6),-3.4,12.1,1.95);
 const tur=[3.7,.3];b.add(M.stone,cyl(1.95,2.05,1.1,28),tur[0],.45,tur[1]);b.add(M.wall,cyl(1.8,1.8,7.4,28),tur[0],4.6,tur[1]);b.add(M.trim,cyl(2,1.85,.3,28),tur[0],8.3,tur[1]);b.add(M.trim,cyl(1.9,1.9,.16,28),tur[0],4.55,tur[1]);b.add(M.roof,lathe([[0,.02],[2.35,0],[1.75,.75],[1.25,1.9],[.7,3.6],[.25,5],[.03,5.7]],28,12),tur[0],8.4,tur[1]);b.add(M.iron,lathe([[0,1],[.02,1],[.03,.45],[.11,.36],[.11,.28],[.03,.18],[.05,0]],10),tur[0],14,tur[1]);
 b.add(M.wall,box(3,7,2.9),.15,9.6,-1.75);b.add(M.trim,box(3.4,.25,3.3),.15,13,-1.75);b.add(M.trim,box(3.25,.18,3.15),.15,9.2,-1.75);{const g=lathe([[0,.02],[2.75,0],[2.05,.5],[1.55,1.3],[1.15,2.7],[.85,3.9],[.95,4],[.95,4.12],[0,4.12]],4,12,true);g.rotateY(Math.PI/4);b.add(M.roof,g,.15,13.1,-1.75)}
 for(let i=0;i<9;i++)for(const[x,z]of[[-.62+i*.155,.62],[-.62+i*.155,-.62],[.62,-.62+i*.155],[-.62,-.62+i*.155]])b.add(M.iron,new T.ConeGeometry(.022,.55,5),.15+x,17.45,-1.75+z);b.add(M.iron,cyl(.02,.04,1.7,6),.15,18,-1.75);
 for(const[x,z,h]of[[-1.9,-5,13],[4.2,-5.2,12.4]]){b.add(M.stone,box(1,h-7,.9),x,(h+7)/2,z);b.add(M.stone,box(1.25,.25,1.15),x,h-.3,z);for(const k of[-1,1])b.add(M.stone,cyl(.16,.2,.6,10),x+k*.25,h+.2,z)}
 // porch: the mouth. Pointed wooden trim as teeth, a worn runner as tongue
 b.add(M.stone,box(4.2,.75,2.9),.1,.4,1.35);b.add(M.trim,box(4.3,.12,3),.1,.84,1.35);{const g=box(4.7,.16,3.5);b.add(M.roof,g,.1,4.35,1.4,0,.2)}b.add(M.trim,box(4.5,.26,.16),.1,3.92,2.85);
 for(const x of[-1.75,1.95])b.add(M.trim,lathe([[.13,0],[.15,.1],[.09,.3],[.12,1.2],[.075,2.5],[.14,2.85],[.16,3.05]],12),x,.88,2.75,0,0,x<0?.03:-.04);
 for(let i=0;i<17;i++){const h=.3+.28*Math.abs(Math.cos(i*.9))+(i<3||i>13?.22:0);b.add(M.trim,new T.ConeGeometry(.1,h,5).rotateX(Math.PI),-1.6+i*.212,3.8-h/2,2.87)}
 for(const k of[-1,1]){b.add(M.trim,box(1.05,.08,.08),.1+k*1.55,1.75,2.78);for(let i=0;i<6;i++)b.add(M.trim,cyl(.025,.035,.85,6),.1+k*(1.1+i*.18),1.32,2.78)}
 for(let i=0;i<5;i++)b.add(M.stone,box(2.3+i*.12,.17,.42),.1,.78-i*.17,3.05+i*.36);
 {const g=new T.PlaneGeometry(1.05,1,2,24),p=g.attributes.position,u=g.attributes.uv,L=5;for(let i=0;i<p.count;i++){const q=(.5-p.getY(i))*L,st=Math.max(0,q-1.8),y=q<1.8?.915:Math.max(.06,.875-Math.min(4,Math.floor(st/.36))*.17);p.setXYZ(i,p.getX(i)*(1+q*.05)+Math.sin(q*1.4)*.04,y+(1-Math.abs(p.getX(i))*1.6)*.015,.1+q+.95);u.setXY(i,u.getX(i),q)}g.computeVertexNormals();b.add(M.red,g,.1,.012,0)}
 // windows; the two big ones are the eyes
 raam(-3.4,5.35,1.72,1.3,2.15,0,1);raam(tur[0]+Math.sin(-.1)*1.82,5.35,tur[1]+Math.cos(-.1)*1.8,1.25,2.15,-.1,2,false);
 raam(-3.4,1.7,1.72,1.35,2.1);raam(-3.4,8.6,1.75,.62,1.2,0,0,false);raam(tur[0]+Math.sin(-.15)*1.8,1.8,tur[1]+Math.cos(-.15)*1.8,.95,2,-.15,0,false);raam(tur[0]+Math.sin(.95)*1.8,5.4,tur[1]+Math.cos(.95)*1.8,.8,1.9,.95,0,false);raam(tur[0]+Math.sin(.95)*1.8,1.8,tur[1]+Math.cos(.95)*1.8,.8,1.9,.95,0,false);
 raam(.15,5.05,.03,.95,1.8);raam(.15,10.1,-.28,.95,1.9);raam(-5.02,3,-3,.9,1.9,-Math.PI/2);raam(5.02,3,-4,.9,1.9,Math.PI/2);raam(1.67,10.2,-1.75,.8,1.6,Math.PI/2);raam(-1.37,10.2,-1.75,.8,1.6,-Math.PI/2);
 b.done(s,'huis');
 const gl=new T.ShaderMaterial({uniforms:{uT:U.t,uLife:U.life,look:U.look,blink:U.blink,eye:U.eye,stem:U.stem},vertexShader:`attribute vec2 q;varying vec2 u;varying vec2 k2;uniform float uT,uLife;void main(){u=uv;k2=q;vec3 transformed=position;${MOVE.huis}gl_Position=projectionMatrix*modelViewMatrix*vec4(transformed,1.);}`,
  fragmentShader:`varying vec2 u,k2;uniform float uT,eye,blink,stem;uniform vec2 look;${NOISE}void main(){float id=k2.x,f=.72+.28*n(vec2(uT*2.3,id*9.))+.12*n(vec2(uT*11.,id*3.));vec3 c=mix(vec3(1.,.3,.04),vec3(1.,.66,.24),smoothstep(.95,.15,length((u-vec2(.5,.35))*vec2(1.1,.9))));
   float cu=smoothstep(.27,.1,abs(u.x-(u.x<.5?.0:1.)))*(.75+.25*sin(u.x*70.+sin(u.y*5.)));c*=1.-.65*cu*smoothstep(.0,.5,u.y);
   float ph=fract(uT*.021+h(vec2(id,2.)));vec2 p=vec2(u.x-(ph*7.-1.),u.y);float fig=max(smoothstep(.15,.12,length((p-vec2(0.,.62))*vec2(1.,.75))),smoothstep(.27,.23,abs(p.x)+max(0.,p.y-.36)*.7)*step(p.y,.55));c*=1.-.93*fig*step(k2.y,.5);
   float e=eye*step(.5,k2.y);vec2 o=u-vec2(.5,.45)-look*vec2(.2,.13);float pu=smoothstep(.02,-.02,length(o*vec2(2.6,1.))-.24);c=mix(c,mix(vec3(1.,.42,.05),vec3(1.,.8,.3),smoothstep(.5,.1,length(o)))*1.35,e);c*=1.-.98*pu*clamp(e*1.8,0.,1.);
   c*=1.+stem*(.45+.75*step(.5,k2.y));float bl=step(.5,k2.y)*blink,l=abs(u.y-.42)/(.62-.25*pow(abs(u.x-.5)*2.,2.));c*=smoothstep(0.,.05,(1.-bl)*1.35-l);
   gl_FragColor=vec4(c*c*f*2.1+.004,1.);}`});
 const gm=new T.Mesh(mergeGeometries(glows),gl);gm.frustumCulled=false;s.add(gm);
 // front door on a hinge
 const deurM=std({...tx.wood,color:'#6b4a35'}),deur=new T.Group();{const c=new Bouw(),br=std({color:'#4a3a22',metalness:.6,roughness:.7});c.add(deurM,ext(arch(1.5,2.85),.1,.015),.75,0,-.05);for(const x of[.4,1.1])for(const[y,h]of[[.25,.8],[1.2,1]])c.add(deurM,box(.5,h,.05),x,y+h/2,.08);c.add(br,new T.TorusGeometry(.11,.02,8,24),.75,1.55,.13);c.add(br,new T.SphereGeometry(.055,14,10),1.36,1.25,.12);for(const y of[.4,2])c.add(br,box(.75,.06,.02),.4,y,.115);c.done(deur)}deur.position.set(-.65,.92,.2);s.add(deur);
 const fr=new Bouw();{const q=arch(1.95,3.15);q.holes.push(arch(1.55,2.88,T.Path));fr.add(M.trim,ext(q,.24,.02),.1,.9,.02)}fr.done(s);
 // behind the front door is the grand hall itself (hal() connects them as soon as it is built)
 let gat=null;
 const plaat=new T.Mesh(new T.PlaneGeometry(11,15),new T.MeshBasicMaterial({visible:false}));/* the whole house is clickable */plaat.position.set(.1,7.4,2.9);s.add(plaat);
 // garden
 const gg=new T.PlaneGeometry(110,110,130,130).rotateX(-Math.PI/2),gp=gg.attributes.position,gu=gg.attributes.uv;for(let i=0;i<gp.count;i++){gp.setY(i,hill(gp.getX(i),gp.getZ(i))-.02);gu.setXY(i,gp.getX(i),gp.getZ(i))}gg.computeVertexNormals();const grond=new T.Mesh(gg,std(tx.earth));grond.receiveShadow=true;s.add(grond);
 const w=new Bouw(),pad=std({...tx.stone,color:'#b9c0cc'}),graf=std({...tx.stone,color:'#aab3bd'}),ijzer=std({color:'#0b0c0f',metalness:.75,roughness:.42});
 for(let z=4.9;z<27;z+=.78)for(let k=0;k<3;k++){const q=new T.Shape(),n=7,r=rnd(.32,.5);for(let i=0;i<n;i++){const a=i/n*6.283,rr=r*rnd(.8,1.1);q[i?'lineTo':'moveTo'](Math.cos(a)*rr*1.15,Math.sin(a)*rr)}const g=ext(q,.07,.025);g.rotateX(-Math.PI/2);w.add(pad,g,(k-1)*.88+rnd(-.1,.1)+Math.sin(z*.22)*.35+.1,-.02,z+rnd(-.12,.12),0,rnd(-.03,.03),rnd(-.03,.03))}
 for(const[x,z,h,t]of[[-5.8,8.6,1.15,.1],[-8.2,7.4,1.4,-.14],[-7,11,.95,.2],[6.2,8.2,1.3,-.1],[8.6,9.6,1.1,.16],[9.6,6.4,1.5,.05],[-10.6,9.8,1.2,.1]]){const y=hill(x,z);if(h>1.25){w.add(graf,box(.22,h+.4,.18),x,y+h/2,z,.2,0,t);w.add(graf,box(.8,.2,.18),x-t*h*.3,y+h*.78,z,.2,0,t)}else{const q=arch(.75,h);w.add(graf,ext(q,.16,.03),x,y-.12,z,t,-t*.6,t*.7)}}
 const HZ=14.5;for(let x=-24;x<=24;x+=.3){if(Math.abs(x-.1)<1.9)continue;const y=hill(x,HZ),h=1.7+.12*Math.sin(x*9);w.add(ijzer,cyl(.018,.018,h,5),x,y+h/2,HZ,0,Math.sin(x*3.1)*.03,Math.sin(x*1.7)*.04);w.add(ijzer,new T.ConeGeometry(.045,.2,5),x,y+h+.08,HZ)}
 for(const k of[-1,1])for(let x=1.9;x<24;x+=1.5)for(const q of[.35,1.4]){const a=.1+k*x,c=.1+k*(x+1.5),y1=hill(a,HZ)+q,y2=hill(c,HZ)+q;w.add(ijzer,box(Math.hypot(1.5,y2-y1),.045,.03,3),(a+c)/2,(y1+y2)/2,HZ,0,0,Math.atan2(y2-y1,c-a)+(k<0?Math.PI:0))}
 for(const k of[-1,1]){w.add(graf,box(.75,1.95,.75),.1+k*2.15,.93,HZ);w.add(graf,box(.95,.18,.95),.1+k*2.15,1.95,HZ);w.add(graf,new T.IcosahedronGeometry(.3,2),.1+k*2.15,2.3,HZ)}w.done(s);
 const poort=[-1,1].map(k=>{const g=new T.Group(),c=new Bouw();for(let i=0;i<7;i++){const h=1.5+.55*Math.sin(i/6*1.57);c.add(ijzer,cyl(.018,.018,h,5),-k*(.1+i*.25),h/2+.15,0);c.add(ijzer,new T.ConeGeometry(.045,.2,5),-k*(.1+i*.25),h+.22,0)}for(const y of[.35,1.3])c.add(ijzer,box(1.65,.05,.04),-k*.85,y,0);c.add(ijzer,new T.TorusGeometry(.3,.02,6,24),-k*.85,.83,0);c.done(g);g.position.set(.1+k*1.75,0,HZ);g.userData.k=k;s.add(g);return g});
 // dead trees
 const bast=alive(std({...tx.wood,color:'#4a4440'}),'boom');for(const[x,z,sc]of[[-9.5,3,1.25],[9.8,1,1.15],[-14,-8,1.5],[15,-7,1.6],[7.6,12.6,.8]]){const m=new T.Mesh(deadTree(),bast);m.position.set(x,hill(x,z),z);m.scale.setScalar(sc);m.castShadow=true;m.customDepthMaterial=depthOf('boom');s.add(m)}
 // dry grass
 const N=7000,bl=new T.ConeGeometry(.028,1,3,3,true).translate(0,.5,0),gras=new T.InstancedMesh(bl,alive(std({color:'#3b4238',roughness:.85,side:T.DoubleSide}),'gras'),N),m4=new T.Matrix4(),q4=new T.Quaternion();for(let i=0;i<N;i++){let x,z;do{x=rnd(-17,17);z=rnd(-4,25)}while(Math.abs(x)<1.7||(Math.abs(x)<6.2&&z<3.6)||X.fbm((x+20)/40,(z+6)/40,7,3,5)<.42);gras.setMatrixAt(i,m4.compose(V(x,hill(x,z)-.05,z),q4.setFromEuler(new T.Euler(rnd(-.35,.35),R()*6,rnd(-.35,.35))),V(1,rnd(.25,.75),1)))}gras.receiveShadow=true;gras.frustumCulled=false;s.add(gras);
 // pumpkins
 const pg=new T.SphereGeometry(.34,40,26),pp=pg.attributes.position;for(let i=0;i<pp.count;i++){const x=pp.getX(i),y=pp.getY(i),z=pp.getZ(i),a=Math.atan2(z,x),k=1-.1*Math.pow(Math.abs(Math.cos(a*5)),6)-.25*Math.exp(-(x*x+z*z)*60);pp.setXYZ(i,x*k,y*.8*k,z*k)}pg.computeVertexNormals();
 const pt=X.canvas(512,256,(c,W,H)=>{c.fillStyle='#000';c.fillRect(0,0,W,H);c.fillStyle='#ffb347';c.translate(W*.25,H*.5);for(const k of[-1,1]){c.beginPath();c.moveTo(k*12,-8);c.lineTo(k*42,-34);c.lineTo(k*46,-4);c.fill()}c.beginPath();c.moveTo(-54,14);for(let i=0;i<=9;i++)c.lineTo(-54+i*12,i%2?30:18);for(let i=9;i>=0;i--)c.lineTo(-54+i*12,(i%2?40:56)-Math.abs(i-4.5)*3);c.fill()});const pm=std({color:'#a8480f',roughness:.5,emissive:'#ff9a30',emissiveMap:pt,emissiveIntensity:5});
 for(const[x,z,k,ry]of[[-1.5,4.2,1,.3],[1.75,3.9,1.25,-.25],[2.25,4.6,.7,-.4]]){const p=new T.Mesh(pg,pm);p.position.set(x,.26*k,z);p.scale.setScalar(k);p.rotation.y=ry;p.castShadow=true;s.add(p);const st=new T.Mesh(tube([[0,.2,0],[.02,.34,.02],[.1,.42,.03]],.035,6,6),bast);p.add(st)}
 // lantern and light
 const lamp=new T.Mesh(new T.SphereGeometry(.11,16,12),new T.MeshBasicMaterial({color:new T.Color(14,6.5,2)}));lamp.position.set(.1,3.35,1.5);s.add(lamp);{const c=new Bouw();c.add(ijzer,cyl(.012,.012,.55,5),.1,3.75,1.5);c.add(ijzer,cyl(.05,.17,.12,6),.1,3.52,1.5);c.add(ijzer,cyl(.13,.13,.03,6),.1,3.2,1.5);for(let i=0;i<6;i++)c.add(ijzer,cyl(.008,.008,.3,4),.1+Math.cos(i*1.047)*.13,3.35,1.5+Math.sin(i*1.047)*.13);c.done(s)}
 const porch=new T.PointLight('#ff9a4a',40,14,2);porch.position.set(.1,3.1,1.9);s.add(porch);const eyeL=new T.PointLight('#ff8a35',9,11,2);eyeL.position.set(-3.4,6,3.4);const eyeR=eyeL.clone();eyeR.position.set(3.6,6,3.6);const pk=new T.PointLight('#ff8020',7,6,2);pk.position.set(.4,.7,5);s.add(eyeL,eyeR,pk);
 const moon=new T.DirectionalLight('#a9c2ff',5);moon.position.copy(U.moon.value).multiplyScalar(60).setX(-17);moon.target.position.set(0,3,2);moon.castShadow=true;Object.assign(moon.shadow.camera,{left:-19,right:19,top:20,bottom:-14,near:10,far:110});moon.shadow.bias=-.0006;moon.shadow.normalBias=.06;moon.shadow.radius=4;s.add(moon,moon.target);
 const fill=new T.DirectionalLight('#7f9fe6',1.5);fill.position.set(-10,11,20);s.add(fill);const bl2=new T.DirectionalLight('#dfe8ff',0);bl2.position.set(12,18,10);s.add(bl2);
 const nevel=mist(26,[-16,16,-3,19],.5,[10,2.6],'#5f7296',.13);s.add(nevel);
 // bats
 const flock=bats(16,()=>[rnd(5,14),rnd(.18,.4)*(R()<.5?-1:1),R()*6.3,rnd(9.5,19),rnd(.7,1.3)],.7,-3);s.add(flock);
 // signpost: one board for every game in the garden (games.json: "door":"garden")
 const borden=[],bw=new Bouw(),BX=3.2,BZ=8.2,by=hill(BX,BZ),hout=std({...tx.wood,color:'#6a4c34'}),paal=Math.max(2.75,1.05+tuin.length*.47);bw.add(hout,cyl(.075,.095,paal+.4,9),BX,by+paal/2-.1,BZ,0,0,.025);bw.add(hout,new T.ConeGeometry(.13,.2,9),BX-.07,by+paal+.2,BZ);bw.add(ijzer,tube([[BX-.05,by+paal-.05,BZ],[BX+.25,by+paal+.12,BZ+.05],[BX+.5,by+paal+.02,BZ+.12]],.014,10,5));bw.add(ijzer,cyl(.02,.1,.07,6),BX+.5,by+paal-.08,BZ+.12);bw.add(ijzer,cyl(.08,.08,.02,6),BX+.5,by+paal-.29,BZ+.12);for(let i=0;i<4;i++)bw.add(ijzer,cyl(.006,.006,.2,4),BX+.5+Math.cos(i*1.571+.4)*.07,by+paal-.19,BZ+.12+Math.sin(i*1.571+.4)*.07);bw.done(s);
 const gloei=new T.Mesh(new T.SphereGeometry(.05,12,10),lamp.material);gloei.position.set(BX+.5,by+paal-.2,BZ+.12);const licht=new T.PointLight('#ff9a4a',9,7,1.8);licht.position.set(BX+.45,by+paal-.1,BZ+.75);s.add(gloei,licht);
 tuin.forEach((game,i)=>{const k=i%2?-1:1,L=2.05,h=.38,q=new T.Shape();q.moveTo(-L/2,-h/2);q.lineTo(L/2-.02,-h/2);q.lineTo(L/2+.2,0);q.lineTo(L/2-.02,h/2);q.lineTo(-L/2,h/2);q.lineTo(-L/2+.05,.02);const m=new T.Mesh(ext(q,.05,.012),hout),t=X.canvas(1024,190,(c,W,H)=>{c.clearRect(0,0,W,H);c.fillStyle='#f3e3bd';c.textAlign='center';c.textBaseline='middle';let f=118;do c.font=`700 ${f-=4}px "Palatino Linotype",Palatino,Georgia,serif`;while(c.measureText(game.name).width>W*.93);c.fillText(game.name,W/2,H/2+4)}),n=new T.Mesh(new T.PlaneGeometry(L*.97,h*.95),std({map:t,transparent:true,roughness:.8,emissive:'#ffcf8a',emissiveMap:t,emissiveIntensity:.35}));n.position.set(k*-.02,0,.072);if(k<0){m.scale.x=-1;m.material=hout.clone();m.material.side=T.DoubleSide}const g=new T.Group();g.add(m,n);g.position.set(BX+k*.16,by+paal-.42-i*.47,BZ+.09);g.rotation.set(0,-.2+k*.05,k*.028);m.castShadow=m.receiveShadow=true;m.userData.bord={game,bord:1,k/* 1 points right, -1 left */,y:g.position.y};borden.push(m);s.add(g)});
 let open=0;
 return{scene:s,deur,
  /** the hall is the garden moved by -.1, -.91, 8.375 */hal(fo){gat=portal(new T.ShapeGeometry(arch(1.56,2.89)),fo.scene,[fo.spiegel,fo.voor],new T.Matrix4().makeTranslation(-.1,-.91,8.375),8.5,0,1,'#2a1206');gat.position.set(.1,.91,.125);s.add(gat)},kijkdoor(r,cam){gat?.draw(r,cam,open>.01?1:0)},plaat,borden,bord:V(BX,by,BZ),extra:paal-2.75,gras,nevel,moon,set open(v){open=v},hidden:[nevel,flock],
  frame(t,dt,fl){flock.fly(t);
   const f=.8+.25*Math.sin(t*7.3)*Math.sin(t*3.1)+.08*Math.sin(t*23);const st=U.stem.value;porch.intensity=40*f*(1+st*3.6);licht.intensity=9*(.85+.2*Math.sin(t*6.1)*Math.sin(t*2.3));eyeL.intensity=eyeR.intensity=9*(1-U.blink.value)*(.9+.1*f)*(1+st*3);pk.intensity=7*(.8+.3*Math.sin(t*11)*Math.sin(t*5));pm.emissiveIntensity=4.4+1.4*Math.sin(t*11)*Math.sin(t*5);bl2.intensity=fl*5;
   deur.rotation.y=-open*1.75-(1-open)*(Math.max(0,Math.sin(t*.5))*.05+st*(.05+.03*Math.sin(t*47)))*U.life.value;poort.forEach(g=>g.rotation.y=g.userData.k*(1.15+.09*Math.sin(t*.7+g.userData.k)*U.life.value))}};
}
