// What you hear on The Spook Ride: the cart and everybody you meet (worked out by tools/ride/sound.py), the man with the loudspeaker, and one waltz in three dresses:
// on the fairground organ at the entrance, on a music box between the mirrors, and on the organ of the master of the house.
import {say} from '../shared/shell.js';
import {Snd} from '../shared/sound.js';
import {score,player} from '../shared/tune.js';
const R=Math.random,NAMES='pop joint brake doors bat0 bat1 glass0 glass1 caw0 caw1 ghost0 ghost1 flock boo bones splat gone hiss squish rat groan mummy howl roar yelp thud tock gold count bite drop thunder organ scream flash'.split(' '),file=k=>`sound/${k}.mp3`,LAUGH='../the-counts-chess/voice/laugh.mp3',two=k=>k+(R()*2|0);
/** plays one: k = which, p = [x, y, z] where in the ride it is (nothing = right here in the cart), v = how loud, rate = how high */
const tape=(k,v=1,p=0,rate=1)=>Snd.sample(k===LAUGH?k:file(k),{v,rate,pan:p?Snd.place(p[0],p[1],p[2],4.5,.7):0});
/* somebody appears, somebody is hit */
const COME={bat:p=>tape(two('bat'),.51,p,.9+R()*.3),crow:p=>tape(two('caw'),1.2,p,.9+R()*.2),rat:p=>tape('rat',.9,p,.9+R()*.3),spider:p=>tape('hiss',.83,p,1+R()*.25),queen:p=>{tape('hiss',1.5,p,.55);tape('groan',.75,p,1.5)},bones:p=>tape('boo',1.5,p,.88+R()*.3),ghost:p=>tape(two('ghost'),1.12,p,.9+R()*.2),skull:p=>tape('boo',.6,p,1.5),dead:p=>tape('groan',1.2,p,.85+R()*.3),mummy:p=>tape('mummy',1.5,p),hand:p=>tape('groan',.52,p,1.5+R()*.3),wolf:()=>tape('howl',1.12),were:p=>tape('roar',1.5,p),straw:p=>tape('boo',1.35,p,.7),gold:p=>tape('gold',.6,p,1.5),count:p=>tape(LAUGH,1.5,p),rose:p=>tape('tock',.6,p,1.4)};
const DEAD={bat:p=>{tape(two('bat'),1.4,p,.75);tape('thud',.88,p,1.3)},crow:p=>{tape(two('caw'),1.22,p,1.3);tape('thud',.88,p,1.3)},rat:p=>tape('rat',1.75,p,1.35),spider:p=>tape('squish',1.57,p,1+R()*.2),queen:p=>{tape('squish',1.75,p,.62);tape('roar',.88,p,1.7)},bones:p=>tape('bones',1.75,p,.94+R()*.14),skull:p=>tape('bones',1.4,p,1.2+R()*.2),ghost:p=>tape('gone',1.75,p,.9+R()*.25),eyes:p=>tape('tock',1.57,p,.8),dead:p=>{tape('thud',1.75,p,.8);tape('groan',1.05,p,1.3)},mummy:p=>{tape('bones',1.22,p,.75);tape('mummy',1.22,p,1.35)},hand:p=>{tape('thud',1.75,p,1);tape('groan',.61,p,1.9)},wolf:p=>tape('yelp',1.75,p),were:p=>{tape('roar',1.57,p,1.3);tape('yelp',1.05,p,.7)},straw:p=>{tape('thud',1.75,p,.7);tape(two('caw'),.88,p)},bottle:p=>tape(two('glass'),1.75,p,.92+R()*.16),pumpkin:p=>tape('splat',1.75,p,.9+R()*.2),gold:p=>tape('gold',1.75,p),rose:p=>tape('tock',1.22,p,1.2),count:p=>{tape('flock',1.05,p,1.2);tape(LAUGH,1.05,p,1.1)}};
export const hear=Object.assign((k,o={})=>{switch(k){
 case'come':return COME[o.q.k]?.([o.q.p.x,o.q.p.y+1,o.q.p.z]);case'kill':/* the more in a row, the higher the bell */tape('count',.34,0,2**(Math.min(19,o.n-1)*.75/12));return DEAD[o.q.k]?.([o.q.p.x,o.q.p.y+.5,o.q.p.z]);
 case'pop':return tape('pop',.62,0,.94+R()*.12);case'hit':return tape('thud',.9,[o.q.p.x,o.q.p.y+.5,o.q.p.z],.9+R()*.3);case'miss':return tape('tock',.5,o.p,.85+R()*.3);
 default:return tape(k,o.v??1,o.p||0,o.rate||1)}},{on:()=>Snd.on,set:v=>Snd.set(v),loud:()=>Snd.loud()});
/** wheels that never stop, and the chain that pulls you up. roll(speed, chain = 0 to 1), every picture */
let wheels=null,pawl=null,was=0;
export const roll=(v,chain,s)=>{wheels?.turn(Math.min(.6,.05+v*.15)*(v>.04),.55+Math.min(1.1,v*.24));pawl?.turn(chain*.6,Math.max(.3,v*1.1));const j=Math.floor(s/1.12);if(j!==was){if(Math.abs(j-was)===1&&v>.15)tape('joint',Math.min(.55,.12+v*.11),0,.86+Math.min(.5,v*.07)+R()*.06);was=j}};
export const quiet=()=>{wheels?.turn(0,.5);pawl?.turn(0,.5)};
export const fetchAll=()=>{for(const k of[...NAMES,'roll','ratchet'])Snd.fetchLine(file(k));for(const k in SAY)Snd.fetchLine(`voice/${k}.mp3`);Snd.fetchLine(LAUGH)};
export const warmUp=async()=>{for(const k of NAMES)Snd.ready(file(k));Snd.ready(LAUGH);wheels??=await Snd.loop(file('roll'),3);pawl??=await Snd.loop(file('ratchet'),2)};
// ---------- who talks to you ----------
export const SAY={start1:'Keep your arms and legs inside the cart. You will want them back.',start2:'Shoot whatever moves! Except the maid. She has had a long day.',start3:'No refunds! Not even for your family.',cellar:'The wine cellar! Do help yourself. Everybody else does.',queen:'That is Beatrice. She only wants a hug.',glass:'One of these is you. Probably.',drop:'Did I mention the drop?',crypt:'Please do not wake the residents. Oh. Too late.',yard:'Ah! Fresh air. Try not to breathe it.',maid:'Not the maid!',good:'Magnificent! I shall need new staff.',fine:'Not bad at all! Most of them will recover.',poor:'Well. At least you were there.','maid-mind1':'Do you mind?','maid-mind2':'Excuse me!','count-staff':'So. You have been shooting at my staff.','count-smile':'Smile.'};
export const speak=(k,v=.72)=>{Snd.line(`voice/${k}.mp3`,v);say(SAY[k],'',1.3+SAY[k].length*.05)};
// ---------- the waltz ----------
export const TUNE=score(`G4 Bb4 D5 | G5:2 D5 | Eb5:1.5 D5:.5 C5 | D5:2 Bb4 | C5 Eb5 G5 | F5:1.5 Eb5:.5 C5 | D5:2 F5 | F#5:2 D5
 | G4 Bb4 D5 | G5:2 Bb5 | A5:.5 G5:.5 Eb5 C5 | D5:2 G5 | Bb5:1.5 G5:.5 Eb5 | C#5 E5 G5 | F#5:.5 G5:.5 A5 D5 | G5:2 R
 | F5:2 D5 | Bb4 D5 F5 | G5:1.5 F5:.5 Eb5 | F5:3 | Eb5:2 C5 | A4 C5 Eb5 | D5:1.5 C5:.5 D5 | Bb4:2 R
 | A5:2 F#5 | D5 F#5 A5 | Bb5:1.5 A5:.5 G5 | D5:3 | G5 Eb5 Bb4 | G5 E5 C#5 | D5 F#5 A5 | C6:.5 A5:.5 F#5 D5`,
 'Gm Gm Cm Gm Cm F7 Bb D7 Gm Gm Cm Gm Eb A7 D7 Gm Bb Bb Eb Bb F7 F7 Bb Bb D7 D7 Gm Gm Eb A7 D7 D7');
export const STOPS={fair:{top:[['organ',1,.060,{a:.018,pan:-.1}],['organ',2,.034,{a:.014,bend:6,pan:.2}],['flute',4,.018,{a:.01}],['box',4,.022,{fall:.12,pan:.3}]],low:[['pluck',1,.20,{fall:.22,cut:900}],['organ',1,.050,{a:.02,cut:700,len:.8}],['drum',1,.30]],pah:[['reed',1,.019,{a:.01,rel:.05,len:.40,fan:.3,cut:2600}],['organ',1,.016,{a:.01,len:.36,fan:-.3}]],tick:[['snare',1,.045,{pan:.15}]],hold:[['reed',1,.018,{a:.1,rel:.2,cut:1400,pan:-.3,full:.97}]]},
 box:{top:[['box',2,.13,{fall:.5,pan:.2}],['box',2,.07,{fall:.6,pan:-.3,bend:17}],['box',8.02,.02,{fall:.07}]],low:[['box',2,.07,{fall:.6}]],pah:[['box',1,.030,{fall:.3,fan:.4}]]},
 church:{top:[['organ',1,.070,{a:.05}],['organ',.5,.050,{a:.06,bend:3}],['organ',2,.034,{a:.04}],['reed',1,.030,{a:.06,cut:3000}]],low:[['organ',.5,.110,{a:.08,cut:600,len:2.9}],['reed',.5,.050,{a:.08,cut:500,len:2.9}]],pah:[['organ',1,.016,{a:.04,len:.92,fan:.3}]],hold:[['organ',1,.034,{a:.08,full:.98}],['reed',.5,.018,{a:.1,cut:1200,full:.98}]]}};
export const SPEED={fair:174,box:104,church:92};
export const tune=player(TUNE,{speed:k=>SPEED[k]||150,stops:k=>STOPS[k]||{},vol:.6,lag:.15});
/** the waltz in another dress, this loud; nothing = it dies away */
export const play=(k,v,s=.5)=>{if(!k)return tune.stop(s);tune.stop(.01);tune.pace(k);tune.loud(v,.01);tune.start();tune.loud(v,s)};
export {Snd};
