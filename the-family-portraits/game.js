import {open,G,Snd,$,el,stat,panel,say,finish,lives,wait} from '../shared/shell.js';
import {materials,room,sconce,lit,light,portrait,paint,lids,T} from '../shared/set.js';
import {Game,tell} from './rules.js';
const SLOT=[[-1.36,3.42],[0,3.42],[1.36,3.42],[-.7,1.98],[.7,1.98]],IRIS=['#39c6ff','#ffe14a','#d9d9d9'];
let M,run,P=[],busy=true,deadline=0,total=1,dark=0,darkTo=0,fl,gen=0;
async function setup(){M=materials(G);const b=room(G,M,{w:5.6,h:4.7,d:5.4}),f=[];
 const fam=paint(G.r);P=fam.map(q=>{const g=portrait(M,q,.94);g.userData.base=q.iris;g.userData.lunge=0;G.scene.add(g);return g});SLOT.forEach(([x,y],i)=>G.hit(1.25,1.45,x,y,.3,i));
 for(const x of[-2.15,2.15])sconce(b,M,f,x,2.6,.08);sconce(b,M,f,-1.5,1.55,.08);sconce(b,M,f,1.5,1.55,.08);b.add(M.rug,new T.PlaneGeometry(3.4,3.6).rotateX(-Math.PI/2),0,.012,2.6);b.done(G.scene);fl=lit(G,f);
 light(G,0,2.7,2.4,34,9,'#ffab62',true);light(G,-2,3.6,1.2,10,7);light(G,2,3.6,1.2,10,7);G.hemi=new T.HemisphereLight('#3a4868','#3a2414',.8);G.scene.add(G.hemi);for(const l of G.lights)l.userData.b=l.userData.i;G.look([0,2.5,5.3],[0,2.72,0],4.15,3.2);place(1);await fam.ready}
const names=()=>P.map(p=>p.userData.f.name);
function place(k,dt=0,t=0){P.forEach((p,i)=>{const s=run?run.s[i]:{slot:i},[x,y]=SLOT[s.slot],u=p.userData,L=u.lunge,sc=(s.size?.86:1)*(1+L*1.5);p.position.set(x*(1-L),(y-(s.drop?.12:0))*(1-L)+2.6*L,.1+L*3.6);p.rotation.z=(s.tilt||0)+(s.flip?Math.PI:0);p.scale.set(sc,sc,1);u.plane.scale.x=s.mirror?-1:1;
  u.m.userData.iris.value.set(s.iris?IRIS[s.iris]:u.base);if(dt)lids(u.m.userData,s.shut||Math.sin(t*.7+i*2.1)>.993?1:0,dark>.5?9:dt);u.look.set(s.look?-.95:Math.sin(t*.3+i)*.12,s.look?.35:0);u.frame.color.set(s.frame?'#2e2a22':'#b98d45');u.m.emissiveIntensity=1;u.lunge=Math.max(0,L-dt*.9)})}
const bar=()=>el('div',{className:'bar'},el('i',{id:'tm'}));
function draw(t,timed){stat(lives(run.lives),el('span',{textContent:`Round ${run.round+1}`}));panel(el('p',{className:'big',textContent:t}),timed?bar():null)}
async function round(){const me=++gen;busy=true;darkTo=0;draw('Look closely. Remember everything.');await wait(run.study);if(me!==gen)return;Snd.puff();darkTo=1;await wait(1);run.next();await wait(.45);if(me!==gen)return;Snd.match();darkTo=0;await wait(.4);total=run.time;deadline=G.time+total;busy=false;draw('Which portrait changed? Tap it.',true)}
async function pick(i){if(busy)return;busy=true;const c=run.last,o=run.answer(i),txt=tell(c,names());
 if(o.ok){Snd.good();say(txt,'good',2.2)}else{Snd.shriek();G.shake=1.4;P[c.i].userData.lunge=1;say((i===null?'Too slow. ':'Wrong. ')+txt,'bad',3)}
 draw(o.ok?'Well spotted.':'Somebody leans out of the frame.');await wait(o.ok?1.5:2.6);if(o.over)return finish('They came out of their frames',`You kept the family in place for ${run.round} ${run.round===1?'round':'rounds'}.`,run.round);round()}
open({home:'#west-wing',textures:['wood','damask','marble','carpet'],lines:['Dusting the frames','Counting the family','Avoiding their eyes'],play:'Enter the gallery',setup,env:[0,2.4,2.6],
 start(){run=new Game();round();window.PORTRAITS={get run(){return run},pick,get busy(){return busy}}},tap:slot=>pick(run.s.findIndex(s=>s.slot===slot)),
 frame(dt,t){dark+=(darkTo-dark)*Math.min(1,dt*9);G.black=dark;for(const l of G.lights)l.userData.i=l.userData.b*(1-dark);G.hemi.intensity=.8*(1-dark);fl.visible=dark<.5;place(1,dt,t);
  if(!busy){const k=Math.max(0,(deadline-G.time)/total),e=$('tm');if(e)e.style.transform=`scaleX(${k})`;if(k<=0)pick(null)}}});
