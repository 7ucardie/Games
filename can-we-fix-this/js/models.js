// Alle modellen. Apparaatmaten staan in dezelfde 400x320-ruimte als de spelregels (openspec-layout).
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import * as X from './textures.js';
export const sx=x=>(x-200)/100,sy=y=>(160-y)/100;
let tx,M;
const V=(x,y,z)=>new T.Vector3(x,y,z);
export function initMaterials(){
 tx={wood:X.wood(),mat:X.mat(),brick:X.brick(),plastic:X.plastic(),metal:X.metal(),char:X.char(),cloth:X.cloth()};
 const std=(o)=>new T.MeshStandardMaterial(o),phy=o=>new T.MeshPhysicalMaterial(o);
 const pl=(color,o={})=>phy({...tx.plastic,color,roughness:1,normalScale:new T.Vector2(.45,.45),clearcoat:.12,clearcoatRoughness:.45,...o});
 const me=(color,o={})=>std({...tx.metal,color,metalness:1,roughness:1,...o});
 M={pl,me,std,phy,wood:std(tx.wood),mat:std(tx.mat),brick:std(tx.brick),
  ring:std({color:'#8a6238',metalness:.6,roughness:.75}),steel:me('#d4d8dc',{roughness:1.35}),dark:me('#54585e'),copper:me('#d98a5a'),gold:me('#e0b45c'),black:pl('#17181b'),rubber:std({color:'#0d0e10',roughness:.85}),
  tin:me('#c3c7ca',{roughness:.6}),epoxy:pl('#1b1c1f',{clearcoat:0,roughness:1.3}),
  glass:phy({color:'#dff3f4',roughness:.04,transparent:true,opacity:.28,clearcoat:1,envMapIntensity:2,depthWrite:false}),
  char:std({...tx.char,roughness:1,metalness:.05,emissive:'#fff',emissiveIntensity:3}),
  foam:phy({color:'#f3f8fb',roughness:.75,sheen:1,sheenColor:new T.Color('#cfe8ff'),emissive:'#30414a',emissiveIntensity:.35}),
  hole:new T.MeshBasicMaterial({color:'#030303'})};
 return M;
}
const mesh=(g,m,x=0,y=0,z=0)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;return o};
const grp=(...a)=>{const g=new T.Group();if(a.length)g.add(...a);return g};
export const box=(w,h,d,r=.03,seg=3)=>new RoundedBoxGeometry(w,h,d,seg,Math.min(r,w/2.01,h/2.01,d/2.01));
const cyl=(r,h,n=28,r2=r)=>new T.CylinderGeometry(r,r2,h,n);
const lathe=(pts,n=40)=>new T.LatheGeometry(pts.map(p=>new T.Vector2(...p)),n);
const tube=(pts,r,n=28)=>new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p=>V(...p))),n,r,10);
/** ronde cilinder met zachte randen, liggend langs x */
const can=(r,h,b=.03)=>lathe([[0,-h/2],[r-b,-h/2],[r-b*.3,-h/2+b*.3],[r,-h/2+b],[r,h/2-b],[r-b*.3,h/2-b*.3],[r-b,h/2],[0,h/2]]);
const lieX=g=>g.rotateZ(Math.PI/2);
/** afgeronde rechthoek in svg-maten; als pad ook bruikbaar als gat */
export function rr(x,y,w,h,r,P=T.Shape){const a=sx(x),b=sy(y+h),c=sx(x+w),d=sy(y),q=r/100,s=new P();s.moveTo(a+q,b);s.lineTo(c-q,b);s.absarc(c-q,b+q,q,-Math.PI/2,0);s.lineTo(c,d-q);s.absarc(c-q,d-q,q,0,Math.PI/2);s.lineTo(a+q,d);s.absarc(a+q,d-q,q,Math.PI/2,Math.PI);s.lineTo(a,b+q);s.absarc(a+q,b+q,q,Math.PI,Math.PI*1.5);return s}
const ell=(cx,cy,r,P=T.Shape)=>{const s=new P();s.absarc(sx(cx),sy(cy),r/100,0,Math.PI*2);return s};
const slab=(shape,d,b=.04,holes=[])=>{shape.holes.push(...holes);return new T.ExtrudeGeometry(shape,{depth:Math.max(.001,d-2*b),bevelEnabled:true,bevelSize:b,bevelThickness:b,bevelOffset:-b,bevelSegments:5,curveSegments:28}).translate(0,0,b)};

/* ---------- apparaten: {tray, lid, screen(mat), z (voorkant), depth, bottom} ---------- */
const LIT={
 face(c,w,h){c.fillStyle='#b9ff7c';c.fillRect(0,0,w,h);c.fillStyle='#16300c';const u=w/16;for(const[x,y,a,b]of[[4,2.5,2,2],[10,2.5,2,2],[3,6,1.6,1.6],[11.4,6,1.6,1.6],[4,7.4,8,1.6]])c.fillRect(x*u,y*u,a*u,b*u);c.fillStyle='#16300c22';for(let x=0;x<w;x+=u/3)c.fillRect(x,0,1,h);for(let y=0;y<h;y+=u/3)c.fillRect(0,y,w,1)},
 ping(c,w,h){c.fillStyle='#031208';c.fillRect(0,0,w,h);c.fillStyle='#5dffa0';c.font=`bold ${h*.62}px "Courier New",monospace`;c.textAlign='center';c.fillText('PING',w/2,h*.7)},
 oven(c,w,h){const g=c.createRadialGradient(w/2,h*.35,5,w/2,h/2,w*.7);g.addColorStop(0,'#ffdf95');g.addColorStop(.6,'#d77a1c');g.addColorStop(1,'#401a05');c.fillStyle=g;c.fillRect(0,0,w,h);c.fillStyle='#4a1d0a';c.beginPath();c.ellipse(w/2,h*.8,w*.34,h*.06,0,0,7);c.fill();c.fillStyle='#7a3512';c.beginPath();c.ellipse(w/2,h*.78,w*.23,h*.26,0,Math.PI,0);c.fill()}};
function screen(w,h,lit,r=.03,curve=0){
 const g=new T.PlaneGeometry(w,h,curve?24:1,curve?24:1);if(curve){const p=g.attributes.position;for(let i=0;i<p.count;i++)p.setZ(i,curve*(1-(p.getX(i)/w*1.7)**2*.5-(p.getY(i)/h*1.7)**2*.5));g.computeVertexNormals()}
 const m=M.phy({color:'#1c2a1e',roughness:.16,metalness:.1,clearcoat:1,clearcoatRoughness:.05,envMapIntensity:1.4,emissive:'#fff',emissiveIntensity:0,emissiveMap:X.canvas(256,Math.round(256*h/w),LIT[lit])});
 const s=mesh(g,m);s.castShadow=false;return s}
const label=(w,h,draw,z)=>{const m=mesh(new T.PlaneGeometry(w,h),M.std({map:X.canvas(512,Math.round(512*h/w),draw),transparent:true,roughness:.6,polygonOffset:true,polygonOffsetFactor:-2}),0,0,z);m.castShadow=false;return m};
/** bak: achterwand plus rand, zodat je in het apparaat kijkt */
const tray=(outer,inner,m,front,depth)=>grp(mesh(slab(outer(),front+depth-.02,.03,[inner()]),m,0,0,-depth+.02),mesh(slab(outer(),.09,.03),m,0,0,-depth));
export function device(id,D){
 const g=grp(),lid=grp(),scr=[];let tr,z=.42,depth=.22,bottom=1.58;const F=.36; // F = voorrand van de bak
 const put=(m,x,y,zz)=>{m.position.set(sx(x),sy(y),zz);lid.add(m);return m};
 if(id==='brick_phone'){const P=M.pl('#27375a'),B=M.pl('#0c0f16',{clearcoat:.5}),K=M.pl('#c6cfdd');
  tr=tray(()=>rr(96,4,208,310,30),()=>rr(107,16,186,286,18,T.Path),M.pl('#161e33'),F,depth);
  lid.add(mesh(slab(rr(96,4,208,310,30),.2,.075,[rr(130,54,140,80,8,T.Path)]),P,0,0,F));
  lid.add(mesh(slab(rr(122,46,156,96,14),.05,.02,[rr(134,58,132,72,5,T.Path)]),B,0,0,F+.185));
  scr.push(put(screen(1.42,.82,'face'),200,94,F+.13));z=F+.2;
  put(mesh(box(.68,.17,.12,.06),K),200,161,z);const kg=box(.44,.23,.13,.09,4);
  for(let r=0;r<3;r++)for(let c=0;c<3;c++)put(mesh(kg,K),150+c*50,194+r*32,z);
  const n=label(1.5,.96,(c,w,h)=>{c.fillStyle='#1a2233';c.textAlign='center';for(let i=0;i<9;i++){const x=w*(i%3+.5)/3,y=h*((i/3|0)+.5)/3;c.font='bold 44px Arial';c.fillText(i+1,x-14,y+16);c.font='bold 17px Arial';c.fillText(['','abc','def','ghi','jkl','mno','pqrs','tuv','wxyz'][i],x+28,y+14)}},0);put(n,200,226,z+.068);
  for(let i=-3;i<4;i++)put(mesh(box(.045,.05,.02,.01),M.hole),200+i*9,36,z-.002);
  const a=mesh(lathe([[0,-.42],[.13,-.42],[.13,.3],[.1,.4],[0,.42]]),M.rubber,.6,1.86,.05);tr.add(a);
 }else if(id==='handheld_console'){const P=M.pl('#9791b4'),B=M.pl('#2b2838');
  tr=tray(()=>rr(82,4,236,314,18),()=>rr(94,16,212,290,10,T.Path),M.pl('#6d6787'),F,depth);
  lid.add(mesh(slab(rr(82,4,236,314,18),.2,.06,[rr(130,34,140,114,8,T.Path)]),P,0,0,F));
  lid.add(mesh(slab(rr(120,26,160,130,14),.06,.02,[rr(138,42,124,98,4,T.Path)]),B,0,0,F+.17));
  scr.push(put(screen(1.36,1.1,'face'),200,91,F+.12));z=F+.2;bottom=1.58;
  const d=lathe([[0,0],[.34,0],[.34,.03],[.31,.05],[.27,.03],[.24,0],[.13,.02],[.12,.14],[.2,.19],[.18,.24],[0,.21]]).rotateX(Math.PI/2);put(mesh(d,M.black),140,212,z-.01);
  const bt=lathe([[0,0],[.16,0],[.16,.09],[.13,.13],[0,.145]]).rotateX(Math.PI/2);put(mesh(bt,M.pl('#c9861c',{clearcoat:.7})),238,236,z);put(mesh(bt,M.pl('#1b8d88',{clearcoat:.7})),276,200,z);
  for(const x of[178,216]){const s=mesh(box(.26,.08,.08,.04),M.rubber);s.rotation.z=.33;put(s,x,276,z)}
  for(let i=0;i<5;i++){const s=mesh(box(.035,.3,.02,.01),M.hole);s.rotation.z=-.5;put(s,262+i*9,286-i*4,z-.004)}
  put(label(1,.13,(c,w,h)=>{c.fillStyle='#b8b4cc';c.font='italic bold 40px Arial';c.textAlign='center';c.fillText('ZAKSPEL 90',w/2,h*.75)},0),200,148,F+.233);
 }else if(id==='tamagotchi_pet'){const P=M.pl('#cf3f75',{clearcoat:.75,clearcoatRoughness:.15});
  tr=tray(()=>ell(200,162,150),()=>rr(98,66,204,188,14,T.Path),M.pl('#8e2350'),F,depth);
  const o=ell(200,162,150);o.holes.push(rr(134,96,132,108,10,T.Path));
  lid.add(mesh(new T.ExtrudeGeometry(o,{depth:.03,bevelEnabled:true,bevelSize:.22,bevelThickness:.2,bevelOffset:-.22,bevelSegments:12,curveSegments:64}),P,0,0,F-.02));z=F+.2;
  const s=new T.Shape(),n=18;for(let i=0;i<=n*2;i++){const a=i/n*Math.PI,r=(i%2?1.02:1.2)+(i*7%5)*.012;s[i?'lineTo':'moveTo'](Math.cos(a)*r,Math.sin(a)*r*.86+.1)}
  lid.add(mesh(slab(s,.06,.02,[rr(138,100,124,100,8,T.Path)]),M.pl('#e3bd3c',{clearcoat:.6}),0,0,z));
  scr.push(put(screen(1.36,1.12,'face'),200,150,F+.13));
  const bt=lathe([[0,0],[.135,0],[.13,.07],[.09,.12],[0,.135]]).rotateX(Math.PI/2);for(const[x,y]of[[150,256],[200,268],[250,256]])put(mesh(bt,M.pl('#2ba7b5',{clearcoat:.9})),x,y,z-.02);
  tr.add(mesh(new T.TorusGeometry(.15,.035,10,28),M.steel,0,1.62,.1));for(let i=0;i<5;i++){const l=mesh(new T.TorusGeometry(.07,.018,8,18),M.steel,.1+i*.09,1.76+Math.sin(i)*.03,.1);l.rotation.y=i%2*1.4;tr.add(l)}bottom=1.5;
 }else if(id==='microwave_mini'){const P=M.pl('#cfc4a6');depth=1.5;bottom=1.36;
  tr=tray(()=>rr(8,28,384,256,12),()=>rr(20,40,360,232,6,T.Path),M.pl('#b5aa8c'),F,depth);
  for(const x of[-1.5,1.5])tr.add(mesh(cyl(.13,.16),M.rubber,x,-1.3,0));
  lid.add(mesh(slab(rr(8,28,384,256,12),.2,.05,[rr(56,70,202,172,10,T.Path),rr(302,62,72,36,3,T.Path)]),P,0,0,F));z=F+.2;
  lid.add(mesh(slab(rr(42,56,230,200,12),.08,.03,[rr(60,74,194,164,8,T.Path)]),M.pl('#1d1a15',{clearcoat:.8}),0,0,F+.17));
  const o=put(screen(2.02,1.72,'oven'),157,156,F+.1);o.material.color.set('#0c0b09');scr.push(o);
  put(mesh(new T.PlaneGeometry(1.96,1.66),M.std({map:X.canvas(512,432,(c,w,h)=>{c.fillStyle='#0a0908';for(let y=6;y<h;y+=12)for(let x=6+(y/12&1)*6;x<w;x+=12){c.beginPath();c.arc(x,y,3.7,0,7);c.rect(x-8,y-8,0,0);c.fill()}}),transparent:true,opacity:.75})),157,156,F+.13).castShadow=false;
  scr.push(put(screen(.74,.38,'ping'),338,80,F+.13));
  put(mesh(box(.11,1.8,.12,.05),M.steel),283,156,z+.12);for(const y of[78,234])put(mesh(box(.09,.09,.16,.03),M.steel),283,y,z+.04);
  const bg=box(.29,.22,.07,.04);for(let r=0;r<3;r++)for(let c=0;c<2;c++)put(mesh(bg,M.pl('#ece4cc')),320+c*37,124+r*32,z);
  put(label(.7,.92,(c,w,h)=>{c.fillStyle='#3a3428';c.font='bold 74px Arial';c.textAlign='center';['1','2','3','4','5','0'].forEach((t,i)=>c.fillText(t,w*(i%2?.76:.24),h*((i/2|0)*.35+.2)))},0),338.5,156,z+.04);
  put(mesh(lathe([[0,0],[.19,0],[.18,.13],[.15,.16],[0,.16]]).rotateX(Math.PI/2),M.pl('#ece4cc')),338,230,z);put(mesh(box(.03,.15,.02,.01),M.pl('#a02418')),338,223,z+.165);
 }else{const P=M.pl('#cabf9f');depth=.7;bottom=1.58;
  tr=tray(()=>rr(24,8,352,268,16),()=>rr(38,22,324,240,6,T.Path),M.pl('#b3a888'),F,depth);
  const back=mesh(new T.CylinderGeometry(1.05,1.8,1,4,1).rotateY(Math.PI/4).rotateX(-Math.PI/2).scale(1.18,.9,1),M.pl('#b3a888'),0,.18,-depth-.45);back.geometry=back.geometry.toNonIndexed();back.geometry.computeVertexNormals();tr.add(back);for(let i=-4;i<5;i++)tr.add(mesh(box(.05,.02,.7,.01),M.hole,i*.2,1.12,-depth-.35));
  tr.add(mesh(lathe([[0,0],[.95,0],[.9,.08],[.5,.13],[.42,.34],[0,.34]]).scale(1,1,.75),P,0,-1.5,-.35));
  lid.add(mesh(slab(rr(24,8,352,268,16),.3,.07,[rr(64,46,272,180,16,T.Path)]),P,0,0,F));z=F+.3;
  scr.push(put(screen(2.84,1.94,'face',0,.2),200,136,F+.02));
  put(mesh(cyl(.085,.08).rotateX(Math.PI/2),M.pl('#a89d7d')),326,250,z+.02);const led=mesh(new T.SphereGeometry(.03,12,8),M.std({color:'#0c2',emissive:'#2bff5a',emissiveIntensity:1.5}));put(led,298,250,z+.01);
  put(label(.7,.1,(c,w,h)=>{c.fillStyle='#4a4433';c.font='bold 46px Arial';c.fillText('BEELDBUIS 14',10,h*.8)},0),76+22,250,z+.002);
 }
 // schroefgaten en schroeven
 const head=lathe([[0,0],[.088,0],[.088,.02],[.06,.05],[0,.058]],24).rotateX(Math.PI/2),slot=mergeGeometries([new T.BoxGeometry(.11,.02,.012),new T.BoxGeometry(.02,.11,.012)]).translate(0,0,.055);
 const screws=D.scr.map(([x,y],i)=>{const s=grp(mesh(head,M.steel),mesh(slot,M.hole));s.position.set(sx(x),sy(y),z-.005);s.rotation.z=i*1.3;lid.add(mesh(new T.CircleGeometry(.12,24),M.hole,sx(x),sy(y),z+.002));tr.add(mesh(new T.CircleGeometry(.055,18),M.hole,sx(x),sy(y),F+.003),mesh(new T.RingGeometry(.055,.1,24),M.ring,sx(x),sy(y),F+.002));g.add(s);return s});
 g.add(tr,lid);return{g,lid,scr,screws,z,depth,bottom,F};
}

/* ---------- onderdelen, ongeveer .76 x .56 groot, z=0 is de printplaat ---------- */
const leads=(n,step,w,ext,m=M.tin)=>{const a=[];for(let i=0;i<n;i++)for(const s of[-1,1]){const x=(i-(n-1)/2)*step;a.push(new T.BoxGeometry(step*.45,.07,.02).translate(x,s*(ext+.075),.012),new T.BoxGeometry(step*.45,.02,.075).translate(x,s*(ext+.04),.045),new T.BoxGeometry(step*.45,.05,.02).translate(x,s*(ext+.015),.08))}return mergeGeometries(a)};
const print=(w,h,draw)=>M.std({map:X.canvas(w,h,draw),roughness:.55,transparent:true});
const COMP={
 battery(){const lab=X.canvas(512,256,(c,w,h)=>{c.fillStyle='#c98a16';c.fillRect(0,0,w,h);c.fillStyle='#17181a';c.fillRect(0,0,w*.34,h);c.fillStyle='#fff3d0';c.font='bold 54px Arial';for(const y of[60,188]){c.fillText('ALKA+',w*.4,y);c.font='bold 54px Arial'}c.fillRect(w*.34,0,6,h)});lab.wrapS=T.RepeatWrapping;
  const b=new T.CylinderGeometry(.185,.185,.6,36,1,true);lieX(b);const uv=b.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,1-uv.getY(i),uv.getX(i)*2);lab.wrapT=T.RepeatWrapping;
  return grp(mesh(b,M.phy({map:lab,roughness:.3,metalness:.35,clearcoat:.8}),-.02,0,.2),mesh(lieX(can(.18,.62,.03)),M.steel,-.02,0,.2),mesh(lieX(can(.07,.06,.015)),M.steel,.32,0,.2),mesh(box(.05,.44,.3,.02),M.gold,-.37,0,.14),mesh(box(.04,.44,.3,.02),M.gold,.38,0,.14))},
 button_cell(){return grp(mesh(lathe([[0,0],[.27,0],[.28,.02],[.28,.1],[.25,.13],[0,.13]],48).rotateX(Math.PI/2),M.steel,0,0,.02),mesh(label(.3,.3,(c,w,h)=>{c.strokeStyle=c.fillStyle='#4a4d52';c.lineWidth=16;c.beginPath();c.moveTo(w*.3,h*.42);c.lineTo(w*.7,h*.42);c.moveTo(w/2,h*.22);c.lineTo(w/2,h*.62);c.stroke();c.font='bold 74px Arial';c.textAlign='center';c.fillText('CR3V',w/2,h*.88)},0).geometry,print(256,256,(c,w,h)=>{c.strokeStyle=c.fillStyle='#50545a';c.lineWidth=9;c.beginPath();c.moveTo(80,100);c.lineTo(176,100);c.moveTo(128,52);c.lineTo(128,148);c.stroke();c.font='bold 40px Arial';c.textAlign='center';c.fillText('CR 3V',128,216)}),0,0,.153),mesh(new T.TorusGeometry(.31,.03,8,40,Math.PI*1.2),M.black,0,0,.05),mesh(box(.12,.4,.03,.012),M.gold,-.22,0,.17))},
 screen_ribbon(){const s=new T.PlaneGeometry(.66,.24,30,1),p=s.attributes.position;for(let i=0;i<p.count;i++)p.setZ(i,.07+.1*Math.cos(p.getX(i)/.66*Math.PI));s.computeVertexNormals();
  const m=M.phy({map:X.canvas(256,96,(c,w,h)=>{c.fillStyle='#b5651d';c.fillRect(0,0,w,h);c.fillStyle='#e2a65a';for(let y=6;y<h;y+=10)c.fillRect(0,y,w,4)}),roughness:.25,clearcoat:.8,side:T.DoubleSide});
  return grp(mesh(s,m),...[-1,1].flatMap(k=>[mesh(box(.12,.34,.11,.02),M.pl('#e9e6da'),k*.34,0,.055),mesh(box(.05,.3,.03,.01),M.black,k*.335,0,.12)]))},
 fuse(){return grp(mesh(lieX(new T.CylinderGeometry(.1,.1,.5,28,1,true)),M.glass,0,0,.17),mesh(tube([[-.26,0,.17],[-.12,.02,.19],[0,-.02,.16],[.12,.02,.18],[.26,0,.17]],.008),M.steel),...[-1,1].flatMap(k=>[mesh(lieX(can(.112,.15,.02)),M.steel,k*.29,0,.17),mesh(box(.1,.3,.13,.02),M.gold,k*.29,0,.05)]))},
 capacitor(){const c=can(.17,.5,.04);return grp(mesh(c,M.pl('#1c3f8c',{clearcoat:.7}),0,.0,.19),mesh(new T.CylinderGeometry(.173,.173,.44,12,1,true,.35,.75),M.pl('#c9d3e2'),0,0,.19),mesh(cyl(.15,.02),M.tin,0,.251,.19),mesh(tube([[-.06,-.25,.16],[-.06,-.32,.14],[-.06,-.34,0]],.012,10),M.tin),mesh(tube([[.06,-.25,.16],[.06,-.32,.14],[.06,-.34,0]],.012,10),M.tin))},
 capacitor_hv(){const b=new T.CapsuleGeometry(.23,.2,10,32).rotateZ(Math.PI/2).scale(1,1,.8);const body=box(.68,.44,.34,.13,6);
  return grp(mesh(body,M.steel,0,0,.19),mesh(new T.PlaneGeometry(.4,.36),print(256,230,(c,w,h)=>{c.fillStyle='#e3b21b';c.fillRect(0,0,w,h);c.strokeStyle='#111';c.lineWidth=12;c.lineJoin='round';c.beginPath();c.moveTo(w/2,26);c.lineTo(w-50,158);c.lineTo(50,158);c.closePath();c.stroke();c.fillStyle='#111';c.beginPath();c.moveTo(138,58);c.lineTo(108,108);c.lineTo(128,108);c.lineTo(116,146);c.lineTo(152,94);c.lineTo(131,94);c.fill();c.font='bold 38px Arial';c.textAlign='center';c.fillText('2100V~',w/2,h-18)}),0,0,.362),...[-1,1].map(k=>mesh(cyl(.035,.14,14).rotateX(Math.PI/2),M.copper,k*.27,.12,.4)),mesh(tube([[-.27,.12,.45],[-.36,.2,.4],[-.42,.24,.05]],.025),M.pl('#a3231a')))},
 sound_chip(){return grp(mesh(box(.56,.28,.12,.015),M.epoxy,0,0,.11),mesh(leads(7,.075,0,.14),M.tin),mesh(new T.PlaneGeometry(.5,.24),print(256,124,(c,w,h)=>{c.fillStyle='#a9adb2';c.font='bold 34px "Courier New",monospace';c.fillText('SND-8BIT',44,56);c.fillText('9406 NL',44,96);c.beginPath();c.arc(18,h-24,8,0,7);c.fill()}),0,0,.172))},
 crystal_oscillator(){const s=new T.Shape();s.absarc(.16,0,.15,-Math.PI/2,Math.PI/2);s.absarc(-.16,0,.15,Math.PI/2,Math.PI*1.5);return grp(mesh(new T.ExtrudeGeometry(s,{depth:.13,bevelEnabled:true,bevelSize:.02,bevelThickness:.025,bevelSegments:4,curveSegments:20}),M.steel,0,0,.04),mesh(new T.PlaneGeometry(.4,.16),print(256,102,(c,w,h)=>{c.fillStyle='#54585e';c.font='bold 44px Arial';c.textAlign='center';c.fillText('32.768',w/2,64)}),0,0,.197),...[-1,1].map(k=>mesh(tube([[k*.1,-.15,.09],[k*.1,-.25,.08],[k*.1,-.28,0]],.014,10),M.tin)))},
 magnetron_tube(){return grp(mesh(can(.13,.62,.03),M.copper,0,0,.24),...[-.2,-.1,0,.1,.2].map(y=>mesh(box(.62,.035,.42,.01),M.steel,0,y,.22)),mesh(can(.07,.12,.02),M.pl('#d9c9b0'),0,.34,.24),mesh(box(.5,.05,.46,.015),M.dark,0,-.27,.23))},
 wiring(cut){const col=['#b3271b','#d19a1a','#1f63ad'];return grp(...col.flatMap((k,i)=>{const y=.17-i*.17,m=M.pl(k,{clearcoat:.5}),z=.09;if(!cut)return[mesh(tube([[-.4,y,.03],[-.24,y+.05,z+.03*i],[0,y-.05,z+.05],[.22,y+.05,z],[.4,y,.03]],.036),m)];
   const g=.08+i*.03;return[mesh(tube([[-.4,y,.03],[-.27,y+.05,z],[-g,y+.07-i*.05,.22]],.036),m),mesh(tube([[-g-.01,y+.07-i*.05,.215],[-g+.07,y+.09-i*.05,.27]],.014,6),M.copper),mesh(tube([[.4,y,.03],[.28,y-.03,z],[.13,y-.07,.2]],.036),m),mesh(tube([[.14,y-.07,.195],[.07,y-.1,.25]],.014,6),M.copper)]}),...[-1,1].map(k=>mesh(box(.08,.5,.08,.02),M.pl('#e9e6da'),k*.4,0,.04)))},
 flyback(){return grp(mesh(box(.44,.42,.32,.05),M.epoxy,-.05,0,.17),mesh(new T.TorusGeometry(.12,.055,14,40),M.copper,-.05,0,.34),...[.09,.12,.15].map(r=>mesh(new T.TorusGeometry(r,.012,6,40),M.copper,-.05,0,.395)),mesh(cyl(.06,.2).rotateX(Math.PI/2),M.dark,-.05,0,.32),mesh(tube([[.12,.12,.28],[.28,.16,.3],[.36,0,.2],[.36,-.24,.03]],.045),M.pl('#a3231a')))},
 ic(){const l=leads(11,.052,0,.24);return grp(mesh(box(.64,.48,.13,.015),M.epoxy,0,0,.12),mesh(l,M.tin),mesh(leads(8,.052,0,.32).rotateZ(Math.PI/2),M.tin),mesh(new T.PlaneGeometry(.58,.42),print(512,370,(c,w,h)=>{c.fillStyle='#a4a8ad';c.font='bold 52px "Courier New",monospace';c.fillText('HOOFD-IC',92,130);c.font='42px "Courier New",monospace';c.fillText('MC68-1994',92,192);c.fillText('MADE IN NL',92,248);c.beginPath();c.arc(44,h-46,16,0,7);c.fill()}),0,0,.187))}
};
let scorch,foamGeo;
export function part(t,{melt,loose,charged,isNew}){
 const body=COMP[t](loose&&t==='wiring'),g=grp(body);if(t==='ic'){body.scale.setScalar(.86);body.position.y=.03}
 if(loose){body.rotation.set(.12,.22,.297);body.position.set(.06,.07,.12);const r=()=>(Math.random()-.5)*.08;for(const x of[-.3,-.18,.26])g.add(mesh(tube([[x,-.18,0],[x+r(),-.24,.08],[x+.05+r(),-.2,.17]],.012,8),M.copper));g.add(mesh(new T.SphereGeometry(.035,10,8),M.tin,-.3,-.19,.01),mesh(new T.SphereGeometry(.035,10,8),M.tin,.26,-.19,.01))}
 if(melt){const S=Math.random()*9;body.traverse(o=>{if(!o.isMesh)return;const q=o.geometry.clone();o.updateMatrix();q.applyMatrix4(o.matrix);const p=q.attributes.position,v=new T.Vector3();for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const n=X.noise(v.x*.5+S,v.y*.5+S,9),k=X.noise(v.y+S,v.x+v.z+S,14);v.z=Math.max(.012,v.z*(.42+n*.75));v.x+=(k-.5)*.14;v.y+=(n-.5)*.14-(1-v.z)*.02;p.setXYZ(i,v.x,v.y,v.z)}q.computeVertexNormals();o.geometry=q;o.position.set(0,0,0);o.rotation.set(0,0,0);o.scale.set(1,1,1);o.material=M.char;if(o.material===M.char&&!q.attributes.uv)o.material=M.black});
  for(let i=0;i<5;i++){const b=mesh(new T.SphereGeometry(.08+Math.random()*.09,14,10).scale(1.3,1,.4),M.char,(Math.random()-.5)*.6,-.02-Math.random()*.17,.03);g.add(b)}
  scorch??=X.radial([[0,'#050302f5'],[.45,'#0a0604d8'],[.75,'#1a0f0870'],[1,'#0000']]);const d=mesh(new T.PlaneGeometry(1.15,1),M.std({map:scorch,transparent:true,roughness:.95,depthWrite:false}),0,0,.004);d.castShadow=false;g.add(d)}
 if(charged){const l=mesh(new T.SphereGeometry(.055,16,12),M.std({color:'#400',emissive:'#ff2a12',emissiveIntensity:9}),.3,.2,.4);g.add(l)}
 if(isNew){const s=mesh(new T.CircleGeometry(.11,28),print(128,128,(c)=>{c.fillStyle='#1f9a45';c.beginPath();c.arc(64,64,62,0,7);c.fill();c.strokeStyle='#fff';c.lineWidth=13;c.beginPath();c.moveTo(34,66);c.lineTo(56,88);c.lineTo(96,42);c.stroke()}),.3,.22,.43);s.castShadow=false;g.add(s)}
 foamGeo??=mergeGeometries([[-.24,-.1,.2],[-.08,.1,.24],[.12,-.08,.26],[.26,.08,.18],[-.04,-.14,.2],[.05,.14,.16],[-.3,.1,.14],[.3,-.12,.14],[0,0,.3]].map(([x,y,r])=>{const s=new T.IcosahedronGeometry(r*.8,4),p=s.attributes.position,v=new T.Vector3();for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const n=X.noise(v.x*3+x+5,v.y*3+y+v.z*2+5,11);v.multiplyScalar(.82+n*.42);p.setXYZ(i,v.x,v.y,v.z)}s.computeVertexNormals();return s.translate(x,y,r*.55)}));
 const foam=mesh(foamGeo,M.foam);foam.visible=false;g.add(foam);g.userData.foam=foam;return g;
}

/* ---------- gereedschap: punt in de oorsprong, steel langs +y ---------- */
export function tool(i){
 const red=M.pl('#b3201a',{clearcoat:.9,clearcoatRoughness:.1});let g;
 if(i===0){const h=new T.Shape();for(let k=0;k<=48;k++){const a=k/24*Math.PI,r=.15+.018*Math.cos(a*6);h[k?'lineTo':'moveTo'](Math.cos(a)*r,Math.sin(a)*r)}
  g=grp(mesh(cyl(.035,.95,16),M.steel,0,.6,0),mesh(cyl(.035,.13,4,.008),M.dark,0,.065,0),mesh(cyl(.07,.08,20,.05),M.steel,0,1.1,0),mesh(new T.ExtrudeGeometry(h,{depth:.75,bevelEnabled:true,bevelSize:.03,bevelThickness:.07,bevelSegments:5}).rotateX(-Math.PI/2),red,0,1.2,0),mesh(cyl(.185,.12,24),M.black,0,1.32,0))}
 else if(i===1){g=grp(mesh(cyl(.022,.3,14,.004),M.steel,0,.15,0),mesh(lathe([[0,.28],[.05,.28],[.06,.4],[.13,.46],[.13,.5],[.085,.54],[.095,1.2],[.075,1.4],[0,1.42]]),red),...[.62,.7,.78,.86].map(y=>mesh(new T.TorusGeometry(.093,.012,8,24).rotateX(Math.PI/2),M.black,0,y,0)),mesh(tube([[0,1.4,0],[.05,1.75,0],[.5,1.95,-.1],[.9,1.4,-.2],[1.4,1.2,-.3]],.035,40),red))}
 else if(i===2){const tip=M.me('#caa27c',{emissive:'#ff4a10',emissiveIntensity:1.6});g=grp(mesh(cyl(.05,.24,18,.008),tip,0,.12,0),mesh(cyl(.055,.5,20),M.steel,0,.46,0),mesh(cyl(.1,.05,20),M.dark,0,.72,0),mesh(lathe([[0,.74],[.13,.74],[.15,.8],[.11,.95],[.12,1.4],[.1,1.62],[0,1.64]]),M.pl('#1d5c86')),mesh(lathe([[.13,.78],[.16,.86],[.13,1.05],[.12,1.05]]),M.rubber),mesh(tube([[0,1.6,0],[.05,1.95,0],[.45,2.1,-.1],[1,1.6,-.2]],.04,30),M.rubber))}
 else{g=grp(mesh(lathe([[.03,.55],[.05,.5],[.15,.1],[.16,.1],[.06,.55]]),M.rubber),mesh(cyl(.05,.3,16),M.black,0,.66,0),mesh(tube([[0,.78,0],[.02,1,.02],[.3,1.55,-.05],[.62,1.75,0]],.05,30),M.rubber),mesh(lathe([[0,-.55],[.2,-.55],[.27,-.48],[.27,.55],[.2,.72],[.08,.8],[0,.8]]),red,.66,.95,0),mesh(cyl(.09,.16,18),M.gold,.66,1.8,0),mesh(box(.5,.06,.1,.02),M.black,.74,1.95,0),mesh(box(.45,.05,.1,.02),M.black,.74,1.84,0),mesh(cyl(.07,.04,20).rotateX(Math.PI/2),M.steel,.66,1.8,.1),mesh(new T.CylinderGeometry(.274,.274,.5,28,1,true,-.9,1.8),print(256,160,(c,w,h)=>{c.fillStyle='#f3efe4';c.fillRect(0,0,w,h);c.fillStyle='#b3201a';c.font='bold 82px Arial';c.textAlign='center';c.fillText('CO2',w/2,86);c.fillStyle='#222';c.font='24px Arial';c.fillText('elektra-brand',w/2,130)}),.66,1,0))}
 return g;
}

/* ---------- klant: regenjas met capuchon, bewust onscherp op de achtergrond ---------- */
export function customer(){
 const coat=M.phy({normalMap:tx.cloth.normalMap,normalScale:new T.Vector2(1.3,1.3),color:'#d9a520',roughness:.62,clearcoat:.22,clearcoatRoughness:.35,side:T.DoubleSide}),skin=M.phy({color:'#d99a6c',roughness:.55,sheen:.4}),dark=M.rubber;
 const body=mesh(lathe([[0,1.35],[.24,1.32],[.36,1.24],[.7,1.1],[.88,.86],[.97,.4],[1.02,-.4],[1.12,-1],[1.18,-2],[1.25,-2.8]],72).scale(1,1,.6),coat);{const p=body.geometry.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),a=Math.atan2(z,x)/6.283+.5,f=1+(X.noise(a,(y+3)/5,14,3,5)-.5)*.17*X.smooth(1.25,.5,y);p.setXYZ(i,x*f,y,z*f)}body.geometry.computeVertexNormals()}
 const hood=mesh(new T.SphereGeometry(.54,48,32,0,Math.PI*2,0,Math.PI*.7).rotateX(-Math.PI/2+.12).scale(.93,1.13,1),coat,0,1.76,-.05);
 const rim=mesh(new T.TorusGeometry(.42,.05,14,56).scale(.93,1.13,1),coat,0,1.8,.26);rim.rotation.x=-.12;
 const face=mesh(new T.SphereGeometry(.36,36,28).scale(.86,1.12,.9),skin,0,1.76,-.06);
 const nose=mesh(new T.SphereGeometry(.065,16,12).scale(.8,1.4,1.2),skin,0,1.72,.27),eyes=[-1,1].map(k=>mesh(new T.SphereGeometry(.036,12,10),M.phy({color:'#0a0808',roughness:.08}),k*.125,1.82,.235)),brow=[-1,1].map(k=>mesh(box(.14,.03,.05,.014),dark,k*.13,1.9,.23)),mouth=mesh(new T.TorusGeometry(.08,.012,8,20,Math.PI),dark,0,1.56,.22);
 const zip=[mesh(tube([[0,1.12,.42],[0,.6,.57],[0,-.4,.63],[0,-2,.72]],.05,30).scale(1.5,1,1),coat),...[.75,.25,-.25,-.75].map(y=>mesh(cyl(.045,.03,16).rotateX(Math.PI/2),dark,0,y,.68)),...[-1,1].map(k=>mesh(tube([[k*.06,1.2,.36],[k*.09,.9,.55],[k*.07,.62,.62]],.014,16),dark))];
 const arms=[-1,1].flatMap(k=>[mesh(tube([[k*.5,.98,0],[k*.86,.86,.02],[k*1.08,.3,.12],[k*.98,-.6,.5],[k*.7,-1.35,.95]],.23,28),coat),mesh(new T.SphereGeometry(.17,18,14).scale(1,.65,1.2),skin,k*.64,-1.5,1.1)]);
 const g=grp(body,hood,rim,face,nose,...eyes,...brow,mouth,...zip,...arms);g.userData={coat,skin,brow,mouth};return g;
}

/* ---------- vaste decorstukken ---------- */
export function props(scene){
 const add=(m,x,y,z)=>{m.position.set(x,y,z);scene.add(m);return m};
 const bench=add(mesh(new T.BoxGeometry(22,.4,14),M.wood),0,-.2,4.2);{const u=bench.geometry.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*22,u.getY(i)*14)}
 const mt=add(mesh(box(7.4,.06,5.2,.03),M.mat),0,.03,1.2);{const p=mt.geometry.attributes.position,u=mt.geometry.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,p.getX(i),p.getZ(i))}
 const wall=add(mesh(new T.PlaneGeometry(40,22),M.brick),0,4,-6.2);{const u=wall.geometry.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*40,u.getY(i)*22)}
 // mok met koffie
 const mug=grp(mesh(lathe([[0,.02],[.3,.02],[.34,.06],[.35,.75],[.33,.78],[.305,.75],[.29,.1],[0,.1]]),M.phy({color:'#e8e2d2',roughness:.25,clearcoat:1})),mesh(new T.CircleGeometry(.3,36).rotateX(-Math.PI/2),M.phy({color:'#1c0d05',roughness:.05}),0,.6,0),mesh(new T.TorusGeometry(.2,.05,12,28,Math.PI*1.1).rotateZ(-Math.PI/2-.1),M.phy({color:'#e8e2d2',roughness:.25,clearcoat:1}),.34,.42,0));add(mug,-3.1,.06,-.4);mug.rotation.y=-.5;
 // soldeertin op spoel
 const sp=grp(...[-.28,.28].map(y=>mesh(cyl(.36,.05,40),M.pl('#1d5c86'),0,y,0)),mesh(cyl(.28,.52,40),M.tin));for(let i=0;i<14;i++)sp.add(mesh(new T.TorusGeometry(.285,.02,6,40).rotateX(Math.PI/2),M.tin,0,-.25+i*.038,0));sp.rotation.z=Math.PI/2;add(sp,3.05,.42,-.7).rotation.y=.6;
 // bakje met losse onderdelen
 const tr=grp(mesh(box(1.5,.06,1,.02),M.dark),...[[0,.5,1.5,.05],[0,-.5,1.5,.05],[.73,0,.05,1],[-.73,0,.05,1]].map(([x,z,w,d])=>mesh(box(w,.26,d,.02),M.dark,x,.1,z)));add(tr,-3.35,.09,1.5).rotation.y=.25;
 const R=X.noise;for(let i=0;i<26;i++){const t=R(i*.137,.3,97),o=t<.35?mesh(can(.05,.17,.01),M.pl(['#1c3f8c','#17181b','#7a4a20'][i%3])):t<.65?mesh(box(.2,.09,.12,.01),M.epoxy):mesh(cyl(.055,.06,16),M.steel);o.position.set((R(i*.07,.1,53)-.5)*1.25,.08+R(i*.3,.5,41)*.09,(R(i*.11,.7,71)-.5)*.8);o.rotation.set(i,i*2,i*3);tr.add(o)}
 // kabels met krokodilklemmen
 const clip=(c)=>grp(...[-1,1].map(k=>{const j=mesh(box(.09,.5,.13,.03),M.copper,k*.06,.2,0);j.rotation.z=k*-.16;return j}),mesh(lathe([[0,-.35],[.12,-.33],[.15,.02],[.12,.06],[0,.06]]),M.pl(c)));
 const clips=[[-1,'#a01c14'],[1,'#15161a']].map(([k,c])=>{const g=clip(c);add(g,k*2.35,.32,1.15);g.rotation.set(-.9,0,k*.75);add(mesh(tube([[k*2.55,.24,1.4],[k*3,.12,2.1],[k*4,.1,2.2],[k*5.2,.1,1.2],[k*7,.1,2.2]],.075,60),M.pl(c,{clearcoat:.4})),0,0,0);return g});
 // gereedschapsbord en plank
 const wd=M.wood;const sh=add(mesh(new T.BoxGeometry(7.5,.14,1.1),wd),-4.2,3.1,-5.6);sh.castShadow=true;add(mesh(new T.BoxGeometry(7.5,.14,1.1),wd),-4.2,5.6,-5.6);
 const cb=M.std({color:'#8c6a45',roughness:.9});[[-7,3.65,.9,1.0],[-6,3.5,.8,.7],[-1.1,3.55,.8,.8],[-6.4,6.1,1.4,.9],[-2,6.0,1,.7]].forEach(([x,y,w,h],i)=>{const b=add(mesh(new T.BoxGeometry(w,h,.8),cb),x,3.17+h/2+(y>5?2.5:0),-5.6);b.rotation.y=(i%3-1)*.12;const t=mesh(new T.PlaneGeometry(w*.18,h),M.std({color:'#b08d5e',roughness:.4}),0,0,.402);b.add(t)});
 return{clips,bench};
}
/** ruime scène om uit te lichten: hanglamp */
export function pendant(){const m=M.pl('#23402f',{side:T.DoubleSide,clearcoat:.8}),g=grp(mesh(lathe([[.1,.5],[.16,.46],[.22,.3],[.75,-.1],[.78,-.16],[.75,-.14],[.2,.26]]),m),mesh(cyl(.02,5),M.rubber,0,3,0));const bulb=mesh(new T.SphereGeometry(.17,20,16),new T.MeshBasicMaterial({color:new T.Color(30,19,9)}),0,.02,0);bulb.castShadow=false;g.traverse(o=>o.castShadow=false);g.add(bulb);return g}
export const materials=()=>M;
