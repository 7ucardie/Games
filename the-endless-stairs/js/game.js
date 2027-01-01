// Input, camera, HUD and scares. Rules live in rules.js, the picture in world.js.
import * as T from 'three';
import {Post} from './post.js';
import {U,V,calm,rnd} from './kit.js';
import {Run,RULES,darkTime} from './rules.js';
import {world,at,RISE,STAND,EYE} from './world.js';
import {Snd} from './audio.js';
/* progress is kept per player name, asked at the front door of the house */
const who=(()=>{try{return JSON.parse(localStorage.getItem('haunted-house'))?.player}catch{}})(),mine=k=>who?k+'@'+who:k;
const noteBest=(f,v)=>{try{const b=JSON.parse(localStorage.getItem('haunted-house')),p=b?.players?.[b.player];if(p&&v>(p.best?.[f]||0)){p.best={...p.best,[f]:v};localStorage.setItem('haunted-house',JSON.stringify(b))}}catch{}};
const $=i=>document.getElementById(i),clamp=T.MathUtils.clamp,lerp=T.MathUtils.lerp,small=matchMedia('(pointer:coarse)').matches||Math.min(innerWidth,innerHeight)<500;
const store={get(k,d){try{return localStorage.getItem(mine('the-endless-stairs-'+k))??d}catch{return d}},set(k,v){try{localStorage.setItem(mine('the-endless-stairs-'+k),v)}catch{}}};
let r,cam,post,W,state='MENU',run=new Run(),w=1,h=1,level=2,ratio=1,best=+store.get('best',0)||0,scares=store.get('scares','1')==='1',pause=false;
let cur=0,act=null,look=0,lookTo=0,shake=0,fall=null,flame=1,gust=0,beat=0,nextScare=8,scareI=0,mx=0,my=0,black=0,last=0;
const HOW=[['Toe test','Tap a step once. A knock is safe, a creak is only old, a sharp <b>crack</b> means rotten.'],['Step or skip','Tap the same step again to stand on it. You can reach the next step and the one after it.'],['Your candle','It burns down, faster the deeper you go. Fresh candles hang on the wall. Do not stay in the dark.'],['Three lives','Twice you can still grab the railing. The third time you fall.']];

/* ---------- camera ---------- */
const eye=V(0,0,0),aim=V(0,0,0);
function view(dt,t){const a=cur,e=at(a,STAND,EYE);eye.copy(e);const p=w/h<.8;look+=(lookTo-look)*(1-Math.exp(-dt*5));
 const f=at(a+2.9+look*2,p?1.85:1.72,-.35);aim.copy(f).lerp(at(a+7.5+look*2,.5,-2.6),p?.2:.23);
 if(act){const k=act.t/act.d,s=Math.sin(k*Math.PI);if(act.type==='move'){eye.y+=Math.sin(k*Math.PI*2)*.03-(act.d2>1?.13:.05)*s;eye.addScaledVector(at(a,1).setY(0).normalize(),Math.sin(k*Math.PI)*.05)}if(act.type==='test')eye.y-=.07*s;if(act.type==='slip'){const q=k<.22?(k/.22)**2:k<.55?1:1-(k-.55)/.45,z=q*q*(3-2*q);eye.y-=1.05*z;eye.lerp(V(0,eye.y,0),.2*z);aim.y-=.9*z}}
 if(!calm){eye.y+=Math.sin(t*1.15)*.008;aim.x+=mx*.35;aim.y-=my*.3;const s=shake*.02;eye.add(V(rnd(-s,s),rnd(-s,s),rnd(-s,s)))}
 cam.position.copy(eye);cam.up.set(0,1,0);cam.lookAt(aim);if(fall){cam.rotateZ(fall.t*1.1);cam.rotateX(Math.sin(fall.t*1.7)*.12)}}

/* ---------- playing ---------- */
const busy=()=>state!=='PLAY'||pause||!!act||run.over;
const WORD={solid:'solid',creak:'creaks',crack:'CRACK'};
function test(d){if(busy())return;const n=run.n+d,q=run.test(d);act={type:'test',t:0,d:RULES.test,n,q,hit:false};W.feet('test',n,act.d,run.n)}
function move(d){if(busy())return;W.reach=-99;const from=run.n,o=run.move(d);act={type:'move',t:0,d:d>1?RULES.jump:RULES.step,d2:d,from,to:from+d,o};W.feet('walk',from+d,act.d);lookTo=0;if(d>1)Snd.foot(1.2)}
/** tapping a step: first tap tests it, second tap goes there */
function tapStep(d){if(run.stairs.get(run.n+d).heard)move(d);else test(d)}
function land(a){const o=a.o;if(o.ok){cur=o.n;W.puff(at(o.n,STAND,.03),a.d2>1?7:3,.5,.2);if(a.d2>1)shake=Math.max(shake,2);passed(o);return}
 Snd.snap();W.chips(o.n,34);shake=13;W.dip(o.n,0);if(o.dead){fall={t:0,y:0,from:o.n};state='FALL';act=null;Snd.fall();Snd.shriek();W.showHand=false;W.feet();return}
 Snd.grab();say('You caught the railing.','bad');act={type:'slip',t:0,d:1.75,from:o.n,to:o.to,o};W.feet();hud()}
function passed(o){if(o.candles){Snd.light();flame=1;say('A fresh candle.','good')}W.watch(null);W.reach=run.n;W.place(run,cur);hud();tags();if(run.n>=nextScare)scare()}
/* ---------- scares ---------- */
function scare(){nextScare=run.n+Math.round(rnd(8,17));if(!scares)return;const near=W.pics.filter(g=>g.visible&&g.userData.n>=run.n+1&&g.userData.n<=run.n+6)[0],kinds=near?['lunge','lunge','bats','fall','gust','bulge']:['bats','fall','gust','bulge','whisper'];let k=kinds[Math.random()*kinds.length|0];if(scareI===0)k=near?'lunge':'fall';scareI++;doScare(k,near)}
function doScare(k,near){if(k==='lunge'&&near){W.lunge(near);setTimeout(()=>{Snd.shriek();shake=9},150)}else if(k==='bulge'){W.bulge(run.n+4);Snd.groan(.5)}else if(k==='bats'){W.bats();Snd.bats();shake=4}else if(k==='fall'){W.fall(Math.random()*4|0);Snd.whoosh();if(run.n<60)Snd.crash(.55,2.6)}else if(k==='gust'){gust=1.7;Snd.out_()}else Snd.whisper(Math.random()<.5?-.8:.8)}

/* ---------- screen ---------- */
let sayT;function say(t,c=''){$('msg').textContent=t;$('msg').className='on '+c;clearTimeout(sayT);sayT=setTimeout(()=>$('msg').className='',1900)}
function hud(){$('depth').textContent=run.n;$('metres').textContent=(run.n*RISE).toFixed(1)+' m down';document.querySelectorAll('#lives i').forEach((e,i)=>e.className=i<run.lives?'':'gone');$('lives').setAttribute('aria-label',run.lives+' lives left')}
function tags(){for(const d of[1,2]){const s=run.stairs.get(run.n+d),e=$('t'+d);e.textContent=s.heard?WORD[s.heard]:'';e.className='tag '+(s.heard||'')}}
function project(n,rr,y){const p=at(n,rr,y).project(cam);return[(p.x+1)*w/2,(1-p.y)*h/2,p.z<1]}
function show(html,go){$('ov').innerHTML=html;$('ov').className='on';const b=$('go'),t=performance.now();b.onclick=()=>{if(performance.now()-t<400)return;Snd.start();go()};b.focus({preventScroll:true});const c=$('scares');if(c)c.onchange=()=>{scares=c.checked;store.set('scares',scares?'1':'0')}}
function hide(){$('ov').className='';$('ov').innerHTML='';document.activeElement?.blur?.()}
const how=()=>'<ul>'+HOW.map(([a,b])=>`<li><b>${a}.</b> ${b}</li>`).join('')+'</ul>',opt=()=>`<label><input type="checkbox" id="scares"${scares?' checked':''}> Jump scares</label>`;
function menu(){state='MENU';W.reach=-99;document.body.dataset.state='MENU';show(`<div class="card"><h1>The Endless Stairs</h1><p class="lead">Can you make your way down?</p>${how()}<div class="row"><button id="go" class="go">Go down</button>${opt()}</div><p class="small">${best?'Deepest so far: '+best+' steps.':'Best with sound. Turn off silent mode on your phone.'}</p><p class="small"><a href="../#hall">Back to the haunted house</a></p></div>`,start)}
function start(){run=new Run();cur=0;act=null;fall=null;flame=1;gust=0;black=0;shake=0;look=lookTo=0;nextScare=Math.round(rnd(6,10));scareI=0;pause=false;W.showHand=true;W.watch(null);W.feet('stand',0);W.place(run,0);state='PLAY';W.reach=0;W.place(run,0);document.body.dataset.state='PLAY';hide();hud();tags();Snd.light();say('Tap a step to test it with your toe.')}
function over(){state='OVER';document.body.dataset.state='OVER';const n=run.n,rec=n>best;if(rec){best=n;store.set('best',best);noteBest('the-endless-stairs',best)}Snd.crash(1);show(`<div class="card end"><h1>You fell.</h1><p class="big">${n} <span>steps down</span></p><p class="lead">${(n*RISE).toFixed(1)} metres. ${rec?'Your deepest yet.':'Your deepest: '+best+' steps.'} The bottom was still nowhere in sight.</p><div class="row"><button id="go" class="go">Try again</button>${opt()}</div><p class="small"><a href="../#hall">Back to the haunted house</a></p></div>`,start)}
function setPause(v){if(state!=='PLAY'||v===pause)return;pause=v;if(v)show(`<div class="card"><h1>Paused</h1>${how()}<div class="row"><button id="go" class="go">Continue</button>${opt()}</div><p class="small"><a href="../#hall">Back to the haunted house</a></p></div>`,()=>setPause(false));else hide()}

/* ---------- input ---------- */
let drag=null;const G=$('gl');
/** which of the two steps in reach did you tap? */
function pick(x,y){let b=0,m=1e9;for(const d of[1,2]){const[X,Y,ok]=project(run.n+d,STAND-.05,.02),q=Math.hypot((X-x)*.75,Y-y);if(ok&&q<m){m=q;b=d}}return m<Math.min(w,h)*.3?b:0}
G.addEventListener('pointerdown',e=>{Snd.start();drag={x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY}});
addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){mx=e.clientX/w-.5;my=e.clientY/h-.5}if(drag){lookTo=clamp(lookTo+(e.clientX-drag.x)*-.006,-1.6,1.6);drag.x=e.clientX}});
addEventListener('pointerup',e=>{if(!drag)return;const tap=Math.hypot(e.clientX-drag.x0,e.clientY-drag.y0)<12;drag=null;if(tap){const d=pick(e.clientX,e.clientY);if(d&&!busy())tapStep(d)}});addEventListener('pointercancel',()=>drag=null);
for(const[id,f]of[['b1',()=>test(1)],['b2',()=>move(1)],['b3',()=>test(2)],['b4',()=>move(2)]])$(id).addEventListener('click',()=>{Snd.start();f()});
document.addEventListener('click',()=>Snd.start(),true);
addEventListener('keydown',e=>{if(e.repeat)return;const k=e.key.toLowerCase();if(k==='m')return mute();if(k==='p'||k==='escape')return setPause(!pause);if(state!=='PLAY'||pause)return;const f={' ':()=>test(1),q:()=>test(1),e:()=>test(2),arrowdown:()=>move(1),s:()=>move(1),arrowright:()=>move(2),d:()=>move(2)}[k];if(f){e.preventDefault();document.activeElement?.blur?.();f()}});
function mute(){Snd.start();Snd.set(!Snd.on);$('snd').setAttribute('aria-pressed',Snd.on)}$('snd').onclick=mute;$('pau').onclick=()=>setPause(true);document.addEventListener('visibilitychange',()=>{if(document.hidden)setPause(true)});

/* ---------- size and quality ---------- */
function size(){w=innerWidth;h=innerHeight;cam.fov=w/h<.8?80:68;cam.aspect=w/h;cam.updateProjectionMatrix();const d=Math.min(devicePixelRatio||1,[.75,small?1.6:1,1.4,1.5][level])*ratio;r.setPixelRatio(d);r.setSize(w,h);post.size(w*d|0,h*d|0,level);W.resize(h*d/(2*Math.tan(cam.fov*Math.PI/360)))}
function quality(q){level=q;W.quality(q);size()}
let slow=0,seen=0;function adapt(ms){if(document.hidden||ms>400||++seen<90)return;slow+=(ms-slow)*.04;if(slow<27)return;slow=14;seen=0;if(level>0)quality(level-1);else if(ratio>.6){ratio-=.15;size()}}

/* ---------- loop ---------- */
function step(dt){
 if(state==='MENU'){cur+=dt*.55;W.place(run,cur);flame=.9;return}
 if(pause||state==='OVER')return;
 if(state==='FALL'){fall.t+=dt;const v=1.5+fall.t*7;fall.y+=v*dt;cur=fall.from+fall.y/RISE;W.place(run,cur);flame=Math.max(0,flame-dt*2);black=clamp((fall.t-1.9)/.8,0,1);if(fall.t>2.8)over();return}
 const ev=run.tick(dt);flame+=((run.candle>0?.25+.75*Math.min(1,run.candle*1.8):0)-flame)*Math.min(1,dt*4);if(gust>0){gust-=dt;flame=Math.min(flame,.03+.1*Math.abs(Math.sin(gust*9)))}
 if(ev==='dark'){Snd.out_();say('Your candle is out. Something is coming down.','bad')}
 if(run.candle===0&&!run.over){const k=run.dark/darkTime(run.n);W.watch(run.n-1-Math.ceil((1-k)*4)+(k>.5?4:3));beat-=dt;if(beat<0){Snd.heart(.6+k*.6);beat=1-.55*k}}else if(run.candle<.25){beat-=dt;if(beat<0){Snd.heart(.45);beat=1.1}}
 if(ev==='caught'){Snd.shriek();Snd.light();shake=12;W.watch(null);W.bulge(run.n+2);say('It touched you. You light the last stub.','bad');hud()}
 if(ev==='dead'){Snd.shriek();fall={t:0,y:0,from:run.n};state='FALL';act=null;Snd.fall();W.showHand=false;W.feet();hud();return}
 if(act){const a=act;a.t+=dt;const k=Math.min(1,a.t/a.d);
  if(a.type==='test'){if(!a.snd&&a.t>=.42*a.d-Snd.delay){a.snd=true;Snd[a.q]()}if(k>.42&&!a.hit){a.hit=true;if(a.q==='crack'){W.puff(at(a.n,STAND,-.12),12,.7,.2);W.chips(a.n,3);shake=Math.max(shake,2)}else W.puff(at(a.n,STAND,.01),a.q==='creak'?4:2,.3,.13);tags()}W.dip(a.n,k>.42&&k<.8?{solid:.002,creak:.014,crack:.045}[a.q]*Math.sin((k-.42)/.38*Math.PI):0);W.place(run,cur)}
  else if(a.type==='move'){if(!a.snd&&a.t>=.8*a.d-Snd.delay){a.snd=true;Snd.foot(a.d2>1?.85:1);if(a.o.ok&&run.stairs.get(a.o.n).creak)Snd.slip(.06,20,.8)}/* the shoe lands at .8 */const e=k*k*(3-2*k);cur=lerp(a.from,a.to,e);W.place(run,cur)}
  else if(a.type==='slip'){cur=k<.55?a.from:lerp(a.from,a.to,(k-.55)/.45);W.place(run,cur)}
  if(k>=1){act=null;if(a.type==='move')land(a);else if(a.type==='slip'){cur=a.to;W.feet('stand',cur);Snd.foot(.8);passed(a.o)}}}
}
function frame(now){requestAnimationFrame(frame);const real=(now-last)/1000,dt=Math.min(.05,real);last=now;adapt(real*1000);const t=U.t.value+=pause?0:dt;step(dt);shake=Math.max(0,shake-dt*22);view(dt,t);W.frame(pause?0:dt,t,cam,run,cur,flame);
 $('candle').style.setProperty('--p',state==='PLAY'?run.candle:1);$('candle').classList.toggle('low',run.candle<.25);$('dark').style.opacity=Math.max(black,run.candle===0&&state==='PLAY'?.25+.2*Math.sin(t*2):0);
 if(state==='PLAY')for(const d of[1,2]){const e=$('t'+d),[x,y]=project(run.n+d,STAND+.32,.05)/* next to your shoe, not on it */;e.style.transform=`translate(${Math.max(42,x)}px,${y}px) translate(-50%,-50%)`;e.style.opacity=act&&act.type!=='test'?0:1}
 post.ap=.42;post.render(W.scene,cam,1.9,t)}
async function boot(){r=new T.WebGLRenderer({canvas:G,antialias:false,powerPreference:'high-performance'});r.toneMapping=T.NoToneMapping;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;cam=new T.PerspectiveCamera(62,1,.05,60);post=new Post(r);await new Promise(k=>setTimeout(k,30));W=world(r);
 {const g=new T.PMREMGenerator(r),e=new T.Scene(),b=(c,x,y,z,s)=>{const m=new T.Mesh(new T.SphereGeometry(s,16,12),new T.MeshBasicMaterial({color:c}));m.position.set(x,y,z);e.add(m)};e.background=new T.Color(.012,.012,.018);b(new T.Color(9,4.4,1.4),1.5,.5,1,.5);b(new T.Color(1.2,1.9,3.8),-4,3,-3,1.1);W.scene.environment=g.fromScene(e,.05).texture;W.scene.environmentIntensity=.8;g.dispose()}
 const g=r.getContext(),x=g.getExtension('WEBGL_debug_renderer_info'),gpu=x?g.getParameter(x.UNMASKED_RENDERER_WEBGL):'';quality(/swiftshader|llvmpipe|software/i.test(gpu)?0:small?1:3);addEventListener('resize',size);W.place(run,0);await W.ready.catch(e=>console.warn(e))/* without the hand you can still play */;/* the picture goes to the effects first, not to the screen: that is a different version of every shader */{const x=new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType});r.setRenderTarget(x);const k=r.compileAsync(W.scene,cam);r.setRenderTarget(null);await k;x.dispose()}menu();$('load').remove();
 window.STAIRS={r,quality,get W(){return W},get run(){return run},get state(){return state},test,move,tapStep,doScare,pick,project,cam,start,setRun(o){run=o;cur=o.n;act=null;W.feet('stand',cur);W.reach=o.n;W.place(run,cur);hud();tags()},still(dt=.02){const n=performance.now();last=n-dt*1000;const q=requestAnimationFrame;window.requestAnimationFrame=()=>0;frame(n);window.requestAnimationFrame=q}};last=performance.now();requestAnimationFrame(frame)}
boot().catch(e=>{console.error(e);$('load').textContent='This browser cannot show the stairs (WebGL 2 required).'});
