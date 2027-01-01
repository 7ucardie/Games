// You: every bone is worked out live, so running, aiming, throwing, rolling and falling flow into each other.
import {actor,Pose,CLIP} from './people.js';
import {settle} from './gait.js';
const TAU=Math.PI*2,s=Math.sin,clamp=(x,a,b)=>x<a?a:x>b?b:x,sm=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)},mix=(a,b,k)=>a+(b-a)*k,turn=a=>a-Math.round(a/TAU)*TAU;
const arm=(q,S,x,z,fx,fz=0,h=0)=>{const g=S==='L'?1:-1;q.set('arm'+S,x,0,g*z);q.set('fore'+S,fx,0,g*fz);q.set('hand'+S,h,0,0)},R=['armR','foreR','handR'],L=['armL','foreL','handL'],B=['spine','chest'];
/** what arms and trunk do on top of running: t = seconds, b = which bones, f(pose, 0 to 1), grip = the tool sits firmly in the hand */
const ACT={
 throw:{t:.36,b:[...B,...R],f:(q,k)=>{const r=sm(.30,.58,k);q.set('spine',mix(-.02,.24,r),mix(-.30,.30,r),0);q.set('chest',mix(-.10,.26,r),mix(-.42,.46,r),0);arm(q,'R',mix(-2.75,-.95,r),mix(.55,.10,r),mix(-1.55,-.10,r),0,mix(-.5,.4,r))}},
 lob:{t:.44,b:[...B,...R],f:(q,k)=>{const r=sm(.28,.66,k);q.set('spine',mix(.22,-.04,r),mix(-.25,.22,r),0);q.set('chest',mix(.20,-.08,r),mix(-.35,.30,r),0);arm(q,'R',mix(.85,-1.95,r),mix(.25,.15,r),mix(-.30,-.35,r),0,mix(.3,-.3,r))}},
 swing:{t:.46,b:[...B,...R,...L],grip:1,f:(q,k)=>{const r=sm(.22,.62,k);q.set('spine',.18,mix(-.70,.75,r),0);q.set('chest',.16,mix(-.80,.85,r),mix(.08,-.08,r));arm(q,'R',mix(-1.55,-1.25,r),mix(.75,-.45,r),-.35,0,-.2);arm(q,'L',mix(-1.25,-1.40,r),mix(-.55,.40,r),-.65,0,0);q.set('propR',-1.25,0,mix(-.5,.5,r))}},
 raise:{t:.42,b:[...B,...L],f:(q,k)=>{const r=s(Math.min(1,k*1.25)*Math.PI*.5);q.set('spine',.02,.10,0);q.set('chest',-.10,.26,0);arm(q,'L',-1.95*r-.4,.10,-.45,0,.1)}},
 call:{t:.60,b:[...B,'head',...R,...L],f:(q,k)=>{q.set('spine',-.10,0,0);q.set('chest',-.16,0,0);q.set('head',-.22,0,0);arm(q,'R',-2.45,.35,-.40);arm(q,'L',-2.45,.35,-.40)}},
 power:{t:.95,b:[...B,'neck','head',...R,...L],f:(q,k)=>{const r=sm(.34,.50,k);q.set('spine',mix(-.20,.24,r),0,0);q.set('chest',mix(-.26,.26,r),0,0);q.set('neck',mix(-.08,-.08,r),0,0);q.set('head',mix(-.30,-.22,r),0,0);arm(q,'R',mix(-2.85,-.95,r),mix(.55,1.05,r),mix(-.5,-.12,r));arm(q,'L',mix(-2.85,-.95,r),mix(.55,1.05,r),mix(-.5,-.12,r))}},
 hurt:{t:.34,b:[...B,'head',...R,...L],f:(q,k)=>{q.set('spine',-.26,.10,0);q.set('chest',-.24,.20,.08);q.set('head',.30,-.15,.12);arm(q,'R',-.70,.75,-.70);arm(q,'L',-.60,.80,-.60)}}};
/** which movement goes with which weapon */
export const HAND={knives:'throw',stakes:'throw',water:'lob',pumpkin:'lob',spade:'swing',sparks:'raise',bolt:'call',bell:'call'};
export class Hero{
 constructor(D,name,cap){this.name=name;const a=this.a=actor(D,name,cap);this.q=a.pose;this.b=new Pose(D,D.parts[0]);this.o=new Pose(D,D.parts[0]);/* how low the hips are at every speed, in steps of .3 metres per second */this.low=Array.from({length:12},(_,i)=>settle(this.b,CLIP.run,.3+i*.3));this.far=1.5;this.sets={};for(const k in ACT)this.sets[k]=new Set(ACT[k].b.map(n=>this.q.id[n]));this.all=[];this.step=0;this.idle=Math.random();this.look=0;this.run=0;this.tw=0;this.v=0;this.sw=[[0,0],[0,0]];this.pe=[[0,0],[0,0]];this.lean=0;this.land=0;this.size=1.16;this.mesh=a.mesh}
 /** a walk or a run that fits speed v (of a figure of normal size) */
 pace(q,t,v){const x=clamp((v-.3)/.3,0,10.99),i=x|0;q.reset();q.drop=mix(this.low[i],this.low[i+1],x-i);CLIP.run(q,t,Math.max(.3,Math.min(3.6,v)));this.far=q.gait.S;return q}
 /** starts a movement; a stronger one takes over */
 act(k){if(!ACT[k])return;const l=this.all;if(l.length&&l.at(-1).k==='power'&&k!=='hurt')return;const old=l.find(q=>q.k===k);if(old){if(old.t>ACT[k].t*.55)old.t=ACT[k].t*.12}else{if(l.length>2)l.shift();l.push({k,t:0})}}
 /** o: x, z, v = speed in metres per second, top = full speed, dir = where you walk, aim = where the nearest enemy is (or null), roll 0 to 1, fall 0 to 1, flash */
 show(dt,o){const q=this.q,A=this.a,run=o.v>.05,was=this.look;const want=run?o.dir:o.aim!=null&&!o.roll?o.aim:o.dir;this.look+=turn(want-this.look)*Math.min(1,dt*(run?12:6));const w=dt>0?turn(this.look-was)/dt:0,acc=dt>0?clamp((o.v-this.v)/dt,-40,40):0;this.v=o.v;
  this.run+=((run?clamp(o.v/.7,0,1):0)-this.run)*Math.min(1,dt*11);if(run)this.pv=(this.pv||o.v)+(o.v-(this.pv||o.v))*Math.min(1,dt*9);/* the speed the legs are at; while you come to a stop they finish their step */const b0=this.step;this.step+=(run?o.v:this.pv||0)*this.run*dt/(this.far*this.size);this.idle=(this.idle+dt*.30)%1;const beat=Math.floor((this.step+.23)*2);this.foot=run&&beat!==Math.floor((b0+.23)*2)?beat%2?-1:1:0;/* the left foot comes down on even beats */
  q.reset();CLIP.idle(q,this.idle);if(this.run>.01)q.blend(this.pace(this.b,this.step%1,(this.pv||o.v)/this.size),this.run);
  // look and aim at the nearest enemy while the legs run on
  const tw=o.aim!=null?clamp(turn(o.aim-this.look),-1.35,1.35):0;this.tw+=(tw-this.tw)*Math.min(1,dt*9);q.add('spine',0,this.tw*.30,0);q.add('chest',0,this.tw*.38,0);q.add('neck',0,this.tw*.14,0);q.add('head',0,this.tw*.18,0);
  // what the arms do
  let grip=0;for(const m of this.all){m.t+=dt;const a=ACT[m.k],k=m.t/a.t;if(k>=1)continue;this.o.e.set(q.e);a.f(this.o,k);const wt=sm(0,.16,k)*(1-sm(.70,1,k));q.blend(this.o,wt,this.sets[m.k]);if(m.k==='swing'){const p=q.id.propR*3;for(let i=0;i<3;i++)q.e[p+i]=this.o.e[p+i]*wt}if(a.grip)grip=Math.max(grip,wt)}this.all=this.all.filter(m=>m.t<ACT[m.k].t);q.grip=grip;
  // cloth, hat and lantern come a little later than the body
  const sp=(S,tx,tz,k,c)=>{const n=Math.min(dt,.04);[[0,tx],[1,tz]].forEach(([i,t])=>{const p=S[i];p[1]+=(k*(t-p[0])-c*p[1])*n;p[0]=clamp(p[0]+p[1]*n,-1.1,1.1)})};sp(this.sw,-acc*.016,-w*.075,130,11);sp(this.pe,-acc*.020-(run?.10*s(this.step*TAU*2):0),-w*.07+(run?.16*s(this.step*TAU):.03*s(this.idle*TAU)),46,2.6);const[[cx],[cz]]=this.sw,[[lx],[lz]]=this.pe;q.add('cape',cx,0,cz);q.add('back',cx*.8,0,cz);q.add('front',cx*.5,0,cz*.8);q.add('tailL',cx*.4,0,cz*.8);q.add('tailR',cx*.4,0,cz*.8);q.add('hat',cx*.12,0,cz*.14);q.add('propL',lx,0,lz);
  // lean into a turn
  this.lean+=(clamp(-w*.022,-.20,.20)*this.run-this.lean)*Math.min(1,dt*8);q.add('hips',0,0,this.lean);this.land=Math.max(0,this.land-dt*5);let sq=1-.16*s(this.land*Math.PI),die=0;
  if(o.roll>0){const k=o.roll,c=sm(0,.18,k)*(1-sm(.82,1,k));this.b.reset();for(const S of'LR'){this.b.set('leg'+S,-2.0,0,0);this.b.set('shin'+S,2.1,0,0);arm(this.b,S,-1.35,-.10,-1.7)}this.b.set('spine',.55,0,0);this.b.set('chest',.55,0,0);this.b.set('neck',.35,0,0);this.b.set('head',.45,0,0);q.blend(this.b,c);const p=q.id.hips*3;q.e[p]=k*TAU;q.e[p+1]=q.e[p+2]=0;q.up=-4.4*s(k*Math.PI);this.land=1}
  if(o.fall>0){const k=sm(0,.62,o.fall);this.b.reset();arm(this.b,'L',-.5,1.25,-.5);arm(this.b,'R',-.4,1.35,-.4);this.b.set('legL',-.30,0,.16);this.b.set('shinL',.55,0,0);this.b.set('legR',.05,0,-.14);this.b.set('head',-.25,.3,0);q.blend(this.b,k);const p=q.id.hips*3;q.e[p]=-1.50*k;q.up=-7.6*k*k;die=clamp((o.fall-1.2)/1.1,0,.999)}
  A.show(o.x,o.y||0,o.z,this.look,this.size,o.flash||0,die,.05*this.run,sq,0,o.mood||0);return this}
 /** where the hand with the light is now, in the world */
 hand(side='L'){const q=this.q,b='prop'+side,p=q.piv[q.id[b]],v=q.at(b,p[0],p[1]-(side==='L'?.10:0),p[2]),c=Math.cos(this.look),n=Math.sin(this.look),k=this.size,o=this.mesh.instanceMatrix.array;return[o[12]+(v.x*c+v.z*n)*k,o[13]+v.y*k,o[14]+(-v.x*n+v.z*c)*k]}}
