// Alles gesynthetiseerd: wind, hartslag van het huis, krakende deur, donder.
let c,m,hart;export const G={aan:true,
 start(){if(c){c.resume().catch(()=>{});return}const K=window.AudioContext||window.webkitAudioContext;if(!K)return;c=new K();m=c.createGain();m.gain.value=G.aan?.6:0;m.connect(c.destination);
  const w=G.ruis(true),f=c.createBiquadFilter(),g=c.createGain(),l=c.createOscillator(),lg=c.createGain();f.type='bandpass';f.frequency.value=420;f.Q.value=2.2;g.gain.value=.16;l.frequency.value=.09;lg.gain.value=230;l.connect(lg).connect(f.frequency);w.connect(f).connect(g).connect(m);w.start();l.start();
  hart=setInterval(()=>{if(!document.hidden)for(const a of[0,.24])G.toon(52,.2,.32,a,34)},3300)},
 ruis(loop){const b=c.createBuffer(1,c.sampleRate*2,c.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;const s=c.createBufferSource();s.buffer=b;s.loop=loop;return s},
 toon(f,d,v,at=0,to=f,type='sine'){if(!c)return;const n=c.currentTime+at,o=c.createOscillator(),g=c.createGain();o.type=type;o.frequency.setValueAtTime(f,n);o.frequency.exponentialRampToValueAtTime(to,n+d);g.gain.setValueAtTime(.0001,n);g.gain.linearRampToValueAtTime(v,n+.02);g.gain.exponentialRampToValueAtTime(.0005,n+d);o.connect(g).connect(m);o.start(n);o.stop(n+d+.05)},
 kraak(){if(!c)return;for(let i=0,t=0;i<26;i++){t+=.025+Math.random()*.06;G.toon(180+i*9+Math.random()*60,.05,.05,t,120,'sawtooth')}},
 donder(){if(!c)return;const n=c.currentTime+.6,s=G.ruis(true),f=c.createBiquadFilter(),g=c.createGain();f.type='lowpass';f.frequency.setValueAtTime(420,n);f.frequency.exponentialRampToValueAtTime(50,n+3.5);g.gain.setValueAtTime(.0001,n);g.gain.linearRampToValueAtTime(.7,n+.12);g.gain.exponentialRampToValueAtTime(.001,n+4);s.connect(f).connect(g).connect(m);s.start(n);s.stop(n+4.1)},
 stap(){if(!c)return;const s=G.ruis(false),f=c.createBiquadFilter(),g=c.createGain(),n=c.currentTime;f.type='lowpass';f.frequency.value=260;g.gain.setValueAtTime(.3,n);g.gain.exponentialRampToValueAtTime(.001,n+.12);s.connect(f).connect(g).connect(m);s.start(n);s.stop(n+.13)},
 zet(v){G.aan=v;if(m)m.gain.value=v?.6:0}};
