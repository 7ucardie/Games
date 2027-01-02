// Old masonry, wood and iron, the same in every cellar of this house: the surfaces that tools/cellar makes, and the light of candles and of the moon that is worked out beforehand.
// Every point knows how much candlelight and how much moonlight it gets, from which side, how closed in it is and how damp. Lamps that move are live.
import * as T from 'three';
import {U,V,R} from '../lobby/js/kit.js';
import {canvas} from '../lobby/js/textures.js';
/** light that all surfaces share: the colour of candles and of the moon, what is never quite dark, and the glow around your lantern (and around its twin behind a portal) */
export const AIR={warm:{value:new T.Color(1,.585,.27)},cool:{value:new T.Color(.40,.58,1)},base:{value:new T.Color(.10,.12,.17)},lp:{value:[V(0,0,0),V(0,0,0)]},lc:{value:[new T.Color(0,0,0),new T.Color(0,0,0)]},grain:{value:null}};
/** coal: dark means coal dust instead of water and moss */
export const MODE={coal:false};
/** m gets the light from the file. live = something that moves: it brings its own light along, in uE (candle, moon, how much of it comes from one side) and uD (that side) */
/* centroid: on the edge of a very thin triangle the numbers would otherwise shoot past their ends, and that gives loose bright dots */export function lit(m,o={}){const own=o.live?{uE:{value:V(0,0,0)},uD:{value:V(0,1,0)}}:{},old=o.also;m.userData.own=own;m.defines={...m.defines,GR:(o.grain||5.3).toFixed(2),GK:(o.rough||.22).toFixed(3),...(o.live?{LIVE:1}:{}),...(o.stone?{STONE:1}:{}),...(MODE.coal?{COAL:1}:{})};
 m.onBeforeCompile=q=>{Object.assign(q.uniforms,AIR,own);
  q.vertexShader='attribute vec4 aC,aD;centroid varying vec2 vE,vS;centroid varying vec4 vD;centroid varying vec3 vW;\n#ifdef LIVE\nuniform vec3 uE,uD;\n#endif\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvS=aC.zw;\n#ifdef USE_INSTANCING\nvW=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;\n#else\nvW=(modelMatrix*vec4(position,1.)).xyz;\n#endif\n\n#ifdef LIVE\nvE=uE.xy;vD=vec4(mat3(viewMatrix)*uD,uE.z);\n#else\nvE=aC.xy*aC.xy*64.;vD=vec4(mat3(viewMatrix)*(aD.xyz*2.-1.),aD.w);\n#endif');
  q.fragmentShader='centroid varying vec2 vE,vS;centroid varying vec4 vD;centroid varying vec3 vW;uniform vec3 warm,cool,base,lp[2],lc[2];uniform sampler2D grain;\n'+q.fragmentShader
   .replace('#include <color_fragment>',`#include <color_fragment>
   vec4 nT=texture2D(normalMap,vNormalMapUv);vec3 gr=texture2D(grain,vNormalMapUv*GR).rgb;float wt=clamp(1.-vS.y*2.,0.,1.),dry=max(0.,vS.y*2.-1.);
   #ifdef COAL
   /* here dark means coal dust, and only far down, by the water, that it is wet */float low=smoothstep(-.3,-1.6,vW.y);float du=clamp(wt+.22*(gr.b-.5)*step(.02,wt),0.,1.);diffuseColor.rgb*=mix(vec3(1.),vec3(.14,.135,.135),(1.-low)*du*(.55+.45*du));wt*=low;
   #endif
   diffuseColor.rgb*=(.78+.44*gr.b)*(1.+.12*sin(vW.x*.83+2.1*sin(vW.z*.47))*sin(vW.y*1.07+vW.z*.61))*(1.-.60*wt)*(1.+.50*dry);
   #ifdef STONE
   diffuseColor.rgb*=mix(vec3(1.),vec3(.74,.94,.52),smoothstep(.34,.95,wt));
   #endif`)
   .replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>'+(o.shine?'\nmaterial.specularColor=vec3('+o.shine.toFixed(3)+');':''))
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(roughness*nT.b*(1.-.62*wt*wt)+.16*(gr.b-.5)*smoothstep(.2,.6,nT.b),.17,1.);')
   .replace('#include <normal_fragment_maps>','/* water fills the small holes: wet stone is smooth */float dr=smoothstep(.22,.62,nT.b*(1.-.5*wt));vec3 mapN=vec3((nT.xy*2.-1.)*normalScale*(.40+.60*dr)+(gr.xy-.5)*GK*dr,0.);mapN.z=sqrt(max(.06,1.-dot(mapN.xy,mapN.xy)));normal=normalize(tbn*mapN);')
   .replace('#include <lights_fragment_maps>',`{vec3 all=warm*vE.x+cool*vE.y,d=normalize(vD.xyz+vec3(1e-5));float nd=dot(nonPerturbedNormal,d),k=vD.w*smoothstep(.02,.30,nd);
    IncidentLight b;b.direction=d;b.visible=true;b.color=all*k/max(.28,nd);RE_Direct(b,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);
    vec3 f=base;for(int i=0;i<2;i++){vec3 a=vW-lp[i];f+=lc[i]/(1.+.30*dot(a,a));}f*=vS.x;irradiance=all*(1.-k)+f;
    #ifdef USE_ENVMAP
    radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*vS.x*min(1.6,.10+.30*dot(all+f,vec3(.33)));
    #endif
    }`).replace('#include <opaque_fragment>','/* stone right in front of a lamp keeps its drawing instead of turning white */outgoingLight/=1.+.62*max(0.,dot(outgoingLight,vec3(.3,.6,.1))-.12);\n#include <opaque_fragment>');old?.(q)};m.customProgramCacheKey=()=>'cellar'+(o.live?1:0)+(o.stone?1:0)+(o.shine||'')+(old?.name||'');return m}
/** fine grit for everything that you see from close by: two slopes and a shade */
function grit(n=256){const a=new Float32Array(n*n),d=new Uint8Array(n*n*4);for(const[f,w]of[[n,.5],[n/2,.7],[n/4,.6],[n/8,.35]]){const g=Float32Array.from({length:f*f},()=>R()-.5),k=f/n;for(let y=0;y<n;y++)for(let x=0;x<n;x++){const X=x*k,Y=y*k,i=Math.floor(X),j=Math.floor(Y),u=X-i,v=Y-j,q=(p,r)=>g[(r%f)*f+p%f];a[y*n+x]+=w*((q(i,j)*(1-u)+q(i+1,j)*u)*(1-v)+(q(i,j+1)*(1-u)+q(i+1,j+1)*u)*v)}}
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const q=(i,j)=>a[((j+n)%n)*n+(i+n)%n],o=(y*n+x)*4,c=v=>Math.max(0,Math.min(255,v*255|0));d[o]=c(.5-(q(x+1,y)-q(x-1,y))*.55);d[o+1]=c(.5-(q(x,y+1)-q(x,y-1))*.55);d[o+2]=c(.5+q(x,y)*.72);d[o+3]=255}const t=new T.DataTexture(d,n,n);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return t}
/** pictures of surfaces: a colour and its slopes. They lie with The Cellar Below, unless a name brings its own folder */
export async function surfaces(r,names){const L=new T.TextureLoader(),an=Math.min(8,r.capabilities.getMaxAnisotropy()),q=new URL(import.meta.url).search,get=(f,c)=>L.loadAsync(new URL((f.includes('/')?'../':'../the-cellar-below/tex/')+f+'.webp',import.meta.url).href+q).then(t=>{t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=an;if(c)t.colorSpace=T.SRGBColorSpace;r.initTexture(t);return t}),S={};await Promise.all(names.map(async k=>{const[map,normalMap]=await Promise.all([get(k,1),get(k+'-n')]);S[k.split('/').pop()]={map,normalMap}}));AIR.grain.value??=grit();return S}
export const web=()=>{const m=canvas(256,256,(k,W)=>{k.clearRect(0,0,W,W);k.strokeStyle='#cfd6e2';for(let i=0;i<9;i++){const a=i/8*Math.PI/2;k.globalAlpha=.55;k.lineWidth=1.1;k.beginPath();k.moveTo(0,0);k.lineTo(Math.cos(a)*250,Math.sin(a)*250);k.stroke()}for(let r=26;r<245;r+=15+r*.05){k.globalAlpha=.42;k.lineWidth=.9;k.beginPath();for(let i=0;i<=8;i++){const a=i/8*Math.PI/2,q=r*(1+.03*Math.sin(i*5+r));if(!i)k.moveTo(q,0);else{const b=a-Math.PI/16;k.quadraticCurveTo(Math.cos(b)*q*.93,Math.sin(b)*q*.93,Math.cos(a)*q,Math.sin(a)*q)}}k.stroke()}},true);return new T.MeshBasicMaterial({map:m,transparent:true,depthWrite:false,side:T.DoubleSide,opacity:.34,color:'#8d97a8'})};
/** a column of moonlight with dust in it */
export function shaft(a,b,w,h){const d=b.clone().sub(a),l=d.length(),g=new T.CylinderGeometry(1,1.45,1,40,1,true).scale(w*.56,1,h*.56);g.scale(1,l,1);g.translate(0,-l/2,0);const m=new T.Mesh(g,new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{t:U.t,l:{value:l}},vertexShader:'varying vec3 p,n,e;void main(){p=position;vec4 v=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;e=-v.xyz;gl_Position=projectionMatrix*v;}',fragmentShader:'varying vec3 p,n,e;uniform float t,l;float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}void main(){float f=abs(dot(normalize(n),normalize(e))),y=-p.y/l;float d=n2(p.xz*3.+vec2(t*.1,y*3.-t*.07))*.6+n2(p.xz*9.+vec2(-t*.05,y*9.))*.4;gl_FragColor=vec4(vec3(.46,.62,1.)*pow(f,2.2)*smoothstep(0.,.08,y)*pow(max(0.,1.-y),.75)*(.35+.8*d)*.21,1.);}'}));m.position.copy(a);m.quaternion.setFromUnitVectors(V(0,-1,0),d.normalize());m.renderOrder=4;return m}
