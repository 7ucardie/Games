// Ongewijzigde synthesizer uit de 2D-versie.
const R=Math.random;
/* ============ 2. AUDIO (Web Audio, alles synthetisch) ============ */
export const A={c:null,on:true,
 init(){if(A.c){if(A.c.state!=='running')A.c.resume().catch(()=>{});return}
  const K=window.AudioContext||window.webkitAudioContext;if(!K)return;
  const c=A.c=new K();A.m=c.createGain();A.m.gain.value=A.on?.5:0;const l=c.createDynamicsCompressor();A.m.connect(l).connect(c.destination);
  const b=A.nb=c.createBuffer(1,c.sampleRate,c.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=R()*2-1;
  A.beep=A.loopOsc('square',2000);A.hum=A.loopOsc('sawtooth',120);
  A.spray=A.loopNoise('highpass',1800);A.siz=A.loopNoise('bandpass',5200);A.fire=A.loopNoise('lowpass',420)},
 loopOsc(t,f){const o=A.c.createOscillator(),g=A.c.createGain();o.type=t;o.frequency.value=f;g.gain.value=0;o.connect(g).connect(A.m);o.start();return g},
 loopNoise(t,f){const s=A.c.createBufferSource(),q=A.c.createBiquadFilter(),g=A.c.createGain();s.buffer=A.nb;s.loop=true;q.type=t;q.frequency.value=f;g.gain.value=0;s.connect(q).connect(g).connect(A.m);s.start();return g},
 set(k,v){if(A.c&&A[k].last!==v){A[k].last=v;A[k].gain.setTargetAtTime(v,A.c.currentTime,k==='spray'?.06:.012)}},
 hush(){for(const k of['beep','hum','spray','siz','fire'])A.set(k,0)},
 tone(f,d,{t='square',v=.16,at=0,to}={}){if(!A.c)return;const n=A.c.currentTime+at,o=A.c.createOscillator(),g=A.c.createGain();o.type=t;o.frequency.setValueAtTime(f,n);if(to)o.frequency.exponentialRampToValueAtTime(to,n+d);g.gain.setValueAtTime(.0001,n);g.gain.linearRampToValueAtTime(v,n+.006);g.gain.exponentialRampToValueAtTime(.0006,n+d);o.connect(g).connect(A.m);o.start(n);o.stop(n+d+.03)},
 noise(d,{t='lowpass',f=800,to,v=.5,at=0,q=1}={}){if(!A.c)return;const n=A.c.currentTime+at,s=A.c.createBufferSource(),b=A.c.createBiquadFilter(),g=A.c.createGain();s.buffer=A.nb;s.loop=true;b.type=t;b.Q.value=q;b.frequency.setValueAtTime(f,n);if(to)b.frequency.exponentialRampToValueAtTime(to,n+d);g.gain.setValueAtTime(v,n);g.gain.exponentialRampToValueAtTime(.0006,n+d);s.connect(b).connect(g).connect(A.m);s.start(n,R()*.5);s.stop(n+d+.03)},
 zap(v=1){if(!A.c)return;const n=A.c.currentTime,o=A.c.createOscillator(),m=A.c.createOscillator(),mg=A.c.createGain(),g=A.c.createGain();o.type=m.type='sawtooth';o.frequency.value=170;m.frequency.value=67;mg.gain.value=420;m.connect(mg).connect(o.frequency);g.gain.setValueAtTime(.26*v,n);g.gain.exponentialRampToValueAtTime(.001,n+.34);o.connect(g).connect(A.m);o.start(n);m.start(n);o.stop(n+.36);m.stop(n+.36);A.noise(.3,{t:'bandpass',f:3200,q:2,v:.5*v})},
 screw(out){for(let i=0;i<4;i++)A.noise(.03,{t:'bandpass',f:out?2200+i*350:3300-i*350,q:5,v:.6,at:i*.032})},
 click(){A.tone(900,.03,{v:.08})},
 tick(){A.noise(.03,{f:500,v:.4})},
 fixed(){A.tone(880,.07,{v:.12});A.tone(1320,.11,{v:.12,at:.07})},
 cash(){A.tone(1568,.06,{v:.1,at:.45});A.tone(2093,.25,{v:.1,at:.52})},
 jingle(id){[523.25,659.25,783.99,1046.5].forEach((f,i)=>{A.tone(f,i===3?.35:.12,{v:.18,at:.12+i*.1});A.tone(f/2,i===3?.35:.12,{t:'triangle',v:.2,at:.12+i*.1})});
  if(id==='tamagotchi_pet')for(let i=0;i<8;i++)A.tone(2500+(i%2)*500,.045,{v:.09,at:.62+i*.065})},
 fail(){A.tone(190,.18,{t:'sawtooth',v:.2});A.tone(120,.34,{t:'sawtooth',v:.22,at:.17})},
 stamp(){A.tone(140,.14,{t:'sine',to:45,v:.8});A.noise(.1,{f:900,v:.7});A.noise(.35,{f:2600,to:300,v:.35,at:.6})},
 boom(){A.tone(100,.9,{t:'sine',to:20,v:1});A.noise(1.1,{f:1600,to:60,v:1.2});A.noise(.2,{t:'highpass',f:2500,v:.4})},
 bell(){A.tone(1320,.5,{t:'triangle',v:.22});A.tone(1980,.4,{t:'sine',v:.1})}
};
