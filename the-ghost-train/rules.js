// The Ghost Train without any drawing: which tunnels there are and where the rails go, how the wagon runs, what hangs in the way, and the train behind you.
// Metres and seconds. In every piece of tunnel the rails begin at 0, 0, 0 and run towards -z; x to the right, y up.
const rad=Math.PI/180,clamp=(x,a,b)=>x<a?a:x>b?b:x,sm=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)};
/** the pieces: l = metres of rail, turn = how far they bend to the left (degrees), pitch = how far they tip downhill */
export const PIECE={start:{l:16},brick:{l:15},niche:{l:15},bend:{l:15,turn:48},dip:{l:12,pitch:15},crest:{l:12,pitch:-15},mine:{l:15},minebend:{l:14,turn:62},bridge:{l:24},bridgebend:{l:20,turn:46},mouthin:{l:6},mouthout:{l:6},bones:{l:15},bonesend:{l:15},pipes:{l:15},flood:{l:15},fork:{l:16,turn:34},exit:{l:15},yard:{l:52}};
export const STEP=.1;
/** the rails through one piece: [x, y, z, heading (+ = left), slope (+ = up)] per 10 cm. A bend to the right is the same piece in a mirror */
export function rails(name){const P=PIECE[name],n=Math.round(P.l/STEP),o=[[0,0,0,0,0]];let x=0,y=0,z=0;/* the fork runs straight first, and then to one side */const a0=name==='fork'?.35:0;for(let i=0;i<n;i++){const q=(i+.5)/n,u=clamp((q-a0)/(1-a0),0,1),a=(P.turn||0)*rad*u,p=-(P.pitch||0)*rad*q;x-=Math.sin(a)*Math.cos(p)*STEP;y+=Math.sin(p)*STEP;z-=Math.cos(a)*Math.cos(p)*STEP;const e=(i+1)/n;o.push([x,y,z,(P.turn||0)*rad*clamp((e-a0)/(1-a0),0,1),-(P.pitch||0)*rad*e])}return o}
/* ---------- the way out. > = the bend goes to the right, < = to the left. After the slash: what hangs there, in two places per piece (4 and 11.5 metres in):
   b beam: duck   l post on the left, r post on the right: lean away   c something in the middle: lean either way   x a swarm: duck   a an axe that swings: be on the other side   - nothing
   souls that push you along: o straight ahead, ( on the left, ) on the right, _ down low ---------- */
export const WAY={
 a:'start/-- dip/-- brick/-o brick/-b crest/-- niche/-l brick/)- bend>/-- niche/-b brick/_- bend</-- brick/-r niche/c- brick/(b fork/--',
 a1:'pipes/-l pipes/)- bend</-- pipes/-b dip/-- pipes/_b pipes/-_ crest/-- pipes/c- bend>/-- pipes/-r pipes/(-',
 a2:'bones/-c bonesend/o- dip/-- bones/r- bones/-) bonesend/b- crest/-- bend>/-- bonesend/-l bend>/-- bones/-x bonesend/_-',
 b:'mine/-b mine/-- minebend</-- mine/-r dip/-- mine/(b mine/-- crest/-- mine/c- minebend>/-- mine/-_ mouthin/-- bridge/-) bridge/-l bridgebend</-- bridge/-a bridge/o- mouthout/-- mine/-b fork/--',
 b1:'flood/-b flood/_- bend>/-- flood/-c flood/o- bend</-- flood/-r flood/(x flood/_-',
 b2:'mine/ol dip/-- mine/-b mine/_- mine/(r crest/-- minebend</-- mine/cb minebend>/-- mine/o-',
 c:'brick/-- bend>/-- niche/-a dip/-- brick/-b brick/_- brick/l- brick/-) crest/-- bend</-- niche/-c brick/o- niche/r- brick/-b exit/_- yard/--'};
export const NAMES={a:'The Cellar',a1:'The Boiler Pipes',a2:'The Bone Hall',b:'The Old Mine',b1:'The Drowned Tunnel',b2:'The Narrow Seam',c:'The Last Stretch'};
export const FORKS={a:['a1','a2'],b:['b1','b2']};const NEXT={a1:'b',a2:'b',b1:'c',b2:'c'};
/** where the clock stops: so many metres into the yard */
export const LINE=16;
/** what can hit you. duck = you must be down, side = you must lean: -1 to the left, 1 to the right, 2 either way */
export const KIND={b:{duck:1},x:{duck:1},l:{side:1},r:{side:-1},c:{side:2},a:{side:2}};
const SOUL={o:[0,0],'(':[-1,0],')':[1,0],_:[0,1]};
/** the trains that come after you, from slow to fast: how long each one takes, and what you are when you beat it */
export const TRAINS=[{n:'The Milk Train',t:95,medal:'bronze'},{n:'The Night Mail',t:82,medal:'silver'},{n:'The Express',t:75,medal:'gold'},{n:'The Count’s Own',t:70.5,medal:'black'}];
/** it leaves this much later than you */export const LEAD=5;TRAINS.lead=LEAD;
/* how the wagon runs: it is pushed by something, held back by the air, and by every wheel that does not run straight */
export const PUSH=2.0,AIR=.0112,LOW=.66,G=9.8,GRIP=12.6,BOOST=1.7;
/** one run. step(dt, {lean: -1 to 1, duck: 0 to 1, brake: 0 or 1}) lets time pass */
export class Run{
 constructor(train=0){this.train=train;this.s=0;this.v=0;this.t=0;this.lean=0;this.duck=0;this.mods=[];this.things=[];this.way='';this.len=0;this.ev=[];this.hits=0;this.souls=0;this.stun=0;this.safe=0;this.scrape=0;this.wild=0;this.done=false;this.caught=false;this.out=0;this.split=[];this.add('a')}
 add(k){this.way+=(this.way?' ':'')+k;const s0=this.len;this.part={k,s0};for(const w of WAY[k].split(' ')){const[q,th]=w.split('/'),m=q.match(/^([a-z]+)([<>]?)/),name=m[1],P=PIECE[name],flip=m[2]==='>'?-1:1,M={name,flip,s0:this.len,l:P.l,way:k};this.mods.push(M);[...th].forEach((c,i)=>{const s=this.len+(P.l<14?P.l*(.25+.5*i):4+7.5*i);if(KIND[c])this.things.push({k:c,s,...KIND[c],id:this.things.length});else if(SOUL[c])this.things.push({k:'o',s,x:SOUL[c][0],low:SOUL[c][1],id:this.things.length})});this.len+=P.l}if(FORKS[k])this.fork=this.mods.at(-1);this.parts=[...(this.parts||[]),this.part]}
 /** how long the whole way is, for the train: what is not chosen yet counts as the middle of both */
 get total(){if(this._t?.w===this.way)return this._t.v;const L=k=>WAY[k].split(' ').reduce((a,w)=>a+PIECE[w.match(/^[a-z]+/)[0]].l,0),has=new Set(this.way.split(' '));let v=this.len-(has.has('c')?PIECE.yard.l-LINE:0);if(!has.has('a1')&&!has.has('a2'))v+=(L('a1')+L('a2'))/2;if(!has.has('b'))v+=L('b');if(!has.has('b1')&&!has.has('b2'))v+=(L('b1')+L('b2'))/2;if(!has.has('c'))v+=L('c')-PIECE.yard.l+LINE;this._t={w:this.way,v};return v}
 mod(s){let i=this.i||0;while(i<this.mods.length-1&&s>=this.mods[i].s0+this.mods[i].l)i++;while(i>0&&s<this.mods[i].s0)i--;if(s===this.s)this.i=i;return this.mods[i]}
 /** how sharply the rails bend here (1/metre, + = to the left), and how steep they are (+ = up) */
 bend(s){const m=this.mod(s),P=PIECE[m.name];if(!P.turn)return 0;const q=(s-m.s0)/m.l,a0=m.name==='fork'?.35:0;return q<a0?0:P.turn*rad/(m.l*(1-a0))*m.flip*sm(a0-.02,a0+.10,q)*(1-sm(.92,1.02,q))}
 slope(s){let p=0;for(const m of this.mods){const P=PIECE[m.name].pitch;if(s<m.s0)break;if(P)p-=P*rad*clamp((s-m.s0)/m.l,0,1)}return p}
 /** how far you should lean in this bend at this speed: -1 to 1, + = to the right */
 need(s=this.s,v=this.v){return -this.bend(s)*v*v/GRIP}
 /** when the train comes past this place */
 due(s=this.s){const T=TRAINS[this.train].t;return LEAD+(T-LEAD)*s/this.total}
 get lead(){return this.due()-this.t}
 step(dt,inp={}){if(this.caught)return;const over=this.done;if(!over)this.t+=dt;this.stun=Math.max(0,this.stun-dt);this.safe=Math.max(0,this.safe-dt);
  const go=(a,b,r)=>a+clamp(b-a,-r*dt,r*dt);this.duck=go(this.duck,over?0:inp.duck||0,inp.duck>this.duck?6.5:5);this.lean=go(this.lean,over?0:clamp(inp.lean||0,-1,1)*(1-.42*this.duck),4.6);
  const s=this.s,v=this.v,need=this.need(s,v),e=need?(Math.abs(need)-this.lean*Math.sign(need)):0,brake=over?1:inp.brake||0;this.brake=brake;let a=PUSH-AIR*v*v*(1-(1-LOW)*this.duck)-G*Math.sin(this.slope(s));
  /* not enough to the inside: the outer wheels lift and scrape. Leaning for nothing costs a little too */const under=Math.max(0,e-.16);this.scrape=Math.abs(need)>.15?under:0;a-=this.scrape*this.scrape*16+.5*this.scrape*v*.35;if(Math.abs(need)<.15)a-=1.1*this.lean*this.lean;else a-=1.6*Math.max(0,-e-.15)**2;
  this.wild=Math.max(0,this.wild+dt*(this.scrape>.62?1.9*this.scrape:-1.4));if(this.wild>1&&!over){this.wild=0;this.v*=.34;this.stun=.8;this.safe=1.1;this.hits++;this.ev.push({k:'spill',dir:Math.sign(need)})}
  if(brake)a-=over?Math.min(9,v*v/(2*Math.max(1.5,this.end-s)))+PUSH:8.5;if(this.stun>0)a=Math.min(a,1);this.v=Math.max(over?0:2,this.v+a*dt);if(over&&this.end-s<.3)this.v=0;if(s<2)this.v=Math.max(this.v,1+this.t*2.2);this.s+=this.v*dt;
  /* what you ride past between two moments */for(const q of this.things){if(q.past||q.s>this.s||q.s<s-1)continue;q.past=true;if(q.k==='o'){const x=this.lean,ok=q.low?this.duck>.55:q.x?x*q.x>.34:Math.abs(x)<.45&&this.duck<.6;if(ok&&!over){this.souls++;this.v+=BOOST;q.got=true;this.ev.push({k:'soul',q})}continue}
   if(over)continue;let ok=q.duck?this.duck>.55:q.side===2?q.k==='a'?this.lean*(Math.sin(this.t*2.6+q.s)>0?-1:1)>.30:Math.abs(this.lean)>.42:this.lean*q.side>.32;if(ok)this.ev.push({k:'past',q});else if(this.safe>0)continue;else{this.v*=.56;this.stun=.35;this.safe=.9;this.hits++;q.hit=true;this.ev.push({k:'hit',q})}}
  if(this.fork&&this.s>this.fork.s0+this.fork.l*.35){const m=this.fork,l=FORKS[this.part.k],side=this.lean>.02?1:this.lean<-.02?0:this.last??0;this.fork=null;/* left is the first */m.flip=side?-1:1;this.add(l[side]);this.ev.push({k:'fork',side,way:this.part.k})}if(Math.abs(this.lean)>.05)this.last=this.lean>0?1:0;
  const P=this.parts.find(p=>!p.seen&&this.s>=p.s0);if(P){P.seen=true;this.split.push([P.k,this.t]);this.ev.push({k:'part',way:P.k})}
  if(NEXT[this.part.k]&&this.s>this.len-95)this.add(NEXT[this.part.k]);const y=this.mods.at(-1);if(!over&&y.name==='yard'&&this.s>=y.s0+LINE){this.done=true;this.end=y.s0+y.l-9;this.ev.push({k:'out',t:this.t})}
  if(!this.done&&this.lead<0){this.caught=true;this.ev.push({k:'caught'})}}}
