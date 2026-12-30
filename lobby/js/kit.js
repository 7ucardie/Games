// Gedeeld gereedschap: tijd, "levende" materialen, bouwblokken en de nachthemel.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import * as X from './textures.js';
export const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
export const U={t:{value:0},life:{value:calm?0:1},flash:{value:0},look:{value:new T.Vector2()},blink:{value:0},eye:{value:0},moon:{value:new T.Vector3(-.16,.4,-1).normalize()}};
export const V=(x,y,z)=>new T.Vector3(x,y,z),R=Math.random,rnd=(a,b)=>a+R()*(b-a);
const NOISE='float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+17.;a*=.5;}return s;}';
export {NOISE};
/** beweging in de vertexshader; ook voor de schaduw, zodat die meebeweegt */
export const MOVE={
 huis:'float k=smoothstep(.8,3.5,transformed.y),b=uLife*(sin(uT*.95)+.3*sin(uT*1.9+.7));transformed.xz+=(transformed.xz-vec2(0.,-2.5))*b*k*(.006+.02*exp(-pow((transformed.y-5.2)/2.8,2.)));transformed.y+=b*k*.045;transformed.x+=uLife*sin(uT*.43+transformed.y*.3)*.0065*max(0.,transformed.y-2.);',
 boom:'float k=max(0.,transformed.y);transformed.x+=uLife*sin(uT*.8+k*.35+transformed.z)*.0035*k*k*.35;transformed.z+=uLife*cos(uT*.6+k*.4)*.002*k*k*.3;',
 gras:'float gk=position.y*position.y;transformed.x+=uLife*sin(uT*1.7+instanceMatrix[3].x*.6+instanceMatrix[3].z*.4)*.28*gk;',
 hal:'transformed.x+=uLife*sin(uT*.95+transformed.z*.35)*.05*smoothstep(0.,1.5,transformed.y)*smoothstep(4.9,3.,transformed.y);'};
export function alive(m,mv){m.onBeforeCompile=s=>{s.uniforms.uT=U.t;s.uniforms.uLife=U.life;s.vertexShader='uniform float uT,uLife;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+MOVE[mv])};m.customProgramCacheKey=()=>mv;return m}
export const depthOf=mv=>alive(new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking}),mv);
/** doos met uv in meters en genoeg segmenten om te kunnen buigen */
export function box(w,h,d,s=1.2){const c=v=>Math.max(1,Math.ceil(v/s)),g=new T.BoxGeometry(w,h,d,c(w),c(h),c(d)).toNonIndexed(),u=g.attributes.uv,nr=g.attributes.normal;for(let i=0;i<u.count;i++){const x=Math.abs(nr.getX(i))>.5,y=Math.abs(nr.getY(i))>.5;u.setXY(i,u.getX(i)*(x?d:w),u.getY(i)*(y?d:h))}return g}
export function lathe(p,n=24,per=1,flat){let g=new T.LatheGeometry(p.map(q=>new T.Vector2(...q)),n).toNonIndexed();if(flat)g.computeVertexNormals();const u=g.attributes.uv,L=p.reduce((s,q,i)=>i?s+Math.hypot(q[0]-p[i-1][0],q[1]-p[i-1][1]):0,0);for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*per,u.getY(i)*L);return g}
export const cyl=(a,b,h,n=14)=>{const g=new T.CylinderGeometry(a,b,h,n,Math.max(1,Math.ceil(h/1.2))).toNonIndexed(),u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*a*6.28,u.getY(i)*h);return g};
export const tube=(pts,r,n=20,k=8)=>new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p=>V(...p))),n,r,k).toNonIndexed();
export const ext=(shape,d,b=0)=>new T.ExtrudeGeometry(shape,{depth:d,bevelEnabled:b>0,bevelSize:b,bevelThickness:b,bevelSegments:2,curveSegments:14});
export function arch(w,h,P=T.Shape){const s=new P(),a=w/2,k=h-w*.72;s.moveTo(-a,0);s.lineTo(a,0);s.lineTo(a,k);s.quadraticCurveTo(a*.95,k+w*.45,0,h);s.quadraticCurveTo(-a*.95,k+w*.45,-a,k);s.lineTo(-a,0);return s}
/** verzamelt losse stukken per materiaal en smelt ze samen: weinig tekenopdrachten */
export class Bouw{constructor(warp){this.b=new Map();this.w=warp}
 add(m,g,x=0,y=0,z=0,ry=0,rx=0,rz=0){g=g.index?g.toNonIndexed():g;for(const k of Object.keys(g.attributes))if(!['position','normal','uv'].includes(k))g.deleteAttribute(k);g.applyMatrix4(new T.Matrix4().compose(V(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz,'YXZ')),V(1,1,1)));if(!this.b.has(m))this.b.set(m,[]);this.b.get(m).push(g);return this}
 done(scene,mv){for(const[m,l]of this.b){const g=mergeGeometries(l);if(this.w){const p=g.attributes.position,v=V(0,0,0);for(let i=0;i<p.count;i++){this.w(v.fromBufferAttribute(p,i));p.setXYZ(i,v.x,v.y,v.z)}g.computeBoundingSphere()}const o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=true;if(mv)o.customDepthMaterial=depthOf(mv);o.frustumCulled=false;scene.add(o)}}}
/** hemel met grote maan, kraters, sterren en wolken die voor de maan langs trekken */
export function sky(maan=U.moon,groot=.205){const m=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{t:U.t,moon:maan,g:{value:groot},flash:U.flash},vertexShader:'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix*modelMatrix))*vec4(position,1.);gl_Position=p.xyww;}',fragmentShader:`varying vec3 d;uniform float t,flash,g;uniform vec3 moon;${NOISE}
  float crater(vec2 p,float s){p*=s;vec2 i=floor(p);float o=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 c=i+vec2(x,y);float a=h(c+s);vec2 q=c+.2+.6*vec2(h(c+3.),h(c+9.));float r=.12+.3*a*a,l=length(p-q)/r;o+=(smoothstep(1.25,1.,l)*smoothstep(.7,1.,l)*.55-smoothstep(.95,.2,l)*.35)*step(.35,a);}return o;}
  void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 c=mix(vec3(.022,.034,.062),vec3(.003,.005,.014),pow(y,.45));
   vec3 sg=floor(v*170.);float s=h(sg.xy+sg.z*7.3);c+=step(.9965,s)*smoothstep(.12,.4,y)*vec3(.6,.7,1.)*(.35+.3*sin(t*2.+s*900.));
   vec3 rx=normalize(cross(vec3(0,1,0),moon)),ry=cross(moon,rx);vec2 p=vec2(dot(v,rx),dot(v,ry))/g;float r=length(p),f=dot(v,moon);
   if(f>0.&&r<1.02){float z=sqrt(max(0.,1.-r*r));vec2 q=p*(1.+.28*(1.-z));float mare=smoothstep(.42,.62,fb(q*1.7+4.));float cr=crater(q,2.6)+crater(q+3.1,5.5)*.6+crater(q+7.7,11.)*.35;float k=(.72-mare*.34+cr*.17+(fb(q*9.)-.5)*.16)*(.5+.5*z);c=mix(c,vec3(1.,.9,.7)*k*k*1.9,smoothstep(1.,.985,r));}
   c+=(vec3(.62,.7,.95)*exp(-max(0.,r-.9)*2.2)*.1+vec3(.4,.5,.8)*exp(-r*.5)*.05)*step(0.,f);
   vec2 w=v.xz/(y+.16)*.85;float a=fb(w+vec2(t*.018,t*.006)),b=fb(w*2.1-vec2(t*.026,0.)+a*1.4);float cl=smoothstep(.46,.86,a*.62+b*.5)*smoothstep(.0,.16,v.y);float nr=exp(-r*.62)*step(0.,f);
   vec3 cc=vec3(.012,.018,.032)+vec3(.62,.66,.78)*nr*(.75-.6*cl)+flash*vec3(.5,.6,.9)*(.3+b);c=mix(c,cc,cl*.9);c+=flash*vec3(.06,.08,.14);gl_FragColor=vec4(c,1.);}`});
 const o=new T.Mesh(new T.SphereGeometry(1,48,32),m);o.frustumCulled=false;o.renderOrder=-10;return o}
/** laaghangende mist: zachte, langzaam kolkende vlakken */
export function mist(n,area,y,size,col,op){const g=new T.PlaneGeometry(1,1),m=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{t:U.t,flash:U.flash,c:{value:new T.Color(col)},o:{value:op}},vertexShader:'varying vec2 u;varying float k;varying float z;void main(){u=uv;k=instanceMatrix[3].x*3.7+instanceMatrix[3].z;vec4 c=modelViewMatrix*instanceMatrix*vec4(0,0,0,1);vec2 s=vec2(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz));c.xy+=position.xy*s;z=-c.z;gl_Position=projectionMatrix*c;}',fragmentShader:`varying vec2 u;varying float k,z;uniform float t,o,flash;uniform vec3 c;${NOISE}void main(){vec2 p=(u-.5)*2.;float a=smoothstep(1.,.1,length(p))*smoothstep(.25,.8,fb(vec2(u.x*3.+k+t*.05,u.y*1.6-t*.02)))*smoothstep(1.,5.,z)*o;gl_FragColor=vec4(c*(1.+flash*3.),a);}`});
 const o=new T.InstancedMesh(g,m,n),q=new T.Matrix4();for(let i=0;i<n;i++){const s=rnd(.7,1.3);o.setMatrixAt(i,q.makeScale(size[0]*s,size[1]*s,1).setPosition(rnd(area[0],area[1]),y+rnd(0,.5),rnd(area[2],area[3])))}o.frustumCulled=false;o.renderOrder=5;return o}
/** kaarsvlammen als punten */
export function flames(ps){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(ps.flat(),3));const m=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{t:U.t,k:{value:800}},vertexShader:'uniform float k;varying float s;void main(){s=position.x*3.1+position.z*1.7;vec4 p=modelViewMatrix*vec4(position,1.);gl_PointSize=k*.3/-p.z;gl_Position=projectionMatrix*p;}',fragmentShader:'varying float s;uniform float t;void main(){vec2 p=(gl_PointCoord-vec2(.5,.62))*vec2(3.4,-1.7);p.x+=sin(t*9.+s+p.y*3.)*.12*p.y;float w=.42*(1.-smoothstep(-.35,.95,p.y))*smoothstep(-.5,-.1,p.y)+.02;float f=smoothstep(w,w*.2,abs(p.x))*smoothstep(-.5,-.3,p.y)*smoothstep(.95,.5,p.y+.1*sin(t*13.+s));vec3 c=mix(vec3(1.,.35,.05),vec3(1.,.85,.5),f);gl_FragColor=vec4(c*f*5.+vec3(1.,.4,.1)*.06*smoothstep(1.,0.,length(gl_PointCoord-.5)*2.),1.);}'});const o=new T.Points(g,m);o.frustumCulled=false;return o}
export const text=(w,h,fn)=>X.canvas(w,h,fn);
