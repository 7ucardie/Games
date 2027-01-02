// All rules of The Cellar Below, free of any drawing: solid blocks, the two portals, falling, and things you carry.
// Everything is a box that stands straight, so portals lie on flat walls, floors and ceilings. A robot can play these same rules.
export const EYE=1.6,PW=.62,PH=1.12,FALL=15,RUN=4.5,JUMP=5.7;
const HALF=.28,HEAD=.13,GRIP=1.45,abs=Math.abs,min=Math.min,max=Math.max,hyp=Math.hypot;
export const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],add=(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
/* ---------- blocks: {a: lowest corner, b: highest corner} ---------- */
const meet=(p,q,e=1e-6)=>p.a[0]<q.b[0]-e&&p.b[0]>q.a[0]+e&&p.a[1]<q.b[1]-e&&p.b[1]>q.a[1]+e&&p.a[2]<q.b[2]-e&&p.b[2]>q.a[2]+e;
/** takes box q out of block p: what is left are at most six smaller blocks */
export function carve(p,q){if(!meet(p,q))return[p];const out=[],a=[...p.a],b=[...p.b];for(const i of[1,0,2]){if(q.a[i]>a[i]+1e-6){const h=[...b];h[i]=q.a[i];out.push({...p,a:[...a],b:h});a[i]=q.a[i]}if(q.b[i]<b[i]-1e-6){const l=[...a];l[i]=q.b[i];out.push({...p,a:l,b:[...b]});b[i]=q.b[i]}}return out}
/** a cellar starts as solid rock; rooms are cut out of it */
export class Rock{constructor(a,b){this.solids=[{a,b}];this.panels=[];this.heaps=[]}
 cut(x0,y0,z0,x1,y1,z1){const q={a:[min(x0,x1),min(y0,y1),min(z0,z1)],b:[max(x0,x1),max(y0,y1),max(z0,z1)]};this.solids=this.solids.flatMap(p=>carve(p,q));return this}
 fill(x0,y0,z0,x1,y1,z1,k){this.solids.push({a:[min(x0,x1),min(y0,y1),min(z0,z1)],b:[max(x0,x1),max(y0,y1),max(z0,z1)],...(k?{k}:{})});return this}
 /** a heap of coal around (x, z) on floor y, rx and rz wide and h high, kept inside box [x0, z0, x1, z1]. The rules walk over it as over small steps; what you see follows the same numbers */
 heap(x,z,rx,rz,h,y,box,w=.4){const q={at:[x,y,z],rx,rz,h,box};this.heaps.push(q);for(let i=Math.floor((box[0]-x)/w);i*w+x<box[2];i++)for(let j=Math.floor((box[1]-z)/w);j*w+z<box[3];j++){const x0=max(box[0],i*w+x),z0=max(box[1],j*w+z),x1=min(box[2],(i+1)*w+x),z1=min(box[3],(j+1)*w+z),t=high(q,(x0+x1)/2,(z0+z1)/2);if(t>.1&&x1-x0>.02&&z1-z0>.02)this.fill(x0,y,z0,x1,y+t,z1,'coal')}return this}
 /** a slab of moonstone: ax = axis it faces along (0 x, 1 y, 2 z), s = which way (1 or -1), c = where; then the two other axes, low to high */
 moon(ax,s,c,u0,v0,u1,v1){this.panels.push({ax,s,c,lo:[min(u0,u1),min(v0,v1)],hi:[max(u0,u1),max(v0,v1)]});return this}}
/** how high a heap is at (x, z), above its floor */
export const high=(q,x,z)=>q.h*max(0,1-hyp((x-q.at[0])/q.rx,(z-q.at[2])/q.rz));
/** the two axes along a surface that faces along ax */
export const FLAT=[[2,1],[0,2],[0,1]];
/** where a line first meets a block. Returns {t, p, ax, s} */
export function ray(o,d,far,solids){let best=null,bt=far;for(const q of solids){let t0=0,t1=bt,ax=-1,s=0,miss=false;for(let i=0;i<3;i++){if(abs(d[i])<1e-9){if(o[i]<=q.a[i]||o[i]>=q.b[i]){miss=true;break}continue}let n=(q.a[i]-o[i])/d[i],f=(q.b[i]-o[i])/d[i],w=-1;if(n>f){[n,f]=[f,n];w=1}if(n>t0){t0=n;ax=i;s=w}if(f<t1)t1=f;if(t0>t1){miss=true;break}}if(!miss&&ax>=0&&t0<bt){bt=t0;best={t:t0,ax,s,q}}}if(best)best.p=add(o,d,best.t);return best}
/* ---------- portals ---------- */
const unit=(ax,s)=>{const v=[0,0,0];v[ax]=s;return v};
export class Portal{constructor(i){this.i=i;this.on=false}
 set(p,n,u){this.p=p;this.n=n;this.u=u;this.r=cross(u,n);this.on=true;const h=[0,1,2].map(k=>abs(this.r[k])*PW+abs(u[k])*PH),/* as deep as a body needs before its eye is through: legs first in a floor */deep=(n[1]>.5?2.1:.7)/2+.01,c=add(p,n,.02-deep);this.hole={a:c.map((v,k)=>v-h[k]-abs(n[k])*deep),b:c.map((v,k)=>v+h[k]+abs(n[k])*deep)}}
 /** a point as seen from the portal: right, up, out of the wall */
 local(q){const d=sub(q,this.p);return[dot(d,this.r),dot(d,this.u),dot(d,this.n)]}
 turn(v){return[dot(v,this.r),dot(v,this.u),dot(v,this.n)]}
 out(l){return[0,1,2].map(k=>this.r[k]*l[0]+this.u[k]*l[1]+this.n[k]*l[2])}
 inside(l,e=0){return abs(l[0])<PW-e&&abs(l[1])<PH-e}}
/** in at a, out at b: points and directions */
export const through=(a,b,q)=>{const l=a.local(q);return add(b.out([-l[0],l[1],-l[2]]),b.p)},turned=(a,b,v)=>{const l=a.turn(v);return b.out([-l[0],l[1],-l[2]])};
/* ---------- somebody or something that moves: p = eye (you) or middle (a thing) ---------- */
const boxOf=(o,p=o.p)=>({a:[p[0]-o.r,p[1]-o.lo,p[2]-o.r],b:[p[0]+o.r,p[1]+o.hi,p[2]+o.r]});
export class Cellar{
 constructor(room){this.room=room;this.panels=room.panels;this.P=[new Portal(0),new Portal(1)];this.t=0;this.ev=[];this.start()}
 /** everything back to how it was; portals close */
 start(){const m=this.room;this.P.forEach(p=>p.on=false);this.things=(m.things||[]).map((q,i)=>({i,k:q.k,home:[...q.p],p:[...q.p],v:[0,0,0],r:q.r||.29,lo:q.h||.36,hi:q.h||.36,ground:false,ry:q.ry||0}));this.gates=(m.gates||[]).map(g=>({...g,open:0}));this.plates=(m.plates||[]).map(q=>({...q,down:0}));this.mark=m.start;this.you={p:[...m.start.p],v:[0,0,0],r:HALF,lo:EYE,hi:HEAD,ground:false,step:.36,me:true};this.held=null;this.air=0;this.want=0;this.done=false;this.hollow();this.ev.push({k:'start'})}
 /** back to the last safe place, for instance after a fall into the water */
 back(){Object.assign(this.you,{p:[...this.mark.p],v:[0,0,0],lo:EYE});this.held=null;this.ev.push({k:'back',mark:this.mark})}
 get linked(){return this.P[0].on&&this.P[1].on}
 /** an open pair of portals is a hole in the wall */
 hollow(){let l=this.room.solids;if(this.linked)for(const p of this.P)l=l.flatMap(q=>carve(q,p.hole));this.solids=l}
 get walls(){const g=this.gates.filter(g=>g.open<.98).map(g=>({a:[g.a[0],g.a[1]+(g.b[1]-g.a[1])*g.open,g.a[2]],b:g.b,k:'gate'}));return g.length?[...this.solids,...g]:this.solids}
 /** can a portal open here? h = where your light hits; look = where you look. Returns the place, or why not */
 spot(i,h,look){if(!h)return{no:'far'};const[U,W]=FLAT[h.ax],q=this.panels.find(p=>p.ax===h.ax&&p.s===h.s&&abs(p.c-h.p[h.ax])<.02&&h.p[U]>p.lo[0]&&h.p[U]<p.hi[0]&&h.p[W]>p.lo[1]&&h.p[W]<p.hi[1]);if(!q)return{no:'stone'};/* in a floor it lies along your look, or crosswise when that is the only way it fits */const X=[Math.sign(look[0])||1,0,0],Z=[0,0,Math.sign(look[2])||-1],half=u=>[U,W].map(k=>(abs(u[k])?PH:PW)+.03),up=(h.ax!==1?[[0,1,0]]:abs(look[0])>abs(look[2])?[X,Z]:[Z,X]).find(u=>half(u).every((v,k)=>q.hi[k]-q.lo[k]>v*2-.001));if(!up)return{no:'small'};const e=half(up),c=[h.p[U],h.p[W]];for(const k of[0,1]){c[k]=min(q.hi[k]-e[k],max(q.lo[k]+e[k],c[k]))}/* close to the floor it stands on the floor: no doorstep to trip over */if(h.ax!==1&&c[1]-q.lo[1]<PH+.5)c[1]=q.lo[1]+PH;
  const o=this.P[1-i],at=c=>{const p=[0,0,0];p[h.ax]=q.c;p[U]=c[0];p[W]=c[1];return p};if(o.on&&o.n[h.ax]===h.s&&abs(o.p[h.ax]-q.c)<.02){const f=[abs(o.u[U])?PH:PW,abs(o.u[W])?PH:PW],d=[c[0]-o.p[U],c[1]-o.p[W]],n=[e[0]+f[0]+.02,e[1]+f[1]+.02];if(abs(d[0])<n[0]&&abs(d[1])<n[1]){const l=[];for(const k of[0,1])for(const s of[-1,1]){const v=[...c];v[k]=(k?o.p[W]:o.p[U])+s*n[k];if(v[k]>=q.lo[k]+e[k]-.001&&v[k]<=q.hi[k]-e[k]+.001)l.push([abs(v[k]-c[k]),v])}if(!l.length)return{no:'full'};l.sort((a,b)=>a[0]-b[0]);c[0]=l[0][1][0];c[1]=l[0][1][1]}}
  return{p:at(c),n:unit(h.ax,h.s),u:up}}
 /** opens portal i (0 blue, 1 red) where you look */
 open(i,look){const h=ray(this.you.p,look,60,[...this.room.solids,...this.walls.filter(q=>q.k==='gate')]);/* light does not go around the corner of a portal that is already there */if(h&&this.linked)for(const p of this.P){const l=p.local(h.p);if(p!==this.P[i]&&abs(l[2])<.02&&p.inside(l)){this.ev.push({k:'fizzle',p:h.p,i,why:'full'});return false}}const s=this.spot(i,h,look);if(s.no){this.ev.push({k:'fizzle',p:h?.p,n:h&&unit(h.ax,h.s),i,why:s.no});return false}this.P[i].set(s.p,s.n,s.u);this.hollow();this.ev.push({k:'open',i,p:s.p});return true}
 /* ---------- moving ---------- */
 hits(o,p,W){const b=boxOf(o,p);for(const q of W)if(meet(b,q))return q;return null}
 /** already inside something: out by the shortest way. Things and people let each other go instead */
 apart(o,W){for(let k=0;k<4;k++){const b=boxOf(o),q=W.find(q=>!(q.thing||q.me)&&meet(b,q));if(!q)break;let m=.45,ax=-1,s=0;for(let i=0;i<3;i++){const u=q.b[i]-b.a[i],d=b.b[i]-q.a[i];if(u<m){m=u;ax=i;s=1}if(d<m){m=d;ax=i;s=-1}}if(ax<0)break;o.p[ax]+=s*(m+1e-4)}const b=boxOf(o);return W.filter(q=>!meet(b,q))}
 /** one axis at a time. The nearest thing in the way stops that axis, and it always ends between where it was and where it wanted to go */
 slide(o,dt,W){W=this.apart(o,W);const d=[o.v[0]*dt,o.v[1]*dt,o.v[2]*dt];o.ground=false;for(const i of[0,2,1]){if(!d[i])continue;const p=[...o.p],lo=i===1?o.lo:o.r,hi=i===1?o.hi:o.r,all=W.filter(q=>meet(boxOf(o,[0,1,2].map(k=>k===i?p[k]+d[k]:p[k])),q));p[i]+=d[i];if(!all.length){o.p=p;continue}
   // a low step: walk up instead of bumping into it
   if(i!==1&&o.step&&(o.was||o.v[1]<=0)){const up=max(...all.map(q=>q.b[1]))-(o.p[1]-o.lo);if(up>0&&up<=o.step){const r=[...p];r[1]+=up+.002;const l=[...o.p];l[1]=r[1];if(!this.hits(o,l,W)&&!this.hits(o,r,W)){o.p=r;o.rise=(o.rise||0)+up;continue}}}
   const e=1e-4,near=all.reduce((a,q)=>d[i]>0?(q.a[i]<a.a[i]?q:a):q.b[i]>a.b[i]?q:a);o.p[i]=d[i]>0?max(o.p[i],near.a[i]-hi-e):min(o.p[i],near.b[i]+lo+e);if(i===1&&d[1]<0){o.ground=true;o.on=near}if(abs(o.v[i])>6&&o.me)this.ev.push({k:'bump',v:abs(o.v[i])});if(i===1&&d[1]<0&&o.v[1]<-2.4)this.ev.push({k:'land',o,v:-o.v[1]});o.v[i]=0}
  o.was=o.ground}
 /** did o go through a portal between p0 and where it is now? */
 pass(o,p0){if(!this.linked)return null;for(const a of this.P){const z0=a.local(p0)[2],l=a.local(o.p);if(z0>=0&&l[2]<0&&z0<3){const k=z0/(z0-l[2]||1),m=a.local(add(p0,sub(o.p,p0),k));if(!a.inside(m,-.02))continue;const b=this.P[1-a.i];o.p=through(a,b,o.p);o.v=turned(a,b,o.v);/* a push, so that nobody falls straight back in */const s=dot(o.v,b.n),need=b.n[1]>.5?5.6:b.n[1]<-.5?.4:1.1;if(s<need)o.v=add(o.v,b.n,need-s);const w=hyp(...o.v);if(w>32)o.v=o.v.map(v=>v*32/w);return{a,b}}}return null}
 /** falling towards a portal in the floor: a little help to hit it, for you and for what you drop */
 aid(o,dt){if(!o.ground&&o.v[1]<-3&&this.linked)for(const p of this.P)if(p.n[1]>.5){const d=sub(p.p,o.p);if(d[1]<0&&d[1]>-14&&hyp(d[0],d[2])<2.2){const k=max(3.2,min(6,-1.6*o.v[1]/(1-d[1])))/* hurry when there is little time left */;o.v[0]+=(d[0]*k-o.v[0])*min(1,dt*6.5);o.v[2]+=(d[2]*k-o.v[2])*min(1,dt*6.5)}}}
 /** makes you fit where you just came out: you duck, the eye stays where it is */
 fit(W){const y=this.you;while(y.lo>.24&&this.hits(y,y.p,W))y.lo-=.04;for(let i=0;i<12&&this.hits(y,y.p,W);i++){const p=this.P.find(p=>abs(p.local(y.p)[2])<1.2&&p.inside(p.local(y.p),-.3));if(!p)break;y.p=add(y.p,p.n,.04)}}
 rise_(dt,W){const y=this.you,n=min(EYE-y.lo,dt*5.2);if(n<=0)return;const lo=y.lo;y.lo+=n;if(!this.hits(y,y.p,W))return;y.p[1]+=n;if(this.hits(y,y.p,W)){y.p[1]-=n;y.lo=lo}}
 /** m: {x, z} where you want to go (already turned to where you look), jump, look: direction of the eye */
 step(dt,m){const y=this.you,W0=this.walls,things=this.things;this.t+=dt;const T=W=>[...W,...things.filter(q=>q!==this.held).map(q=>({...boxOf(q),thing:q}))],W=T(W0);
  // walking, stopping, steering in the air
  const w=hyp(m.x,m.z),wx=w>1?m.x/w:m.x,wz=w>1?m.z/w:m.z,h=hyp(y.v[0],y.v[2]);if(y.ground){const slow=h>RUN+.6?16:w>.05?0:46,q=h?max(0,h-slow*dt)/h:0;y.v[0]*=q;y.v[2]*=q;if(w>.05&&h<=RUN+.6){const ax=wx*RUN-y.v[0],az=wz*RUN-y.v[2],l=hyp(ax,az),k=l?min(1,62*dt/l):0;y.v[0]+=ax*k;y.v[2]+=az*k}}
  else if(w>.05){const along=y.v[0]*wx+y.v[2]*wz,room=RUN*min(1,w)-along;if(room>0){const k=min(room,13*dt)/(hyp(wx,wz)||1);y.v[0]+=wx*k;y.v[2]+=wz*k}}
  this.air=y.ground?0:this.air+dt;this.want=m.jump?.12:this.want-dt;if(this.want>0&&this.air<.11&&y.v[1]<=.1){y.v[1]=JUMP;this.want=0;this.air=1;this.ev.push({k:'jump'})}
   this.aid(y,dt);
  y.v[1]=max(-32,y.v[1]-FALL*dt);const p0=[...y.p];y.rise=0;this.slide(y,dt,W);const g=this.pass(y,p0);if(g){/* what you hold must know at once that you stand on the other side, and look the other way */m={...m,look:turned(g.a,g.b,m.look),yaw:null};if(this.held)this.wrap=this.wrap?null:{a:g.b,b:g.a};this.fit(T(this.walls));this.ev.push({k:'through',a:g.a,b:g.b,me:true})}else this.rise_(dt,W);
  // things: they fall, lie still, and what you carry floats in front of you
  for(const o of things){const q0=[...o.p],V=[...W0,...things.filter(q=>q!==o).map(q=>({...boxOf(q),thing:q})),...(o===this.held?[]:[{...boxOf(y),me:true}])];if(o===this.held){const d=sub(this.hand(m.look),o.p),l=hyp(...d);this.far=l>1.6?(this.far||0)+dt:0;if(this.far>.5){this.drop();continue}const s=hyp(...d)*16,k=s>14?14/s:1,w=this.wrap?turned(this.wrap.a,this.wrap.b,y.v):y.v;/* towards your hands, and along with you */o.v=d.map((v,i)=>v*16*k+w[i]*.85);o.ry=m.yaw??o.ry}else{this.aid(o,dt);o.v[1]=max(-32,o.v[1]-FALL*dt);if(o.was){const s=hyp(o.v[0],o.v[2]),k=s?max(0,s-20*dt)/s:0;o.v[0]*=k;o.v[2]*=k}}
   if(o!==this.held&&o.was&&hyp(...o.v)<.3&&!this.linked){/* asleep, as long as something is under it */if(this.hits(o,[o.p[0],o.p[1]-.01,o.p[2]],V)){o.v=[0,0,0];continue}}this.slide(o,dt,V);const g=this.pass(o,q0);if(g){this.ev.push({k:'through',a:g.a,b:g.b,o});if(o===this.held)this.wrap=this.wrap?null:g}
   if(this.wet(o,.3)){if(o===this.held)this.drop();o.p=[...o.home];o.v=[0,0,0];this.ev.push({k:'splash',o,back:true})}}
  // plates and gates
  for(const q of this.plates){const on=[y,...things.filter(o=>o!==this.held)].some(o=>abs(o.p[0]-q.p[0])<q.r&&abs(o.p[2]-q.p[2])<q.r&&o.p[1]-o.lo-q.p[1]<.14&&o.p[1]-o.lo>q.p[1]-.1);if(on!==!!q.on){q.on=on;this.ev.push({k:'plate',q,on})}q.down+=((on?1:0)-q.down)*min(1,dt*9)}
  for(const g of this.gates){const on=this.plates.filter(q=>q.gate===g.id).every(q=>q.on),t=on?1:0;if(g.open!==t){const o=g.open;g.open=max(0,min(1,g.open+(on?dt/1.3:-dt/.7)));if(!on&&this.hits(y,y.p,this.walls.filter(q=>q.k==='gate')))g.open=o;if(!(g.say===on)){g.say=on;this.ev.push({k:'gate',g,on})}}}
  for(const q of this.room.marks||[])if(q!==this.mark&&this.in(q)&&!(q.n<=(this.mark.n||0))){this.mark=q;this.ev.push({k:'mark',q})}
  if(this.wet(y,.7)){this.ev.push({k:'splash',o:y});this.back()}
  if(!this.done&&this.in(this.room.exit)){this.done=true;this.ev.push({k:'done'})}}
 /** has o fallen in the water, d deep? */
 wet(o,d){const p=o.p;return(this.room.water||[]).some(w=>p[0]>w.a[0]-.2&&p[0]<w.b[0]+.2&&p[2]>w.a[1]-.2&&p[2]<w.b[1]+.2&&p[1]-o.lo<w.y-d)}
 in(q){const p=this.you.p;return p[0]>q.a[0]&&p[0]<q.b[0]&&p[1]>q.a[1]&&p[1]<q.b[1]&&p[2]>q.a[2]&&p[2]<q.b[2]}
 /* ---------- your hands ---------- */
 /** follows the eye through at most one portal: where a point at distance d in front of you really is */
 reach(look,d){const o=this.you.p;if(this.linked)for(const a of this.P){const z=a.local(o)[2],v=dot(look,a.n);if(z>0&&v<0){const t=z/-v;if(t<d&&a.inside(a.local(add(o,look,t)))){const b=this.P[1-a.i];return{o:through(a,b,o),d:turned(a,b,look),from:t,g:{a,b}}}}}return{o,d:look,from:0,g:null}}
 /** where what you carry wants to be, on the side where it is now: wrap = the portals it went through before you */
 hand(look){const p=add(this.you.p,look,GRIP);return this.wrap?through(this.wrap.a,this.wrap.b,p):p}
 /** what you could pick up right now */
 near(look){const q=this.reach(look,2.6);let b=null,bt=2.6;for(const o of this.things){const h=ray(q.o,q.d,2.6,[{a:add(boxOf(o).a,[.08,.08,.08],-1),b:add(boxOf(o).b,[.08,.08,.08])}]);if(h&&h.t>=q.from-.4&&h.t<bt){const w=ray(add(q.o,q.d,q.from+.001),q.d,h.t-q.from,this.walls);if(!w){bt=h.t;b=o}}}return b}
 grab(look){if(this.held)return this.drop();const o=this.near(look);if(!o)return false;this.held=o;this.wrap=this.reach(look,this.gap(o,look)).g;this.far=0;o.was=false;this.ev.push({k:'grab',o});return true}
 /** how far away a thing is along your look, also through a portal */
 gap(o,look){const q=this.reach(look,2.8);return q.g&&hyp(...sub(o.p,add(q.o,q.d,GRIP)))<hyp(...sub(o.p,add(this.you.p,look,GRIP)))?2.8:0}
 drop(){const o=this.held;if(!o)return false;this.held=null;this.wrap=null;const v=this.you.v;o.v=[v[0]*.8,max(0,v[1])*.6,v[2]*.8];this.ev.push({k:'drop',o});return true}
}
