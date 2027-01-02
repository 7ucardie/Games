// Everything that moves in the nursery: which way you look, the furniture, the dolls and their small twins in the attic, the lamps and the front of the house.
import {actor,CAST} from '../shared/people.js';
import {doll,WHO} from './guest.js';
import {T,V,here,unpack,furnish,inRoom,LAMP,clamp,sm,canvas} from './look.js';
import {ITEMS,STEPS,DOLLS} from './rules.js';
const ease=(v,to,k,dt)=>v+(to-v)*(1-Math.exp(-dt*k)),mix=(a,b,k)=>a+(b-a)*k,S=Math.sin,C=Math.cos,PI=Math.PI;
export const EYE=V(0,1.02,0);
/** where every doll belongs, x, z and how high, and where it stands after its first step */
const SEAT={clara:[-2.25,-.40,0,-1.88,-.34],jester:[-2.07,.66,0,-1.72,.50],soldier:[2.22,-.28,.10,1.90,-.26],bear:[2.02,.62,0,1.66,.50],baby:[-.72,2.18,.36,-.44,1.66],twin:[1.02,2.62,0,.84,2.10]};
/** the four ways to look: how far you turn, and how far down */
const WAY=[[PI/2,-.17],[-PI/2,-.17],[PI,-.19],[0,-.30]];
/** how the things stand: size of each one (width), and how it is turned on the rug */
const WIDE={bed:.33,bath:.30,stove:.22,piano:.30,clock:.11,table:.21,sofa:.34,cradle:.22,mirror:.17};
export async function stage(G,tell=()=>{}){const[A,F,D]=await Promise.all([furnish(G.r,G.scene,G.level??1),unpack(here('cast/faces.bin')),unpack(here('cast/things.bin'))]),X=A.X,scene=G.scene,wide=()=>innerWidth/innerHeight>1.05;
 G.flames.push(...A.F);G.cam.near=.02;G.cam.updateProjectionMatrix();
 // ---------- furniture: one figure with a bone for every thing ----------
 CAST.things??={glow:'#ffb45a'};const a=actor(D,'things'),bones=a.map.image.data,piv=a.pose.piv,id=a.pose.id,hi={value:new Float32Array(12)},glow={value:new Float32Array(12).fill(1)},one={value:new T.Matrix4()};inRoom(a.mat,{uR:one});
 {const m=a.mat,old=m.onBeforeCompile,key=m.customProgramCacheKey();m.onBeforeCompile=(q,r)=>{old.call(m,q,r);q.uniforms.uHi=hi;q.uniforms.uGl=glow;q.vertexShader='uniform float uHi[12],uGl[12];varying float vHi,vGl;\n'+q.vertexShader.replace('mat4 bM=poseB();','mat4 bM=poseB();{int i=int(aK.x+.5);vHi=uHi[i];vGl=uGl[i];}');q.fragmentShader='varying float vHi,vGl;\n'+q.fragmentShader.replace('glow*vM.z*lit*4.2','glow*vM.z*vGl*4.2').replace('irradiance+=uBase*','{float e=1.-saturate(dot(normal,normalize(vViewPosition)));totalEmissiveRadiance+=warm*vHi*(.05+.9*e*e)+diffuseColor.rgb*warm*vHi*.5;}\n  irradiance+=uBase*')};m.customProgramCacheKey=()=>key+'things'}
 a.mesh.castShadow=a.mesh.receiveShadow=false;scene.add(a.mesh);a.mesh.count=0;a.mesh.put(0,0,0,0,1,0);a.mesh.flush();
 /** puts bone i somewhere: size k, turned by ry, tipped by rx and rz */
 const M=new T.Matrix4(),E=new T.Euler(0,0,0,'YXZ'),Q=new T.Quaternion(),W=V(0,0,0),N=V(0,0,0);function lay(i,p,k,ry=0,rx=0,rz=0,m=null){M.compose(p,Q.setFromEuler(E.set(rx,ry,rz)),W.set(k,k,k));if(m)M.premultiply(m);const e=M.elements,o=i*12,[px,py,pz]=piv[i];for(let r=0;r<3;r++){bones[o+r*4]=e[r];bones[o+r*4+1]=e[4+r];bones[o+r*4+2]=e[8+r];bones[o+r*4+3]=e[12+r]-(e[r]*px+e[4+r]*py+e[8+r]*pz)}}
 const gone=i=>{for(let n=0;n<12;n++)bones[i*12+n]=0;bones[i*12+7]=-50};
 const P=Object.fromEntries(ITEMS.map((k,i)=>[k,{k,i,at:V(0,0,0),to:V(0,0,0),s:0,ts:0,ry:0,tr:0,home:V(0,0,0),hs:.9,hr:0,room:null,held:false,up:0,v:V(0,0,0),hop:0,tip:0}]));
 // a soft dark spot where something stands
 const spot=new T.InstancedMesh(new T.PlaneGeometry(1,1).rotateX(-PI/2),new T.MeshBasicMaterial({map:canvas(64,64,(c,w)=>{const g=c.createRadialGradient(32,32,2,32,32,31);g.addColorStop(0,'#000000d0');g.addColorStop(.45,'#00000080');g.addColorStop(1,'#00000000');c.fillStyle=g;c.fillRect(0,0,w,w)},true),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),16);spot.frustumCulled=false;spot.count=0;spot.renderOrder=1;scene.add(spot);
 const roomAt=(r,o=V(0,0,0))=>o.set(r&1?.271:-.271,X.fl[r>>1]+.001,-1.545);
 // ---------- the dolls ----------
 const real=new T.Group(),small=new T.Group();scene.add(real);A.mini.add(small);const have={};let here_=[],dirty=true,shown=-1;
 const dark=(()=>{const m=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide});return m})();
 async function make(k){if(have[k])return have[k];const d=await doll(k,F,{K:A.light});d.face&&(d.face.userData.dark=dark);d.zone=DOLLS[k].zone;d.g.visible=false;real.add(d.g);d.twin.visible=false;small.add(d.twin);return have[k]=d}
 /** these dolls are in the nursery tonight; everybody else is somewhere else in the house */
 async function invite(l){await Promise.all(l.map(make));here_=l.map(k=>have[k]);for(const k in have){have[k].g.visible=have[k].twin.visible=here_.includes(have[k])}for(const d of here_){d.lid=1;place(d,0)}dirty=true}
 /** the place of a doll after s steps. Two who come from the same side each keep to their own half of the floor */
 const spotOf=(d,s)=>{const q=SEAT[d.k],z=d.zone;if(!s)return[q[0],q[1],q[2]];const two=here_.some(o=>o!==d&&o.zone===z),k=(s-1)/(STEPS-1),own=z===2?Math.sign(q[0])*(two?.27:.03):Math.sign(q[1])*(two?.27:.03),w=.09*S(s*2.3+d.k.length)*(1-k)*(two?.4:1),c=mix(z===2?q[3]:q[4],own,sm(0,1,k))+w,f=mix(z===2?q[4]:Math.abs(q[3]),d.W.near||.64,k**.92);return z===2?[c,f,0]:[z?f:-f,c,0]};
 function place(d,s,side){const[x,z,y]=spotOf(d,s);d.set(x,z,Math.atan2(-x,-z),s,side??(s%2?1:-1),EYE,y);d.twinAt();dirty=true}
 // ---------- where you look ----------
 const gaze={yaw:0,pitch:WAY[3][1],from:[0,WAY[3][1]],to:3,t:1,last:1,zoom:0};let view={h:2.2,w:1.2,p:-.30},free=null;
 function look(to){if(to===gaze.to)return;gaze.from=[gaze.yaw,gaze.pitch];gaze.to=to;gaze.t=0;if(to<2)gaze.last=to?-1:1;let y=WAY[to][0];if(to===2)y=PI*gaze.last;/* your eyes go to whoever is closest: aside, up to a face, or down to somebody on hands and knees */gaze.down=WAY[to][1];if(to!==3){const l=here_.filter(d=>d.zone===to).sort((a,b)=>b.step-a.step),d=l[0];if(d?.step)gaze.down=clamp(-.09+.80*Math.atan2(d.at.y-EYE.y,Math.hypot(d.at.x,d.at.z)),-.46,-.06);let s=0,w=0;for(const o of l){const g=.1+o.step**2;s+=g*Math.asin(S(Math.atan2(-o.at.x,-o.at.z)-y));w+=g}if(w)y+=clamp(s/w*.75,-.3,.3)}/* the shortest way round */while(y-gaze.yaw>PI+.31)y-=2*PI;while(y-gaze.yaw<-PI-.31)y+=2*PI;gaze.goal=y;dirty=true}
 gaze.goal=0;const DIR=V(0,0,0);
 function aim(dt,turnTime){if(free){G.look(free.eye,free.aim,free.w,free.h);return}gaze.t=Math.min(1,gaze.t+dt/turnTime);const k=sm(0,1,gaze.t),yw=mix(gaze.from[0],gaze.goal,k),pt=mix(gaze.from[1],gaze.to===3?view.p:gaze.down,k)-.05*S(k*PI);gaze.yaw=yw;gaze.pitch=pt;if(gaze.t>=1&&Math.abs(gaze.yaw)>PI*1.5)gaze.yaw-=Math.sign(gaze.yaw)*2*PI;gaze.zoom=gaze.to===3?1-k:gaze.from[0]===0||Math.abs(gaze.from[0])<.01?k:1;
  DIR.set(-S(yw)*C(pt),S(pt),-C(yw)*C(pt));const d=1.4,z=gaze.zoom;G.look([EYE.x,EYE.y,EYE.z],[EYE.x+DIR.x*d,EYE.y+DIR.y*d,EYE.z+DIR.z*d],mix(view.w,wide()?1.9:1.02,z),mix(view.h,wide()?1.55:1.75,z))}
 // ---------- where the furniture waits on the rug ----------
 const cam=new T.PerspectiveCamera(),ray=V(0,0,0);
 /** the place on a plane that lies under this point of the screen while you look at the house: y = height of the floor, or z = a plane that stands up */
 function under(x,y,o,{floor,z}={}){cam.projectionMatrix.copy(G.cam.projectionMatrix);cam.projectionMatrixInverse.copy(G.cam.projectionMatrixInverse);cam.position.copy(EYE);DIR.set(0,S(view.p),-C(view.p));cam.lookAt(ray.copy(EYE).add(DIR));cam.updateMatrixWorld();ray.set(x/innerWidth*2-1,1-y/innerHeight*2,.5).unproject(cam).sub(EYE).normalize();const t=floor!==undefined?(floor-EYE.y)/Math.min(-.02,ray.y):(z-EYE.z)/Math.min(-.02,ray.z);return o.copy(EYE).addScaledVector(ray,t)}
 let order=[];
 /** cells = [[x, y, width on the screen], …] for everything that has to be put somewhere */
 function homes(items,cells){order=items;items.forEach((k,i)=>{const p=P[k],q=cells[i]||cells.at(-1);if(q.z!==undefined){p.home.set(q.x,.013,q.z);p.hs=q.k;p.hr=clamp(-q.x*.42,-.5,.5);return}const[x,y,w]=q;under(x,y,p.home,{floor:.013});const d=p.home.distanceTo(EYE),f=innerHeight/2/Math.tan(G.cam.fov*PI/360);p.hs=clamp(w*d/f/Math.max(.20,WIDE[k])*.92,.45,1.05);p.hr=clamp(-p.home.x*.35,-.35,.35)})}
 let n=0,later=[];const see=(x,y,z)=>{cam.projectionMatrix.copy(G.cam.projectionMatrix);cam.position.copy(EYE);DIR.set(0,S(view.p),-C(view.p));cam.lookAt(ray.copy(EYE).add(DIR));cam.updateMatrixWorld();cam.matrixWorldInverse.copy(cam.matrixWorld).invert();ray.set(x,y,z).project(cam);return[(ray.x+1)/2*innerWidth,(1-ray.y)/2*innerHeight]};
 const me={A,P,have,mesh:a.mesh,
  /** brings the picture up to date, before something has to be found on it */aim(){aim(0,1);G.cam.updateMatrixWorld(true)},
  /** something a little later, unless the game stops first */after(s,f){later.push({t:s,f})},stop(){later=[];me.small=me.busy=0},
  /** where on the screen the foot and the left side of the house are, when you look at it */base:()=>see(0,0,X.hz+.05)[1],edge:()=>see(-X.hx-.10,.30,X.hz)[0],
  /** only this thing, in the middle of the world: for its picture */pose(k){for(let i=0;i<12;i++)gone(i);if(k)lay(id[k],V(0,0,0),1,.0);a.map.needsUpdate=true},
  gaze,real,LAMP,hi,glow,view,EYE,get here(){return here_},get order(){return order},invite,make,place,look,homes,under,roomAt,WIDE,
  set free(v){free=v;if(!v)gaze.t=1},get free(){return free},set dirty(v){dirty=v},front:0,lamps:new Float32Array(6),attic:1,flick:0,
  /** everything out of the house, onto the rug */
  reset(items){for(const k in P){const p=P[k];p.room=null;p.held=false;p.ts=0;p.v.set(0,0,0);if(items.includes(k)){p.s=0;p.ts=1;p.at.copy(p.home);p.at.y=.5+items.indexOf(k)*.12}else{p.s=0;p.ts=0}}hi.value.fill(0);me.lamps.fill(0);me.front=0},
  /** which thing is at this point of the screen, among those you may take */
  pick(x,y,items){let b=null,m=1e9;for(const k of items){const p=P[k];if(p.ts<=0)continue;const s=G.screen(W.copy(p.at).add(N.set(0,.085*p.s,0))),f=innerHeight/2/Math.tan(G.cam.fov*PI/360)/p.at.distanceTo(EYE),hw=Math.max(24,WIDE[k]*p.s*f*.62),hh=Math.max(26,.125*p.s*f),d=Math.hypot((s[0]-x)/hw,(s[1]-y)/hh);if(d<1.25&&d<m){m=d;b=k}}return b},
  /** the room under this point of the screen, or null */
  roomUnder(x,y){under(x,y,W,{z:X.hz});if(Math.abs(W.x)>X.hx+.03||W.y<.0||W.y>X.top+.01)return null;const f=W.y<X.fl[1]-.005?0:W.y<X.fl[2]-.005?1:2;return f*2+(W.x>0?1:0)},
  /** the doll comes right at you */
  lunge(d,k){/* right in front of your eyes, wherever those look */const x=-S(gaze.goal),zz=-C(gaze.goal),r=mix(d.W.near||.64,d.W.grab||.42,k);d.set(x*r,zz*r,Math.atan2(-x,-zz),STEPS,1,EYE,clamp(EYE.y+r*Math.tan(gaze.down)+.015-(d.at.y-(d.y||0)),-.3,.5)*k);dirty=true},
  frame(dt,{turn=.30,near=0}={}){n+=dt;for(const l of later)l.t-=dt;for(const l of later.filter(l=>l.t<=0)){later.splice(later.indexOf(l),1);l.f()}aim(dt,turn);
   /* candles: they burn low when somebody is close */const wob=1+.045*S(n*9.1)*S(n*3.7)+.03*S(n*23);me.flick=Math.max(0,me.flick-dt/.34);LAMP.uOn.value=wob*(1-.34*near*(.6+.4*S(n*17)*S(n*6.3)))*(1-.93*sm(0,.25,me.flick)*(me.flick>0?1:0));A.light.value=ease(A.light.value,me.attic*(1+.12*S(n*5.1)*S(n*2.3)),me.attic>.5?3:14,dt);
   for(let r=0;r<6;r++)LAMP.uL.value[r]=ease(LAMP.uL.value[r],me.lamps[r]*(.96+.04*S(n*11+r*2)),7,dt);
   // ---- furniture ----
   let c=0;for(const k in P){const p=P[k];if(p.ts<=0&&p.s<.01){gone(p.i);continue}if(!p.held){p.room!==null?roomAt(p.room,p.to):p.to.copy(p.home);p.tr=p.room!==null?0:p.hr;p.tz=p.room!==null?1:p.hs}else p.tz=.96;const g=p.held?26:p.fast?16:11;/* a thing that is let go hops to its place */p.at.x=ease(p.at.x,p.to.x,g,dt);p.at.z=ease(p.at.z,p.to.z,g,dt);p.at.y=ease(p.at.y,p.to.y,g,dt);p.s=ease(p.s,p.ts*p.tz,10,dt);p.ry=ease(p.ry,p.tr,9,dt);p.tip=ease(p.tip,p.held?clamp((p.to.x-p.at.x)*-3,-.35,.35):0,10,dt);const h=p.hop>0?S(p.hop*PI)*.02:0;p.hop=Math.max(0,p.hop-dt*4);W.copy(p.at).y+=h;lay(p.i,W.clone(),Math.max(.001,p.s),p.ry,p.held?.06:0,p.tip);
    if(!p.held&&p.s>.2){const y=p.room!==null?X.fl[p.room>>1]+.0015:.0145,o=c++,w=(WIDE[k]+.05)*p.s*1.25,l=.24*p.s,f=clamp(1-(p.at.y-p.to.y)*6);M.makeScale(w*f,1,l*f).setPosition(p.at.x,y,p.at.z+.004);spot.setMatrixAt(o,M)}}
   spot.count=c;spot.instanceMatrix.needsUpdate=true;
   // ---- the two halves of the front ----
   /* open, they lie flat against the sides */const o=mix(4.60,0,sm(0,1,me.front));lay(id.frontl,V(-X.hx-.004,0,X.hz+.006),1,-o);lay(id.frontr,V(X.hx+.004,0,X.hz+.006),1,o);glow.value[id.frontl]=glow.value[id.frontr]=me.front>.01?sm(.6,1,me.front)*1.5:0;
   // ---- you, in the attic ----
   lay(id.you,V(0,0,0),1.25,gaze.yaw,0,0,A.mini.matrixWorld);a.map.needsUpdate=true;
   // ---- dolls ----
   /* only who is where you look has to be drawn */for(const d of here_){d.g.visible=!!free||gaze.t<1||d.zone===gaze.to;d.lid=ease(d.lid??0,d.step?0:.92,d.step?30:4,dt);d.watch(free&&free.watch||EYE,d.lid)}
   if(dirty||shown!==gaze.to){dirty=false;shown=gaze.to;const z=free?free.lamp??0:gaze.to===3?-1:gaze.to;if(z<0)A.shadows(null);else A.shadows(real,z===2?1:z)}}};
 return me}
export {T,V,WHO,STEPS,SEAT};
