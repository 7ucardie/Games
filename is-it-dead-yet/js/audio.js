/* Audio. Snd is unchanged code from the 2D game "Is It Dead Yet?"; everything is synthesised with Web Audio.
   The sounds for the new mechanics are added at the bottom and only use Snd.toon and Snd.blaas. */
const R=(a,b)=>a+Math.random()*(b-a), pick=a=>a[Math.random()*a.length|0], clamp=(v,a,b)=>Math.max(a,Math.min(b,v));

export const Snd={
  ctx:null, aan:true, stap:0, volgende:0, noot:4,
  init(){
    if(!this.ctx){
      const AC=window.AudioContext||window.webkitAudioContext; if(!AC) return;
      const c=this.ctx=new AC();
      this.uit=c.createGain(); this.uit.gain.value=this.aan?.9:0;
      const comp=c.createDynamicsCompressor(); this.uit.connect(comp); comp.connect(c.destination);
      this.muziek=c.createGain(); this.muziek.gain.value=.16;
      const lp=c.createBiquadFilter(); lp.type='lowpass'; lp.frequency.value=750; this.muziek.connect(lp); lp.connect(this.uit);
      const n=this.ruis=c.createBuffer(1,c.sampleRate,c.sampleRate), d=n.getChannelData(0);
      for(let i=0;i<d.length;i++) d[i]=Math.random()*2-1;
    }
    if(this.ctx.state!=='running') this.ctx.resume().catch(()=>{});
  },
  schakel(){this.aan=!this.aan; if(this.ctx) this.uit.gain.setTargetAtTime(this.aan?.9:0,this.ctx.currentTime,.02)},
  toon({type='sine',van,naar=van,duur,vol=.3,na=0,vib=0,vibHz=7,lp=0,aanzet=.008,bus}){
    if(!this.ctx) return; const c=this.ctx,t=c.currentTime+na,o=c.createOscillator(),g=c.createGain();
    o.type=type; o.frequency.setValueAtTime(van,t); o.frequency.exponentialRampToValueAtTime(Math.max(20,naar),t+duur);
    if(vib){const l=c.createOscillator(),lg=c.createGain(); l.frequency.value=vibHz; lg.gain.value=vib; l.connect(lg); lg.connect(o.frequency); l.start(t); l.stop(t+duur+.05)}
    g.gain.setValueAtTime(.0001,t); g.gain.exponentialRampToValueAtTime(vol,t+aanzet); g.gain.exponentialRampToValueAtTime(.0001,t+duur);
    let uit=o; if(lp){const f=c.createBiquadFilter(); f.type='lowpass'; f.frequency.value=lp; o.connect(f); uit=f}
    uit.connect(g); g.connect(bus||this.uit); o.start(t); o.stop(t+duur+.05);
  },
  blaas({duur,vol=.3,freq=1000,type='lowpass',na=0,q=.7}){
    if(!this.ctx) return; const c=this.ctx,t=c.currentTime+na,s=c.createBufferSource(),f=c.createBiquadFilter(),g=c.createGain();
    s.buffer=this.ruis; s.loop=true; f.type=type; f.frequency.value=freq; f.Q.value=q;
    g.gain.setValueAtTime(vol,t); g.gain.exponentialRampToValueAtTime(.0001,t+duur);
    s.connect(f); f.connect(g); g.connect(this.uit); s.start(t,Math.random()*.5); s.stop(t+duur+.02);
  },
  heartbeat(k){ // sinuspuls 60 -> 40 Hz door laagdoorlaat, met een zachte boventoon voor telefoonspeakers
    this.toon({van:60,naar:40,duur:.17,vol:.95*k,lp:180}); this.toon({type:'triangle',van:120,naar:75,duur:.09,vol:.4*k,lp:420});
    this.toon({van:56,naar:40,duur:.14,vol:.65*k,na:.17,lp:180}); this.toon({type:'triangle',van:105,naar:70,duur:.08,vol:.26*k,na:.17,lp:420});
  },
  stamp(){this.blaas({duur:.09,vol:.7,freq:2600}); this.toon({van:100,naar:42,duur:.24,vol:.95}); this.toon({type:'triangle',van:190,naar:80,duur:.08,vol:.4})},
  poke_groan(p=1){this.toon({type:'sawtooth',van:190*p,naar:68*p,duur:.6,vol:.24,vib:13,lp:900,aanzet:.03})},
  coin(){for(const ty of['sine','triangle']){this.toon({type:ty,van:987.77,duur:.09,vol:.13}); this.toon({type:ty,van:1318.51,duur:.38,vol:.14,na:.08})}},
  verlies(){this.toon({type:'triangle',van:220,naar:196,duur:.22,vol:.3}); this.toon({type:'triangle',van:174,naar:110,duur:.55,vol:.3,na:.2})},
  lach(p=1){for(let i=0;i<6;i++) this.toon({type:'sawtooth',van:(430-i*16)*p,naar:330*p,duur:.085,vol:.15,na:i*.12,lp:1500})},
  nies(){this.blaas({duur:.3,vol:.12,freq:1500,type:'bandpass'}); this.blaas({duur:.26,vol:.55,freq:2400,type:'bandpass',na:.32}); this.toon({type:'sawtooth',van:480,naar:160,duur:.2,vol:.2,na:.32,lp:1800})},
  grom(){this.toon({type:'sawtooth',van:74,naar:52,duur:.95,vol:.36,vib:9,vibHz:23,lp:520,aanzet:.08})},
  beet(){this.blaas({duur:.06,vol:.8,freq:1800}); this.blaas({duur:.09,vol:.7,freq:900,na:.09}); this.poke_groan(1.7)},
  hap(){this.blaas({duur:.5,vol:.28,freq:1300,type:'bandpass'})},
  hik(){this.toon({van:300,naar:640,duur:.08,vol:.22})},
  plof(){this.toon({van:115,naar:60,duur:.12,vol:.6}); this.blaas({duur:.05,vol:.2,freq:500})},
  klonk(){this.toon({type:'triangle',van:640,duur:.35,vol:.16}); this.toon({van:1010,duur:.25,vol:.08})},
  buik(){for(let i=0;i<5;i++) this.toon({van:R(70,130),naar:R(55,95),duur:.16,vol:.4,na:i*.1,vib:12,vibHz:16,lp:320})},
  strijk(){this.blaas({duur:.09,vol:.05,freq:4200,type:'highpass'})},
  geest(){this.toon({van:420,naar:940,duur:1.3,vol:.16,vib:22,vibHz:5,aanzet:.2})},
  tik(){this.toon({type:'square',van:900,duur:.03,vol:.05})},
  bel(){for(const f of[392,588,790]) this.toon({van:f,duur:1.6,vol:.15})},
  feest(gedempt){ // gedempte luit uit de herberg: een willekeurige wandeling in dorisch
    if(!this.ctx||this.ctx.state!=='running') return; const c=this.ctx;
    this.muziek.gain.setTargetAtTime(gedempt?.012:.16,c.currentTime,.12);
    if(this.volgende<c.currentTime) this.volgende=c.currentTime+.05;
    while(this.volgende<c.currentTime+.15){
      const D=[146.8,164.8,174.6,196,220,246.9,261.6,293.7,329.6], na=this.volgende-c.currentTime, k=this.stap%6;
      if(k===0) this.toon({type:'triangle',van:this.stap%24<12?73.4:65.4,duur:.6,vol:.9,na,bus:this.muziek});
      if(k!==1&&k!==4||Math.random()<.35){this.noot=clamp(this.noot+pick([-2,-1,-1,1,1,2]),0,8); this.toon({type:'triangle',van:D[this.noot]*2,duur:.32,vol:.55,na,bus:this.muziek})}
      this.stap++; this.volgende+=.19;
    }
  }
};

Object.assign(Snd,{
  doof(){this.blaas({duur:.35,vol:.16,freq:3200,type:'highpass'})},
  ontsteek(){this.blaas({duur:.22,vol:.22,freq:1800,type:'bandpass'}); this.toon({van:180,naar:260,duur:.18,vol:.08})},
  drup(vol=1){this.toon({van:R(900,1100),naar:1700,duur:.07,vol:.09*vol}); this.toon({van:420,naar:760,duur:.09,vol:.07*vol,na:.05})},
  plens(){this.blaas({duur:.6,vol:.4,freq:1100}); this.blaas({duur:.9,vol:.2,freq:2600,type:'bandpass',na:.08})},
  schraap(){this.blaas({duur:.12,vol:.09,freq:R(600,900),type:'bandpass',q:4})},
  slip(){this.toon({type:'triangle',van:300,naar:120,duur:.14,vol:.4}); this.blaas({duur:.1,vol:.4,freq:1500})},
  los(){this.toon({van:260,naar:90,duur:.16,vol:.5}); this.klonk()},
  ketting(){for(let i=0;i<4;i++) this.toon({type:'triangle',van:R(1300,2300),duur:.09,vol:.05,na:i*.05+R(0,.03)})},
  slof(){this.blaas({duur:.5,vol:.22,freq:420})}
});
