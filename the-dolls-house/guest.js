// The dolls: how they sit on their shelf, and how they stand there when you look up again. They never move while you look, so every step is one pose; only their eyes are always on you.
import {actor,crowd,cloth,CAST} from '../shared/people.js';
import {plant} from '../shared/gait.js';
import {T,V,here,unpack,inRoom,std,clamp} from './look.js';
const S=Math.sin,C=Math.cos;
/** x = swings back (+) or to the front (-), z = away from the body, fx = bends the elbow (-), y = turns the arm, h = the hand */
const arm=(q,s,x,z,fx=-.15,fz=0,h=0,y=0)=>{const g=s==='L'?1:-1;q.set('arm'+s,x,g*y,g*z);q.set('fore'+s,fx,0,g*fz);q.set('hand'+s,h,0,0)};
/** one foot in front of the other, stiff as a doll. g = which side goes first */
const stride=(q,g,f,w=.03,up=-.12)=>{q.up+=up;const a=[f,w,0,0,.10],b=[-f*.9,w,.28,0,.16];plant(q,g>0?[a,b]:[b,a])};
const other=s=>s==='L'?'R':'L';
/** the two sisters */
const girl=(q,s,g)=>{const A=g>0?'L':'R',B=other(A);switch(s){
 case 0:/* sits on the bench with her hands in her lap */q.up=0;q.set('hips',-.06,0,0);q.set('spine',.05,0,0);q.set('chest',.03,0,0);q.set('head',.10,0,g*.10);for(const[c,k]of[['L',1],['R',-1]]){/* dolls do not bend their knees */q.set('leg'+c,-1.48,0,k*.13);q.set('shin'+c,.04,0,0);q.set('foot'+c,-.12,0,k*.1);arm(q,c,-.50,.10,-.50,-.25,.1)}q.set('front',-1.42,0,0);q.set('tailL',-1.15,0,.30);q.set('tailR',-1.15,0,-.30);q.set('back',.55,0,0);return;
 case 'still':/* she has been standing in that doorway for a long time */q.set('spine',.10,0,0);q.set('chest',.12,0,0);q.set('neck',.16,0,0);q.set('head',.42,0,g*.12);arm(q,'L',-.10,.03,-.06);arm(q,'R',-.10,.03,-.06);return stride(q,g,.0,.02,-.02);
 case 1:/* stands there, feet together */q.set('head',.04,0,g*.16);arm(q,'L',.03,.05,-.10);arm(q,'R',.03,.05,-.10);return stride(q,g,.01,.02,-.02);
 case 2:q.set('hips',0,g*.10,0);q.set('spine',.03,-g*.08,g*.03);q.set('head',.02,0,-g*.30);arm(q,A,.30,.06,-.16);arm(q,B,-.34,.06,-.20);return stride(q,g,.13);
 case 3:q.set('hips',.02,-g*.14,0);q.set('spine',.08,g*.10,-g*.06);q.set('chest',.06,g*.06,-g*.06);q.set('head',.02,0,g*.42);arm(q,A,-1.05,.10,-.30,0,-.35);arm(q,B,.26,.12,-.12);return stride(q,-g,.15);
 case 4:q.set('hips',.05,g*.10,0);q.set('spine',.12,0,g*.08);q.set('chest',.10,-g*.06,g*.08);q.set('head',-.02,0,-g*.50);arm(q,'L',-1.32,.18,-.22,-.06,-.50);arm(q,'R',-1.20,.18,-.34,-.06,-.42);return stride(q,g,.14);
 case 5:q.set('hips',.10,0,0);q.set('spine',.18,0,-g*.05);q.set('chest',.16,0,-g*.05);q.set('head',-.05,0,g*.28);arm(q,'L',-1.55,.34,-.24,-.16,-.55);arm(q,'R',-1.58,.34,-.20,-.16,-.58);return stride(q,-g,.12);
 default:q.set('hips',.12,0,0);q.set('spine',.20,0,0);q.set('chest',.18,0,0);q.set('head',-.05,0,-g*.14);arm(q,'L',-1.75,.48,-.30,-.30,-.65);arm(q,'R',-1.75,.48,-.30,-.30,-.65);return stride(q,g,.10)}};
/** puts the lowest of these points on the floor */
const land=(q,pts)=>{q.solve();let m=9;for(const[b,x,y,z]of pts){const p=q.piv[q.id[b]];m=Math.min(m,q.at(b,p[0]+x,p[1]+y,p[2]+z,Q).y)}q.up-=m*10};
/** the baby: on hands and knees, until it is close enough to pull itself up */
const crawl=(q,s,g)=>{const A=g>0?'L':'R',B=other(A),all=(L,sw,lift=0)=>{q.set('hips',L,0,g*.06);q.set('spine',.03,g*.05,0);q.set('chest',.02,-g*.05,0);q.set('neck',-.42,0,0);for(const[c,k]of[[A,1],[B,-1]]){const e=c==='L'?1:-1;q.set('leg'+c,-L-.02+sw*k,0,e*.16);q.set('shin'+c,1.52-sw*k*.6,0,0);q.set('foot'+c,.55,0,0);arm(q,c,-L-.06-sw*k*1.1,.14,-.10,0,.95)}if(lift)arm(q,A,-L-1.15,.20,-.25,0,-.3);land(q,[['handL',0,-.05,0],['handR',0,-.05,0],['shinL',0,0,.05],['shinR',0,0,.05],['footL',0,-.02,.09],['footR',0,-.02,.09]])};switch(s){
 case 0:q.set('hips',-.04,0,0);q.set('spine',.10,0,0);q.set('chest',.06,0,0);q.set('head',.16,0,g*.14);for(const[c,k]of[['L',1],['R',-1]]){q.set('leg'+c,-1.50,k*.25,k*.36);q.set('shin'+c,.42,0,0);q.set('foot'+c,-.15,0,0);arm(q,c,-.62,.16,-.50,-.2,.2)}return;
 case 1:return all(1.25,.16);case 2:return all(1.28,-.34);case 3:return all(1.24,.36);case 4:return all(1.06,-.20,1);
 case 5:q.set('hips',.08,0,0);q.set('spine',.10,0,g*.06);q.set('chest',.06,0,g*.05);arm(q,A,-2.30,.20,-.20,0,-.3);arm(q,B,-1.35,.28,-.35,0,-.4);return stride(q,g,.07,.05,-.12);
 default:q.set('hips',.12,0,0);q.set('spine',.14,0,0);q.set('chest',.10,0,0);/* it wants to be picked up */arm(q,'L',-2.35,-.15,-.25,-.05,-.4);arm(q,'R',-2.28,-.18,-.25,-.05,-.4);return stride(q,-g,.05,.06,-.10)}};
/** Giggles: everything he does is a little too much */
const fool=(q,s,g)=>{const A=g>0?'L':'R',B=other(A);q.set('hat',.08,0,g*.12);switch(s){
 case 0:/* in his box, like a jack that has not jumped yet. His legs are in the spring */q.set('hips',.04,0,0);q.set('spine',.26,0,0);q.set('chest',.26,0,0);q.set('head',.34,0,g*.10);arm(q,'L',-.62,.16,-1.55,-.95,.2);arm(q,'R',-.62,.16,-1.55,-.95,.2);return;
 case 1:/* a hand on his hip */q.set('hips',0,g*.18,g*.08);q.set('spine',-.04,-g*.08,-g*.08);q.set('chest',-.04,-g*.10,-g*.05);q.set('head',0,0,g*.34);arm(q,A,.45,.62,-1.35,1.5,.2);arm(q,B,.05,.12,-.20);return stride(q,g,.06,.04,-.05);
 case 2:/* he takes a bow, and looks at you all the while */q.set('hips',.50,0,0);q.set('spine',.38,0,0);q.set('chest',.28,-g*.10,0);q.set('head',0,0,g*.16);arm(q,A,-.10,.16,-1.55,-1.05,.2);arm(q,B,.95,.95,-.15,0,-.3);return stride(q,-g,.20,.04,-.35);
 case 3:/* on tiptoe */q.set('hips',.06,-g*.10,0);q.set('spine',.10,g*.06,g*.05);q.set('chest',.06,0,g*.05);q.set('head',0,0,-g*.40);arm(q,'L',-.25,1.18,-.55,-.1,-.55);arm(q,'R',-.25,1.18,-.55,-.1,-.55);q.up=.10;plant(q,g>0?[[.24,.02,.62,.10,.1],[-.10,.03,.55,0,.2]]:[[-.10,.03,.55,0,.2],[.24,.02,.62,.10,.1]]);return;
 case 4:/* both hands to his mouth, giggling */q.set('hips',.06,0,0);q.set('spine',.16,0,-g*.08);q.set('chest',.16,0,-g*.08);q.set('head',0,0,g*.46);arm(q,'L',-.92,.20,-1.95,-.62,.1);arm(q,'R',-.98,.20,-1.95,-.62,.1);return stride(q,g,.12);
 case 5:q.set('hips',.16,0,0);q.set('spine',.26,0,g*.06);q.set('chest',.20,0,g*.06);q.set('head',0,0,-g*.30);arm(q,A,-1.75,.25,-.15,-.05,-.45);arm(q,B,-1.25,.85,-.60,0,-.5);return stride(q,-g,.22,.05,-.30);
 default:q.set('hips',.16,0,0);q.set('spine',.24,0,0);q.set('chest',.18,0,0);q.set('head',0,0,g*.12);arm(q,'L',-1.55,.86,-.62,-.25,-.55);arm(q,'R',-1.55,.86,-.62,-.25,-.55);return stride(q,g,.16,.05,-.25)}};
/** the Corporal: wood does not bend, so he bows with everything at once */
const march=(q,s,g)=>{const A=g>0?'L':'R',B=other(A),salute=()=>{arm(q,'R',-1.25,.62,-2.15,-.75,.1);arm(q,'L',.02,.05,-.05)};switch(s){
 case 0:arm(q,'L',0,.05,-.04);arm(q,'R',0,.05,-.04);return stride(q,g,.0,.0,0);
 case 1:q.set('head',0,0,g*.06);salute();return stride(q,g,.01,0,0);
 case 2:case 3:{const a=s===2?A:B,b=other(a),e=a==='L'?1:-1;q.set('hips',-.05,-e*.08,0);q.set('head',0,0,-e*.10);arm(q,b,-1.05,.06,-.10);arm(q,a,.55,.06,-.05);q.set('leg'+a,-1.02,0,0);q.set('shin'+a,.05,0,0);q.set('foot'+a,.25,0,0);q.solve();plant(q,a==='L'?[null,[0,0,0,0,.05]]:[[0,0,0,0,.05],null]);return}
 case 4:q.set('hips',.06,0,g*.05);q.set('head',0,0,g*.20);arm(q,'L',-1.35,.10,-.12);arm(q,'R',-1.35,.10,-.12);return stride(q,g,.10,.02,-.03);
 case 5:q.set('hips',.20,0,-g*.04);q.set('spine',.05,0,0);q.set('head',0,0,-g*.14);arm(q,'L',-1.85,.20,-.15);arm(q,'R',-1.62,.20,-.15);return stride(q,-g,.15,.02,-.08);
 default:q.set('hips',.30,0,0);q.set('spine',.06,0,0);q.set('head',0,0,g*.08);arm(q,'L',-1.95,.42,-.25);arm(q,'R',-1.95,.42,-.25);return stride(q,g,.18,.02,-.12)}};
/** Mr. Button: he only wants a hug */
const hug=(q,s,g)=>{const A=g>0?'L':'R',B=other(A),both=(x,z,fx,fz=0)=>{arm(q,'L',x,z,fx,fz);arm(q,'R',x,z,fx,fz)};switch(s){
 case 0:q.set('hips',-.10,0,0);q.set('spine',.10,0,0);q.set('head',.22,0,g*.16);both(-.30,.12,-.25);for(const[c,k]of[['L',1],['R',-1]]){q.set('leg'+c,-1.42,k*.18,k*.16);q.set('shin'+c,.30,0,0);q.set('foot'+c,-.05,0,0)}return;
 case 1:q.set('head',.05,0,g*.22);both(.02,.14,-.10);return stride(q,g,.02,.02,-.05);
 case 2:q.set('hips',0,g*.16,-g*.12);q.set('spine',0,-g*.06,g*.06);q.set('head',0,0,g*.30);arm(q,A,-.55,.30,-.25);arm(q,B,.35,.25,-.20);return stride(q,g,.13,.05,-.10);
 case 3:q.set('hips',0,-g*.16,g*.13);q.set('spine',.04,g*.08,-g*.06);q.set('head',0,0,-g*.34);arm(q,B,-1.10,.35,-.30);arm(q,A,.25,.30,-.20);return stride(q,-g,.13,.05,-.10);
 case 4:/* he waves */q.set('hips',.03,0,g*.10);q.set('spine',.06,0,-g*.06);q.set('head',0,0,g*.42);arm(q,A,-2.75,.35,-.15);arm(q,B,-.40,.40,-.30);return stride(q,g,.11,.05,-.10);
 case 5:q.set('hips',.08,0,0);q.set('spine',.14,0,-g*.05);q.set('chest',.06,0,0);q.set('head',0,0,-g*.26);both(-1.45,1.00,-.35,-.1);return stride(q,-g,.12,.05,-.12);
 default:q.set('hips',.14,0,0);q.set('spine',.18,0,0);q.set('chest',.08,0,0);q.set('head',0,0,g*.12);both(-1.50,.85,-.75,-.35);return stride(q,g,.10,.05,-.12)}};
/** k = size, seat = what it sits on, neck = how far the head can turn up, jaw = how far the mouth is open, per step, grab = how close it is when it has you */
export const WHO={clara:{pose:girl,k:1.12,seat:.45},twin:{pose:(q,s,g)=>girl(q,s||'still',g),k:1.12,seat:null},baby:{pose:crawl,k:1.30,seat:0,neck:1.75,grab:.40},jester:{pose:fool,k:.94,seat:.25,grab:.50,jaw:[0,0,.08,.14,.20,.34,.62]},soldier:{pose:march,k:1.06,seat:null,grab:.48,jaw:[0,0,0,.05,.12,.34,.55]},bear:{pose:hug,k:1.14,seat:.36,grab:.56,fur:8}};
for(const k in WHO)CAST[k]??={glow:'#ffb070'};
/** the glaze: one picture, glass eyes that follow you, and a jaw that can drop. uEye = where the eyes look (from the head), uE = the eyes, uJ = jaw, uLid = how far the lids are down */
function glaze(map,X,u){const m=std({map,roughness:.30,side:T.DoubleSide});u.uEye??={value:V(0,0,1)};u.uLid??={value:0};u.uJ??={value:0};u.uJp??={value:V(...X.jaw)};u.uTone??={value:new T.Color(.6,.45,.38)};m.defines={USE_UV:''};
 m.onBeforeCompile=q=>{Object.assign(q.uniforms,u);q.vertexShader='attribute vec4 aC,aD;varying vec4 vC;varying vec3 vE;varying float vG;uniform float uJ;uniform vec3 uJp;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvC=aC;vE=aD.xyz*2.-1.;vG=aD.w;{float a=uJ*aC.g;vec3 d=transformed-uJp;transformed=uJp+vec3(d.x,d.y*cos(a)-d.z*sin(a),d.y*sin(a)+d.z*cos(a));}');
  q.fragmentShader='varying vec4 vC;varying vec3 vE;varying float vG;uniform vec3 uEye,uTone;uniform float uLid;float lidK;\n'+q.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   float raw=max(step(.75,vC.b),gl_FrontFacing?0.:1.)*(1.-step(.5,vG)),lead=step(.3,vC.b)*(1.-step(.75,vC.b));if(raw>.5)diffuseColor.rgb=vec3(.46,.42,.37);if(lead>.5)diffuseColor.rgb=vec3(.07);lidK=0.;
   if(vG>.5){vec3 d=normalize(vE);float a=acos(clamp(dot(d,uEye),-1.,1.));vec3 x=normalize(cross(vec3(0.,1.,0.),uEye)),y=cross(uEye,x);float t=atan(dot(d,y),dot(d,x)),w=fwidth(a)*1.2;
    vec3 white=vec3(.60,.56,.51)*(1.-.35*smoothstep(.55,1.2,a)),ir=mix(vec3(.030,.085,.15),vec3(.16,.36,.52),smoothstep(.16,.46,a)*(.55+.45*sin(t*26.+3.*sin(t*7.))));ir=mix(ir,vec3(.008,.014,.022),smoothstep(.45,.52,a));diffuseColor.rgb=mix(mix(vec3(.003),ir,smoothstep(.20-w,.20+w,a)),white,smoothstep(.525-w,.525+w,a));
    /* the lid: part of the same ball */float l=mix(1.3,-.55,uLid);lidK=smoothstep(l-.02,l+.02,d.y*1.2);diffuseColor.rgb=mix(diffuseColor.rgb,uTone*(1.-.5*smoothstep(.10,.0,d.y*1.2-l)),lidK);}`)
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=vG>.5?mix(.06,.34,lidK):raw>.5?.9:roughness;').replace('#include <aomap_fragment>','reflectedLight.indirectDiffuse*=vC.r;reflectedLight.indirectSpecular*=vC.r*vC.r;reflectedLight.directDiffuse*=mix(.30,1.,vC.r)*(raw>.5?.35+.65*vC.r:1.);reflectedLight.directSpecular*=smoothstep(.15,.6,vC.r);')};m.customProgramCacheKey=()=>'glaze';return inRoom(m,u)}
/** fur: the same figure drawn a few times, every time a little thicker and with less of it left. Only where the tailor said it is plush */
function plush(m,n,len){const old=m.onBeforeCompile,key=m.customProgramCacheKey();m.onBeforeCompile=(q,r)=>{old.call(m,q,r);q.vertexShader='varying float vSh;\n'+q.vertexShader.replace('vec3 transformed=(bM*vec4(position,1.)).xyz;',`float fu=step(.93,aM.x)*step(aM.x,.97);vSh=fu*float(gl_InstanceID)/${(n-1).toFixed(1)};/* worn away around the eyes */vSh*=mix(.22,1.,smoothstep(.028,.052,min(distance(position,vec3(-.043,.703,.091)),distance(position,vec3(.043,.703,.091)))));vec3 transformed=(bM*vec4(position+normal*vSh*${len.toFixed(4)},1.)).xyz;transformed.y-=vSh*vSh*${(len*.55).toFixed(4)};`);
 q.fragmentShader='varying float vSh;\n'+q.fragmentShader.replace('{vec3 k=vC.rgb;k*=k;',`if(vSh>0.){/* locks, and in them hairs */float a=n3(vO*vec3(95.,70.,95.)),b=n3(vO*vec3(260.,170.,260.)),c=a*.55+b*.45;/* on the edge you look along them */float nv=abs(dot(normalize(vNormal),normalize(vViewPosition)));if(c<.26+.52*vSh+.34*smoothstep(.55,.0,nv)*vSh)discard;}{vec3 k=vC.rgb;k*=k*(.50+.95*vSh);`)};m.customProgramCacheKey=()=>key+'plush';return m}
const M4=new T.Matrix4(),B4=new T.Matrix4(),Q=V(0,0,0);
/** one doll, and its small twin in the attic. F = the heads, map = the paint of the face */
export async function doll(k,F,{K}={}){const D=await unpack(here(`cast/${k}.bin`)),W=WHO[k],a=actor(D,k,W.fur||1),q=a.pose,o=a.mesh,uR={value:new T.Matrix4()},X=F?.extra[k];o.castShadow=o.receiveShadow=false;inRoom(a.mat,{uR});if(W.fur)plush(a.mat,W.fur,.030);const g=new T.Group(),me={k,q,o,g,W,uR,step:0,side:1,x:0,z:0,dir:0,face:null,at:V(0,0,0)};g.add(o);
 if(X){const map=await new T.TextureLoader().loadAsync(here(`cast/${k}.webp`));map.colorSpace=T.SRGBColorSpace;map.flipY=false;map.anisotropy=4;me.u={uR:{value:new T.Matrix4()}};me.face=new T.Mesh(F.geo[k],glaze(map,X,me.u));me.face.matrixAutoUpdate=false;me.face.frustumCulled=false;g.add(me.face)}
 // the small twin in the attic: the same bones and the same light, far fewer triangles
 const twin=me.twin=new T.Group(),mu={uR,uK:{get value(){return 2.1*(K?.value??1)}}},tm=inRoom(cloth(a.map,CAST[k].glow),mu),tw=crowd(D.geo[k],a.map,tm,1,false);tw.light(true);tw.castShadow=tw.receiveShadow=false;twin.add(tw);if(me.face){me.small=new T.Mesh(F.geo[k+'-s']||F.geo[k],glaze(me.face.material.map,X,{...me.u,uK:mu.uK}));me.small.matrixAutoUpdate=false;me.small.frustumCulled=false;twin.add(me.small)}
 me.twinAt=()=>{tw.count=0;const big=1.30;tw.put(me.x,me.y*1,me.z,me.dir,W.k*big,0);tw.flush();if(me.small){M4.copy(me.face.matrix);/* larger than life, from the feet up */B4.makeTranslation(me.x,me.y,me.z).multiply(new T.Matrix4().makeScale(big,big,big)).multiply(new T.Matrix4().makeTranslation(-me.x,-me.y,-me.z));me.small.matrix.multiplyMatrices(B4,M4);me.small.matrixWorldNeedsUpdate=true}};
 /** puts the doll somewhere in one of its poses; eye = where you are */
 me.set=(x,z,dir,s,side,eye,y=0)=>{Object.assign(me,{x,y,z,dir,step:s,side});q.reset();W.pose(q,s,side);const h=q.piv[q.id.head],K=W.k;if(!s&&W.seat!==null)q.up=(W.seat/K+.075-q.piv[0][1])*10;if(W.jaw&&!X)q.set('jaw',W.jaw[s],0,0);q.solve();
  /* the head turns to you, whatever the body does */{const p=q.at('head',...h,Q).multiplyScalar(K),c=C(dir),n=S(dir),wx=x+p.x*c+p.z*n,wz=z-p.x*n+p.z*c,dx=eye.x-wx,dz=eye.z-wz,yaw=Math.atan2(dx*c-dz*n,dx*n+dz*c),far=Math.hypot(dx,dz),pitch=-Math.atan2(eye.y-(y+p.y+.06),far);const e=q.e,i=q.id,lean=e[i.hips*3]+e[i.spine*3]+e[i.chest*3]+e[i.neck*3],turn=e[i.hips*3+1]+e[i.spine*3+1]+e[i.chest*3+1];if(s){q.e[i.head*3]=clamp(pitch-lean,-(W.neck||1.1),.6);q.e[i.head*3+1]=clamp(yaw-turn,-1.2,1.2)}}
  a.show(x,y,z,dir,K);if(W.fur){const M=o.instanceMatrix;for(let i=1;i<W.fur;i++){M.array.copyWithin(i*16,0,16);o.geometry.attributes.iA.array.copyWithin(i*4,0,4);o.geometry.attributes.iB.array.copyWithin(i*4,0,4)}for(const b of[M,o.geometry.attributes.iA,o.geometry.attributes.iB]){b.clearUpdateRanges();b.needsUpdate=true}o.count=W.fur}uR.value.fromArray(o.instanceMatrix.array);if(me.face){const m=q.m,j=q.id.head*12;B4.set(m[j],m[j+1],m[j+2],m[j+3],m[j+4],m[j+5],m[j+6],m[j+7],m[j+8],m[j+9],m[j+10],m[j+11],0,0,0,1);me.face.matrix.multiplyMatrices(uR.value,B4);me.u.uR.value.copy(me.face.matrix);me.u.uJ.value=W.jaw?.[s]||0;me.face.matrixWorldNeedsUpdate=true;const E=X.eyes;me.at.set((E[0][0]+E[1][0])/2,E[0][1],E[0][2]).applyMatrix4(me.face.matrix)}else q.at('head',...h,me.at).applyMatrix4(uR.value)};
 /** the eyes follow you, every frame */
 me.watch=(eye,lid=0)=>{if(!me.face)return;M4.copy(me.face.matrix).invert();const E=X.eyes;Q.copy(eye).applyMatrix4(M4);Q.x-=(E[0][0]+E[1][0])/2;Q.y-=E[0][1];Q.z-=E[0][2];Q.normalize();/* glass eyes cannot turn all the way round */const m=.62;Q.x=clamp(Q.x,-m,m);Q.y=clamp(Q.y,-.45,.45);Q.z=Math.max(Q.z,.2);me.u.uEye.value.copy(Q.normalize());me.u.uLid.value=lid};
 return me}
