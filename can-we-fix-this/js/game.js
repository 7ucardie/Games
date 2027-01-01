// Rules, input and HUD. The rules match the 2D version; everything you see lives in view.js.
import * as View from './view.js';
import {A} from './audio.js';
/* progress is kept per player name, asked at the front door of the house */
const who=(()=>{try{return JSON.parse(localStorage.getItem('haunted-house'))?.player}catch{}})(),mine=k=>who?k+'@'+who:k;
const noteBest=(f,v)=>{try{const b=JSON.parse(localStorage.getItem('haunted-house')),p=b?.players?.[b.player];if(p&&v>(p.best?.[f]||0)){p.best={...p.best,[f]:v};localStorage.setItem('haunted-house',JSON.stringify(b))}}catch{}};
/* ============ 1. CONFIG (follows openspec) ============ */
const SHIFT_SEC=90,SHOCK_SEC=5,START_CASH=50,CLOSE_AT=-100;
const LEDGER={revive:[40,'revived'],speed:[15,'speed bonus'],ewaste:[20,'correct R.I.P.'],part:[-5,'parts'],boom:[-50,'exploded'],wrong:[-25,'wrongly scrapped'],walk:[-20,'customer left']};
const rent=s=>[80,150,210,260][s-1]||260+(s-4)*45;
const $=i=>document.getElementById(i),R=Math.random,rr=(a,b)=>a+R()*(b-a),pick=a=>a[R()*a.length|0],clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const money=n=>(n<0?'-$':'$')+Math.abs(n);
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const NAMES={battery:'Battery',button_cell:'Button cell',screen_ribbon:'Screen cable',fuse:'Fuse',capacitor:'Capacitor',capacitor_hv:'HV capacitor',sound_chip:'Sound chip',crystal_oscillator:'Crystal',magnetron_tube:'Magnetron',wiring:'Wiring',flyback:'Flyback',ic:'Main IC'};
/* weight per fault: loose (free to solder), dead (invisible!), melt (visible), short (extinguish first) */
const FAULT={battery:{loose:5,dead:3,melt:2},button_cell:{loose:4,dead:4,melt:2},screen_ribbon:{loose:7,melt:3},fuse:{dead:5,melt:5},capacitor:{short:5,melt:3,dead:2},sound_chip:{dead:6,melt:4},crystal_oscillator:{dead:6,melt:4},magnetron_tube:{dead:5,melt:5},wiring:{loose:8,melt:2},flyback:{short:5,dead:5}};
const DEV={
 brick_phone:{name:'Brick phone',d:1,from:1,parts:['battery','screen_ribbon','fuse'],pcb:[110,42,180,236],cols:2,scr:[[118,26],[282,26],[118,296],[282,296]]},
 handheld_console:{name:'90s Handheld',d:2,from:1,parts:['battery','capacitor','screen_ribbon','sound_chip'],pcb:[100,38,200,248],cols:2,scr:[[102,22],[298,22],[102,300],[298,300]]},
 tamagotchi_pet:{name:'Cyber pet',d:2,from:2,parts:['button_cell','crystal_oscillator','fuse'],pcb:[104,72,192,176],cols:2,scr:[[92,84],[308,84],[92,238],[308,238]]},
 microwave_mini:{name:'Compact microwave',d:3,from:3,parts:['capacitor_hv','magnetron_tube','fuse','wiring'],pcb:[40,58,320,196],cols:3,scr:[[26,44],[374,44],[26,268],[374,268]]},
 crt_monitor:{name:'CRT monitor',d:3,from:4,parts:['flyback','capacitor_hv','fuse','wiring'],pcb:[48,48,304,190],cols:3,scr:[[42,28],[358,28],[42,256],[358,256]]}
};
const TOOL=[
 {id:'screwdriver',n:'Screws',how:'<b>Screwdriver.</b> Tap or swipe the 4 screws to open or close the case.'},
 {id:'multimeter',n:'Measure',how:'<b>Multimeter.</b> Hold it on a part. Beep = good, flat line = dead, above 50V = danger.'},
 {id:'soldering_iron',n:'Solder',how:'<b>Soldering iron.</b> Hold briefly on a broken part. A new part costs $5. Too long = fire!'},
 {id:'extinguisher',n:'Extinguish',how:'<b>CO2 extinguisher.</b> Puts out fire, cools short circuits and discharges high voltage.'}];
const CLAIM=['It fell in the toilet.','It smokes a little. Is that bad?','My little cousin had a go at it.','There was coffee in it. A lot of coffee.','It worked fine yesterday!','It smells like fried fish.','The dog buried it.','I did nothing. Honestly, nothing.','It went through a hot wash.','It makes an angry noise.','A flame came out. A small one.','Can I have it five minutes ago?','My ex threw it off the balcony.','Grandma needs it tomorrow.'];

/* ============ 3. STATE ============ */
const G={st:'MENU',tool:0,shift:1,bank:START_CASH,score:0,best:0,left:SHIFT_SEC,stats:null,dev:null,cust:null,served:0,pause:false,lock:0,down:false,mouse:false,over:false,x:-99,y:-99,sweep:0,wait:0,shake:0,arc:0,read:null,readT:0,needle:0};
try{G.best=+localStorage.getItem(mine('can-we-fix-this-best'))||0}catch{}
const setState=s=>{G.st=s;G.down=false;A.hush();draw.hud()};
const newStats=()=>Object.fromEntries(Object.keys(LEDGER).map(k=>[k,0]));
const profit=()=>Object.entries(LEDGER).reduce((n,[k,[v]])=>n+v*G.stats[k],0);
const playing=()=>G.st==='SHIFT_ACTIVE'&&!G.pause&&G.lock<=0&&!!G.dev&&!G.dev.done;
const roll=o=>{let n=R()*Object.values(o).reduce((a,b)=>a+b);for(const k in o)if((n-=o[k])<0)return k};

function makeDevice(){
 const s=G.shift,first=s===1&&G.served===0;
 const pool=Object.keys(DEV).filter(k=>DEV[k].from<=s);
 let id=pick(pool);if(s>2&&DEV[id].d<2&&R()<.6)id=pick(pool);
 if(first)id='brick_phone';
 const D=DEV[id];
 const comps=[...D.parts,'ic'].map(t=>({t,f:null,after:null,v:0,heat:0,fire:false,burn:0,p:0,cool:0,known:null,isNew:false,foam:0}));
 const cand=comps.filter(c=>FAULT[c.t]).sort(()=>R()-.5);
 let n=first?1:1+(R()*Math.min(cand.length,1+(D.d+s)/2.2)|0);
 if(id==='brick_phone'&&!first&&R()<.1)n=0;
 cand.slice(0,n).forEach(c=>{c.f=roll(FAULT[c.t]);if(first&&c.f==='dead')c.f='melt';if(c.f==='short'){c.v=rr(62,340)|0;c.heat=15}});
 const hv=comps.find(c=>c.t==='capacitor_hv');if(hv){hv.f='charged';hv.v=2100;if(R()<.3)hv.after='dead'}
 const ic=comps[comps.length-1];
 const doom=!first&&n>0&&R()<Math.min(.36,.17+.03*s);
 if(doom)ic.f=R()<.5?'melt':'dead';
 if(s>1&&R()<Math.min(.4,.1+.05*s)){const c=pick(comps.filter(c=>c.t!=='ic'&&c.f));if(c){c.fire=true;c.heat=100}}
 return{id,D,comps,screws:[1,1,1,1],done:false,doom};
}
const lidShut=()=>G.dev.screws.some(Boolean),allShut=()=>G.dev.screws.every(Boolean);
const burnTime=()=>Math.max(4.5,8.5-G.shift*.45);
const volt=c=>c.fire?c.v||180:c.f==='short'||c.f==='charged'?c.v:c.f?0:c.heat>70?Math.round(20+c.heat*.6):5;
const danger=c=>c.fire||c.f==='short'||c.f==='charged';

function nextCustomer(){
 if(G.bank<=CLOSE_AT)return endShift(true);
 G.dev=makeDevice();G.served++;G.read=null;
 const max=(G.served===1&&G.shift===1?60:36+G.dev.D.d*4)*Math.max(.45,Math.pow(.92,G.shift-1));
 G.cust={max,pat:max,mood:-1,skin:pick(['#f2c79c','#d99a6c','#8d5a3a','#ffdcc0','#b97a50']),hair:pick(['#2b211c','#a3481f','#e2b64a','#7d7f86','#5a3b8c']),style:R()*4|0,top:pick(['#2b8a8a','#d9a520','#5a57a6','#3f7f3a','#d2608a'])};
 $('say').textContent='“'+(G.dev.comps.every(c=>!c.f)?'It does not work. No, I have not tried it.':pick(CLAIM))+'”';
 draw.face();draw.device();
 View.setPose('');View.person(G.cust);
 A.noise(.12,{f:300,v:.7,at:.18});if(!calm)setTimeout(()=>G.shake=Math.max(G.shake,3),190);
 if(!early())msg(G.dev.D.name+(G.dev.comps.some(c=>c.fire)?' is on fire!':' on the counter'));
}
function leave(cls,wait){View.setPose(cls);G.dev.done=true;G.wait=wait}
function book(k,x,y){const n=LEDGER[k][0];G.stats[k]++;G.bank+=n;draw.hud();fl((n>0?'+':'')+money(n),n>0?'good':'bad',x,y)}

function startShift(){G.left=SHIFT_SEC;G.stats=newStats();G.served=0;G.wait=0;G.pause=false;G.lock=0;G.ticked=99;hideOv();setState('SHIFT_ACTIVE');A.bell();nextCustomer()}
function newGame(){G.shift=1;G.bank=START_CASH;G.score=0;startShift()}
function endShift(closed){
 const p=profit(),h=closed?0:rent(G.shift);G.bank-=h;G.score+=p;const over=closed||G.bank<0;
 setState(over?'GAME_OVER':'SHIFT_SUMMARY');G.read=null;
 if(!over){A.bell();A.tone(660,.5,{t:'triangle',v:.2,at:.25});return bon('Shift '+G.shift+' done!','Receipt, still in business',p,h,'Start shift '+(G.shift+1),()=>{G.shift++;startShift()})}
 if(G.score>G.best){G.best=G.score;try{localStorage.setItem(mine('can-we-fix-this-best'),G.best)}catch{}noteBest('can-we-fix-this',G.best)}
 A.fail();bon('Out of business',closed?'Too much damage. The fire department shut you down.':'You could not pay the rent.',p,h,'Start over',newGame)}

function explode(why){
 setState('DEVICE_EXPLOSION');leave('gone',1.5);
 const[x,y]=mid();A.boom();G.shake=26;flash('#fff3c4',.9);
 for(let i=0;i<70;i++)spark(x,y,rr(150,650));
 for(let i=0;i<40;i++)P('fire',x+rr(-60,60),y+rr(-50,50),rr(-160,160),rr(-200,60),rr(.4,.9),rr(14,38));
 for(let i=0;i<34;i++)P('smoke',x+rr(-70,70),y+rr(-50,50),rr(-90,90),rr(-120,0),rr(1,2),rr(16,40));
 for(let i=0;i<16;i++)P('bit',x,y,rr(-420,420),rr(-520,-80),1.4,rr(5,13),pick(['#17643c','#d9ceb2','#333','#c9301f','#8b9299']));
 book('boom');msg('KABOOM! '+why,'bad');
}
function selfShock(){
 G.left=Math.max(0,G.left-SHOCK_SEC);G.lock=.6;G.arc=.4;A.zap();G.shake=14;flash('#bfe9ff',.75);const[x,y]=mid();for(let i=0;i<30;i++)spark(x,y,350);
 fl(`-${SHOCK_SEC} sec`,'bad');msg('OUCH! The case was open. Put in all 4 screws first.','bad');
}
function jump(){
 if(!playing())return;
 if(!allShut())return selfShock();
 const d=G.dev,[x,y]=mid();G.arc=.35;G.lock=.55;A.zap(.7);G.shake=8;for(let i=0;i<22;i++)spark(x,y,280);
 if(d.comps.some(danger))return explode(d.comps.some(c=>c.f==='charged')?'High voltage was not discharged.':'There was still a short circuit inside.');
 const bad=d.comps.filter(c=>c.f).length;
 if(bad){G.cust.pat-=G.cust.max*.12;A.fail();msg(bad===1?'Stone dead. 1 part is still broken.':'Stone dead. '+bad+' parts are still broken.','bad');return}
 leave('on',1.45);A.jingle(d.id);A.cash();flash('#c8ffb0',.35);
 book('revive');
 if(G.cust.pat/G.cust.max>.45){book('speed',x+80,y+34);msg('IT LIVES! Speed bonus!','good')}else msg('IT LIVES!','good');
 G.cust.happy=true;draw.face();}
function ewaste(){
 if(!playing())return;
 const d=G.dev;View.hitStamp();A.stamp();G.shake=10;
 if(d.doom){book('ewaste');msg('Good call: beyond saving.','good')}
 else{book('wrong');msg(d.comps.at(-1).f?'You fried that main IC yourself!':'What a waste! This one could be saved.','bad')}
 leave('bin',.95);
}
function walkout(){book('walk');msg('The customer storms out!','bad');A.fail();leave('out',.6)}

/* ============ 4. INTERACTION ============ */
const {toDev,at}=View,mid=()=>at({x:200,y:160});
function hitComp(){const[x,y]=toDev(G.x,G.y);return G.dev.comps.find(c=>Math.abs(x-c.x)<c.w/2&&Math.abs(y-c.y)<c.h/2)}
function useScrew(sx,sy){
 const[x,y]=toDev(sx,sy),d=G.dev;let b=-1,m=34;d.D.scr.forEach((s,i)=>{const q=Math.hypot(x-s[0],y-s[1]);if(q<m){m=q;b=i}});
 if(b<0)return;const out=d.screws[b];if(G.sweep&&G.sweep!==(out?1:2))return;G.sweep=out?1:2;
 d.screws[b]=out?0:1;A.screw(out);const[px,py]=at({x:d.D.scr[b][0],y:d.D.scr[b][1]});
 if(out)P('screw',px,py,rr(-140,140),rr(-330,-190),1,6);else for(let i=0;i<4;i++)spark(px,py,90);
 draw.screws();if(out&&!lidShut()){A.noise(.14,{f:700,v:.6});draw.comps()}
}
function ignite(c){if(c.fire)return;c.fire=true;c.burn=0;c.heat=100;c.v=rr(90,300)|0;A.noise(.4,{f:500,to:1800,v:.6});msg(NAMES[c.t]+' is on fire!','bad');draw.comp(c)}
function douse(c,dt,rate){
 c.foam=Math.min(1,c.foam+dt*2*rate);c.heat=Math.max(0,c.heat-150*dt*rate);
 if(!danger(c))return;c.cool+=dt*rate;if(c.fire)c.burn=Math.max(0,c.burn-dt*.5);
 if(c.cool<.65)return;c.cool=0;c.known=null;
 if(c.fire){c.fire=false;if(c.t==='ic'){if(!c.f)c.f='dead'}else c.f='melt'}
 else if(c.f==='charged')c.f=c.after;else c.f='melt';
 c.heat=0;A.fixed();msg(NAMES[c.t]+(c.f==='melt'?' is out, now replace it':' discharged: measure it to be sure'),'good');draw.comp(c);
}
function useTool(dt){
 const d=G.dev,shut=lidShut(),c=shut?null:hitComp();let read=null,spray=0,siz=0;
 if(G.tool===1&&(G.down||G.over)&&c){read=c;if(G.read!==c)G.readT=0;G.readT+=dt;
  if(G.readT>.16){const v=volt(c);if(c.known!==v){c.known=v;if(!v)A.tick();draw.comp(c)}}
  if(R()<dt*8)spark(G.x,G.y,volt(c)>50?160:50)}
 if(G.tool===1&&G.down&&shut)nag('Unscrew the case first (1).');
 if(G.tool===2&&G.down){
  if(shut)nag('Unscrew the case first (1).');
  else if(c&&!c.fire){siz=1;
   if(c.f==='charged'){return explode('That HV capacitor was charged.')}
   if(c.f==='short'){A.zap();G.arc=.2;G.shake=9;G.cust.pat-=1.5;return ignite(c)}
   c.heat+=dt*58;if(R()<dt*40)spark(G.x,G.y,170);if(R()<dt*9)P('smoke',G.x,G.y,rr(-10,10),-40,.8,6);
   if(c.t==='ic'&&c.f)nag('Main IC not in stock: R.I.P.!');
   else if(c.f){c.p+=dt/.8;if(c.p>=1){const free=c.f==='loose';c.p=0;c.f=null;c.isNew=true;c.known=null;A.fixed();
     if(free)fl('Fixed!','good',...at(c));else book('part',...at(c));
     draw.comp(c);for(let i=0;i<14;i++)spark(...at(c),200)}}
   if(c.heat>=100)ignite(c)}
 }
 if(G.tool===3&&G.down){const b=$('bench').getBoundingClientRect();
  if(G.y>b.top&&G.y<b.bottom&&G.x>b.left&&G.x<b.right){spray=1;
   for(let i=0;i<3;i++)P('foam',G.x,G.y,rr(-110,110),rr(-110,90),rr(.35,.8),rr(7,17));
   for(const k of d.comps)douse(k,dt,k===c?1:.45)}}
 G.read=read;const v=read?volt(read):0,on=read&&G.readT>.16;
 A.set('beep',on&&v>0&&v<=50?.035:0);A.set('hum',on&&v>50?.16:0);A.set('spray',spray*.4);A.set('siz',siz*.22);
}
let nagT=0;const nag=t=>{if(nagT<=0){msg(t,'bad');A.tick();nagT=1.6}};
function select(i){G.tool=i;A.click();draw.tools()}
document.addEventListener('pointerdown',e=>{
 A.init();if(G.st!=='SHIFT_ACTIVE'||G.pause)return;
 G.x=e.clientX;G.y=e.clientY;G.mouse=e.pointerType==='mouse';
 const t=e.target.closest('[data-tool]');if(t){select(+t.dataset.tool);G.down=true;G.sweep=0}
 else if(e.target.closest('#bench')){G.down=true;G.sweep=0;e.preventDefault();if(G.tool===0&&playing()){useScrew(G.x,G.y)}}
 else if(e.target.closest('#jump'))jump();else if(e.target.closest('#rip'))ewaste();
 G.over=G.mouse&&!!e.target.closest('#bench');
});
document.addEventListener('pointermove',e=>{const px=G.x,py=G.y;G.x=e.clientX;G.y=e.clientY;G.mouse=e.pointerType==='mouse';G.over=G.mouse&&!!e.target.closest?.('#bench');
 if(G.down&&G.tool===0&&playing()){const n=Math.ceil(Math.hypot(G.x-px,G.y-py)/14);for(let i=1;i<=n;i++)useScrew(px+(G.x-px)*i/n,py+(G.y-py)*i/n)}});
for(const n of['pointerup','pointercancel'])document.addEventListener(n,()=>{G.down=false;G.sweep=0});
document.addEventListener('click',()=>A.init(),true);/* capture: before the button itself; iOS only starts and resumes audio on click */
document.addEventListener('contextmenu',e=>{if(e.target.closest('#app'))e.preventDefault()});
/* keyboard activation of buttons (Enter): click with detail 0 */
document.addEventListener('click',e=>{if(e.detail)return;const t=e.target.closest('[data-tool]');if(t)select(+t.dataset.tool);else if(e.target.closest('#jump'))jump();else if(e.target.closest('#rip'))ewaste()});
addEventListener('keydown',e=>{
 if(e.key.toLowerCase()==='m'){toggleSound();return}
 if(G.st!=='SHIFT_ACTIVE'&&G.st!=='DEVICE_EXPLOSION')return;
 if(e.code==='Space'){e.preventDefault();document.activeElement?.blur?.();if(!e.repeat)G.pause?resume():jump();return}
 if(e.repeat)return;const k=e.key.toLowerCase();
 if(k==='p'||k==='escape')return G.pause?resume():pause();
 if(G.pause)return;if(k>='1'&&k<='4'&&k.length===1)select(k-1);if(k==='r'&&!e.ctrlKey&&!e.metaKey)ewaste();
});
function toggleSound(){A.on=!A.on;if(A.m)A.m.gain.value=A.on?.5:0;$('bSnd').classList.toggle('off',!A.on)}
$('bSnd').onclick=e=>{toggleSound();e.currentTarget.blur()};
$('bPause').onclick=e=>{e.currentTarget.blur();pause()};
function pause(){if(G.st!=='SHIFT_ACTIVE'||G.pause)return;G.pause=true;G.down=false;A.hush();showOv('<div class="mon"><div class="tube"><h1>Paused</h1>'+howto()+'</div><div class="foot"><span>The customer is waiting. Patiently, for once.</span><button class="go" id="go">Resume</button></div></div>',resume)}
function resume(){if(!G.pause)return;G.pause=false;hideOv();last=performance.now()}
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});

/* ============ 5. DOM ============ */
const draw={
 hud(){$('hShift').textContent=G.shift;$('hCash').textContent=money(G.bank);$('hCash').className=G.bank<0?'neg':'';$('hRent').textContent=money(rent(G.shift))},
 tools(){document.querySelectorAll('[data-tool]').forEach((b,i)=>{b.classList.toggle('sel',i===G.tool);b.setAttribute('aria-pressed',i===G.tool)})},
 face(){const c=G.cust,m=c.happy?3:c.pat/c.max>.6?2:c.pat/c.max>.3?1:0;if(m!==c.mood){c.mood=m;$('cust').dataset.mood=m}},
 device(){const d=G.dev,D=d.D,[x,y,w,h]=D.pcb,n=d.comps.length,rows=Math.ceil(n/D.cols);
  d.comps.forEach((c,i)=>{const r=i/D.cols|0,inRow=r===rows-1?n-r*D.cols:D.cols;c.w=w/inRow;c.h=h/rows;c.x=x+c.w*(i%D.cols+.5);c.y=y+c.h*(r+.5)});
  View.device(d,NAMES);draw.screws()},
 comps(){G.dev.comps.forEach(draw.comp)},
 comp:View.part,
 screws(){View.screws(G.dev,lidShut())}
};
let msgT=0;
function msg(t,k=''){$('msg').className=k;$('msg').firstElementChild.textContent=t;msgT=k?1.9:1.3}
const early=()=>G.shift===1&&G.served<=2;
function hint(){const d=G.dev;if(!early())return'';
 const c=d.comps,ic=c.at(-1);if(c.some(k=>k.fire))return'Fire! Hold the extinguisher on it (4)';
 if(d.doom&&ic.known===0)return'Main IC is dead: press R.I.P.';
 if(!c.some(k=>k.f))return allShut()?'Case closed. JUMP-START!':'All good! Close the case (1)';
 if(lidShut())return'Remove the 4 screws (1)';
 if(c.some(k=>k.f==='short'))return'Sparks? Extinguish first (4)';
 const b=c.find(k=>k.t!=='ic'&&(k.f==='melt'||k.f==='loose'||(k.f&&k.known===0)));
 if(b)return'Solder (3): '+NAMES[b.t].toLowerCase();
 return'Measure every part (2)'}
function fl(t,k,x,y){const b=$('bench').getBoundingClientRect(),e=document.createElement('div');e.className='fl '+(k||'');e.textContent=t;e.style.left=(x?x-b.left:b.width/2)+'px';e.style.top=(y?y-b.top:b.height*.42)+'px';$('bench').append(e);setTimeout(()=>e.remove(),1100)}
function flash(c,o){if(calm)o*=.3;const f=$('flash');f.style.transition='none';f.style.background=c;f.style.opacity=o;void f.offsetWidth;f.style.transition='opacity .35s';f.style.opacity=0}

/* screens */
const howto=()=>'<ul class="how">'+TOOL.map((t,i)=>`<li>${View.icon(i)}<span>${t.how}</span></li>`).join('')+'</ul>';
function showOv(h,go){$('ov').innerHTML=h;$('ov').className='show';$('ov').scrollTop=0;const b=$('go'),t=performance.now();b.insertAdjacentHTML('afterend','<a class="home" href="../#west-wing">Back to the house</a>');
 b.onclick=()=>{if(performance.now()-t<400)return;/* a stray space or tap from play must not dismiss the receipt */A.click();go()};b.focus({preventScroll:true})}
function hideOv(){$('ov').className='';$('ov').innerHTML='';document.activeElement?.blur?.()}
function menu(){setState('MENU');G.dev=makeDevice();G.cust=null;draw.device();View.setPose('');G.dev=null;
 showOv(`<div class="mon"><div class="tube"><h1>Can We Fix This?</h1><p>Open the case, find what is broken, repair it and give it a jolt. Is the main IC dead? Then it is R.I.P. Earn enough for the rent in every 90-second shift.</p>${howto()}</div><div class="foot"><span>${G.best?'Record: '+money(G.best)+' earned':'Keys 1-4, space, R and P. Or just tap.'}</span><button class="go" id="go">Open the shop</button></div></div>`,newGame)}
function bon(t,sub,p,h,btn,go){const row=(l,v,c='')=>`<div class="${c||(v<0?'neg':'')}"><span>${l}</span><span>${money(v)}</span></div>`;
 showOv(`<div class="bon"><h2>${t}</h2><p>${sub}</p>${Object.entries(LEDGER).map(([k,[v,l]])=>row(G.stats[k]+'x '+l,v*G.stats[k],G.stats[k]?'':'nul')).join('')}${row('Shift profit',p,'tot')}${h?row('Rent',-h):''}${row('In the till',G.bank,'tot')}${G.st==='GAME_OVER'?row('Total earned',G.score)+row('Record',G.best):row('Rent next shift',rent(G.shift+1))}<button class="go" id="go">${btn}</button></div>`,go)}

/* ============ 6. CANVAS: oscilloscope and clock ============ */
const P=View.emit;
const spark=(x,y,v=200)=>{const a=R()*6.283,s=v*rr(.3,1);P('spark',x,y,Math.cos(a)*s,Math.sin(a)*s-60,rr(.2,.6),rr(1.5,3),pick(['#fff','#ffe36b','#ffb02e','#9fe8ff']))};
function fit(cv,c){const w=cv.clientWidth,h=cv.clientHeight,q=Math.min(2,devicePixelRatio||1);if(cv.width!==(w*q|0)||cv.height!==(h*q|0)){cv.width=w*q|0;cv.height=h*q|0}c.setTransform(q,0,0,q,0,0);return[w,h]}
/* 7-segment digits */
const SEG={0:'abcdef',1:'bc',2:'abged',3:'abgcd',4:'fgbc',5:'afgcd',6:'afgedc',7:'abc',8:'abcdefg',9:'abcdfg','-':'g',' ':''};
function seg(c,s,x,y,h,on,off){const w=h*.52,t=h*.12;for(const ch of s){if(ch===':'||ch==='.'){c.fillStyle=on;if(ch===':')c.fillRect(x,y+h*.28,t,t);c.fillRect(x,y+h*(ch===':'?.62:.9),t,t);x+=t*2.2;continue}
 const S=SEG[ch]||'',r=(k,a,b,p,q)=>{c.fillStyle=S.includes(k)?on:off;c.fillRect(x+a,y+b,p,q)};r('a',t,0,w-2*t,t);r('g',t,h/2-t/2,w-2*t,t);r('d',t,h-t,w-2*t,t);r('f',0,t,t,h/2-1.500*t);r('b',w-t,t,t,h/2-1.500*t);r('e',0,h/2+t/2,t,h/2-1.500*t);r('c',w-t,h/2+t/2,t,h/2-1.500*t);x+=w+t*1.4}return x}
const sc=$('scope'),S=sc.getContext('2d'),ck=$('clock'),C=ck.getContext('2d');
function drawScope(dt,t){const[w,h]=fit(sc,S),c=G.read&&G.readT>.16?G.read:null,v=c?volt(c):0,hot=c&&v>50;
 S.fillStyle='#07180f';S.fillRect(0,0,w,h);S.strokeStyle='#123d25';S.lineWidth=1;S.beginPath();for(let x=.5;x<w;x+=16){S.moveTo(x,0);S.lineTo(x,h)}for(let y=.5;y<h;y+=16){S.moveTo(0,y);S.lineTo(w,y)}S.stroke();
 const col=!c?'#3d9b60':hot?'#ffcf33':v?'#6dff9c':'#ff6b55',dh=clamp(Math.min(h*.3,(w-80)/3.4),16,46);
 const e=seg(S,c?String(Math.round(v+(hot?rr(-3,3):0))).padStart(4,' '):'----',10,9,dh,col,'#0f2a1b');S.fillStyle=col;S.font='bold '+(dh*.6|0)+'px Tahoma,sans-serif';S.fillText('V',e+2,9+dh);
 /* analogue needle */
 G.needle+=((c?Math.log10(1+v)/3.33:0)-G.needle)*Math.min(1,dt*12);const nx=w-34,ny=9+dh,nr=Math.min(28,dh);S.lineWidth=3;for(const[a,b,k]of[[0,.12,'#ff6b55'],[.12,.5,'#6dff9c'],[.5,1,'#ffcf33']]){S.strokeStyle=k;S.beginPath();S.arc(nx,ny,nr,Math.PI*(1.12+a*.76),Math.PI*(1.12+b*.76));S.stroke()}
 const an=Math.PI*(1.12+clamp(G.needle+(hot?rr(-.03,.03):0),0,1)*.76);S.strokeStyle='#fff';S.lineWidth=2;S.beginPath();S.moveTo(nx,ny);S.lineTo(nx+Math.cos(an)*nr,ny+Math.sin(an)*nr);S.stroke();
 S.font='bold 13px Tahoma,sans-serif';S.fillStyle=col;const st=!c?'Measure a part':NAMES[c.t]+': '+(c.fire?'on fire!':hot?'danger!':v?'good':'dead');S.fillText(st,10,h-8);
 const y0=(9+dh+h-20)/2+3,am=Math.max(6,(h-dh-34)*.4);S.strokeStyle=col;S.lineWidth=2;S.beginPath();for(let x=0;x<=w;x+=3){let y=0;if(c)y=hot?rr(-1,1):v?Math.sign(Math.sin(x*.11+t*9))*.7+Math.sin(x*.4+t*20)*.12:0;S.lineTo(x,y0-y*am)}S.stroke();
 if(hot&&R()<.5){const b=sc.getBoundingClientRect();if(R()<.12)spark(b.left+R()*b.width,b.top+y0,120)}
 S.fillStyle='#0003';for(let y=0;y<h;y+=3)S.fillRect(0,y,w,1)}
function drawClock(){const[w,h]=fit(ck,C),s=Math.ceil(G.left);C.fillStyle='#1b0705';C.fillRect(0,0,w,h);seg(C,(s/60|0)+':'+String(s%60).padStart(2,'0'),9,6,h-12,s<=10&&s%2?'#ffb09f':'#ff4a2e','#33100b')}

/* ============ 7. MAIN LOOP ============ */
function step(dt){
 nagT-=dt;G.lock-=dt;G.arc-=dt;
 if(G.pause||(G.st!=='SHIFT_ACTIVE'&&G.st!=='DEVICE_EXPLOSION'))return;
 if(G.st==='SHIFT_ACTIVE'){G.left-=dt;const s=Math.ceil(G.left);if(s<=10&&s!==G.ticked&&s>0){G.ticked=s;A.tone(s<=3?1400:1000,.05,{v:.12})}
  if(G.left<=0){G.left=0;return endShift()}}
 if(G.wait>0){A.hush();G.wait-=dt;if(G.wait<=0){G.st='SHIFT_ACTIVE';nextCustomer()}return}
 const d=G.dev;
 if(G.lock<=0)useTool(dt);else A.hush();
 if(G.st!=='SHIFT_ACTIVE'||d.done)return;
 let worst=0;const shut=lidShut(),held=G.tool===2&&G.down&&!shut&&hitComp();
 for(const c of d.comps){const[x,y]=at(c);
  c.foam=Math.max(0,c.foam-dt*.5);
  if(c.fire){c.burn+=dt/burnTime();worst=Math.max(worst,c.burn);if(R()<dt*34)P('fire',x+rr(-18,18),y-6,rr(-15,15),rr(-90,-40),rr(.3,.6),rr(7,15));if(R()<dt*14)P('smoke',x,y-24,rr(-22,22),rr(-80,-40),rr(.8,1.5),rr(9,17));if(c.burn>=1)return explode(NAMES[c.t]+' burned through.')}
  else if(c.f==='short'){if(!c.foam)c.heat+=dt*(5+G.shift*.7);if(R()<dt*13)spark(x+rr(-16,16),y-8,shut?120:190);if(R()<dt*3)P('smoke',x,y-15,rr(-12,12),-45,1,8);if(R()<dt*.8)A.noise(.05,{t:'bandpass',f:3000,q:3,v:.25});if(c.heat>=100)ignite(c)}
  else{if(c!==held)c.heat=Math.max(0,c.heat-dt*18);if(c.f==='charged'&&!shut&&R()<dt*4)spark(x+20,y-20,70);if((c.f==='melt'||c.heat>50)&&R()<dt*1.6)P('smoke',x,y-14,rr(-8,8),-36,1.1,6)}
  }
 A.set('fire',worst?.35:0);$('crit').style.display=worst?'block':'none';$('crit').firstElementChild.style.transform='scaleX('+worst+')';
 G.cust.pat-=dt;const p=clamp(G.cust.pat/G.cust.max,0,1);$('pat').style.setProperty('--p',p);$('pat').style.setProperty('--c',p>.45?'#5fd16f':p>.22?'#f2b51d':'#ff5a40');draw.face();
 if(G.cust.pat<=0)return walkout();
 if(msgT>0)msgT-=dt;if(msgT<=0){const t=hint()||d.D.name;const m=$('msg');if(m.firstElementChild.textContent!==t||m.className){m.className='';m.firstElementChild.textContent=t}}
}
let last=performance.now();
function frame(now){requestAnimationFrame(frame);const real=(now-last)/1000,dt=Math.min(.05,real);last=now;
 step(dt);const play=G.st==='SHIFT_ACTIVE'&&!G.pause;
 if(G.st!=='SHIFT_ACTIVE'||G.dev?.done)$('crit').style.display='none';
 drawScope(dt,now/1000);drawClock();
 G.shake=Math.max(0,G.shake-dt*40);
 $('bench').classList.toggle('mouse',play&&G.mouse);
 $('bench').dataset.teach=play&&early()&&G.tool===0&&!G.dev.done?G.dev.comps.some(c=>c.f)?'in':'out':'';
 View.frame(dt,real,G,play&&!G.dev?.done&&(G.over||(G.down&&G.y>$('bench').getBoundingClientRect().top)),$('bench').dataset.teach);
}

/* ============ 8. START ============ */
try{window.IIDY_VIEW=await View.init()}catch(e){$('load').textContent='This browser cannot show the 3D workshop (WebGL 2 required). '+e.message;throw e}
$('tools').innerHTML=TOOL.map((t,i)=>`<button class="box" data-tool="${i}" aria-label="${t.n}"><kbd>${i+1}</kbd>${View.icon(i)}${t.n}</button>`).join('');
window.IIDY=G;/* for test scripts only */
draw.tools();
const boot=d=>{G.stats=newStats();draw.hud();if(d&&d.shift>=1){G.shift=d.shift;G.bank=d.bank;G.score=d.score;startShift();pause()}else menu();$('load').remove();requestAnimationFrame(frame)};
window.claude?.hot?.snapshot?.(()=>G.st==='SHIFT_ACTIVE'||G.st==='DEVICE_EXPLOSION'?{shift:G.shift,bank:G.bank-profit(),score:G.score}:G.st==='SHIFT_SUMMARY'?{shift:G.shift+1,bank:G.bank,score:G.score}:{});
if(window.claude?.hot?.ready)window.claude.hot.ready(boot);else boot(window.claude?.hot?.data);
