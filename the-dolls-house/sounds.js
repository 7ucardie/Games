// What you hear in the nursery. Everything is a real recording: boards, shoes, a girl who laughs. tools/sound/dolls.py cuts them, tools/sound/speak.py lets the child speak.
import {Snd} from '../shared/sound.js';
export {Snd};
const here=f=>new URL(f,import.meta.url).href,R=Math.random,P=Snd.pack(here('sound/all'));
/** every sound: how loud, how much of the room you hear with it, and how much its speed may differ */
const S={'step-clara':[1.25,.30,.05],'step-twin':[1.25,.30,.05],'step-bear':[1.1,.30,.05],'step-baby':[1.35,.30,.05],'step-soldier':[1.25,.30,.03],'step-jester':[1.35,.30,.05],away:[1.1,.5,.06],take:[1,.1,.06],wood:[.8,.18,.06],metal:[.62,.2,.05],china:[.7,.2,.06],soft:[.8,.12,.06],lamp:[1.4,.1,.05],drag:[.75,.25,.06],tidy:[.8,.3,0],front:[.9,.3,.02],sting:[1,.35,.02],giggle:[.62,.45,.05],cackle:[.6,.45,.05],growl:[.9,.4,.06],coo:[.55,.4,.05],teeth:[.75,.3,.05],breath:[.8,.05,.05],dim:[.7,.3,.06],relight:[.6,.2,.05],lid:[.6,.15,.05],heart:[1,0,.02],house:[.55,.5,.08]};
/** where the left, the right and the back of the room are */
const AT=[[-1,0],[1,0],[0,1]];
/** plays a sound. o.zone = from which side, o.far = how far away (metres) */
export function hear(k,o={}){const s=S[k];if(!s)return 0;let pan=0,dull=o.dull||0;if(o.zone!==undefined){const d=o.far??1.6,[x,z]=AT[o.zone];pan=Snd.place(x*d+(R()-.5)*.2,o.y??-.5,z*d+(R()-.5)*.2,.75,1.25);dull=Math.max(dull,Math.min(.35,(d-.6)*.16))}if(k[4]==='-')box.low=Math.max(box.low,performance.now()/1000+.9);return P.play(k,{v:s[0]*(o.v??1),wet:s[1]*(o.wet??1),spread:s[2],rate:o.rate,pan,dull})}
/** the sound of a thing that is put down */
export const KIND={bed:'wood',bath:'china',stove:'metal',piano:'wood',clock:'wood',table:'china',sofa:'soft',cradle:'wood',mirror:'metal'};
/** the ears turn with your eyes */
export const ears=(dir,eye)=>Snd.ears([eye.x,eye.y,eye.z],[dir.x,dir.y,dir.z],[0,1,0]);
/** pieces that go round and round: how long each is */
const LOOP={box:38.4,night:36,dread:16},on={};
/** the music box, the wind around the house with a clock on the landing, and strings that hold their breath. near = how close somebody is: the music box slows down and sinks, and the strings come up */
export const box={want:{},low:0,async start(){if(box.busy)return;box.busy=1;Snd.room(here('sound/room.mp3'),.9);P.ready();await Promise.all(Object.keys(LOOP).map(async k=>{on[k]??=await Snd.loop(here(`sound/${k}.mp3`),LOOP[k])}));box.busy=0},
 /* it makes way for feet and for whoever speaks */set(v,near,night=.7){const n=performance.now()/1000;box.dip??=0;box.dip+=((n<box.low?1:0)-box.dip)*(n<box.low?.5:.06);const w={box:[v*1.35*(1-.55*box.dip),1-.20*near*near],night:[night*1.7,1],dread:[v>0?.62*Math.max(0,(near-.35)/.65)**1.6:0,1]};for(const k in w){const[a,r]=w[k],b=box.want[k]||[0,1];if(on[k]&&(Math.abs(a-b[0])>.004||Math.abs(r-b[1])>.002)){on[k].turn(a,r);box.want[k]=w[k]}}}};
let next=9,said=0;
/** now and then something creaks somewhere else in the house, and whoever stands right behind you has to breathe. zone = where that is */
export function house(dt,zone=null,near=0){if((next-=dt)>0)return;if(zone!==null&&near>.72){hear('breath',{zone,far:.34,y:.1,v:.5+.5*near});next=2.1+R()*.9}else if(near<.4){const a=R()*6.283;P.play('house',{v:S.house[0]*(.6+.4*R()),wet:.5,dull:.45,spread:.08,pan:Snd.place(Math.cos(a)*4,2.2,Math.sin(a)*4,2,1)});next=11+R()*16}else next=1}
/** the child speaks. Gives true if she did */
export function speak(k,v=.68){const n=performance.now();if(n-said<1200)return false;said=n;box.low=n/1000+2.2;Snd.line(here(`voice/${k}.mp3`),v);return true}
export const fetchAll=()=>{P.fetch();Snd.fetchLine(here('sound/room.mp3'));for(const k in LOOP)Snd.fetchLine(here(`sound/${k}.mp3`))},warmUp=()=>{P.ready()};
