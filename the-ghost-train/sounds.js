// What you hear on The Ghost Train: your wagon, whatever hangs in the way, the train behind you (worked out by tools/train/sound.py), the lady of the railway, and a gallop that hurries along with you.
import {say} from '../shared/shell.js';
import {Snd} from '../shared/sound.js';
import {score,player} from '../shared/tune.js';
const R=Math.random,ONCE='clack0 clack1 bell whistle shriek soul duck lean axe bats wood iron bone stone spill points steam through gone out horn'.split(' '),LOOPS={roll:3,wind:3,scrape:2,brake:2,water:2,chuff:2},file=k=>`sound/${k}.mp3`,tape=(k,v=1,rate=1,pan=0)=>Snd.sample(file(k),{v,rate,pan}),clamp=(x,a,b)=>x<a?a:x>b?b:x;
/* what something sounds like when your head meets it, and when it just misses */
const HIT={beam:'wood',door:'wood',pipe:'iron',cage:'iron',axe:'iron',spine:'bone',spider:'bone',bats:'bats',rock:'stone'},PAST={b:'duck',l:'lean',r:'lean',c:'lean',a:'axe',x:'bats'},SCALE=[0,3,5,7,10,12,15,17];
export const hear=Object.assign((k,o={})=>{switch(k){
 case'soul':return tape('soul',.55,2**((SCALE[(o.n-1)%8]-5)/12));
 case'past':return tape(PAST[o.q.k],o.q.k==='x'?.9:.75,.9+R()*.25);
 case'hit':if(o.k==='bats')tape('bats',1,.8);return tape(HIT[o.k]==='bats'?'bone':HIT[o.k]||'wood',.95,.92+R()*.16);
 default:return tape(k,o.v??({bell:.7,whistle:.8,shriek:.7,through:1,out:.9,horn:.7,gone:.9,spill:.95,points:.8}[k]??1),o.rate||1)}},{on:()=>Snd.on,set:v=>Snd.set(v),loud:()=>Snd.loud()});
/** everything that goes on as long as you ride, for this moment. on = you ride; wet = through water; tr = the train, when you can see it */
const L={};let was=0;
export function roar(g,{on,wet,wide=0},tr){const v=on||tr?g.v:0,q=Math.min(1.25,v/16),T_=(k,x,r)=>L[k]?.turn(x,r);/* between walls the wheels are loud, in the open you hear the wind */T_('roll',(on||g.done?.03*(v>.3)+.42*q:.2*q)*(1-.45*wide),.55+.46*q);T_('wind',.55*q*q*(g.duck>.5?.8:1)*(1+.55*wide),.75+.35*q);T_('scrape',on?clamp(g.scrape*1.15,0,1)*.9*(v>3):0,.86+.16*q);T_('brake',g.brake&&v>1.5?.5:0,.72+.3*q);T_('water',wet?.7*q:0,.8+.3*q);
 /* it comes closer */const c=tr?tr.die>0?.5*(1-tr.die):.9:on&&!g.done?clamp(1-(g.lead-.3)/4.2,0,1)**1.6*.85:0;T_('chuff',c,tr?1.45:.95+.30*clamp((g.total/90-11)/6,0,1)+.1*g.train);
 const j=Math.floor(g.s/6);if(j!==was){if(Math.abs(j-was)===1&&v>.6)tape('clack'+(j&1),.10+.34*q,.9+.22*q+R()*.05);was=j}}
export const quiet=()=>{for(const k in L)L[k]?.turn(0,.7)};
export const fetchAll=()=>{for(const k of[...ONCE,...Object.keys(LOOPS)])Snd.fetchLine(file(k));for(const k in SAY)Snd.fetchLine(`voice/${k}.mp3`)};
let warm=false;export const warmUp=async()=>{if(warm)return;warm=true;for(const k of ONCE)Snd.ready(file(k));for(const k in LOOPS)L[k]=await Snd.loop(file(k),LOOPS[k])};
// ---------- the lady of the railway ----------
export const SAY={start1:'The train now approaching behind you does not stop here. Or anywhere.',start2:'Passengers are reminded to keep their heads down. And on.',start3:'This service has one wagon, no seats, and one stop.',near:'Please stand clear of the train behind you.',beam:'That was a beam.',lean:'Passengers are kindly asked to lean.',last:'Next stop, the yard. Please take all your belongings with you. And all your limbs.',caught1:'We regret to announce you.',caught2:'Passenger number thirteen has been delayed. Permanently.',caught3:'Your journey ends here. Thank you for travelling with us.',out1:'You have arrived. That is unusual.',out2:'Welcome to the yard. The dead are on your left. And on your right.',record:'That is the fastest anybody has ever left this house. We try not to take it personally.'};
export const speak=(k,v=.7)=>{Snd.line(`voice/${k}.mp3`,v);/* she rings her bell first */setTimeout(()=>say(SAY[k],'',1.6+SAY[k].length*.045),Snd.on?520:0)};
// ---------- the gallop ----------
export const TUNE=score(`D5 F5:.5 E5:.5 D5 A4 | D5 F5 A5:2 | Bb5 A5:.5 G5:.5 F5 E5 | C#5 E5 A5:2 | D5 F5:.5 E5:.5 D5 F5 | G5 Bb5:.5 A5:.5 G5 Bb5 | A5:.5 G5:.5 F5:.5 E5:.5 C#5 E5 | D5:2 R A4:.5 C#5:.5
 | D5 F5:.5 E5:.5 D5 A4 | D5 F5 A5:2 | Bb5 A5:.5 G5:.5 F5 E5 | C#5 E5 A5:2 | Bb5 D6:.5 C6:.5 Bb5 G5 | A5 F5:.5 E5:.5 D5 F5 | E5:.5 F5:.5 E5:.5 D5:.5 C#5 A4 | D5 A5 D6:2
 | A5 C6:.5 Bb5:.5 A5 F5 | G5 Bb5:.5 A5:.5 G5 E5 | F5 A5 C6 A5 | G5:3 C5 | A5 C6:.5 Bb5:.5 A5 F5 | Bb5 D6:.5 C6:.5 Bb5 G5 | A5 G5:.5 F5:.5 E5 C#5 | A5:2 A4:2
 | D5:.5 E5:.5 F5:.5 G5:.5 A5 D6 | Bb5:.5 A5:.5 G5:.5 F5:.5 E5 G5 | A5 F5 D5 F5 | E5:.5 F5:.5 E5:.5 D#5:.5 E5 A5 | D5:.5 E5:.5 F5:.5 G5:.5 A5 D6 | F6 D6:.5 C6:.5 Bb5 G5 | E5 C#5 A4 C#5 | D5 D6 D5 R`,
 'Dm Dm Gm A7 Dm Gm A7 Dm Dm Dm Gm A7 Gm Dm A7 Dm F C7 F C7 F Bb A7 A7 Dm Gm Dm A7 Dm Bb A7 Dm',4);
/* the faster the train, the more of them play along */
const ST=[{top:[['reed',1,.058,{a:.010,cut:3200}],['flute',2,.014,{a:.01,pan:.3}]],low:[['pluck',1,.15,{fall:.16,cut:900}],['organ',1,.040,{a:.012,cut:600,len:.7}]],pah:[['reed',1,.013,{a:.008,rel:.04,len:.32,fan:.3,cut:2200}]],tick:[['snare',1,.050,{pan:.15}]],dust:[['snare',1,.014,{pan:-.1}]]}];
ST[1]={...ST[0],top:[['reed',1,.058,{a:.010,cut:3600}],['organ',2,.020,{a:.01,bend:6,pan:.25}]],hold:[['organ',1,.014,{a:.08,cut:1400,pan:-.3,full:.97}]]};ST[2]={...ST[1],top:[...ST[1].top,['box',4,.018,{fall:.10,pan:-.3}]],low:[...ST[0].low,['drum',1,.30]]};ST[3]={...ST[2],top:[['organ',1,.046,{a:.016}],['organ',2,.030,{a:.012,bend:5,pan:.2}],['reed',1,.034,{a:.01,cut:3600,pan:-.2}]],low:[...ST[2].low,['organ',.5,.060,{a:.02,cut:500,len:.8}]]};
export const SPEED=[292,304,318,332],STOPS=i=>ST[i]||ST[0];
export const tune=player(TUNE,{speed:i=>SPEED[i]||300,stops:STOPS,vol:.5,lag:.5});
/** the gallop for this train */
export const play=i=>{tune.stop(.01);tune.pace(i);tune.loud(.42,.01);tune.start();tune.loud(.42,.4)};
export {Snd};
