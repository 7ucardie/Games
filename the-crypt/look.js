// What The Crypt looks like: the wall with its arches full of bones, the candles, the moon that falls in from above, and every coffin, bone and stone that comes down.
// The things are light models that carry a portrait made with great care (tools/crypt): colour, slope, and how deep, rough and metal every spot is.
import * as T from 'three';
import {U,V,R,rnd,flames} from '../lobby/js/kit.js';
import {unpack} from '../shared/unpack.js';
import {AIR,lit,surfaces,web} from '../shared/stone.js';
const here=f=>new URL(f,import.meta.url).href+new URL(import.meta.url).search,std=o=>new T.MeshStandardMaterial(o);
/** the candles that the things can feel: where they stand and how bright they are right now */
export const CANDLE={uC:{value:Array.from({length:6},()=>new T.Vector4(0,-99,0,0))}};
const SEE='float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}';
/** the material of everything with a portrait. dust = it falls apart: uDie goes from 0 to 1, only in the rows uRows, from the middle outwards */
export function stuff(P,{dust,tint,side,near=CANDLE}={}){const m=std({...P,normalMapType:T.ObjectSpaceNormalMap,roughness:1,metalness:1,color:tint||'#fff',side:side||T.FrontSide}),own=dust?{uDie:{value:0},uRows:{value:[-9,-9,-9,-9,-9,-9]},uGlow:{value:new T.Color(.42,.85,1.3)}}:{};m.userData.own=own;if(dust)m.defines={...m.defines,DUST:1};
 m.onBeforeCompile=q=>{Object.assign(q.uniforms,AIR,near,own);q.vertexShader='varying vec3 vW,vO;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;vO=normal;');
  q.fragmentShader='varying vec3 vW,vO;uniform vec3 warm,cool,base,lp[2],lc[2];uniform vec4 uC[6];\n#ifdef DUST\nuniform float uDie,uRows[6];uniform vec3 uGlow;\n'+SEE+'\n#endif\n'+q.fragmentShader
   .replace('#include <color_fragment>',`#include <color_fragment>
   #ifdef DUST
   float ro=floor(vW.y*2.);bool go=false;for(int i=0;i<6;i++)if(abs(uRows[i]-ro)<.5)go=true;if(!go)discard;float de=n2(vW.xy*9.)*.55+n2(vW.xy*23.+7.)*.3+n2(vW.xy*61.)*.15+abs(vW.x)*.22-uDie*1.55+.08;if(de<0.)discard;
   #endif`)
   /* on the sides, which the portrait cannot see, the shape of the model itself counts */
   .replace('#include <normal_fragment_maps>','vec3 nV=normalize(vNormal)*faceDirection;\n#include <normal_fragment_maps>\nnormal=normalize(mix(nV,normal,smoothstep(.04,.38,normalize(vO+vec3(0.,0.,1e-4)).z)));')
   .replace('#include <lights_fragment_maps>',`{for(int i=0;i<6;i++){vec3 f=uC[i].xyz-vW;float d=dot(f,f);IncidentLight b;b.direction=normalize((viewMatrix*vec4(f,0.)).xyz);b.visible=true;b.color=warm*uC[i].w/(d+.10);RE_Direct(b,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);}
    vec3 f=base;for(int i=0;i<2;i++){vec3 a=vW-lp[i];f+=lc[i]/(1.+1.6*dot(a,a));}irradiance=f;
    #ifdef USE_ENVMAP
    radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*(.35+1.6*metalnessFactor);
    #endif
    }`)
   .replace('#include <opaque_fragment>',`outgoingLight/=1.+.45*max(0.,dot(outgoingLight,vec3(.3,.6,.1))-.35);
   #ifdef DUST
   outgoingLight+=uGlow*(smoothstep(.16,.0,de)*2.4+.16*smoothstep(.5,.0,de));
   #endif
   #include <opaque_fragment>`)};m.customProgramCacheKey=()=>'stuff'+(dust?1:0);return m}
/** the ghost of a thing: where it would come to rest */
export const spectre=P=>new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{n:{value:P.normalMap},a:{value:P.map},t:U.t,o:{value:1}},vertexShader:'varying vec2 u;varying vec3 w,g;void main(){u=uv;g=normal;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',fragmentShader:'varying vec2 u;varying vec3 w,g;uniform sampler2D n,a;uniform float t,o;'+SEE+'void main(){vec3 k=texture2D(n,u).xyz*2.-1.;float z=mix(0.,k.z,smoothstep(.04,.38,g.z)),r=pow(max(0.,1.-z),1.4),l=dot(texture2D(a,u).rgb,vec3(.33));float s=.72+.28*n2(w.xy*3.+vec2(0.,-t*.5))+.10*sin(t*2.2+w.y*5.);gl_FragColor=vec4(vec3(.20,.52,.80)*(r*.85+.055+.30*l*l)*s*o,1.);}'});
export async function furnish(r,root){const L=new T.TextureLoader(),get=(f,c)=>L.loadAsync(here('tex/'+f+'.webp')).then(t=>{t.anisotropy=Math.min(8,r.capabilities.getMaxAnisotropy());if(c)t.colorSpace=T.SRGBColorSpace;r.initTexture(t);return t}),[S,H_,B,c,n,m]=await Promise.all([surfaces(r,['wall','brick','trim','oak','iron','the-crypt/tex/bones']),unpack(here('things.bin')),unpack(here('wall.bin')),get('things',1),get('things-n'),get('things-m')]),P={map:c,normalMap:n,aoMap:m,roughnessMap:m,metalnessMap:m},X=B.extra,geo=H_.geo;
 const M={wall:lit(std({...S.wall}),{stone:1,grain:13}),brick:lit(std({...S.brick,color:'#8a8c98'}),{stone:1,grain:6.1}),trim:lit(std({...S.trim}),{stone:1,grain:3.1}),oak:lit(std({...S.oak}),{grain:5.1,rough:.12}),iron:lit(std({...S.iron,metalness:.35}),{grain:2.3,rough:.12}),bones:lit(std({...S.bones}),{grain:5.3,rough:.10}),wax:lit(std({normalMap:S.trim.normalMap,normalScale:new T.Vector2(.2,.2),color:'#a8977a',roughness:.62,emissive:'#6a3c14',emissiveIntensity:.30}),{grain:2,rough:.05})};
 const wings=[];for(const p of B.parts){const o=new T.Mesh(B.geo[p.name],M[p.mat]);if(!p.name.endsWith('@mid'))wings.push(o);o.castShadow=/^(wall|trim)@mid/.test(p.name);o.receiveShadow=true;o.matrixAutoUpdate=false;root.add(o)}
 const F=flames(X.flames.map(f=>[f[0],f[1]+.022,f[2]]));F.userData.big=.72;root.add(F);{const W_=web();for(const[x,y,z,ry,s]of X.webs){const o=new T.Mesh(new T.PlaneGeometry(s,s).translate(s/2,-s/2,0),W_);o.position.set(x,y,z);o.rotation.y=ry;root.add(o)}}
 const plain=stuff(P),around=[-1,0,1].map(s=>s?stuff(P,{near:{uC:{value:X.flames.filter(f=>f[0]*s>3).sort((a,b)=>b[3]-a[3]).slice(0,6).map(f=>new T.Vector4(f[0],f[1]+.05,f[2],f[3]))}}}):plain);for(const[x,y,z,ry,k]of X.heads){const o=new T.Mesh(geo.head,around[x<-3?0:x>3?2:1]);o.scale.setScalar(k);o.position.set(x,y+.40*k,z);o.rotation.y=ry;o.castShadow=o.receiveShadow=true;root.add(o);if(Math.abs(x)>3)wings.push(o)}
 /* REST IN PIECES */{const g=new T.PlaneGeometry(4,.5,16,2),u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*.997+.0015,.9+.1*(.01+.98*u.getY(i)));const o=new T.Mesh(g,plain);o.position.set(0,-.25,.128);o.receiveShadow=true;root.add(o)}
 return{M,P,geo,X,F,plain,/** the arches with bones, which you do not see on a narrow screen */wings:v=>wings.forEach(o=>o.visible=v)}}
/** light that throws shadows: an old lantern that hangs in front of the wall, and the moon that falls in from above */
export function lamps(root){const key=new T.SpotLight('#ffcf9a',500,40,.50,.55,1.9);key.position.set(-5.6,11.2,7.4);key.target.position.set(.15,3.5,-.3);key.castShadow=true;key.shadow.camera.near=6;key.shadow.camera.far=22;key.shadow.bias=-.0006;key.shadow.normalBias=.012;
 const moon=new T.SpotLight('#9dbdff',240,30,.26,.5,1.4);moon.position.set(.9,14.5,-.12);moon.target.position.set(-.05,0,-.30);moon.castShadow=true;moon.shadow.camera.near=4;moon.shadow.camera.far=18;moon.shadow.bias=-.0008;moon.shadow.normalBias=.012;root.add(key,key.target,moon,moon.target);return{key,moon}}
export {V,U,R,rnd,T,AIR};
