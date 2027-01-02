// The Ghost Train: what you do, what you see and hear about it, and your records. rules.js decides what happens, stage.js moves everything.
import {open,G,$,el,btn,say,save,calm,clamp} from '../shared/shell.js';
import {stage,V,T} from './stage.js';
import {hear,roar,quiet,fetchAll,warmUp,speak,tune,play,Snd} from './sounds.js';
import {Run,TRAINS,NAMES,WAY,PIECE,KIND,LINE} from './rules.js';
const B=document.body,wide=()=>clamp((innerWidth/innerHeight-.7)/.6,0,1),touch=matchMedia('(pointer:coarse)').matches,time=s=>`${Math.floor(s/60)}:${(Math.floor(s*100)/100%60).toFixed(2).padStart(5,'0')}`,diff=d=>(d<0?'−':'+')+Math.abs(d).toFixed(2);
/** your best time counts down from ten minutes, in thousandths of a second: then higher is better, as everywhere in the house */
const CLOCK=600000;
const data={rec:null,got:[],seen:{},runs:0,caught:0,pick:0,...save.data()},store=()=>save.store(data),open_=i=>i===0||data.got.includes(i-1);
let S,g=new Run(0),on=false,paused=false,away=1,back=0,over=null,end=0,best=null,tape=[],tapeT=0,ui={},keys=new Set(),hold=null,brakes=new Set(),shade=0,told={};
const live=()=>on&&!paused&&!over;
// ---------- your best ride ----------
const len=k=>WAY[k].split(' ').reduce((a,w)=>a+PIECE[w.match(/^[a-z]+/)[0]].l,0);
/** a record: one number per fifth of a second, 2 cm forward = 10000, lean (0 to 98) = 100, duck (0 to 99) = 1; in boxes of 100, because that is how progress travels */
const packed=l=>{const o=[];let was=0;for(const[s,a,d]of l){const q=Math.round(s*50);o.push((q-was)*10000+Math.round((a+1)*49)*100+Math.round(d*99));was=q}const b=[];for(let i=0;i<o.length;i+=100)b.push(o.slice(i,i+100));return b};
const unpacked=r=>{if(!r?.rec)return null;let s=0;const l=r.rec.flat().map(n=>{s+=Math.floor(n/10000);return[s/50,Math.floor(n/100)%100/49-1,n%100/99]}),parts=[];let a=0;for(const k of r.way.split(' ')){parts.push({k,s0:a});a+=len(k)}return{l,parts,t:r.t,split:r.split,len:a-PIECE.yard.l+LINE}};
/** where you were at this moment of your best ride, along the rails of this one. Somewhere you did not go this time, it cannot be seen */
function memory(t){if(!best)return null;const i=t/.2,j=Math.min(best.l.length-1,Math.floor(i)),a=best.l[j],b=best.l[Math.min(best.l.length-1,j+1)],k=Math.min(1,i-j),m=c=>a[c]+(b[c]-a[c])*k,s=m(0),p=best.parts.findLast(p=>p.s0<=s),q=g.parts.find(q=>q.k===p.k);return{s:q?q.s0+s-p.s0:0,lean:m(1),duck:m(2),on:!!q&&t<best.t+.4,far:s/best.len}}
// ---------- what the rules report ----------
function event(e){S.event(e,g);switch(e.k){
 case'soul':return hear('soul',{n:g.souls});
 case'past':return hear('past',e);
 case'hit':hear('hit',{k:S.kind(e.q,g)});hurt();navigator.vibrate?.(60);if(!g.said&&g.hits>1){g.said=1;S.after(.5,()=>live()&&speak(KIND[e.q.k].duck?'beam':'lean'))}return;
 case'spill':hear('spill');hurt();navigator.vibrate?.(90);return;
 case'fork':return hear('points');
 case'part':return part(e.way);
 case'out':return finish();
 case'caught':return caught()}}
const hurt=()=>{$('hurt').classList.remove('on');void $('hurt').offsetWidth;$('hurt').classList.add('on')};
/** a new part of the way: its name, and how you are doing */
function part(k){const i=g.split.length-1,t=g.split[i][1],d=$('scene');d.replaceChildren(el('span',{textContent:NAMES[k]}));if(i&&best?.split?.[i]){const v=t-best.split[i][1];d.append(el('b',{className:v<=0?'good':'bad',textContent:diff(v)}))}d.classList.remove('on');void d.offsetWidth;d.classList.add('on');if(k==='c')speak('last')}
// ---------- the clock ----------
function bar(){ui={t:el('b',{className:'time'}),v:el('small'),way:el('div',{id:'way'},el('i',{className:'past'}),el('i',{className:'you'}),el('i',{className:'train'}))};$('stat').replaceChildren(ui.t,ui.v);$('way')?.remove();B.append(ui.way)}
function stat(m){const t=time(g.t);if(ui.was!==t){ui.was=t;ui.t.textContent=t}const v=Math.round(g.v*3.6)+' km/h';if(ui.v.textContent!==v)ui.v.textContent=v;const[a,b,c]=ui.way.children,x=(e,k)=>e.style.left=clamp(k,0,1)*100+'%';x(b,g.s/g.total);x(c,(g.t-TRAINS.lead)/(TRAINS[g.train].t-TRAINS.lead));a.hidden=!m;if(m)x(a,m.far);const near=g.lead<2&&!g.done;ui.way.classList.toggle('near',near);tune.rush(near?1.12:1);if(near&&g.t>12&&!g.near){g.near=1;hear('shriek');S.after(.9,()=>live()&&speak('near'))}}
/** the first times that something comes at you, somebody tells you what to do */
const TELL={b:['Duck','down'],x:['Duck','down'],l:['Lean right','right'],r:['Lean left','left'],c:['Lean to either side','both'],a:['Dodge the axe','both']};
function teach(){const q=g.things.find(q=>!q.past&&KIND[q.k]),d=$('tell');let k='';if(q&&(data.seen[q.k]||0)<3&&q.s-g.s<g.v*1.5+4)k=q.k;if(d.k!==k){d.k=k;d.classList.toggle('on',!!k);if(k){d.replaceChildren(el('i',{className:TELL[k][1]}),el('span',{textContent:TELL[k][0]}));told[q.id]=k}}}
// ---------- begin, pause, end ----------
function start(train=data.pick){data.pick=train;data.runs++;store();g=new Run(train);best=unpacked(data.rec);tape=[];tapeT=0;told={};end=0;paused=false;over=null;back=0;hold=null;brakes.clear();on=true;S.reset();bar();stat();warmUp();shade=away>0?0:1;play(train);hear('bell');S.after(away>.5?1.1:.15,()=>hear('whistle'));if(data.runs%3===1)S.after(1.6,()=>live()&&speak('start'+(1+Math.random()*3|0)))}
function card(h,cls,...k){const d=el('div',{},el('h2',{textContent:h}),...k),w=el('div',{id:'over',className:cls||''},d);w.setAttribute('role','dialog');w.setAttribute('aria-label',h);B.append(w);d.querySelector('.main')?.focus({preventScroll:true});return w}
const flip=(t,f,s)=>{const b=btn('',()=>{s(!f());tell()}),tell=()=>{b.textContent=t+(f()?' on':' off');b.setAttribute('aria-pressed',f())};tell();return b},home=()=>el('a',{className:'btn',href:'../#hall',textContent:'Back to the house'});
/** the trains to choose from */
const trains=(go,now)=>el('div',{className:'trains'},...TRAINS.map((q,i)=>{const b=btn(el('span',{},el('i',{className:'medal '+q.medal+(data.got.includes(i)?' got':'')}),el('b',{textContent:q.n}),el('small',{textContent:open_(i)?time(q.t):'Beat the one before it first'})),()=>go(i),{disabled:!open_(i)});b.setAttribute('aria-pressed',i===now);return b}));
function pause(){if(!live())return;paused=true;hold=null;keys.clear();brakes.clear();quiet();tune.hush(true);const shut=()=>{w.remove();paused=false;tune.hush(false)};
 const w=card('Paused','',el('p',{textContent:touch?'Slide your thumb sideways to lean, down to duck. A second thumb brakes.':'← and → lean, ↓ ducks, space brakes, R starts again. With a mouse: hold the button and slide, the right one brakes.'}),el('p',{className:'dim',textContent:'In a bend you lean to the inside, or your wheels drag and you lose speed. The little lights push you forward. Down low there is less wind. Where the tunnel splits, you go where you lean.'}),el('div',{className:'row fill'},flip('Sound',()=>hear.on(),v=>hear.set(v)),flip('Music',()=>tune.on(),v=>tune.set(v))),el('div',{className:'row fill'},btn('Ride on',shut,{className:'main'})),el('div',{className:'row fill'},btn('Start again',()=>{w.remove();start()}),home()))}
const rows=()=>el('table',{},...g.split.map(([k,t],i)=>{const e=g.split[i+1]?.[1]??g.t,b=best?.split,d=b?.[i]?(e-t)-((b[i+1]?.[1]??best.t)-b[i][1]):null;return el('tr',{},el('td',{textContent:NAMES[k]}),el('td',{textContent:(e-t).toFixed(2)}),el('td',{className:d==null?'':d<=0?'good':'bad',textContent:d==null?'':diff(d)}))}));
/** you are out: the clock stands still, and behind you the train runs into the moonlight */
function finish(){over='out';end=0;const t=g.t,was=data.rec?.t,won=TRAINS.map((q,i)=>i).filter(i=>t<TRAINS[i].t&&(i<=g.train||data.got.includes(i-1)||TRAINS.slice(0,i).every(q=>t<q.t))),fresh=won.filter(i=>!data.got.includes(i));data.got=[...new Set([...data.got,...won])].sort();seen();const rec=!was||t<was;if(rec)data.rec={t:Math.round(t*1000)/1000,way:g.way,split:g.split.map(([k,t])=>[k,Math.round(t*1000)/1000]),rec:packed(tape)};store();save.set(Math.round(CLOCK-t*1000));tune.stop(.7);hear('out');if(rec)S.after(.2,()=>hear('horn'));if(rec&&was)S.after(1.1,()=>speak('record'));else S.after(1.1,()=>speak('out'+(1+Math.random()*2|0)));g.card={rec,was,fresh}}
function outCard(){const{rec,was,fresh}=g.card,t=g.t,next=TRAINS.findIndex((q,i)=>!data.got.includes(i)),q=TRAINS[next];over='card';quiet(.8);
 const go=i=>{w.remove();start(i)},w=card(rec?(was?'A new record':'You are out'):'You are out','end',el('p',{className:'big'},el('b',{textContent:time(t)}),was?el('span',{className:t<was?'good':'bad',textContent:diff(t-was)}):null),fresh.length?el('p',{className:'won'},...fresh.map(i=>el('i',{className:'medal got '+TRAINS[i].medal})),el('span',{textContent:`You outran ${TRAINS[fresh.at(-1)].n}.`})):q?el('p',{className:'dim',textContent:`${q.n} takes ${time(q.t)}: ${(t-q.t).toFixed(2)} seconds to find.`}):el('p',{className:'dim',textContent:'There is no faster train than this one. Only you.'}),rows(),trains(go,next>=0&&open_(next)?next:g.train),el('div',{className:'row fill'},btn('Again',()=>go(next>=0&&open_(next)&&fresh.length?next:g.train),{className:'main'}),el('a',{className:'btn',href:'../#garden',textContent:'Into the garden'})))}
const seen=()=>{for(const id in told)data.seen[told[id]]=(data.seen[told[id]]||0)+1;told={}};
function caught(){over='caught';end=0;data.caught++;seen();store();hear('through');tune.stop(.15)}
function caughtCard(){over='card';const k=g.part.k,far=Math.round(100*g.s/g.total);quiet(.5);speak('caught'+(1+Math.random()*3|0));const go=i=>{w.remove();start(i)},w=card(`${TRAINS[g.train].n} got you`,'end',el('p',{textContent:`In ${NAMES[k]}, after ${time(g.t)}. You were ${far}% of the way out.${g.hits?` ${g.hits===1?'One thing':g.hits+' things'} hit you on the way: every one of them costs about a second.`:''}`}),trains(go,g.train),el('div',{className:'row fill'},btn('Again',()=>go(g.train),{className:'main'}),home()))}
// ---------- your hands ----------
const KEYS={ArrowLeft:[-1,0],KeyA:[-1,0],ArrowRight:[1,0],KeyD:[1,0],ArrowDown:[0,1],KeyS:[0,1]},REACH=()=>clamp(innerWidth*.17,54,84);
addEventListener('keydown',e=>{if(!B.classList.contains('playing'))return;const d=$('over');if(d){if(paused&&(e.code==='Escape'||e.code==='KeyP'))d.querySelector('.main')?.click();else if(!paused&&e.code==='KeyR')d.querySelector('.main')?.click();return}if(KEYS[e.code]||e.code==='Space'){e.preventDefault();keys.add(e.code)}else if(e.code==='KeyR'){if(live())start()}else if(e.code==='KeyP'||e.code==='Escape')pause();else if(over)skip()});addEventListener('keyup',e=>keys.delete(e.code));
/** a touch while the train goes through you, or while you roll out, goes straight to the card */
const skip=()=>{if(over==='out'&&end>1.2)end=Math.max(end,99);else if(over==='caught'&&end>.7)end=Math.max(end,99)};
function down(e){if(over)return skip();if(!live())return;if(e.pointerType==='mouse'){if(e.button===2)return brakes.add(e.pointerId);if(e.button)return}if(hold&&hold.id!==e.pointerId)return brakes.add(e.pointerId);hold={id:e.pointerId,x:e.clientX,y:e.clientY,dx:0,dy:0}}
addEventListener('pointermove',e=>{if(hold?.id!==e.pointerId)return;const r=REACH();let dx=e.clientX-hold.x,dy=e.clientY-hold.y;/* the middle comes along: turning back works at once */if(Math.abs(dx)>r)hold.x=e.clientX-Math.sign(dx)*r;if(dy>r)hold.y=e.clientY-r;if(dy<-6)hold.y=e.clientY+6;hold.dx=e.clientX-hold.x;hold.dy=e.clientY-hold.y});
const off=e=>{brakes.delete(e.pointerId);if(hold?.id===e.pointerId)hold=null};addEventListener('pointerup',off);addEventListener('pointercancel',off);
function input(){let x=0,d=0;for(const k of keys)if(KEYS[k]){x+=KEYS[k][0];d+=KEYS[k][1]}if(hold){const r=REACH(),a=Math.abs(hold.dx)<5?0:hold.dx;x+=a/(r*.8);d+=clamp((hold.dy-r*.20)/(r*.45),0,1)}return{lean:clamp(x,-1,1),duck:clamp(d,0,1),brake:keys.has('Space')||brakes.size?1:0}}
if(touch)B.classList.add('touchy');addEventListener('pointerdown',e=>{if(e.pointerType==='touch')B.classList.add('touchy')});addEventListener('contextmenu',e=>{if(B.classList.contains('playing'))e.preventDefault()});document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});addEventListener('blur',()=>{keys.clear();brakes.clear()});
// ---------- time ----------
const F=V(0,0,0),UP=V(0,0,0);
function frame(dt){if(!S)return;const q=paused?0:dt;let tr=null,m=null;
 if(on&&!paused){if(away>0)away=Math.max(0,away-dt/(calm?.01:1.1));shade=Math.max(0,shade-dt*3);
  if(over!=='caught'&&over!=='card'){const i=window.ROB?.(g)||input();g.step(dt,i);if(over!=='out')for(tapeT+=dt;tapeT>=.2;tapeT-=.2)tape.push([g.s,g.lean,g.duck])}
  for(const e of g.ev.splice(0))event(e);m=over?null:memory(g.t);
  if(over==='caught'){end+=dt;/* you look round, and then it is already there */const v=Math.max(0,g.v*Math.exp(-dt*1.1));g.v=v;g.s+=v*dt;back=clamp(end/.34,0,1);back=back*back*(3-2*back);const d=11-end*17;tr={s:g.s-1.2-d,beat:g.s+end*17,mouth:.30+.26*clamp(end/.55,0,1),tail:1,glow:clamp(end/.3,0,1)*(1-clamp((end-1.05)/.5,0,1))};shade=clamp((end-.78)/.35,0,1);if(end>1.5)caughtCard()}
  else if(over==='out'){end+=dt;/* it stops where the moonlight begins */const y=g.mods.at(-1).s0;back=clamp((end-2.5)/.9,0,1);back=back*back*(3-2*back);const a=end-3.1;if(a>0){tr={s:y-7+a*21,beat:a*21,mouth:.15+.45*clamp(a/.5,0,1),die:clamp((a-.72)/1.15,0,1),tail:1,glow:clamp(a*2,0,1)*(1-clamp((a-1.2)/.8,0,1))};if(a>.35&&!g.cry){g.cry=1;hear('gone')}}if(end>5.9)outCard()}
  if(over==='card'){tr=g.card&&end<99?null:null}}
 if(!on){tr={s:-3.1+.10*Math.sin(G.time*.9),beat:0,mouth:.16+.10*Math.max(0,Math.sin(G.time*1.9)),tail:1,glow:.75};back=0}
 S.frame(q,g,{wide:wide(),away:on?away:1,back,best:m,end,train:tr});$('fade').style.opacity=shade;
 if(on&&!paused){const n=g.mod(g.s).name;roar(g,{on:live(),wide:/bridge/.test(n)?1:n==='yard'?.8:0,wet:n==='flood'},tr)}
 /* flames and sparks are as large as the opening of the eye wants them */const k=innerHeight*G.r.getPixelRatio()/(2*Math.tan(G.cam.fov*Math.PI/360));for(const f of G.flames)if(f.material.uniforms.k)f.material.uniforms.k.value=k*(f.userData.big||1);
 if(!paused){F.set(0,0,-1).applyQuaternion(G.cam.quaternion);UP.set(0,1,0).applyQuaternion(G.cam.quaternion);const p=G.cam.position;Snd.ears([p.x,p.y,p.z],[F.x,F.y,F.z],[UP.x,UP.y,UP.z])}
 if(live()){stat(m);teach()}else if($('tell').k){$('tell').k='';$('tell').classList.remove('on')}}
open({home:'#hall',textures:[],lines:['Oiling the wheels','Looking for the way out','Something whistles behind you'],shaded:true,sharp:true,env:[0,2.2,0],envPower:.7,play:'Get in',best:n=>`Your best time: ${time((CLOCK-n)/1000)}`,more:()=>data.got.length?trains(i=>{data.pick=i;store();document.querySelectorAll('#title .trains button').forEach((b,j)=>b.setAttribute('aria-pressed',i===j))},data.pick):null,
 async setup(){for(const i of['hurt','scene','tell','fade'])B.append(el('div',{id:i}));S=await stage(G,hear);G.scene.background=new T.Color(0,0,0)},
 ready(){$('mute').hidden=true;const p=btn('',pause,{className:'ic'});p.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>';p.setAttribute('aria-label','Pause');$('mute').before(p);fetchAll();window.TRAIN={get g(){return g},set g(v){g=v},S,start,pause,event,data,get away(){return away},set away(v){away=v},get over(){return over},get end(){return end},set end(v){end=v}}},start:()=>start(data.pick),down,frame});
