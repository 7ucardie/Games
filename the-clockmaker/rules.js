// The rules, free of any drawing. In each stage one wheel drives another: the speed is multiplied by driver teeth / driven teeth.
export const TEETH=[8,10,12,15,16,20,24,30,32,40,48,60];
const gcd=(a,b)=>b?gcd(b,a%b):a;
export const stages=level=>level<2?1:level<5?2:3;
export function puzzle(level,r=Math.random){const k=stages(level);for(;;){const pool=[...TEETH];for(let i=pool.length-1;i>0;i--){const j=r()*(i+1)|0;[pool[i],pool[j]]=[pool[j],pool[i]]}
  const sol=[];for(let i=0;i<k;i++)sol.push([pool.pop(),pool.pop()]);let p=1,q=1;for(const[a,b]of sol){p*=a;q*=b}const g=gcd(p,q);p/=g;q/=g;if(p===q||p>40||q>40)continue;const m=1+(r()*3|0);
  return{k,start:q*m,target:p*m,tray:[...sol.flat(),...pool.slice(0,level<2?2:3)].sort((a,b)=>a-b),sol}}}
/** how often the hand turns with these pairs; exact */
export const turns=(start,pairs)=>{let p=start,q=1;for(const[a,b]of pairs){p*=a;q*=b}const g=gcd(p,q);return[p/g,q/g]};
export class Game{constructor(r=Math.random){this.r=r;this.level=0;this.lives=3;this.next()}
 next(){Object.assign(this,puzzle(this.level,this.r))}
 wind(pairs){const[p,q]=turns(this.start,pairs),ok=q===1&&p===this.target;if(ok)this.level++;else this.lives--;return{ok,got:p/q,over:this.lives<=0}}}
