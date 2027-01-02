// What moves at the organ: the keys, the souls that come down from the skulls, what happens when you hit or miss one, the lights around the mirror, and whoever lies asleep behind you.
import {furnish,T,U,V,R,rnd,AIR,canvas,add,NZ,HUE} from './look.js';
import {Dots,Smoke,Cards} from '../shared/fx.js';
import {guest} from './guest.js';
import {KEYS} from './rules.js';
const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x,sm=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)},ease=(v,to,k,dt)=>v+(to-v)*(1-Math.exp(-dt*k)),pre={transparent:true,depthWrite:false,blending:T.CustomBlending,blendEquation:T.AddEquation,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor};
/** 0 a flash, 1 a wave, 2 soft light, 3 a soul that flies away, 4 a crack of light */
const FX=`void main(){vec2 p=u*2.-1.;float k=floor(d.x+.5),r=length(p),f=0.,b=atan(p.y,p.x),q=d.y;
 if(k<.5)f=pow(max(0.,1.-r),2.2)*1.5*(1.-q)*(1.-q)+pow(max(0.,cos(b*4.+d.z*6.)),30.)*pow(max(0.,1.-r),1.3)*(1.-q)*1.2;
 else if(k<1.5)f=exp(-abs(r-.22-.70*(1.-(1.-q)*(1.-q)))*26.)*(1.-q)*(1.-q)*1.5;
 else if(k<2.5)f=pow(max(0.,1.-r),2.2)*(.85+.15*sin(t*13.+d.z*9.));
 else if(k<3.5){p*=1.25;p.x+=sin(p.y*4.+t*9.+d.z*9.)*.16*(1.-u.y);float s=min(length((p-vec2(0.,.42))*vec2(1.,.9))-.40,max(abs(p.x)-mix(.03,.38,smoothstep(-1.15,.42,p.y)),p.y-.42)),e=min(length(vec2(abs(p.x)-.16,(p.y-.50)*.75))-.085,length((p-vec2(0.,.17))*vec2(1.1,.7))-.13);f=(smoothstep(.07,-.20,s)*.8+.35*exp(-max(s,0.)*7.))*smoothstep(-1.15,-.3,p.y)*(.05+.95*smoothstep(-.02,.05,e));}
 else f=pow(max(0.,1.-abs(p.y)*1.02),3.)*exp(-abs(p.x)*14.)*(1.-q)*2.;
 gl_FragColor=vec4(c*max(f,0.)*d.w,1.);}`;
const SOUL=`varying vec2 p;varying vec4 q;varying vec3 c;uniform float t;${NZ}
 void main(){vec2 a=p;float s=q.z*31.,up=smoothstep(-.1,2.1,a.y);a.x+=sin(a.y*2.9-t*6.5+s)*.24*up;a.x*=1.+.10*sin(t*3.+s)*up;
 float head=length(a*vec2(1.,.94))-.80,tail=max(abs(a.x)-mix(.79,.04,pow(clamp(a.y/2.1,0.,1.),.85)),-a.y),k=min(head,tail),n=n2(a*2.6+vec2(s,t*2.2));
 k+=(n-.5)*.34*up;float body=smoothstep(.05,-.09,k)*smoothstep(2.15,1.0,a.y),glow=exp(-max(k,0.)*3.4)*smoothstep(1.35,.6,length(p*vec2(1.,.62)-vec2(0.,.35)));
 /* a round face, and it sings */float sing=.5+.5*sin(t*7.+s*3.),eye=min(length(vec2(abs(a.x)-.30,(a.y-.16)*.74))-.135,length(vec2(a.x,(a.y+.30)*mix(1.25,.72,sing)))-(.10+.05*sing)),dark=smoothstep(.045,-.03,eye);
 float rim=smoothstep(-.55,-.02,k);vec3 o=c*(.34+.95*rim)+mix(c,vec3(1.),.55)*(.24+.34*smoothstep(.5,-.6,length(a-vec2(-.25,.34))-.1)),h=o*body*(1.-.93*dark)+c*glow*.50*(1.-body);
 float g=q.y;/* who is missed goes out like a candle */h=mix(h,vec3(dot(h,vec3(.33)))*.45,g);float al=q.w;gl_FragColor=vec4(h*al,body*.90*al);}`;
const LINE=`varying vec2 p;varying vec4 q;varying vec3 c;uniform float t;${NZ}
 void main(){float y=p.y,x=p.x,on=step(1.5,q.y)*step(q.y,2.5),lost=step(2.5,q.y),w=.34*sin(y*26.-t*7.),e=smoothstep(0.,.03,y)*1.;float a=exp(-pow((x-w)*6.5,2.))+exp(-pow((x+w)*6.5,2.)),b=exp(-x*x*3.2);b*=.30+.20*n2(vec2(x*2.,y*14.-t*3.));
 float top=smoothstep(q.w,q.w-.035,y),cap=exp(-pow(length(vec2(x*.9,(y-q.w+.03)*14.))*1.7,2.))*1.6;vec3 o=c*(a*(.62+.5*on)+b*(.9+1.7*on))*top+mix(c,vec3(1.),.5)*a*a*.35*top+c*cap;o*=mix(1.,.16,lost);gl_FragColor=vec4(o*q.x,.0);}`;
export async function stage(G,hear,who='maid'){const S=G.scene,A=await furnish(G.r,S),{front,back,path,mirror,keys,X}=A,a=path.a,d=path.b.clone().sub(a),L=d.length(),n=V(0,-d.z/L,d.y/L),lane=X.lane;if(n.z<0)n.negate();S.background=new T.Color(0,0,0);
 // ---------- the souls ----------
 const line=(N,frag,w,order)=>{const g=new T.PlaneGeometry(1,1),A_=(k,s)=>{const b=new T.InstancedBufferAttribute(new Float32Array(N*s),s);b.setUsage(T.DynamicDrawUsage);g.setAttribute(k,b);return b},aP=A_('aP',4),aQ=A_('aQ',4);const m=new T.ShaderMaterial({...pre,side:T.DoubleSide,uniforms:{t:U.t,A:{value:a},D:{value:d},N:{value:n},hue:{value:HUE.map(c=>V(...c))},lx:{value:new T.Vector4(...lane)}},vertexShader:`attribute vec4 aP,aQ;varying vec2 p;varying vec4 q;varying vec3 c;uniform vec3 A,D,N,hue[4];uniform vec4 lx;void main(){q=aQ;int i=int(aP.x+.5);c=hue[i];vec3 w;${w}gl_Position=projectionMatrix*modelViewMatrix*vec4(w+A+vec3(lx[i],0.,0.)+N*.045,1.);}`,fragmentShader:frag}),o=new T.InstancedMesh(g,m,N);for(let i=0;i<N;i++)o.setMatrixAt(i,new T.Matrix4());o.frustumCulled=false;o.renderOrder=order;o.count=0;S.add(o);return{o,i:0,begin(){this.i=0},put(...v){if(this.i>=N)return;aP.array.set(v.slice(0,4),this.i*4);aQ.array.set(v.slice(4,8),this.i*4);this.i++},end(){o.count=this.i;aP.needsUpdate=aQ.needsUpdate=true}}};
 /* aP = lane, place (0 = ring, 1 = skull), size, how long; the head of a soul goes first, its tail comes behind it */const heads=line(64,SOUL,'p=vec2(position.x*2.5,(position.y+.5)*3.5-1.25);w=D*aP.y+vec3(1.,0.,0.)*p.x*aP.z+normalize(D)*p.y*aP.z;',5),tails=line(24,LINE,'p=vec2(position.x*2.,position.y+.5);w=D*(aP.y+aP.w*p.y)+vec3(1.,0.,0.)*p.x*aP.z;',4);
 // ---------- what flies around ----------
 const fx=new Cards(S,90,new T.PlaneGeometry(1,1),FX,{order:7}),spark=new Dots(S,420),star=new Dots(S,30,true),dust=new Smoke(S,60);G.flames.push(...A.F,spark.o,star.o,dust.o);
 const WORDS=['Perfect','Good','Early','Late','Missed','Wrong key','Held'],words=canvas(512,512,(c,w,h)=>{c.clearRect(0,0,w,h);c.font='700 52px "Palatino Linotype",Palatino,Georgia,serif';c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';WORDS.forEach((s,i)=>{const y=(i+.5)*h/8;c.lineWidth=12;c.strokeStyle='#000000c0';c.strokeText(s,w/2,y);c.fillStyle='#fff';c.fillText(s,w/2,y)})}),word=new Cards(S,12,new T.PlaneGeometry(1,1),'uniform sampler2D m;void main(){vec4 q=texture2D(m,vec2(u.x,1.-(d.x+1.-u.y)/8.));gl_FragColor=vec4(c*q.rgb,q.a*d.w);}',{blending:T.NormalBlending,order:9,depthTest:false,uniforms:{m:{value:words}}});
 const cards=[],bits=[],says=[],runs=[],later=[],P=V(0,0,0),Q=V(0,0,0),M=new T.Matrix4(),at=(i,u,o=.045)=>P.set(lane[i],a.y+d.y*u+n.y*o,a.z+d.z*u+n.z*o),card=(k,p,w,o={})=>cards.push({k,x:p.x,y:p.y,z:p.z,w,life:.4,age:0,a:1,seed:R(),c:[1,.8,.5],...o}),bit=(p,o)=>bits.length<400&&bits.push({x:p.x,y:p.y,z:p.z,vx:0,vy:0,vz:0,g:-1.2,age:0,life:.7,size:.05,c:[1,.8,.5],...o}),after=(s,f)=>later.push({s,f});
 // ---------- the lights around the mirror: how awake they are ----------
 const N=X.beads.length,bead=new T.InstancedMesh(new T.SphereGeometry(.0135,10,8),new T.MeshBasicMaterial(),N),K3=new T.Color();X.beads.forEach((b,i)=>{bead.setMatrixAt(i,M.makeTranslation(b[0],b[1],b[2]+.003));bead.setColorAt(i,K3.setRGB(0,0,0))});bead.frustumCulled=false;S.add(bead);const rank=X.beads.map((_,i)=>1-Math.abs(2*i/(N-1)-1));
 // ---------- who is asleep ----------
 const people={};let man=null;const invite=async w=>{if(!people[w]){people[w]=await guest(w,A);A.hall.add(people[w].o)}for(const k in people)people[k].o.visible=false;man=people[w];man.o.visible=true;man.sleep();return man};await invite(who);
 const press=new Float32Array(4),vel=new Float32Array(4),glow=new Float32Array(4),flash=new Float32Array(4),hold=[0,0,0,0];let t=0,wake=0,dim=1,fire=1,jolt=0;
 /** a place on a key: k = 0 at the back, 1 at the front edge */const onKey=(i,k=.52)=>new T.Vector3(lane[i],X.keytop+.01,X.keyz[0]+(X.keyz[1]-X.keyz[0])*k);
 const api={A,invite,after,onKey,get man(){return man},WORDS,lane,at,bit,
  /** what the rules report, seen from the keys */
  event(e){const q=e.q;switch(e.k){
   case'hit':{const i=q.key,c=HUE[i],p=at(i,0);flash[i]=1.15-.25*e.well;card(0,p,.38-.07*e.well,{life:.26,c:e.well?c:[1.6,1.25,.7]});card(1,p,.40,{life:.42,c,a:.9});for(let j=0;j<(e.well?9:18);j++){const w=rnd(0,6.28),v=rnd(.15,.75);bit(at(i,0),{vx:Math.cos(w)*v*.8,vy:Math.sin(w)*v*.9+.35,vz:rnd(.1,.5),c:j%3?c:[1.3,1,.55],life:rnd(.35,.8),size:rnd(.018,.045)})}says.push({i,w:e.well===0?0:e.well===1?1:e.late<0?2:3,age:0,c:e.well===0?[1,.86,.52]:e.well===1?[.92,.92,.88]:[.72,.72,.74]});return}
   case'held':flash[q.key]=Math.max(flash[q.key],.8);card(1,at(q.key,0),.34,{life:.4,c:HUE[q.key]});return;
   case'let':return says.push({i:q.key,w:4,age:0,c:[.8,.45,.4]});
   case'miss':{const i=q.key;says.push({i,w:4,age:0,c:[.95,.42,.34]});runs.push({p:at(i,-.04).clone(),age:0,s:R(),c:HUE[i]});return}
   case'wrong':{const i=e.key;jolt=1;G.shake=Math.max(G.shake,.35);card(4,at(i,0),.34,{life:.30,c:[1.5,.25,.10]});card(0,at(i,0),.30,{life:.22,c:[1.3,.18,.08]});says.push({i,w:5,age:0,c:[1,.36,.26]});runs.push({p:at(i,0).clone(),age:0,s:R(),c:[1.1,.24,.14]});return}}},
  reset(){cards.length=bits.length=says.length=runs.length=later.length=0;glow.fill(0);flash.fill(0);back.dark.value=-20;back.on.value=1;front.on.value=1;dim=1;fire=1;wake=0;A.fog.value=0},
  /** the picture of this moment. g = what you play (may be missing), now = where the music is, in seconds, down = which keys you hold, wake = how awake they are, end = seconds since somebody woke up (or 0) */
  frame(dt,{g=null,now=0,wait=2,down=[0,0,0,0],awake=0,end=0,wide=0,caught=false}){t+=dt;for(let i=later.length-1;i>=0;i--)if((later[i].s-=dt)<=0){const f=later[i].f;later.splice(i,1);f()}jolt*=Math.exp(-dt*6);wake=ease(wake,awake,awake>wake?5:2.2,dt);
   /* ---- the keys go down and come back up ---- */for(let i=0;i<KEYS;i++){const to=down[i]?1:0;vel[i]+=((to-press[i])*(to?2600:900)-vel[i]*(to?74:44))*dt;press[i]=clamp(press[i]+vel[i]*dt,-.06,1.05);keys[i].rotation.x=.050*press[i];flash[i]*=Math.exp(-dt*5.5);glow[i]=ease(glow[i],hold[i]?1:down[i]?.42:0,hold[i]||down[i]?22:7,dt);A.gems[i].uniforms.g.value=clamp(press[i],0,1)*.55+glow[i]*.5+flash[i]*.7;front.beam.value[i]=glow[i]*(.9+.12*Math.sin(t*19+i))+flash[i]*.5;front.ring.value[i]=flash[i]*1.2+glow[i]*.55}hold.fill(0);
   /* ---- the souls ---- */heads.begin();tails.begin();star.begin();let mouth=[0,0,0,0];if(g)for(let j=Math.max(0,g.next-6);j<g.notes.length;j++){const q=g.notes[j],u=(q.t-now)/wait;if(u>1.12)break;const i=q.key,s=q.state,grow=sm(1.10,.93,u),end_=(q.t+q.hold-now)/wait;
     if(q.hold&&end_>0&&(s===0||s===2||s===4||s===-1)){const u0=s===2?0:Math.max(u,s===-1||s===4?-.06:0),l=Math.min(1.04,end_)-u0;if(l>0)tails.put(i,u0,.026,l,s===-1||s===4?.55*sm(-.06,.02,end_):1,s===2?2:s===-1||s===4?3:0,j*.618%1,end_>1.04?2:1)}if(s===2)hold[i]=1;
     if(s===0||s===-1){const gone=s===-1?clamp((now-q.t-.15)/.25):0;if(gone<1)heads.put(i,u-.02*gone,.046*(.4+.6*grow)*(1+.06*Math.sin(t*5+j)),0,0,s===-1?.6+.4*gone:0,(j*.618)%1,grow*(1-gone));if(u<.22&&s===0)front.ring.value[i]=Math.max(front.ring.value[i],.34*(1-Math.max(0,u)/.22))}
     if(u>.84&&u<1.12)mouth[i]=Math.max(mouth[i],sm(1.12,1.0,u)*sm(.84,.96,u))}heads.end();tails.end();
   /* light in the mouths and in the eyes of the skulls */for(let i=0;i<KEYS;i++){const m=mouth[i],c=HUE[i];if(m>.02){const p=at(i,1,.10);star.put(p.x,p.y+.02,p.z,c[0]*.5*m,c[1]*.5*m,c[2]*.5*m,.16,i);}}
   /* ---- the lights around the mirror ---- */const red=.75+.25*Math.sin(t*(3+7*wake));for(let i=0;i<N;i++){const k=sm(-.02,.03,wake*1.04-rank[i]*.98-.02);bead.setColorAt(i,K3.setRGB(.10+(2.3*red)*k-.10,(.16*red)*k,.05*k));bead.setMatrixAt(i,M.makeScale(k>0?1:.001,k>0?1:.001,k>0?1:.001).setPosition(X.beads[i][0],X.beads[i][1],X.beads[i][2]+.003))}bead.instanceMatrix.needsUpdate=bead.instanceColor.needsUpdate=true;
   {const k=sm(.35,.95,wake)*red,e=X.eyes;if(k>.01&&e)for(const[x,y,z]of e)star.put(x,y,z,2.2*k,.18*k,.05*k,.055)}star.end();
   /* ---- candles ---- */fire=ease(fire,1,3,dt);const fl=1+.035*Math.sin(t*9.1)*Math.sin(t*3.3)+.02*Math.sin(t*23);front.on.value=dim*fl;A.burn();
   man?.frame(dt,{wake:awake,caught,end,A});
   /* ---- effects ---- */fx.begin();word.begin();spark.begin();const r=G.cam.rotation;for(let i=cards.length-1;i>=0;i--){const p=cards[i];p.age+=dt;if(p.age>=p.life){cards.splice(i,1);continue}fx.put(p.x,p.y,p.z+.02,p.w,p.w,r.x,r.y,p.k,p.age/p.life,p.seed,p.a,p.c)}
   for(let i=runs.length-1;i>=0;i--){const p=runs[i];p.age+=dt/.62;if(p.age>=1){runs.splice(i,1);continue}const k=p.age*p.age*(3-2*p.age),y0=p.p.y,y1=(mirror.sill+mirror.top)/2;Q.set(p.p.x*(1-k)+Math.sin(p.age*9+p.s*6)*.05*(1-k),y0+(y1-y0)*k+.10*Math.sin(k*3.14),p.p.z+(mirror.z+.03-p.p.z)*k+.26*Math.sin(k*3.14));const s=(.20-.10*k)*Math.min(1,p.age*8);fx.put(Q.x,Q.y,Q.z,s,s*1.3,r.x,r.y,3,0,p.s,1.1*(1-k*k*.7),p.c);if(R()<.7)bit(Q,{vx:rnd(-.1,.1),vy:rnd(-.1,.1),g:0,c:p.c.map(v=>v*.5),life:.4,size:.03})}
   for(let i=bits.length-1;i>=0;i--){const p=bits[i];p.age+=dt;if(p.age>=p.life){bits.splice(i,1);continue}const q=1-p.age/p.life,e=Math.exp(-dt*1.6);p.vx*=e;p.vz*=e;p.vy=p.vy*e+p.g*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;spark.put(p.x,p.y,p.z,p.c[0]*q*1.5,p.c[1]*q*1.5,p.c[2]*q*1.5,p.size)}
   for(let i=says.length-1;i>=0;i--){const p=says[i];p.age+=dt;if(p.age>.62){says.splice(i,1);continue}const q=at(p.i,.155+.10*p.age,.10),k=Math.min(1,p.age*14),w=(p.w?.52:.40)*(.8+.2*k);word.put(q.x,q.y,q.z,w,w/8,r.x,r.y,p.w,0,0,(p.w?1:.8)*k*(1-sm(.38,.62,p.age)),p.c)}
   /* dust in the light of the candles */for(let i=0;i<26;i++){const s=i*1.618,x=Math.sin(s*5.1+t*.07)*.9,y=1.1+((s*.37+t*.012*(1+i%3))%1)*1.7,z=-.55+.45*Math.sin(s*3.3+t*.05),k=.05*(.5+.5*Math.sin(t*.9+s*7))*front.on.value;spark.put(x,y,z,k,k*.62,k*.30,.012)}
   fx.end();word.end();spark.end();dust.begin();dust.end()},
  get dim(){return dim},set dim(v){dim=v},flash,card,runs};return api}
export {V,T,HUE};
