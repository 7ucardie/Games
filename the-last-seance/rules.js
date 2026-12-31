// The rules, free of any drawing. The spirit lies about exactly one subject (who, how or where) and is truthful about the other two.
export const SUBJECTS=[['Who',['The butler','The cook','The gardener','The heir','The doctor']],['How',['Poisoned tea','A hat pin','A silk cord','The fire iron']],['Where',['The library','The wine cellar','The music room','The attic']]];
export const budget=round=>round<1?10:round<5?9:8;
/** every case (who, how, where, lying subject) that fits the answers so far */
export function fits(asked){const out=[];for(let a=0;a<5;a++)for(let b=0;b<4;b++)for(let c=0;c<4;c++)for(let l=0;l<3;l++){const t=[a,b,c];if(asked.every(q=>((t[q.s]===q.i)!==(q.s===l))===q.yes))out.push({t,l})}return out}
export class Game{constructor(r=Math.random){this.r=r;this.round=0;this.lives=3;this.next()}
 next(){this.truth=SUBJECTS.map(s=>this.r()*s[1].length|0);this.liar=this.r()*3|0;this.asked=[];this.left=budget(this.round)}
 heard(s,i){return this.asked.find(q=>q.s===s&&q.i===i)}
 ask(s,i){if(this.left<1||this.heard(s,i))return null;this.left--;const q={s,i,yes:(this.truth[s]===i)!==(s===this.liar)};this.asked.push(q);return q}
 accuse(g){const ok=g.every((v,s)=>v===this.truth[s]);if(ok)this.round++;else this.lives--;return{ok,over:this.lives<=0}}}
