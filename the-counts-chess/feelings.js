// What whoever sits across the table shows when a piece is taken. A pawn is a small thing, a queen is not, and everybody has their own way.
import {Snd,calm} from '../shared/shell.js';
import {POSE} from './count.js';
const R=()=>Math.random(),last={};
/** one of these, but never the same one twice in a row */
const pick=(k,...a)=>{const n=a.length;let i=R()*n|0;if(n>1&&last[k]===i)i=(i+1+(R()*(n-1)|0))%n;last[k]=i;return a[i]};
/** every line and sound somebody may need in a hurry */
export const HEARD={count:['laugh'],butler:['cough','sigh'],maid:['gasp','sigh']},LINES=['took1','took2','took3','lost1','lost2','lost3'];
/** o: who() and he() = who sits there, tween, wait, feel(mood, seconds), speak(line), sound(name, volume), bang(x) = a fist on the table, fast() */
export function feelings(o){let job=0,quiet=0;const free_=q=>{const h=o.he().arm[q];return h.k<.02&&!h.has&&!h.g};
 /** a hand that has nothing to do goes somewhere, stays there for a while and comes back. side = a hand that should do it */
 async function hand(p,hold=1,side,s=.44){const q=side||(free_('R')?'R':'L'),h=o.he().arm[q];if(calm||o.fast()||!free_(q))return;const j=h.gj=(h.gj||0)+1;h.p=POSE[p];h.to2=0;await o.tween(s,k=>{if(h.gj===j)h.g=k});if(h.gj!==j)return;await o.wait(hold);if(h.gj!==j)return;await o.tween(s*1.15,k=>{if(h.gj===j)h.g=1-k})}
 /** the hand is needed for a piece: quickly back */
 async function free(h){if(!h.g)return;const j=h.gj=(h.gj||0)+1,g=h.g;await o.tween(.24*g,k=>{if(h.gj===j)h.g=g*(1-k)});h.g=h.to2=0}
 const later=(s,fn)=>{const j=job;o.wait(s).then(()=>job===j&&fn())},act=(a,s)=>{const he=o.he();Object.assign(he.act,a);later(s,()=>{for(const k in a)he.act[k]=0})},
 /** says something, but not every time */
 words=(p,after,...l)=>{if(--quiet<0&&R()<p){quiet=1+R()*2|0;const w=pick(l[0],...l);later(after,()=>o.speak(w));return true}return false},took=(p,s=.25)=>words(p,s,'took1','took2','took3'),lost=(p,s=.25)=>words(p,s,'lost1','lost2','lost3'),
 /** four fingers on the table, one after the other */
 drum=n=>{const s=['L','R'].find(free_),h=s&&o.he().arm[s];if(!h)return;for(let i=0;i<n;i++)for(let j=0;j<4;j++){const t=i*.34+j*.062;Snd.wood(1.5+j*.06,.18*(.7+j*.12),.6,t,-.1);Snd.noise(.010,{f:3600,v:.11,q:2,at:t})}o.tween(n*.34,k=>{h.beat=Math.sin(Math.PI*Math.min(1,k*6)/2)*(k<1?1:0);h.bph=k*n*6.283})},
 /** a fist goes up, and comes down on the table */
 slam=async()=>{const s=['R','L'].find(free_),he=o.he(),h=s&&he.arm[s];if(!h||calm||o.fast())return o.bang(0);const j=h.gj=(h.gj||0)+1,on=()=>h.gj===j;h.p=POSE.up;h.p2=POSE.down;h.to2=0;act({nod:-.35},.5);await o.tween(.40,k=>{if(on())h.g=k});await o.tween(.11,k=>{if(on())h.to2=k*k});if(!on()){h.to2=0;return}he.kick=.9;act({nod:.55},1.1);o.bang(s==='R'?-1:1);await o.wait(.95);if(on())await o.tween(.55,k=>{if(on())h.g=1-k});if(on())h.to2=0};
 /* how each of them takes it. First what happens the moment the piece breaks; then [how many seconds to look at that face, what it shows meanwhile]. t = 1 pawn, 2 knight, 3 bishop, 4 rook, 5 queen */
 const WAY={
  count:{won(t){o.feel('grin',3);const loud=t>3||t>1&&R()<.5;return[t>3?2.9:loud?2:1.5,loud?()=>{o.feel('laugh',1.9);later(1.8,()=>o.feel('grin',2.4));act({laugh:1,nod:-.4},1.5);o.sound('laugh',t>3?1:.75);if(t>3)later(1.7,()=>t>4?o.speak('queen'):took(1,0))}
    :()=>{const said=took(t>1?.7:.4);pick('cw',()=>act({nod:.35,roll:.5},1.5),()=>hand('chin',1.1),()=>{act({nod:-.3,roll:-.3},1.3);if(!said&&R()<.5)o.sound('laugh',.55)})()}]},
   lost(t){o.feel('angry',4);if(t>3)return[2.7,()=>{later(.2,slam);later(1.0,()=>t>4?o.speak('lady'):lost(1,0))},1];if(t<2&&R()<.35)return[0,()=>drum(4)];
    return[1.7,()=>{lost(t>1?.7:.4);pick('cl',()=>hand('wag',1.15),()=>{act({turn:-.45,nod:.25},.5);later(.5,()=>act({turn:.45,nod:.25},.5))},()=>act({nod:.7},1.5))()}]}},
  butler:{won(t){o.feel(t>3?'smug':'brow',3.2);return[t>3?2.3:1.6,()=>{later(.15,()=>act({nod:t>1?1:.75},.6));/* a small bow */if(t>4)later(.6,()=>o.speak('queen'));else took(t>1?.7:.45,.5)}]},
   lost(t){const big=t>3;o.feel(big?'hurt':'brow',big?3.9:3);return[big?2.4:1.7,()=>{if(big){act({shut:1,shrug:-.9,nod:.4},1.2);o.sound('sigh');later(1.3,()=>t>4?o.speak('lady'):lost(1,0))}else if(lost(t>1?.6:.35))act({turn:.5,nod:-.2},1.1);
    else pick('bl',()=>{o.feel('hurt',2.1);hand('cough',.85);later(.48,()=>{o.sound('cough');const he=o.he();he.kick=.5;act({nod:.4},.75);later(.34,()=>he.kick=.6)})},()=>act({turn:.6,nod:-.3},1.2))()}]}},
  maid:{won(t){const two=t>3;o.feel('shock',two?1.5:1.1);o.he().kick=two?.9:.5;o.sound('gasp');return[two?2.5:1.7,()=>{if(t>4)later(.9,()=>o.speak('queen'));else took(two?1:t>1?.65:.4,.4);later(two?1:.6,()=>o.feel(two?'glad':'shy',2.6));
    if(two){hand('mouth',1.1);hand('mouth',1.1,'L',.5)}else pick('mw',()=>hand('mouth',t>1?1:.8),()=>later(.3,()=>act({shrug:1,roll:.9},1.1)),()=>{hand('mouth',.6);later(.9,()=>act({roll:-.9},.9))})()}]},
   lost(t){const big=t>3;o.feel('sad',big?4:3.2);if(big)o.sound('gasp');return[big?2.5:1.8,()=>{if(big){hand('mouth',1.5);hand('mouth',1.5,'L',.5);act({shut:1,nod:.5},.9);later(.9,()=>t>4?o.speak('lady'):lost(1,0));return}
    const said=lost(t>1?.65:.4);pick('ml',()=>{hand('heart',1.1);act({roll:.8},1.5)},()=>{act({roll:-.9,nod:.5},1.5);if(!said)o.sound('sigh')},()=>{hand('heart',.8);act({nod:.6},1.1)})()}]}}};
 return{free,hand,/** he sees a piece break: won = he took it himself, t = which piece. Gives how many seconds to look at his face (s), what he does when you look (go), and whether the table should be in view (wide) */
  react(won,t){job++;const he=o.he();he.still();const w=WAY[o.who()]?.[won?'won':'lost'](Math.min(5,t));return w?{s:w[0],go:w[1],wide:w[2]}:null},/** everything back to how he sits */stop(){job++;const he=o.he();he.still();for(const s of['L','R']){const h=he.arm[s];h.gj=(h.gj||0)+1;h.g=h.to2=h.beat=0}}}}
