// One set of sounds for every game in the house. Games bring their own recordings (pack, loop, line); what is made here on the spot is for the small things. Silence is the default; a gust of wind passes now and then.
let c,m,loud,nb,wind,ear,ring,now,hall;const R=Math.random,lines={},tapes={},packs={};
export const Snd={on:true,
 start(){if(c){if(c.state!=='running')c.resume().catch(()=>{});return}const K=window.AudioContext||window.webkitAudioContext;if(!K)return;c=new K();m=c.createGain();m.gain.value=Snd.on?.8*Snd.volume:0;const l=c.createDynamicsCompressor();m.connect(l).connect(c.destination);loud=c.createGain();loud.gain.value=Snd.on?Snd.volume:0;loud.connect(c.destination);
  nb=c.createBuffer(1,c.sampleRate*2,c.sampleRate);const d=nb.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=R()*2-1;
  const w=c.createBufferSource(),q=c.createBiquadFilter();wind=c.createGain();wind.gain.value=0;w.buffer=nb;w.loop=true;q.type='bandpass';q.frequency.value=380;q.Q.value=2.2;w.connect(q).connect(wind).connect(m);w.start();
  const blow=()=>{if(!document.hidden){const n=c.currentTime,d=3.5+R()*3;wind.gain.cancelScheduledValues(n);wind.gain.setValueAtTime(0,n);wind.gain.linearRampToValueAtTime(.05+R()*.07,n+d*.45);wind.gain.linearRampToValueAtTime(0,n+d)}setTimeout(blow,14000+R()*16000)};setTimeout(blow,3000)},
 set(v){Snd.on=v;if(m){const n=c.currentTime;for(const[g,k]of[[m,.8],[loud,1]]){g.gain.cancelScheduledValues(n);g.gain.setValueAtTime(v?k*Snd.volume:0,n)}}},volume:1,hrtf:false,
 /** recorded lines, for instance voice/check.mp3 next to the game. fetchLine gets one early, line plays it, loud() says how loud it is right now */
 fetchLine(u){return lines[u]??=fetch(u+(new URL(import.meta.url).search||'')).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).catch(()=>{delete lines[u];return null})},
 async line(u,v=1){if(!c||!Snd.on)return;const a=await Snd.fetchLine(u);if(!a)return;try{const b=await c.decodeAudioData(a.slice(0)),s=c.createBufferSource(),g=c.createGain();if(!ear){ear=c.createAnalyser();ear.fftSize=1024;ring=new Float32Array(1024)}s.buffer=b;g.gain.value=v;s.connect(g).connect(m);g.connect(ear);now?.stop();now=s;s.onended=()=>{if(now===s)now=null};s.start()}catch{}},
 /** gets a recording ready to sound at once */
 ready(u){return tapes[u]??=Snd.fetchLine(u).then(a=>a&&c?c.decodeAudioData(a.slice(0)):null).catch(()=>null).then(b=>{if(!b)delete tapes[u];return b})},
 /** a recording at a place in the room (pan = what place() gives), rate = how fast it runs. Unlike line(), it lets everything else go on */
 async sample(u,{v=1,pan=0,rate=1}={}){if(!c||!Snd.on)return;const b=await Snd.ready(u);if(!b)return;const s=c.createBufferSource(),g=c.createGain();s.buffer=b;s.playbackRate.value=rate;g.gain.value=v;s.connect(g).connect(Snd.out(pan));s.start()},
 /** a recording that goes round and round, from its first tenth of a second and `period` seconds long. turn(how loud, how fast) */
 async loop(u,period){const b=c&&await Snd.ready(u);if(!b)return null;const s=c.createBufferSource(),g=c.createGain();s.buffer=b;s.loop=true;s.loopStart=.1;s.loopEnd=.1+period;g.gain.value=0;s.connect(g).connect(m);s.start(0,.1);return{turn(v,r){g.gain.setTargetAtTime(v,c.currentTime,.07);s.playbackRate.setTargetAtTime(r,c.currentTime,.07)}}},
 /** many short recordings in one file, with a list of where each one is (tools/sound/pack.py): <u>.mp3 and <u>.json. Every sound has several versions, and no version comes twice in a row. In front there is a click, because not every browser unpacks an mp3 from the same place */
 pack(u){return packs[u]??=(()=>{const q=new URL(import.meta.url).search||'',P={map:null,buf:null,last:{},shift:0,
  fetch(){return P.got??=Promise.all([fetch(u+'.json'+q).then(r=>r.json()),Snd.fetchLine(u+'.mp3')]).then(([m,a])=>{if(!a)throw 0;P.map=m;return a}).catch(()=>{P.got=null;return null})},
  ready(){return P.buf?Promise.resolve(P):P.busy??=P.fetch().then(a=>a&&c?c.decodeAudioData(a.slice(0)):null).catch(()=>null).then(b=>{P.busy=null;if(!b)return P;const d=b.getChannelData(0);let i=0,m=0;for(let k=b.sampleRate*.13|0;k--;){const v=Math.abs(d[k]);if(v>m){m=v;i=k}}P.shift=i/b.sampleRate-.05;P.buf=b;return P})},
  /** v = how loud, rate = how fast, spread = how much that may differ, pan = what place() gives, wet = how much of the room you hear, dull = how much is between you and it (0 to 1), n = this version and no other, hard = past everything that keeps the sound even, while all the rest holds its breath. Gives how long it lasts */
  play(k,{v=1,rate=1,spread=.03,pan=0,wet=0,dull=0,at=0,n,hard}={}){if(!c||!Snd.on)return 0;if(!P.buf){const t=c.currentTime;P.ready().then(()=>P.buf&&c.currentTime-t<.5&&P.play(k,{v,rate,spread,pan,wet,dull,n,hard}));return 0}const l=P.map[k];if(!l)return 0;let i=n??(l.length>1?R()*(l.length-1)|0:0);if(n===undefined&&l.length>1&&i>=(P.last[k]??-1))i+=P.last[k]===undefined?0:1;P.last[k]=i;const[a,d]=l[i%l.length],r=rate*(1+(R()*2-1)*spread),t=c.currentTime+at,s=c.createBufferSource(),g=c.createGain();s.buffer=P.buf;s.playbackRate.value=r;g.gain.value=v*(.9+R()*.2);let o=s.connect(g);if(dull>.02){const f=c.createBiquadFilter();f.type='lowpass';f.frequency.value=300+15000*(1-dull)**2.4;o=o.connect(f)}o.connect(hard?loud:Snd.out(pan));if(hard){const g=m.gain;g.cancelScheduledValues(t);g.setTargetAtTime(.22*Snd.volume,t,.012);g.setTargetAtTime(.8*Snd.volume,t+d*.55,.45)}if(wet&&hall){const w=c.createGain();w.gain.value=wet;o.connect(w).connect(hall)}s.start(t,Math.max(0,a+P.shift),d);return d/r}};return P})()},
 /** the answer of a room (tools/sound/air.py): whatever is played with `wet` rings on in it */
 async room(u,v=1){const a=await Snd.fetchLine(u);if(!a||!c||hall)return;try{const b=await c.decodeAudioData(a.slice(0)),k=c.createConvolver(),g=c.createGain();k.buffer=b;g.gain.value=v;k.connect(g).connect(m);hall=k}catch{}},
 /** for a game that makes its own music: the clock of the sound, and where to put it */
 wires:()=>c&&{c,m,hall},
 loud(){if(!now||!ear)return 0;ear.getFloatTimeDomainData(ring);let s=0;for(const x of ring)s+=x*x;return Math.min(1,Math.sqrt(s/1024)*3.4)},
 /** a place in the room: give it as pan to any sound below. Closer than near it is as loud as it gets */
 place(x,y,z,near=1.6,fall=1.3){if(!c)return 0;const p=c.createPanner();p.panningModel=Snd.hrtf?'HRTF':'equalpower';p.distanceModel='inverse';p.refDistance=near;p.rolloffFactor=fall;p.maxDistance=60;const n=c.currentTime;p.positionX?(p.positionX.setValueAtTime(x,n),p.positionY.setValueAtTime(y,n),p.positionZ.setValueAtTime(z,n)):p.setPosition(x,y,z);p.connect(m);return p},
 /** where your ears are, which way you look and what is up */
 ears(p,f,u){if(!c)return;const l=c.listener,n=c.currentTime+.02;if(l.positionX){[['positionX',p[0]],['positionY',p[1]],['positionZ',p[2]],['forwardX',f[0]],['forwardY',f[1]],['forwardZ',f[2]],['upX',u[0]],['upY',u[1]],['upZ',u[2]]].forEach(([k,v])=>l[k].linearRampToValueAtTime(v,n))}else{l.setPosition(...p);l.setOrientation(...f,...u)}},
 /** a sound that goes on until stop(): fs = [[frequency, volume, kind], …], air = a breath of noise */
 hold(place,fs,air=0){if(!c)return null;const g=c.createGain(),n=c.currentTime,l=[];g.gain.setValueAtTime(0,n);g.gain.linearRampToValueAtTime(1,n+.5);g.connect(place||m);for(const[f,v,k]of fs){const o=c.createOscillator(),q=c.createGain();o.type=k||'sine';o.frequency.value=f;q.gain.value=v;o.connect(q).connect(g);o.start();l.push(o)}if(air){const s=c.createBufferSource(),b=c.createBiquadFilter(),q=c.createGain();s.buffer=nb;s.loop=true;b.type='bandpass';b.frequency.value=520;b.Q.value=1.4;q.gain.value=air;s.connect(b).connect(q).connect(g);s.start();l.push(s)}return{stop(){const n=c.currentTime;g.gain.cancelScheduledValues(n);g.gain.setValueAtTime(g.gain.value,n);g.gain.linearRampToValueAtTime(0,n+.25);for(const o of l)o.stop(n+.3)},level(v){g.gain.setTargetAtTime(v,c.currentTime,.1)}}},
 out(pan){if(!pan||!c.createStereoPanner)return m;if(pan.connect)return pan;const p=c.createStereoPanner();p.pan.value=pan;p.connect(m);return p},
 tone(f,d,{to=f,v=.3,at=0,type='sine',pan=0,a=.005}={}){if(!c)return;const n=c.currentTime+at,o=c.createOscillator(),g=c.createGain();o.type=type;o.frequency.setValueAtTime(f,n);o.frequency.exponentialRampToValueAtTime(to,n+d);g.gain.setValueAtTime(.0001,n);g.gain.linearRampToValueAtTime(v,n+a);g.gain.exponentialRampToValueAtTime(.0005,n+Math.max(d,a+.01));o.connect(g).connect(Snd.out(pan));o.start(n);o.stop(n+Math.max(d,a+.01)+.03)},
 noise(d,{f=800,to=f,q=1,v=.4,at=0,type='bandpass',a=.002,pan=0}={}){if(!c)return;const n=c.currentTime+at,s=c.createBufferSource(),b=c.createBiquadFilter(),g=c.createGain();s.buffer=nb;s.loop=true;b.type=type;b.Q.value=q;b.frequency.setValueAtTime(f,n);b.frequency.exponentialRampToValueAtTime(to,n+d);g.gain.setValueAtTime(.0001,n);g.gain.linearRampToValueAtTime(v,n+a);g.gain.exponentialRampToValueAtTime(.0005,n+Math.max(d,a+.01));s.connect(b).connect(g).connect(Snd.out(pan));s.start(n,R());s.stop(n+Math.max(d,a+.01)+.03)},
 /** something wooden is hit: a click that makes the wood ring. k = pitch, v = force, ring = how hollow */
 wood(k=1,v=1,ring=1,at=0,pan=0){v*=3.2;k*=.95+R()*.1;Snd.noise(.022,{f:2100*k,to:700,v:.34*v,type:'lowpass',at,pan});for(const[f,d,g]of[[188,.075,.17],[431,.05,.12],[797,.032,.07],[1310,.02,.035]])Snd.tone(f*k,d*ring,{to:f*k*.94,v:g*v,at,pan})},
 slip(at=0,n=24,v=1,pan=0){const f=640+R()*160;for(let i=0,t=at;i<n;i++){const q=i/n;t+=.011+.03*Math.pow(Math.abs(q-.45)*1.7,1.5)+R()*.006;const g=v*(.35+.65*Math.sin(q*Math.PI))*(.6+R()*.4);Snd.noise(.014,{f:f*(1+q*.4),q:7,v:1.3*g,at:t,pan});Snd.noise(.01,{f:f*2.6*(1+q*.3),q:6,v:.5*g,at:t,pan})}},
 foot(at=0,pan=0){Snd.wood(.84,.5,1,at,pan);Snd.wood(1.05,.18,.7,at+.09,pan)},
 walk(n=4,gap=.42){for(let i=0;i<n;i++)Snd.foot(i*gap,i%2?.15:-.15)},
 knock(n=3,pan=0){for(let i=0;i<n;i++)Snd.wood(.72,.42,1.5,i*.2,pan)},
 creak(pan=0){Snd.slip(0,34,.6,pan)},
 door(pan=0){Snd.slip(0,40,.5,pan);Snd.wood(.6,.42,1.6,.75,pan)},
 paper(){for(let i=0;i<3;i++)Snd.noise(.09,{f:2600+R()*2400,v:.2,a:.03,at:i*.07})},
 card(pan=0){Snd.noise(.05,{f:3800,to:1800,v:.8,a:.006,pan});Snd.noise(.02,{f:900,v:.8,at:.045,type:'lowpass',pan})},
 click(){Snd.noise(.014,{f:3400,v:1.1,q:2});Snd.noise(.012,{f:2200,v:.7,q:2,at:.03})},
 match(){Snd.noise(.3,{f:2600,to:5200,q:.7,v:.3,a:.04})},
 puff(){Snd.noise(.5,{f:1500,to:220,q:.6,v:.45,a:.04})},
 bell(k=1,v=1){for(const[f,g,d]of[[1,1,1.5],[2.01,.5,1],[2.76,.42,.8],[5.4,.2,.4]])Snd.tone(880*k*f,d,{v:.13*g*v,a:.002})},
 strike(n=1){for(let i=0;i<n;i++)for(const[f,g,d]of[[1,1,2.6],[2.02,.55,1.7],[2.8,.4,1.2],[4.1,.18,.7]])Snd.tone(196*f,d,{v:.2*g,a:.004,at:i*1.05})},
 good(){[523,659,784].forEach((f,i)=>Snd.tone(f,.7,{v:.1,at:i*.09,type:'triangle'}))},
 bad(){Snd.tone(196,.5,{to:98,v:.22,type:'triangle'});Snd.tone(207,.5,{to:92,v:.16,type:'triangle'})},
 heart(v=1){Snd.tone(62,.16,{to:40,v:.7*v});Snd.tone(55,.17,{to:36,v:.5*v,at:.22})},
 whisper(pan=0){for(let i=0;i<7;i++)Snd.noise(.13+R()*.12,{f:2000+R()*2600,q:3,v:.2,a:.05,at:i*.17+R()*.05,pan})},
 mumble(k=1,n=6,pan=0){for(let i=0;i<n;i++){const f=(105+R()*45)*k;Snd.tone(f,.14,{to:f*(.85+R()*.3),v:.09,type:'sawtooth',at:i*.15,a:.03,pan});Snd.noise(.12,{f:(500+R()*500)*k,q:4,v:.22,a:.03,at:i*.15,pan})}},
 groan(pan=0){for(let i=0;i<3;i++)Snd.tone(88+i*3.5,1.7,{to:55,v:.11,type:'sawtooth',a:.4,pan});Snd.noise(1.7,{f:300,to:160,q:3,v:.35,a:.5,pan})},
 growl(pan=0){for(let i=0;i<12;i++)Snd.noise(.05,{f:190+R()*80,q:2.5,v:1.5*Math.sin((i+1)/13*Math.PI),at:i*.045,pan})},
 shriek(pan=0){for(const[f,t]of[[700,2100],[930,2500],[1240,1500]])Snd.tone(f,.75,{to:t,v:.12,type:'sawtooth',a:.02,pan});Snd.noise(.8,{f:1500,to:3600,q:1.5,v:.7,a:.02,pan});Snd.tone(70,.7,{to:26,v:.8})},
 thunder(){Snd.noise(3.4,{f:420,to:50,v:1.2,type:'lowpass',a:.12,q:.5})},
 caw(pan=0,k=1){for(let j=0;j<2+(R()*2|0);j++){const t=j*.3;for(const f of[620,930,1420])Snd.tone(f*k,.19,{to:f*k*.72,v:.055,type:'sawtooth',at:t,a:.02,pan});Snd.noise(.18,{f:1500*k,to:1000*k,q:2,v:.4,at:t,a:.02,pan})}},
 flap(pan=0){for(let i=0;i<7;i++)Snd.noise(.07,{f:420,to:220,q:.8,v:.65*(1-i/9),at:i*.09,a:.02,pan})},
 dig(){for(let i=0;i<3;i++){Snd.noise(.16,{f:900,to:350,q:.7,v:.55,a:.03,at:i*.5});Snd.noise(.22,{f:500,to:240,q:.6,v:.4,a:.05,at:i*.5+.22})}},
 coin(){for(const[f,g]of[[2650,1],[3920,.6],[5480,.35]])Snd.tone(f,.42,{v:.11*g,a:.001});Snd.tone(3100,.3,{v:.05,at:.09,a:.001})},
 glass(d=1){Snd.noise(d,{f:2300,to:1700,q:9,v:.35,a:d*.3})},
 tick(k=1){Snd.noise(.012,{f:3000*k,q:3,v:1.5});Snd.tone(1500*k,.025,{v:.09,a:.001})},
 gears(n=8){for(let i=0;i<n;i++)Snd.tick(i%2?1:.8,i)},
 metal(){Snd.noise(.05,{f:2400,q:4,v:1.2});for(const f of[640,1510,2740])Snd.tone(f,.22,{v:.075,a:.001})},
 jam(){Snd.metal();Snd.noise(.5,{f:900,to:300,q:3,v:.6,a:.01,at:.05});Snd.wood(.5,.35,2,.1)},
 whoosh(){Snd.noise(1,{f:300,to:1700,q:.9,v:.5,a:.5})}
};
