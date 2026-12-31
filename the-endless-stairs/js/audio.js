// Everything is synthesized. The two sounds that matter: a dull knock (sound step) and a sharp snap (rotten step).
let c,m,nb,dr,gust;const R=Math.random;
export const Snd={on:true,
 start(){if(c){if(c.state!=='running')c.resume().catch(()=>{});return}const K=window.AudioContext||window.webkitAudioContext;if(!K)return;c=new K();m=c.createGain();m.gain.value=Snd.on?.75:0;const l=c.createDynamicsCompressor();m.connect(l).connect(c.destination);
  nb=c.createBuffer(1,c.sampleRate*2,c.sampleRate);const d=nb.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=R()*2-1;
  dr=c.createGain();dr.gain.value=0;dr.connect(m);/* silent, with a draught from below now and then */for(const f of[41,41.7,61.5]){const o=c.createOscillator(),g=c.createGain();o.type='sine';o.frequency.value=f;g.gain.value=f>50?.25:.5;o.connect(g).connect(dr);o.start()}
  const w=c.createBufferSource(),q=c.createBiquadFilter(),lfo=c.createOscillator(),lg=c.createGain(),wg=c.createGain();w.buffer=nb;w.loop=true;q.type='bandpass';q.frequency.value=330;q.Q.value=4;lfo.frequency.value=.07;lg.gain.value=160;wg.gain.value=.5;lfo.connect(lg).connect(q.frequency);w.connect(q).connect(wg).connect(dr);w.start();lfo.start();
  const blow=()=>{if(!document.hidden){const n=c.currentTime,d=4+R()*3;dr.gain.cancelScheduledValues(n);dr.gain.setValueAtTime(0,n);dr.gain.linearRampToValueAtTime(.1,n+d*.5);dr.gain.linearRampToValueAtTime(0,n+d)}gust=setTimeout(blow,13000+R()*14000)};gust=setTimeout(blow,2500)},
 set(v){Snd.on=v;if(m)m.gain.value=v?.75:0},
 out(pan=0){if(!pan||!c.createStereoPanner)return m;const p=c.createStereoPanner();p.pan.value=pan;p.connect(m);return p},
 tone(f,d,{to=f,v=.3,at=0,type='sine',pan=0}={}){if(!c)return;const n=c.currentTime+at,o=c.createOscillator(),g=c.createGain();o.type=type;o.frequency.setValueAtTime(f,n);o.frequency.exponentialRampToValueAtTime(to,n+d);g.gain.setValueAtTime(.0001,n);g.gain.linearRampToValueAtTime(v,n+.005);g.gain.exponentialRampToValueAtTime(.0005,n+d);o.connect(g).connect(Snd.out(pan));o.start(n);o.stop(n+d+.03)},
 noise(d,{f=800,to=f,q=1,v=.4,at=0,type='bandpass',a=.002,pan=0}={}){if(!c)return;const n=c.currentTime+at,s=c.createBufferSource(),b=c.createBiquadFilter(),g=c.createGain();s.buffer=nb;s.loop=true;b.type=type;b.Q.value=q;b.frequency.setValueAtTime(f,n);b.frequency.exponentialRampToValueAtTime(to,n+d);g.gain.setValueAtTime(.0001,n);g.gain.linearRampToValueAtTime(v,n+a);g.gain.exponentialRampToValueAtTime(.0005,n+d);s.connect(b).connect(g).connect(Snd.out(pan));s.start(n,R());s.stop(n+d+.03)},
 /** seconds between playing a sound and hearing it; sounds start that much earlier to match the picture */
 get delay(){return c?Math.min(.25,c.outputLatency||c.baseLatency||0):0},
 /** a shoe on a plank: a short click that makes the wood ring for a moment. k = pitch, v = weight, ring = how hollow */
 wood(k=1,v=1,ring=1,at=0){v*=3.6;k*=.95+R()*.1;Snd.noise(.022,{f:2100*k,to:700,v:.34*v,type:'lowpass',at});for(const[f,d,g]of[[188,.075,.17],[431,.05,.12],[797,.032,.07],[1310,.02,.035]])Snd.tone(f*k,d*ring,{to:f*k*.94,v:g*v,at})},
 /** dry wood under tension: tiny slips, quick in the middle and slow at the ends */
 slip(at=0,n=24,v=1){const f=640+R()*160;for(let i=0,t=at;i<n;i++){const q=i/n;t+=.011+.03*Math.pow(Math.abs(q-.45)*1.7,1.5)+R()*.006;const g=3*v*(.35+.65*Math.sin(q*Math.PI))*(.6+R()*.4);Snd.noise(.014,{f:f*(1+q*.4),q:7,v:.5*g,at:t});Snd.noise(.01,{f:f*2.6*(1+q*.3),q:6,v:.2*g,at:t})}},
 solid(){Snd.wood(1,1)},
 creak(){Snd.wood(.92,.7);Snd.slip(.05)},
 crack(){Snd.wood(.66,.35,1.7);for(const[t,v]of[[.03,1],[.055,.5],[.1,.85],[.17,.45]]){Snd.noise(.028,{f:3400+R()*1500,q:1.4,v:v*1.1,at:t});Snd.noise(.05,{f:1300,q:2.5,v:v*.7,at:t})}},
 snap(){for(let i=0;i<9;i++)Snd.noise(.05,{f:900+R()*3500,q:1.3,v:1.1,at:i*.035+R()*.02});Snd.tone(75,.5,{to:28,v:1});for(let i=0;i<10;i++)Snd.noise(.06,{f:350+R()*600,q:2,v:.3/(1+i*.3),at:.45+i*.16+R()*.1})},
 foot(h=1){Snd.wood(.84*h,.8);Snd.wood(1.05*h,.28,.7,.085)},
 grab(){Snd.noise(.16,{f:500,to:180,v:.9,type:'lowpass',at:.18});Snd.noise(.4,{f:1500,to:500,q:.7,v:.24,a:.12,at:.34})},
 light(){Snd.noise(.35,{f:2600,to:5200,q:.7,v:.3,a:.04});[523,784].forEach((f,i)=>Snd.tone(f,.5,{v:.07,at:.1+i*.09,type:'triangle'}))},
 out_(){Snd.noise(.6,{f:1800,to:200,q:.6,v:.5,a:.05})},
 heart(v=1){Snd.tone(56,.16,{to:36,v:.8*v});Snd.tone(50,.17,{to:33,v:.55*v,at:.22})},
 shriek(pan=0){for(const[f,t]of[[700,2100],[930,2500],[1240,1500]])Snd.tone(f,.75,{to:t,v:.13,type:'sawtooth',pan});Snd.noise(.8,{f:1500,to:3600,q:1.5,v:.8,a:.02,pan});Snd.tone(70,.7,{to:26,v:1})},
 groan(pan=0){for(let i=0;i<3;i++)Snd.tone(88+i*3.5,1.9,{to:55,v:.13,type:'sawtooth',pan});Snd.noise(1.9,{f:300,to:160,q:3,v:.4,a:.5,pan})},
 bats(){for(let i=0;i<26;i++)Snd.tone(3200+R()*2600,.04,{to:2200+R()*4200,v:.045,at:R()*1.7,type:'square',pan:R()*2-1});Snd.noise(1.9,{f:900,to:2100,q:.6,v:.35,a:.5})},
 whoosh(){Snd.noise(1.5,{f:300,to:1700,q:.9,v:.6,a:.8});Snd.tone(190,1.5,{to:62,v:.16,type:'triangle'})},
 crash(v=1,at=0){Snd.noise(1.3,{f:700,to:90,v:.8*v,type:'lowpass',at});for(let i=0;i<7;i++)Snd.noise(.12,{f:400+R()*1800,q:2,v:.3*v,at:at+R()*.7})},
 whisper(pan){for(let i=0;i<7;i++)Snd.noise(.13+R()*.12,{f:2000+R()*2600,q:3,v:.16,a:.05,at:i*.19+R()*.05,pan})},
 fall(){Snd.noise(3.2,{f:250,to:2400,q:.5,v:.9,a:1});Snd.tone(420,2.6,{to:110,v:.12,type:'triangle'})}
};
