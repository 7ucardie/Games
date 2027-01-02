// The Doll's House without any drawing or sound: how the house has to be furnished, who creeps up on you, and what happens when you look.
// The house has three floors of two rooms: room = floor * 2 + side, floor 0 is the ground floor, side 0 is on the left.
/** a row of numbers that is always the same for the same seed */
export const dice=s=>{s=(Math.imul(s,48271)+11)%2147483647||7;return()=>(s=s*48271%2147483647)/2147483647};
export const ITEMS=['bed','bath','stove','piano','clock','table','sofa','cradle','mirror'];
export const ROOMS=6,floor=r=>r>>1,side=r=>r&1;
/** what a rule can say about where things stand. p = {thing: room}. A rule about something that is not in a room yet is neither right nor wrong */
export const RULE={
 above:{two:1,ok:(a,b)=>floor(a)===floor(b)+1&&side(a)===side(b),say:(a,b)=>`The ${a} goes directly above the ${b}.`},
 beside:{two:1,ok:(a,b)=>floor(a)===floor(b),say:(a,b)=>`The ${a} and the ${b} are next to each other.`},
 higher:{two:1,ok:(a,b)=>floor(a)>floor(b),say:(a,b)=>`The ${a} is on a higher floor than the ${b}.`},
 apart:{two:1,ok:(a,b)=>floor(a)!==floor(b),say:(a,b)=>`The ${a} and the ${b} are never on the same floor.`},
 same:{two:1,ok:(a,b)=>side(a)===side(b),say:(a,b)=>`The ${a} and the ${b} are on the same side.`},
 cross:{two:1,ok:(a,b)=>side(a)!==side(b),say:(a,b)=>`The ${a} and the ${b} are on different sides.`},
 on:{ok:(a,v)=>floor(a)===v,say:(a,v)=>`The ${a} is ${['on the ground floor','in the middle','at the top'][v]}.`},
 off:{ok:(a,v)=>floor(a)!==v,say:(a,v)=>`The ${a} is not ${['on the ground floor','in the middle','at the top'][v]}.`},
 hand:{ok:(a,v)=>side(a)===v,say:(a,v)=>`The ${a} is on the ${v?'right':'left'}.`}};
/** true, false, or null when something is still missing */
export const judge=(c,p)=>{const a=p[c.a];if(a===undefined)return null;const R=RULE[c.k];if(!R.two)return R.ok(a,c.v);const b=p[c.b];return b===undefined?null:R.ok(a,b)};
export const say=c=>RULE[c.k].say(c.a,RULE[c.k].two?c.b:c.v);
/** the same in a few words, for the note: things are written as {sofa} and drawn as small pictures */
export const note=c=>{const a=`{${c.a}}`,b=`{${c.b}}`,F=['on the ground floor','in the middle','at the top'];return{above:`${a} directly above ${b}`,beside:`${a} next to ${b}`,higher:`${a} higher than ${b}`,apart:`${a} ${b} not on one floor`,same:`${a} ${b} on the same side`,cross:`${a} ${b} on different sides`,on:`${a} ${F[c.v]}`,off:`${a} not ${F[c.v]}`,hand:`${a} on the ${c.v?'right':'left'}`}[c.k]};
/** every way to put these things in the rooms */
function* ways(items,i=0,p={},used=0){if(i===items.length){yield p;return}for(let r=0;r<ROOMS;r++)if(!(used>>r&1)){p[items[i]]=r;yield*ways(items,i+1,p,used|1<<r)}delete p[items[i]]}
/** how many ways are right, up to two */
const count=(items,l,max=2)=>{let n=0;for(const p of ways(items))if(l.every(c=>judge(c,p))&&++n>=max)break;return n};
/** a house to furnish: n things, and just enough rules for one answer. plain = how many rules may simply name a floor or a side */
export function puzzle(seed,n,plain=1){const R=dice(seed),mix=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=R()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
 for(let t=0;t<400;t++){const items=mix(ITEMS).slice(0,n),rooms=mix([0,1,2,3,4,5]),at={};items.forEach((k,i)=>at[k]=rooms[i]);const pair=[],one=[];
  for(const a of items){for(const b of items)if(a!==b)for(const k of['above','higher'])if(RULE[k].ok(at[a],at[b]))pair.push({k,a,b});for(const v of[0,1,2])one.push({k:at[a]>>1===v?'on':'off',a,v});one.push({k:'hand',a,v:side(at[a])})}
  for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)for(const k of['beside','apart','same','cross'])if(RULE[k].ok(at[items[i]],at[items[j]])){const[a,b]=R()<.5?[items[i],items[j]]:[items[j],items[i]];pair.push({k,a,b})}
  /* the clear ones first, the vague ones only when they are needed */const W={above:.1,beside:.15,higher:.4,apart:.7,same:.5,cross:.5},P=mix(pair).map(c=>({c,w:W[c.k]+R()*.9})).sort((a,b)=>a.w-b.w).map(q=>q.c),O=mix(one).sort((a,b)=>(a.k==='off')-(b.k==='off')).slice(0,9),l=[];let now=1e9;
  /* not more than two of a kind, or every house feels the same */const all=()=>count(items,l,1e9),much=k=>l.filter(c=>c.k===k).length>=(k==='above'||k==='beside'||k==='higher'?2:1)+(t>200?9:0);for(const c of[...P.slice(0,n),...O.slice(0,plain),...P.slice(n),...O.slice(plain)]){if(RULE[c.k].two&&much(c.k))continue;if(l.some(q=>q.a===c.a&&q.b===c.b||q.a===c.b&&q.b===c.a))continue;l.push(c);const w=all();if(w===now)l.pop();else now=w;if(now===1)break}
  if(now!==1)continue;/* whatever can be missed goes out again */for(let i=l.length-1;i>=0;i--){const c=l.splice(i,1)[0];if(count(items,l)>1)l.splice(i,0,c)}
  if(l.length>n+1||l.length<Math.min(3,n)||items.some(k=>!l.some(c=>c.a===k||c.b===k)))continue;return{items,at,rules:mix(l)}}
 return puzzle(seed+977,n,plain+1)}
// ---------- who lives here ----------
/** zone = where they come from: 0 left, 1 right, 2 from behind. pace = how much faster or slower than the others, quiet = you hardly hear them */
export const DOLLS={clara:{n:'Clara',zone:0,pace:1},bear:{n:'Mr. Button',zone:1,pace:.85},baby:{n:'the baby',zone:2,pace:1.05,quiet:1},soldier:{n:'the Corporal',zone:1,pace:1.25},jester:{n:'Giggles',zone:0,pace:1.15},twin:{n:'Clarissa',zone:2,pace:1}};
/** how many steps there are between a shelf and you */export const STEPS=6;
/** the houses, one after the other. n = things, plain = simple rules, who, T = seconds from the shelf to you, dark = now and then the light in the attic goes out, move = somebody moves your furniture when you look away */
export const HOUSES=[
 {n:3,plain:1,who:['clara'],T:34,seed:11},
 {n:3,plain:1,who:['clara','bear'],T:32,seed:25},
 {n:4,plain:1,who:['clara','bear'],T:29,seed:31},
 {n:4,plain:1,who:['clara','bear','baby'],T:29,seed:47},
 {n:4,plain:0,who:['clara','bear','baby'],T:27,seed:59,move:1},
 {n:5,plain:1,who:['bear','baby','jester'],T:27,seed:67},
 {n:5,plain:1,who:['clara','soldier','baby'],T:29,seed:73,dark:1},
 {n:5,plain:0,who:['clara','bear','twin','soldier'],T:25,seed:83,move:1},
 {n:6,plain:1,who:['jester','bear','baby','soldier'],T:24,seed:97,dark:1},
 {n:6,plain:0,who:['clara','jester','bear','soldier','baby'],T:23,seed:109,move:1,dark:1}];
/** how long it takes to turn your head, how long you have to look at somebody before they give up, and how long they then stay on their shelf */
export const TURN=.30,STARE=1.0,REST=[4,9];
export class Night{constructor(i,seed){const H=this.house=HOUSES[Math.min(i,HOUSES.length-1)];this.i=i;const S=seed??H.seed+(i>=HOUSES.length?i*131:0);this.R=dice(S*7+3);Object.assign(this,puzzle(S,H.n,H.plain));this.in={};this.t=0;this.ev=[];this.look=3;this.turn=1;this.over=null;this.dark=0;this.darkAt=14+this.R()*10;this.away=0;this.moved=0;this.glances=0;const T=H.T*(i>=HOUSES.length?Math.max(.6,1-.05*(i-HOUSES.length+1)):1);
  this.dolls=H.who.map((k,j)=>({k,...DOLLS[k],p:0,T:T/DOLLS[k].pace,wait:2.5+j*3.2+this.R()*2.5,seen:0,step:0,id:j}))}
 rest(d){return REST[0]+this.R()*(REST[1]-REST[0])*(.55+.45*this.house.T/30)}
 /** 0 left, 1 right, 2 behind you, 3 the house */
 gaze(z){if(z===this.look||this.over)return;this.look=z;this.turn=0;if(z!==3)this.glances++;this.ev.push({k:'turn',to:z})}
 /** is this zone in sight now? */sees(z){return this.look===z&&this.turn>.55}
 put(k,r){if(this.over||this.look!==3)return false;const was=this.in[k];if(was===r)return false;const o=Object.keys(this.in).find(q=>this.in[q]===r);/* two things that change places */if(o)was===undefined?delete this.in[o]:this.in[o]=was;this.in[k]=r;this.ev.push({k:'put',item:k,room:r,out:o&&was===undefined?o:null,swap:o&&was!==undefined?o:null});this.check();return true}
 take(k){if(this.over||this.in[k]===undefined)return false;const r=this.in[k];delete this.in[k];this.ev.push({k:'take',item:k,room:r});return true}
 get done(){return this.items.every(k=>this.in[k]!==undefined)&&this.rules.every(c=>judge(c,this.in))}
 check(){if(this.done&&!this.over){this.over='tidy';this.ev.push({k:'tidy'})}}
 /** how close the nearest one is, 0 to 1 */get near(){return Math.max(0,...this.dolls.map(d=>d.p))}
 step(dt){if(this.over)return;this.t+=dt;this.turn=Math.min(1,this.turn+dt/TURN);const hurry=1+.08*Math.min(3,this.t/60);
  for(const d of this.dolls){if(this.sees(d.zone)){/* it stands still, and if you look long enough it was never there */if(d.p>0){d.seen+=dt;if(d.seen>=STARE&&!d.shut){d.shut=1;this.ev.push({k:'shut',d})}}}
   else{if(d.shut){d.shut=0;d.p=0;d.step=0;d.wait=this.rest(d);this.ev.push({k:'back',d})}d.seen=Math.max(0,d.seen-dt*.8);if(d.wait>0)d.wait-=dt;else{d.p+=dt*hurry/d.T;const s=Math.min(STEPS,Math.floor(d.p*STEPS));if(s!==d.step){d.step=s;this.ev.push({k:'step',d,s})}if(d.p>=1&&!this.over){d.p=1;this.over='caught';this.by=d;this.ev.push({k:'caught',d})}}}}
  if(this.over)return;
  /* the light in the attic */if(this.house.dark){if(this.dark>0){this.dark-=dt;if(this.dark<=0){this.darkAt=this.t+12+this.R()*12;this.ev.push({k:'light'})}}else if(this.t>=this.darkAt){this.dark=5+this.R()*3;this.ev.push({k:'dark'})}}
  /* somebody is at your furniture as soon as you look the other way */if(this.look!==3&&this.turn>=1)this.away+=dt;else if(this.look===3&&this.turn>.5){if(this.house.move&&this.away>.9&&this.t-this.moved>16){const l=Object.keys(this.in);if(l.length>1){const k=l[this.R()*l.length|0],free=[0,1,2,3,4,5].filter(r=>!l.some(q=>this.in[q]===r)),r=free.length?free[this.R()*free.length|0]:this.in[l.find(q=>q!==k)],o=l.find(q=>this.in[q]===r),was=this.in[k];if(o)this.in[o]=was;this.in[k]=r;this.moved=this.t;this.ev.push({k:'moved',item:k,from:was,room:r,swap:o||null});this.check()}}this.away=0}}
 /** three buttons if you are quick */get buttons(){if(this.over!=='tidy')return 0;const n=this.house.n,w=10+n*n*1.5+this.rules.length*3;return this.t<w?3:this.t<w*1.7?2:1}}
