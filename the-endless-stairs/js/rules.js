// The rules, free of any drawing. A snapping sound always means rotten; a creak only means old.
export const RULES={lives:3,turn:18,rise:.19,test:.42,step:.6,jump:.85,candleEvery:14,candleAt:10,relight:.45};
export const rottenChance=n=>n<4?0:Math.min(.44,.16+n*.0022);      // chance that a step is rotten
export const showsRot=n=>Math.max(.25,.8-n*.006);                  // chance that a rotten step also looks rotten
export const looksBad=n=>Math.min(.5,.12+n*.003);                  // chance that a sound step looks rotten anyway
export const candleLife=n=>Math.max(8,40-n*.17);                  // seconds one candle lasts at this depth
export const darkTime=n=>Math.max(3,9-n*.03);                      // seconds in the dark before it reaches you
/** endless staircase, generated on demand; never two rotten steps in a row, so there is always a way down */
export class Stairs{
 constructor(rng=Math.random){this.rng=rng;this.s=[]}
 get(n){if(n<0)return{rotten:false,wear:.1,creak:false,seed:(n*7919%97+97)%97/97,broken:false,heard:null};while(this.s.length<=n)this.make(this.s.length);return this.s[n]}
 make(n){const r=this.rng,prev=this.s[n-1],candle=n%RULES.candleEvery===RULES.candleAt,rotten=!candle&&!prev?.rotten&&r()<rottenChance(n),bad=rotten?r()<showsRot(n):r()<looksBad(n);
  this.s.push({rotten,candle,taken:false,wear:bad?.6+r()*.4:r()*.28,creak:!rotten&&(bad?r()<.75:r()<.25),seed:r(),broken:false,heard:null})}
}
/** one run: position, lives, candle. Every method returns what happened, the caller shows it. */
export class Run{
 constructor(rng){this.stairs=new Stairs(rng);this.n=0;this.lives=RULES.lives;this.candle=1;this.dark=0;this.tests=0;this.over=false}
 test(d){const s=this.stairs.get(this.n+d);this.tests++;return s.heard=s.rotten?'crack':s.creak?'creak':'solid'}
 move(d){const t=this.n+d,s=this.stairs.get(t);if(!s.rotten){this.n=t;return{ok:true,n:t,candles:this.collect()}}
  s.broken=true;this.lives--;if(this.lives<=0){this.over=true;return{ok:false,n:t,dead:true}}this.n=t+1;return{ok:false,n:t,to:t+1,candles:this.collect()}}
 collect(){let k=0;for(let i=Math.max(0,this.n-3);i<=this.n;i++){const s=this.stairs.get(i);if(s.candle&&!s.taken){s.taken=true;k++}}if(k){this.candle=1;this.dark=0}return k}
 /** returns 'dark' when the flame dies, 'caught' when the dark takes a life, 'dead' for the last one */
 tick(dt){if(this.over)return null;if(this.candle>0){this.candle=Math.max(0,this.candle-dt/candleLife(this.n));return this.candle===0?'dark':null}
  this.dark+=dt;if(this.dark<darkTime(this.n))return null;this.dark=0;this.lives--;if(this.lives<=0){this.over=true;return'dead'}this.candle=RULES.relight;return'caught'}
}
