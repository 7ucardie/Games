// What you hear in The Crypt: knocks and rumbles that tools/crypt/sound.py works out, the man with the ropes up there, and his waltz.
// The waltz is played live, so that it can hurry along with the game: first a music box, later the organ joins in.
import {say} from '../shared/shell.js';
import {Snd} from '../shared/sound.js';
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
const TUNE=[`A4:1.5 G#4:.5 A4 | D5:2 F5 | Eb5:1.5 D5:.5 Bb4 | C#5:2 E4 | F4 A4 D5 | F5:1.5 E5:.5 D5 | C#5 Bb4 G4 | A4:2 R
 | A4:1.5 G#4:.5 A4 | D5:2 F5 | Eb5:1.5 D5:.5 Bb4 | C#5:2 E4 | F4 A4 D5 | D5 F5 Bb5 | A5 G5:.5 E5:.5 C#5 | D5:3
 | C5 A4 F5 | E5:1.5 D5:.5 C5 | A5:1.5 G5:.5 F5 | E5:2 C5 | D5 Bb4 F5 | D5:1.5 C5:.5 Bb4 | G4 Bb4 Eb5 | E5 C#5 A4
 | A4:1.5 G#4:.5 A4 | D5:2 F5 | Eb5:1.5 D5:.5 Bb4 | C#5:2 E4 | F4 A4 D5 | D5 F5 Bb5 | A5 G5:.5 E5:.5 C#5 | D5:3
 | F5:2 D5 | Bb4:2 D5 | C5 Eb5 A4 | Bb4:3 | D5:2 Bb4 | A4 C5 F#4 | G4:2 Bb4 | D5:3
 | G5:2 Eb5 | F5 D5 Bb4 | C5 Eb5 G5 | F5:2 A4 | Bb4 D5 G5 | E5:1.5 D5:.5 Bb4 | C#5 E5 G5 | A5:2 R`,
 'Dm Dm Gm A7 Dm Bb A7 Dm Dm Dm Gm A7 Dm Bb A7 Dm F C7 Dm Am Bb Gm Eb A7 Dm Dm Gm A7 Dm Bb A7 Dm Bb Bb F7 Bb Gm D7 Gm Gm Eb Bb Cm F7 Gm Em A7 A7'],
 CHORD={Dm:['D2 A2','F3 A3 D4'],Gm:['G2 D2','G3 Bb3 D4'],A7:['A2 E2','G3 C#4 E4'],Bb:['Bb2 F2','F3 Bb3 D4'],F:['F2 C3','F3 A3 C4'],C7:['C3 G2','E3 Bb3 C4'],Am:['A2 E2','E3 A3 C4'],Eb:['Eb2 Bb2','G3 Bb3 Eb4'],F7:['F2 C3','F3 A3 Eb4'],D7:['D2 A2','F#3 A3 C4'],Cm:['C3 G2','G3 C4 Eb4'],Em:['E2 Bb2','G3 Bb3 D4']},
 midi=n=>{const[,a,b,o]=n.match(/([A-G])([#b]?)(\d)/);return{C:0,D:2,E:4,F:5,G:7,A:9,B:11}[a]+(b==='#'?1:b==='b'?-1:0)+12*(+o+1)},hz=m=>440*2**((m-69)/12);
/** everything as [beat, what, midi, how long] */
export const SCORE=(()=>{const o=[],c=TUNE[1].split(' ');TUNE[0].split('|').forEach((bar,i)=>{let b=i*3;for(const n of bar.trim().split(/\s+/)){const[p,l]=n.split(':'),d=+(l||1);if(p!=='R')o.push([b,'top',midi(p),d]);b+=d}const[low,up]=CHORD[c[i]].map(q=>q.split(' ').map(midi));o.push([i*3,'low',low[i%2&&c[i]===c[i-1]?1:0],1]);o.push([i*3,'hold',up[1],3]);for(const k of[1,2])for(const n of up)o.push([i*3+k,'pah',n,.5])});return o.sort((a,b)=>a[0]-b[0])})(),BEATS=TUNE[1].split(' ').length*3;
/** one player for one set of wires: start(level), and it keeps a little ahead of the clock */
export function band(c,to){const out=c.createGain(),wet=c.createConvolver(),send=c.createGain(),wave=a=>{const r=new Float32Array(a.length+1),i=new Float32Array(a.length+1);a.forEach((v,k)=>i[k+1]=v);return c.createPeriodicWave(r,i)},W={box:wave([1,.05,.02]),organ:wave([1,.62,.30,.46,.10,.22,.05,.20,.03,.06]),flute:wave([1,.10,.16,.02,.03]),reed:wave([1,.75,.62,.42,.34,.22,.16,.12,.08,.05]),pluck:wave([1,.45,.28,.16,.10,.06,.04])};
 {const n=c.sampleRate*2.4|0,b=c.createBuffer(2,n,c.sampleRate);for(const k of[0,1]){const d=b.getChannelData(k);let l=0;for(let i=0;i<n;i++){const t=i/c.sampleRate,w=(R()*2-1)*Math.exp(-t*2.9);l+=(w-l)*(.16+.55*Math.exp(-t*3.5));d[i]=l*Math.min(1,t/.012)}}wet.buffer=b}
 send.gain.value=.55;out.connect(to);send.connect(wet).connect(out);
 const note=(w,f,t,d,v,{a=.004,fall=0,rel=.06,pan=0,cut=0,bend=0}={})=>{const o=c.createOscillator(),g=c.createGain();let e=g;o.setPeriodicWave(W[w]);o.frequency.value=f;if(bend)o.detune.value=bend;o.connect(g);if(cut){const q=c.createBiquadFilter();q.type='lowpass';q.frequency.value=cut;g.connect(q);e=q}if(pan&&c.createStereoPanner){const p=c.createStereoPanner();p.pan.value=pan;e.connect(p);e=p}e.connect(out);e.connect(send);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+a);if(fall)g.gain.setTargetAtTime(0,t+a,fall);else{g.gain.setValueAtTime(v,t+Math.max(a,d-rel));g.gain.linearRampToValueAtTime(0,t+d)}o.start(t);o.stop(t+(fall?fall*6:d+.02))};
 return{out,play([,k,m,d],t,s,l){const f=hz(m);if(k==='top'){/* the music box */note('box',f*2,t,1,.105,{fall:.34,pan:.12});note('box',f*8.02,t,1,.022,{fall:.06,pan:.12});note('box',f*2*1.001,t,1,.045,{fall:.5,pan:-.1});if(l>=3)note('organ',f,t,d*s*.94,.040,{a:.030,pan:-.15});if(l>=6)note('organ',f/2,t,d*s*.94,.028,{a:.034,bend:4,pan:.2})}
  else if(k==='low'){note('pluck',f,t,1,.20,{fall:.20,cut:900});note('flute',f*2,t,1,.06,{fall:.16});if(l>=5)note('organ',f,t,s*2.6,.045,{a:.04,cut:700})}
  else if(k==='pah')note(l>=4?'organ':'flute',f,t,s*.34,l>=4?.022:.036,{a:.012,rel:.05,pan:(m%3-1)*.25});else if(l>=2)note('reed',f,t,d*s*.97,.0135+.0022*Math.min(6,l-2),{a:.12,rel:.2,cut:1400,pan:-.3})}}}
let on=true,B=null,clock=null,beat=0,next=0,k=0,lvl=1,rush=1,playing=false,gain=null;const level=()=>Snd.on&&on&&playing?.62:0;
const tick=()=>{const w=Snd.wires();if(!w||!B||!playing||!on)return;if(next<w.c.currentTime-.3){next=w.c.currentTime+.05}const s=60/(138+Math.min(15,lvl-1)*6.5)/rush;while(next<w.c.currentTime+.45){while(SCORE[k][0]<beat+1-1e-6){B.play(SCORE[k],next+(SCORE[k][0]-beat)*s+(R()-.5)*.008,s,lvl);if(++k>=SCORE.length)break}beat++;next+=s;if(beat>=BEATS||k>=SCORE.length){beat=0;k=0}}};
export const tune={start(){const w=Snd.wires();if(w&&!B){gain=w.c.createGain();gain.gain.value=0;gain.connect(w.m);B=band(w.c,gain)}beat=0;k=0;playing=true;rush=1;next=w?w.c.currentTime+.9:0;clock??=setInterval(tick,110);tune.fade(.3)},stop(){playing=false;tune.fade(.5)},pace(l){lvl=l},/** the grave is nearly full */rush(v){rush=v},hush(v){playing=!v;tune.fade(.15)},fade(s){const w=Snd.wires();if(w&&gain)gain.gain.setTargetAtTime(level(),w.c.currentTime,s)},on:()=>on,set(v){on=v;tune.fade(.1)}};
