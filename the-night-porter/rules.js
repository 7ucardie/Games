// The rules, free of any drawing. The dead always lie, the living always tell the truth; every night has exactly one answer.
export const NIGHTS=[{n:4,tell:true},{n:5,tell:true},{n:5},{n:6,tell:true},{n:6},{n:7},{n:8}];
const bit=(m,i)=>m>>i&1,count=m=>{let n=0;for(;m;m&=m-1)n++;return n},num=['none','one','two','three','four','five','six','seven','eight'];
/** kinds of statements; test(m) says whether it is true when the set bits of m are the dead */
const KINDS=[
 (i,n,r)=>{const a=other(r,n,[i]);return{t:`Number ${a+1} is dead.`,test:m=>!!bit(m,a)}},
 (i,n,r)=>{const a=other(r,n,[i]);return{t:`Number ${a+1} is as alive as you are.`,test:m=>!bit(m,a)}},
 (i,n,r)=>{const a=other(r,n,[i]);return{t:`${a+1} and I are the same kind.`,test:m=>bit(m,a)===bit(m,i)}},
 (i,n,r)=>{const a=other(r,n,[i]),b=other(r,n,[i,a]),[x,y]=[a,b].sort((p,q)=>p-q);return{t:`${x+1} and ${y+1}: one is alive, one is not.`,test:m=>bit(m,a)!==bit(m,b)}},
 (i,n,r)=>{const a=other(r,n,[i]),b=other(r,n,[i,a]),[x,y]=[a,b].sort((p,q)=>p-q);return{t:`At least one of ${x+1} and ${y+1} is dead.`,test:m=>!!(bit(m,a)||bit(m,b))}},
 (i,n,r)=>{const a=other(r,n,[i]),b=other(r,n,[i,a]),[x,y]=[a,b].sort((p,q)=>p-q);return{t:`${x+1} and ${y+1} are both alive.`,test:m=>!bit(m,a)&&!bit(m,b)}},
 (i,n,r)=>{const k=1+(r()*(n-2)|0);return{t:`Exactly ${num[k]} of us ${k===1?'is':'are'} dead.`,test:m=>count(m)===k}},
 (i,n,r)=>{const k=2+(r()*(n-3)|0);return{t:`Fewer than ${num[k]} guests here are dead.`,test:m=>count(m)<k}}];
const other=(r,n,not)=>{let a;do a=r()*n|0;while(not.includes(a));return a};
/** all possible sets of dead guests that fit what was said; known = the number of dead, if the register gives it */
export function fits(n,said,known){const out=[];for(let m=0;m<1<<n;m++)if((known==null||count(m)===known)&&said.every(s=>s.test(m)!==!!bit(m,s.by)))out.push(m);return out}
export function night(level,r=Math.random){const{n,tell}=NIGHTS[Math.min(level,NIGHTS.length-1)];
 for(;;){const k=1+(r()*(n-1)|0);let dead=0;while(count(dead)<k)dead|=1<<(r()*n|0);const known=tell?k:null;
  const lines=[...Array(n)].map((_,i)=>{const l=[];for(let g=0;l.length<2&&g<200;g++){const s=KINDS[r()*KINDS.length|0](i,n,r);if(s.test(dead)!==!!bit(dead,i)&&!l.some(q=>q.t===s.t))l.push({...s,by:i})}return l});
  if(lines.some(l=>l.length<2))continue;const first=lines.map(l=>l[0]),all=lines.flat();if(fits(n,all,known).length!==1)continue;
  // how many second questions does a careful porter need?
  const said=[...first],left=lines.map(l=>l[1]);let extra=0;while(fits(n,said,known).length>1){left.sort((a,b)=>fits(n,[...said,a],known).length-fits(n,[...said,b],known).length);said.push(left.shift());extra++}
  if(level>0&&extra===0&&r()<.7)continue;return{n,dead,known,lines,knocks:n+extra+(level<2?2:1)}}}
export class Game{constructor(r=Math.random){this.r=r;this.level=0;this.lives=3;this.next()}
 next(){Object.assign(this,night(this.level,this.r));this.used=0;this.heard=Array(this.n).fill(0);this.marks=Array(this.n).fill(null)}
 get said(){return this.lines.flatMap((l,i)=>l.slice(0,this.heard[i]))}
 knock(i){if(this.used>=this.knocks)return'late';if(this.heard[i]>=2)return'done';this.used++;return this.lines[i][this.heard[i]++]}
 mark(i,v){this.marks[i]=v}
 /** hours on the clock: from eleven to six, spread over the knocks you have */
 get time(){const h=23+7*this.used/this.knocks,m=Math.round((h%1)*60/5)*5;return`${Math.floor(h+(m===60?1:0))%24||12}:${String(m%60).padStart(2,'0')}`}
 handIn(){const wrong=this.marks.flatMap((v,i)=>v===!!bit(this.dead,i)?[]:[i]);this.lives-=wrong.length;const over=this.lives<=0;if(!over)this.level++;return{wrong,over}}}
