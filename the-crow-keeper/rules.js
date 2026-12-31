// The rules, free of any drawing. Steps are counted sideways and up or down (never diagonally).
export const SIZES=[[4,3],[5,3],[5,4],[6,4],[6,5]];
export class Game{constructor(r=Math.random){this.r=r;this.night=0;this.lives=3;this.next()}
 next(){const[w,h]=SIZES[Math.min(this.night,SIZES.length-1)];Object.assign(this,{w,h,n:w*h,hours:4,coins:5,dug:new Set(),marks:new Map()});this.key=this.r()*this.n|0;this.what=[...Array(this.n)].map((_,i)=>i===this.key?'key':this.r()<.2?'coin':this.r()<.15?'hand':'empty')}
 dist(a,b=this.key){return Math.abs(a%this.w-b%this.w)+Math.abs((a/this.w|0)-(b/this.w|0))}
 name(c){return'ABCDEF'[c%this.w]+((c/this.w|0)+1)}
 /** old crow: exact steps for 2 shiny things; young crow: near (2 steps or less) or far for 1 */
 crow(old,c){const cost=old?2:1,m=this.marks.get(c)||{};if(this.coins<cost||this.dug.has(c)||(old?m.d!=null:m.near!=null))return null;this.coins-=cost;const a=old?{d:this.dist(c)}:{near:this.dist(c)<=2};this.marks.set(c,{...m,...a});return a}
 dig(c){if(this.hours<1||this.dug.has(c))return null;this.hours--;this.dug.add(c);const k=this.what[c];if(k==='coin')this.coins+=2;if(k==='hand')this.lives--;if(k==='key'){this.night++;return{k,done:true,over:false}}
  const dawn=this.hours<1;if(dawn)this.lives--;return{k,dawn,done:dawn,over:this.lives<=0}}
 /** every grave that fits what the crows said */
 fits(){return[...Array(this.n).keys()].filter(k=>!this.dug.has(k)&&[...this.marks].every(([c,m])=>(m.d==null||this.dist(c,k)===m.d)&&(m.near==null||this.dist(c,k)<=2===m.near)))}}
