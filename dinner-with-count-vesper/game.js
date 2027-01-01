import {open,G,Snd,el,btn,stat,panel,say,ask,finish,wait} from '../shared/shell.js';
import {materials,room,candlestick,sconce,lit,light,box,cyl,table,chair,portrait,paint,lids,canvas,F,T} from '../shared/set.js';
import {Game,FOES} from './rules.js';
let M,run,busy=true,P=[],mine,theirs,faces=[],stacks={},flip=0,flipTo=0,tellT=0,tellK='',line='';
const face=n=>canvas(340,480,(c,W,H)=>{c.fillStyle='#e9dcba';c.fillRect(0,0,W,H);c.strokeStyle='#5c1410';c.lineWidth=10;c.strokeRect(16,16,W-32,H-32);c.fillStyle=n>5?'#5c1410':'#15100c';c.textAlign='center';c.font=`bold 230px ${F}`;c.fillText(n,W/2,H*.64);c.font=`bold 54px ${F}`;c.fillText(n,48,78);c.save();c.translate(W-48,H-78);c.rotate(Math.PI);c.fillText(n,0,0);c.restore()});
async function setup(){M=materials(G);const b=room(G,M,{w:6,h:4.2,d:6}),fl=[];table(b,M,0,2.7,2.7,1.5,.8);b.add(M.velvet,box(2.3,.012,1.15),0,.807,2.7);
 const fam=paint(G.r);P=FOES.map(f=>{const g=portrait(M,fam[f.k],.98);g.position.set(0,1.42,1.62);g.rotation.x=-.05;g.visible=false;g.userData.g0=fam[f.k].glow;G.scene.add(g);return g});
 for(const x of[-.95,.95])candlestick(b,M,fl,x,.812,2.35,.26,1.2);for(const x of[-1.9,1.9])sconce(b,M,fl,x,2.4,.08);
 chair(b,M,0,1.62,0,1.5,2.15);
 b.add(M.rug,new T.PlaneGeometry(4.4,4).rotateX(-Math.PI/2),0,.012,2.8);b.done(G.scene);lit(G,fl);
 const back=canvas(340,480,(c,W,H)=>{c.fillStyle='#4a0d12';c.fillRect(0,0,W,H);c.strokeStyle='#c79a4a';c.lineWidth=8;c.strokeRect(18,18,W-36,H-36);c.lineWidth=3;for(let i=-8;i<16;i++){c.beginPath();c.moveTo(i*40,30);c.lineTo(i*40+300,H-30);c.moveTo(i*40+300,30);c.lineTo(i*40,H-30);c.stroke()}}),edge=M.std({color:'#d8caa6'}),bm=M.std({map:back,roughness:.6});
 for(let n=1;n<=10;n++)faces[n]=M.std({map:face(n),roughness:.6});const card=()=>{const m=new T.Mesh(new T.BoxGeometry(.3,.42,.006),[edge,edge,edge,edge,faces[1],bm]);m.castShadow=true;G.scene.add(m);return m};
 mine=card();mine.position.set(0,.98,3.12);mine.rotation.x=-.62;theirs=card();theirs.position.set(0,.822,2.3);theirs.rotation.x=Math.PI/2;mine.visible=theirs.visible=false;
 for(const[k,x,z]of[['you',.62,3.15],['them',-.62,2.3],['pot',0,2.72]]){const s=new T.Mesh(cyl(.062,.062,.014,24),M.gold);s.position.set(x,.815,z);s.castShadow=true;G.scene.add(s);stacks[k]=s}
 light(G,0,1.75,2.75,13,7,'#ffab62',true);light(G,0,2.7,1.2,8,5);G.scene.add(new T.HemisphereLight('#3a4868','#3a2414',.7));G.look([0,2.05,5.4],[0,1.42,2.1],2.35,2.35);await fam.ready}
const pile=(k,n)=>{const s=stacks[k];s.visible=n>0;s.scale.y=Math.max(1,n);s.position.y=.813+.007*Math.max(1,n)};
function draw(moves=[]){const f=run.foe;pile('you',run.you);pile('them',run.them);pile('pot',run.pot);stat(el('span',{textContent:`You ${run.you}`}),el('span',{textContent:`${f.name} ${run.them}`}),el('small',{textContent:`pot ${run.pot}`}));
 const c=`${run.more} ${run.more===1?'coin':'coins'}`,L={call:`Call (${c})`,fold:'Fold',bet:`Bet (${c})`,check:'Check'};panel(el('p',{className:'big',textContent:line}),mine.visible?el('p',{textContent:`Your card is a ${run.mine}. The higher card wins.`,style:'text-align:center'}):null,moves.length?el('div',{className:'row fill'},...moves.map((m,i)=>btn(L[m],()=>act(m),{className:i?'':'main',id:'m_'+m}))):null)}
async function hand(){busy=true;const f=run.foe,old=run.now||1,d=run.deal();if(run.now>old&&run.table>1)say(`The candles burn lower. Every bet is ${run.now} coins now.`,'',3);mine.material[4]=faces[run.mine];theirs.material[4]=faces[run.theirs];flip=flipTo=0;mine.visible=theirs.visible=true;Snd.card(-.2);setTimeout(()=>Snd.card(.2),160);line='The cards are dealt.';draw();await wait(.9);
 Snd.mumble(f.voice,4);if(d.bet){Snd.coin();tellK=d.tell?f.tell:'';tellT=d.tell?1.7:0}line=d.bet?`${f.name} bets ${run.more===1?'a coin':run.more+' coins'}.`:`${f.name} checks.`;draw();await wait(1);busy=false;draw(run.moves())}
async function act(m){if(busy)return;busy=true;const f=run.foe,o=run.act(m);if(m==='bet'||m==='call')Snd.coin();
 if(o.folded){Snd.card();line=`${f.name} folds. You take ${o.pot} coins.`}else if(m==='fold'){line=`You fold. ${f.name} takes the pot.`}else{draw();await wait(.5);flipTo=1;Snd.card();await wait(.7);line=o.win?`${f.name} had a ${o.card}. You win ${o.pot} coins.`:`${f.name} had a ${o.card}. You lose the pot.`}
 if(o.win)Snd.good();else Snd.bad();draw();await wait(1.9);mine.visible=theirs.visible=false;
 if(o.over)return finish('You are out of coins',`${f.name} smiles with too many teeth.\n\nYou played ${run.hands} hands and beat ${run.i} of the family.`,run.score);
 if(o.beaten){const old=f.name;P[run.i].visible=false;if(run.nextFoe())return finish('You cleaned out the Count','He pays you in old gold coins. They are still warm. Nobody has ever beaten the whole family before.',run.score);Snd.walk(3);await ask(`${old} leaves the table`,`${run.foe.name} sits down in the empty chair. You are given two coins for your trouble.\n\nWatch closely. This one lies differently.`,'Deal');P[run.i].visible=true}
 hand()}
open({home:'#west-wing',textures:['wood','damask','marble','carpet'],lines:['Laying the table','Shuffling the cards','Counting the coins'],play:'Sit down',setup,env:[0,1.9,3],
 start(){run=new Game();P.forEach((p,i)=>p.visible=!i);hand();window.DINNER={get run(){return run},act,get busy(){return busy}}},
 frame(dt,t){flip+=(flipTo-flip)*Math.min(1,dt*7);theirs.rotation.x=Math.PI/2-flip*Math.PI;theirs.position.y=.822+Math.sin(flip*Math.PI)*.2;tellT=Math.max(0,tellT-dt);const p=P[run?run.i:0]?.userData;if(!p)return;const on=tellT>0&&tellT<1.4;
  p.look.set(on&&tellK==='look'?.95:Math.sin(t*.4)*.1,on&&tellK==='look'?.25:0);lids(p.m.userData,(on&&tellK==='blink'?Math.sin(tellT*16)>0:Math.sin(t*.6)>.995)?1:0,dt);p.m.userData.glow.value=p.g0*(on&&tellK==='glow'?4.5:1)+(on&&tellK==='glow'?1.2:0)}});
