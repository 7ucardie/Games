// Chess, complete: every rule, notation, and an opponent that thinks ahead. Draws nothing.
// Squares are numbered 0x88 style: row * 16 + column, so a square exists when (s & 0x88) === 0. White starts on row 0.
export const NAMES=['','Pawn','Knight','Bishop','Rook','Queen','King'],LETTER=['','','N','B','R','Q','K'];
export const BLACK=8,type=p=>p&7,side=p=>p>>3,sq=(c,r)=>r*16+c,col=s=>s&15,row=s=>s>>4,name=s=>'abcdefgh'[s&15]+((s>>4)+1),at=t=>'abcdefgh'.indexOf(t[0])+(+t[1]-1)*16;
const JUMP=[31,33,14,18,-31,-33,-14,-18],DIAG=[15,17,-15,-17],LINE=[1,-1,16,-16],STAR=[...DIAG,...LINE],WAYS=[[],[],JUMP,DIAG,LINE,STAR,STAR];
/* a move is one number: from, to, what it takes, what it becomes, and a flag (1 two steps, 2 en passant, 4 castling) */
export const from=m=>m&127,to=m=>m>>7&127,takes=m=>m>>14&15,becomes=m=>m>>18&7,flag=m=>m>>21&7;
const mv=(a,b,t=0,p=0,f=0)=>a|b<<7|t<<14|p<<18|f<<21;
let seed=20261231;const rand=()=>{seed=Math.imul(seed^seed>>>15,seed|1);seed^=seed+Math.imul(seed^seed>>>7,seed|61);return(seed^seed>>>14)|0};
const Z1=Int32Array.from({length:16*128},rand),Z2=Int32Array.from({length:16*128},rand),C1=Int32Array.from({length:16},rand),C2=Int32Array.from({length:16},rand),E1=Int32Array.from({length:128},rand),E2=Int32Array.from({length:128},rand),T1=rand(),T2=rand();
/* which castling rights survive when something moves from or to a square */
const KEEP=new Uint8Array(128).fill(15);KEEP[4]=12;KEEP[0]=13;KEEP[7]=14;KEEP[116]=3;KEEP[112]=7;KEEP[119]=11;
export const START='rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
export class Chess{
 constructor(fen=START){this.b=new Int8Array(128);this.load(fen)}
 load(fen){const[p,t,c,e,h,n]=fen.split(' ');this.b.fill(0);this.king=[0,0];let r=7,x=0;for(const k of p){if(k==='/'){r--;x=0}else if(k>'0'&&k<'9')x+=+k;else{const y='.pnbrqk'.indexOf(k.toLowerCase()),q=y+(k===k.toLowerCase()?8:0);this.b[r*16+x]=q;if(y===6)this.king[q>>3]=r*16+x;x++}}
  this.turn=t==='b'?1:0;this.castle=(c.includes('K')?1:0)|(c.includes('Q')?2:0)|(c.includes('k')?4:0)|(c.includes('q')?8:0);this.ep=!e||e==='-'?-1:at(e);this.half=+h||0;this.full=+n||1;this.past=[];this.moves=[];this.h1=C1[this.castle]^(this.turn?T1:0);this.h2=C2[this.castle]^(this.turn?T2:0);for(let s=0;s<120;s++)if(!(s&0x88)&&this.b[s]){this.h1^=Z1[this.b[s]*128+s];this.h2^=Z2[this.b[s]*128+s]}if(this.ep>=0){this.h1^=E1[this.ep];this.h2^=E2[this.ep]}return this}
 fen(){let t='';for(let r=7;r>=0;r--){let n=0;for(let x=0;x<8;x++){const p=this.b[r*16+x];if(!p){n++;continue}if(n){t+=n;n=0}const k='.pnbrqk'[p&7];t+=p>>3?k:k.toUpperCase()}if(n)t+=n;if(r)t+='/'}return`${t} ${this.turn?'b':'w'} ${(this.castle&1?'K':'')+(this.castle&2?'Q':'')+(this.castle&4?'k':'')+(this.castle&8?'q':'')||'-'} ${this.ep<0?'-':name(this.ep)} ${this.half} ${this.full}`}
 /** is square s attacked by side c? */
 hit(s,c){const b=this.b,k=c<<3,d=c?16:-16;for(const e of[d-1,d+1]){const q=s+e;if(!(q&0x88)&&b[q]===k+1)return true}for(const e of JUMP){const q=s+e;if(!(q&0x88)&&b[q]===k+2)return true}for(let i=0;i<8;i++){const e=STAR[i],o=i<4?3:4;let q=s+e;if(!(q&0x88)&&b[q]===k+6)return true;while(!(q&0x88)){const p=b[q];if(p){if(p===k+o||p===k+5)return true;break}q+=e}}return false}
 check(c=this.turn){return this.hit(this.king[c],c^1)}
 /** all moves, also those that leave the king in danger; only = captures and promotions */
 pseudo(only=false,l=[]){const b=this.b,c=this.turn,k=c<<3;for(let s=0;s<120;s++){if(s&0x88){s+=7;continue}const p=b[s];if(!p||p>>3!==c)continue;const t=p&7;
   if(t===1){const d=c?-16:16,last=c?0:7,q=s+d,up=q>>4===last;if(!b[q]){if(up)for(const x of[5,2,4,3])l.push(mv(s,q,0,x));else if(!only){l.push(mv(s,q));if(s>>4===(c?6:1)&&!b[q+d])l.push(mv(s,q+d,0,0,1))}}for(const e of[-1,1]){const g=q+e;if(g&0x88)continue;const v=b[g];if(v&&v>>3!==c){if(up)for(const x of[5,2,4,3])l.push(mv(s,g,v,x));else l.push(mv(s,g,v))}else if(g===this.ep)l.push(mv(s,g,(c^1)*8+1,0,2))}}
   else{const w=WAYS[t],slide=t>2&&t<6;for(let i=0;i<w.length;i++){let q=s+w[i];while(!(q&0x88)){const v=b[q];if(!v){if(!only)l.push(mv(s,q))}else{if(v>>3!==c)l.push(mv(s,q,v));break}if(!slide)break;q+=w[i]}}
    if(t===6&&!only){const h=c?112:0,r=c?this.castle>>2:this.castle;if(s===h+4&&r&3&&!this.hit(s,c^1)){if(r&1&&!b[h+5]&&!b[h+6]&&b[h+7]===k+4&&!this.hit(h+5,c^1))l.push(mv(s,h+6,0,0,4));if(r&2&&!b[h+3]&&!b[h+2]&&!b[h+1]&&b[h]===k+4&&!this.hit(h+3,c^1))l.push(mv(s,h+2,0,0,4))}}}}return l}
 put(p,s){this.b[s]=p;this.h1^=Z1[p*128+s];this.h2^=Z2[p*128+s]}
 lift(s){const p=this.b[s];this.b[s]=0;this.h1^=Z1[p*128+s];this.h2^=Z2[p*128+s];return p}
 make(m){const a=m&127,z=m>>7&127,f=m>>21&7,x=m>>18&7,c=this.turn;this.past.push([m,this.castle,this.ep,this.half,this.h1,this.h2]);const p=this.lift(a);if(f===2)this.lift(z+(c?16:-16));else if(this.b[z])this.lift(z);this.put(x?c*8+x:p,z);if((p&7)===6){this.king[c]=z;if(f===4){const h=c?112:0,g=z===h+6;this.put(this.lift(g?h+7:h),g?h+5:h+3)}}
  this.half=(p&7)===1||m>>14&15?0:this.half+1;if(this.ep>=0){this.h1^=E1[this.ep];this.h2^=E2[this.ep]}this.ep=f===1?a+(c?-16:16):-1;if(this.ep>=0){this.h1^=E1[this.ep];this.h2^=E2[this.ep]}const o=this.castle&KEEP[a]&KEEP[z];if(o!==this.castle){this.h1^=C1[this.castle]^C1[o];this.h2^=C2[this.castle]^C2[o];this.castle=o}this.turn=c^1;this.h1^=T1;this.h2^=T2;if(c)this.full++}
 undo(){const[m,k,e,h,a,b]=this.past.pop(),s=m&127,z=m>>7&127,f=m>>21&7,x=m>>18&7,t=m>>14&15,c=this.turn^1,B=this.b;this.turn=c;if(c)this.full--;const p=x?c*8+1:B[z];B[s]=p;B[z]=0;if(f===2)B[z+(c?16:-16)]=t;else if(t)B[z]=t;if((p&7)===6){this.king[c]=s;if(f===4){const h=c?112:0,g=z===h+6;B[g?h+7:h]=B[g?h+5:h+3];B[g?h+5:h+3]=0}}this.castle=k;this.ep=e;this.half=h;this.h1=a;this.h2=b;return m}
 /** may this side be left like this after its move? */
 safe(){return!this.hit(this.king[this.turn^1],this.turn)}
 legal(s=-1){const l=[];for(const m of this.pseudo()){if(s>=0&&(m&127)!==s)continue;this.make(m);if(this.safe())l.push(m);this.undo()}return l}
 /** null while the game goes on, otherwise {end, winner} */
 over(){if(!this.legal().length)return this.check()?{end:'checkmate',winner:this.turn^1}:{end:'stalemate'};if(this.half>=100)return{end:'fifty'};let n=1;for(let i=this.past.length-1,k=0;i>=0&&k<this.half;i--,k++)if(this.past[i][4]===this.h1&&this.past[i][5]===this.h2)n++;if(n>=3)return{end:'repetition'};
  const l=[];for(let s=0;s<120;s++)if(!(s&0x88)&&this.b[s]&&(this.b[s]&7)!==6)l.push([this.b[s]&7,(s>>4)+(s&15)&1]);if(!l.length||l.length===1&&(l[0][0]===2||l[0][0]===3)||l.every(x=>x[0]===3)&&new Set(l.map(x=>x[1])).size===1)return{end:'material'};return null}
 /** short notation, as in the newspaper: Nxf6+ */
 san(m){const a=m&127,z=m>>7&127,t=this.b[a]&7,x=m>>18&7;let s;if((m>>21&7)===4)s=(z&15)===6?'O-O':'O-O-O';else{let d='';if(t>1){const o=this.legal().filter(q=>(q>>7&127)===z&&(q&127)!==a&&(this.b[q&127]&7)===t);if(o.length)d=o.every(q=>(q&15)!==(a&15))?name(a)[0]:o.every(q=>(q>>4&7)!==a>>4)?name(a)[1]:name(a)}else if(m>>14&15)d=name(a)[0];s=LETTER[t]+d+(m>>14&15?'x':'')+name(z)+(x?'='+LETTER[x]:'')}this.make(m);if(this.check())s+=this.legal().length?'+':'#';this.undo();return s}
}
/* ---------- the opponent ---------- */
const WORTH=[0,100,320,335,500,960,0],LATE=[0,125,305,335,540,980,0],PHASE=[0,0,1,1,2,4,0];
/* how good a square is for a piece, early and late in the game: worked out from a few plain ideas */
const MG=new Int16Array(16*128),EG=new Int16Array(16*128);for(let r=0;r<8;r++)for(let c=0;c<8;c++){const x=Math.abs(c-3.5),y=Math.abs(r-3.5),mid=7-x-y,e=[[],[r>0&&r<7?[0,0,2,8,18,40,80,0][r]+(x<1?[0,-14,4,20,26,20,10,0][r]:x<2?r*2-2:x>3?-4:0)+(r===1&&x>=1.5&&x<3?6:0):0,[0,4,10,22,42,75,120,0][r]],[mid*9-32-(r===0?14:0)-(x>3?16:0),mid*7-26],[mid*4-8-(r===0?12:0)+(Math.abs(c-r)<1||Math.abs(7-c-r)<1?10:0),mid*4-10],[(r===6?22:0)+(x<1&&r===0?10:x<2&&r===0?6:0)-(x>3&&r>0&&r<6?6:0),r===6?14:r>3?6:0],[mid*2-5-(r>1&&r<5?4:0),mid*6-18],[r===0?(x>2?34:x>1?8:-6)-(c===3?4:0):r===1?-12-(x<2?14:0):-34-r*9,mid*11-40]];for(let t=1;t<7;t++){const a=r*16+c,b=(7-r)*16+c;MG[t*128+a]=WORTH[t]+e[t][0];EG[t*128+a]=LATE[t]+e[t][1];MG[(t+8)*128+b]=MG[t*128+a];EG[(t+8)*128+b]=EG[t*128+a]}}
const FREE=[0,0,4,5,2,1,0],FREE2=[0,0,3,4,4,2,0];
/** score in hundredths of a pawn, seen from the side to move */
export function score(g){const b=g.b,pw=[0,0],lo=[new Int8Array(10).fill(9),new Int8Array(10).fill(-1)],n=[new Int8Array(10),new Int8Array(10)],bi=[0,0];let mg=0,eg=0,ph=0;
 for(let s=0;s<120;s++){if(s&0x88){s+=7;continue}const p=b[s];if((p&7)===1){const c=p>>3,x=(s&15)+1,r=s>>4;n[c][x]++;/* most backward pawn per column */if(c?r>lo[1][x]:r<lo[0][x])lo[c][x]=r}}
 for(let s=0;s<120;s++){if(s&0x88){s+=7;continue}const p=b[s];if(!p)continue;const c=p>>3,t=p&7,k=c?-1:1,x=(s&15)+1,r=s>>4;let m=MG[p*128+s],e=EG[p*128+s];ph+=PHASE[t];
  if(t===1){if(n[c][x]>1){m-=9;e-=16}if(!n[c][x-1]&&!n[c][x+1]){m-=12;e-=10}const o=c?0:1,L=lo[o];if(c?L[x-1]>=r&&L[x]>=r&&L[x+1]>=r:L[x-1]<=r&&L[x]<=r&&L[x+1]<=r){const a=c?7-r:r;m+=[0,4,6,12,26,50,90,0][a];e+=[0,12,18,36,68,120,190,0][a]}}
  else if(t<6){if(t===3)bi[c]++;if(t===4){if(!n[c][x]){m+=n[c^1][x]?12:26;e+=10}}const w=WAYS[t];let f=0;for(let i=0;i<w.length;i++){let q=s+w[i];while(!(q&0x88)){const v=b[q];if(v&&v>>3===c)break;f++;if(v||t===2)break;q+=w[i]}}m+=(f-(t===2?4:6))*FREE[t];e+=(f-(t===2?4:6))*FREE2[t]}
  else{const d=c?-16:16;for(const i of[-1,0,1]){const q=s+d+i,z=q+d;if(!(q&0x88)&&b[q]===c*8+1)m+=11;else if(!(z&0x88)&&b[z]===c*8+1)m+=5;else if(!(q&0x88)&&!n[c][(q&15)+1])m-=13}}
  mg+=k*m;eg+=k*e}
 for(const c of[0,1])if(bi[c]>1){mg+=(c?-1:1)*28;eg+=(c?-1:1)*48}ph=Math.min(24,ph);const v=(mg*ph+eg*(24-ph))/24;return Math.round(g.turn?-v:v)+9}
const SIZE=1<<18,K1=new Int32Array(SIZE),K2=new Int32Array(SIZE),TM=new Int32Array(SIZE),TV=new Int16Array(SIZE),TD=new Int8Array(SIZE),TF=new Int8Array(SIZE),MATE=30000;
class Stop extends Error{}
/** looks for the best move. o: depth, time in ms, noise in hundredths of a pawn, flat = does not see that you can hit back. Returns {move, value, depth, nodes} */
export function think(g,o={}){const kill=[],past=new Int32Array(16*128),t0=Date.now(),max=o.time||1e9;let nodes=0,best=0;
 const seen=()=>{for(let i=g.past.length-1,k=0;i>=0&&k<g.half;i--,k++)if(g.past[i][4]===g.h1&&g.past[i][5]===g.h2)return true;return false};
 const rank=(l,h,p)=>{const w=l.map(m=>{if(m===h)return 1e9;const t=m>>14&15;if(t)return 1e6+WORTH[t&7]*10-(g.b[m&127]&7);if(m>>18&7)return 9e5;if(kill[p]?.[0]===m)return 8e5;if(kill[p]?.[1]===m)return 7e5;return past[g.b[m&127]*128+(m>>7&127)]});for(let i=1;i<l.length;i++){const m=l[i],v=w[i];let j=i-1;while(j>=0&&w[j]<v){l[j+1]=l[j];w[j+1]=w[j];j--}l[j+1]=m;w[j+1]=v}return l};
 const calm=(a,b,p)=>{nodes++;const s=score(g);if(o.flat)return s;if(s>=b)return b;if(s>a)a=s;if(p>40)return a;for(const m of rank(g.pseudo(true),0,p)){if(s+WORTH[m>>14&7]+(m>>18&7?900:0)+180<a)continue;g.make(m);if(!g.safe()){g.undo();continue}const v=-calm(-b,-a,p+1);g.undo();if(v>=b)return b;if(v>a)a=v}return a};
 const go=(d,a,b,p,nul)=>{if((++nodes&1023)===0&&Date.now()-t0>max)throw new Stop();if(p&&(g.half>=100||seen()))return 0;const chk=g.check();if(chk)d++;if(d<=0)return calm(a,b,p);const i=g.h1&SIZE-1;let h=0;if(K1[i]===g.h1&&K2[i]===g.h2){h=TM[i];if(p&&TD[i]>=d){let v=TV[i];if(v>MATE-200)v-=p;else if(v<200-MATE)v+=p;if(TF[i]===0||TF[i]===1&&v>=b||TF[i]===2&&v<=a)return v}}
  if(nul&&!chk&&d>2&&b<MATE-200&&score(g)>=b){let big=0;for(let s=0;s<120;s++)if(!(s&0x88)&&g.b[s]>>3===g.turn&&(g.b[s]&7)>1&&(g.b[s]&7)<6)big++;if(big>1){const e=g.ep,h1=g.h1,h2=g.h2,hf=g.half;if(e>=0){g.h1^=E1[e];g.h2^=E2[e]}g.ep=-1;g.turn^=1;g.h1^=T1;g.h2^=T2;g.half=0;let v;try{v=-go(d-3,-b,1-b,p+1,false)}finally{g.turn^=1;g.ep=e;g.h1=h1;g.h2=h2;g.half=hf}if(v>=b)return b}}
  const l=rank(g.pseudo(),h,p),a0=a;let n=0,top=-MATE,tm=0;for(const m of l){g.make(m);if(!g.safe()){g.undo();continue}n++;let v;try{const quiet=!(m>>14&15)&&!(m>>18&7);if(n===1)v=-go(d-1,-b,-a,p+1,true);else{const r=d>2&&n>4&&quiet&&!chk&&!g.check()?n>12?2:1:0;v=-go(d-1-r,-a-1,-a,p+1,true);if(v>a&&(r||v<b))v=-go(d-1,-b,-a,p+1,true)}}finally{g.undo()}
   if(v>top){top=v;tm=m}if(v>a)a=v;if(a>=b){if(!(m>>14&15)){const k=kill[p]??=[];if(k[0]!==m){k[1]=k[0];k[0]=m}past[g.b[m&127]*128+(m>>7&127)]+=d*d}break}}
  if(!n)return chk?p-MATE:0;let v=top;if(v>MATE-200)v+=p;else if(v<200-MATE)v-=p;K1[i]=g.h1;K2[i]=g.h2;TM[i]=tm;TV[i]=v;TD[i]=d;TF[i]=top<=a0?2:top>=b?1:0;return top};
 const root=g.legal();if(!root.length)return null;let list=root.map(m=>({m,v:0})),deep=0;const noise=o.noise||0;/* the same small mistakes for the whole search, so it plays consistently */for(const q of list)q.e=(Math.random()+Math.random()-1)*noise;best=list[0].m;
 try{for(let d=1;d<=(o.depth||40);d++){let a=-MATE-1;for(const q of list){g.make(q.m);try{const w=Math.max(a-noise*2,-MATE-1);q.n=-go(d-1,-MATE-1,-w,1,true)+q.e}finally{g.undo()}if(q.n>a)a=q.n}list.sort((x,y)=>y.n-x.n);for(const q of list)q.v=q.n;best=list[0].m;deep=d;if(Math.abs(list[0].v)>MATE-200||root.length===1||max<1e9&&Date.now()-t0>max*.55)break}}catch(e){if(!(e instanceof Stop))throw e;/* out of time: a better move found in the unfinished round still counts */const done=list.filter(q=>q.n!==q.v&&q.n>list[0].v);if(done.length)best=done.sort((x,y)=>y.n-x.n)[0].m}
 return{move:best,value:Math.round(list[0].v),depth:deep,nodes}}
/** the three opponents */
export const RIVALS=[{id:'maid',n:'The maid',d:'She only looks one move ahead, and dreams.',depth:1,flat:true,noise:90},{id:'butler',n:'The butler',d:'He sees most traps. Not all of them.',depth:2,noise:50},{id:'count',n:'Count Vesper',d:'He has played this game for three hundred years.',time:1500,noise:6}];
