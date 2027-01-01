// The family, painted. The pictures are made by tools/family; only the eyes are alive: they look, blink and glow.
import * as T from 'three';
const v=new URL(import.meta.url).search,src=f=>new URL('../lobby/img/family/'+f+v,import.meta.url).href;
/** eyes: where the middle of each eyeball is in the picture, and how big; band: the strip that eyes.jpg covers */
export const FAMILY=[
 {name:'Count Vesper',file:'vesper',iris:'#c01408',glow:1.1,eyes:[[.5675,.5764,.0299],[.4204,.5768,.0301]],band:[.3198,.5219,.6667,.6422]},
 {name:'Uncle Fang',file:'fang',iris:'#ffb400',glow:1.3,eyes:[[.6149,.5643,.0299],[.3866,.5557,.0297]],band:[.3135,.5,.7146,.6297]},
 {name:'Lady Mourne',file:'mourne',iris:'#7fb4c8',glow:.25,eyes:[[.5828,.5526,.04],[.4047,.5474,.0396]],band:[.3042,.493,.6823,.618]},
 {name:'Captain Grimsby',file:'grimsby',iris:'#4a6a48',glow:.1,eyes:[[.5697,.5275,.0347],[.415,.5315,.0351]],band:[.2891,.459,.694,.6133]},
 {name:'The Unwrapped',file:'unwrapped',iris:'#6dff9a',glow:.9,eyes:[[.5847,.55,.0353],[.4148,.5566,.0355]],band:[.3146,.4953,.6844,.6219]}];
let fam;
/** the five pictures. You get them at once; .ready tells when they can be seen */
export function paint(r){if(fam)return fam;const L=new T.TextureLoader(),all=[],get=(f,o)=>{let t;all.push(new Promise((ok,no)=>{t=L.load(src(f),x=>{r.initTexture(x);ok()},undefined,no)}));return Object.assign(t,o)};
 const lids=get('eyes.jpg',{generateMipmaps:false,minFilter:T.LinearFilter});fam=FAMILY.map((f,i)=>({...f,i,lids,tex:get(f.file+'.jpg',{colorSpace:T.SRGBColorSpace,anisotropy:4})}));fam.ready=Promise.all(all);fam.ready.catch(()=>{});return fam}
/** canvas material whose eyes follow a point and blink; userData: look, shut, iris, glow */
export function canvasOf(f){const V=(a,C)=>({value:new C(...a)}),u={look:{value:new T.Vector2()},shut:{value:0},iris:{value:new T.Color(f.iris)},glow:{value:f.glow},e0:V(f.eyes[0],T.Vector3),e1:V(f.eyes[1],T.Vector3),band:V(f.band,T.Vector4),lids:{value:f.lids},row:{value:f.i}},m=new T.MeshStandardMaterial({map:f.tex,roughness:.5});
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.fragmentShader='uniform vec2 look;uniform float shut,glow,row;uniform vec3 e0,e1,iris;uniform vec4 band;uniform sampler2D lids;vec3 eyeGlow;\n'+s.fragmentShader.replace('#include <map_fragment>',`vec3 pc=texture2D(map,vMapUv).rgb;eyeGlow=vec3(0.);vec2 b=(vMapUv-band.xy)/(band.zw-band.xy);
  if(b.x>0.&&b.x<1.&&b.y>0.&&b.y<1.){vec2 a=vec2(mix(.001,.499,b.x),(4.-row+mix(.006,.994,b.y))*.2);float ball=texture2D(lids,a+vec2(.5,0.)).g;vec3 o=pow(pc,vec3(.4545));float li=clamp(dot(o,vec3(.3333))/.62,.25,1.15);
   for(int i=0;i<2;i++){vec3 e=i==0?e0:e1;vec2 q=(vMapUv-e.xy)*vec2(.75,1.)/e.z,k=q-look*.4;if(length(q)>1.3)continue;float r=length(k),w=atan(k.y,k.x+.00001),ir=smoothstep(.5,.44,r)*ball;
    vec3 c=iris*(.3+.95*smoothstep(.46,.16,r))*(.72+.28*sin(w*23.+3.*sin(w*5.)))*(1.-.7*smoothstep(.37,.47,r))*max(0.,1.15-.55*q.y)*(1.-smoothstep(.2,.165,r));
    o=mix(o,pow(c,vec3(.625))*li+.85*exp(-dot(k-vec2(-.17,.19),k-vec2(-.17,.19))/.0042),ir);eyeGlow+=c*ir*glow*(1.-shut);}
   /* the lid comes down: above its edge you see the picture with the eyes shut */float y=(vMapUv.y-mix(e0.y,e1.y,(vMapUv.x-e0.x)/(e1.x-e0.x)))/e0.z,g=mix(1.1,-1.5,shut);o=mix(o,texture2D(lids,a).rgb,max(smoothstep(.85,1.,shut),smoothstep(g-.12,g+.12,y)*smoothstep(0.,.25,shut)));pc=pow(o,vec3(2.2));}
  diffuseColor.rgb*=pc*vec3(.95,1.08,1.32);/* candles are orange: this keeps skin the colour of skin */`).replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=eyeGlow*.55+diffuseColor.rgb*.12;')};m.customProgramCacheKey=()=>'family';m.userData=u;return m}
const at=new T.Vector3(),clamp=T.MathUtils.clamp;
/** eyelids go down or up; a blink takes a moment */
export const lids=(u,to,dt)=>{u.shut.value+=(to-u.shut.value)*(1-Math.exp(-dt*26))};
/** somebody walks by: the eyes of picture p follow, and blink now and then */
export function watch(p,who,t,dt,seed=0){const u=p.material.userData;p.worldToLocal(at.copy(who)).normalize();u.look.value.set(clamp(at.x*1.1,-1,1),clamp(at.y*1.2,-.6,.6));lids(u,Math.sin(t*.7+seed)>.992?1:0,dt)}
