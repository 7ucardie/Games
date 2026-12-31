// All rules of The Garden Nights, free of any drawing: robots play these same rules to balance the game.
// Want another area? Add an entry to AREAS and a layout with the same name in LAYOUT. The menu, saving and unlocking follow by themselves.
const TAU=Math.PI*2,clamp=(v,a,b)=>v<a?a:v>b?b:v,hyp=Math.hypot,floor=Math.floor;
export const RARITY=[{n:'Plain',p:1,c:'#c9c0ac'},{n:'Fine',p:1.5,c:'#8fd08a'},{n:'Rare',p:2.2,c:'#7fb2ff'},{n:'Haunted',p:3.4,c:'#ffb04a'}];
/** weapons and spells: s(p) gives the numbers at power p (1 to 10) */
export const GEAR={
 sparks:{n:'Lantern Sparks',t:'Spell',d:'Sparks fly at the nearest enemies.',s:p=>({dmg:15+4.6*(p-1),n:1+floor((p-1)/1.5),cd:.96-.05*(p-1)})},
 knives:{n:'Silver Knives',t:'Weapon',d:'Thrown at the closest enemy. They pass through.',s:p=>({dmg:15+3.6*(p-1),n:2+floor((p-1)/1.9),pierce:2+floor(p/3),cd:1.2-.055*(p-1)})},
 spade:{n:"Gardener's Spade",t:'Weapon',d:'A wide swing at whatever is closest. Knocks enemies back.',s:p=>({dmg:38+7.5*(p-1),r:2.6+.07*(p-1),cd:1.3-.05*(p-1)})},
 stakes:{n:'Wooden Stakes',t:'Weapon',d:'A handful at once, at short range. Extra damage to bosses.',s:p=>({dmg:21+7*(p-1),n:3+floor((p-1)/1.5),pierce:1+floor(p/4),cd:1.55-.07*(p-1)})},
 pumpkin:{n:'Pumpkin Bombs',t:'Weapon',d:'You leave them behind. They explode.',s:p=>({dmg:32+7*(p-1),n:1+floor((p-1)/4),r:1.9+.045*(p-1),cd:3.3-.11*(p-1)})},
 salt:{n:'Salt Circle',t:'Spell',d:'Burns and slows everything close to you.',s:p=>({dmg:9+2.1*(p-1),r:2.05+.1*(p-1)})},
 water:{n:'Holy Water',t:'Spell',d:'Bottles break and leave burning pools.',s:p=>({dmg:4.6+1.6*(p-1),n:1+floor((p-1)/3.3),r:1.3+.045*(p-1),dur:3+.12*(p-1),cd:3.3-.11*(p-1)})},
 crows:{n:'Circling Crows',t:'Spell',d:'Crows fly around you and bite.',s:p=>({dmg:21+4*(p-1),n:2+floor((p-1)/1.9),r:2.1+.05*(p-1)})},
 bell:{n:'Church Bell',t:'Spell',d:'One stroke pushes everything away.',s:p=>({dmg:36+7*(p-1),r:3.5+.14*(p-1),cd:4.2-.18*(p-1)})},
 bolt:{n:'Lightning',t:'Spell',d:'Strikes enemies at random.',s:p=>({dmg:30+7*(p-1),n:1+floor((p-1)/2.1),cd:2.4-.1*(p-1)})}};
export const LABEL={dmg:'Damage *',n:'* at a time',cd:'Every * seconds',r:'Reach * metres',pierce:'Passes through *',dur:'Burns * seconds'};
/** upgrades: v = effect of one plain card */
export const UPS={
 boots:{n:'Good Boots',d:p=>`You walk ${pc(.07*p)} faster.`,f:(s,p)=>s.speed*=1+.07*p},
 coat:{n:'Thick Coat',d:p=>`${Math.round(20*p)} more health.`,f:(s,p)=>s.max+=20*p},
 charm:{n:'Moon Charm',d:p=>`${pc(.1*p)} more damage.`,f:(s,p)=>s.dmg+=.1*p},
 hands:{n:'Quick Hands',d:p=>`Everything fires ${pc(.055*p)} faster.`,f:(s,p)=>s.cd*=Math.max(.5,1-.055*p)},
 wick:{n:'Long Wick',d:p=>`${pc(.08*p)} more reach.`,f:(s,p)=>s.area+=.08*p},
 stone:{n:'Lodestone',d:p=>`Souls and silver come to you from ${pc(.3*p)} further.`,f:(s,p)=>s.pick*=1+.3*p},
 herbs:{n:'Garden Herbs',d:p=>`You heal ${(.35*p).toFixed(1)} health every second.`,f:(s,p)=>s.regen+=.35*p},
 whet:{n:'Whetstone',d:p=>`${pc(.055*p)} more chance of double damage.`,f:(s,p)=>s.crit+=.055*p},
 button:{n:'Lucky Button',d:p=>`Better cards and more silver: ${pc(.12*p)} more luck.`,f:(s,p)=>s.luck+=.12*p},
 book:{n:'Old Diary',d:p=>`${pc(.09*p)} more experience.`,f:(s,p)=>s.xp+=.09*p}};
const pc=v=>Math.round(v*100)+'%';
/** what you find in chests: rings and trinkets stack, an amulet changes one weapon or spell */
export const RELICS=[
 {id:'silver',k:'Ring',n:'Silver Ring',d:'12% more damage.',f:s=>s.dmg+=.12},{id:'garnet',k:'Ring',n:'Garnet Ring',d:'30 more health.',f:s=>s.max+=30},{id:'signet',k:'Ring',n:"The Count's Signet",d:'8% more chance of double damage.',f:s=>s.crit+=.08},
 {id:'feather',k:'Trinket',n:'Crow Feather',d:'You walk 10% faster.',f:s=>s.speed*=1.1},{id:'watch',k:'Trinket',n:'Broken Watch',d:'Everything fires 8% faster.',f:s=>s.cd*=.92},{id:'candle',k:'Trinket',n:'Black Candle',d:'12% more reach.',f:s=>s.area+=.12},{id:'foot',k:'Trinket',n:"Rabbit's Foot",d:'20% more luck.',f:s=>s.luck+=.2},{id:'honey',k:'Trinket',n:'Jar of Honey',d:'You heal 0.6 health every second.',f:s=>s.regen+=.6},
 {id:'a-sparks',k:'Amulet',g:'sparks',n:'Twin Flame',d:'Sparks jump on to a second enemy.'},{id:'a-knives',k:'Amulet',g:'knives',n:'The Butler',d:'Knives are also thrown behind you.'},{id:'a-spade',k:'Amulet',g:'spade',n:'Full Moon',d:'The spade swings all the way around.'},{id:'a-stakes',k:'Amulet',g:'stakes',n:'Hawthorn',d:'Stakes pass through two more enemies.'},{id:'a-pumpkin',k:'Amulet',g:'pumpkin',n:'Seeds',d:'Every pumpkin leaves three small ones.'},
 {id:'a-salt',k:'Amulet',g:'salt',n:'Red Salt',d:'Every enemy that falls in the circle heals you.'},{id:'a-water',k:'Amulet',g:'water',n:'Deep Well',d:'Pools are half again as big.'},{id:'a-crows',k:'Amulet',g:'crows',n:'Murder of Crows',d:'Two more crows, and they fly faster.'},{id:'a-bell',k:'Amulet',g:'bell',n:'Funeral Bell',d:'The bell also stuns.'},{id:'a-bolt',k:'Amulet',g:'bolt',n:'Storm Glass',d:'Lightning leaps to two enemies close by.'}];
/** permanent upgrades, bought with candle stubs in the potting shed */
export const SHED={coat:{n:'Mended Coat',d:'8 more health to start with.',max:8,c:6},edge:{n:'Sharp Tools',d:'5% more damage.',max:8,c:8},soles:{n:'New Soles',d:'3% faster.',max:5,c:8},wick:{n:'Trimmed Wick',d:'4% more reach.',max:5,c:8},stone:{n:'Magnet on a String',d:'Pick things up from 15% further.',max:4,c:5},clover:{n:'Four-leaf Clover',d:'8% more luck: better cards, more silver.',max:5,c:10},purse:{n:'Old Purse',d:'Start with 10 silver.',max:4,c:7},dice:{n:'Bone Dice',d:'One more reroll every night.',max:3,c:14},head:{n:'Head Start',d:'Begin with one extra card.',max:3,c:30},second:{n:'Second Candle',d:'Get up once when you fall.',max:1,c:60}};
export const shedCost=(id,l)=>SHED[id].c*(l+1);
/** enemies: hp, speed, damage, size, experience; move = how they come at you */
export const FOES={
 bat:{hp:16,sp:2.35,dmg:5,r:.3,xp:2,move:'wave',fly:1},hand:{hp:28,sp:2.15,dmg:6,r:.3,xp:3,move:'skitter'},straw:{hp:95,sp:1.2,dmg:11,r:.42,xp:8,move:'walk'},
 wolf:{hp:34,sp:2.85,dmg:7,r:.38,xp:4,move:'burst'},were:{hp:132,sp:1.8,dmg:11.5,r:.46,xp:12,move:'walk'},
 dead:{hp:54,sp:1.25,dmg:9,r:.4,xp:6,move:'walk'},ghost:{hp:46,sp:1.8,dmg:8,r:.4,xp:4,move:'wave',fly:1},sailor:{hp:125,sp:1.45,dmg:12,r:.42,xp:10,move:'walk'},
 vamp:{hp:112,sp:2,dmg:10.5,r:.4,xp:10,move:'lunge'},bride:{hp:135,sp:1.5,dmg:11,r:.42,xp:12,move:'shoot'}};
export const AREAS=[
 {id:'garden',name:'The Garden',text:'Bats above you, hands below you.',guard:'straw',size:32,hp:1,dmg:1,mix:[[0,{bat:1}],[40,{bat:3,hand:2}],[130,{bat:2,hand:3,straw:.4}],[230,{bat:3,hand:3,straw:1}],[330,{bat:4,hand:3,straw:2.4}]],
  bosses:[{t:100,f:'bat',n:'Mother Bat',hp:420,do:['summon','charge']},{t:200,f:'hand',n:'The Left Hand',hp:800,do:['charge','slam']},{t:300,f:'hand',n:'The Right Hand',hp:1200,do:['slam','charge']},{t:420,f:'straw',n:'The Scarecrow',hp:2700,do:['rain','summon','slam','volley'],last:1}]},
 {id:'woods',name:'The Woods',text:'They hunt in packs here.',guard:'were',size:36,hp:1.25,dmg:1.08,mix:[[0,{bat:1}],[35,{wolf:1,bat:3}],[100,{wolf:3,bat:3}],[190,{wolf:4,bat:2,were:.35}],[290,{wolf:4,were:1,bat:2}],[390,{wolf:4,were:2.2}]],
  bosses:[{t:110,f:'wolf',n:'The Grey One',hp:620,do:['charge','summon']},{t:220,f:'were',n:'The Howler',hp:1150,do:['summon','slam']},{t:330,f:'wolf',n:'The White Wolf',hp:1750,do:['charge','charge','volley']},{t:450,f:'were',who:1,n:'Uncle Fang',hp:3900,do:['charge','slam','summon','charge'],last:1}]},
 {id:'graves',name:'The Graveyard',text:'Nobody stays down for long.',guard:'sailor',size:34,hp:1.6,dmg:1.22,mix:[[0,{hand:1,bat:1}],[45,{hand:3,ghost:.6,dead:.5}],[120,{dead:2,ghost:2,hand:3}],[220,{dead:4,ghost:2,hand:1}],[310,{dead:4,ghost:2,sailor:1}],[410,{dead:4,ghost:3,sailor:2.2}]],
  bosses:[{t:115,f:'dead',n:'The Gravedigger',hp:850,do:['slam','summon']},{t:230,f:'ghost',n:'The Weeping Child',hp:1500,do:['volley','rain']},{t:345,f:'sailor',who:3,n:'Captain Grimsby',hp:2400,do:['volley','charge','slam']},{t:465,f:'dead',who:4,n:'The Unwrapped',hp:5600,do:['rain','slam','summon','volley'],last:1}]},
 {id:'crypt',name:'The Crypt',text:'It is dark, and they can fly.',guard:'vamp',size:26,hp:1.85,dmg:1.28,dark:1,mix:[[0,{bat:1}],[45,{bat:4,dead:1}],[120,{bat:4,vamp:.7,dead:1.5}],[210,{bat:3,vamp:1.5,ghost:1.5}],[310,{vamp:3,ghost:2,bride:.7,bat:2}],[420,{vamp:4,bride:1.6,bat:4}]],
  bosses:[{t:120,f:'bat',n:'The Swarm Queen',hp:1100,do:['summon','volley','charge']},{t:240,f:'vamp',n:'The Cellar Master',hp:2000,do:['charge','rain']},{t:360,f:'bride',n:'The First Wife',hp:3200,do:['volley','summon']},{t:480,f:'bride',who:2,n:'Lady Mourne',hp:8200,do:['volley','rain','summon','charge'],last:1}]},
 {id:'terrace',name:'The Terrace',text:'The whole family is waiting for you.',guard:'were',size:32,hp:2.35,dmg:1.42,mix:[[0,{bat:2,hand:1}],[45,{bat:2,wolf:2}],[120,{wolf:3,vamp:.8,bat:2}],[210,{wolf:2,vamp:1.6,ghost:1.5,were:.4}],[310,{vamp:3,were:1.3,bride:.8,sailor:.8,wolf:2}],[430,{vamp:4,were:2.4,bride:1.5,ghost:2}]],
  bosses:[{t:120,f:'sailor',who:3,n:"Grimsby's Ghost",hp:1500,do:['volley','slam']},{t:240,f:'were',who:1,n:'Uncle Fang Returns',hp:2700,do:['charge','charge','slam']},{t:360,f:'bride',who:2,n:'Lady Mourne Returns',hp:4300,do:['volley','rain','charge']},{t:500,f:'vamp',who:0,n:'Count Vesper',hp:15000,do:['charge','rain','volley','summon','slam'],last:1}]}];
/** where things stand: [kind, x, z, turn, size]; R0 = radius: nobody walks through it. Long or square things have a BOX instead (half width, half depth) */
const R0={grave:.42,tree:.24,hedge:0,fountain:1.76,statue:.6,urn:.42,pillar:.6,tomb:.95,log:.5,stump:.46,bench:.5,lantern:.2,crypt:2,bush:.68,scare:.2},BOX={grave:[.36,.15],statue:[.47,.47],pillar:[.47,.47],tomb:[1.05,.51],log:[1,.27],bench:[.75,.21],crypt:[1.75,1.65]};
const LAYOUT={
 garden(put,r,S){put('fountain',0,-7,0,1);for(const[x,z]of[[-5,-7],[5,-7]])put('bench',x,z,x<0?1.57:-1.57,1);for(const k of[-1,1])for(const j of[-1,1]){for(let i=0;i<5;i++)put('bush',k*(9+i*1.15),j*9.5-3,0,.8+r()*.35);for(let i=0;i<4;i++)put('bush',k*9,j*(10.6+i*1.15)-3,0,.8+r()*.35);put('statue',k*16,j*16,-k*.8,1);put('urn',k*4,j*13,0,1)}},
 woods(put,r){for(let i=0;i<16;i++)put('stump');for(let i=0;i<14;i++)put('log')},
 graves(put,r){for(let a=-3;a<=3;a++)for(let b=-3;b<=3;b++)if((a||b)&&r()<.86)put('grave',a*7+(r()-.5)*2.2,b*6.4+(r()-.5)*1.6,(r()-.5)*.5,.95+r()*.3);for(const[x,z]of[[-15,-14],[15,-12],[-14,15],[16,14]])put('crypt',x,z,0,1)},
 crypt(put){for(let a=-2;a<=2;a++)for(let b=-2;b<=2;b++)if(a||b)put('pillar',a*9,b*9,0,1);for(const k of[-1,1])for(let i=-1;i<=1;i++)put('tomb',k*13.5,i*9+4.5,1.57,1)},
 terrace(put){put('fountain',0,4,0,1.15);for(const k of[-1,1]){for(let i=-2;i<=2;i++)put('urn',k*11,i*7,0,1);for(let i=-1;i<=1;i++)put('statue',k*19,i*10,-k*1.57,1.1)}}};
const FILL={garden:{tree:12,bush:20,lantern:8},woods:{tree:78,bush:16,lantern:5},graves:{grave:34,tree:16,lantern:7},crypt:{urn:10,lantern:12},terrace:{lantern:12,bush:14,tree:6}};
export function makeMap(a,seed){let s=seed>>>0||1;const r=()=>{s=Math.imul(s^s>>>15,s|1);s^=s+Math.imul(s^s>>>7,s|61);return((s^s>>>14)>>>0)/4294967296},P=[],S=a.size-1.5;
 const ok=(x,z,q)=>hyp(x,z)>3.2+q&&P.every(p=>hyp(p.x-x,p.z-z)>p.r+q+1.15),put=(k,x,z,ry,sc=.8+r()*.5)=>{const q=(R0[k]||0)*sc;if(x===undefined){for(let i=0;;i++){x=(r()*2-1)*S;z=(r()*2-1)*S;if(ok(x,z,q))break;if(i>60)return}ry=r()*TAU}P.push({k,x,z,ry:ry||0,s:sc,r:q,v:r(),b:BOX[k]?.map(v=>v*sc)})};
 LAYOUT[a.id]?.(put,r,S);for(const[k,n]of Object.entries(FILL[a.id]||{}))for(let i=0;i<n;i++)put(k);return{props:P,rnd:r}}
export const need=l=>Math.round(9+8*l+1.4*l*l);
const CELL=1.6,GN=64,GH=GN*CELL/2,MAX=240;
export class Run{
 constructor(ai,{up={},r=Math.random,seed}={}){const a=AREAS[ai];Object.assign(this,{ai,a,r,up,t:0,kills:0,lvl:1,xp:0,need:need(1),hp:0,silver:(up.purse||0)*10,x:0,z:0,fx:0,fz:1,mx:0,mz:0,foes:[],shots:[],bad:[],pools:[],souls:[],warn:[],ev:[],gear:[],ups:{},relics:[],things:[],wait:0,cards:null,find:null,state:'run',bossI:0,bosses:0,safe:0,dash:0,dashT:0,view:{w:5.5,h:8},rerolls:1+(up.dice||0),second:up.second||0,opened:0,endless:false,spawnT:0,eliteT:42,hurtBy:'',dealt:{}});
  this.map=makeMap(a,seed??(r()*2**31|0));this.head=new Int32Array(GN*GN);this.next=new Int32Array(MAX+80);this.sg=new Map();for(const p of this.map.props)if(p.r>0)for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++){const k=(floor(p.x/4)+i)+','+(floor(p.z/4)+j);this.sg.has(k)||this.sg.set(k,[]);this.sg.get(k).push(p)}
  this.calc();this.hp=this.S.max;this.learn('sparks',1);for(let i=0;i<3;i++)this.place('chest');this.place('locker');for(let i=0;i<2;i++)this.place('lair');if(up.head){this.wait=up.head;this.deal();this.ev.push({k:'level'})}}
 calc(){const u=this.up,s={dmg:1+.05*(u.edge||0),cd:1,area:1+.04*(u.wick||0),speed:3.3*(1+.03*(u.soles||0)),crit:.05,luck:.08*(u.clover||0),pick:1.75*(1+.15*(u.stone||0)),regen:.12,xp:1,max:100+8*(u.coat||0)};for(const[k,p]of Object.entries(this.ups))UPS[k].f(s,p);for(const q of this.relics)q.f?.(s);s.speed=Math.min(s.speed,5.6);const d=this.S?s.max-this.S.max:0;this.S=s;if(d>0)this.hp+=d}
 has(id){return this.relics.some(q=>q.id===id)}
 /* ---------- level up: weapons, spells and upgrades ---------- */
 learn(id,p){const g=this.gear.find(g=>g.id===id);if(g)g.p=Math.min(10,g.p+p);else this.gear.push({id,p,cd:.3,a:0})}
 rare(){const l=this.S.luck,w=[62,25*(1+l*.6),10*(1+l*1.5),3*(1+l*2.4)],q=this.r()*(w[0]+w[1]+w[2]+w[3]);return q<w[3]?3:q<w[3]+w[2]?2:q<w[3]+w[2]+w[1]?1:0}
 deal(){const n=3,out=[],pool=[];for(const id in GEAR){const g=this.gear.find(g=>g.id===id);if(g?g.p<10:this.gear.length<5)pool.push({id,k:'gear',w:g?1.5:this.gear.length<3?1.5:.9})}for(const id in UPS)if(this.ups[id]?this.ups[id]<7:Object.keys(this.ups).length<6)pool.push({id,k:'up',w:this.ups[id]?.9:.75});
  while(out.length<n&&pool.length){let q=this.r()*pool.reduce((s,c)=>s+c.w,0),i=0;while((q-=pool[i].w)>0&&i<pool.length-1)i++;const c=pool.splice(i,1)[0];c.rar=this.rare();out.push(c)}this.cards=out;return out}
 gain(v){this.xp+=v*this.S.xp;while(this.xp>=this.need){this.xp-=this.need;this.lvl++;this.need=need(this.lvl);this.wait++}if(this.wait&&!this.cards){this.deal();this.ev.push({k:'level'})}}
 done(){this.cards=null;if(--this.wait>0){this.deal();this.ev.push({k:'level'})}else this.safe=Math.max(this.safe,.6)}
 choose(i){const c=this.cards[i],p=RARITY[c.rar].p;if(c.k==='gear')this.learn(c.id,p);else{this.ups[c.id]=(this.ups[c.id]||0)+p;this.calc();if(c.id==='coat')this.ev.push({k:'heal'})}this.done()}
 reroll(){if(this.rerolls<1)return false;this.rerolls--;this.deal();return true}
 skip(){this.silver+=12;this.done()}
 /* ---------- chests, lockers and sleeping guardians ---------- */
 place(k){for(let i=0;i<80;i++){const s=this.a.size-3,x=(this.r()*2-1)*s,z=(this.r()*2-1)*s,q=k==='lair'?2.2:1.2;if(hyp(x-this.x,z-this.z)<(k==='lair'?13:9)||this.map.props.some(p=>hyp(p.x-x,p.z-z)<p.r+q)||this.things.some(p=>hyp(p.x-x,p.z-z)<6))continue;const o={k,x,z,on:true,t:0};this.things.push(o);this.ev.push({k:'place',o});return o}}
 get price(){return 20+15*this.opened+2*this.opened*this.opened}
 loot(n){const own=new Set(this.gear.map(g=>g.id)),am=RELICS.filter(q=>q.g&&own.has(q.g)&&!this.has(q.id)),ot=RELICS.filter(q=>!q.g),out=[];while(out.length<n){const l=am.length&&this.r()<.3+this.S.luck*.2?am:ot,q=l[this.r()*l.length|0];if(!out.includes(q))out.push(q);if(l===am)am.splice(am.indexOf(q),1)}return out}
 take(i){this.relics.push(this.find[i]);this.find=null;this.calc();this.safe=Math.max(this.safe,.6)}
 things_(dt){for(const o of this.things){if(!o.on){o.t+=dt;continue}const d=hyp(o.x-this.x,o.z-this.z);
   if(o.k==='chest'&&d<1.15){if(this.silver>=this.price){this.silver-=this.price;this.opened++;o.on=false;this.ev.push({k:'open',o});this.find=this.loot(2);this.place('chest');return}else if(!(o.say>this.t)){o.say=this.t+2.5;this.ev.push({k:'poor',o,n:this.price})}}
   else if(o.k==='locker'&&d<1.1){const c=12+4*floor(this.t/90);if(this.silver>=c){this.silver-=c;o.on=false;this.hp=Math.min(this.S.max,this.hp+this.S.max*.4);for(const s of this.souls)s.go=1;this.ev.push({k:'open',o},{k:'heal'});this.lockT=35}else if(!(o.say>this.t)){o.say=this.t+2.5;this.ev.push({k:'poor',o,n:c})}}
   else if(o.k==='lair'&&d<3.1){o.on=false;const id=this.a.guard,f=this.add(id,o.x,o.z,{big:1.75,hp:300/FOES[id].hp,relic:1,n:'A guardian'});f.elite=1;this.ev.push({k:'wake',o,f})}}
  if(this.lockT>0&&(this.lockT-=dt)<=0)this.place('locker');if(this.things.length>14)this.things=this.things.filter(o=>o.on||o.t<20)}
 /* ---------- enemies ---------- */
 get grow(){const m=this.t/60;return(1+(this.a.hp-1)*clamp((m-.3)/4,0,1))*(1.1+.27*m+.034*m*m)*(this.endless?1+Math.max(0,this.t-this.a.bosses.at(-1).t)/90:1)}
 mixAt(){let m=this.a.mix[0][1];for(const[t,q]of this.a.mix)if(this.t>=t)m=q;return m}
 add(id,x,z,o={}){const b=FOES[id],f={id,x,z,r:b.r*(o.big?1+(o.big-1)*.75:1),big:o.big||1,hp:b.hp*this.grow*(o.hp||1),sp:b.sp*(o.sp||1)*(.92+this.r()*.16),dmg:b.dmg*this.a.dmg*(o.big?1.5:1),xp:b.xp*(o.big?12:1),kx:0,kz:0,flash:0,slow:0,stun:0,ph:this.r()*9,cd:1+this.r()*3,a:0,born:this.t,...(o.relic?{relic:1}:{}),...(o.n?{n:o.n}:{})};f.max=f.hp;this.foes.push(f);return f}
 edge(){const v=this.view,w=v.w+1.3,t=(v.t||v.h)+1.3,b=(v.b||v.h)+1.3,q=this.r()*(w*2+t+b);let x,z;if(q<w*2){x=(this.r()*2-1)*w;z=this.r()<.5?-t:b}else{x=(this.r()<.5?-1:1)*w;z=this.r()*(t+b)-t}const s=this.a.size+3;return[clamp(this.x+x,-s,s),clamp(this.z+z,-s,s)]}
 get crowd(){const m=this.t/60;return Math.min(170,10+13*m+1.2*m*m)*(this.foes.some(f=>f.boss)?.62:1)}
 spawn(dt){this.spawnT-=dt;const lack=this.crowd-this.foes.length;if(this.spawnT<=0&&lack>0){this.spawnT=.3;const m=this.mixAt(),ks=Object.keys(m),sum=ks.reduce((s,k)=>s+m[k],0);let n=Math.min(lack,1+lack*.045+this.t/170);for(;n>0;n--){let q=this.r()*sum,k=ks[0];for(const j of ks)if((q-=m[j])<=0){k=j;break}this.add(k,...this.edge())}}
  if((this.eliteT-=dt)<=0){this.eliteT=38+this.r()*10;const m=this.mixAt(),ks=Object.keys(m);const f=this.add(ks[this.r()*ks.length|0],...this.edge(),{big:1.55,hp:7.5});f.elite=1}
  const b=this.a.bosses[this.bossI]||(this.endless&&this.t>this.nextB?{...this.a.bosses[(this.r()*this.a.bosses.length)|0],last:0}:null);if(b&&(this.endless||this.t>=b.t)){this.bossI++;this.nextB=this.t+100;const k=(this.endless?this.t/this.a.bosses.at(-1).t:1);const f=this.add(b.f,...this.edge(),{n:b.n});Object.assign(f,{boss:1,last:b.last,who:b.who,hp:b.hp*k,max:b.hp*k,big:b.last?2.15:2,r:b.last?.85:.72,sp:b.last?1.75:1.65,dmg:FOES[b.f].dmg*this.a.dmg*1.5,xp:b.last?0:24+8*this.ai,do:b.do,cd:2.2,at:0});this.ev.push({k:'boss',f})}}
 grid(){this.head.fill(-1);const F=this.foes;for(let i=0;i<F.length;i++){const f=F[i],c=this.cell(f.x,f.z);this.next[i]=this.head[c];this.head[c]=i}}
 cell(x,z){return clamp((x+GH)/CELL|0,0,GN-1)+GN*clamp((z+GH)/CELL|0,0,GN-1)}
 /** calls fn for every living enemy within r */
 near(x,z,r,fn){const a=clamp((x-r-1+GH)/CELL|0,0,GN-1),b=clamp((x+r+1+GH)/CELL|0,0,GN-1),c=clamp((z-r-1+GH)/CELL|0,0,GN-1),d=clamp((z+r+1+GH)/CELL|0,0,GN-1);for(let j=c;j<=d;j++)for(let i=a;i<=b;i++)for(let k=this.head[i+GN*j];k>=0;k=this.next[k]){const f=this.foes[k];if(!f||f.gone)continue;const dx=f.x-x,dz=f.z-z,q=r+f.r;if(dx*dx+dz*dz<q*q&&fn(f,dx,dz)===false)return}}
 closest(n,r=11){const l=[];for(const f of this.foes)if(!f.gone){const d=hyp(f.x-this.x,f.z-this.z);if(d<r)l.push([d,f])}l.sort((a,b)=>a[0]-b[0]);return l.slice(0,n).map(q=>q[1])}
 /** keeps o (radius R) out of everything that stands in the garden */
 block(o,R){const l=this.sg.get(floor(o.x/4)+','+floor(o.z/4));if(l)for(const p of l){const dx=o.x-p.x,dz=o.z-p.z;if(!p.b){const q=p.r+R,d=hyp(dx,dz);if(d<q&&d>1e-4){o.x=p.x+dx/d*q;o.z=p.z+dz/d*q}continue}
  const c=Math.cos(p.ry),s=Math.sin(p.ry),[w,h]=p.b;let x=dx*c-dz*s,z=dx*s+dz*c;if(Math.abs(x)>=w+R||Math.abs(z)>=h+R)continue;const ex=x-clamp(x,-w,w),ez=z-clamp(z,-h,h),d=hyp(ex,ez);if(d>=R)continue;if(d>1e-4){x+=ex/d*(R-d);z+=ez/d*(R-d)}else if(w-Math.abs(x)<h-Math.abs(z))x=(x<0?-1:1)*(w+R);else z=(z<0?-1:1)*(h+R);o.x=p.x+x*c+z*s;o.z=p.z-x*s+z*c}}
 move(dt){let l=hyp(this.mx,this.mz);if(l>.05){const k=Math.min(1,l)/l;const v=this.S.speed*(this.dashT>0?3.6:1)*(this.mired>0?.6:1);this.fx=this.mx/l;this.fz=this.mz/l;this.x+=this.mx*k*v*dt;this.z+=this.mz*k*v*dt}else if(this.dashT>0){this.x+=this.fx*this.S.speed*3.6*dt;this.z+=this.fz*this.S.speed*3.6*dt}this.walking=l>.05;this.dashT-=dt;this.dash-=dt;const s=this.a.size;this.block(this,.28);this.block(this,.28);for(const o of this.things)if(o.k!=='lair'&&(o.on||o.t<3.2)){const dx=this.x-o.x,dz=this.z-o.z,q=o.k==='chest'?.74:.66,d=hyp(dx,dz);if(d<q&&d>1e-4){this.x=o.x+dx/d*q;this.z=o.z+dz/d*q}}this.x=clamp(this.x,-s,s);this.z=clamp(this.z,-s,s);this.safe-=dt;this.hp=Math.min(this.S.max,this.hp+this.S.regen*dt)}
 roll(){if(this.dash>0||this.state!=='run')return false;this.dash=5;this.dashT=.24;this.safe=Math.max(this.safe,.36);this.ev.push({k:'dash'});return true}
 hurt(d,by){if(this.safe>0||this.state!=='run')return;this.hp-=d;this.safe=.42;this.hurtBy=by;this.ev.push({k:'hurt',d});if(this.hp<=0){if(this.second>0){this.second--;this.hp=this.S.max*.45;this.safe=2.6;this.near(this.x,this.z,5,(f,dx,dz)=>{const l=hyp(dx,dz)||1;f.kx+=dx/l*11;f.kz+=dz/l*11});this.ev.push({k:'second'})}else{this.hp=0;this.state='lost';this.ev.push({k:'lost'})}}}
 hit(f,d,src,kx=0,kz=0){if(f.gone)return;const c=this.r()<this.S.crit;d*=this.S.dmg*(c?2:1)*(.9+this.r()*.2);if(f.boss&&src==='stakes')d*=1.5;f.hp-=d;f.flash=1;const w=f.boss?.08:f.elite?.3:1;f.kx+=kx*w;f.kz+=kz*w;this.dealt[src]=(this.dealt[src]||0)+d;this.ev.push({k:'hit',x:f.x,z:f.z,d:Math.round(d),c,big:f.big,src});if(f.hp<=0)this.die(f,src)}
 die(f,src){f.gone=1;this.kills++;const m=this.t/60,luck=this.S.luck;if(f.xp)this.drop('soul',f.x,f.z,f.xp);if(this.r()<.3+luck*.12||f.elite||f.boss)this.drop('coin',f.x+.3,f.z+.2,f.boss?38:f.elite?12:1+(this.r()*m*.35|0));if(this.r()<.006)this.drop('bread',f.x,f.z,1);if(this.r()<.0016)this.drop('magnet',f.x,f.z,1);if(src==='salt'&&this.has('a-salt'))this.hp=Math.min(this.S.max,this.hp+.8);this.ev.push({k:'die',f});
  if(f.relic)this.drop('relic',f.x,f.z,1);if(f.boss){this.bosses++;this.warn=this.warn.filter(w=>w.f!==f);this.ev.push({k:'down',f});if(f.last){this.state='won';this.ev.push({k:'won'})}else this.drop('bread',f.x-.5,f.z,1)}}
 drop(k,x,z,v){if(k==='soul'&&this.souls.length>170){let b=null,bd=1e9;for(const s of this.souls)if(s.k==='soul'&&!s.go){const d=hyp(s.x-x,s.z-z);if(d<bd){bd=d;b=s}}if(b){b.v+=v;return}}const o={k,x,z,v,s:0,go:0,ph:this.r()*6};this.block(o,.3);this.souls.push(o)}
 crawl(dt){const F=this.foes,px=this.x,pz=this.z;for(let i=0;i<F.length;i++){const f=F[i],b=FOES[f.id];f.flash=Math.max(0,f.flash-dt*7);f.ph+=dt;f.slow=Math.max(0,f.slow-dt);let dx=px-f.x,dz=pz-f.z,d=hyp(dx,dz)||1,ux=dx/d,uz=dz/d,v=f.sp*(f.slow>0?.68:1);if(f.stun>0){f.stun-=dt;v=0}
   if(f.boss)v=this.mind(f,dt,d,ux,uz,v);
   else{switch(b.move){case'wave':{const w=Math.sin(f.ph*3.1)*.75,x=ux-uz*w;uz=uz+ux*w;ux=x;break}case'skitter':v*=Math.sin(f.ph*4)>-.35?1.35:.1;break;case'burst':v*=(f.ph%2.6)<1.5?1.22:.45;break;
     case'lunge':f.cd-=dt;if(f.cd<0){f.cd=3.4+this.r()*2;if(d<6&&v){f.kx+=ux*7.5;f.kz+=uz*7.5;f.a=1}}f.a=Math.max(0,f.a-dt*2);break;
     case'shoot':f.cd-=dt;if(d<5.2)v*=.12;if(f.cd<0&&d<8&&v>0){f.cd=4.6+this.r()*2;f.a=1;this.bad.push({x:f.x,z:f.z,vx:ux*2.9,vz:uz*2.9,life:3.6,d:f.dmg*.75})}f.a=Math.max(0,f.a-dt*2)}
    if(d>this.view.h+9&&d>this.view.w+9&&!f.elite){[f.x,f.z]=this.edge();continue}}
   if(d<.5+f.r&&!f.boss)v*=.25;f.x+=(ux*v+f.kx)*dt;f.z+=(uz*v+f.kz)*dt;const q=Math.exp(-dt*5.5);f.kx*=q;f.kz*=q;f.dir=Math.atan2(ux,uz);
   // keep apart from the others
   if(!f.boss){const c=this.cell(f.x,f.z);for(let k=this.head[c],n=0;k>=0&&n<7;k=this.next[k],n++){const g=F[k];if(g===f||!g||g.gone)continue;const ex=f.x-g.x,ez=f.z-g.z,m=(f.r+g.r)*.92,e=ex*ex+ez*ez;if(e<m*m&&e>1e-6){const l=Math.sqrt(e),s=(m-l)*.42*(g.boss?1.6:1);f.x+=ex/l*s;f.z+=ez/l*s}}if(!b.fly)this.block(f,f.r)}
   dx=px-f.x;dz=pz-f.z;if(dx*dx+dz*dz<(f.r+.26)**2&&!(f.stun>0))this.hurt(f.dmg*(1+this.t/900),f.n||f.id)}
  if(F.some(f=>f.gone))this.foes=F.filter(f=>!f.gone)}
 /** how a boss thinks: walk, warn, strike; below 30% health it gets angry */
 mind(f,dt,d,ux,uz,v){const mad=f.hp<f.max*.3;f.mad=mad;if(mad)v*=1.25;if(f.rush>0){f.rush-=dt;f.x+=f.rx*dt;f.z+=f.rz*dt;const s=this.a.size;f.x=clamp(f.x,-s,s);f.z=clamp(f.z,-s,s);return 0}if(f.cast>0){f.cast-=dt;return 0}
  if((f.cd-=dt)>0)return d<1?0:v;const k=f.do[f.at++%f.do.length],D=f.dmg,W=(o)=>this.warn.push({t:0,d:D*1.35,f,...o});f.cd=(f.last?2.5:3.1)*(mad?.62:1)+this.r()*.6;this.ev.push({k:'cast',f,a:k});
  if(k==='charge'){const L=Math.min(12,d+4.5),T=mad?.62:.85;f.cast=T;W({k:'line',x:f.x,z:f.z,x2:f.x+ux*L,z2:f.z+uz*L,r:f.r+.25,dur:T,then:()=>{f.rush=L/14;f.rx=ux*14;f.rz=uz*14}})}
  else if(k==='slam'){f.cast=.95;W({k:'ring',x:f.x,z:f.z,r:3.1+(f.last?.6:0),dur:.95});if(f.last)W({k:'ring',x:this.x,z:this.z,r:1.7,dur:1.25})}
  else if(k==='rain'){f.cast=.5;const n=(f.last?6:4)+(mad?3:0);for(let i=0;i<n;i++){const a=this.r()*TAU,q=i?1+this.r()*4.6:0;W({k:'ring',x:this.x+this.mx*1.6+Math.cos(a)*q,z:this.z+this.mz*1.6+Math.sin(a)*q,r:1.35,dur:.95+i*.14,sky:1})}}
  else if(k==='volley'){f.cast=.55;const n=(f.last?14:10)+(mad?5:0),o=this.r();for(let i=0;i<n;i++){const a=(i+o)/n*TAU;this.bad.push({x:f.x,z:f.z,vx:Math.cos(a)*3.5,vz:Math.sin(a)*3.5,life:4,d:D*.6,wait:.5})}}
  else if(k==='summon'){f.cast=.8;const m=Object.keys(this.mixAt()).sort((a,b)=>FOES[a].hp-FOES[b].hp)[0],n=(f.last?9:6)+(mad?3:0);for(let i=0;i<n&&this.foes.length<MAX;i++){const a=i/n*TAU;this.add(m,f.x+Math.cos(a)*1.7,f.z+Math.sin(a)*1.7)}}
  return 0}
 threats(dt){for(const w of this.warn){w.t+=dt;if(w.t>=w.dur&&!w.hot){w.hot=1;let in_;if(w.k==='line'){const dx=w.x2-w.x,dz=w.z2-w.z,L=dx*dx+dz*dz,q=clamp(((this.x-w.x)*dx+(this.z-w.z)*dz)/L,0,1);in_=hyp(this.x-w.x-dx*q,this.z-w.z-dz*q)<w.r+.2;w.then?.()}else in_=hyp(this.x-w.x,this.z-w.z)<w.r+.12;if(in_)this.hurt(w.d,w.f.n);this.ev.push({k:'strike',w})}}this.warn=this.warn.filter(w=>w.t<w.dur+.35);
  for(const b of this.bad){if(b.wait>0){b.wait-=dt;continue}b.x+=b.vx*dt;b.z+=b.vz*dt;b.life-=dt;if(hyp(b.x-this.x,b.z-this.z)<.42&&this.safe<=0){this.hurt(b.d,'a curse');b.life=0}}this.bad=this.bad.filter(b=>b.life>0)}
 /* ---------- your weapons fire by themselves ---------- */
 shoot(k,x,z,a,v,d,o={}){this.shots.push({k,x,z,vx:Math.cos(a)*v,vz:Math.sin(a)*v,a,d,life:1.3,r:.24,pierce:0,seen:null,...o})}
 fire(dt){const S=this.S,A=S.area;for(const g of this.gear){const s=GEAR[g.id].s(g.p);g.cd-=dt;
   if(g.id==='crows'){const n=s.n+(this.has('a-crows')?2:0),R=s.r*A;g.a+=dt*(this.has('a-crows')?3.5:2.7);g.n=n;g.r=R;for(let i=0;i<n;i++){const a=g.a+i/n*TAU,x=this.x+Math.cos(a)*R,z=this.z+Math.sin(a)*R;this.near(x,z,.42,f=>{if(!(f.cw>this.t)){f.cw=this.t+.42;this.hit(f,s.dmg,'crows',Math.cos(a)*2,Math.sin(a)*2)}})}continue}
   if(g.id==='salt'){g.r=s.r*A;if(g.cd<=0){g.cd=.42*Math.max(.6,S.cd);this.near(this.x,this.z,g.r,f=>{f.slow=.6;this.hit(f,s.dmg,'salt')})}continue}
   if(g.cd>0)continue;const cd=Math.max(.16,s.cd*S.cd);
   if(g.id==='sparks'){const t=this.closest(s.n);if(!t.length){g.cd=.12;continue}for(let i=0;i<s.n;i++){const f=t[i%t.length],a=Math.atan2(f.z-this.z,f.x-this.x)+(i-(s.n-1)/2)*.16;this.shoot('spark',this.x,this.z,a,8.5,s.dmg,{to:f,life:1.7,hop:this.has('a-sparks')?1:0})}this.ev.push({k:'fire',g:g.id})}
   else if(g.id==='knives'){const t=this.closest(1,9)[0];if(!t){g.cd=.12;continue}const a=Math.atan2(t.z-this.z,t.x-this.x);for(const b of this.has('a-knives')?[a,a+Math.PI]:[a])for(let i=0;i<s.n;i++){const o=(i-(s.n-1)/2)*.17;this.shoot('knife',this.x+Math.cos(b+1.57)*o*1.4,this.z+Math.sin(b+1.57)*o*1.4,b+o*.32,13,s.dmg,{pierce:s.pierce-1,life:.85})}this.ev.push({k:'fire',g:g.id})}
   else if(g.id==='stakes'){const t=this.closest(1,7)[0];if(!t){g.cd=.12;continue}const a=Math.atan2(t.z-this.z,t.x-this.x);for(let i=0;i<s.n;i++)this.shoot('stake',this.x,this.z,a+(i-(s.n-1)/2)*.19,11,s.dmg,{life:.56,push:3,pierce:s.pierce-1+(this.has('a-stakes')?2:0)});this.ev.push({k:'fire',g:g.id})}
   else if(g.id==='spade'){const t=this.closest(1,s.r*A+1)[0];if(!t){g.cd=.12;continue}const a=Math.atan2(t.z-this.z,t.x-this.x),R=s.r*A,all=this.has('a-spade');this.near(this.x,this.z,R,(f,dx,dz)=>{const l=hyp(dx,dz)||1;if(all||(dx*Math.cos(a)+dz*Math.sin(a))/l>.1)this.hit(f,s.dmg,'spade',dx/l*6,dz/l*6)});this.ev.push({k:'swing',a,r:R,all})}
   else if(g.id==='pumpkin'){for(let i=0;i<s.n;i++){const a=this.r()*TAU,q=i?1.5:0;this.pools.push({k:'bomb',x:this.x-this.fx*.5+Math.cos(a)*q,z:this.z-this.fz*.5+Math.sin(a)*q,r:s.r*A,d:s.dmg,t:0,dur:.95+i*.12})}this.ev.push({k:'fire',g:g.id})}
   else if(g.id==='water'){const l=this.foes.filter(f=>hyp(f.x-this.x,f.z-this.z)<7.5);if(!l.length){g.cd=.2;continue}for(let i=0;i<s.n;i++){const f=l[this.r()*l.length|0];this.pools.push({k:'pool',x:f.x,z:f.z,x0:this.x,z0:this.z,fly:.45,r:s.r*A*(this.has('a-water')?1.5:1),d:s.dmg,t:0,dur:s.dur,tick:0})}this.ev.push({k:'fire',g:g.id})}
   else if(g.id==='bell'){const R=s.r*A;let any=0;this.near(this.x,this.z,R,()=>{any=1;return false});if(!any){g.cd=.2;continue}this.near(this.x,this.z,R,(f,dx,dz)=>{const l=hyp(dx,dz)||1;if(this.has('a-bell')&&!f.boss)f.stun=1.1;this.hit(f,s.dmg,'bell',dx/l*8,dz/l*8)});this.ev.push({k:'nova',r:R})}
   else if(g.id==='bolt'){const l=this.foes.filter(f=>Math.abs(f.x-this.x)<this.view.w+1&&Math.abs(f.z-this.z)<this.view.h+1);if(!l.length){g.cd=.2;continue}for(let i=0;i<s.n;i++){const f=l[this.r()*l.length|0];this.ev.push({k:'bolt',x:f.x,z:f.z});this.near(f.x,f.z,.85*A,q=>this.hit(q,s.dmg,'bolt'));if(this.has('a-bolt')){let n=0;this.near(f.x,f.z,3.2,q=>{if(q!==f&&n<2){n++;this.ev.push({k:'arc',x:f.x,z:f.z,x2:q.x,z2:q.z});this.hit(q,s.dmg*.6,'bolt')}})}}}
   g.cd=cd}
  for(const b of this.shots){b.life-=dt;if(b.to){if(b.to.gone)b.to=null;else{const a=Math.atan2(b.to.z-b.z,b.to.x-b.x),v=hyp(b.vx,b.vz),q=Math.min(1,dt*9);b.vx+=(Math.cos(a)*v-b.vx)*q;b.vz+=(Math.sin(a)*v-b.vz)*q}}b.x+=b.vx*dt;b.z+=b.vz*dt;this.near(b.x,b.z,b.r,f=>{if(b.seen?.has(f)||b.life<=0)return;(b.seen??=new Set()).add(f);const l=hyp(b.vx,b.vz)||1,p=b.push||1.4;this.hit(f,b.d,{spark:'sparks',knife:'knives',stake:'stakes'}[b.k],b.vx/l*p,b.vz/l*p);if(b.hop>0){b.hop--;let n=null,nd=5;this.near(f.x,f.z,4.5,(q,dx,dz)=>{const d=hyp(dx,dz);if(q!==f&&!b.seen.has(q)&&d<nd){nd=d;n=q}});if(n){b.to=n;b.life=.8;b.d*=.7;const a=Math.atan2(n.z-b.z,n.x-b.x);b.vx=Math.cos(a)*8.5;b.vz=Math.sin(a)*8.5;return false}}if(b.pierce-->0)return;b.life=0;return false})}this.shots=this.shots.filter(b=>b.life>0);
  for(const p of this.pools){if(p.fly>0){p.fly-=dt;if(p.fly<=0)this.ev.push({k:'splash',p});continue}p.t+=dt;if(p.k==='pool'){if((p.tick-=dt)<=0){p.tick=.36;this.near(p.x,p.z,p.r,f=>this.hit(f,p.d,'water'))}}else if(p.t>=p.dur&&!p.bang){p.bang=1;this.near(p.x,p.z,p.r,(f,dx,dz)=>{const l=hyp(dx,dz)||1;this.hit(f,p.d,'pumpkin',dx/l*5,dz/l*5)});this.ev.push({k:'bang',p});if(this.has('a-pumpkin')&&!p.small)for(let i=0;i<3;i++){const a=this.r()*TAU;this.pools.push({k:'bomb',small:1,x:p.x+Math.cos(a)*1.6,z:p.z+Math.sin(a)*1.6,r:p.r*.6,d:p.d*.45,t:0,dur:.6})}}}this.pools=this.pools.filter(p=>p.fly>0||p.t<p.dur)}
 collect(dt){const P=this.S.pick;for(const s of this.souls){const dx=this.x-s.x,dz=this.z-s.z,d=hyp(dx,dz);if(!s.go&&d<P)s.go=1;if(s.go){s.s=Math.min(17,s.s+dt*26);const l=d||1;s.x+=dx/l*Math.min(d,s.s*dt);s.z+=dz/l*Math.min(d,s.s*dt);if(d<.45){s.got=1;this.ev.push({k:'get',s});if(s.k==='soul')this.gain(s.v);else if(s.k==='coin')this.silver+=s.v;else if(s.k==='bread'){this.hp=Math.min(this.S.max,this.hp+this.S.max*.28);this.ev.push({k:'heal'})}else if(s.k==='magnet')for(const q of this.souls)q.go=1;else if(s.k==='relic')this.find=this.loot(2)}}}if(this.souls.some(s=>s.got))this.souls=this.souls.filter(s=>!s.got)}
 step(dt){if(this.state!=='run'||this.wait||this.find)return;this.t+=dt;this.move(dt);this.spawn(dt);this.grid();this.crawl(dt);if(this.state!=='run')return;this.grid();this.fire(dt);if(this.foes.some(f=>f.gone))this.foes=this.foes.filter(f=>!f.gone);if(this.state!=='run')return;this.threats(dt);this.collect(dt);this.things_(dt)}
 goOn(){this.endless=true;this.state='run';this.nextB=this.t+60;this.safe=1.5}
 /** candle stubs you take home */
 get stubs(){return Math.round((this.t/28+this.kills/110+this.bosses*3+(this.won||this.state==='won'||this.endless?12:0))*(1+.3*this.ai))}
 get score(){return this.kills+100*this.bosses+(this.state==='won'||this.endless?500:0)+1000*this.ai}}
