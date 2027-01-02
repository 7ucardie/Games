// What you hear in The Crypt: knocks and rumbles that tools/crypt/sound.py works out, the man with the ropes up there, and his waltz.
// The waltz is played live, so that it can hurry along with the game: first a music box, later the organ joins in.
import {say} from '../shared/shell.js';
import {Snd} from '../shared/sound.js';
import {score,player} from '../shared/tune.js';
const R=Math.random,clamp=(a,b,c)=>Math.max(b,Math.min(c,a)),at=x=>clamp((x-4)/5.5,-.7,.7),NAMES=['move','turn','stuck','come','whip','keep','rise','wake','level','whole','over',...[1,2,3,4].map(n=>'bury'+n),...['bone','wood','stone','rattle'].flatMap(k=>[0,1,2].map(i=>k+i))],file=k=>`sound/${k}.mp3`,tape=(k,v=1,x=4,rate=1)=>Snd.sample(file(k),{v,pan:at(x),rate});
let last=-1;const three=()=>{let i;do i=R()*3|0;while(i===last);return last=i};
export const hear=Object.assign((k,o={})=>{const x=o.x??4;switch(k){
 case'move':return tape('move',.55,x,.92+R()*.18);case'turn':return tape('turn',.7,x,.92+R()*.2);case'stuck':return tape('stuck',.8,x);
 case'come':return tape('come',.6,4,.9+R()*.2);case'keep':return tape('keep',.8,-2);
 case'thud':{const big=clamp(.78+o.n*.0,.7,1),low=1.16-Math.min(.34,o.n*.055)+R()*.06;return tape(o.of+three(),clamp(.22+o.v*.95,.18,1)*big,x,low)}
 case'bury':return tape('bury'+Math.min(4,o.n),.9,4,Math.min(1.5,1+.1225*(o.chain-1)));
 case'rattle':return tape('rattle'+three(),.25+.6*o.v,x,.94+R()*.12);case'rise':return tape('rise',1);case'wake':return tape('wake',1,x);case'level':return tape('level',.75);case'whole':return tape('whole',.95);case'over':return tape('over',1);case'heart':return Snd.heart(.55)}},{on:()=>Snd.on,set:v=>Snd.set(v),wake:()=>Snd.start()});
export const fetchAll=()=>{for(const k of NAMES)Snd.fetchLine(file(k))};
/** ready to sound without a moment's delay */export const warmUp=()=>{for(const k of NAMES)Snd.ready(file(k))};
// ---------- the man with the ropes ----------
export const SAY={start1:'Mind your head down there.',start2:'Right then. Here comes the first one.',start3:'Nice and tidy, please. They’ll be here a while.',two1:'Two at once. Very neat.',two2:'They do like company.',four1:'Four! You’ve done this before.',four2:'Now that is what I call a funeral.',restless1:'That one is still kicking. Bury it, quick.',restless2:'Did that coffin just knock?',woke1:'Oh dear. He’s up.',woke2:'I told you he wasn’t dead.',count1:'Sweet dreams, my lord.',whole1:'That makes one complete set. Rest in peace.',whole2:'And there he is, all together again.',high1:'It is getting rather full down there.',high2:'No more room? That’s what they all say.',over1:'That’s it. The crypt is full. I’m going home.',over2:'Well. At least you won’t be lonely.'};
const often={start:0,two:45,four:20,restless:30,woke:0,count:0,whole:0,high:60,over:0},was={};let quiet=0;
export function speak(k){const n=performance.now()/1000,l=Object.keys(SAY).filter(i=>i.replace(/\d/,'')===k);if(!l.length||n-(was[k]??-999)<often[k]||n<quiet&&k!=='over'&&k!=='woke')return;was[k]=n;const q=l.filter(i=>i!==was.line),i=q[R()*q.length|0]||l[0];was.line=i;quiet=n+5;Snd.line(`voice/${i}.mp3`,1);say(SAY[i],'',Math.max(2.4,1.2+SAY[i].length*.055))}
export const fetchVoice=()=>{for(const k in SAY)Snd.fetchLine(`voice/${k}.mp3`)};
// ---------- the waltz ----------
export const SCORE=score(`A4:1.5 G#4:.5 A4 | D5:2 F5 | Eb5:1.5 D5:.5 Bb4 | C#5:2 E4 | F4 A4 D5 | F5:1.5 E5:.5 D5 | C#5 Bb4 G4 | A4:2 R
 | A4:1.5 G#4:.5 A4 | D5:2 F5 | Eb5:1.5 D5:.5 Bb4 | C#5:2 E4 | F4 A4 D5 | D5 F5 Bb5 | A5 G5:.5 E5:.5 C#5 | D5:3
 | C5 A4 F5 | E5:1.5 D5:.5 C5 | A5:1.5 G5:.5 F5 | E5:2 C5 | D5 Bb4 F5 | D5:1.5 C5:.5 Bb4 | G4 Bb4 Eb5 | E5 C#5 A4
 | A4:1.5 G#4:.5 A4 | D5:2 F5 | Eb5:1.5 D5:.5 Bb4 | C#5:2 E4 | F4 A4 D5 | D5 F5 Bb5 | A5 G5:.5 E5:.5 C#5 | D5:3
 | F5:2 D5 | Bb4:2 D5 | C5 Eb5 A4 | Bb4:3 | D5:2 Bb4 | A4 C5 F#4 | G4:2 Bb4 | D5:3
 | G5:2 Eb5 | F5 D5 Bb4 | C5 Eb5 G5 | F5:2 A4 | Bb4 D5 G5 | E5:1.5 D5:.5 Bb4 | C#5 E5 G5 | A5:2 R`,
 'Dm Dm Gm A7 Dm Bb A7 Dm Dm Dm Gm A7 Dm Bb A7 Dm F C7 Dm Am Bb Gm Eb A7 Dm Dm Gm A7 Dm Bb A7 Dm Bb Bb F7 Bb Gm D7 Gm Gm Eb Bb Cm F7 Gm Em A7 A7');
/** the deeper you are, the more the organ joins in */
export const stops=l=>({top:[['box',2,.105,{fall:.34,pan:.12}],['box',8.02,.022,{fall:.06,pan:.12}],['box',2.002,.045,{fall:.5,pan:-.1}],...l>=3?[['organ',1,.040,{a:.030,pan:-.15}]]:[],...l>=6?[['organ',.5,.028,{a:.034,bend:4,pan:.2}]]:[]],
 low:[['pluck',1,.20,{fall:.20,cut:900}],['flute',2,.06,{fall:.16}],...l>=5?[['organ',1,.045,{a:.04,cut:700,len:2.6}]]:[]],pah:[[l>=4?'organ':'flute',1,l>=4?.022:.036,{a:.012,rel:.05,len:.34,fan:.25}]],hold:l>=2?[['reed',1,.0135+.0022*Math.min(6,l-2),{a:.12,rel:.2,cut:1400,pan:-.3,full:.97}]]:[]});
export const tune=player(SCORE,{speed:l=>138+Math.min(15,l-1)*6.5,stops});
