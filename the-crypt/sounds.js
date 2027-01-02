// What you hear in The Crypt. Everything is a real recording: wood, stone, dry bones, a church bell. tools/sound/crypt.py cuts them, tools/sound/speak.py lets the man with the ropes speak.
// The waltz is played live, so that it can hurry along with the game: first a music box, later the organ joins in.
import {say} from '../shared/shell.js';
import {Snd} from '../shared/sound.js';
import {score,player} from '../shared/tune.js';
const here=f=>new URL(f,import.meta.url).href,R=Math.random,clamp=(a,b,c)=>Math.max(b,Math.min(c,a)),at=x=>clamp((x-4)/5.5,-.7,.7),P=Snd.pack(here('sound/all'));
/** every sound: how loud, how much of the vault you hear with it, and how much its speed may differ */
const S={move:[.9,.10,.07],turn:[1,.14,.07],stuck:[1,.15,.05],come:[.85,.22,.06],whip:[.8,.15,.06],keep:[1,.3,.04],bone:[1,.30,.06],wood:[1,.30,.05],stone:[1,.32,.05],rattle:[1,.25,.06],bury1:[1,.35,.04],bury2:[1.15,.35,.04],bury3:[1.1,.38,.03],bury4:[1.15,.4,.03],soul:[.42,.8,.03],rise:[1.1,.35,.04],wake:[1,.4,.03],toll:[.62,.55,0],out:[.75,.3,.07],light:[.75,.3,.07],sink:[.82,.35,0],slam:[1.35,.6,.02],whole:[.72,.5,0],over:[.85,.5,0],heart:[1,0,.02],slap:[1,.35,0],roar:[.95,.4,0],shriek:[.95,.45,0],hiss:[.97,.4,0],growl:[.9,.5,.03],slide:[.9,.2,.04],breath:[.6,.4,.05],lid:[.9,.5,.03],drip:[1.5,.5,.12],far:[1.1,.6,.08]};
/* these four go past everything that keeps the sound even */const HARD={slap:1,roar:1,shriek:1,hiss:1};
const play=(k,{v=1,x=4,rate=1,at:t=0,dull=0}={})=>{const s=S[k];return s?P.play(k,{v:s[0]*v,wet:s[1],spread:s[2],pan:at(x),rate,at:t,dull,hard:HARD[k]}):0};
export const hear=Object.assign((k,o={})=>{switch(k){
 case'thud':/* how hard it falls, and how large it is: big things sound lower */return play(o.of,{x:o.x,v:clamp(.20+o.v*.85,.16,1),rate:1.13-Math.min(.30,o.n*.050)});
 case'bury':if(o.n>1||R()<.6)play('soul',{at:.25});return play('bury'+Math.min(4,o.n),{rate:Math.min(1.35,1+.08*(o.chain-1))});
 case'rattle':return play(k,{x:o.x,v:.25+.6*o.v});
 default:return play(k,o)}},{on:()=>Snd.on,set:v=>Snd.set(v),wake:()=>Snd.start()});
export const fetchAll=()=>{P.fetch();tune.fetch();for(const f of['room','air'])Snd.fetchLine(here(`sound/${f}.mp3`))};
/** ready to sound without a moment's delay */export const warmUp=()=>{P.ready();Snd.room(here('sound/room.mp3'),.9);air.start()};
/** wind in the vault, and now and then something far away. level = how loud */
export const air={on:null,async start(){air.on??=await Snd.loop(here('sound/air.mp3'),34);air.level(air.v)},v:1,level(v){air.v=v;air.on?.turn(1.5*v,1)},next:6,/** time goes by */frame(dt){if((air.next-=dt)>0)return;air.next=5+R()*13;play(R()<.62?'drip':'far',{x:R()*8,v:.4+.6*R()})}};
// ---------- the man with the ropes ----------
/** what he says; the lines under deep and deeper come with every next level, and the last four are about whoever you have just met */
export const SAY={start1:'Mind your head down there.',start2:'Right then. Here comes the first one.',start3:'Keep it nice and tidy, please. They’ll be here a while.',two1:'Two at once. Very neat.',two2:'They do like company.',four1:'Four! You’ve done this before.',four2:'Now that is what I call a funeral.',restless1:'That one is still kicking. Bury it, quick.',restless2:'Did that coffin just knock?',woke1:'Look at that. He is up.',woke2:'I told you he wasn’t dead.',count1:'Sweet dreams, my lord.',whole1:'That makes one complete set. Rest in peace.',whole2:'And there he is, all together again.',high1:'It is getting rather full down there.',high2:'You say there is no more room? That is what they all say.',over1:'That’s it. The crypt is full. I’m going home.',over2:'Well. At least you won’t be lonely.',
 deep2:'One floor down. Mind the smell.',deep3:'The rats do not come down this far.',deep4:'These graves are older. Nobody remembers the names.',deep5:'I never dig this deep. Not on my own.',deep6:'Down here, they are buried standing up.',deep7:'Listen. They are knocking back.',deep8:'No priest has ever been down here.',deep9:'It is getting warmer. That is not a good sign.',deep10:'That was the last of my rope.',deeper1:'So, we are going even deeper.',deeper2:'They did not expect you until much later.',deeper3:'You are still alive? Well, that can change.',deeper4:'There is always another floor.',
 hand:'That one always wants to shake hands.',wolf:'Ah. You have met the dog.',dead:'Don’t mind her. She only wants her comb back.',count:'My mistake. That one was taken.'};
const often={start:0,two:45,four:20,restless:30,woke:0,count1:0,whole:0,high:60,over:0},was={};let quiet=0;
const voice=i=>{was.line=i;quiet=performance.now()/1000+5;Snd.line(here(`voice/${i}.mp3`),.85)};
export function speak(k){const n=performance.now()/1000,l=Object.keys(SAY).filter(i=>i.replace(/\d+/,'')===k||i===k);if(!l.length||n-(was[k]??-999)<often[k]||n<quiet&&k!=='over'&&k!=='woke')return;was[k]=n;const q=l.filter(i=>i!==was.line),i=q[R()*q.length|0]||l[0];voice(i);say(SAY[i],'',Math.max(2.4,1.2+SAY[i].length*.055))}
/** the line for a level, or about somebody you have met: he says it, and you get the words */
export function deeper(l,met){let i=met||'deep'+l;if(!SAY[i]){const q=[1,2,3,4].map(n=>'deeper'+n).filter(n=>n!==was.deep);i=q[R()*q.length|0]}was.deep=i;return{text:SAY[i],say:()=>voice(i)}}
export const fetchVoice=()=>{for(const k in SAY)Snd.fetchLine(here(`voice/${k}.mp3`))};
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
export const tune=player(SCORE,{speed:l=>138+Math.min(15,l-1)*6.5,stops,vol:.78});
