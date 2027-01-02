// What you hear in the nursery: steps behind your back, wood on wood, and a music box that runs down when somebody comes close.
import {Snd} from '../shared/sound.js';
export {Snd};
const here=f=>new URL(f,import.meta.url).href,R=Math.random;
/** every sound: how loud, and how much the speed may differ */
const S={'step-clara':[.9,.06],'step-twin':[.9,.06],'step-bear':[1,.06],'step-baby':[.85,.06],'step-soldier':[.8,.04],'step-jester':[.8,.06],away:[.75,.08],take:[.5,.1],wood:[.75,.08],metal:[.6,.06],china:[.6,.06],soft:[.7,.08],lamp:[.35,.05],drag:[.55,.06],tidy:[.8,0],front:[.8,0],sting:[.95,0],giggle:[.6,.05],growl:[.8,.05],coo:[.7,.05],teeth:[.8,.05],dim:[.6,.05],relight:[.5,.05],lid:[.6,.06],heart:[.8,0]};
/** where the left, the right and the back of the room are */
const AT=[[-1,0],[1,0],[0,1]];
/** plays a sound. o.zone = from which side, o.far = how far away (metres) */
export function hear(k,o={}){const s=S[k];if(!s)return;const rate=(o.rate||1)*(1+(R()*2-1)*s[1]),v=s[0]*(o.v??1);let pan=0;if(o.zone!==undefined){const d=o.far??1.6,[x,z]=AT[o.zone];pan=Snd.place(x*d,.4,z*d,.75,1.25)}else if(o.pan)pan=o.pan;Snd.sample(here(`sound/${k}.mp3`),{v,rate,pan})}
/** the sound of a thing that is put down */
export const KIND={bed:'wood',bath:'china',stove:'metal',piano:'wood',clock:'wood',table:'china',sofa:'soft',cradle:'wood',mirror:'metal'};
/** the ears turn with your eyes */
export const ears=(dir,eye)=>Snd.ears([eye.x,eye.y,eye.z],[dir.x,dir.y,dir.z],[0,1,0]);
/** the music box. near = how close somebody is: then it slows down and sinks */
export const box={l:null,want:0,near:0,async start(){if(box.l||box.busy)return;box.busy=1;box.l=await Snd.loop(here('sound/box.mp3'),PERIOD);box.busy=0},set(v,near){const r=1-.20*near*near;if(box.l&&(Math.abs(v-box.want)>.004||Math.abs(r-box.near)>.002)){box.l.turn(v,r);box.want=v;box.near=r}}};
/** how long the melody of the music box is, in seconds */const PERIOD=38.4;
let said=0;
/** the child whispers. Gives true if she did */
export function speak(k,v=.95){const n=performance.now();if(n-said<1200)return false;said=n;Snd.line(here(`voice/${k}.mp3`),v);return true}
export const fetchAll=()=>{for(const k in S)Snd.fetchLine(here(`sound/${k}.mp3`));Snd.fetchLine(here('sound/box.mp3'))},warmUp=()=>{for(const k in S)Snd.ready(here(`sound/${k}.mp3`))};
