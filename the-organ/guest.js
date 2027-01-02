// Whoever lies asleep at the far end of the hall: how they breathe, turn over, sit up, stand there and come closer. And how they go back to bed again when you play well.
import {actor,CAST,CLIP} from '../shared/people.js';
import {settle,plant} from '../shared/gait.js';
import {unpack} from '../shared/unpack.js';
import {here,V} from './look.js';
const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x,sm=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)},ease=(v,to,k,dt)=>v+(to-v)*(1-Math.exp(-dt*k)),S=Math.sin,C=Math.cos,mix=(a,b,k)=>a+(b-a)*k;
/** x = swings back (+) or to the front (-), z = away from the body, fx = bends the elbow (-), fy = turns the forearm in front of the body, h = the hand */
const arm=(q,s,x,z,fx,fy=0,h=0,y=0)=>{const g=s==='L'?1:-1;q.set('arm'+s,x,g*y,g*z);q.set('fore'+s,fx,-g*fy,0);q.set('hand'+s,h,0,0)};
/** v = how fast they walk, k = size, float = no feet on the ground, stiff = sits up like a plank, stand = what they do when they stand there */
const WHO={
 maid:{v:1.25,k:1,move:'run',stand(q,t){/* hands on her hips, and one foot that taps */q.up=-.12+.03*S(t*1.9);q.set('hips',0,.10,.05);q.set('spine',.02,-.04,-.05);q.set('chest',.03+.015*S(t*1.9),-.05,-.03);q.set('head',.06,.10*S(t*.7),.10+.05*S(t*1.1));arm(q,'L',.42,.72,-1.30,1.75,.2);arm(q,'R',.42,.72,-1.30,1.75,.2);const k=Math.max(0,S(t*9))*.05;plant(q,[[-.02,.05,0,0,.10],[.12,.07,-k*5,k*.5,.35]])}},
 bride:{v:.95,k:1,move:'veil',float:1,beat:.55},ghost:{v:.9,k:1,move:'drift',float:1,beat:.42},
 mummy:{v:.72,k:.97,move:'linen',stiff:1,flat:1},were:{v:1.15,k:.94,move:'prowl',low:.10,stand(q,t){/* bent forward, and it smells you */const b=S(t*2.6);q.up=-1.25+.10*b;q.set('hips',.16,.05*S(t*.8),0);q.set('spine',.34+.03*b,0,0);q.set('chest',.30+.05*b,.10*S(t*.8),0);q.set('neck',-.34,0,0);q.set('head',-.36+.06*S(t*5.2)*Math.max(0,S(t*.9)),.22*S(t*.8+.5),.06*S(t*1.3));q.set('jaw',.22+.14*Math.max(0,b),0,0);arm(q,'L',-.42+.05*b,.30,-.55,.10,.3);arm(q,'R',-.36-.05*b,.30,-.62,.10,.3);plant(q,[[.14,.07,0,0,.20],[-.14,.07,.25,0,.30]])}},
 vesper:{v:1.05,k:.98,move:'lord',low:.02,stiff:1,stand(q,t){/* he takes his time */q.up=-.08+.03*S(t*1.3);q.set('spine',-.03,0,0);q.set('chest',-.05+.012*S(t*1.3),.05*S(t*.5),0);q.set('neck',.02,0,0);q.set('head',.10,.10*S(t*.5+.8),.04*S(t*.9));arm(q,'L',-.35,.20,-1.55,1.15,.1);arm(q,'R',-.22,.22,-1.45,1.2,.1);q.set('cape',.03+.02*S(t*1.1),0,0);q.set('back',.05,0,0);q.set('front',-.04,0,0);plant(q,[[.05,.04,0,0,.22],[-.05,.04,0,0,.22]])}}};
/** where they stand when they have just left their bed, and where they end: right behind you */
const OUT=-5.75,NEAR=-.95,BED0=.60;
/** how high the floor is: two steps in front of the bed */
const floor=z=>.16*sm(-6.22,-6.44,z)+.16*sm(-6.78,-7.00,z);
export async function guest(name,A){const D=await unpack(here(`../the-garden-nights/cast/${name}.bin`)),W=WHO[name],K=CAST[name],F=actor(D,name),q=F.pose,o=F.mesh,f=CLIP[W.move],B=A.X.bed,hp=q.piv[0],face=q.piv[q.id.head][1]+(name==='were'?-.10:.05),alpha=-(Math.PI/2-B.tilt);A.inHall(F.mat);o.castShadow=o.receiveShadow=false;o.frustumCulled=false;o.renderOrder=K.spirit?3:0;const P=V(0,0,0);
 let where='bed',sit=0,z=OUT,dir=0,v=0,ph=0,t=Math.random()*9,blink=0,swap=null,turn=0,stir=0,lean=0,near=0,was=-1,roll=0,side=1;
 const walk=u=>{const s=Math.max(.35,u);if(Math.abs(s-was)>.02&&!W.float){was=s;settle(q,f,s,W.low||0)}},
 /** on their back in the bed. k = how far they sit up (0 to 1), a = how restless */
 lie=(k,a)=>{const b=S(t*1.25),h=hp[1],pz=hp[2],u=alpha,up=sm(0,.35,k)*(1-sm(.55,1,k)),s1=W.stiff?sm(0,1,k):sm(.10,1,k),s2=W.stiff?.0:sm(.05,.85,k),tw=S(t*2.7)*S(t*.83)*a;q.up=10*(h*C(u)-pz*S(u)-h);q.fwd=10*(h*S(u)+pz*C(u)-pz);q.side=.25*roll*(1-k);
  q.set('hips',u,0,.10*roll*(1-k));const all=1.16;q.set('spine',(W.stiff?all:.58)*s1+.02*b*(1-k),.10*tw,.05*tw);q.set('chest',(W.stiff?0:.56)*s2+.030*b*(1-.5*k),.08*tw,0);q.set('neck',.12+.34*up-.06*k,.10*tw,0);q.set('head',.10+.24*up+.02*b+(k>.9?.05*S(t*.8):0),(.38*S(t*.62)*a+.50*roll)*(1-k)+.30*k*S(t*.55)*(.3+.7*a),.10*tw+.06*(1-k));if('jaw'in q.id)q.set('jaw',(.10+.10*Math.max(0,b))*(1-k)+.10*k,0,0);
  /* hands folded on the chest. Sitting up, they rest on the knees; the stiff ones keep them where they are */for(const[c,g]of[['L',1],['R',-1]]){const r=a*.34*Math.max(0,S(t*1.7+g*1.3))*(1-k),e=W.stiff?0:sm(.25,.85,k);if(W.flat){/* linen does not fold: arms along the body, and straight ahead when he sits */const u=sm(.45,1,k);arm(q,c,mix(-.04-r,-1.36+.05*S(t*1.1+g),u),mix(.10+.4*r,.12,u),mix(-.14,-.16,u),0,mix(.1,.3,u));continue}arm(q,c,mix(-.10-.5*r-.06*(g>0),-.62,e),mix(.20+r,.20,e),mix(-1.92+.5*r,-.42,e),mix(1.05-.5*r,.10,e),mix(.10,.25,e))}
  for(const[c,g]of[['L',1],['R',-1]]){const m=a*.10*Math.max(0,S(t*1.1+g));q.set('leg'+c,-.02-m-.05*k,0,g*.035);q.set('shin'+c,.05+m*1.8+.04*k,0,0);q.set('foot'+c,.34,0,g*.10)}
  for(const c of['cape','back','front','tailL','tailR'])if(c in q.id)q.set(c,c==='front'?-.02:.04,0,0)};
 const stand=()=>{if(W.stand)return W.stand(q,t);if(W.float)return f(q,t*W.beat%1);walk(.35);f(q,.13+.012*S(t*1.4),.35);q.side=q.fwd=0;q.up=-.30+.06*S(t*1.7);plant(q,[[.07,.05,0,0,.12],[-.06,.05,.05,0,.18]])};
 const tell=(k,o)=>me.on?.(k,o),me={o,name,/** on(what, how): what you can hear of them: snore, creak, gust, step */on:null,get where(){return where},get z(){return z},get sit(){return sit},get v(){return v},pose:q,
  sleep(){A.cover.scale.y=1;where='bed';sit=0;z=OUT;dir=0;v=0;blink=0;swap=null;near=0;turn=0;roll=0},
  /** puts somebody there at once, for the tests */at(w,o={}){where=w;({sit=sit,z=z,dir=dir,v=v,t=t}=o)},
  /** a gust of wind: all the lights in the hall go down for a moment, and when they are back something has changed */
  gust(f){if(blink>0)return;blink=.001;swap=f;tell('gust')},
  frame(dt,{wake,end=0}){const t0=t,ph0=ph%1,sit0=sit;t+=dt;stir=ease(stir,where==='bed'?sm(.16,.42,wake)*(1-sm(.5,.6,wake)*.6):0,3,dt);roll=ease(roll,side*(1-sm(0,.2,wake)),.9,dt);if(R_(dt,.05))side=-side;
   if(blink>0){const b=blink;blink+=dt/.62;if(b<.42&&blink>=.42){swap?.();swap=null;me.moved?.()}if(blink>=1)blink=0}A.back.on.value=blink?1-.97*sm(0,.16,blink)*(1-sm(.55,1,blink))*(.9+.1*S(t*60)):1;
   if(end>0){/* now they really come for you, and the candles go out behind them */if(where==='bed'&&!blink){where='floor';sit=1;z=Math.max(z,-4.6);dir=0}z=Math.min(-.62+.42*sm(1.25,1.9,end),Math.max(z,-3.4)+dt*3.4);v=z<-.63?2.2:0;dir=ease(dir,0,9,dt);near=sm(1.05,1.55,end);ph+=dt*1.25}
   else if(where==='bed'){const to=wake>=.38?1:wake<.30?0:sit>.5?1:0;sit=clamp(sit+(to?dt/1.25:-dt/1.7));if(wake>=BED0&&sit>=1&&!blink)me.gust(()=>{where='floor';z=OUT;dir=0;v=0;near=0})}
   else{const goal=mix(OUT,NEAR,clamp((wake-BED0)/(1-BED0))),d=goal-z;/* a little further than they should be does not matter; much further and they turn round and go back */if(!turn&&d<-.75)turn=1;if(turn&&(d>-.08||d>.2))turn=0;const face=turn?Math.PI:0;dir+=clamp(face-dir,-dt*3.2,dt*3.2);const ahead=turn?-d:d,aim=Math.abs(face-dir)<.5&&ahead>.10?Math.min(W.v,ahead*1.6+.28):0;v=ease(v,aim,3.5,dt);z+=(turn?-1:1)*v*dt;if(wake<BED0-.12&&z<OUT+.35&&!blink)me.gust(()=>{where='bed';sit=1;z=OUT;dir=0;turn=0;v=0})}
   /* what there is to hear */if(where==='bed'){if(sit<.04&&stir<.3&&!end&&S(t0*1.25)<0&&S(t*1.25)>=0)tell('snore');if(sit0<=.02&&sit>.02||sit0>=.98&&sit<.98)tell('creak')}else if(!W.float&&v>.08){const p=ph%1;for(const h of[.27,.77])if(ph0<h&&p>=h&&p-ph0<.5)tell('step',{z})}
   q.reset();const e=sm(0,1,sit),y0=B.y+.065+.12*C(B.tilt),z0=B.z-.14;
   q.grip=where==='bed'?1:0;if(where==='bed')lie(e,stir);else if(near>0){f(q,ph%1,1.2);if(!W.float){q.side=0;q.up=(q.up||0)-.1}for(const[c,g]of[['L',1],['R',-1]]){const a=near;q.e[q.id['arm'+c]*3]=mix(q.e[q.id['arm'+c]*3],-1.72+.06*S(t*9+g),a);q.e[q.id['arm'+c]*3+2]=mix(q.e[q.id['arm'+c]*3+2],g*.34,a);q.e[q.id['fore'+c]*3]=mix(q.e[q.id['fore'+c]*3],-.42,a);q.e[q.id['hand'+c]*3]=mix(0,-.35,a)}if('jaw'in q.id)q.set('jaw',.25+.35*near,0,0)}
   else if(v>.06||Math.abs(dir-(turn?Math.PI:0))>.25){const s=Math.max(.35,v,Math.abs(dir)>.1&&Math.abs(dir)<3?.5:0);if(W.float)ph+=dt*W.beat;else{walk(s);ph+=dt*s/(q.gait?.S||1)}f(q,ph%1,s)}else{stand();ph=.02}
   const w=where==='bed',big=W.k*(1+.85*near);/* in the end the face fills the mirror */P.set(0,w?y0:mix(floor(z)+(W.float?.05:0),1.60-face*big,near),w?z0:z);F.show(P.x,P.y,P.z,w?0:dir,big,0,0,.10*near);o.visible=true;A.gather({x:0,y:P.y+(w?.6:1.2),z:P.z+(w?-.8:.0)});
   F.mat.userData.u.lit.value=w?sm(.55,1,e):1;A.inBed.value=w?1:0;/* the quilt breathes, slides down when somebody sits up, and lies flat when the bed is empty */const c=A.cover,up=w?1+.022*S(t*1.25)*(1-e)+.05*Math.abs(S(t*2.7))*stir:.42;c.scale.y=ease(c.scale.y,up,w?9:60,dt);c.scale.z=w?1-.20*e:.80;A.tuck.w=1.10*c.scale.z;c.position.y=w?0:.02;c.rotation.z=w?0:.03}};
 const R_=(dt,k)=>Math.random()<dt*k;return me}
