// Five family portraits. Each head is a sculpted distance field, painted once to a texture; the eyes stay live.
import * as T from 'three';
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
import {NOISE,U} from './kit.js';
const F=.36,CAM=5.2,CY=-.2,EYE=[.235,.1,.5],ER=.15;
export const FAMILY=[
 {name:'Count Vesper',turn:.34,iris:'#c01408',glow:1.1,lid:'#8d7a72'},
 {name:'Uncle Fang',turn:-.62,iris:'#ffb400',glow:1.3,lid:'#2b1c12'},
 {name:'Lady Mourne',turn:-.3,iris:'#7fb4c8',glow:.25,lid:'#7c6660'},
 {name:'Captain Grimsby',turn:.42,iris:'#4a6a48',glow:.1,lid:'#7b4f3a'},
 {name:'The Unwrapped',turn:.12,iris:'#6dff9a',glow:.9,lid:'#5c5038'}];
const SCULPT=`varying vec2 vUv;uniform int K,noEar;uniform float turn;${NOISE}
 float sm(float a,float b,float k){float x=max(k-abs(a-b),0.)/k;return min(a,b)-x*x*k*.25;}float sx(float a,float b,float k){return -sm(-a,-b,k);}
 float el(vec3 p,vec3 r){float k=length(p/r);return k*(k-1.)/length(p/(r*r));}
 float cap(vec3 p,vec3 a,vec3 b,float r,float s){vec3 q=p-a,d=b-a;float x=clamp(dot(q,d)/dot(d,d),0.,1.);return length(q-d*x)-mix(r,s,x);}
 float fur(vec3 p){return n(vec2(atan(p.x,p.z)*26.+n(p.xy*7.)*2.,p.y*6.))*.6+n(vec2(atan(p.x,p.z)*60.,p.y*13.))*.4;}
 vec2 mn(vec2 a,vec2 b){return a.x<b.x?a:b;}
 // materials: 1 skin, 2 eye, 3 hair or fur, 4 dark cloth, 5 white cloth, 6 lip, 7 tooth, 8 red silk, 9 metal, 10 wet black
 vec2 head(vec3 p){vec3 q=vec3(abs(p.x),p.yz);bool wolf=K==1,lady=K==2;
  float jw=lady?.33:K==0?.35:.42,d=el(p-vec3(0,.2,-.04),vec3(.6,.76,.7));
  d=sm(d,el(p-vec3(0,-.36,.14),vec3(jw,.46,.46)),.22);d=sm(d,length(q-vec3(.34,-.06,.4))-(K==0||lady?.13:.15),.16);
  if(K==0||K==3)d=sx(d,-(length(q-vec3(.47,-.38,.5))-.16),.16);
  d=sm(d,cap(q,vec3(.07,.29,.6),vec3(.4,.27,.43),lady?.035:.065,.045),.1);d=sm(d,length(p-vec3(0,-.72,.4))-(lady?.08:.12),.13);
  if(!wolf){d=sm(d,cap(p,vec3(0,.2,.62),vec3(0,-.13,lady?.79:.85),.05,lady?.055:.075),.09);d=sm(d,length(q-vec3(.07,-.155,.71))-.052,.1);d=sx(d,-(length(q-vec3(.04,-.205,.79))-.02),.02);}
  else{d=sm(d,cap(p,vec3(0,.02,.5),vec3(0,-.2,1.14),.25,.15),.2);d=sm(d,cap(p,vec3(0,-.42,.4),vec3(0,-.42,.98),.17,.1),.1);}
  d=sx(d,-(length(q-vec3(.235,.11,.72))-.15),.1);
  vec3 e=q-vec3(${EYE.join(',')});float slit=(K==2?.044:.046)-abs(e.y+.012-e.x*(K==0||wolf?.22:-.08)),lid=max(length(e)-${(ER+.018).toFixed(3)},slit);d=sm(d,lid,.035);
  if(K==3){d+=.006*sin(p.y*75.+n(p.xy*9.)*3.)*smoothstep(.36,.5,p.y)*smoothstep(.2,.5,p.z)+.012*smoothstep(.05,.0,abs(length(q.xy-vec2(.27,.0))-.2))*step(p.y,.02);}
  if(K==4){float b=p.y*8.+p.x*(1.6*sin(floor(p.y*2.7)*2.4))+p.z;d-=.035+.024*smoothstep(0.,.25,fract(b))*smoothstep(1.,.9,fract(b));d=max(d,-(length((q-vec3(.235,.1,.7))*vec3(.75,1.25,.7))-.13));d=sm(d,lid,.02);}
  if(wolf)d-=.05*fur(p)*smoothstep(1.15,.6,p.z)*smoothstep(.13,.3,length(e.xy));
  float m=wolf?3.:K==4?5.:1.;vec2 r=vec2(d,m);
  if(!wolf&&K!=4){float y=p.y+.44,wd=lady?.17:.21,x=clamp(p.x,-wd,wd),c=(K==0?-.35:.25)*x*x*4.,z=.605-.9*x*x+(lady?.02:0.);vec3 a=vec3(p.x-x,y-c,p.z-z);float t=1.-abs(x)/(wd+.02);float up=length((a-vec3(0,.026,0))*vec3(1,1.2,.8))-.034*t,lo=length((a+vec3(0,.034,0))*vec3(1,1.1,.8))-(lady?.05:.04)*t;r=mn(r,vec2(min(up,lo)*.8,6.));}
  if(wolf){r=mn(r,vec2(el(p-vec3(0,-.13,1.27),vec3(.105,.08,.08)),10.));float g=max(cap(p,vec3(0,-.335,.5),vec3(0,-.335,1.12),.13,.09),abs(p.y+.335)-.028);r=mn(r,vec2(g,10.));}
  if(K==0||wolf){for(int i=0;i<2;i++){vec3 f=wolf?q-(i==0?vec3(.085,-.3,1.15):vec3(.1,-.31,.98)):q-vec3(.075,-.455,.63);if(i==1&&!wolf)break;float L=wolf?.15:.13,t=clamp(-f.y/L,0.,1.);r=mn(r,vec2((length(f+vec3(0,t*L,0))-(wolf?.032:.026)*(1.-t))*.8,7.));}}
  if(wolf&&noEar==0){vec3 a=q-vec3(.36,.72,-.08);a.x-=a.y*.18;float t=clamp(a.y/.55,0.,1.),o=length(vec3(a.x,a.y-t*.55,a.z*1.5))-.21*(1.-t)-.01;o=sx(o,-(length(vec3(a.x,a.y-t*.5,(a.z-.13)*1.2))-.13*(1.-t)),.03)-.02*fur(p);r=mn(r,vec2(o*.8,3.));}
  else if(K!=4&&!wolf){vec3 a=q-vec3(.6,.05,-.06);if(K==0)a.y-=max(0.,a.y)*.45;float o=el(a,vec3(.07,.18,.12));o=sx(o,-(el(a-vec3(.05,.01,.03),vec3(.05,.11,.07))),.03);r=mn(r,vec2(o,1.));}
  if(K==0){float o=el(p-vec3(0,.25,-.09),vec3(.655,.82,.74));float hl=p.y-.52-.32*smoothstep(0.,.26,abs(p.x))*smoothstep(.55,.35,abs(p.x))+(p.z-.35)*-.9*step(p.z,.35);o=sx(o,-hl,.05)+.005*sin(atan(p.x,p.y+1.)*150.+n(p.xy*6.)*4.);r=mn(r,vec2(o*.8,3.));}
  if(lady){float o=el(p-vec3(0,.24,-.12),vec3(.7,.84,.74));o=sx(o,-(p.y-.8+abs(p.x)*1.25-max(0.,.42-p.z)*-1.7),.06);o=sm(o,length(p-vec3(0,1.02,-.25))-.3,.08);o=sm(o,cap(q,vec3(.6,.1,-.1),vec3(.56,-.75,-.12),.12,.07),.1);o+=.006*sin(atan(p.x,p.y-.9)*70.+n(p.xy*5.)*5.);r=mn(r,vec2(o*.8,3.));vec3 a=q-vec3(.63,-.2,.02);r=mn(r,vec2(length(a)-.04,9.));}
  if(K==3){float b=el(p-vec3(0,-.62,.22),vec3(.52,.6,.46));b=max(b,p.y+.36+.3*smoothstep(.36,.15,abs(p.x))*step(-.7,p.y)*0.-.22*smoothstep(.25,.5,abs(p.x)));b=max(b,-(length((p-vec3(0,-.44,.7))*vec3(.75,1.7,.6))-.15));b-=.055*fur(p);r=mn(r,vec2(b*.7,3.));float ms=cap(q,vec3(.03,-.3,.76),vec3(.32,-.42,.54),.075,.02)-.02*fur(p*1.4);r=mn(r,vec2(ms*.8,3.));float br=cap(q,vec3(.1,.33,.65),vec3(.4,.31,.48),.045,.025)-.03*fur(p*2.);r=mn(r,vec2(br*.8,3.));
   vec3 h=p-vec3(0,.66,-.05);float rr=length(h.xz*vec2(1.,.9));float hat=max(abs(h.y-.16)-.17,rr-.66-.12*smoothstep(-.1,.4,h.y));float pk=max(abs(h.y+.02+max(0.,h.z-.4)*.4)-.03,length((h.xz-vec2(0,.32))*vec2(1.,1.))-.56);r=mn(r,vec2(min(hat,pk)*.85-.01,4.));r=mn(r,vec2(max(abs(h.y-.045)-.035,rr-.685)*.9,9.));r=mn(r,vec2(length((h-vec3(0,.19,.74))*vec3(1,.8,1.4))-.08,9.));}
  if(K==0){float br=cap(q,vec3(.09,.27,.67),vec3(.42,.4,.47),.03,.012);r=mn(r,vec2(br,3.));}if(lady){r=mn(r,vec2(cap(q,vec3(.12,.31,.64),vec3(.38,.31,.48),.014,.008),3.));}
  float eb=length(e)-${ER};return mn(r,vec2(eb,2.));}
 vec2 map(vec3 p){float c=cos(turn),s=sin(turn);vec3 h=vec3(c*p.x-s*p.z,p.y,s*p.x+c*p.z);vec2 r=head(h);vec3 q=vec3(abs(p.x),p.yz);
  r=mn(r,vec2(cap(p,vec3(0,-.5,-.1),vec3(0,-1.3,-.2),K==2?.24:.33,K==2?.3:.42)-(K==1?.06*fur(p):K==4?.02*step(.5,fract(p.y*7.+p.x)):0.),K==1?3.:K==4?5.:1.));
  float t=sm(el(p-vec3(0,-1.92,-.25),vec3(K==2?1.08:1.4,1.,.66)),length(q-vec3(K==2?.78:1.05,-1.42,-.25))-.32,.35)+(K==4?-.035*smoothstep(0.,.2,fract(p.y*5.+p.x*1.3*sin(floor(p.y*2.)*3.)))+.02:.012*sin(q.x*17.+p.y*6.+n(p.xy*3.)*4.));r=mn(r,vec2(t*.85,K==4?5.:4.));
  if(K==0){float a=atan(q.x,p.z+.15),R=.52+(p.y+1.05)*.45,o=max(abs(length(vec2(p.x,p.z+.15))-R)-.018,max(p.y+.28-.42*smoothstep(1.,2.2,a),-1.4-p.y));o=max(o,.8-a);r=mn(r,vec2(o*.7,length(vec2(p.x,p.z+.15))<R?8.:4.));r=mn(r,vec2(max(el(p-vec3(0,-1.42,.2),vec3(.5,.62,.3)),abs(p.x)-.12-max(0.,-.95-p.y)*.12)+.008*sin(p.y*34.+q.x*20.)+.02*q.x,5.));r=mn(r,vec2(length((p-vec3(0,-1.02,.49))*vec3(1,.8,1))-.055,8.));}
  if(K==3){r=mn(r,vec2(length(vec3(q.x-.2,mod(p.y,.24)-.12,p.z-.37+(p.y+1.6)*.12))-.04+step(-1.2,p.y),9.));}
  if(K==2){float o=max(el(p-vec3(0,-1.0,-.1),vec3(.38,.2,.4)),-(p.y+1.25))+.012*sin(atan(p.x,p.z)*46.);r=mn(r,vec2(o,5.));r=mn(r,vec2(el(p-vec3(0,-1.08,.34),vec3(.075,.1,.05)),9.));}
  if(K==1){float o=max(el(p-vec3(0,-1.45,-.05),vec3(.62,.32,.5)),abs(p.x)*-1.+.12+(p.y+1.2)*-.3)+.02*sin(p.x*19.);r=mn(r,vec2(o*.8,5.));}
  return r;}
`;
const frag=SCULPT+` vec3 nor(vec3 p){vec2 e=vec2(.0025,-.0025);return normalize(e.xyy*map(p+e.xyy).x+e.yyx*map(p+e.yyx).x+e.yxy*map(p+e.yxy).x+e.xxx*map(p+e.xxx).x);}
 void main(){vec2 u=vUv*2.-1.;float bs=n(vUv*vec2(90.,52.)+n(vUv*9.)*6.);u+=(vec2(n(vUv*70.),n(vUv*70.+31.))-.5)*.009;vec3 o=vec3(0.,${CY},${CAM}),d=normalize(vec3(u.x*${F}*.75,u.y*${F},-1.));
  vec3 bg=mix(K==0?vec3(.1,.028,.024):K==1?vec3(.045,.06,.035):K==2?vec3(.04,.05,.068):K==3?vec3(.06,.05,.03):vec3(.075,.06,.03),vec3(.006),smoothstep(.1,1.45,length(u-vec2(-.25,.25))))*(.6+.8*fb(vUv*vec2(7.,5.)));
  vec3 col=bg*1.7;float t=3.3,al=1.;vec2 hit=vec2(1.);for(int i=0;i<110;i++){hit=map(o+d*t);if(hit.x<.0015||t>8.)break;t+=hit.x*.72;}
  if(t<8.){vec3 p=o+d*t,N=nor(p),L=normalize(vec3(-.62,.72,.75)),V=-d;float m=floor(hit.y+.5);float df=dot(N,L),sh=1.,q=.04;for(int i=0;i<18;i++){float k=map(p+N*.012+L*q).x;sh=min(sh,.5+.5*k/(q*.22));q+=clamp(k,.03,.14);if(sh<0.)break;}sh=clamp(sh,0.,1.);sh=sh*sh*(3.-2.*sh);
   float ao=clamp(.35+map(p+N*.12).x*3.2+map(p+N*.3).x*.9,0.,1.);float mot=fb(p.xy*7.+p.z*3.);
   vec3 a=K==0?vec3(.62,.5,.45):K==2?vec3(.66,.5,.44):vec3(.52,.29,.2);float sp=.22,gl=22.;
   if(m==1.){float c=cos(turn),s=sin(turn);vec3 g=vec3(c*p.x-s*p.z,p.y,s*p.x+c*p.z);a*=.72+.5*mot;a*=1.-.22*smoothstep(.55,.75,n(g.xy*38.))*step(.4,mot);a=mix(a,a*vec3(.75,.7,.62),smoothstep(-.35,-.6,g.y)*(K==0||K==3?.7:.1));a*=1.-.35*smoothstep(.03,.0,abs(length(vec2(abs(g.x)-.02,g.y+.16)*vec2(.62,1.))-.2))*step(g.y,-.13)*step(.1,abs(g.x))*(K==2?.35:1.);float bl=smoothstep(.24,.05,length(vec2(abs(g.x)-.35,g.y+.12)))+smoothstep(.16,.03,length(g.xy+vec2(0,.14)));a=mix(a,a*(K==0?vec3(.8,.75,.85):vec3(1.25,.72,.62)),bl*.55);a*=mix(1.,K==0?.5:.72,smoothstep(.2,.07,length(vec2(abs(g.x)-.24,g.y-.09))));}
   else if(m==2.){a=vec3(.72,.66,.55);sp=.0;al=0.;}
   else if(m==3.){float f=fur(p*1.3);a=K==0?vec3(.018,.015,.018):K==1?mix(vec3(.06,.035,.02),vec3(.34,.23,.14),f)*(p.z>.75?.75:1.):K==2?mix(vec3(.05,.022,.012),vec3(.2,.09,.04),f):mix(vec3(.22,.21,.2),vec3(.6,.58,.54),f);sp=.3;gl=14.;}
   else if(m==4.){a=(K==3?vec3(.02,.03,.055):vec3(.018,.015,.017))*(.8+.5*mot);sp=.06;gl=8.;}
   else if(m==5.){a=(K==4?vec3(.42,.34,.21):vec3(.55,.51,.44))*(.6+.6*mot);if(K==4)a*=mix(1.,.45,smoothstep(.55,.7,fb(p.xy*3.+4.)));sp=.04;}
   else if(m==6.){a=K==0?vec3(.34,.09,.09):K==2?vec3(.42,.06,.07):vec3(.4,.17,.13);sp=.35;gl=30.;}else if(m==7.){a=vec3(.8,.74,.58);sp=.6;gl=40.;}
   else if(m==8.){a=vec3(.42,.012,.016);sp=.4;gl=18.;}else if(m==9.){a=vec3(.55,.36,.1);sp=1.6;gl=26.;}else{a=vec3(.012,.01,.01);sp=.9;gl=30.;}
   vec3 wr=m==1.||m==6.?smoothstep(vec3(-.3,-.1,-.04),vec3(1.08),vec3(df)):vec3(max(df,0.));float rim=pow(1.-max(dot(N,V),0.),3.)*max(0.,dot(N,normalize(vec3(.9,.25,-.35))));
   col=a*(wr*vec3(1.55,1.22,.86)*mix(vec3(.1,.055,.045),vec3(1.),sh)+vec3(.075,.065,.075)*ao*(.6+.4*N.y)+vec3(.3,.42,.7)*rim*2.2);col+=sp*pow(max(dot(reflect(-L,N),V),0.),gl)*sh*vec3(1.,.9,.75)*.5;col*=.45+.55*ao;}
  col*=.88+.24*bs;col=mix(col,col*vec3(1.08,.95,.72),.5);
  vec2 g=vUv*vec2(26.,34.)+fb(vUv*8.)*2.5,i=floor(g);float a1=9.,a2=9.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 c=i+vec2(x,y);float k=length(c+vec2(h12x(c),h12x(c+7.))-g);if(k<a1){a2=a1;a1=k;}else a2=min(a2,k);}
  col*=mix(.72,1.,smoothstep(.0,.045,a2-a1));gl_FragColor=vec4(col,al);}`.replace(/h12x/g,'h');
/** paint all portraits once; returns {tex, eyes:[x,y,x,y], r} per family member */
export function paint(r){const m=new T.ShaderMaterial({vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:frag,uniforms:{K:{value:0},turn:{value:0}},depthTest:false,depthWrite:false,blending:T.NoBlending}),q=new FullScreenQuad(m);
 const out=FAMILY.map((f,i)=>{const t=new T.WebGLRenderTarget(480,640,{type:T.HalfFloatType,depthBuffer:false,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,anisotropy:4});m.uniforms.K.value=i;m.uniforms.turn.value=f.turn;r.setRenderTarget(t);q.render(r);
  const c=Math.cos(f.turn),s=Math.sin(f.turn),eyes=[-1,1].map(k=>{const x=k*EYE[0],z=EYE[2],X=c*x+s*z,Z=-s*x+c*z,w=CAM-Z-ER;return new T.Vector3(.5+.5*X/(w*F*.75),.5+.5*(EYE[1]-CY)/(w*F),ER*.5/(w*F))});return{...f,tex:t.texture,eyes}});
 r.setRenderTarget(null);q.dispose();m.dispose();return out}
/** canvas material whose painted eyes follow a point and blink */
export function canvasOf(f){const u={look:{value:new T.Vector2()},shut:{value:0},e0:{value:f.eyes[0]},e1:{value:f.eyes[1]},iris:{value:new T.Color(f.iris)},lid:{value:new T.Color(f.lid)},glow:{value:f.glow},t:U.t},m=new T.MeshStandardMaterial({map:f.tex,roughness:.5});
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.fragmentShader='uniform vec2 look;uniform float shut,glow,t;uniform vec3 e0,e1,iris,lid;vec3 eyeGlow;\n'+s.fragmentShader.replace('#include <map_fragment>',`vec4 pt=texture2D(map,vMapUv);vec3 pc=pt.rgb;eyeGlow=vec3(0.);float mask=1.-pt.a;for(int i=0;i<2;i++){vec3 e=i==0?e0:e1;vec2 q=(vMapUv-e.xy)*vec2(.75,1.)/e.z;if(length(q)>1.35)continue;vec2 k=q-look*.42;float r=length(k),ir=smoothstep(.6,.52,r);float ray=.7+.5*sin(atan(k.y,k.x)*22.)*.5;vec3 c=pc*mix(1.,.55,smoothstep(.5,1.1,length(q)));c=mix(c,iris*(.25+.75*smoothstep(.1,.55,r))*ray,ir);c=mix(c,vec3(.004),smoothstep(.27,.22,r));c+=vec3(.9)*smoothstep(.13,.06,length(k-vec2(-.2,.22)));pc=mix(pc,mix(c,lid*.35,shut),mask);eyeGlow+=iris*ir*smoothstep(.2,.4,r)*mask*glow*(1.-shut);}diffuseColor.rgb*=pc;`).replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=eyeGlow*.55+diffuseColor.rgb*.12;')};m.customProgramCacheKey=()=>'portrait';m.userData=u;return m}

/* ---------- statues: a sculpted head and a robed body, scanned from all sides into real geometry ---------- */
const RM=3.4,scan=SCULPT+`uniform int BODY;uniform vec2 yr;
 float bodyR(float y,float a){float d=-y;if(K==2){float r=mix(1.02,.6,smoothstep(1.7,3.5,d));r=mix(r,1.25,smoothstep(3.5,4.7,d));r=mix(r,2.35,smoothstep(4.6,10.8,d));return r+smoothstep(3.8,6.,d)*(.09*sin(a*11.+sin(d*.7))+.045*sin(a*23.+d*.5));}
  float r=mix(1.35,1.12,smoothstep(1.7,3.2,d));r=mix(r,1.85,smoothstep(3.2,10.8,d));r+=smoothstep(1.9,4.,d)*(.08*sin(a*9.+sin(d*.6)*1.3)+.04*sin(a*21.));return r-.3*smoothstep(.42,.3,abs(a))*smoothstep(2.,2.8,d);}
 vec2 solid(vec3 p){if(BODY==0)return mn(head(p),vec2(cap(p,vec3(0,-.5,-.1),vec3(0,-1.5,-.2),K==2?.24:.33,K==2?.3:.42),1.));
  vec3 q=vec3(abs(p.x),p.yz);float t=sm(el(p-vec3(0,-1.92,-.1),vec3(K==2?1.02:1.36,.95,.7)),length(q-vec3(K==2?.8:1.06,-1.45,-.1))-.34,.35);
  float a=atan(p.x,p.z),b=max((length(p.xz*vec2(.9,1.18))-bodyR(p.y,a))*.6,p.y+1.75);t=sm(t,b,.3);vec2 g=vec2(9.);
  if(K==0){float aa=atan(q.x,p.z+.15),R=.52+(p.y+1.05)*.45,o=max(abs(length(vec2(p.x,p.z+.15))-R)-.03,max(p.y+.28-.42*smoothstep(1.,2.2,aa),-1.4-p.y));g=mn(g,vec2(max(o,.8-aa)*.7,length(vec2(p.x,p.z+.15))<R?8.:4.));g=mn(g,vec2(max(el(p-vec3(0,-1.6,.42),vec3(.5,.7,.35)),abs(p.x)-.12-max(0.,-.95-p.y)*.14)+.012*sin(p.y*30.),5.));}
  else{g=mn(g,vec2(max(el(p-vec3(0,-1.02,-.1),vec3(.42,.22,.44)),-(p.y+1.25))+.014*sin(atan(p.x,p.z)*30.),5.));g=mn(g,vec2(el(p-vec3(0,-1.2,.5),vec3(.1,.13,.08)),9.));}
  return vec2(min(t,g.x),t<g.x?4.:g.y);}
 uniform int PAINT;uniform vec3 robe;
 vec3 paintOf(vec3 p,float m){float mot=fb(p.xy*7.+p.z*3.);vec3 a=K==0?vec3(.62,.5,.45):K==2?vec3(.66,.5,.44):vec3(.52,.29,.2);if(m<1.5)return a*(.72+.5*mot)*mix(1.,K==0?.45:.7,smoothstep(.2,.07,length(vec2(abs(p.x)-.24,p.y-.09))*step(0.,p.z)+step(p.z,0.)));if(m<2.5)return vec3(.72,.66,.55);if(m<3.5){float f=fur(p*1.3);return K==0?vec3(.02,.017,.022):K==1?mix(vec3(.08,.048,.028),vec3(.42,.29,.18),f)*(p.z>.75?.75:1.):K==2?mix(vec3(.07,.03,.016),vec3(.26,.12,.05),f):mix(vec3(.22,.21,.2),vec3(.6,.58,.54),f);}if(m<4.5)return(BODY==1?robe:K==3?vec3(.03,.045,.08):vec3(.03,.026,.03))*(.7+.6*mot);if(m<5.5)return(K==4?vec3(.46,.38,.24):vec3(.6,.56,.48))*(.6+.6*mot);if(m<6.5)return K==0?vec3(.34,.09,.09):vec3(.42,.08,.08);if(m<7.5)return vec3(.8,.74,.58);if(m<8.5)return vec3(.5,.014,.018);if(m<9.5)return vec3(.55,.36,.1);return vec3(.012,.01,.01);}
 void main(){float a=(vUv.x-.5)*6.2831853,y=mix(yr.x,yr.y,vUv.y);vec3 d=-vec3(sin(a),0.,cos(a)),o=-d*${RM.toFixed(1)}+vec3(0,y,0);float t=.2;vec2 h=vec2(1.);for(int i=0;i<130;i++){h=solid(o+d*t);if(h.x<.002||t>${RM.toFixed(1)})break;t+=h.x*.6;}
  float hit=step(t,${(RM-.02).toFixed(2)}),r=(1.-t/${RM.toFixed(1)})*hit;vec3 p=o+d*t;if(PAINT==1){gl_FragColor=vec4(sqrt(paintOf(p,floor(h.y+.5))),1.);return;}float ao=clamp(.25+solid(p-d*.14).x*3.4+solid(p-d*.4).x*.7,0.,1.);gl_FragColor=vec4(floor(r*255.)/255.,fract(r*255.),ao,hit);}`;
/** returns {head, body} geometries for family member k (0 or 2), y up, about 12 units tall */
export function statue(r,k){const m=new T.ShaderMaterial({vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:scan,uniforms:{K:{value:k},turn:{value:0},BODY:{value:0},PAINT:{value:0},robe:{value:new T.Vector3()},yr:{value:new T.Vector2()}},depthTest:false,depthWrite:false,blending:T.NoBlending}),q=new FullScreenQuad(m),out={};
 for(const[n,b,w,h,y0,y1]of[['head',0,220,200,-1.45,1.32],['body',1,200,190,-10.8,.2]]){const t=new T.WebGLRenderTarget(w,h,{depthBuffer:false}),d=new Uint8Array(w*h*4);m.uniforms.BODY.value=b;m.uniforms.yr.value.set(y0,y1);r.setRenderTarget(t);q.render(r);r.readRenderTargetPixels(t,0,0,w,h,d);t.dispose();
  const P=[],C=[],V=[],I=[];for(let j=0;j<h;j++)for(let i=0;i<=w;i++){const o=(j*w+i%w)*4,R=(d[o]+d[o+1]/255)/255*RM,a=((i%w+.5)/w-.5)*Math.PI*2,g=.25+.75*d[o+2]/255;P.push(Math.sin(a)*R,y0+(j+.5)/h*(y1-y0),Math.cos(a)*R);C.push(g,g,g);V.push(i/w*4,j/h*(b?6:2))}
  const ok=(i,j)=>d[(j*w+i%w)*4+3]>128,W=w+1;for(let j=0;j<h-1;j++)for(let i=0;i<w;i++)if(ok(i,j)&&ok(i+1,j)&&ok(i,j+1)&&ok(i+1,j+1)){const a=j*W+i;I.push(a,a+1,a+W,a+1,a+W+1,a+W)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('color',new T.Float32BufferAttribute(C,3));g.setAttribute('uv',new T.Float32BufferAttribute(V,2));g.setIndex(I);g.computeVertexNormals();const N=g.attributes.normal;for(let j=0;j<h;j++){const a=j*W,c=a+w,x=N.getX(a)+N.getX(c),y=N.getY(a)+N.getY(c),z=N.getZ(a)+N.getZ(c),l=Math.hypot(x,y,z)||1;for(const e of[a,c])N.setXYZ(e,x/l,y/l,z/l)}out[n]=g}
 r.setRenderTarget(null);q.dispose();m.dispose();return out}
/** a walking member of the family (k = 0 to 4): one coloured geometry, feet at 0, about 12 units tall. n = detail, robe = colour of the clothes */
export function figure(r,k,{n=1,robe=[.03,.026,.03],big=1.25}={}){const m=new T.ShaderMaterial({vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:scan,uniforms:{K:{value:k},turn:{value:0},noEar:{value:1},BODY:{value:0},PAINT:{value:0},robe:{value:new T.Vector3(...robe)},yr:{value:new T.Vector2()}},depthTest:false,depthWrite:false,blending:T.NoBlending}),q=new FullScreenQuad(m),P=[],C=[],I=[];
 for(const[b,w,h,y0,y1]of[[1,Math.round(30*n),Math.round(26*n),-10.8,.2],[0,Math.round(44*n),Math.round(36*n),-1.3,1.36]]){const t=new T.WebGLRenderTarget(w,h,{depthBuffer:false}),d=new Uint8Array(w*h*4),c=new Uint8Array(w*h*4),base=P.length/3;m.uniforms.BODY.value=b;m.uniforms.yr.value.set(y0,y1);for(const[f,a]of[[0,d],[1,c]]){m.uniforms.PAINT.value=f;r.setRenderTarget(t);q.render(r);r.readRenderTargetPixels(t,0,0,w,h,a)}t.dispose();
  const s=b?1:big;for(let j=0;j<h;j++)for(let i=0;i<w;i++){const o=(j*w+i)*4,R=(d[o]+d[o+1]/255)/255*RM,a=((i+.5)/w-.5)*Math.PI*2,g=.3+.7*d[o+2]/255,y=y0+(j+.5)/h*(y1-y0);P.push(Math.sin(a)*R*s,10.8+(b?y:-.55+(y+.55)*s),Math.cos(a)*R*s);for(let e=0;e<3;e++)C.push((c[o+e]/255)**2*g)}
  const ok=(i,j)=>d[(j*w+i%w)*4+3]>128;for(let j=0;j<h-1;j++)for(let i=0;i<w;i++){const e=(i+1)%w;if(ok(i,j)&&ok(e,j)&&ok(i,j+1)&&ok(e,j+1)){const a=base+j*w+i,x=base+j*w+e;I.push(a,x,a+w,x,x+w,a+w)}}
  for(let j=h-1;j>0;j--)if([...Array(w).keys()].every(i=>ok(i,j))){const v=P.length/3,o=(base+j*w)*3;P.push(0,P[o+1]+(b?.05:.03),0);C.push(C[o],C[o+1],C[o+2]);for(let i=0;i<w;i++)I.push(base+j*w+i,base+j*w+(i+1)%w,v);break}/* close the top */}
 r.setRenderTarget(null);q.dispose();m.dispose();const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('color',new T.Float32BufferAttribute(C,3));g.setIndex(I);g.computeVertexNormals();g.eyes=[-1,1].map(e=>[e*EYE[0]*big,10.8-.55+(EYE[1]+.55)*big,(EYE[2]+ER*.72)*big]);return g}
export const eyeAt=EYE;
