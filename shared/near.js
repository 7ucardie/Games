// What you hold in your own hands. It is so close to your eyes that it gets its own light: a hand with a sleeve, brass and wood.
import * as T from 'three';
import {V} from '../lobby/js/kit.js';
import {AIR} from './stone.js';
const std=o=>new T.MeshStandardMaterial(o),v2=k=>new T.Vector2(k,k);
/** everything so close by is lit by the two flames (uF, where they are; uFc, how bright), by what shines around you (uA) and by the strongest candle near you (uB, from uBd) */
export const NEAR={uF:{value:V(0,0,-1)},uFc:{value:new T.Color(0,0,0)},uA:{value:new T.Color(0,0,0)},uB:{value:new T.Color(0,0,0)},uBd:{value:V(0,1,0)}};
/* always in front: it never sticks into a wall */export const FRONT='gl_Position.z=mix(-gl_Position.w,gl_Position.z,.03);';
export function near(m,key,{skin,paint=''}={}){m.defines={...m.defines,USE_UV:'',...(skin?{SKIN:1}:{})};m.onBeforeCompile=q=>{Object.assign(q.uniforms,NEAR,{grain:AIR.grain});q.vertexShader='attribute vec4 aC;centroid varying vec4 vC;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvC=aC;').replace('#include <project_vertex>','#include <project_vertex>\n'+FRONT);
 q.fragmentShader='centroid varying vec4 vC;uniform vec3 uF,uFc,uA,uB,uBd;uniform sampler2D grain;\n'+q.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\nfloat ao=vC.r,rg=1.;vec3 nT=vec3(.5,.5,1.);\n#ifdef USE_NORMALMAP\nnT=texture2D(normalMap,vNormalMapUv).xyz;\n#endif\n{'+paint+'}').replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(roughness*nT.b*rg,.08,1.);')
  .replace('#include <normal_fragment_maps>','#ifdef USE_NORMALMAP\nvec3 mapN=vec3((nT.xy*2.-1.)*normalScale,0.);mapN.z=sqrt(max(.06,1.-dot(mapN.xy,mapN.xy)));normal=normalize(tbn*mapN);\n#endif')
  .replace('#include <lights_fragment_begin>',`vec3 geometryPosition=-vViewPosition,geometryNormal=normal,geometryViewDir=normalize(vViewPosition),geometryClearcoatNormal=vec3(0.);IncidentLight b;b.visible=true;
   for(int i=0;i<2;i++){vec3 f=uF-geometryPosition;float d=dot(f,f);if(i==0){b.direction=f/sqrt(d);/* what the roof of the lantern keeps in the dark still gets a little, from the glass and the floor */b.color=uFc*(.16+.84*vC.g)/(.0016+d);}else{b.direction=uBd;b.color=uB*(.3+.7*ao);}RE_Direct(b,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);
   #ifdef SKIN
   {vec3 s=vec3(.42,.15,.08),w=max(vec3(0.),(vec3(dot(normal,b.direction))+s)/(1.+s));reflectedLight.directDiffuse+=(w*w*(1.+.3*s)-saturate(dot(normal,b.direction)))*b.color*BRDF_Lambert(material.diffuseColor);}
   #endif
   }
   vec3 iblIrradiance=vec3(0.),irradiance=uA*ao*(.72+.28*dot(normal,normalize(vec3(-.35,-.55,.5)))),radiance=vec3(0.),clearcoatRadiance=vec3(0.);`)
  .replace('#include <lights_fragment_maps>','/* a lamp right in front of polished metal stays a highlight, not a hole in the picture */reflectedLight.directSpecular=min(reflectedLight.directSpecular,vec3(7.));\n#ifdef USE_ENVMAP\nradiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*ao*(.12+.6*dot(uA,vec3(.33)));\n#endif')};m.customProgramCacheKey=()=>'near-'+key;return m}
const WEAVE='vec2 w=vUv*vec2(58.,130.);float k=abs(fract(w.x+floor(w.y)*.5)-.5)+abs(fract(w.y)-.5);k=mix(k,.5,clamp((fwidth(vUv.x)*58.+fwidth(vUv.y)*130.)*1.6-.3,0.,1.));diffuseColor.rgb*=.55+.60*k+.7*(texture2D(grain,vUv*.7).b-.5);';
/** the materials of your hand and of what it holds. M = what surfaces() gives, with iron and oak in it */
export async function held(M){const L=new T.TextureLoader(),get=(f,c)=>L.loadAsync(new URL('../the-endless-stairs/hand'+f,import.meta.url).href+new URL(import.meta.url).search).then(t=>{if(c)t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t}),[map,nor]=await Promise.all([get('.jpg',1),get('-n.jpg')]);
 const coat=near(std({color:'#4b4036',roughness:.92}),'coat',{paint:WEAVE}),brass=near(std({color:'#a5793a',metalness:.92,roughness:.62,normalMap:M.iron.normalMap,normalScale:v2(.30)}),'brass',{paint:'/* rubbed bright where it is touched, dark and green where nobody comes */float d=texture2D(grain,vUv*1.7).b*.6+texture2D(grain,vUv*.37).b*.4,o=smoothstep(.95,.45,ao+(d-.5)*.9);diffuseColor.rgb=mix(diffuseColor.rgb*(.72+.5*d),vec3(.060,.058,.038),o*.82);rg=.55+.55*o+.5*(d-.5);'});
 return{skin:near(std({map,normalMap:nor,normalScale:v2(.9),roughness:1}),'skin',{skin:1}),shirt:near(std({color:'#b9ae97',roughness:.9}),'shirt',{paint:WEAVE}),coat,cuff:coat,button:brass,brass,wire:near(std({...{map:M.iron.map,normalMap:M.iron.normalMap},metalness:.5,roughness:.8}),'wire'),grip:near(std({map:M.oak.map,normalMap:M.oak.normalMap,color:'#a98e78',roughness:.72}),'grip')}}
