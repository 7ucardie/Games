/* Rules of the game. No DOM, no Three.js, no audio: everything outside goes through the hooks in `h`.
   Ported from the 2D game "Is It Dead Yet?". `classic:true` switches both requested changes off, so
   tests/parity.py can compare this file with the original. Search for "CHANGE" to find what is new. */
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), TAU=Math.PI*2;
const mix=(a,b,t)=>{const p=k=>[1,3,5].map(i=>parseInt(k.slice(i,i+2),16)),x=p(a),y=p(b);return '#'+x.map((v,i)=>Math.round(v+(y[i]-v)*t).toString(16).padStart(2,'0')).join('')};
export const CFG = {
  startGoud: 50, dagDuur: 75, dagen: 7,
  goed: 25, snel: 10, snelTijd: 11,
  levendBegraven: -50, lijkInHerberg: -30, doodGeprikt: -75,
  pookSchade: 35, pookSchadeBekleed: 20,
  levens: 3,           // CHANGE 1: three mistakes and out
  beet: -20            // eigen toevoeging: ondoden komen wel in de opdracht voor, niet in de spec
};
const STATES = { MENU:['PLAYING'], PLAYING:['DAY_SUMMARY','GAME_OVER'], DAY_SUMMARY:['PLAYING','GAME_OVER'], GAME_OVER:['PLAYING','MENU'] };

/* hart: slagen/min, adem: seconden per ademteug, houdt: seconden adem inhouden,
   kietel/pook: [reactie, vertraging in s] */
export const TYPES = {
  actually_dead:{ alive:false, dag:1, w:40 },
  heavy_drunkard:{ alive:true, dag:1, w:18, hp:100, hart:44, kracht:1, adem:2, mist:.5, kietel:['trek',1.5], pook:['kreun',.9] },
  tax_evader:{ alive:true, dag:1, w:18, hp:100, hart:132, kracht:.9, adem:1.3, mist:.4, houdt:4, kietel:['lach',.3], pook:['au',.05] },
  cataleptic:{ alive:true, dag:1, w:15, hp:70, hart:17, kracht:.45, adem:3, mist:.3 },
  sleepwalker:{ alive:true, dag:2, w:14, hp:100, hart:56, kracht:.9, adem:2.6, mist:.42, kietel:['mompel',.9], pook:['kreun',.2] },
  actor:{ alive:true, dag:2, w:14, hp:100, hart:104, kracht:.9, adem:1.4, mist:.4, houdt:6.5, kietel:['tril',.4], pook:['au',.05] },
  undead:{ alive:false, dag:3, w:15, kietel:['grom',.5], pook:['grom',.1] }
};
export const TOOLS = [
  { id:'feather', naam:'Goose feather', zone:'feet' },
  { id:'mirror',  naam:'Mirror',    zone:'head' },
  { id:'horn',    naam:'Ear horn', zone:'chest' },
  { id:'poker',   naam:'Iron poker', zone:'any' }
];
export const ZONES = { head:{x:0,y:-168,rx:66,ry:66}, chest:{x:0,y:-62,rx:62,ry:46}, feet:{x:0,y:184,rx:78,ry:42}, nose:{x:0,y:-160,rx:34,ry:30} };
export const UPGRADES = [
  { id:'veer', naam:'Peacock feather', prijs:60, uitleg:'Tickles twice as fast, and also works under the nose (handy with boots).' },
  { id:'spiegel', naam:'Venetian mirror', prijs:90, uitleg:'Fogs up faster. Anyone holding their breath gives up sooner.' },
  { id:'hoorn', naam:'Copper horn', prijs:120, uitleg:'Hears a heart straight through a breastplate.' },
  { id:'pook', naam:'Padded poker', prijs:80, uitleg:'Woollen tip. Each poke does 20 damage instead of 35.' },
  { id:'look', naam:'Garlic wreath', prijs:75, uitleg:'The undead keep their teeth to themselves twice as long.' }
];
export const DAGREGELS = [
  ['Hear a heart or see fog on the mirror? Then they are alive.','One test proves little. Some hold their breath.','The comatose ignore both feather and poker. Listen long enough.'],
  ['New: sleepwalkers. Don’t dawdle, they slide off the table.','New: actors. They hold their breath for ages, but a heart cannot act.'],
  ['New: the undead. They move, but have no heartbeat and no breath.','Undead counts as dead: graveyard. Be quick, they bite.'],
  ['The knights have arrived. A breastplate muffles the horn.','Bandages over the mouth? Then the mirror is no use.'],
  ['The beer is gone, the wine is open. Expect a crowd.','A rumbling belly is not a heartbeat.'],
  ['The theatre company performs a death scene today.','Watch the neck. Turning red means holding their breath.'],
  ['Last day of the feast. Everyone is on the floor.','The mayor counts the graves tomorrow.']
];
const VOOR=['Agnes','Walter','Matilda','Osbert','Edith','Godfrey','Gertrude','Ambrose','Barnaby','Hawise','Cuthbert','Millicent','Reynold','Maud','Humphrey','Beatrice'];
const ACHTER=['of the Bridge','Swillbucket','the Miller','with the Hump','Pancake','Backwards','the Cheesemaker','Lacktrousers','Gooseflesh','the Lazy','from the Ditch','Threefinger','the Wise','Mustardpot','of the Bog','Crooknose'];
const VERHAAL=['Found in an empty beer barrel.','Fell over during the conga.','Three days in the hay already.','Lost a bet with a donkey.','Said: “hold my tankard”.','The family insisted on great haste.','Found beside seven empty jugs.','Went still when the taxman called.','“Always been like that,” say the neighbours.','Fished out of the moat, hat and all.','Ate Aunt Bertha’s mushrooms.','Did not rise for the anthem.','Danced with a pig and lost.','The barber said: “minor procedure”.'];


/* CHANGE 2: every body also draws one of four loop types from a shuffled bag. */
export const RONDES={
  A:{ naam:'Plain examination', tip:'' },
  B:{ naam:'Bolt in the chest', tip:'Grab the bolt and pull it slowly, straight up.' },
  C:{ naam:'Draught and drips', tip:'Keep the candles lit and empty the bowl. Tap them.' },
  D:{ naam:'Seal on a chain', tip:'The seal hangs loose. Stamping now takes aim.' }
};
export const NIEUW={
  trekMax:.62,        // fastest safe pull, in bolt lengths per second
  trekZij:.55,        // sideways drift that makes you slip
  tocht:d=>Math.max(1.9,3.5-.15*d), kom:d=>Math.max(6,10-.4*d),   // seconds
  slinger:d=>Math.max(1.15,2-.1*d), marge:.3, misTijd:2
};
export const BOUT={x:12,y:-58}, KAARSEN=[{x:-150,y:-196},{x:150,y:-214},{x:152,y:-20}], KOM={x:-150,y:118};
/* past day 7 the original has no numbers, so the last ones keep rising */
const kansPech=d=>[.12,.22,.3,.5,.5,.55,.6][d-1]??Math.min(.8,.6+.04*(d-7));
const dagDuur=d=>d<=7?CFG.dagDuur:Math.max(45,CFG.dagDuur-3*(d-7));

export function createGame(h,{random:rnd=Math.random,classic=false}={}){
const R=(a,b)=>a+rnd()*(b-a), pick=a=>a[rnd()*a.length|0], goudTxt=n=>(n<0?'−':'')+Math.abs(n);
const G={ state:'MENU', day:1, goud:CFG.startGoud, score:0, fouten:0, up:{}, tijd:CFG.dagDuur, dagDuur:CFG.dagDuur, s:null, golfT:0, tool:'horn', pauze:false, d:null, tot:null, vorig:null, wachtrij:[], zak:[], ronde:'A', kaars:[1,1,1], kom:.15 };
const P={ x:112, y:-20, neer:false, toets:false, dx:0 };
const M={ mist:0 };                       // condensation on the mirror
const golf=new Float32Array(150);         // heartbeat waveform
function setState(n){
  if(!STATES[G.state].includes(n)) throw new Error('Invalid transition '+G.state+' -> '+n);
  G.state=n; h.state(n);
}
function kiesTool(id){ G.tool=id; h.tool(id); if(G.s) logTekst(TIPS[id]) }
function notities(){
  const gids=[['Dead','no heart, no breath, no laugh.'],['Drunk','slow heart, lots of fog, reacts late.'],['Tax evader','fast heart, holds their breath, very ticklish.'],['Comatose','weak heart and a little fog. Nothing else.']];
  if(G.day>1) gids.push(['Sleepwalker','calm heart, mumbles, slides away.'],['Actor','fast heart, peeks, holds their breath for long.']);
  if(G.day>2) gids.push(['Undead','greenish, growls, no heart. Bites.']);
  
  const tarief=[`Correct verdict +${CFG.goed}, and +${CFG.snel} within ${CFG.snelTijd} seconds, if examined`,`Buried alive ${goudTxt(CFG.levendBegraven)}`,`Corpse in the tavern ${goudTxt(CFG.lijkInHerberg)}`,`Poked to death ${goudTxt(CFG.doodGeprikt)} (${pookSchade()} damage per poke)`,...(G.day>2?[`Bitten ${goudTxt(CFG.beet)}`]:[])];
  return { regels:DAGREGELS[Math.min(G.day,7)-1], gids, tarief };
}
function nieuwSpel(){ Object.assign(G,{day:1,goud:CFG.startGoud,score:0,fouten:0,up:{},tot:{juist:0,begraven:0,herberg:0,moord:0,beten:0}}); h.wis(); startDag(); }
function startDag(){
  setState('PLAYING');
  G.tijd=G.dagDuur=dagDuur(G.day); G.nr=0; G.vorig=null; G.wachtrij=[]; G.zak=[];
  G.d={juist:0,snel:0,begraven:0,herberg:0,moord:0,beten:0,start:G.goud};
  // elk nieuw type komt op zijn eerste dag gegarandeerd vroeg langs
  if(G.day===1) G.wachtrij=['heavy_drunkard','actually_dead'];
  if(G.day===2) G.wachtrij=['actually_dead','sleepwalker','actor'];
  if(G.day===3) G.wachtrij=['heavy_drunkard','undead'];
  h.dag(); kiesTool(G.tool); nieuwLichaam(); h.hud(); h.snd('bel');
}
function eindDag(){
  G.s=null; P.neer=false; for(const k in G.tot) G.tot[k]+=G.d[k];
  if(!classic&&G.fouten>=CFG.levens){ h.wis(); setState('GAME_OVER'); return }          // CHANGE 1
  setState('DAY_SUMMARY'); h.snd('bel'); if(classic&&(G.goud<0||G.day>=CFG.dagen)) h.wis(); else bewaar();
}
function bewaar(){ h.bewaar({day:G.day+1,goud:G.goud,score:G.score,fouten:G.fouten,up:G.up,tot:G.tot}) }
function hervat(v){ Object.assign(G,{day:v.day,goud:v.goud,score:v.score,fouten:v.fouten,up:v.up,tot:v.tot}); startDag() }
function volgendeDag(){ if(classic&&(G.goud<0||G.day>=CFG.dagen)){ setState('GAME_OVER'); return } G.day++; startDag(); }
function koop(id){ const u=UPGRADES.find(x=>x.id===id); if(!u||G.up[id]||G.goud<u.prijs) return false; G.goud-=u.prijs; G.up[id]=true; h.snd('coin'); bewaar(); h.hud(); return true }

/* ---------- procedurele patiënten ---------- */
function kiesType(){
  if(G.wachtrij.length) return G.wachtrij.shift();
  // eerst dood of levend (50/50), dan pas het type: anders is blind één stempel zetten winstgevend
  const o=Object.entries(TYPES).filter(([k,t])=>t.dag<=G.day&&!(k===G.vorig&&k!=='actually_dead'));
  const leeft=rnd()<.5, k2=o.filter(([,t])=>t.alive===leeft); let r=rnd()*k2.reduce((a,[,t])=>a+t.w,0); for(const[k,t]of k2) if((r-=t.w)<0) return k; return 'actually_dead';
}
function maakLichaam(type,kaal){
  const T=TYPES[type], kans=kaal?0:kansPech(G.day);
  const s={ type, T, isAlive:T.alive, hp:T.hp||Infinity, fase:'in', t:0, idle:0, drift:0, kant:pick([-1,1]), ev:[], prikken:[], obs:[], reactie:null, hartT:R(0,2), slagSinds:9, ademT:R(0,1), kietel:0, gekieteld:0, kietelVrij:0, spiegelT:0, hoornT:0, slagen:0, buikNu:0, houdtNog:0, buikT:R(3,8), geduld:Math.max(8,15-G.day)*(G.up.look?2:1), tell:R(4,7), ogen:0,
    naam:pick(VOOR)+' '+pick(ACHTER), verhaal:pick(VERHAAL), pech:{},
    look:{ huid:mix(pick(['#f0c9a4','#e2b088','#c68e62','#9a6640','#6e462c']),'#a9a690',R(.12,.3)), haar:pick(['#2c1b10','#5b3216','#8f5420','#c19040','#9a9384','#7d2c14']), kapsel:pick(['kort','lang','kaal','pony']), baard:rnd()<.38, hoed:pick(['geen','kap','muts','nar','geen']), kleed:pick(['tuniek','jurk','pij','nar','tuniek']), kleur:pick(['#7a2a22','#4f6130','#36506a','#8a6426','#5a3a5e','#75623f']), kleur2:pick(['#d9bf86','#3a2415','#a5803c','#c9b9a0']), broek:pick(['#3c2c20','#59492f','#3f4636']), neus:R(.8,1.5), wenk:R(-.35,.35), mond:pick(['recht','scheef','open','tong']), dik:R(.92,1.12), wrat:rnd()<.25, plek:[R(-28,28),R(-14,18)] } };
  // hinderlijke kleding; nooit borstplaat én zwachtels, zodat elk geval oplosbaar blijft
  if(rnd()<kans){ s.pech[rnd()<.5?'plaat':'zwachtel']=true } if(rnd()<kans) s.pech.laars=true;
  if(type==='undead') s.look.huid=mix(s.look.huid,'#7c9a58',.55);
  return s;
}
function nieuwLichaam(){
  const type=kiesType(); G.vorig=type; G.s=maakLichaam(type,++G.nr===1&&G.day===1); M.mist=0; golf.fill(0);
  beginRonde(); h.lichaam(G.s); h.obs(G.s.obs); logTekst(G.ronde==='A'?TIPS[G.tool]:RONDES[G.ronde].tip);
}
const TIPS={feather:'Stroke the feather over the feet.',mirror:'Hold the mirror to the face.',horn:'Hold the horn on the chest and listen.',poker:'Tap to poke. Don’t overdo it.'};
function straks(sec,fn){ const s=G.s; s.ev.push({t:s.t+sec,fn}) }

/* ---------- waarnemingen ---------- */
function logTekst(t){ if(G.log!==t) h.log(G.log=t) }
function noteer(t){ const s=G.s; logTekst(t); if(s&&!s.obs.includes(t)){ s.obs.push(t); h.obs(s.obs) } }
function roep(t,x=0,y=-235,kl='#fff1d2'){ h.roep(t,x+lx(),y,kl) }
const lx=()=>G.s?G.s.drift*G.s.kant:0;

/* =====================================================================
   5. GEREEDSCHAP EN REACTIES
   ===================================================================== */
function reageer(soort){
  const s=G.s; if(!s||s.fase!=='tafel') return;
  if(!s.isAlive&&s.type!=='undead') return;
  const p=s.look.dik>1?.85:1.15, A={
    lach:()=>{h.snd('lach',p); roep('Heeheehee!'); noteer('Laughs when tickled!')},
    trek:()=>{h.snd('hik'); roep('…hic'); noteer('Toes twitch. Slowly, but they do.')},
    mompel:()=>{h.snd('poke_groan',.7); roep('Five more minutes…'); noteer('Mumbles in their sleep.')},
    tril:()=>{noteer('Did that mask just twitch?')},
    nies:()=>{h.snd('nies'); roep('ACHOO!'); noteer('Sneezes! The dead don’t sneeze.')},
    kreun:()=>{h.snd('poke_groan',p); roep('Ooooh…'); noteer('Groans at the poke.')},
    au:()=>{h.snd('poke_groan',p*1.6); roep('OW!'); noteer('Clearly shouted “ow”.')},
    grom:()=>{h.snd('grom'); roep('Grrrr…',0,-235,'#b7d67a'); noteer('Growls. Does not sound healthy.')},
    hap:()=>{h.snd('hap'); roep('HAAAH!'); noteer('Gasps for air. Was holding their breath!')},
    hik:()=>{h.snd('hik'); roep('hik')}
  };
  s.reactie={soort,t:0,duur:{lach:1,grom:1.1,mompel:1,kreun:.8,nies:.8,hap:.7}[soort]||.5}; A[soort]();
}
function zoneVan(tool){ return TOOLS.find(t=>t.id===tool).zone }
const inZ=(z,x,y)=>((x-z.x)/z.rx)**2+((y-z.y)/z.ry)**2<=1;
function opLichaam(x,y){ return inZ(ZONES.head,x,y)||(Math.abs(x)<92&&y>-110&&y<150)||inZ(ZONES.feet,x,y) }
/* geeft {zone, pech} terug als het gereedschap boven een geldige plek hangt */
function raak(){
  const s=G.s; if(!s||s.fase!=='tafel'||G.donker||G.slinger||G.trekt) return null; const x=P.x-lx(),y=P.y,z=zoneVan(G.tool);
  if(z==='any') return opLichaam(x,y)?{zone:'any'}:null;
  if(G.tool==='feather'&&G.up.veer&&inZ(ZONES.nose,x,y)) return {zone:'nose',pech:s.pech.zwachtel};
  if(!inZ(ZONES[z],x,y)) return null;
  return {zone:z,pech:{feet:s.pech.laars,head:s.pech.zwachtel,chest:!!G.bout||s.pech.plaat&&!G.up.hoorn}[z]};
}
const pookSchade=()=>G.up.pook?CFG.pookSchadeBekleed:CFG.pookSchade;
function prik(){
  const s=G.s; if(!s||s.fase!=='tafel'||s.prikT>s.t||!raak()) return;
  s.prikT=s.t+.45; s.prikAnim=s.t; s.prikken.push([P.x-lx(),P.y]); h.stof(P.x,P.y,'#cbb58a',6); h.snd('plof');
  wond();
}
function wond(){
  const s=G.s;
  if(!s.isAlive){ if(s.type==='undead'){ s.geduld-=4; straks(.1,()=>reageer('grom')) } else noteer('Poked: not a peep.'); return }
  s.hp-=pookSchade();
  if(s.hp<=0){
    s.isAlive=false; s.vermoord=true; s.ev=[]; s.reactie=null; G.d.moord++; betaal(CFG.doodGeprikt);
    h.geest(lx(),-90); h.snd('geest'); h.schud(8); noteer('Oops. Definitely dead now.'); fout(); return;
  }
  if(s.T.pook) straks(s.T.pook[1],()=>reageer(s.T.pook[0])); else straks(.8,()=>noteer('Poked: not a peep.'));
  if(s.hp<=pookSchade()) straks(1.3,()=>logTekst('One more poke and you make a corpse.'));
}
function gebruik(dt){
  const s=G.s, r=G.raak=raak(), aan=G.actief=!!(r&&(P.neer||P.toets)), op=t=>aan&&G.tool===t;
  kietel(s,r,dt,op('feather')); spiegel(s,r,dt,op('mirror')); luister(s,r,dt,op('horn')); P.dx=0;
}
function kietel(s,r,dt,op){
  if(!op){ s.kietel=Math.max(0,s.kietel-dt*.4); return }
  if(r.pech){ logTekst(r.zone==='nose'?'The nose is bandaged.':G.up.veer?'Boots. Try the nose.':'Boots. The feather does nothing here.'); return }
  if(s.t<s.kietelVrij) return;
  s.kietel+=(dt*.35+Math.min(P.dx,60)*.006+(P.toets?dt*.8:0))*(G.up.veer?2:1); if(P.dx>4&&rnd()<.3) h.snd('strijk');
  if(s.kietel<1) return;
  s.kietel=0; s.kietelVrij=s.t+2; s.gekieteld++; logTekst('Tickled. Wait a moment…');
  let k=s.vermoord?null:s.T.kietel;
  if(k&&r.zone==='nose'&&s.isAlive) k=['nies',k[1]+.3];
  else if(k&&s.type==='actor'&&s.gekieteld>1) k=['lach',.5];
  if(k) straks(k[1],()=>reageer(k[0])); else straks(1.7,()=>noteer('Tickled: no reaction.'));
}
function spiegel(s,r,dt,op){
  M.mist=Math.max(0,M.mist-dt*.13);
  if(!op){ s.spiegelT=0; s.houdtNog=Math.max(0,s.houdtNog-dt*2); if(!s.houdtNog&&s.t-s.gehaptT>6) s.gehapt=false; return }
  if(r.pech){ logTekst('Bandages over the mouth. The mirror sees nothing.'); return }
  const snel=G.up.spiegel?1.8:1; s.spiegelT+=dt;
  if(s.isAlive&&s.T.houdt&&!s.gehapt){ // houdt zijn adem in tot het niet meer gaat
    s.houdtNog+=dt*snel; if(s.houdtNog>s.T.houdt){ s.gehapt=true; s.gehaptT=s.t; M.mist=1; reageer('hap') }
  } else if(s.isAlive){
    s.ademT+=dt; M.mist=Math.min(1,M.mist+Math.max(0,Math.sin(s.ademT/s.T.adem*TAU))*s.T.mist*snel*dt*1.9);
    if(M.mist>.4&&!s.gehapt) noteer('Fog on the mirror: breathing.');
  }
  if(M.mist<.1&&s.spiegelT>2.8) noteer(s.spiegelT>7.5?'Still no fog after seven seconds.':'No fog after three seconds.');
}
function luister(s,r,dt,op){
  const hart=s.T.hart, hoort=op&&!r.pech; let v=0;
  if(s.isAlive){ // het hart klopt ook door als niemand luistert
    s.slagSinds+=dt; s.hartT+=dt;
    if(s.hartT>=60/hart){
      s.hartT%=60/hart; s.slagSinds=0;
      if(hoort){ h.snd('heartbeat',s.T.kracht); if(++s.slagen>(hart<30?0:1)) noteer(hart<30?'Weak heartbeat, very slow.':hart<70?'Calm, slow heartbeat.':'Fast, nervous heartbeat!') }
    }
  }
  s.buikNu=Math.max(0,s.buikNu-dt);
  if(!op){ s.hoornT=s.slagen=0; s.klonk=false }
  else if(r.pech){ if(!s.klonk) h.snd('klonk'); s.klonk=true; logTekst(G.bout?'There is a bolt in the chest. Pull it out first.':'Clonk. The breastplate muffles everything.') }
  else {
    s.hoornT+=dt; const puls=(t,w)=>Math.exp(-(((s.slagSinds-t)/w)**2));
    if(s.isAlive) v=s.T.kracht*(puls(.05,.022)-.45*puls(.1,.025)+.55*puls(.22,.03)); else if(s.hoornT>4.5) noteer('Listened for five seconds: no heartbeat.');
    if((s.buikT-=dt)<0){ s.buikT=R(5,9); s.buikNu=.6; h.snd('buik'); roep('brrrumble',0,20,'#d8bd85') }
    v+=Math.sin(s.t*60)*.22*s.buikNu+R(-.02,.02);
  }
  for(G.golfT+=dt;G.golfT>1/60;G.golfT-=1/60){ golf.copyWithin(0,1); golf[golf.length-1]=v }
}

function betaal(n){ G.goud+=n; G.score+=n; roep((n>0?'+':'−')+Math.abs(n),70,-40,n>0?'#ffd75e':'#ff8a75'); h.hud(); if(n<0) h.snd('verlies') }
function oordeel(levend){
  const s=G.s; if(G.state!=='PLAYING'||G.pauze||!s||s.fase!=='tafel') return;
  if(G.bout){ logTekst('Get that bolt out first. Nobody signs for this.'); return }
  if(G.ronde==='D'&&!G.raakZegel){ if(G.slinger){ if(G.slinger.levend===levend){ laatVallen(); return } G.slinger.levend=levend } else { G.slinger={t:0,levend}; h.snd('ketting'); logTekst('The seal is swinging. Tap when it hangs over the deed.') } return }
  G.slinger=null; s.fase='stempel'; s.oordeel=levend; s.t0=s.t; s.ev=[]; P.neer=P.toets=false; s.reactie=null;
  straks(.16,()=>{ h.snd('stamp'); h.schud(9); s.gestempeld=true });
  straks(.42,()=>{
    if(s.vermoord&&!levend){ s.goed=null; logTekst('The graveyard does not pay for your own handiwork.'); return }
    s.goed=levend===s.isAlive;
    if(s.goed){
      G.d.juist++; let n=CFG.goed; if(s.obs.length&&s.idle<=CFG.snelTijd){ n+=CFG.snel; G.d.snel++ } betaal(n); h.snd('coin'); h.munten();
      logTekst(levend?pick(['Correct. The tavern already has the bill ready.','Correct. Straight back to ordering ale.','Correct. Another headache tomorrow.']):s.type==='undead'?'Correct. Buried extra deep, just to be sure.':pick(['Correct. Rest in peace, and without a hangover.','Correct. The gravedigger nods, satisfied.','Correct. This one was truly finished.']));
    } else if(levend){ fout(); G.d.herberg++; betaal(CFG.lijkInHerberg); logTekst(s.type==='undead'?'Wrong. The undead is now biting the innkeeper.':'Wrong. There is a corpse at the bar. It tips badly.') }
    else { fout(); G.d.begraven++; betaal(CFG.levendBegraven); h.snd('poke_groan',1.3); logTekst('Wrong. Someone is knocking on the inside of the coffin.') }
  });
  straks(1.7,()=>{ s.fase='weg'; s.t0=s.t });
}
function speel(dt){
  const s=G.s, oud=Math.ceil(G.tijd); G.tijd=Math.max(0,G.tijd-dt); if(G.tijd<10&&Math.ceil(G.tijd)<oud) h.snd('tik');
  s.t+=dt; if(s.reactie&&(s.reactie.t+=dt)>s.reactie.duur) s.reactie=null;
  for(let i=0;i<s.ev.length;i++) if(s.ev[i].t<=s.t){ const e=s.ev.splice(i--,1)[0]; e.fn(); if(G.s!==s) return }
  if(s.fase==='in'&&s.t>.55){ s.fase='tafel'; h.snd('plof'); h.stof(0,170,'#a88a5e',8) }
  if(s.fase==='tafel'){
    ronde(dt); if(G.s!==s) return;
    if(!G.bout) s.idle+=dt; gebruik(dt); tells(dt); if(G.s!==s) return;
    if(G.tijd<=0||(!classic&&G.fouten>=CFG.levens)){ eindDag(); return }
  } else { G.raak=null; G.actief=false }
  if(s.fase==='weg'&&s.t-s.t0>.5){ if(G.tijd<=0||(!classic&&G.fouten>=CFG.levens)) eindDag(); else nieuwLichaam() }
}
/* gedrag dat het lichaam uit zichzelf vertoont */
function tells(dt){
  const s=G.s; s.ogen=Math.max(0,s.ogen-dt);
  if(s.type==='undead'){
    s.geduld-=dt; if(s.geduld<4) s.ogen=.2;
    if(s.geduld<2.5&&!s.gewaarschuwd){ s.gewaarschuwd=true; reageer('grom'); logTekst('It is looking at you. Hurry!') }
    if(s.geduld<=0){ s.geduld=9*(G.up.look?2:1); s.gewaarschuwd=false; s.reactie={soort:'beet',t:0,duur:.6}; G.d.beten++; h.snd('beet'); h.schud(14); betaal(CFG.beet); noteer('It bit you! This is no party guest.') }
    return;
  }
  if(!s.isAlive) return;
  if(s.type==='sleepwalker'&&s.idle>7){ s.drift+=dt*15; if(!s.schuift){ s.schuift=true; noteer('Hey, this one is sliding off the table!') }
    if(s.drift>185){ s.fase='weg'; s.t0=s.t; s.oordeel=s.kant>0; logTekst('The sleepwalker has left. No verdict, no money.') } }
  if((s.tell-=dt)<0){ s.tell=R(5,9); if(s.type==='heavy_drunkard') reageer('hik'); if(s.type==='actor'&&!G.actief) s.ogen=.9; if(s.type==='tax_evader') s.zweet=s.t }
}


/* ---------- CHANGE 2: the four loop types ---------- */
function beginRonde(){
  G.bout=G.slinger=G.trekt=null; G.raakZegel=G.donker=false; G.kaars=[1,1,1]; G.kom=.15; G.tochtT=2.2; G.dripT=0;
  if(classic){ G.ronde='A'; return }
  if(!G.zak.length){ G.zak=['A','B','C','D']; for(let i=3;i>0;i--){ const j=rnd()*(i+1)|0; [G.zak[i],G.zak[j]]=[G.zak[j],G.zak[i]] } if(G.day===1&&G.nr===1) G.zak.sort((a,b)=>(b==='A')-(a==='A')) }
  G.ronde=G.zak.shift(); if(G.ronde==='B'){ G.bout={p:0,zij:0,v:0}; G.s.pech.plaat=false }
}
function ronde(dt){
  const s=G.s;
  if(G.trekt==='toets') trek(NIEUW.trekMax*.6*dt,0,dt);
  if(G.bout&&!G.trekt){ G.bout.p=Math.max(0,G.bout.p-dt*.25); G.bout.zij*=.9 }
  if(G.slinger) G.slinger.t+=dt;
  if(G.ronde!=='C') return;
  if((G.tochtT-=dt)<0){ G.tochtT=NIEUW.tocht(G.day)*R(.75,1.2); const aan=G.kaars.flatMap((k,i)=>k?[i]:[]); if(aan.length) doof(pick(aan)) }
  G.kom+=dt/NIEUW.kom(G.day); if((G.dripT-=dt)<0){ G.dripT=.7; h.drup() }
  if(G.kom>=1){ G.kom=0; h.plens(); h.snd('plens'); G.kaars.forEach((k,i)=>k&&doof(i)); logTekst('The bowl overflows. All candles out!') }
  G.donker=G.kaars.every(k=>!k); if(G.donker&&(P.neer||P.toets)) logTekst('Too dark. Tap a candle.');
}
function doof(i){ G.kaars[i]=0; h.kaars(i,0); h.snd('doof') }
function ontsteek(i){ if(G.kaars[i]!==0||G.s?.fase!=='tafel') return false; G.kaars[i]=1; G.donker=false; h.kaars(i,1); h.snd('ontsteek'); return true }
function leegKom(){ if(G.ronde!=='C'||G.kom<.2||G.s?.fase!=='tafel') return false; G.kom=0; h.plens(true); h.snd('plens'); return true }
/* dp = pull this frame in bolt lengths, dz = sideways movement */
function trek(dp,dz,dt){
  const b=G.bout, s=G.s; if(!b||s.fase!=='tafel') return;
  b.v+=(Math.max(0,dp)/dt-b.v)*Math.min(1,dt*9); b.p=Math.max(0,b.p+dp); b.zij+=dz; if(rnd()<dt*7&&dp>0) h.snd('schraap');
  if(b.v>NIEUW.trekMax||Math.abs(b.zij)>NIEUW.trekZij){
    const snel=b.v>NIEUW.trekMax; b.p*=.4; b.v=b.zij=0; G.trekt=null; h.schud(5); h.snd('slip'); h.stof(BOUT.x+lx(),BOUT.y,'#cbb58a',5); logTekst(snel?'Too fast. The bolt snaps back.':'Pulled crooked. It snaps back.'); wond(); return;
  }
  if(b.p>=1){ G.bout=null; G.trekt=null; h.bout(); h.snd('los'); logTekst('It’s out. Now examine as usual.') }
}
function laatVallen(){
  const z=G.slinger, s=G.s; if(!z||s.fase!=='tafel') return; const x=zegelX();
  if(Math.abs(x)<=NIEUW.marge){ G.raakZegel=true; G.zegelX=x; oordeel(z.levend) }
  else { h.mis(x); h.snd('stamp'); h.schud(4); G.tijd=Math.max(0,G.tijd-NIEUW.misTijd); roep('−'+NIEUW.misTijd+' s',70,-40,'#ff8a75'); logTekst('Missed. Ink on the table, time lost. Try again.'); z.t+=.35 }
}
const zegelX=()=>G.slinger?Math.sin(G.slinger.t*TAU/NIEUW.slinger(G.day)+1.4):0;
/* CHANGE 1 */
function fout(){ G.fouten++; h.fout(G.fouten) }

  return { G,P,M,golf,lx,raak,zoneVan,prik,oordeel,speel,nieuwSpel,startDag,volgendeDag,hervat,koop,kiesTool,setState,maakLichaam,nieuwLichaam,kiesType,ontsteek,leegKom,trek,laatVallen,zegelX,pookSchade,notities };
}
