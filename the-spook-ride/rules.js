// The Spook Ride without any drawing: where the rails go, how fast the cart runs, who jumps out at you and when, and what a shot is worth.
// Metres and seconds; x to the right, y up, and the ride begins towards -z. s = metres along the rails.
const rad=Math.PI/180,clamp=(x,a,b)=>x<a?a:x>b?b:x,sm=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)};
/** the rails: go = straight on (length, how much it climbs), turn = a bend (degrees, + is left; radius) */
export const TRACK=[['go',19],['turn',-90,2.6],['go',17.4],['turn',90,2.6],['go',27.8],['turn',90,2.6],['go',12,-5],['go',16],['turn',-90,2.6],['go',11,4],['go',21],['go',9]];
export const STEP=.1;
/** the rails as points: x, y, z, heading (0 = towards -z, + = to the left), slope, per 10 cm */
export const PATH=(()=>{const o=[];let x=0,y=0,z=5,a=0;const put=p=>o.push(new Float32Array([x,y,z,a,p]));put(0);for(const[k,l,v]of TRACK){if(k==='go'){const n=Math.round(l/STEP),y0=y,up=v||0;for(let i=1;i<=n;i++){const q=i/n,e=STEP/l;x-=Math.sin(a)*STEP;z-=Math.cos(a)*STEP;const h=up*sm(0,1,q);put(up?Math.atan((up*(sm(0,1,q+e)-sm(0,1,q-e)))/(2*STEP)):0);y=y0+h;o[o.length-1][1]=y}}else{const L=Math.abs(l)*rad*v,n=Math.round(L/STEP),d=l*rad/n,c=L/n;for(let i=0;i<n;i++){a+=d/2;x-=Math.sin(a)*c;z-=Math.cos(a)*c;a+=d/2;put(0)}}}return o})();
export const LENGTH=(PATH.length-1)*STEP;
/** where you are after s metres */
export function at(s,o={}){const q=clamp(s/STEP,0,PATH.length-1.001),i=q|0,f=q-i,a=PATH[i],b=PATH[i+1];o.x=a[0]+(b[0]-a[0])*f;o.y=a[1]+(b[1]-a[1])*f;o.z=a[2]+(b[2]-a[2])*f;o.a=a[3]+(b[3]-a[3])*f;o.p=a[4]+(b[4]-a[4])*f;return o}
/** how fast the cart runs: [after so many metres, metres per second]; in between it changes smoothly */
const SPEED=[[0,.35],[.4,.7],[4,1.15],[19,1.2],[23,.95],[40,1.15],[45,1],[52,.85],[58,1.15],[62,.85],[72,1.15],[76.5,1.5],[79,4],[86,6.4],[88.6,3.4],[92,1.2],[96,.85],[104,1.05],[108.5,.9],[112,.75],[119,.85],[121,1.05],[128,.9],[138,1.2],[141,1.5],[143,.7],[144,0]];
/** where it stands still: [after so many metres, seconds] */
export const STOPS=[[.05,5],[14.2,2.6],[32,4],[53.6,7.5],[65.6,5.5],[97.6,8],[131,6.5],[143.6,25]];
/** the scenes: name, and where each one begins */
export const SCENES=[['The Way In',0],['The Painted Wood',4.4],['The Wine Cellar',23.1],['The Deep Shaft',40.6],['The Gallery of Mirrors',58],['The Drop',76.5],['The Crypt',89.5],['The Chain',108.5],['The Yard',119.5],['The Master of the House',140.5]];
/** who can be hit: r = how large, pts = what it is worth, hp = how many corks */
export const KIND={bat:{r:.34,pts:50},crow:{r:.34,pts:60},rat:{r:.20,pts:100},spider:{r:.40,pts:80},queen:{r:.95,pts:400,hp:7},bones:{r:.42,pts:40},ghost:{r:.52,pts:90},eyes:{r:.26,pts:30},skull:{r:.21,pts:70},dead:{r:.50,pts:80,hp:2},mummy:{r:.52,pts:200,hp:4},hand:{r:.28,pts:60},wolf:{r:.58,pts:150},were:{r:.62,pts:250,hp:3},straw:{r:.50,pts:80},bottle:{r:.15,pts:20},pumpkin:{r:.27,pts:25},gold:{r:.19,pts:500},rose:{r:.26,pts:40},maid:{r:.50,pts:-200},count:{r:.60,pts:100}};
const ease=t=>{t=clamp(t,0,1);return t*t*(3-2*t)},back=t=>{t=clamp(t,0,1)-1;return 1+2.6*t*t*t+1.6*t*t},mix=(a,b,t)=>a+(b-a)*t;
/* ---------- how they move: f(t, o, ride) puts x, y, z and dir into o; dir 0 looks along +z, towards a cart that comes from there ---------- */
const set=(o,x,y,z,dir=0)=>{o.x=x;o.y=y;o.z=z;o.dir=dir};
const turn=(o,g)=>{o.dir=Math.atan2(g.eye.x-o.x,g.eye.z-o.z)};
const hang=(x,y,z,w,f,p)=>(t,o,g)=>{const a=t*f+p;set(o,x+w*Math.sin(a),y+.22*Math.sin(a*2.3+p),z+.35*Math.cos(a*.7));turn(o,g)};
/** slides out from behind something and back again: from a to b */
const peek=(a,b,life)=>(t,o,g)=>{const k=t<.5?back(t/.42):1-ease((t-life+.4)/.4);set(o,mix(a[0],b[0],k),mix(a[1],b[1],k),mix(a[2],b[2],k));turn(o,g)};
const run=(a,b,v,hop=0)=>(t,o)=>{const l=Math.hypot(b[0]-a[0],b[2]-a[2]),k=Math.min(1,t*v/l);set(o,mix(a[0],b[0],k),mix(a[1],b[1],k)+Math.abs(Math.sin(t*hop))*.06*(hop>0),mix(a[2],b[2],k),Math.atan2(b[0]-a[0],b[2]-a[2]))};
/** comes at you: from a place, in so many seconds, with a curve */
const dive=(a,sec,cx=0,cy=0)=>(t,o,g)=>{const k=clamp(t/sec,0,1),q=k*k*(1.6-.6*k),s=Math.sin(k*Math.PI);set(o,mix(a[0],g.eye.x,q)+cx*s,mix(a[1],g.eye.y-.05,q)+cy*s,mix(a[2],g.eye.z,q));turn(o,g)};
const walk=(a,b,v)=>(t,o)=>{const l=Math.hypot(b[0]-a[0],b[2]-a[2])||1,k=Math.min(1,t*v/l);set(o,mix(a[0],b[0],k),mix(a[1],b[1],k),mix(a[2],b[2],k),Math.atan2(b[0]-a[0],b[2]-a[2]));o.v=k<1?v:0};
const still=(x,y,z,dir)=>(t,o,g)=>{set(o,x,y,z,dir||0);if(dir===undefined)turn(o,g)};
/** on a thread: down, dangle, up again */
const thread=(x,y,z,life,top=7.4)=>(t,o,g)=>{const d=ease(t/.9)*(1-ease((t-life+.9)/.9)),w=Math.exp(-t*.6)*.30+.06;set(o,x+w*Math.sin(t*3.1+x*7),mix(top,y,d)+.06*Math.sin(t*5+z),z+w*.6*Math.cos(t*2.7+z*5));turn(o,g)};
/* ---------- who waits where. s = the cart has come this far, d = and then so many seconds later, life = how long ---------- */
function guests(R){const pick=(l,n)=>{l=[...l];const o=[];while(n-->0&&l.length)o.push(l.splice(R()*l.length|0,1)[0]);return o},r=(a,b)=>a+(b-a)*R(),L=[],add=(k,s,life,f,o={})=>L.push({k,s,d:0,life,f,hp:KIND[k].hp||1,...o});
 // in front of the door: the eyes of the skull, and bats to practise on
 for(const i of[-1,1])add('eyes',0,11,still(i*1.0,3.72,1.0,0),{d:1.2,big:1,r:.48});for(let i=0;i<3;i++)add('bat',0,10,hang(r(-1.3,1.3),r(2.1,3.3),r(1.2,2.3),r(.7,1.5),r(1.1,1.7),r(0,6)),{d:1+i*1.6});
 // the painted wood
 for(let i=0;i<5;i++)add('bat',5.2+i*1.5,5.5,hang(r(-.5,.5),r(1.9,2.7),-5.6-i*2.1,r(.5,1.1),r(1.5,2.4),r(0,6)),{wire:1});
 for(const[z,i]of pick([[-5.4,1],[-7.3,-1],[-9.0,1],[-10.9,-1],[-12.6,1],[-14.3,-1],[-16.4,-1]],5))add('bones',5-z-5.2,2.9,peek([i*2.5,.02,z],[i*1.18,.02,z],2.9));
 for(const z of pick([-6,-8.2,-10,-12,-13.6],3))add('eyes',5-z-5.6,2.2,still((R()<.5?-1:1)*1.92,r(1,2.3),z));add('bones',14.2,2.3,peek([-.6,-1.9,-18.0],[-.6,.0,-18.0],2.3),{d:.3});add('bones',14.2,2.1,peek([.7,-1.9,-18.0],[.7,.0,-18.0],2.1),{d:.9});
 // the cellar: bottles to smash, rats on the racks, and somebody between them
 for(const[x,y,z]of pick([[7.4,2.0,-13.72],[8.0,2.0,-13.78],[8.7,2.0,-13.7],[9.5,2.0,-13.76],[12.5,2.0,-13.72],[13.3,2.0,-13.76],[14.1,2.0,-13.72],[16.8,.84,-13.8],[4.3,1.08,-13.75],[17.1,.84,-13.62]],7))add('bottle',22.6,99,still(x,y,z,0),{until:x+23.1-2.6+.3});
 for(const[a,b]of pick([[[7.1,1.98,-13.9],[10.1,1.98,-13.9]],[[14.4,1.98,-13.9],[12.1,1.98,-13.9]],[[13.5,.03,-18.0],[6.5,.03,-18.2]],[[17.5,.03,-14.9],[10.5,.03,-15.1]]],3))add('rat',Math.max(24.6,23.1+Math.min(a[0],b[0])-2.6-3.4),99,run(a,b,1.9,16),{end:1});
 add('bones',28.4,2.6,peek([11.0,.02,-13.0],[10.95,.02,-14.35],2.6));add('bones',32,2.6,peek([15.2,.02,-13.0],[15.1,.02,-14.4],2.6),{d:.5});for(let i=0;i<4;i++)add('bat',32,2.9,dive([18.9,r(2.2,3.7),-16.6+r(-1.6,1.6)],2.9,r(-.2,.2),r(.1,.7)),{d:.4+i*.75,hits:1});
 // the shaft
 for(let i=0;i<7;i++)add('spider',42+i*1.55,4.4,thread(22.6+(i%2?-1:1)*r(.75,2.3),r(1.1,2.7),-22.3-i*1.5,4.4),{d:r(0,.4)});
 add('queen',53.6,7.2,(t,o,g)=>{const d=ease(t/1.5),j=t>6.3?ease((t-6.3)/.55):0;set(o,mix(22.6+.35*Math.sin(t*1.7),g.eye.x,j),mix(mix(8.2,2.35,d)+.10*Math.sin(t*3),g.eye.y,j),mix(-32.0,g.eye.z-.3,j));turn(o,g)},{d:.2,hits:1});
 // mirrors: who is real, and who is not?
 {const z=pick([-36,-38.7,-41.4],3);z.forEach((q,i)=>{const a=i%2?-1:1;add('ghost',44.6-19.2-q-5.4,2.7,(t,o)=>{const k=t/2.7;set(o,22.6+a*mix(-2.6,2.6,k),1.05+.25*Math.sin(t*3),q,a*1.5708)})})}
 for(let i=0;i<3;i++)add('ghost',65.6,3.2,(t,o,g)=>{const k=t/3.2,a=i%2?-1:1;set(o,22.6+a*mix(-2.5,1.2,ease(k*1.3)),1.1+.3*Math.sin(t*2+i),mix(-44.4-i*.9,-42.6,k));turn(o,g)},{d:.3+i*1.15});add('maid',65.6,4,walk([20.9,0,-49.6],[24.6,0,-49.4],.95),{d:1.2});
 // the drop: a whole flock comes up out of the dark
 for(let i=0;i<12;i++){const x=r(-1.05,1.05),y=r(.9,2.5);add('bat',76.8,2.9,(t,o,g)=>{const q=at(91-t*5.2,{}),c=Math.cos(q.a),s=Math.sin(q.a),w=x+.25*Math.sin(t*4+i);set(o,q.x+c*w,q.y+y+.15*Math.sin(t*5+i*2),q.z-s*w);turn(o,g)},{d:i*.13})}
 // the crypt
 const bays=[[3.6,-45.16],[3.6,-54.04],[-.4,-45.16],[-.4,-54.04],[-4.4,-45.16],[-7.9,-45.1]];for(let i=0;i<8;i++){const q=90.3+i*1.62,c=96.5-q,l=bays.filter(([x])=>x<c-1.9&&x>c-8.5);if(!l.length)continue;const[x,z]=l[R()*l.length|0];add('skull',q,3.2,still(x+r(-1.05,1.05),r(-4.3,-2.9),z,z>-50?Math.PI:0),{d:r(0,.5)})}
 for(const[q,x,z,i]of[[90.8,1.3,-46.2,1],[93.2,-1.6,-53.2,-1],[96.0,-4.9,-46.3,1],[101.2,-9.6,-47.4,1]])add('dead',q,8,walk([x,-5,z],[x+.9,-5,-49.6+i*1.15],.42));
 add('mummy',97.6,7.6,walk([-8.2,-5,-49.8],[-2.9,-5,-49.6],.72),{d:.2,hits:1});for(let i=0;i<3;i++){const x=r(-7.6,-5.2),z=i%2?-46.9:-52.4;add('hand',97.6,5,run([x,-4.97,z],[x+1.5,-4.97,z+(i%2?-1.9:1.9)],.55),{d:.5+i*1.1})}
 // the chain: it is very quiet here
 for(let i=0;i<4;i++){const q=at(112+i*2.1),a=i%2?-1:1;add('eyes',108.8+i*1.9,2.6,still(q.x+a*1.5,q.y+r(1.1,1.9),q.z))}
 // the yard
 for(const[x,z]of pick([[-12.9,-66.8],[-8.3,-68.6],[-13.4,-71.8],[-8.0,-75.6],[-12.8,-77.4],[-8.9,-80.0]],4))add('hand',119.5-63.1-z-6.4,3.6,peek([x,-1.55,z],[x,-.72,z],3.6),{up:1});
 for(const[x,z]of pick([[-9.0,-66.2],[-12.3,-69.4],[-8.9,-71.4],[-12.4,-74.9],[-9.1,-78.0],[-12.1,-80.6],[-7.3,-69.9]],5))add('pumpkin',119,99,still(x,-.82,z,x<-10.6?.5:-.5),{until:119.5-63.1-z+.4});
 for(let i=0;i<4;i++){const a=i%2?-1:1,z=-71-i*3.2;add('crow',120.6+i*2.9,3.4,(t,o)=>{const k=t/3.4;set(o,-10.6+a*mix(-7,7,k),1.2+.9*Math.sin(k*3.1)+i*.15,z+1.6*Math.sin(k*3),a*1.35)})}
 add('straw',124.6,4.2,still(-7.0,-1,-73.4));add('wolf',126,99,(t,o)=>{const k=t*3.7;set(o,-14.6+.5*Math.sin(k*.35),-.82+.34*Math.max(0,Math.sin(k*.9)),-64.5-k,Math.PI);o.v=3.7},{d:.2,life:4.6});add('maid',128.4,5.5,walk([-15.2,-.9,-80.6],[-12.9,-.9,-80.2],.5));
 for(const[a,b]of pick([[[-6.2,-1,-80.5],[-9.3,-1,-77.6]],[[-14.9,-1,-79.5],[-11.9,-1,-77.4]]],1))add('dead',131,6.4,walk(a,b,.5),{d:.2});add('were',131,4.3,(t,o,g)=>{const k=clamp((t-.5)/3.3,0,1),q=k*k,h=t>3.1?Math.sin(clamp((t-3.1)/1.1,0,1)*2.3)*1.2:0;set(o,mix(-7.6,g.eye.x,q),mix(-1,g.eye.y-1.5,q)+h,mix(-83.0,g.eye.z-.5,q));turn(o,g);o.v=2.6},{d:1.4,hits:1});
 // the Count himself: bats out of his sleeve, roses, and then he is suddenly somewhere else
 for(let w=0;w<3;w++)for(let i=0;i<3;i++)add('bat',143.6,2.6,dive([-10.6+(i-1)*.5,1.0,-93.6],2.6,(i-1)*r(1.2,2.2),r(.4,1.5)),{d:3.4+w*2.1+i*.28,hits:1,sleeve:1});
 for(let i=0;i<6;i++)add('rose',143.6,1.9,dive([-10.6+.3,1.1,-93.5],1.9,r(-.9,.9),r(.5,1.3)),{d:10.4+i*.62,hits:1});
 [[-13.2,-91.0],[-8.1,-90.2],[-12.1,-89.6]].forEach(([x,z],i)=>add('count',143.6,1.65,still(x,-1,z),{d:14.9+i*1.7,jump:1}));
 // twice on every ride, somewhere, a skull of gold
 for(const[s,life,x,y,z]of pick([[8,3,1.6,2.9,-10.5],[26,3.4,12.9,2.62,-19.2],[47,3.4,20.5,2.6,-27.8],[92.5,3.2,2.6,-4.9,-46.6],[123,3.4,-13.6,.55,-71],[60.5,2.6,22.6,2.7,-44.5]],2))add('gold',s,life,still(x,y,z));
 return L.sort((a,b)=>a.s+a.d*.01-b.s-b.d*.01)}
export const RANKS=[[0,'You kept your eyes shut'],[4000,'Nervous passenger'],[8000,'Brave enough'],[12500,'Good shot'],[18000,'Ghost hunter'],[24000,'Terror of the house'],[30000,'The Count wants a word with you'],[36000,'One of the family']];
export const rank=n=>RANKS.filter(r=>n>=r[0]).pop()[1];
/** one ride. step(dt) lets time pass; shoot(eye, direction, how generous) fires a cork */
export class Ride{
 constructor(seed=Date.now()%2147483646+1){this.q=seed;const R=()=>(this.q=this.q*16807%2147483647)/2147483647;this.s=0;this.v=0;this.t=0;this.score=0;this.streak=0;this.run=0;this.best=0;this.shots=0;this.hits=0;this.list=guests(R);this.live=[];this.n=0;this.wait=0;this.stops=STOPS.map(q=>[...q]);this.ev=[];this.scene=-1;this.pos=at(0);this.eye={x:0,y:1.5,z:5};this.end=false;this.stood=0;this.standing=null;this.tally={};this.look={y:0,p:0,vy:0,vp:0,fy:0,fp:0,vfy:0,vfp:0,yaw:0,pitch:0,held:0,on:null};glance(this,0)}
 speed(){const l=SPEED;let i=0;while(i<l.length-2&&this.s>=l[i+1][0])i++;const[a,u]=l[i],[b,w]=l[i+1];return u+(w-u)*sm(a,b,this.s)}
 get times(){return clamp(1+Math.floor(this.streak/4),1,5)}
 step(dt){if(this.end)return;this.t+=dt;const st=this.stops[0];let goal=this.speed();if(st){const d=st[0]-this.s;/* it brakes in time */if(d<1.6)goal=Math.min(goal,Math.sqrt(Math.max(0,d)*1.1)+.02);if(d<.03){if(!this.standing){this.standing=st[0];this.stood=0;this.ev.push({k:'stop',s:st[0]})}goal=0;this.v=0;this.stood+=dt;/* nobody left: on we go */if(st[1]<20&&st[0]>1&&this.stood>1&&!this.list.some(q=>q.s===st[0]&&(q.on===undefined||q.on>this.t))&&!this.live.some(q=>q.dead===undefined&&KIND[q.k].pts>0))st[1]=Math.min(st[1],this.stood+.6);if(this.stood>=st[1]){this.stops.shift();this.standing=null;this.ev.push({k:'go'});if(!this.stops.length){this.end=true;this.ev.push({k:'end'});return}}}}
  const up=this.pos.p;this.v+=(goal-this.v)*Math.min(1,dt*(Math.abs(up)>.15?3.2:1.9));if(goal===0&&this.v<.03)this.v=0;this.s=Math.min(LENGTH-1,this.s+this.v*dt);at(this.s,this.pos);const p=this.pos;this.eye.x=p.x;this.eye.y=p.y+1.5;this.eye.z=p.z;
  while(this.scene<SCENES.length-1&&this.s>=SCENES[this.scene+1][1]){this.scene++;this.ev.push({k:'scene',i:this.scene})}
  /* whoever is due. What belongs to a stop waits until the cart has stopped there */
  for(const q of this.list){if(q.on!==undefined)continue;const at_=STOPS.some(z=>z[0]===q.s);if(at_?this.standing===q.s:this.s>=q.s){q.on=this.t+q.d;this.live.push(q)}}
  for(const q of this.live){const t=this.t-q.on;if(t<0)continue;if(!q.up_){q.up_=true;q.id=++this.n;q.p={x:0,y:0,z:0,dir:0,v:0};this.ev.push({k:'come',q})}if(q.dead===undefined)q.f(t,q.p,this);if(q.dead===undefined&&(t>q.life||q.until&&this.s>q.until||q.end&&t>.3&&q.was&&Math.hypot(q.p.x-q.was[0],q.p.z-q.was[1])<1e-5)){q.gone=true;if(q.hits&&KIND[q.k].pts>0){this.streak=this.run=0;this.ev.push({k:'bite',q})}else this.ev.push({k:'gone',q})}q.was=[q.p.x,q.p.z]}
  this.live=this.live.filter(q=>!q.gone&&(q.dead===undefined||this.t-q.dead<1.6));glance(this,dt)}
 /** the middle of what you have to hit */
 heart(q,o={}){const h={bones:1.12,dead:1.15,mummy:1.25,were:1.05,straw:1.2,maid:1.0,count:1.35,wolf:.45,hand:.10,ghost:.55,pumpkin:.16,bottle:.13,rat:.06}[q.k]||0;o.x=q.p.x;o.y=q.p.y+h;o.z=q.p.z;return o}
 /** who is in front of the pistol: eye, direction, and how generous we are */
 aimed(e,d,wide=1){let b=null,bd=1e9;const c={};for(const q of this.live){if(q.dead!==undefined||!q.up_||this.t<q.on)continue;this.heart(q,c);const x=c.x-e.x,y=c.y-e.y,z=c.z-e.z,l=x*d.x+y*d.y+z*d.z;if(l<.3||l>32)continue;const m=Math.sqrt(Math.max(0,x*x+y*y+z*z-l*l)),r=(q.r||KIND[q.k].r)*(KIND[q.k].pts<0?.8:wide)+l*.012*wide;if(m<r){const w=m/r+l*.02;if(w<bd){bd=w;b=q}}}return b}
 shoot(e,d,wide=1){if(this.end)return null;this.shots++;const b=this.aimed(e,d,wide);
  if(!b){/* a miss costs you one step */if(this.streak>3)this.ev.push({k:'lost'});this.streak=Math.max(0,(this.times-2)*4);this.run=0;this.ev.push({k:'miss'});return null}
  const K=KIND[b.k];b.hp--;b.hit=this.t;this.hits++;if(K.pts<0){this.streak=this.run=0;this.score=Math.max(0,this.score+K.pts);b.dead=this.t;this.ev.push({k:'sorry',q:b,pts:K.pts});return b}this.streak=Math.min(19,this.streak+1);this.best=Math.max(this.best,++this.run);if(b.hp>0){this.score+=10*this.times;this.ev.push({k:'hit',q:b,pts:10*this.times});return b}
  const pts=K.pts*this.times;b.dead=this.t;this.score+=pts;this.tally[b.k]=(this.tally[b.k]||0)+1;this.ev.push({k:'kill',q:b,pts,times:this.times});return b}}
/* ---------- where you look: along the rails, and towards whoever is there. Your own aim comes on top of it ---------- */
const LOOKS=[[0,0,15],[3,0,11],[5,0,0],[14,0,0],[19,-10,0],[23,-8,0],[34,0,0],[42,0,8],[52,0,9],[57,0,0],[62.2,0,0],[63.6,-80,-3],[64.7,-80,-3],[65.5,0,0],[71,6,0],[76,4,-8],[80,0,4],[87,0,3],[92,0,0],[107,-6,4],[114,0,6],[119,0,2],[130,0,0],[140,0,7],[143,0,3],[150,0,2]];
/** lets the eyes of the cart follow what happens. Called by step(). y, p = towards the middle of them all, for a wide screen; fy, fp = towards one of them at a time, for a narrow one */
export function glance(g,dt){let i=0;while(i<LOOKS.length-2&&g.s>=LOOKS[i+1][0])i++;const a=LOOKS[i],b=LOOKS[i+1],k=sm(a[0],b[0],g.s),q=at(g.s+.9,{}),yaw=q.a+(a[1]+(b[1]-a[1])*k)*rad,pitch=q.p*(q.p>0?.9:.55)+(a[2]+(b[2]-a[2])*k)*rad,l=g.look,h={};let W=.9,Y=0,P=0,best=null,top=0,on=false;
 for(const t of g.live){if(!t.up_||t.dead!==undefined||g.t<t.on)continue;g.heart(t,h);const x=h.x-g.eye.x,y=h.y-g.eye.y,z=h.z-g.eye.z,d=Math.hypot(x,z);if(d<.9||d>15)continue;let e=Math.atan2(-x,-z)-yaw;e=Math.atan2(Math.sin(e),Math.cos(e));if(Math.abs(e)>1.4)continue;const u=Math.atan2(y,d)-pitch,left=t.until?Math.max(.1,(t.until-g.s)/Math.max(.3,g.v)):t.life-(g.t-t.on),pr=t.k==='bottle'||t.k==='pumpkin'?.35:t.k==='gold'?3:KIND[t.k].pts<0?.6:KIND[t.k].pts>=150||t.k==='straw'||t.k==='count'?2:1,w=Math.exp(-d/6)*pr*(Math.abs(e)>1?.4:1)*(left<.5?left*2:1);W+=w*3;Y+=w*3*e;P+=w*3*u;
  if(Math.abs(e-l.fy)<.36&&Math.abs(u-l.fp)<.55)t.seen=(t.seen||0)+dt;const s=w*(1+1.2/Math.max(.4,left))/(1+(t.seen||0)*2.2);if(t===l.on){on=true;l.e=e;l.u=u}if(s>top&&left>.45){top=s;best=t;l.e2=e;l.u2=u}}
 l.held+=dt;if(best&&(!on||l.held>1.1&&best!==l.on)){l.on=best;l.held=0;l.e=l.e2;l.u=l.u2;on=true}if(!on)l.on=null;const fe=on?clamp(l.e,-1.2,1.2)*.94:0,fu=on?clamp(l.u,-.6,.7)*.85:0;
 const go=(v,w,to,f=16)=>{l[w]+=((to-l[v])*f-l[w]*1.8*Math.sqrt(f))*dt;l[v]+=l[w]*dt};go('y','vy',Y/W,9);go('p','vp',clamp(P/W,-.5,.6),9);go('fy','vfy',fe,10);go('fp','vfp',fu,10);l.yaw=yaw;l.pitch=pitch}
/** the direction of the eyes; wide = 1 on a wide screen, where you see more and the head turns less */
export const gaze=(g,wide=0,o={})=>{const l=g.look,k=.38*wide;o.yaw=l.yaw+l.fy*(1-wide)+l.y*k;o.pitch=l.pitch+l.fp*(1-wide)+l.p*k;return o};
