// The Crypt: what you do and what you see and hear about it. rules.js decides what happens, stage.js moves everything.
import {open,G,$,el,btn,say,save,ask,calm,clamp} from '../shared/shell.js';
import {stage,ink,C,NICHE} from './stage.js';
import {hear,tune,air,fetchAll,fetchVoice,warmUp,speak,deeper} from './sounds.js';
import {ALL} from './scare.js';
import {V,T} from './look.js';
import {Crypt} from './rules.js';
let K=null,S,queue=[],wait=0,fell=0,from=null,want=[],paused=false,over=false,fast=false,held=null,shown=0,told=new Set(),hurry=1,full=false,beat=0,from0=1,rest=null;
const touch=matchMedia('(pointer:coarse)').matches,num=n=>Math.round(n).toLocaleString('en-US'),B=document.body;
const busy=()=>queue.length>0||wait>0,live=()=>K&&!paused&&!over,flush=()=>{queue.push(...K.ev);K.ev.length=0};
/** something you do: right away, or as soon as the dust has settled */
function act(k,...a){if(!live())return;if(busy()){want.push({k,a,t:G.time});if(want.length>4)want.shift();return}K[k](...a);flush();while(queue.length&&wait<=0)wait+=play(queue.shift())}
// ---------- what the rules report, one thing at a time ----------
const ROWS=['','Buried','Two at once','Three at once','Four at once','A mass grave'];
function play(e){switch(e.k){
 case'move':case'turn':case'stuck':hear(e.k,{x:K.now?.x??4});return 0;
 case'come':S.count();S.come(e.q,K.next,from);from=null;drag&&anchor();return 0;
 case'drop':fell=e.n;return S.drop(queue[0].at,e.n);
 case'lay':S.lay(e.t,fell,e.at);fell=0;if(e.t.wild)speak('restless');return .03;
 case'keep':from=S.fromNiche();S.toNiche();return 0;
 case'bury':{const w=S.bury(e);hear('bury',{n:e.n,chain:e.chain});pop((e.n>1||e.chain<2?ROWS[Math.min(5,e.n)]:'And another')+(e.chain>1?` ×${e.chain}`:''),e.pts,(Math.min(...e.rows)+Math.max(...e.rows)+1)/2);if(e.n>3)speak('four');else if(e.n>1)speak('two');parts();return w}
 case'fall':return S.fall(e.l);
 case'rise':hear('rise');return S.rise(e.l);
 case'wake':hear('wake');pop('He was not asleep',0,11);speak('woke');return S.wake(e.t);
 case'sleep':pop('The Count sleeps',e.pts,9);speak('count');return 0;
 case'whole':hear('whole');pop('Rest in peace',e.pts,9,'big');speak('whole');parts();return S.whole();
 case'level':return 0;/* what you see of it comes with 'sink' */
 case'sink':return under(e);
 case'over':lose();return 0}return 0}
// ---------- a level is over ----------
/** who comes to scare you, if anybody does: never after the first level, always after the second, and never twice in a row. They take turns, so that you meet all four */
const scary=()=>save.data().scares!==false&&!calm,nextOne=()=>ALL[(save.data().met||0)%ALL.length];let since=0;
function somebody(l){const n=l-from0;if(!scary()||n<2){since++;return null}const first=!save.data().met;if(first||since>1&&Math.random()<[0,0,.45,.6,.75][Math.min(4,since)]){const k=nextOne();if(!S.who.has(k))return null;since=0;save.store({...save.data(),met:(save.data().met||0)+1});return k}since++;return null}
/** the bell, the dark, the floor that opens, perhaps somebody, and then the candles of the next level */
function under(e){const k=somebody(e.l),d=deeper(e.l,k);tune.hush(true);air.level(2.2);B.classList.add('dark');/* before somebody comes it is very, very quiet */S.after(2.5,()=>air.level(k?.2:1.3));const s=S.sink(e,k,()=>{B.classList.remove('dark');stat();parts();tune.pace(e.l);tune.hush(false);air.level(1);title(e.l,d.text);S.after(.45,d.say);if(scary()&&!calm)S.who.ready(nextOne())});return s}
/** how deep you are now, in the colour of the candles */
function title(l,t){const d=el('div',{className:'floor'},el('b',{textContent:'Level '+l}),el('span',{textContent:t}));d.style.setProperty('--c',ink(l));document.querySelector('.floor')?.remove();B.append(d);setTimeout(()=>d.remove(),4200)}
/** words that rise from a place in the grave */
function pop(t,pts,y,kind=''){const[x,h]=G.screen(V(0,y*C,0)),d=el('div',{className:'pop '+kind},el('b',{textContent:t}),pts?el('span',{textContent:'+'+num(pts)}):null);d.style.left=x+'px';d.style.top=clamp(h,120,innerHeight-90)+'px';B.append(d);pops.push({d,t:0})}
const pops=[],rise=dt=>{for(let i=pops.length-1;i>=0;i--){const p=pops[i],q=(p.t+=dt)/1.9;if(q>=1){p.d.remove();pops.splice(i,1);continue}const up=calm?0:18*Math.min(1,q*6)+95*Math.max(0,q-.16)**1.5,s=calm?1:q<.14?.7+2.6*q:q<.24?1.064-.64*(q-.14):1;p.d.style.opacity=Math.min(1,q*8)*Math.min(1,(1-q)*3.2);p.d.style.transform=`translate(-50%,-50%) translateY(${-up}px) scale(${s})`}};
// ---------- the bar at the top ----------
const BODY='<svg viewBox="0 0 40 46" aria-hidden="true"><g data-k="skull"><circle cx="20" cy="6.5" r="5"/><path d="M17.5 10h5v3h-5z"/></g><g data-k="spine"><path d="M18.9 13.5h2.2v15h-2.2z"/></g><g data-k="ribs" class="l"><path d="M19 16q-6 0-6.5 4M19 19q-6 0-6 4M19 22q-5 0-5 3.5M21 16q6 0 6.5 4M21 19q6 0 6 4M21 22q5 0 5 3.5"/></g><g data-k="arm" class="l"><path d="M12.5 15L7.5 22L4.5 30M4.5 30l-1.5 3M4.5 30l1 3"/></g><g data-k="arm" class="l"><path d="M27.5 15L32.5 22L35.5 30M35.5 30l1.5 3M35.5 30l-1 3"/></g><g data-k="leg" class="l"><path d="M18 29L15 36L14.5 43.5H10.5"/></g><g data-k="leg" class="l"><path d="M22 29L25 36L25.5 43.5H29.5"/></g></svg>';
let figure,score,level;
function bar(){figure=el('span',{className:'whole'});figure.innerHTML=BODY;figure.setAttribute('role','img');score=el('b',{textContent:'0'});level=el('span',{className:'lev'});$('stat').replaceChildren(score,level,figure)}
function stat(){level.textContent='Level '+K.level}
function parts(){const n={};let got=0;figure.querySelectorAll('g').forEach(g=>{const k=g.dataset.k,i=n[k]=(n[k]||0)+1,on=(K.part[k]||0)>=i;got+=on;if(on&&!g.classList.contains('got'))g.classList.add('new');g.classList.toggle('got',on)});figure.setAttribute('aria-label',`${got} of 7 parts of a skeleton buried`)}
// ---------- begin, pause, lose ----------
function start(){hurry=1;K=new Crypt(undefined,{level:from0});queue=[];want=[];wait=0;fell=0;from=null;over=paused=false;shown=0;held=null;full=false;since=0;air.level(1);B.classList.remove('dark');document.querySelector('.floor')?.remove();S.reset();bar();stat();parts();S.tint(K.level);view();flush();warmUp();tune.start();tune.pace(K.level);if(scary())S.who.ready(nextOne());if(!told.has('how')){told.add('how');say(touch?'Slide to move, tap to turn, flick down to drop.':'Arrows or mouse to move, up or click to turn, space to drop.','',5)}setTimeout(()=>speak('start'),900)}
function card(h,...k){const d=el('div',{},el('h2',{textContent:h}),...k),w=el('div',{id:'over'},d);w.setAttribute('role','dialog');w.setAttribute('aria-label',h);B.append(w);d.querySelector('.main')?.focus({preventScroll:true});return w}
const fright=v=>save.store({...save.data(),scares:v});
function pause(){if(!live()||$('over'))return;paused=true;held=null;fast=false;tune.hush(true);const shut=()=>{w.remove();paused=false;tune.hush(false)},flip=(t,g,s)=>{const b=btn('',()=>{s(!g());tell()}),tell=()=>{b.textContent=t+(g()?' on':' off');b.setAttribute('aria-pressed',g())};tell();return b};
 const w=card('Paused',el('p',{textContent:touch?'Slide: move. Tap: turn. Flick down: drop. Pull down slowly: faster. Flick up, or tap the niche on the left: keep this one for later.':'Left and right: move. Up or X: turn. Z: turn back. Down: faster. Space: drop. C: keep this one for later. With the mouse: move, click to turn, wheel to drop.'}),el('p',{className:'dim',textContent:`Skulls, ribs, spine, two arms and two legs: bury them all and you have a whole skeleton, for a large bonus. A coffin that rattles has to be buried before its number runs out.`}),el('div',{className:'row fill'},flip('Sound',()=>hear.on(),v=>hear.set(v)),flip('Music',()=>tune.on(),v=>tune.set(v)),calm?null:flip('Scares',scary,fright)),el('div',{className:'row fill'},btn('Play on',shut,{className:'main'})),el('div',{className:'row fill'},btn('Start again',()=>{w.remove();start()}),el('a',{className:'btn',href:'../#hall',textContent:'Back to the house'})))}
function lose(){over=true;tune.stop();hear('over');S.end();speak('over');const best=save.get(),d=save.data(),k=K;save.set(k.score);save.store({...d,rows:Math.max(d.rows||0,k.rows),level:Math.max(d.level||0,k.level),whole:(d.whole||0)+k.whole});setTimeout(async()=>{if(K!==k)return;const i=await ask('The crypt is full',`${num(k.score)} points${k.score>best?', a new record':''}.\n${k.rows} ${k.rows===1?'row':'rows'} buried, level ${k.level}${k.whole?`, ${k.whole} whole ${k.whole===1?'skeleton':'skeletons'}`:''}.${k.score>best?'':`\n\nYour best is ${num(best)}.`}`,'Play again','Back to the house');if(i)location.href='../#hall';else start()},calm?1500:4200)}
// ---------- your hands ----------
const plane=()=>{const a=G.screen(V(-2,3,-.05)),b=G.screen(V(2,3,-.05));return{x0:a[0],cell:(b[0]-a[0])/8}},KEYS={ArrowLeft:-1,KeyA:-1,ArrowRight:1,KeyD:1};
let drag=null,mouse=null,lastWheel=0;
const anchor=()=>{if(drag){drag.x0=drag.x;drag.y0=drag.y;drag.col=K.now?K.now.x:4;drag.sunk=0}};
addEventListener('keydown',e=>{if(!B.classList.contains('playing'))return;if($('over')){if(e.code==='Escape'||e.code==='KeyP')$('over').querySelector('.main')?.click();return}const d=KEYS[e.code];if(d){e.preventDefault();if(e.repeat)return;mouse=rest=null;held={d,t:.17,key:e.code};act('move',d)}else if(e.code==='ArrowDown'||e.code==='KeyS'){e.preventDefault();fast=true}else if(e.repeat)return;else if(e.code==='ArrowUp'||e.code==='KeyX'||e.code==='KeyW'){e.preventDefault();act('turn',1)}else if(e.code==='KeyZ'||e.code==='KeyQ')act('turn',-1);else if(e.code==='Space'||e.code==='Enter'){e.preventDefault();act('drop')}else if(e.code==='KeyC'||e.code.startsWith('Shift'))act('keep');else if(e.code==='KeyP'||e.code==='Escape')pause()});
addEventListener('keyup',e=>{if(held?.key===e.code)held=null;if(e.code==='ArrowDown'||e.code==='KeyS')fast=false});
const inNiche=e=>{const a=G.screen(V(NICHE.keep[0]-.38,NICHE.keep[1]+.75,0)),b=G.screen(V(NICHE.keep[0]+.38,NICHE.keep[1]-.15,0));return e.clientX>a[0]-4&&e.clientX<b[0]+4&&e.clientY>a[1]-4&&e.clientY<b[1]+4};
function down(e){if(!live())return;if(e.pointerType==='mouse'){if(e.button===0)act(inNiche(e)?'keep':'turn',...(inNiche(e)?[]:[1]));else if(e.button===2)act('keep');return}if(drag)return;drag={id:e.pointerId,x:e.clientX,y:e.clientY,t:performance.now(),sx:e.clientX,sy:e.clientY,log:[[performance.now(),e.clientX,e.clientY]],far:0,used:false,niche:inNiche(e)};anchor()}
addEventListener('pointermove',e=>{if(!live())return;if(e.pointerType==='mouse'){/* a nudge against the table does not count as moving */rest??=[e.clientX,e.clientY];if(mouse!==null||Math.hypot(e.clientX-rest[0],e.clientY-rest[1])>14)mouse=e.clientX;return}if(!drag||e.pointerId!==drag.id)return;const n=performance.now();drag.x=e.clientX;drag.y=e.clientY;drag.log.push([n,e.clientX,e.clientY]);while(drag.log.length>2&&n-drag.log[0][0]>90)drag.log.shift();drag.far=Math.max(drag.far,Math.hypot(drag.x-drag.sx,drag.y-drag.sy));if(drag.used)return;
 const[t0,a,b]=drag.log[0],s=Math.max(12,n-t0),dx=drag.x-a,dy=drag.y-b,c=plane().cell;if(Math.abs(dy)>c*.85&&Math.abs(dy)>1.8*Math.abs(dx)&&Math.abs(dy)/s>.85){drag.used=true;act(dy>0?'drop':'keep');return}
 /* pulled down slowly: it sinks along with your thumb */const k=Math.floor((drag.y-drag.y0)/(c*.9));if(k>drag.sunk&&Math.abs(drag.y-drag.y0)>Math.abs(drag.x-drag.x0)*.8&&!busy()){drag.sunk=k;if(K.down())K.score++;flush()}});
const up=e=>{if(!drag||e.pointerId!==drag.id)return;const d=drag;drag=null;if(e.type==='pointercancel'||!live()||d.used)return;if(d.far<12){if(performance.now()-d.t<420)d.niche?act('keep'):act('turn',1);return}
 /* let go while your thumb still moves: that is a flick too */const n=performance.now();while(d.log.length>2&&n-d.log[0][0]>100)d.log.shift();const[t0,a,b]=d.log[0],s=Math.max(16,n-t0),dx=e.clientX-a,dy=e.clientY-b,c=plane().cell;if(Math.abs(dy)/s>.42&&Math.abs(dy)>1.5*Math.abs(dx)&&Math.abs(e.clientY-d.sy)>c)act(dy>0?'drop':'keep')};
addEventListener('pointerup',up);addEventListener('pointercancel',up);if(touch)B.classList.add('touchy');addEventListener('pointerdown',e=>{if(e.pointerType==='touch')B.classList.add('touchy')});addEventListener('contextmenu',e=>{if(B.classList.contains('playing'))e.preventDefault()});
addEventListener('wheel',e=>{if(!live())return;const n=performance.now();if(Math.abs(e.deltaY)>3&&n-lastWheel>320){lastWheel=n;act(e.deltaY>0?'drop':'turn',...(e.deltaY>0?[]:[1]))}else if(n-lastWheel<320)lastWheel=Math.max(lastWheel,n-240)},{passive:true});
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
/** four buttons for thumbs, in the corners beside the grave */
function pads(){const ic={left:'<path d="M15 4L6 12l9 8z"/>',right:'<path d="M9 4l9 8-9 8z"/>',turn:'<path d="M12 5a7 7 0 1 1-6.6 4.7" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/><path d="M13.6 .8L7.6 5l6 4.2z"/>',drop:'<path d="M5 3h14v2.6H5zM12 21l-7-8h4.4V8h5.2v5H19z"/>'},mk=(k,t,f,hold)=>{const b=el('button',{type:'button',className:'pad '+k});b.innerHTML=`<svg viewBox="0 0 24 24" aria-hidden="true">${ic[k]}</svg>`;b.setAttribute('aria-label',t);b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();b.setPointerCapture?.(e.pointerId);b.classList.add('on');hear.wake();f();if(hold)held={d:hold,t:.2,key:b}});const off=()=>{b.classList.remove('on');if(held?.key===b)held=null};b.addEventListener('pointerup',off);b.addEventListener('pointercancel',off);B.append(b)};
 mk('left','Move left',()=>act('move',-1),-1);mk('right','Move right',()=>act('move',1),1);mk('turn','Turn',()=>act('turn',1));mk('drop','Drop',()=>act('drop'))}
function view(){G.look([0,3.76,15.5],[0,3.76,-.2],innerWidth<innerHeight?5.72:8,8.46);S.A.wings(8.46*innerWidth/(innerHeight-64)>6.05)}
/** what lies there before you begin, and a coffin on the ropes that would rather get out */
const HEAP=[['count',0,0,0,0],['ribs',0,0,0,1],['skull',0,0,2,1],['cross',0,0,3,0],['skull',0,0,2,2],['coffin',0,0,0,3],['trough',0,2,3,2],['bone',0,0,6,0],['coffin',0,1,6,1],['ribs',0,0,0,4],['stone',0,0,2,4],['arm',0,1,2,5],['spine',1,0,4,4]];
function heap(){HEAP.forEach(([k,f,r,x,y],id)=>S.lay({k,f,r,x,y,id},0));S.come({k:'coffin',f:0,r:0,x:4,y:9,wild:1},[{k:'leg',f:1},{k:'skull',f:0},{k:'count',f:0}],null,false);G.shake=0}
// ---------- time ----------
function frame(dt){if(!S)return;if(!K||paused){S.frame(paused?0:dt);return}
 if(!over){if(wait>0)wait-=dt;let n=0;while(wait<=0&&queue.length&&n++<40)wait+=play(queue.shift());if(!queue.length&&wait<0)wait=0;
  if(!busy()){while(want.length&&!busy()){const q=want.shift();if(G.time-q.t<.32)act(q.k,...q.a)}
   if(!busy()&&K.now){if(held){held.t-=dt;while(held&&held.t<=0){held.t+=.042;K.move(held.d)}}
    const go=drag&&!drag.used?drag.col+Math.round((drag.x-drag.x0)/(plane().cell*.94)):mouse!==null&&!touch?(()=>{const p=plane(),s=K.cells(),a=Math.min(...s.map(q=>q[0])),b=Math.max(...s.map(q=>q[0]))+1;return Math.round((mouse-p.x0)/p.cell-(b-a)/2)})():null;if(go!==null)for(let i=0;i<8&&K.now.x!==go;i++)if(!K.move(Math.sign(go-K.now.x)))break;
    K.tick(dt*hurry,fast);flush();while(wait<=0&&queue.length)wait+=play(queue.shift())}}
  if(!busy()&&K.now&&S.now)S.follow(K.now,K.ghost());{const h=K.things.reduce((m,t)=>Math.max(m,...t.c.map(q=>q[1]+1)),0);if(h>10&&!full){full=true;speak('high');tune.rush(1.14)}else if(h<9&&full){full=false;tune.rush(1)}if(full&&(beat-=dt)<0){beat=.92;hear('heart');S.alarm()}}if(S.now)S.now.soft=fast}
 if(shown!==K.score){shown+=(K.score-shown)*Math.min(1,dt*9);if(Math.abs(K.score-shown)<.6)shown=K.score;score.textContent=num(shown)}
 rise(dt);air.frame(dt);S.frame(dt)}
open({textures:[],lines:['Counting the bones','Polishing the handles','Somebody lets down a rope'],shaded:true,env:[0,3.5,1.5],envPower:1,play:'Open the crypt',more:()=>{const k=[],n=()=>{b.textContent=scary()?'on':'off';b.setAttribute('aria-pressed',scary())},b=btn('',()=>{fright(!scary());n()});
  /* who got further may begin further down */const l=save.data().level||1,o=[1,4,7,10,15].filter(v=>v<=l);if(o.length>1){const r=el('div',{className:'row deep'},el('span',{textContent:'Begin at level'}),...o.map(v=>btn(String(v),()=>{from0=v;r.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.textContent===String(v)))})));r.children[1].setAttribute('aria-pressed',true);k.push(r)}
  /* and who has a weak heart may say so */if(!calm){n();b.setAttribute('aria-label','Scares');k.push(el('div',{className:'row deep'},el('span',{textContent:'Somebody may jump at you'}),b))}return k.length?el('div',{},...k):null},best:n=>'Best so far: '+num(n),
 async setup(){S=await stage(G,hear);G.scene.background=new T.Color(0,0,0);heap();innerWidth<innerHeight?(G.eye.set(-3.3,2.0,6.6),G.aim.set(.25,1.75,-.3),G.view={w:4.3,h:5.7}):(G.eye.set(3.6,2.1,6.6),G.aim.set(-1.45,2.95,-.3),G.view={w:7,h:5.7})},
 ready(){S.ready();pads();$('mute').hidden=true;const p=btn('',pause,{className:'ic'});p.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>';p.setAttribute('aria-label','Pause');$('mute').before(p);fetchAll();fetchVoice();window.CRYPT={get K(){return K},set K(v){K=v},S,act,play,busy,start,pause,get queue(){return queue},set hurry(v){hurry=v},view,show(){S.reset();K.ev.length=0;queue=[];wait=0;for(const t of K.things){S.lay(t,0)}S.count();if(K.now)S.come(K.now,K.next,null)}};window.SHOW=()=>window.CRYPT.show()},
 start,down,frame});
addEventListener('resize',()=>{if(K)view()});
