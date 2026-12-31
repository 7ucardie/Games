// The rules, free of any drawing. Every round exactly one thing changes, and it stays changed.
const POOL=[['flip','swap','shut'],['mirror','iris','frame','swap','tilt','shut'],['look','size','drop','tilt','mirror','iris','swap']];
export class Game{constructor(r=Math.random){this.r=r;this.round=0;this.lives=3;this.s=[0,1,2,3,4].map(i=>({slot:i,flip:false,mirror:false,shut:false,frame:false,look:false,iris:0,tilt:0,size:false,drop:false}))}
 get tier(){return this.round<3?0:this.round<8?1:2}
 get study(){return Math.max(2.2,5-this.round*.22)}
 get time(){return Math.max(3,8-this.round*.3)}
 next(){const t=this.tier,p=POOL[t],k=p[this.r()*p.length|0],i=this.r()*5|0,s=this.s[i];let j=null;
  if(k==='swap'){do j=this.r()*5|0;while(j===i);[s.slot,this.s[j].slot]=[this.s[j].slot,s.slot]}
  else if(k==='iris')s.iris=(s.iris+1+(this.r()*2|0))%3;
  else if(k==='tilt'){const a=t>1?.07:.17;s.tilt=s.tilt?0:this.r()<.5?-a:a}
  else s[k]=!s[k];
  return this.last={k,i,j,on:k==='tilt'?!!s.tilt:!!s[k]}}
 /** i = the portrait you point at, or null when time ran out */
 answer(i){const c=this.last,ok=i!==null&&(i===c.i||i===c.j);if(ok)this.round++;else this.lives--;return{ok,over:this.lives<=0}}}
const SAY={flip:['is hanging upside down','is the right way up again'],shut:['closed both eyes','opened both eyes'],mirror:['is facing the other way','is facing the other way'],frame:['has a tarnished frame','has a polished frame again'],tilt:['hangs crooked','hangs straight again'],look:['is looking away from you','is looking at you again'],size:['has shrunk','has grown back'],drop:['hangs lower','hangs higher again'],iris:['has different eyes','has different eyes']};
export const tell=(c,names)=>c.k==='swap'?`${names[c.i]} and ${names[c.j]} changed places.`:`${names[c.i]} ${SAY[c.k][c.on?0:1]}.`;
