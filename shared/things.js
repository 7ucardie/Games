// Coffins, bones and old stone: light models that carry a portrait made with great care (tools/crypt): colour, slope, and how deep, rough and metal every spot is. The Crypt stacks them, The Spook Ride rides past them.
import * as T from 'three';
import {U} from '../lobby/js/kit.js';
import {unpack} from './unpack.js';
import {AIR} from './stone.js';
const std=o=>new T.MeshStandardMaterial(o);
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
/** all of them: geo[name], and P, the pictures they share */
export async function things(r){const L=new T.TextureLoader(),here=f=>new URL('../the-crypt/'+f,import.meta.url).href+new URL(import.meta.url).search,get=(f,c)=>L.loadAsync(here('tex/'+f+'.webp')).then(t=>{t.anisotropy=Math.min(8,r.capabilities.getMaxAnisotropy());if(c)t.colorSpace=T.SRGBColorSpace;r.initTexture(t);return t}),[H,c,n,m]=await Promise.all([unpack(here('things.bin')),get('things',1),get('things-n'),get('things-m')]);return{geo:H.geo,P:{map:c,normalMap:n,aoMap:m,roughnessMap:m,metalnessMap:m}}}
