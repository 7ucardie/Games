// The shell around every game: loading, title, camera, image effects, taps, messages and saving.
import * as T from 'three';
import {U,V,calm} from '../lobby/js/kit.js';
import * as X from '../lobby/js/textures.js';
import {Post} from '../lobby/js/post.js';
import {Snd} from './sound.js';
export {Snd,calm,U,V};
export const $=i=>document.getElementById(i),clamp=T.MathUtils.clamp,ease=t=>t*t*(3-2*t),wait=s=>new Promise(k=>setTimeout(k,s*1000));
export const el=(t,o={},...k)=>{const{data,...p}=o,e=Object.assign(document.createElement(t),p);Object.assign(e.dataset,data||{});e.append(...k.filter(x=>x!=null&&x!==false));return e};
export const pickOne=a=>a[Math.random()*a.length|0],shuffle=a=>{for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const small=matchMedia('(pointer:coarse)').matches||Math.min(innerWidth,innerHeight)<500,frameEnd=()=>new Promise(k=>requestAnimationFrame(()=>setTimeout(k)));
const id=location.pathname.split('/').filter(p=>p&&!p.includes('.')).at(-1)||'game';
/* progress is kept per player name (asked at the front door), in one browser entry shared with the lobby */
const KEY='haunted-house',book=()=>{try{return JSON.parse(localStorage.getItem(KEY))||{}}catch{return{}}};
export const save={who:()=>book().player||'Guest',get:()=>{const b=book();return b.players?.[b.player||'Guest']?.best?.[id]||0},set(v,again){if(v==null)return;try{const b=book(),n=b.player||'Guest';b.v=1;b.players??={};const p=b.players[n]??={best:{}};p.best??={};if(!again)p.plays=(p.plays||0)+1;if(v>(p.best[id]||0))p.best[id]=v;localStorage.setItem(KEY,JSON.stringify(b))}catch{}},
 /** anything else a game wants to remember for this player */
 data:()=>{const b=book();return b.players?.[b.player||'Guest']?.save?.[id]||{}},store(o){try{const b=book(),n=b.player||'Guest';b.v=1;b.players??={};const p=b.players[n]??={best:{}};p.save={...p.save,[id]:o};localStorage.setItem(KEY,JSON.stringify(b))}catch{}}};
export const G={eye:V(0,1.6,5),aim:V(0,1.5,0),hits:[],focus:0,ap:.32,shake:0,time:0,lift:0,black:0,view:null};
let tx={},post,r,cam,level=2,ratio=1,fly=null,W=1,H=1,running=false,o;
/** textures from the lobby, painted once */
G.tx=k=>tx[k];
const LINES=['Finding a candle','Looking for the matches','The first match breaks','Lighting the candle'];
async function progress(k,lines){const all=[...LINES,...lines],t=$('loadText');t.textContent=all[Math.min(all.length-1,k*all.length|0)];$('loadBar').setAttribute('aria-valuenow',Math.round(k*100));$('loadBar').firstElementChild.style.transform=`scaleX(${k})`;$('loading').classList.toggle('lit',k*all.length>=3);await frameEnd()}
/** message at the top; kind 'good' or 'bad' colours it */
let sayT;export function say(t,kind='',s=2.8){$('say').textContent=t;$('say').className='on '+kind;clearTimeout(sayT);sayT=setTimeout(()=>$('say').className='',s*1000)}
export const lives=(n,max=3)=>{const e=el('span',{className:'lives'});e.setAttribute('role','img');e.setAttribute('aria-label',n+' candles left');for(let i=0;i<max;i++)e.append(el('i',{className:i<n?'':'gone'}));return e};
export const stat=(...k)=>$('stat').replaceChildren(...k),panel=(...k)=>{$('panel').replaceChildren(...k.filter(Boolean));requestAnimationFrame(()=>fit(true))};
export const btn=(t,fn,o={})=>{const b=el('button',{type:'button',...(typeof t==='string'?{textContent:t}:{}),...o});if(typeof t!=='string')b.append(t);b.onclick=e=>{Snd.start();fn(e)};return b};
/** a card in the middle; resolves with the index of the chosen button */
export const ask=(h,p,...bs)=>new Promise(k=>{const d=el('div',{},el('h2',{textContent:h}),typeof p==='string'?el('p',{textContent:p}):p,el('div',{className:'row fill'},...bs.map((b,i)=>btn(b,()=>{w.remove();k(i)},{className:i?'':'main'})))),w=el('div',{id:'over'},d);w.setAttribute('role','dialog');w.setAttribute('aria-label',h);document.body.append(w);d.querySelector('.main').focus({preventScroll:true})});
export async function finish(h,p,score){save.set(score);const i=await ask(h,p+(score!=null?`\n\nBest so far: ${save.get()}`:''),'Play again','Back to the house');if(i)location.href='../'+(o.home??'#hall');else o.start()}
/** look from eye to aim so that a w by h area around aim is visible above the panel */
G.look=(eye,aim,w,h,s=0)=>{G.view={w,h};const e=V(...eye),a=V(...aim);if(!s||calm){fly=null;cut=G.time;G.eye.copy(e);G.aim.copy(a);fit();return Promise.resolve()}return new Promise(k=>{fly={e0:G.eye.clone(),a0:G.aim.clone(),e,a,f:cam.fov,f2:0,t:0,s,k};fit(true)})};
/** what is under this point of the screen */
G.pick=(x,y)=>{const n=new T.Vector2(x/W*2-1,1-y/H*2);cam.updateMatrixWorld();const c=new T.Raycaster();c.setFromCamera(n,cam);return c.intersectObjects(G.hits.filter(h=>h.visible!==false),false)[0]?.object};
/** picture settings a game may use: how sharp, how bright, which colours */
G.blur=v=>{if(post.sharp===!v)return;post.sharp=!v;size()};/** how much the edges of the picture streak by (0 to .2), and where you are heading (0 to 1, from the lower left) */G.rush=(k,x=.5,y=.5)=>{const u=post.mixM.uniforms;if(!post.rush){post.rush=true;size()}u.rush.value=k;u.mid.value.set(x,y)};G.fog=f=>{const was=!!post.fog;post.fog=f;if(was!==!!f)size()};
G.grade=o=>{const u=post.end.uniforms;if(o.exp!==undefined)u.exp.value=1.6*o.exp;u.grade.value.set(o.contrast??u.grade.value.x,o.color??u.grade.value.y,o.warm??u.grade.value.z);if(o.dark)u.toneA.value.set(...o.dark);if(o.bright)u.toneB.value.set(...o.bright);if(o.bloom!==undefined)post.bloom.strength=.3*o.bloom};
G.screen=p=>{const q=p.clone().project(cam);return[(q.x+1)/2*W,(1-q.y)/2*H]};
G.hit=(w,h,x,y,z,tap,ry=0)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({colorWrite:false,depthWrite:false,side:T.DoubleSide}));m.position.set(x,y,z);m.rotation.y=ry;m.userData.tap=tap;G.scene.add(m);G.hits.push(m);return m};
/** opening angle and shift of the picture, so that the scene stays clear of the bar at the top and the buttons */
let now=null,glide=null,cut=0;
function frame(d){const p=$('panel'),on=document.body.classList.contains('playing')&&p.offsetHeight>0,beside=on&&p.offsetWidth<W*.8/* a phone held sideways: buttons on the right */,l=on&&!beside?clamp((p.offsetHeight-14)/H,0,.62):0,m=beside?p.offsetWidth/W:0;G.lift=l;const v=G.view||{w:4,h:3},top=document.body.classList.contains('playing')?64/H:0,free=1-l-top,t=Math.max(v.h/2/free,v.w/2/(W/H)/(1-m))/d;return[clamp(Math.atan(t)*360/Math.PI,16,100),W*m/2,H*(l-top)/2]}
function lens(q){now=q;cam.aspect=W/H;cam.fov=q[0];cam.setViewOffset(W,H,q[1],q[2],W,H);cam.updateProjectionMatrix();flameSize()}
/** soft: when only the buttons change, the picture slides along instead of jumping */
function fit(soft){if(!cam)return;const q=frame(fly?fly.e.distanceTo(fly.a):G.eye.distanceTo(G.aim));if(fly)fly.f2=q[0];if(soft===true&&now&&!calm&&(fly||G.time-cut>.3)){if(Math.abs(q[0]-now[0])<.2&&Math.abs(q[2]-now[2])<4&&q[1]===now[1])return;glide={a:now,b:q,t:0}}else{glide=null;lens(q)}}
const flameSize=()=>{const k=H*r.getPixelRatio()/(2*Math.tan(cam.fov*Math.PI/360));for(const f of G.flames||[])f.material.uniforms.k.value=k*(f.userData.big||1)};
function size(){W=innerWidth;H=innerHeight;const d=Math.min(devicePixelRatio||1,[small?1.1:.75,small?1.6:1,1.4,1.5][level])*ratio;r.setPixelRatio(d);r.setSize(W,H);post.size(W*d|0,H*d|0,level);fit()}
function quality(q){level=G.level=q;G.scene.traverse(l=>{if(l.isLight&&l.castShadow){const s=q>1?2048:1024;if(l.shadow.mapSize.x!==s){l.shadow.mapSize.set(s,s);l.shadow.map?.dispose();l.shadow.map=null}}});size()}
let slow=0,seen=0,was=null,fixed=false;/* lowers the quality when it runs slowly. If that does not help, the phone holds the speed down itself (low power mode), so the better picture comes back */
function adapt(ms){if(fixed||document.hidden||ms>400||++seen<90)return;slow+=(ms-slow)*.04;if(was){if(seen<240)return;if(slow>was.slow*.88){fixed=true;ratio=was.ratio;return quality(was.level)}was=null}if(slow<(o.slow||27)||(level<1&&ratio<=.6))return;was={slow,level,ratio};seen=0;if(level>0)quality(level-1);else{ratio-=.15;size()}}
let last=0;const at=V(0,0,0);
function step(dt){G.time+=dt;U.t.value+=dt;if(glide){glide.t=Math.min(1,glide.t+dt/.34);const k=ease(glide.t);lens(glide.a.map((v,i)=>v+(glide.b[i]-v)*k));if(glide.t>=1)glide=null}if(fly){fly.t+=dt/fly.s;const q=ease(Math.min(1,fly.t));G.eye.lerpVectors(fly.e0,fly.e,q);G.aim.lerpVectors(fly.a0,fly.a,q);lens([fly.f+(fly.f2-fly.f)*q,now[1],now[2]]);if(fly.t>=1){const k=fly.k;fly=null;fit(true);k()}}
 G.shake=Math.max(0,G.shake-dt*2.2);const s=calm?0:G.shake*.05,b=calm?0:1;cam.position.copy(G.eye);cam.position.x+=Math.sin(G.time*.43)*.018*b+(Math.random()-.5)*s;cam.position.y+=Math.sin(G.time*.57)*.012*b+(Math.random()-.5)*s;cam.lookAt(at.copy(G.aim));
 for(const l of G.lights||[])l.intensity=l.userData.i*(1+.12*Math.sin(G.time*(8+l.id%5)+l.id)*Math.sin(G.time*3.7+l.id));o.frame?.(dt,G.time)}
const draw=()=>{post.ap=G.ap;post.render(G.scene,cam,G.focus||G.eye.distanceTo(G.aim),G.time);$('black').style.opacity=G.black};
function loop(n){requestAnimationFrame(loop);const ms=n-last;last=n;if(document.hidden)return;adapt(ms);step(Math.min(.05,ms/1000));draw()}
/** opts: textures, lines (loading texts), setup(G), start(), frame(dt,t), tap(object), env [x,y,z], home (hash in the lobby), more() (an extra row under the buttons), best(n) (how the best score is said), shaded (the corners already have their shade) */
export async function open(opts){o=opts;const B=document.body;
 const ic=d=>{const s=el('span');s.innerHTML=`<svg viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;return s.firstChild};
 const c=el('canvas',{id:'gl'});c.setAttribute('aria-label',document.title);const mute=btn(ic('<path d="M3 9v6h5l6 5V4L8 9z"/><path d="M17 8q3 4 0 8" fill="none" stroke="currentColor" stroke-width="2"/>'),()=>{Snd.set(!Snd.on);mute.setAttribute('aria-pressed',Snd.on)},{id:'mute',className:'ic'}),home=el('a',{className:'btn ic',href:'../'+(o.home??'#hall')},ic('<path d="M12 3L2 12h3v8h5v-6h4v6h5v-8h3z"/>'));mute.setAttribute('aria-label','Sound');mute.setAttribute('aria-pressed','true');home.setAttribute('aria-label','Back to the haunted house');
 B.prepend(c,el('div',{id:'black'}));B.append(el('div',{id:'hud'},el('div',{id:'stat'}),mute,home),el('div',{id:'say'}),el('div',{id:'panel'}));$('say').setAttribute('role','status');
 try{r=new T.WebGLRenderer({canvas:c,antialias:false,powerPreference:'high-performance'})}catch{$('loading').innerHTML='<p>This browser does not support WebGL 2, and this game needs it.</p>';return}
 r.toneMapping=T.NoToneMapping;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;post=new Post(r);post.sharp=!!o.sharp;post.plain=!!o.shaded;cam=new T.PerspectiveCamera(50,1,.05,150);G.r=r;G.cam=cam;G.scene=new T.Scene();G.flames=[];G.lights=[];
 const n=o.textures.length;await progress(.04,o.lines);for(let i=0;i<n;i++){tx[o.textures[i]]=X[o.textures[i]]();await progress(.06+.6*(i+1)/n,o.lines)}
 await o.setup(G);await progress(.85,o.lines);
 {const g=new T.PMREMGenerator(r),p=V(...(o.env||[0,2,0]));G.scene.environment=g.fromScene(o.envScene?.()||G.scene,.03,.1,100,{position:p}).texture;G.scene.environmentIntensity=o.envPower??1.1;g.dispose()}
 const q=r.getContext(),x=q.getExtension('WEBGL_debug_renderer_info'),gpu=x?q.getParameter(x.UNMASKED_RENDERER_WEBGL):'';quality(/swiftshader|llvmpipe|software/i.test(gpu)?0:small?1:3);addEventListener('resize',size);o.ready?.();
 /* the picture goes to the effects first, not to the screen: that is a different version of every shader */{const t=new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType});r.setRenderTarget(t);const k=r.compileAsync(G.scene,cam);r.setRenderTarget(null);await k;t.dispose()}await progress(1,o.lines);
 let dn=null;c.addEventListener('pointerdown',e=>{Snd.start();dn={x:e.clientX,y:e.clientY};o.down?.(e)});addEventListener('pointerup',e=>{o.up?.(e);if(!dn)return;const d=Math.hypot(e.clientX-dn.x,e.clientY-dn.y);dn=null;if(d<14&&B.classList.contains('playing')&&!fly&&!$('over')){const h=G.pick(e.clientX,e.clientY);if(h)o.tap?.(h.userData.tap,h)}});addEventListener('pointercancel',e=>{dn=null;o.up?.(e)});
 /* a thumb at the edge of the screen steers; without this Safari takes it for a swipe to the page before */c.addEventListener('touchstart',e=>{const x=e.changedTouches[0].clientX;if(e.cancelable&&(x<34||x>innerWidth-34))e.preventDefault()},{passive:false});
 c.addEventListener('pointermove',e=>{if(e.pointerType==='mouse'&&!dn)c.style.cursor=B.classList.contains('playing')&&G.pick(e.clientX,e.clientY)?'pointer':''});
 $('loading').hidden=true;const best=save.get(),row=el('div',{className:'row'},btn(o.play||'Play',()=>{B.classList.add('playing');Snd.start();o.start()},{className:'main',id:'go'}),el('a',{className:'btn',href:'../'+(o.home??'#hall'),textContent:'Back to the house'}));$('loading').after(row);if(best)row.after(el('p',{textContent:o.best?.(best)??'Best so far: '+best}));{const m=o.more?.();if(m)row.after(m)}
 window.GAME={G,quality,step,draw,tap:t=>o.tap?.(t),T};last=performance.now();requestAnimationFrame(loop)}
