// The Spook Ride: what you do, and what you see and hear about it. rules.js decides what happens, stage.js moves everything.
import {open,G,$,el,btn,say,save,calm,clamp} from '../shared/shell.js';
import {stage,BOO,V,T} from './stage.js';
import {hear,roll,quiet,fetchAll,warmUp,speak,play as waltz,tune,Snd} from './sounds.js';
import {Ride,SCENES,rank,LENGTH} from './rules.js';
const B=document.body,touch=matchMedia('(pointer:coarse)').matches,num=n=>Math.round(n).toLocaleString('en-US'),wide=()=>clamp((innerWidth/innerHeight-.7)/.6,0,1),ray=V(0,0,0),sight=new T.Raycaster();
let S,g=new Ride(1),riding=false,paused=false,away=1,boo=0,cool=0,hold=null,keys=new Set(),shots=[],shown=0,score,times,pips,first=true;
/** where you point, from -1 to 1 */const aim={x:0,y:-.1,on:false};
const live=()=>riding&&!paused&&!$('over');
// ---------- what the rules report ----------
const place=q=>{g.heart(q,ray);return[ray.x,ray.y,ray.z]};
function event(e){switch(e.k){
 case'scene':return scene(e.i);
 case'stop':if(e.s>1)hear('brake',{v:.5+.3*Math.random(),rate:.9+Math.random()*.2});if(e.s===53.6)speak('queen');if(e.s===143.6){waltz('church',.62,.2);S.after(1.9,()=>{tune.stop(.03);hear('organ')});S.after(3.9,()=>speak('count-staff'));}return;
 case'go':return hear('joint',{v:.7,rate:.8});
 case'come':return hear('come',e);
 case'hit':S.hit(e.q,g);hear('hit',e);pop(e.q,'+'+e.pts,'small');return;
 case'kill':S.burst(e.q,g);hear('kill',{q:e.q,n:g.streak+1});pop(e.q,'+'+num(e.pts),e.q.k==='gold'?'gold':e.pts>=200?'big':'');return;
 case'sorry':S.hit(e.q,g);pop(e.q,num(e.pts),'bad');hear('hit',e);speak(Math.random()<.5?'maid-mind1':'maid-mind2');S.after(1.7,()=>speak('maid'));return;
 case'lost':times.classList.remove('lost');void times.offsetWidth;times.classList.add('lost');return;
 case'miss':return;
 case'bite':S.bite(e.q);hear('bite',{v:e.q.k==='bat'||e.q.k==='rose'?.5:1,rate:e.q.k==='bat'||e.q.k==='rose'?1.3:.9});$('hurt').classList.remove('on');void $('hurt').offsetWidth;$('hurt').classList.add('on');navigator.vibrate?.(60);return}}
/** a new scene begins: its name, its noise and its music */
function scene(i){if(i===1){S.slam();hear('doors');waltz('fair',.10,.5)}else if(i>1)tune.stop(1.2);
 if(i){const d=$('scene');d.textContent=SCENES[i][0];d.classList.remove('on');void d.offsetWidth;d.classList.add('on')}
 if(i===2)S.after(1.2,()=>speak('cellar'));if(i===4){waltz('box',.5,2);S.after(1.6,()=>speak('glass'))}if(i===5){speak('drop');S.after(1.15,()=>{hear('drop');hear('flock')})}if(i===6)S.after(1.2,()=>speak('crypt'));if(i===8){S.after(.7,()=>speak('yard'));for(const t of[2.6,13.5])S.after(t,()=>{S.bolt();S.after(.5+Math.random()*.5,()=>hear('thunder',{v:.9}))})}}
// ---------- words that rise from what you hit ----------
const pops=[];
function pop(q,t,kind=''){const d=el('div',{className:'pop '+kind,textContent:t});B.append(d);pops.push({d,t:0,at:V(...place(q))})}
const rise=dt=>{for(let i=pops.length-1;i>=0;i--){const p=pops[i],q=(p.t+=dt)/1.05;/* where that is on the screen is only known once the head has turned */if(p.at){const[x,y]=G.screen(p.at),w=p.d.offsetWidth/2+8;p.d.style.left=clamp(x,w,innerWidth-w)+'px';p.d.style.top=clamp(y-20,90,innerHeight-60)+'px';p.at=null}if(q>=1){p.d.remove();pops.splice(i,1);continue}const s=calm?1:q<.14?.6+3.2*q:q<.26?1.05-.4*(q-.14):1;p.d.style.opacity=Math.min(1,(1-q)*3);p.d.style.transform=`translate(-50%,-50%) translateY(${calm?0:-52*q}px) scale(${s})`}};
// ---------- the bar at the top ----------
function bar(){score=el('b',{textContent:'0'});times=el('span',{className:'times'},el('b',{textContent:'×1'}),pips=el('i'));pips.append(...[0,1,2,3].map(()=>el('u')));$('stat').replaceChildren(score,times)}
function stat(){const n=g.times,on=n>=5?4:g.streak%4;if(times.n!==n){times.n=n;times.firstChild.textContent='×'+n;times.dataset.n=n}if(pips.n!==on){pips.n=on;[...pips.children].forEach((u,i)=>u.className=i<on?'on':'')}times.setAttribute('aria-label',`counts ${n} times`)}
// ---------- begin, pause, end ----------
function start(){g=new Ride();boo=0;cool=0;shots=[];shown=0;hold=null;paused=false;riding=true;S.reset();bar();stat();warmUp();waltz('fair',.62,.1);$('white').style.opacity=0;if(first){first=false;say(touch?'Tap whatever moves.':'Point and click at whatever moves.','',4)}S.after(first?3.4:2.2,()=>riding&&speak('start'+(1+Math.random()*3|0)))}
function card(h,...k){const d=el('div',{},el('h2',{textContent:h}),...k),w=el('div',{id:'over'},d);w.setAttribute('role','dialog');w.setAttribute('aria-label',h);B.append(w);d.querySelector('.main')?.focus({preventScroll:true});return w}
const flip=(t,f,s)=>{const b=btn('',()=>{s(!f());tell()}),tell=()=>{b.textContent=t+(f()?' on':' off');b.setAttribute('aria-pressed',f())};tell();return b};
function pause(){if(!live())return;paused=true;hold=null;keys.clear();quiet();tune.hush(true);const shut=()=>{w.remove();paused=false;tune.hush(false)};
 const w=card('Paused',el('p',{textContent:touch?'Tap whatever moves. Or keep your thumb down and slide: the pistol goes off as soon as something is in front of it.':'Point and click. Or hold the button down: the pistol goes off as soon as something is in front of it. Arrow keys and space work too.'}),el('p',{className:'dim',textContent:'Hit four in a row and everything counts double, then three times, up to five. A miss costs you one step, and whoever gets hold of you takes them all. Small and quick is worth more than large and slow. Leave the maid alone.'}),el('div',{className:'row fill'},flip('Sound',()=>hear.on(),v=>hear.set(v)),flip('Music',()=>tune.on(),v=>tune.set(v))),el('div',{className:'row fill'},btn('Ride on',shut,{className:'main'})),el('div',{className:'row fill'},btn('Start again',()=>{w.remove();start()}),el('a',{className:'btn',href:'../#garden',textContent:'Back to the house'})))}
/** the Count jumps into the cart, and somebody takes a picture */
async function finish(){const best=save.get(),d=save.data(),n=g.score,k=g;save.set(n);save.store({...d,streak:Math.max(d.streak||0,k.best),gold:(d.gold||0)+(k.tally.gold||0),rides:(d.rides||0)+1});const img=el('img',{className:'photo',alt:'A photo of you in the cart, with the Count behind you',src:S.photo(g,`${save.who()}   ${new Date().toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'})}`)});riding=false;quiet();S.reset();/* behind the card the next cart is waiting */g=new Ride(1);away=1;const next=g;
 const kills=Object.entries(k.tally).reduce((a,[q,v])=>a+(q==='bottle'||q==='pumpkin'?0:v),0);setTimeout(()=>{if(g!==next||riding)return;const w=card(rank(n),img,el('p',{textContent:`${num(n)} points${n>best&&best?', a new record':''}. ${kills} of them hit, ${Math.round(100*k.hits/Math.max(1,k.shots))}% of your corks on target, ${k.best} in a row.${n>best||!best?'':` Your best is ${num(best)}.`}`}),el('div',{className:'row fill'},btn('Ride again',()=>{w.remove();start()},{className:'main'}),el('a',{className:'btn',href:'../#garden',textContent:'Back to the house'})));w.classList.add('end');speak(n>=18000?'good':n>=8000?'fine':'poor');waltz('fair',.3,1)},calm?200:900)}
// ---------- your hands ----------
const point=e=>{aim.x=e.clientX/innerWidth*2-1;aim.y=1-e.clientY/innerHeight*2};
const aimed=()=>{sight.setFromCamera({x:aim.x,y:aim.y},G.cam);return sight.ray},good=()=>touch||hold?.touch?1.35:1.05;
/** is there anything in front of the pistol? */
const target=()=>{const r=aimed();return g.aimed(r.origin,r.direction,good())};
function fire(){if(!live()||away>.05)return;cool=.13;const r=aimed(),b=g.shoot(r.origin,r.direction,good());hear('pop');S.fire(r.direction,b,g);if(!b)hear('miss',{p:[r.origin.x+r.direction.x*6,r.origin.y+r.direction.y*6,r.origin.z+r.direction.z*6]})}
function down(e){if(!live())return;if(e.pointerType==='mouse'&&e.button!==0)return;point(e);aim.on=e.pointerType!=='touch';hold={id:e.pointerId,t:.24,touch:e.pointerType==='touch',x:e.clientX,y:e.clientY};/* a thumb on an empty spot may be the start of a slide: that is no shot yet */if(hold.touch&&!target())hold.wait=.3;else shoot()}
const shoot=()=>{shots.push(1);if(shots.length>2)shots.shift();if(hold?.touch)ring()};
addEventListener('pointermove',e=>{if(!riding)return;if(e.pointerType==='mouse'){aim.on=true;point(e)}else if(hold?.id===e.pointerId){point(e);if(hold.wait&&Math.hypot(e.clientX-hold.x,e.clientY-hold.y)>10)hold.wait=0}});const off=e=>{if(hold?.id!==e.pointerId)return;if(hold.wait&&e.type==='pointerup')shoot();hold=null};addEventListener('pointerup',off);addEventListener('pointercancel',off);
/** a ring where your thumb was */
function ring(){const r=$('ring');r.style.left=(aim.x+1)/2*innerWidth+'px';r.style.top=(1-aim.y)/2*innerHeight+'px';r.classList.remove('on');void r.offsetWidth;r.classList.add('on')}
const KEYS={ArrowLeft:[-1,0],KeyA:[-1,0],ArrowRight:[1,0],KeyD:[1,0],ArrowUp:[0,1],KeyW:[0,1],ArrowDown:[0,-1],KeyS:[0,-1]};
addEventListener('keydown',e=>{if(!B.classList.contains('playing'))return;if($('over')){if(paused&&(e.code==='Escape'||e.code==='KeyP'))$('over').querySelector('.main')?.click();return}if(KEYS[e.code]){e.preventDefault();keys.add(e.code);aim.on=true}else if(e.code==='Space'||e.code==='Enter'){e.preventDefault();if(!e.repeat)shots.push(1);aim.on=true}else if(e.code==='KeyP'||e.code==='Escape')pause()});addEventListener('keyup',e=>keys.delete(e.code));
if(touch)B.classList.add('touchy');addEventListener('pointerdown',e=>{if(e.pointerType==='touch')B.classList.add('touchy')});addEventListener('contextmenu',e=>{if(B.classList.contains('playing'))e.preventDefault()});
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});addEventListener('blur',()=>keys.clear());
// ---------- time ----------
const F=V(0,0,0),UP=V(0,0,0);
function frame(dt){if(!S)return;const q=paused?0:dt;if(riding&&!paused){if(away>0)away=Math.max(0,away-dt/(calm?.01:1.9));g.step(dt);for(const e of g.ev.splice(0))event(e);
  for(const k of keys){const[x,y]=KEYS[k],f=1.15*dt;aim.x=clamp(aim.x+x*f*Math.min(1,1.3*innerHeight/innerWidth),-.97,.97);aim.y=clamp(aim.y+y*f,-.97,.97)}
  roll(g.v,g.pos.p>.05&&g.s>100?1:0,g.s);if(g.standing===143.6&&g.stood>20){const was=boo,past=s=>was<s&&boo>=s;boo+=dt;if(past(BOO.dark)){hear('scream');G.shake=1.4;navigator.vibrate?.(180)}if(past(BOO.dark+1.35))speak('count-smile');if(past(BOO.flash)){hear('flash');$('white').style.opacity=1;finish()}}}
 if(!riding){const w=$('white');if(+w.style.opacity>0)w.style.opacity=Math.max(0,w.style.opacity-dt*1.6)}
 S.frame(q,g,{x:aim.x,y:aim.y,wide:wide(),drift:aim.on&&!calm?1:0,boo,away});
 /* flames and sparks are as large as the opening of the eye wants them */const k=innerHeight*G.r.getPixelRatio()/(2*Math.tan(G.cam.fov*Math.PI/360));for(const f of G.flames)if(f.material.uniforms.k)f.material.uniforms.k.value=k*(f.userData.big||1);
 if(!paused){F.set(0,0,-1).applyQuaternion(G.cam.quaternion);UP.set(0,1,0).applyQuaternion(G.cam.quaternion);const p=G.cam.position;Snd.ears([p.x,p.y,p.z],[F.x,F.y,F.z],[UP.x,UP.y,UP.z])}
 if(live()){cool-=dt;if(hold?.wait){if(target()){hold.wait=0;shoot()}else hold.wait=Math.max(0,hold.wait-dt)}if(shots.length&&cool<=0){shots.shift();fire()}else if(hold&&(hold.t-=dt)<0&&cool<=0&&target()){hold.t=.20;fire();if(hold.touch)ring()}stat();
  const c=$('aim');c.style.transform=`translate(${(aim.x+1)/2*innerWidth}px,${(1-aim.y)/2*innerHeight}px)`;const on=aim.on&&away<.05;if(c.hidden===on)c.hidden=!on;if(on)c.classList.toggle('on',!!target())}else $('aim').hidden=true;
 if(score&&shown!==g.score){shown+=(g.score-shown)*Math.min(1,dt*10);if(Math.abs(g.score-shown)<.6)shown=g.score;score.textContent=num(shown)}if(q)rise(dt)}
open({home:'#garden',textures:[],lines:['Greasing the wheels','Blowing up the balloons','Waking the bats'],shaded:true,sharp:true,env:[0,2.2,3],envPower:.7,play:'Take a seat',best:n=>`Best ride so far: ${num(n)} points`,async setup(){for(const i of['hurt','white','scene','aim','ring'])B.append(el('div',{id:i}));$('aim').hidden=true;S=await stage(G,hear);G.scene.background=new T.Color(0,0,0)},
 ready(){$('mute').hidden=true;const p=btn('',pause,{className:'ic'});p.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>';p.setAttribute('aria-label','Pause');$('mute').before(p);fetchAll();/* the master of the house gets dressed while you read */setTimeout(S.invite,500);window.SPOOK={get g(){return g},set g(v){g=v},S,aim,fire,start,pause,event,get away(){return away},set away(v){away=v},LENGTH}},start,down,frame});
