// Lobby: outside -> grand hall -> West Wing corridor -> behind a door (= a game).
import * as T from 'three';
import * as X from './textures.js';
import {Post} from './post.js';
import {U,V,calm,rnd} from './kit.js';
import {buiten} from './buiten.js';
import {hal,B} from './hal.js';
import {foyer,WEST} from './foyer.js';
import {G as Geluid} from './geluid.js';
const $=i=>document.getElementById(i),clamp=T.MathUtils.clamp,ease=t=>t*t*(3-2*t);
const klein=matchMedia('(pointer:coarse)').matches||Math.min(innerWidth,innerHeight)<500;
const LY=2.47,GY=4.56,halls={},HASH={west:'#west-wing',left:'#upper-left',right:'#upper-right'},BUITEN=['buiten','onderweg','bel','tuin','bord'],SAVE='haunted-house',OUD=['can-we-fix-this-best','is-it-dead-yet-best','is-it-dead-yet-save','the-endless-stairs-best','the-endless-stairs-scares','the-east-wing-save'];/* records from before there were names; the first player gets them */
const boek=()=>{try{return JSON.parse(localStorage.getItem(SAVE))||{}}catch{return{}}},schrijf=b=>{try{localStorage.setItem(SAVE,JSON.stringify(b))}catch{}};
let r,post,cam,bui,ha,fo,games=[],vleugel='west',waar='buiten',level=2,ratio=1,W=1,H=1,D0=22,vlucht=null,gekozen=null;
let loop=0,snel=0,kijk=0,kijkNaar=0,mx=0,my=0,sleep=null,flits=0,volgFlits=7,knip=4,vorigeStap=0;
const pos=V(0,2,22),oog=V(0,5.5,0),HOOG=1.68;
const buitenPos=()=>V(0,2.1,D0),buitenOog=()=>V(.1,W/H<.8?6.6:6.3,0);
/** fly the camera along points; jump straight there with reduced motion */
function vlieg(ps,ogen,duur,klaar){if(calm){pos.copy(ps.at(-1));oog.copy(ogen.at(-1));klaar?.();return}vlucht={p:new T.CatmullRomCurve3([pos.clone(),...ps]),o:new T.CatmullRomCurve3([oog.clone(),...ogen]),t:0,duur,klaar}}
const doek=(aan,na)=>{$('doek').className=aan?'aan':'';if(na)setTimeout(na,calm?60:650)};
const onthoud=h=>{try{history.replaceState(null,'',h||location.pathname)}catch{}};

function toon(){document.body.dataset.waar=waar;$('bel').hidden=waar!=='bel';$('kaart').hidden=waar!=='deur'&&waar!=='kelder'&&waar!=='bord'}
/** the card of a door. With more than one game behind it (the basement), you choose at the top */
function kaart(d){const l=d.games?.length>1?d.games:[],k=$('keuze');k.hidden=!l.length;if(k.d!==d||k.childElementCount!==l.length){k.d=d;k.replaceChildren(...l.map(g=>{const a=document.createElement('button');a.type='button';a.textContent=g.name;a.onclick=()=>{if(d.naar)return;d.game=g;kaart(d)};return a}))}l.forEach((g,i)=>k.children[i].setAttribute('aria-pressed',g===d.game));const b=boek(),best=b.players?.[b.player||'Guest']?.best?.[d.game.folder];$('kNaam').textContent=d.game.name;$('kTekst').textContent=(d.game.text||'')+(best?` Your best: ${best}.`:'');$('speel').href=d.game.folder+'/?v='+(self.VERSION||'')}
/* ---------- the front door: ring, and the house asks who you are. Progress is kept per name, in this browser. ---------- */
/* what the house says when you have been here before: a recording and the same words on the screen, with your name */
const TERUG=[['back1',n=>`You came back, ${n}.`],['back2',n=>`The house has missed you, ${n}.`],['back3',n=>`Still alive, ${n}? Come in, then.`]];let groet=TERUG[Math.random()*3|0];
/** the recordings start with a breath of .75 s; the text appears with the first word */
function spreek(lijn,na=0,t){Geluid.stem(lijn,na);if(t)setTimeout(()=>zeg(t,4500),calm?0:(na+.7)*1000)}
function wie(){const n=boek().player;$('wie').hidden=!n;$('wieNaam').textContent=n||''}
function bel(){if(waar!=='buiten')return;Geluid.start();Geluid.bel();const n=boek().player;if(n){spreek(groet[0],.35,groet[1](n));groet=TERUG[(TERUG.indexOf(groet)+1+(Math.random()*2|0))%3];setTimeout(naarBinnen,calm?0:1900);return}waar='bel';toon();spreek('who',.4);Geluid.haal('in');setTimeout(()=>$('naam').focus({preventScroll:true}),calm?0:1300)}
function komBinnen(e){e.preventDefault();const n=$('naam').value.trim().replace(/\s+/g,' ').slice(0,20);if(!n)return $('naam').focus();const b=boek();b.v=1;b.player=n;b.players??={};if(!b.players[n]){const eerste=!Object.keys(b.players).some(k=>k!=='Guest');b.players[n]={since:new Date().toISOString().slice(0,10),best:{},...(b.players.Guest||{})};delete b.players.Guest;if(eerste)for(const k of OUD)try{const v=localStorage.getItem(k);if(v!==null)localStorage.setItem(k+'@'+n,v)}catch{}}schrijf(b);wie();$('naam').blur();waar='buiten';toon();spreek('in',0,`Come in, ${n}. Mind the stairs.`);naarBinnen()}
function anders(){const b=boek();delete b.player;schrijf(b);$('naam').value='';wie()}
/* ---------- the garden: a signpost with a board for every game out here ---------- */
/* you stand just inside the fence (it runs along z = 14.5). With more boards you stand further to the left, never outside */
const tuinPos=()=>{const b=bui.bord,e=bui.extra,sm=W/H<.8;return[V(sm?.45-e*.9:1.2-e*.7,1.75+e*.3,sm?13.5:13.1),V(b.x+.05,2.05+e*.42,b.z)]};
/** the way through the open gate; its two leaves leave 2.1 m free around x = .1 */
const POORT=[[.1,1.95,16.4],[.12,1.85,14.5]].map(p=>V(...p)),pad=()=>[V(.1,2.05,(D0+16.4)/2),...POORT];
function inTuin(){const[p,o]=tuinPos();waar='tuin';vlucht=null;sluitDeur();pos.copy(p);oog.copy(o);onthoud('#garden');maat();toon();doek(false)}
function naarTuin(){if(waar!=='buiten')return;const[p,o]=tuinPos();waar='onderweg';toon();Geluid.start();for(let i=0;i<8;i++)setTimeout(()=>Geluid.stap(),i*430+300);vlieg([...pad(),p],[V(.2,5.6,0),V(.5,4,0),V(1.7,2.9,4.2),o],3.8,()=>{waar='tuin';onthoud('#garden');toon()})}
function uitTuin(){if(waar!=='tuin')return;waar='onderweg';toon();vlieg([...pad().reverse(),buitenPos()],[V(1.7,2.9,4.2),V(.5,4,0),V(.2,5.6,0),buitenOog()],2.9,()=>{waar='buiten';onthoud('');maat();toon()})}
function naarBord(d){if(waar!=='tuin'&&waar!=='bord')return;sluitDeur();gekozen=d;waar='bord';kaart(d);toon();const b=bui.bord,sm=W/H<.8;vlieg([sm?V(.75-bui.extra*.7,1.8+bui.extra*.4,13):V(b.x-.75,1.8+bui.extra*.4,b.z+3.9)],[V(b.x+.05,d.y-(sm?.95:.55),b.z)],1.3,()=>{if(gekozen===d)$('speel').focus({preventScroll:true})})}
export function naarBinnen(){if(waar!=='buiten')return;waar='onderweg';toon();Geluid.start();setTimeout(()=>Geluid.kraak(),calm?0:1500);bui.gaOpen=1;
 vlieg([V(.1,2,D0*.55),V(.1,2.1,7),V(.1,2.5,3.2),V(.1,2.55,1.1)],[V(.1,4.6,0),V(.1,2.7,0),V(.1,2.5,-3),V(.1,2.45,-6)],4.6);setTimeout(()=>doek(true,()=>inFoyer(true)),calm?0:3900)}
/* ---------- grand hall: walk around freely ---------- */
let px=0,pz=7.1;
function inFoyer(intro,x=0,z=7.1,yaw=0){waar='foyer';vlucht=null;fo.dicht();px=x;pz=z;kijk=kijkNaar=yaw;snel=0;pos.set(px,HOOG,pz);staan();onthoud('#hall');maat();toon();doek(false);if(intro&&!calm){const o=oog.clone();pos.set(0,HOOG+.1,7.9);oog.set(0,7,-6);vlieg([V(0,HOOG,7.1)],[o],3.4)}}
const staan=()=>{const c=Math.cos(kijk);oog.set(pos.x+Math.sin(kijk)*6,HOOG+.25+.95*Math.max(0,c),pos.z-c*6)};
function naarFoyer(){if(waar!=='hal'&&waar!=='deur')return;doek(true,()=>{sluitDeur();vleugel==='west'?inFoyer(false,-2.6,3.6,.32):inFoyer(false,0,3,0)})}
/* ---------- upstairs: the landing, then the left or the right wing ---------- */
function naarBoven(){if(waar!=='foyer')return;waar='naarboven';toon();Geluid.start();for(let i=0;i<6;i++)setTimeout(()=>Geluid.stap(),i*430+200);vlieg([V(0,HOOG+.2,-1.2),V(0,3.1,-3.6),V(0,LY+HOOG,-6)],[V(0,2.4,-6),V(0,4.2,-8),V(0,LY+HOOG+.9,-9)],2.9,()=>{waar='overloop';toon()})}
function naarVleugel(k){if(waar!=='overloop')return;waar='naarboven';fo.boven=k;toon();for(let i=0;i<7;i++)setTimeout(()=>Geluid.stap(),i*430);vlieg([V(k*2.4,LY+HOOG+.6,-7),V(k*4.6,GY+HOOG,-7.05),V(k*5.9,GY+HOOG,-7.05)],[V(k*5,GY+1.5,-7.05),V(k*9,GY+HOOG,-7.05),V(k*12.8,GY+HOOG,-7.05)],3.1,()=>inHal(k<0?'left':'right'))}
function naarBeneden(){if(waar!=='overloop')return;doek(true,()=>inFoyer(false,0,2.6,0))}
function naarWest(){if(waar!=='foyer')return;waar='naarwest';toon();Geluid.start();setTimeout(()=>{fo.naar=1;Geluid.kraak()},calm?0:900);vlieg([V((pos.x-2.6)/2,HOOG,(pos.z+WEST)/2),V(-2.9,HOOG,WEST)],[V(-5,2.1,WEST),V(-8,2,WEST)],1.9,()=>vlieg([V(-5.9,HOOG,WEST)],[V(-12.8,HOOG,WEST)],1.6,()=>inHal('west')))}
/** the basement door shows a card, like the game doors in the West Wing */
function naarKelder(){const d=fo.kelder;if(waar!=='foyer')return;if(!d.game){Geluid.kraak();zeg('The basement is locked.');return}sluitDeur();gekozen=d;kaart(d);waar='kelder';toon();vlieg([V(4.1,HOOG,Math.min(pos.z,1)),V(4.05,HOOG,-2.2),V(W/H<.8?2.7:3.7,HOOG,-3.95)],[V(6.4,1.6,-3),V(7,1.5,-4),V(8,W/H<.8?.55:1.3,-4)],2.7,()=>{if(gekozen===d)$('speel').focus({preventScroll:true})})}
/** the East Wing works the same way, once a game has moved in */
function naarOost(){const d=fo.oost;if(waar!=='foyer')return;if(!d.game){Geluid.kraak();zeg('The East Wing is closed and not accessible for now. Try the West Wing.');return}sluitDeur();gekozen=d;kaart(d);waar='kelder';toon();const x=W/H<.8?.2:1.9;setTimeout(()=>{if(gekozen===d){d.kier=1;Geluid.kraak()}},calm?0:1100);vlieg([V((pos.x+x)/2,HOOG,(pos.z+WEST)/2),V(x,HOOG,WEST)],[V(5,2.1,WEST),V(8,W/H<.8?1.2:1.75,WEST)],1.9,()=>{if(gekozen===d)$('speel').focus({preventScroll:true})})}
function tikFoyer({what,info}){if(what==='west')naarWest();else if(what==='basement')naarKelder();else if(what==='east')naarOost();else if(what==='out')naarBuiten();else if(what==='notice')vlieg([V(-4.35,2,WEST-2.65)],[V(-8,2.25,WEST-2.8)],1.5,()=>{px=-4.2;pz=WEST-2.6;kijk=kijkNaar=-Math.PI/2;snel=0;stil=true});else if(what==='statue')zeg(info);else naarBoven()}
let stil=false;
function vulLijst(){$('lijst').replaceChildren(...ha.deuren.filter(d=>d.game).map(d=>{const a=document.createElement('button');a.textContent=d.game.name;a.onclick=()=>naarDeur(d);return a}))}
function inHal(w=vleugel){vleugel=halls[w]?w:'west';ha=halls[vleugel];vulLijst();waar='hal';vlucht=null;loop=0;snel=0;kijk=kijkNaar=0;pos.set(0,HOOG,.9);oog.set(0,HOOG,-6);onthoud(HASH[vleugel]);maat();toon();doek(false)}
function naarBuiten(){if(waar!=='foyer')return;doek(true,()=>{waar='buiten';sluitDeur();bui.gaOpen=0;bui.open=0;vlucht=null;pos.copy(buitenPos());oog.copy(buitenOog());onthoud('');maat();toon();doek(false)})}
function sluitDeur(){if(gekozen)gekozen.naar=gekozen.kier=0;gekozen=null;document.querySelectorAll('#lijst button').forEach(b=>b.removeAttribute('aria-current'))}
function naarDeur(d){if(waar!=='hal'&&waar!=='deur')return;if(!d.game){Geluid.kraak();zeg('This door is still locked. Another game will move in here.');return}
 sluitDeur();gekozen=d;waar='deur';kaart(d);document.querySelectorAll('#lijst button')[ha.deuren.filter(x=>x.game).indexOf(d)]?.setAttribute('aria-current','true');toon();
 const x=-d.k*(W/H<.8?2.1:1.25);vlieg([V(x*.4,HOOG,(pos.z+d.z)/2),V(x,HOOG,d.z)],[V(d.k*1.2,HOOG,d.z-1),V(d.k*B,W/H<.8?1.25:1.62,d.z)],1.7,()=>{if(gekozen===d)$('speel').focus({preventScroll:true})})}
function terug(){if(waar==='bord'){const[p,o]=tuinPos();sluitDeur();waar='tuin';toon();return vlieg([p],[o],1.1)}if(waar==='kelder')return doek(true,()=>{const o=gekozen?.oost;sluitDeur();o?inFoyer(false,-1.6,4.2,.95):inFoyer(false,2.4,3.6,.75)});if(waar!=='deur')return;const z=gekozen.z;sluitDeur();waar='hal';toon();loop=clamp(-z-2.6,0,ha.L-7);snel=0;vlieg([V(0,HOOG,.9-loop)],[V(0,HOOG,-6-loop)],1.2)}
function speel(e){if(!gekozen||e.ctrlKey||e.metaKey||e.shiftKey)return;e.preventDefault();const d=gekozen,url=$('speel').href,trap=d.kelder&&!d.oost;if(d.naar)return;d.naar=1;Geluid.start();if(d.bord)for(let i=0;i<3;i++)setTimeout(()=>Geluid.stap(),i*400);else if(!d.kier)Geluid.kraak();document.body.dataset.waar='weg';setTimeout(()=>{if(gekozen===d)d.bord?/* walk the way the board points */vlieg([V(bui.bord.x+(d.k>0?1.6:-2.5),1.7,bui.bord.z+1.4)],[V(bui.bord.x+(d.k>0?6:-8),1.5,bui.bord.z-3)],1.2):d.oost?vlieg([V(6,HOOG,d.z)],[V(12,1.7,d.z)],1.2):trap?/* up to the doorstep, and look down the stairs */vlieg([V(5.2,1.76,d.z),V(6.15,1.6,d.z)],[V(8,1.15,d.z),V(8.1,-.3,d.z),V(8.25,-.95,d.z)],1.85):vlieg([V(d.k*(B-.3),HOOG,d.z)],[V(d.k*(B+3),HOOG,d.z)],1.1)},calm?0:trap?380:750);setTimeout(()=>doek(true,()=>location.href=url),calm?0:trap?2000:1250)}
let zegT;const zeg=(t,ms=2600)=>{$('zeg').textContent=t;$('zeg').className='aan';clearTimeout(zegT);zegT=setTimeout(()=>$('zeg').className='',ms)};

/* ---------- input ---------- */
const ray=new T.Raycaster(),nd=new T.Vector2();
const raak=(x,y)=>{cam.updateMatrixWorld();nd.set(x/W*2-1,1-y/H*2);ray.setFromCamera(nd,cam);const h=ray.intersectObjects(waar==='buiten'?[bui.plaat]:waar==='tuin'||waar==='bord'?bui.borden:waar==='foyer'?fo.hits:waar==='hal'||waar==='deur'?ha.deuren.map(d=>d.hit):[])[0];return h?.object};
function invoer(){const c=$('gl');
 c.addEventListener('pointerdown',e=>{sleep={x:e.clientX,y:e.clientY,ver:0};if(waar==='foyer'&&vlucht){vlucht=null;px=T.MathUtils.clamp(pos.x,-4.2,4.2);pz=pos.z;kijk=kijkNaar=Math.atan2(oog.x-pos.x,pos.z-oog.z)}c.setPointerCapture(e.pointerId)});
 addEventListener('pointermove',e=>{mx=e.clientX/W-.5;my=e.clientY/H-.5;if(sleep){const dx=e.clientX-sleep.x,dy=e.clientY-sleep.y;sleep.x=e.clientX;sleep.y=e.clientY;sleep.ver+=Math.abs(dx)+Math.abs(dy);if((waar==='hal'||waar==='foyer')&&sleep.ver>8){stil=false;snel+=dy*.028;kijkNaar=waar==='hal'?clamp(kijkNaar+dx*.005,-1.35,1.35):kijkNaar-dx*.006}}else if(e.pointerType==='mouse')c.style.cursor=raak(e.clientX,e.clientY)?'pointer':''});
 const los=e=>{if(!sleep)return;const tik=sleep.ver<9&&e.type==='pointerup';sleep=null;if(!tik)return;if(waar==='overloop')return naarVleugel(e.clientX<W/2?-1:1);const o=raak(e.clientX,e.clientY);if(!o)return;if(waar==='buiten')bel();else if(o.userData.bord)naarBord(o.userData.bord);else if(waar==='foyer')tikFoyer(o.userData);else if(o.userData.deur!==gekozen)naarDeur(o.userData.deur)};c.addEventListener('pointerup',los);c.addEventListener('pointercancel',los);
 addEventListener('wheel',e=>{if(waar==='hal'||waar==='foyer'){stil=false;snel+=clamp(e.deltaY,-120,120)*.018}},{passive:true});
 const vast=new Set();addEventListener('keydown',e=>{if(e.key==='Escape')return waar==='deur'||waar==='kelder'||waar==='bord'?terug():waar==='tuin'?uitTuin():waar==='hal'?naarFoyer():waar==='overloop'?naarBeneden():waar==='bel'?(waar='buiten',toon()):naarBuiten();vast.add(e.key.toLowerCase())});addEventListener('keyup',e=>vast.delete(e.key.toLowerCase()));addEventListener('blur',()=>vast.clear());
 $('binnen').onclick=bel;$('naartuin').onclick=naarTuin;$('voordeur').onclick=uitTuin;$('belvorm').onsubmit=komBinnen;$('anders').onclick=anders;$('op').onclick=naarBoven;$('links').onclick=()=>naarVleugel(-1);$('rechts').onclick=()=>naarVleugel(1);$('neer').onclick=naarBeneden;wie();$('buiten').onclick=naarBuiten;$('zaalknop').onclick=naarFoyer;$('west').onclick=naarWest;$('kelder').onclick=naarKelder;$('oost').onclick=naarOost;$('terug').onclick=terug;$('speel').onclick=speel;$('geluid').onclick=e=>{Geluid.start();Geluid.zet(!Geluid.aan);e.currentTarget.setAttribute('aria-pressed',Geluid.aan)};
 addEventListener('resize',maat);
 addEventListener('pageshow',e=>{if(e.persisted){const k=gekozen;wie();sluitDeur();k?.bord?inTuin():k?.oost?inFoyer(false,-1.6,4.2,.95):k?.kelder?inFoyer(false,2.4,3.6,.75):inHal()}});/* back from a game: you are in the hall again */
 return vast}

/* ---------- size and quality ---------- */
function maat(){W=innerWidth;H=innerHeight;const a=W/H,b=BUITEN.includes(waar),f=b?44:waar==='hal'||waar==='deur'?(a<.8?66:54):a<.8?72:58;cam.fov=f;cam.aspect=a;const tn=Math.tan(f*Math.PI/360);if(b)D0=clamp(Math.max(24.5/(2*tn),13.4/(2*tn*a)),24,35);cam.updateProjectionMatrix();if(waar==='buiten'&&!vlucht){pos.copy(buitenPos());oog.copy(buitenOog())}if(waar==='tuin'&&!vlucht){const[p,o]=tuinPos();pos.copy(p);oog.copy(o)}
 const d=Math.min(devicePixelRatio||1,[klein?1.1:.75,klein?1.6:1,1.4,1.5][level])*ratio;r.setPixelRatio(d);r.setSize(W,H);post.size(W*d|0,H*d|0,level);const k=H*d/(2*tn);for(const h of[fo,...Object.values(halls)])if(h){h.vl.material.uniforms.k.value=k;h.kroon.forEach(q=>q.f.material.uniforms.k.value=k)}if(fo)fo.trap.flames.material.uniforms.k.value=k*.8*fo.trap.flames.userData.big}
function kwaliteit(q){level=q;for(const l of[bui.moon,fo.maan,...Object.values(halls).map(h=>h.maan)]){const s=q>1?2048:1024;if(l.shadow.mapSize.x!==s){l.shadow.mapSize.set(s,s);l.shadow.map?.dispose();l.shadow.map=null}}fo.spiegel.visible=q>1;for(const h of Object.values(halls))h.spiegel.visible=q>1;bui.gras.count=[1500,3000,5500,7000][q];maat()}
let traag=0,gezien=0,eerst=null,vast30=false;/* same as in shared/shell.js: no point in a worse picture when the phone itself holds the speed down */
function pas(ms){if(vast30||document.hidden||ms>400||++gezien<90)return;traag+=(ms-traag)*.04;if(eerst){if(gezien<240)return;if(traag>eerst.traag*.88){vast30=true;ratio=eerst.ratio;return kwaliteit(eerst.level)}eerst=null}if(traag<27||(level<1&&ratio<=.6))return;eerst={traag,level,ratio};gezien=0;if(level>0)kwaliteit(level-1);else{ratio-=.15;maat()}}

/** distance to the wall you are looking at, so signs and paintings are sharp up close */
let scherp=7;const kijkpunt=(hx,z0,z1,dt)=>{const p=cam.position,d=cam.getWorldDirection(new T.Vector3()),a=Math.min(((d.x>0?hx:-hx)-p.x)/(d.x||1e-6),((d.z>0?z1:z0)-p.z)/(d.z||1e-6));scherp+=(clamp(a,.8,9)-scherp)*(dt?1-Math.exp(-dt*7):1);return scherp};

/* ---------- per frame ---------- */
let laatst=performance.now(),vast;
function frame(nu){requestAnimationFrame(frame);const echt=(nu-laatst)/1000,dt=Math.min(.05,echt);laatst=nu;pas(echt*1000);const t=U.t.value+=dt,b=BUITEN.includes(waar),dicht=waar==='tuin'||waar==='bord';
 // the house is alive: it blinks, watches you and attracts thunder
 {const l=calm?0:Geluid.luid(),s=U.stem;s.value+=(l-s.value)*Math.min(1,dt*(l>s.value?22:7));if(s.value>.05)knip=Math.max(knip,.6)}/* it does not blink while it speaks */
 knip-=dt;U.blink.value=knip<0?Math.sin(Math.min(1,-knip/.32)*Math.PI):0;if(knip<-.32)knip=Math.random()<.25?.12:rnd(2.5,6.5);
 const wil=b?.55+.45*Math.sin(t*.37):0;U.eye.value+=((waar==='onderweg'?1:clamp(wil*1.7,0,1))-U.eye.value)*Math.min(1,dt*2);U.look.value.x+=((waar==='onderweg'?0:mx+Math.sin(t*.6)*.25)-U.look.value.x)*Math.min(1,dt*5);U.look.value.y+=((waar==='onderweg'?-.7:-my-.35)-U.look.value.y)*Math.min(1,dt*5);
 volgFlits-=dt;if(volgFlits<0){flits=1;volgFlits=rnd(11,24);Geluid.donder()}flits=Math.max(0,flits-dt*1.7);const fl=calm?0:flits*(Math.sin(t*46)>-.2?1:.25)*flits;U.flash.value=fl;
 if(vlucht){vlucht.t+=dt/vlucht.duur;const q=ease(Math.min(1,vlucht.t));vlucht.p.getPoint(q,pos);vlucht.o.getPoint(q,oog);if(waar==='onderweg')pos.y+=Math.sin(vlucht.t*30)*.035;if(vlucht.t>=1){const k=vlucht.klaar;vlucht=null;k?.()}}
 else if(waar==='hal'){const f=(vast.has('w')||vast.has('arrowup')?1:0)-(vast.has('s')||vast.has('arrowdown')?1:0),d=(vast.has('d')||vast.has('arrowright')?1:0)-(vast.has('a')||vast.has('arrowleft')?1:0);snel+=f*dt*16;kijkNaar=clamp(kijkNaar+d*dt*1.7,-1.35,1.35);snel*=Math.exp(-dt*4.5);const max=ha.L-6.5;loop+=snel*dt;if(loop<0||loop>max){loop=clamp(loop,0,max);snel=0}kijk+=(kijkNaar-kijk)*(1-Math.exp(-dt*6));const wob=calm?0:Math.sin(loop*4.1)*.035*Math.min(1,Math.abs(snel)*.6);pos.set(Math.sin(loop*2.05)*.03,HOOG+wob,.9-loop);oog.set(pos.x+Math.sin(kijk)*6,HOOG+.12,pos.z-Math.cos(kijk)*6);if(Math.floor(loop/1.5)!==vorigeStap){vorigeStap=Math.floor(loop/1.5);Geluid.stap()}}
 else if(waar==='foyer'){const f=(vast.has('w')||vast.has('arrowup')?1:0)-(vast.has('s')||vast.has('arrowdown')?1:0),d=(vast.has('d')||vast.has('arrowright')?1:0)-(vast.has('a')||vast.has('arrowleft')?1:0);if(f||d)stil=false;if(!stil){snel=(snel+f*dt*15)*Math.exp(-dt*4.5);kijkNaar+=d*dt*1.7;kijk+=(kijkNaar-kijk)*(1-Math.exp(-dt*6));const ox=px,oz=pz;px=clamp(px+Math.sin(kijk)*snel*dt,-4.3,4.3);pz=clamp(pz-Math.cos(kijk)*snel*dt,.5,7.3);if(pz>4.6)px=clamp(px,-3.2,3.2);if(pz<1.2)px=clamp(px,-4.3,4.3);loop+=Math.hypot(px-ox,pz-oz);const wob=calm?0:Math.sin(loop*4.1)*.03*Math.min(1,Math.abs(snel)*.6);pos.set(px,HOOG+wob,pz);staan();if(Math.floor(loop/1.5)!==vorigeStap){vorigeStap=Math.floor(loop/1.5);Geluid.stap()}}}
 cam.position.copy(pos);const zw=calm||waar==='onderweg'?0:1;cam.position.x+=(mx*(dicht?.5:b?1.6:.22)+Math.sin(t*.31)*(dicht?.05:b?.35:.02))*zw;cam.position.y+=(-my*(dicht?.15:b?.5:.1)+Math.sin(t*.42)*(dicht?.02:b?.1:.012))*zw;cam.lookAt(oog);
 if(b){const op=bui.gaOpen||0;bui.stand=(bui.stand||0)+(op-(bui.stand||0))*Math.min(1,dt*(vlucht&&vlucht.t<.35?0:2.2));if(!op)bui.stand=0;bui.open=bui.stand;bui.frame(t,dt,fl);post.ap=.3;post.render(bui.scene,cam,dicht?cam.position.distanceTo(bui.bord):Math.max(3,cam.position.z+1),t)}
 else if(waar==='foyer'||waar==='naarwest'||waar==='kelder'||waar==='naarboven'||waar==='overloop'){fo.frame(t,dt,cam,fl);if(waar==='naarwest'||fo.boven){const ha=fo.boven?halls[fo.boven<0?'left':'right']:halls.west,f=W/H<.8?[72,66]:[58,54],q=clamp((Math.abs(pos.x)-(fo.boven?3.4:2.9))/(fo.boven?2.5:3),0,1);cam.fov=f[0]+(f[1]-f[0])*q;cam.updateProjectionMatrix();ha.frame(t,dt,cam)}fo.kijkdoor(r,cam);post.ap=.3;post.render(fo.scene,cam,kijkpunt(6.3,-2,8.3,dt),t)}
 else{ha.frame(t,dt,cam);post.ap=.4;post.render(ha.scene,cam,waar==='deur'?Math.max(2,Math.abs(cam.position.x-gekozen.k*B)):kijkpunt(B-.2,-99,2,dt),t)}}

/** night light and reflections from the scene itself */
function bak(o,p,sterk){const g=new T.PMREMGenerator(r),v=o.hidden.map(h=>h.visible);o.hidden.forEach(h=>h.visible=false);const e=g.fromScene(o.scene,.03,.1,150,{position:p});o.hidden.forEach((h,i)=>h.visible=v[i]);o.scene.environment=e.texture;o.scene.environmentIntensity=sterk;g.dispose()}
const mooi=()=>new Promise(k=>requestAnimationFrame(()=>setTimeout(k)));
async function start(){
 games=(await(await fetch('games.json',{cache:'no-cache'})).json()).filter(g=>/^[\w-]+$/.test(g.folder)&&g.name);const alle=games,onder=alle.filter(g=>g.door==='basement'),oost=alle.find(g=>g.door==='east');games=alle.filter(g=>!g.door);const up={left:alle.filter(g=>g.door==='upper-left'),right:alle.filter(g=>g.door==='upper-right')};const tuin=alle.filter(g=>g.door==='garden');$('naartuin').hidden=!tuin.length;$('gaarde').classList.toggle('veel',tuin.length>4);$('oost').hidden=!oost;$('kelder').hidden=!onder.length;
 $('nood').replaceChildren(...alle.map(g=>{const a=document.createElement('a');a.href=g.folder+'/';a.textContent=g.name;return a}));
 r=new T.WebGLRenderer({canvas:$('gl'),antialias:false,powerPreference:'high-performance'});r.toneMapping=T.NoToneMapping;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;cam=new T.PerspectiveCamera(44,1,.1,200);post=new Post(r);
 const tx={};for(const k of['siding','shingle','stone','wood','earth','carpet','damask','marble'])tx[k]=(await mooi(),X[k]());
 bui=buiten(tx,tuin);$('tuinlijst').replaceChildren(...bui.borden.map(m=>{const d=m.userData.bord,a=document.createElement('button');a.textContent=d.game.name;a.onclick=()=>naarBord(d);return a}));Geluid.haal(boek().player?groet[0]:'who');await mooi();halls.west=ha=hal(tx,games,r);await mooi();halls.left=hal(tx,up.left,r,{family:ha.family,tint:'#a9d6c0',end:'forest'});await mooi();halls.right=hal(tx,up.right,r,{family:ha.family,tint:'#b9b9ee',end:'glass'});await mooi();fo=foyer(tx,games,r,onder,oost,halls);bui.frame(0,0,0);for(const h of Object.values(halls))h.frame(0,0,cam);fo.frame(0,0,cam,0);bak(bui,V(0,3,9),1.7);for(const h of Object.values(halls))bak(h,V(0,2,-4),1.1);bak(fo,V(0,3,3.5),1.25);
 const g=r.getContext(),x=g.getExtension('WEBGL_debug_renderer_info'),gpu=x?g.getParameter(x.UNMASKED_RENDERER_WEBGL):'';
 vast=invoer();kwaliteit(/swiftshader|llvmpipe|software/i.test(gpu)?0:klein?1:3);/* the picture goes to the effects first, not to the screen: that is a different version of every shader */{const w=new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType});r.setRenderTarget(w);for(const o of[bui,...Object.values(halls),fo.trap,fo])await r.compileAsync(o.scene,cam);r.setRenderTarget(null);w.dispose()}
 const hw=Object.keys(HASH).find(k=>HASH[k]===location.hash);if(hw)inHal(hw);else if(location.hash==='#hall')inFoyer(false);else if(location.hash==='#garden'&&tuin.length)inTuin();toon();$('laden').remove();window.LOBBY={r,kwaliteit,naarTuin,inTuin,naarBord,naarBinnen,bel,naarBoven,naarVleugel,boek,halls,inHal,inFoyer,naarWest,naarKelder,naarOost,tikFoyer,naarDeur,cam,get fo(){return fo},get ha(){return ha},get bui(){return bui},get waar(){return waar},zet(l){loop=l},flits(){flits=1},teken(){frame(laatst+1)},
 /** still frame from any position, for the test scripts */
 stil(i,c,l,n){cam.fov=54;cam.updateProjectionMatrix();cam.position.set(...c);cam.lookAt(...l);const t=U.t.value+=.5;if(i===2){fo.naar=n==='west'?1:0;fo.oost.kier=n==='east'?1:0;fo.frame(t,2,cam,n==='flash'?.9:0);fo.frame(t,2,cam,0);fo.kijkdoor(r,cam);post.ap=.3;post.render(fo.scene,cam,Math.hypot(c[0]-l[0],c[2]-l[2]),t)}else if(i){if(n==='open')ha.deuren[0].open=ha.deuren[0].naar=.9;else ha.deuren[0].open=ha.deuren[0].naar=0;ha.frame(t,.01,cam);post.ap=.4;post.render(ha.scene,cam,4,t)}else{U.eye.value=1;bui.open=n==='door'?1:0;bui.frame(t,.01,0);post.ap=.3;post.render(bui.scene,cam,cam.position.z+1,t)}}};requestAnimationFrame(frame)}
start().catch(e=>{console.error(e);document.body.dataset.waar='nood';$('laden')?.remove()});
