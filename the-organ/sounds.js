// The sound of The Organ. Every pipe is made live: you play it yourself, so it has to speak the moment you press. The rest of the hall (snoring, wind, footsteps) is recorded by tools/organ.
import {Snd} from '../shared/sound.js';
import {voice} from './rules.js';
const here=f=>new URL(f,import.meta.url).href,hz=m=>440*2**((m-69)/12),R=Math.random,clamp=(x,a,b)=>x<a?a:x>b?b:x;
/** the kinds of pipe: how loud their overtones are */
const PIPE={flute:[1,.13,.17,.04,.05,.015],stopped:[1,.02,.34,.01,.11,0,.04],principal:[1,.60,.38,.24,.16,.11,.08,.055,.04,.03,.02],string:[.55,.80,.72,.60,.46,.36,.28,.22,.17,.13,.10,.08],reed:[.62,.88,1,.86,.72,.56,.44,.34,.27,.21,.16,.13,.10,.08,.06,.05]};
/** the stops of every piece, as the organist pulls them: [pipe, times the pitch (.5 = an octave lower), how loud, from which part of the piece]. top = your own keys, low = the pedals, mid = the other hand. trem = how much it trembles */
const STOPS={
 lullaby:{trem:1,top:[['flute',1,1],['flute',2,.34],['stopped',1,.3]],low:[['stopped',.5,.8],['flute',1,.7]],mid:[['stopped',1,.9],['flute',2,.12]]},
 greensleeves:{trem:.5,top:[['principal',1,.62],['flute',1,.6],['flute',2,.30],['string',1,.18]],low:[['stopped',.5,.8],['principal',1,.35]],mid:[['stopped',1,.8],['flute',2,.16]]},
 elise:{trem:.25,top:[['flute',1,.8],['string',1,.34],['flute',2,.30],['flute',3,.10]],low:[['stopped',1,.9],['flute',2,.25]],mid:[['stopped',1,.8]]},
 funeral:{trem:0,top:[['principal',1,.8],['principal',.5,.42],['reed',1,.24],['principal',2,.24]],low:[['stopped',.5,1],['principal',.5,.5],['reed',.5,.16]],mid:[['principal',1,.5],['stopped',.5,.35]]},
 mountain:{trem:0,top:[['stopped',1,1],['flute',2,.30],['principal',1,.6,.22],['principal',2,.42,.38],['reed',1,.34,.50],['principal',4,.24,.56],['reed',.5,.22,.70]],low:[['stopped',1,.7],['flute',2,.2],['principal',1,.5,.35],['stopped',.5,.8,.5],['reed',.5,.28,.62]],mid:[['stopped',1,.6],['principal',1,.5,.4],['principal',2,.3,.6]]},
 toccata:{trem:0,top:[['principal',1,.8],['principal',2,.55],['principal',4,.34],['principal',3,.18],['principal',6,.12],['principal',.5,.30],['reed',1,.26]],low:[['stopped',.5,1],['principal',.5,.6],['principal',1,.45],['reed',.5,.34]],mid:[['principal',1,.6],['principal',2,.34],['stopped',.5,.3]]}};
const LOUD={top:.150,low:.105,mid:.036},FULL=72;
/** all stops of a hand become two waves that are a hair apart: that is what makes it many pipes and not one */
function waves(c,l){const o=[];for(const half of[0,1]){const s=l.filter((_,i)=>i%2===half);if(!s.length)continue;const base=Math.min(...s.map(q=>q[1])),r=new Float32Array(FULL+1),i=new Float32Array(FULL+1);let e=0;for(const[k,x,g]of s)PIPE[k].forEach((v,j)=>{const h=Math.round(x/base*(j+1));if(h>FULL)return;const a=(h*h*1.7+j*2.1)%6.283;r[h]+=g*v*Math.cos(a);i[h]+=g*v*Math.sin(a)});for(let h=1;h<=FULL;h++)e+=r[h]*r[h]+i[h]*i[h];o.push({w:c.createPeriodicWave(r,i,{disableNormalization:true}),base,e:Math.sqrt(e/2)})}return o}
/** a church of stone: three seconds before it is quiet again */
function church(c,s=3.1){const n=c.sampleRate*s|0,b=c.createBuffer(2,n,c.sampleRate);for(const k of[0,1]){const d=b.getChannelData(k);let l=0,h=0;for(let i=0;i<n;i++){const t=i/c.sampleRate,w=(R()*2-1)*Math.exp(-t*2.15);l+=(w-l)*(.10+.62*Math.exp(-t*2.4));h+=(l-h)*.004;d[i]=(l-h)*Math.min(1,t/.018)*.9}for(let j=0;j<14;j++){const i=(.011+.085*R()**1.2)*c.sampleRate|0;d[i]+=(R()<.5?-1:1)*(.55-.03*j)}}return b}
let c=null,bus=null,hiss=null,live=new Set(),bank={},piece='lullaby';
function wire(){const w=Snd.wires();if(!w)return null;if(c===w.c)return c;c=w.c;/* music also sounds when the switch on the side of an iPhone is on silent */try{navigator.audioSession.type='playback'}catch{}const out=c.createGain(),wet=c.createConvolver(),send=c.createGain(),dry=c.createGain(),trem=c.createGain(),lfo=c.createOscillator(),vib=c.createGain(),sway=c.createGain(),top=c.createGain();wet.buffer=church(c);dry.gain.value=.78;send.gain.value=.50;out.gain.value=1;top.connect(dry);top.connect(send);dry.connect(out);send.connect(wet).connect(out);out.connect(w.m);trem.gain.value=1;trem.connect(top);lfo.frequency.value=5.4;vib.gain.value=0;sway.gain.value=0;lfo.connect(vib);lfo.connect(sway).connect(trem.gain);lfo.start();bus={out,top,trem,vib,sway,dry,send};
 hiss=c.createBuffer(1,c.sampleRate,c.sampleRate);const d=hiss.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=R()*2-1;return c}
/** the waves of a hand in this part of the piece; more stops join as it goes on */
function stops(k,at=1){const s=STOPS[piece][k].filter(q=>(q[3]||0)<=at),id=piece+k+s.length;return bank[id]??=waves(c,s)}
/** one note. t = when, d = how long (Infinity: until stop()), k = which hand. Gives something to stop it with */
function pipe(m,t,d,k,at=1,v=1){const f=hz(m),low=k==='low',a=low?.050:k==='mid'?.035:.016,g=c.createGain(),l=LOUD[k]*v*(m>76?1-.018*(m-76):1)*(low&&m<43?1.15:1),W=stops(k,at),os=[];/* a pipe speaks with a little cough of wind */g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(l*1.10,t+a);g.gain.setTargetAtTime(l,t+a,.05);g.connect(k==='top'?bus.trem:bus.top);
 W.forEach((w,i)=>{const o=c.createOscillator(),q=c.createGain();o.setPeriodicWave(w.w);o.frequency.value=f*w.base;o.detune.value=(i?2.6:-2.2)+(R()-.5)*1.6;if(k==='top')bus.vib.connect(o.detune);q.gain.value=1/Math.max(.4,Math.hypot(...W.map(x=>x.e)))*.72;o.connect(q).connect(g);o.start(t);os.push(o)});
 if(k!=='mid'){const s=c.createBufferSource(),b=c.createBiquadFilter(),q=c.createGain();s.buffer=hiss;b.type='bandpass';b.frequency.value=Math.min(7000,f*(low?6:3.2));b.Q.value=1.1;q.gain.setValueAtTime(0,t);q.gain.linearRampToValueAtTime(l*(low?.5:.62),t+.006);q.gain.exponentialRampToValueAtTime(.0004,t+(low?.11:.055));s.connect(b).connect(q).connect(k==='top'?bus.trem:bus.top);s.start(t,R()*.8,.14)}
 const n={g,os,off:Infinity,stop(w,r=low?.10:.065){w=Math.max(w,c.currentTime);if(w>=n.off)return;n.off=w;g.gain.cancelScheduledValues(w);g.gain.setValueAtTime(t+a<w?l:0.0001,w);g.gain.setTargetAtTime(0,w,r/2.4);for(const o of os)o.stop(w+r*3)}};live.add(n);os[0].onended=()=>{live.delete(n);g.disconnect();if(k==='top')for(const o of os)try{bus.vib.disconnect(o.detune)}catch{}};if(d!==Infinity){const w=t+Math.max(.05,d);n.off=w;g.gain.setTargetAtTime(0,w-(low?.05:.03),low?.045:.028);for(const o of os)o.stop(w+.30)}return n}
/** the music: what the organ plays by itself, and the clock that everything listens to */
let P=null,T0=0,next=0,run=false,shift=0,est=null,held=[null,null,null,null],loud=1;
const late=()=>clamp(c.outputLatency||c.baseLatency||0,0,.35)+shift,part=t=>P?clamp(t/P.end,0,1):1;
export const music={
 /** from where: seconds of the piece, before zero is the silence before it */
 begin(play,id,from=-3.2){if(!wire())return false;piece=id;P=play;const s=STOPS[id];bus.vib.gain.value=5*s.trem;bus.sway.gain.value=.10*s.trem;music.hush(0);bus.out.gain.cancelScheduledValues(c.currentTime);bus.out.gain.setValueAtTime(1,c.currentTime);T0=c.currentTime+.12-from;next=0;while(next<P.back.length&&P.back[next].t<from-.02)next++;est=null;run=true;stops('top',0);stops('low',0);if(s.mid.length)stops('mid',0);music.ahead();return true},
 /** hands the next moment of music to the loudspeaker; call it every frame */
 ahead(){if(!run||!c)return;const now=c.currentTime-T0;while(next<P.back.length&&P.back[next].t<now+.34){const q=P.back[next++];if(q.t<now-.05)continue;for(const m of q.m)pipe(m,T0+q.t,q.d*(q.k==='low'?.94:.88),q.k,part(q.t),loud)}},
 /** where the music is, as you hear it. ms = a moment on the clock of the browser (that of a tap), otherwise now */
 time(ms){if(!c||!run)return null;const p=performance.now()/1000,raw=c.currentTime-p;est=est===null||Math.abs(raw-est)>.06?raw:est+(raw-est)*.06;const w=ms===undefined?p:clamp(ms/1000,p-.12,p);return w+est-T0-late()},
 /** you hit the right key: its note sounds, and what belongs to it follows */
 press(q,k){if(!c)return;const t=c.currentTime,a=part(q.t),s=q.s[0];held[k]?.stop(t);held[k]=null;const long=q.hold>0;for(const m of s.m){const n=pipe(m,t,long?Infinity:Math.max(.16,s.d*.92),'top',a,q.second?.62:1);if(long)held[k]=held[k]?{stop:((x,y)=>(w)=>{x.stop(w);y.stop(w)})(held[k],n)}:n}q.s.slice(1).forEach(e=>{const w=Math.max(t+.03,T0+e.t);for(const m of e.m)pipe(m,w,e.d*.92,'top',a)})},
 release(k,w=0){if(held[k]){held[k].stop(c.currentTime+w);held[k]=null}},
 /** the wrong key: two pipes that do not like each other */
 squeal(k){if(!c)return;const t=c.currentTime,g=c.createGain(),f=hz([57,62,67,72][k]+(R()*3|0));g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.085,t+.012);g.gain.setTargetAtTime(0,t+.13,.07);g.connect(bus.top);for(const[x,d]of[[1,0],[1.0595,-18],[1.498,31]]){const o=c.createOscillator();o.setPeriodicWave((bank.sour??=waves(c,[['reed',1,1]]))[0].w);o.frequency.setValueAtTime(f*x*1.03,t);o.frequency.exponentialRampToValueAtTime(f*x*.94,t+.34);o.detune.value=d;const q=c.createGain();q.gain.value=.42;o.connect(q).connect(g);o.start(t);o.stop(t+.6)}Snd.wood(.8,.30,1)},
 /** a note that you let pass: wind without a tone */
 wheeze(){if(!c)return;const t=c.currentTime,s=c.createBufferSource(),b=c.createBiquadFilter(),g=c.createGain();s.buffer=hiss;b.type='bandpass';b.frequency.setValueAtTime(900,t);b.frequency.exponentialRampToValueAtTime(420,t+.3);b.Q.value=1.6;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.055,t+.04);g.gain.setTargetAtTime(0,t+.12,.08);s.connect(b).connect(g).connect(bus.top);s.start(t,R()*.5,.5)},
 /** somebody is awake: all pipes at once, and then the wind runs out */
 collapse(){if(!c)return;run=false;music.hush(.05);const t=c.currentTime,g=c.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.20,t+.02);g.gain.setValueAtTime(.20,t+.30);g.gain.exponentialRampToValueAtTime(.0008,t+2.2);g.connect(bus.top);for(const m of[38,45,50,51,56,57,62,63,69]){const o=c.createOscillator(),q=c.createGain();o.setPeriodicWave(stops('top',1)[0].w);o.frequency.setValueAtTime(hz(m),t);o.frequency.setValueAtTime(hz(m),t+.30);o.frequency.exponentialRampToValueAtTime(hz(m-15-R()*4),t+2.1);q.gain.value=.16;o.connect(q).connect(g);o.start(t);o.stop(t+2.3)}},
 /** everything that sounds stops; s = how quickly */
 hush(s=.1){if(!c)return;const t=c.currentTime;for(const n of live)n.stop(t,s||.03);held.fill(null)},
 stop(s=.1){run=false;music.hush(s)},
 get running(){return run},get shift(){return shift},set shift(v){shift=v},get loud(){return loud},set loud(v){loud=v}};
// ---------- the hall ----------
const ONE=(n,v,o={})=>Snd.sample(here('sound/'+n+'.mp3'),{v,...o});
export const hear=(k,o={})=>{switch(k){
 case'snore':return ONE('snore-'+o.who,o.v??.26,{rate:.97+R()*.06});
 case'stir':return ONE('stir-'+o.who,.50,{rate:.97+R()*.06});
 case'gust':return ONE('gust',.62,{rate:.95+R()*.1});
 case'creak':return ONE('bed',.50,{rate:.94+R()*.12});
 case'step':return ONE(o.z>-6.3?'step-soft':'step-hard',Math.min(1,.26+.12*Math.max(0,o.z+6)),{rate:.90+R()*.18});
 case'come':return ONE('come-'+o.who,.85);
 case'out':return ONE('candles',.7);
 case'stop':return ONE('stop',.55,{rate:.94+R()*.12});
 case'ready':return ONE('bellows',.55)}};
export const KINDS=['maid','bride','ghost','mummy','were','vesper'];
export const fetchAll=()=>{for(const k of KINDS)for(const n of['snore-','stir-','come-'])Snd.fetchLine(here('sound/'+n+k+'.mp3'));for(const n of['gust','bed','step-soft','step-hard','candles','stop','bellows'])Snd.fetchLine(here('sound/'+n+'.mp3'));for(const n of LINES)Snd.fetchLine(here('voice/'+n+'.mp3'))};
export const warmUp=w=>{for(const n of['snore-','stir-','come-'])Snd.ready(here('sound/'+n+w+'.mp3'));for(const n of['gust','bed','step-soft','step-hard','candles'])Snd.ready(here('sound/'+n+'.mp3'))};
const LINES=['start1','start2','start3','stir1','stir2','stir3','caught1','caught2','caught3','end1','end2','end3','best'];
export const speak=(k,v=.9)=>Snd.line(here('voice/'+k+'.mp3'),v);
const BUS=()=>bus;
export {Snd,STOPS,LINES,wire,pipe,BUS};
