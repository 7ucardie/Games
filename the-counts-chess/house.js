// House rules: chess where everybody has hearts and a power, one action per turn. Draws nothing.
import {type,side,row,col} from './rules.js';
const JUMP=[31,33,14,18,-31,-33,-14,-18],DIAG=[15,17,-15,-17],LINE=[1,-1,16,-16],STAR=[...DIAG,...LINE],WAYS=[[],[],JUMP,DIAG,LINE,STAR,STAR];
/* pawn, knight, bishop, rook, queen, king */
export const HEARTS=[0,2,4,4,6,6,10],BLOW=[0,2,3,2,3,4,2],REST=[0,0,0,3,3,4,5];
export const POWER=[null,{n:'Shoulder to shoulder',d:'Next to another pawn it loses one heart less.'},{n:'Trample',d:'Where it lands, every enemy around it loses 1 heart.'},{n:'Prayer',d:'Gives 2 hearts back to a friend within three squares.',go:'Pray'},{n:'Falling stone',d:'Hits an enemy in a straight line for 2 hearts, two to five squares away, also over the heads of others.',go:'Throw a stone'},{n:'Wail',d:'Every enemy within two squares of her loses 1 heart, right beside her 2.',go:'Wail'},{n:'Rise',d:'A broken pawn stands up again on a free square next to him, with 1 heart.',go:'Raise a pawn'}];
/* an action is one number: from, to, and 1<<14 for a power */
export const from=a=>a&127,to=a=>a>>7&127,isPower=a=>a>>14&1;const act=(a,z,p=0)=>a|z<<7|p<<14;
export const FIRE=2,PINCH=2,MIDNIGHT=40;
export class House{
 constructor(o){this.b=new Int8Array(128);this.h=new Int8Array(128);this.r=new Int8Array(128);this.lost=[0,0];this.turn=0;this.n=0;this.fire=[];this.quiet=0;if(o)return this.load(o);const L=[4,2,3,5,6,3,2,4];for(let c=0;c<8;c++){this.set(c,L[c]);this.set(16+c,1);this.set(96+c,9);this.set(112+c,8+L[c])}}
 set(s,p,h=HEARTS[p&7]){this.b[s]=p;this.h[s]=h;this.r[s]=0}
 save(){return{b:[...this.b],h:[...this.h],r:[...this.r],lost:[...this.lost],turn:this.turn,n:this.n,fire:this.fire.map(f=>({...f})),quiet:this.quiet}}
 load(o){this.b.set(o.b);this.h.set(o.h);this.r.set(o.r);this.lost=[...o.lost];this.turn=o.turn;this.n=o.n;this.fire=o.fire.map(f=>({...f}));this.quiet=o.quiet;return this}
 king(c){for(let s=0;s<120;s++)if(!(s&0x88)&&this.b[s]===c*8+6)return s;return-1}
 /** hearts that a blow of d takes from whoever stands on s */
 loss(s,d){const p=this.b[s];if((p&7)===1)for(const e of[-1,1])if(!(s+e&0x88)&&this.b[s+e]===p)return d-1;return d}
 /** where the attacker stands after hitting somebody on z who is still alive */
 stop(a,z){const t=this.b[a]&7;if(t<3||t===6)return a;const d=Math.sign((z>>4)-(a>>4))*16+Math.sign((z&15)-(a&15));return z-d}
 actions(only=-1,l=[]){const b=this.b,c=this.turn;for(let s=0;s<120;s++){if(s&0x88){s+=7;continue}const p=b[s];if(!p||p>>3!==c||only>=0&&s!==only)continue;const t=p&7;
   if(t===1){const d=c?-16:16,q=s+d;if(!(q&0x88)&&!b[q]){l.push(act(s,q));if(s>>4===(c?6:1)&&!b[q+d])l.push(act(s,q+d))}for(const e of[-1,1]){const g=q+e;if(!(g&0x88)&&b[g]&&b[g]>>3!==c)l.push(act(s,g))}}
   else{const w=WAYS[t],slide=t>2&&t<6;for(let i=0;i<w.length;i++){let q=s+w[i];while(!(q&0x88)){const v=b[q];if(!v)l.push(act(s,q));else{if(v>>3!==c)l.push(act(s,q));break}if(!slide)break;q+=w[i]}}}
   if(t>2&&!this.r[s])this.powers(s,l)}return l}
 /** enemies of side c within two squares of s, as [square, hearts they lose] */
 around(s,c){const l=[];for(let i=-2;i<3;i++)for(let j=-2;j<3;j++){const q=s+i*16+j;if(!(q&0x88)&&this.b[q]&&this.b[q]>>3!==c)l.push([q,this.loss(q,Math.max(Math.abs(i),Math.abs(j))>1?1:2)])}return l}
 powers(s,l=[]){const b=this.b,p=b[s],c=p>>3,t=p&7,x=s&15,y=s>>4;
  if(t===3){for(let i=Math.max(0,y-3);i<=Math.min(7,y+3);i++)for(let j=Math.max(0,x-3);j<=Math.min(7,x+3);j++){const q=i*16+j,v=b[q];if(q!==s&&v&&v>>3===c&&this.h[q]<HEARTS[v&7])l.push(act(s,q,1))}}
  else if(t===4){for(const d of LINE){let q=s+d;for(let i=1;i<=5&&!(q&0x88);i++,q+=d)if(i>1&&b[q]&&b[q]>>3!==c)l.push(act(s,q,1))}}
  else if(t===5){if(this.around(s,c).length)l.push(act(s,s,1))}
  else if(t===6&&this.lost[c])for(const d of STAR)if(!(s+d&0x88)&&!b[s+d])l.push(act(s,s+d,1));return l}
 /** takes d hearts from s; ev gets what happened */
 wound(s,d,ev,why){if(!d&&!ev)return;const p=this.b[s];this.h[s]-=d;const dead=this.h[s]<=0;if(ev)ev.push({k:'hurt',s,d,left:Math.max(0,this.h[s]),dead,p,why});if(dead){this.b[s]=this.h[s]=this.r[s]=0;if((p&7)===1)this.lost[p>>3]++;if((p&7)===6)this.won=p>>3^1}if(d)this.quiet=0}
 /** does an action; give a list to hear, step by step, what happened */
 do(a,ev){const s=a&127,z=a>>7&127,b=this.b,p=b[s],c=p>>3,t=p&7;this.quiet++;
  if(a>>14&1){this.r[s]=REST[t]+1;if(t===3){const n=Math.min(2,HEARTS[b[z]&7]-this.h[z]);this.h[z]+=n;ev?.push({k:'pray',s,z,d:n,left:this.h[z]})}else if(t===4){ev?.push({k:'stone',s,z});this.wound(z,this.loss(z,2),ev,'stone')}else if(t===5){ev?.push({k:'wail',s});for(const[q,n]of this.around(s,c))if(n)this.wound(q,n,ev,'wail')}else{this.lost[c]--;this.set(z,c*8+1,1);ev?.push({k:'rise',s,z,p:c*8+1})}}
  else{let e=z,hit=b[z];if(hit){const d=this.loss(z,BLOW[t]),kill=this.h[z]<=d;e=kill?z:this.stop(s,z);ev?.push({k:'strike',s,z,stop:e,kill,p,v:hit});this.wound(z,d,ev,'blow')}else ev?.push({k:'step',s,z,p});
   if(e!==s){b[e]=p;this.h[e]=this.h[s];this.r[e]=this.r[s];b[s]=this.h[s]=this.r[s]=0;if(t===1&&e>>4===(c?0:7)){this.set(e,c*8+5);ev?.push({k:'become',s:e,p:c*8+5})}
    if(t===2&&this.won===undefined){let first=true;for(const d of STAR){const q=e+d;if(!(q&0x88)&&b[q]&&b[q]>>3!==c){const n=this.loss(q,1);if(n){if(first)ev?.push({k:'trample',s:e});first=false;this.wound(q,n,ev,'trample')}}}}}}
  this.next(ev)}
 next(ev){const c=this.turn;for(let s=0;s<120;s++)if(!(s&0x88)&&this.r[s]&&this.b[s]>>3===c)this.r[s]--;
  if(this.fire.length){const f=this.fire.filter(f=>--f.t<=0);if(f.length){this.fire=this.fire.filter(q=>q.t>0);ev?.push({k:'burn',l:f.map(q=>q.s)});for(const q of f)if(this.b[q.s])this.wound(q.s,FIRE,ev,'fire')}}
  /* midnight: from now on both kings fade, a heart every turn */
  if(c&&this.n>=MIDNIGHT*2-1&&this.won===undefined){const k=[this.king(0),this.king(1)];ev?.push({k:'midnight',l:k});for(const s of k)this.h[s]--;const[x,y]=k.map(s=>this.h[s]<=0);if(x||y){this.won=x&&y?-1:x?1:0;ev?.push({k:'fade',l:k.filter(s=>this.h[s]<=0)})}}
  this.turn^=1;this.n++}
 /** the Count tips a candle: these squares burn after your next turn */
 light(l){for(const s of l)this.fire.push({s,t:2})}
 /** the hand pinches hearts from s and brings them to the king of side c */
 pinch(s,c,ev){const d=Math.min(PINCH,this.h[s]-1);if(d<1)return;this.h[s]-=d;const k=this.king(c),n=Math.min(d,HEARTS[6]-this.h[k]);this.h[k]+=n;ev?.push({k:'pinch',s,z:k,d,left:this.h[s],n,king:this.h[k]})}
 over(){if(this.won===-1)return{end:'both'};if(this.won!==undefined)return{end:'king',winner:this.won};if(!this.actions().length)return{end:'stuck'};return null}
}
/* ---------- the opponent ---------- */
const WORTH=[0,100,330,330,480,900,0],copy=(g,q)=>{q.b.set(g.b);q.h.set(g.h);q.r.set(g.r);q.lost[0]=g.lost[0];q.lost[1]=g.lost[1];q.turn=g.turn;q.n=g.n;q.quiet=g.quiet;q.won=g.won;q.fire=g.fire.length?g.fire.map(f=>({...f})):g.fire;return q};
export function score(g){if(g.won!==undefined)return g.won<0?0:g.won===g.turn?20000:-20000;const b=g.b;let v=0,ks=[0,0],near=[0,0];for(let s=0;s<120;s++){if(s&0x88){s+=7;continue}if((b[s]&7)===6)ks[b[s]>>3]=s}
 for(let s=0;s<120;s++){if(s&0x88){s+=7;continue}const p=b[s];if(!p)continue;const c=p>>3,t=p&7,k=c?-1:1,q=g.h[s]/HEARTS[t],x=Math.abs((s&15)-3.5),y=c?7-(s>>4):s>>4;let w;if(t===6)w=1500*(1-(1-q)**1.5)+(y===0?20:-y*14);else{w=WORTH[t]*(.42+.58*q);const e=ks[c^1],d=Math.max(Math.abs((s&15)-(e&15)),Math.abs((s>>4)-(e>>4)));w+=t===1?[0,0,5,14,30,75,180,0][y]+(x<1?8:0):(7-x*2)+(7-d)*(t===5?7:t===2?6:4);if(t>1&&t<6&&d<3)near[c]++;if(t>2&&g.r[s])w-=g.r[s]*6}v+=k*w}
 for(const c of[0,1])v+=(c?-1:1)*near[c]**2*14;for(const f of g.fire){const p=b[f.s];if(p&&!(f.t===1&&p>>3===g.turn))v-=(p>>3?-1:1)*Math.min(g.h[f.s],FIRE)*WORTH[p&7]/HEARTS[p&7]*.5}return(g.turn?-v:v)+12}
export function think(g,o={}){const S=[];let nodes=0;const t0=Date.now(),max=o.time||1e9,noise=o.noise||0,E=class extends Error{};
 const rank=(g,l)=>{const w=l.map(a=>{const s=a&127,z=a>>7&127,t=g.b[s]&7;if(a>>14&1)return t===5?300+g.around(s,g.turn).length*120:t===4?300:t===3?120:90;const v=g.b[z];if(!v)return t===2?40:t===1?5:20;const d=g.loss(z,BLOW[t]);return(g.h[z]<=d?1200:300)+WORTH[v&7]*Math.min(1,d/g.h[z])*.8+((v&7)===6?1500:0)});return l.map((a,i)=>[w[i],a]).sort((x,y)=>y[0]-x[0])};
 const go=(g,d,a,b,p)=>{if((++nodes&255)===0&&Date.now()-t0>max)throw new E();if(g.won!==undefined)return g.won<0?0:g.won===g.turn?20000-p:p-20000;if(d<=0){const v=score(g);if(d<=-2||v>=b)return v;/* only blows that break something */if(v>a)a=v;for(const[w,m]of rank(g,g.actions())){if(w<1200)break;const q=copy(g,S[p]??=new House());q.do(m);const x=-go(q,d-1,-b,-a,p+1);if(x>=b)return x;if(x>a)a=x}return a}
  let top=-30000;const l=rank(g,g.actions());if(!l.length)return 0;for(const[,m]of l){const q=copy(g,S[p]??=new House());q.do(m);const x=-go(q,d-1,-b,-a,p+1);if(x>top)top=x;if(x>a)a=x;if(a>=b)break}return top};
 const list=rank(g,g.actions()).map(([,m])=>({m,v:0,e:(Math.random()+Math.random()-1)*noise}));if(!list.length)return null;let best=list[0].m,deep=0;
 try{for(let d=1;d<=(o.depth||12);d++){let a=-30001;for(const q of list){const c=copy(g,S[0]??=new House());c.do(q.m);q.n=-go(c,d-1,-30001,-Math.max(a-noise*2,-30001),1)+q.e;if(q.n>a)a=q.n}list.sort((x,y)=>y.n-x.n);for(const q of list)q.v=q.n;best=list[0].m;deep=d;if(Math.abs(list[0].v)>19000||list.length===1||max<1e9&&Date.now()-t0>max*.4)break}}catch(e){if(!(e instanceof E))throw e}
 return{move:best,value:Math.round(list[0].v),depth:deep,nodes}}
/** what the Count does behind your back: a target for the hand, or squares for the fire */
export function cheat(g,kind,rnd=Math.random){const c=g.turn^1,mine=[];/* c = the side that is cheated */for(let s=0;s<120;s++)if(!(s&0x88)&&g.b[s]&&g.b[s]>>3===c)mine.push(s);if(kind==='hand'){const l=mine.filter(s=>(g.b[s]&7)>1&&g.h[s]>1).sort((a,b)=>WORTH[g.b[b]&7]+rnd()*500-WORTH[g.b[a]&7]-rnd()*500);return l[0]}
 const l=[],o=mine.filter(s=>(g.b[s]&7)>1);while(l.length<3&&o.length){const s=o.splice(rnd()*o.length|0,1)[0]+(rnd()<.5?0:STAR[rnd()*8|0]);if(!(s&0x88)&&!l.includes(s)&&!(g.b[s]&&g.b[s]>>3!==c))l.push(s)}return l}
export const LEVELS={maid:{depth:1,noise:160},butler:{depth:2,noise:40},count:{time:1500,noise:4}};
