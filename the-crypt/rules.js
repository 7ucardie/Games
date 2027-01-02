// All rules of The Crypt, free of any drawing: what falls, how it turns, what is buried, what breaks and what comes down after it.
// The grave is W wide and H high; x goes right and y goes up. Everything that lies in it is a thing: one or more squares that hang together.
export const W=8,H=15;
/** of = what it is made of; c = its squares; set = which part of a skeleton it is; flip = it comes in two kinds, left and right */
export const KIND={
 skull:{of:'bone',c:[[0,0]],set:'skull'},
 bone:{of:'bone',c:[[0,0],[1,0]]},
 arm:{of:'bone',c:[[0,0],[1,0],[0,1]],set:'arm'},
 ribs:{of:'bone',c:[[0,0],[1,0],[0,1],[1,1]],set:'ribs'},
 leg:{of:'bone',c:[[0,0],[0,1],[0,2],[1,0]],set:'leg',flip:1},
 spine:{of:'bone',c:[[0,0],[0,1],[1,1],[1,2]],set:'spine',flip:1},
 coffin:{of:'wood',c:[[0,0],[1,0],[2,0]]},
 count:{of:'wood',c:[[0,0],[1,0],[2,0],[3,0]]},
 stone:{of:'stone',c:[[0,0],[1,0],[2,0],[1,1]]},
 trough:{of:'stone',c:[[0,0],[1,0],[2,0],[0,1],[2,1]]},
 cross:{of:'stone',c:[[1,0],[0,1],[1,1],[2,1],[1,2]]}};
/** a whole skeleton: how many of each part */
export const WHOLE={skull:1,ribs:1,spine:1,arm:2,leg:2};
/* how often each comes: from which level, and how many tickets it has in the hat */
const HAT={skull:[1,5],bone:[1,8],arm:[1,9],ribs:[1,8],leg:[1,10],spine:[1,7],coffin:[1,12],count:[2,2],stone:[1,8],trough:[2,5],cross:[4,3]};
export const LEVEL=6/* rows for the next level */,SINK=5/* rows that go down when a level is finished */,WAIT=10/* pieces before a restless coffin opens */;
/** seconds for one square down */
export const pace=l=>Math.max(.075,.95*Math.pow(.845,l-1));
const turned=(c,r,f)=>{let o=c.map(([x,y])=>f?[-x,y]:[x,y]);for(let i=0;i<r;i++)o=o.map(([x,y])=>[y,-x]);const a=Math.min(...o.map(q=>q[0])),b=Math.min(...o.map(q=>q[1]));return o.map(([x,y])=>[x-a,y-b])};
/** squares of a kind after r quarter turns to the right */
export const shape=(k,r=0,f=0)=>turned(KIND[k].c,r&3,f);
const size=c=>[Math.max(...c.map(q=>q[0]))+1,Math.max(...c.map(q=>q[1]))+1];
export class Crypt{
 constructor(seed=Date.now()%2147483646+1,o={}){this.s=seed;this.id=0;this.things=[];this.grid=Array.from({length:H+5},()=>Array(W).fill(null));this.level=this.first=o.level||1;this.rows=0;this.score=0;this.part={};this.whole=0;this.kept=null;this.mayKeep=true;this.ev=[];this.over=false;this.n=0;this.hat=[];this.next=[this.draw(),this.draw(),this.draw()];this.come()}
 R(){return(this.s=this.s*16807%2147483647)/2147483647}
 /** out of a hat that is filled again when it is empty, so that nothing stays away for long */
 draw(){if(!this.hat.length){const l=[];for(const k in HAT)if(this.level>=HAT[k][0])for(let i=0;i<HAT[k][1];i++)l.push(k);for(let i=l.length-1;i>0;i--){const j=this.R()*(i+1)|0;[l[i],l[j]]=[l[j],l[i]]}this.hat=l.slice(0,22)}const k=this.hat.pop();return{k,f:KIND[k].flip?this.R()<.5?1:0:0,wild:k==='coffin'&&this.level>2&&this.R()<.34?1:0}}
 /** the next one comes in at the top */
 come(q=this.next.shift()){while(this.next.length<3)this.next.push(this.draw());const c=shape(q.k,0,q.f),[w]=size(c);this.now={...q,r:0,x:(W-w)>>1,y:H};/* as low as it can be and still just out of sight, then it sinks in */this.soft=0;this.slow=0;this.n++;this.ev.push({k:'come',q:this.now});if(!this.fits(this.now)){this.over=true;this.ev.push({k:'over'})}}
 cells(q=this.now){return shape(q.k,q.r,q.f).map(([x,y])=>[x+q.x,y+q.y])}
 free(x,y){return x>=0&&x<W&&y>=0&&(y>=H+5||!this.grid[y][x])}
 fits(q){return this.cells(q).every(([x,y])=>this.free(x,y))}
 try(d){const q={...this.now,...d};if(!this.fits(q))return false;this.now=q;return true}
 move(d){if(this.over||!this.now)return false;const ok=this.try({x:this.now.x+d});if(ok){this.ev.push({k:'move'});this.rest()}return ok}
 /** turns around its middle; at a wall or a neighbour it shifts a little */
 turn(d=1){if(this.over||!this.now)return false;const q=this.now,r=(q.r+d+4)&3,[w]=size(shape(q.k,q.r,q.f)),[w2]=size(shape(q.k,r,q.f)),x=Math.round(q.x+(w-w2)/2-.01*d),y=q.y;for(const[a,b]of[[0,0],[-1,0],[1,0],[0,1],[-2,0],[2,0],[0,2]])if(this.try({r,x:x+a,y:y+b})){this.ev.push({k:'turn'});this.rest();return true}this.ev.push({k:'stuck'});return false}
 /** a move or a turn gives you a little more time before it lies still, but not for ever */
 rest(){if(this.slow>0&&this.soft<12){this.slow=0;this.soft++}}
 lands(){return!this.fits({...this.now,y:this.now.y-1})}
 /** where it would end up */
 ghost(){const q={...this.now};while(this.fits({...q,y:q.y-1}))q.y--;return q}
 down(){if(this.over||!this.now)return false;const ok=this.try({y:this.now.y-1});if(ok)this.soft=0;return ok}
 drop(){if(this.over||!this.now)return;const y=this.now.y;this.now=this.ghost();const n=y-this.now.y;this.score+=n*2;this.ev.push({k:'drop',n});this.lay()}
 /** one waits in the niche for later */
 keep(){if(this.over||!this.now||!this.mayKeep)return false;const q=this.now,o=this.kept;this.kept={k:q.k,f:q.f,wild:q.wild};this.now=null;this.ev.push({k:'keep'});this.come(o||undefined);this.mayKeep=false;return true}
 put(t){for(const[x,y]of t.c)if(y<H+5)this.grid[y][x]=t}lift(t){for(const[x,y]of t.c)if(y<H+5&&this.grid[y][x]===t)this.grid[y][x]=null}
 /** it lies still now */
 lay(){const q=this.now,t={id:++this.id,k:q.k,of:KIND[q.k].of,r:q.r,f:q.f,x:q.x,y:q.y,c:this.cells(),wild:q.wild?WAIT:0,whole:true};this.now=null;this.things.push(t);this.put(t);this.mayKeep=true;this.ev.push({k:'lay',t,at:{...t}});/* at: how it lies right now, because a moment later it may have been pushed up */let chain=0;const l=this.level;while(this.bury(++chain))this.settle();if(this.level>l)this.sink();
  /* whoever cannot sleep gets more restless with every piece */for(const w of this.things)if(w.wild&&w!==t&&--w.wild===0){w.woke=true;this.ev.push({k:'wake',t:w});this.rise()}
  if(this.things.some(o=>o.c.some(([,y])=>y>=H))){this.over=true;this.ev.push({k:'over'});return}this.come()}
 /** full rows go under; what sticks out of them breaks */
 bury(chain){const full=[],rest=[];for(let y=0;y<H+5;y++)if(this.grid[y].every(Boolean))full.push(y);if(!full.length)return false;const hit=new Set(full.flatMap(y=>this.grid[y])),gone=[];for(const t of hit){this.lift(t);this.things.splice(this.things.indexOf(t),1);const set=KIND[t.k]?.set,left=t.c.filter(([,y])=>!full.includes(y));gone.push(t);if(set&&t.whole){/* a part counts as soon as it goes under the ground */this.part[set]=Math.min(WHOLE[set],(this.part[set]||0)+1)}for(const[x,y]of left){const o={id:++this.id,k:'rubble',of:t.of,r:0,f:0,x,y,c:[[x,y]],wild:0,whole:false,seed:this.id};this.things.push(o);this.put(o);rest.push({t:o,x,y})}}
  const n=full.length,pts=[0,100,260,480,760,1100][Math.min(5,n)]*this.level*chain;this.score+=pts;this.rows+=n;const l=this.level;this.level=this.first+Math.floor(this.rows/LEVEL);this.ev.push({k:'bury',rows:full,gone,rest,n,chain,pts});if(this.level>l)this.ev.push({k:'level',l:this.level});
  const c=gone.find(t=>t.k==='count'&&t.whole&&t.c.every(([,y])=>full.includes(y)));if(c){this.score+=500*this.level;this.ev.push({k:'sleep',t:c,pts:500*this.level})}
  this.complete();return true}
 /** a whole skeleton under the ground? */
 complete(){if(Object.keys(WHOLE).every(k=>(this.part[k]||0)>=WHOLE[k])){this.part={};this.whole++;const p=1500+500*this.whole;this.score+=p;this.ev.push({k:'whole',pts:p})}}
 /** the end of a level: the floor opens, and the lowest rows go down with it. Whatever sticks out above them breaks off; the rest sinks along */
 sink(n=SINK){const gone=[],broken=[],rest=[];for(const t of[...this.things])if(t.c.some(([,y])=>y<n)){this.lift(t);this.things.splice(this.things.indexOf(t),1);const left=t.c.filter(([,y])=>y>=n),set=KIND[t.k]?.set;(left.length?broken:gone).push(t);if(set&&t.whole)this.part[set]=Math.min(WHOLE[set],(this.part[set]||0)+1);for(const[x,y]of left){const o={id:++this.id,k:'rubble',of:t.of,r:0,f:0,x,y,c:[[x,y]],wild:0,whole:false,seed:this.id};this.things.push(o);this.put(o);rest.push({t:o,x,y})}}
  for(const t of this.things){t.c=t.c.map(([x,y])=>[x,y-n]);t.y-=n}this.grid=this.grid.slice(n);while(this.grid.length<H+5)this.grid.push(Array(W).fill(null));this.ev.push({k:'sink',n,gone,broken,rest,l:this.level,empty:!this.things.length});this.complete();this.settle()}
 /** everything that hangs in the air comes down, piece by piece */
 settle(){let any=true;const from=new Map();while(any){any=false;for(const t of[...this.things].sort((a,b)=>Math.min(...a.c.map(q=>q[1]))-Math.min(...b.c.map(q=>q[1])))){let n=0;this.lift(t);while(t.c.every(([x,y])=>this.free(x,y-1))){t.c=t.c.map(([x,y])=>[x,y-1]);t.y--;n++}this.put(t);if(n){from.set(t,(from.get(t)||0)+n);any=true}}}if(from.size)this.ev.push({k:'fall',l:[...from].map(([t,n])=>({t,n}))})}
 /** a row of rubble pushes everything up, with one hole in it */
 rise(){const gap=this.R()*W|0;for(const t of this.things){t.c=t.c.map(([x,y])=>[x,y+1]);t.y++}this.grid.unshift(Array(W).fill(null));this.grid.length=H+5;const l=[];for(let x=0;x<W;x++)if(x!==gap){const o={id:++this.id,k:'rubble',of:'stone',r:0,f:0,x,y:0,c:[[x,0]],wild:0,whole:false,seed:this.id};this.things.push(o);this.grid[0][x]=o;l.push(o)}this.ev.push({k:'rise',l})}
 /** time goes by. fast = you push it down */
 tick(dt,fast){if(this.over||!this.now)return;if(this.lands()){this.slow+=dt;if(this.slow>=.5)this.lay();return}this.slow=0;this.t=(this.t||0)+dt;const p=fast?Math.min(.05,pace(this.level)):pace(this.level);while(this.t>=p&&this.now&&!this.lands()){this.t-=p;this.down();if(fast)this.score+=1}if(this.now&&this.lands())this.t=0}}
