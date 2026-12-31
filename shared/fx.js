// Everything that glows, flies or falls apart: particles, marks on the ground, lightning, damage numbers.
import * as T from 'three';
import {U,V,R,rnd} from '../lobby/js/kit.js';
import {canvas} from '../lobby/js/textures.js';
const NZ='float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}';
const add={transparent:true,depthWrite:false,blending:T.AdditiveBlending};
/** glowing points: a fixed list, drawn in one go */
export class Dots{constructor(root,n,soft){this.n=n;this.i=0;const g=this.g=new T.BufferGeometry();for(const[k,s]of[['position',3],['aC',3],['aZ',2]]){const a=new T.BufferAttribute(new Float32Array(n*s),s);a.setUsage(T.DynamicDrawUsage);g.setAttribute(k,a)}
  this.k={value:600};const m=new T.ShaderMaterial({...add,uniforms:{k:this.k,t:U.t},vertexShader:'attribute vec3 aC;attribute vec2 aZ;varying vec3 c;varying float s;uniform float k;void main(){vec4 p=modelViewMatrix*vec4(position,1.);c=aC;s=aZ.y;gl_PointSize=min(180.,aZ.x*k/-p.z);gl_Position=projectionMatrix*p;}',fragmentShader:soft?'varying vec3 c;varying float s;uniform float t;void main(){vec2 u=gl_PointCoord*2.-1.;float r=length(u),a=atan(u.y,u.x);float f=pow(max(0.,1.-r),2.)*(.8+.2*sin(t*6.+s))+smoothstep(.24,.08,r)*1.6;f+=pow(max(0.,1.-r),1.5)*.35*pow(abs(cos(a*2.+t+s)),8.);gl_FragColor=vec4(c*f,1.);}':'varying vec3 c;void main(){float r=length(gl_PointCoord*2.-1.);gl_FragColor=vec4(c*pow(max(0.,1.-r),1.6),1.);}'});this.o=new T.Points(g,m);this.o.frustumCulled=false;this.o.renderOrder=6;root.add(this.o)}
 begin(){this.i=0}
 put(x,y,z,r,g,b,size,seed=0){const i=this.i;if(i>=this.n)return;this.i++;const P=this.g.attributes.position.array,C=this.g.attributes.aC.array,Z=this.g.attributes.aZ.array;P[i*3]=x;P[i*3+1]=y;P[i*3+2]=z;C[i*3]=r;C[i*3+1]=g;C[i*3+2]=b;Z[i*2]=size;Z[i*2+1]=seed}
 end(){this.g.setDrawRange(0,this.i);for(const k in this.g.attributes)this.g.attributes[k].needsUpdate=true}}
/** flat pictures with a few numbers each: marks on the ground, lightning, digits */
export class Cards{constructor(root,n,geo,frag,{order=4,...opt}={}){this.n=n;this.i=0;const g=geo.clone(),A=(k,s)=>{const a=new T.InstancedBufferAttribute(new Float32Array(n*s),s);a.setUsage(T.DynamicDrawUsage);g.setAttribute(k,a);return a};this.a=A('aD',4);this.c=A('aC',3);const m=new T.ShaderMaterial({...add,side:T.DoubleSide,...opt,uniforms:{t:U.t,...opt.uniforms},vertexShader:'attribute vec4 aD;attribute vec3 aC;varying vec4 d;varying vec3 c;varying vec2 u;void main(){d=aD;c=aC;u=uv;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}',fragmentShader:'varying vec4 d;varying vec3 c;varying vec2 u;uniform float t;'+NZ+frag});this.o=new T.InstancedMesh(g,m,n);this.o.instanceMatrix.setUsage(T.DynamicDrawUsage);this.o.frustumCulled=false;this.o.renderOrder=order;root.add(this.o);this.m=new T.Matrix4();this.q=new T.Quaternion();this.e=new T.Euler();this.v=V(0,0,0);this.s=V(1,1,1)}
 begin(){this.i=0}
 put(x,y,z,sx,sz,rx,ry,k,p,seed,a,col,rz=0){const i=this.i;if(i>=this.n)return;this.i++;this.o.setMatrixAt(i,this.m.compose(this.v.set(x,y,z),this.q.setFromEuler(this.e.set(rx,ry,rz,'YXZ')),this.s.set(sx,sz,1)));this.a.array.set([k,p,seed,a],i*4);this.c.array.set(col,i*3)}
 end(){this.o.count=this.i;this.o.instanceMatrix.needsUpdate=this.a.needsUpdate=this.c.needsUpdate=true}}
/* kinds of marks: 0 wave, 1 warning circle, 2 burning pool, 3 salt, 4 warning line, 5 swing, 6 magic circle, 7 soft light; on a board: 8 frame, 9 dot, 10 corners, 11 burning square */
const MARK=`void main(){vec2 q=u*2.-1.;float r=length(q),a=atan(q.y,q.x),k=floor(d.x+.5),p=d.y;vec3 o=vec3(0.);
 if(k==0.){float w=abs(r-p*.96);o=c*(smoothstep(.13,.0,w)*1.6+smoothstep(p,p-.5,r)*step(r,p)*.25)*smoothstep(1.,.75,r)*(.75+.5*n(vec2(a*5.,p*4.)));}
 else if(k==1.){o=c*(smoothstep(.06,.0,abs(r-.95))*1.5+step(r,.95)*(.09+.27*step(r,p*.95))+smoothstep(.05,.0,abs(r-p*.95))*.8);}
 else if(k==2.){vec2 w=q*2.6;float f=n(w*1.7+vec2(t*.5,-t*1.1)+d.z)*.6+n(w*4.+vec2(-t*.7,-t*2.1)+d.z)*.5;float e=smoothstep(1.,.55,r+(n(vec2(a*2.5+d.z,t*.6))-.5)*.3);o=c*e*(.22+1.7*pow(f,2.4)+smoothstep(.12,.0,abs(r-.82))*.35);}
 else if(k==3.){float g=h(floor((q*mat2(cos(t*.3),-sin(t*.3),sin(t*.3),cos(t*.3)))*34.));o=c*(smoothstep(.1,.0,abs(r-.93))*(.35+1.4*step(.55,g)*(.6+.4*sin(t*9.+g*40.)))+step(r,.96)*(.05+.5*step(.965,g)));}
 else if(k==4.){vec2 b=abs(q);float ed=max(b.x,b.y);o=c*((step(.9,b.y)+step(.985,b.x))*.9+.14+.4*step(u.x,p)+.5*smoothstep(.03,.0,abs(u.x-p)))*step(ed,1.);}
 else if(k==5.){float w=d.z>1.5?6.2832:2.7,s=d.z>1.5?mod(a+3.1416,6.2832):a+w*.5;float g=p*1.25*w,i=g-s;float t1=step(0.,s)*step(s,w)*smoothstep(0.,.12,i)*smoothstep(w*.75,.0,i);o=c*t1*smoothstep(.35,.72,r)*smoothstep(1.,.93,r)*(1.1+1.6*smoothstep(.12,.0,abs(r-.9)));}
 else if(k==6.){float s=smoothstep(.03,.0,abs(r-.95))+smoothstep(.025,.0,abs(r-.74));s+=step(.76,r)*step(r,.93)*step(.6,h(vec2(floor((a+t*.12)*7.),floor(r*22.))))*.55;float m=mod(a-t*.12,2.0944)-1.0472;s+=smoothstep(.02,.0,abs(r*cos(m)-.37))*step(r,.74);o=c*s*(.65+.35*sin(t*2.));}
 else if(k==7.)o=c*pow(max(0.,1.-r),2.);
 else{vec2 b=abs(q);float e=max(b.x,b.y);if(k==8.)o=c*(smoothstep(.80,.86,e)*smoothstep(.98,.95,e)*(1.1+.5*sin(t*3.))+.16*step(e,.98)*smoothstep(-.4,1.,e));else if(k==9.)o=c*(smoothstep(.34,.28,r)*.9+smoothstep(.05,.0,abs(r-.42))*.5);else if(k==10.)o=c*(smoothstep(.74,.8,e)*smoothstep(.98,.95,e)*step(.42,min(b.x,b.y))*1.7+.2*step(e,.98)*smoothstep(-.2,1.,e));else{float f=n(q*2.4+vec2(d.z,-t*1.6))*.6+n(q*5.+vec2(d.z,-t*2.8))*.5;o=c*step(e,.97)*(.25+1.5*pow(f,2.2)*p+smoothstep(.86,.95,e)*.8);}}
 gl_FragColor=vec4(o*d.w,1.);}`;
const BOLT='void main(){float y=u.y,s=d.z,w=0.,x=u.x-.5;for(int i=0;i<4;i++){float f=pow(2.,float(i)+1.);w+=(n(vec2(y*f*1.6+s*7.,s*13.+floor(t*24.)*.37))-.5)/f*.62;}w*=smoothstep(0.,.12,y)*smoothstep(0.,.12,1.-y)*d.y+(1.-d.y)*1.;float l=abs(x-w);float g=smoothstep(.035,.0,l)*2.6+smoothstep(.22,.0,l)*.45;gl_FragColor=vec4(c*g*d.w,1.);}';
const DIGIT='uniform sampler2D m;void main(){vec4 q=texture2D(m,vec2((d.x+u.x)/11.,u.y));gl_FragColor=vec4(c*q.r,q.a*d.w);}';
export class Fx{
 constructor(root){const flat=new T.PlaneGeometry(2,2);this.dots=new Dots(root,900);this.wisps=new Dots(root,420,1);this.shade=new Cards(root,340,flat,'void main(){float r=length(u*2.-1.);gl_FragColor=vec4(0.,0.,0.,d.w*smoothstep(1.,.1,r));}',{blending:T.NormalBlending,order:1});this.marks=new Cards(root,130,flat,MARK);this.bolts=new Cards(root,26,new T.PlaneGeometry(1,1),BOLT,{order:7});
  const at=canvas(704,96,(k,W,H)=>{k.font=`bold 84px Georgia,"Times New Roman",serif`;k.textAlign='center';k.lineWidth=11;k.lineJoin='round';'0123456789+'.split('').forEach((c,i)=>{k.strokeStyle='#000';k.strokeText(c,i*64+32,76);k.fillStyle='#fff';k.fillText(c,i*64+32,76)})},false);this.digits=new Cards(root,240,new T.PlaneGeometry(1,1),DIGIT,{blending:T.NormalBlending,order:9,depthTest:false,uniforms:{m:{value:at}}});this.P=[];this.W=[];this.N=[];this.B=[]}
 /** o: v speed, up, c colour, s size, l life, g gravity */
 burst(x,y,z,n,o){for(let i=0;i<n&&this.P.length<820;i++){const a=R()*6.283,v=o.v*(.35+R()*.8);this.P.push({x,y,z,vx:Math.cos(a)*v+(o.dx||0),vy:(o.up||0)*(.4+R()*.8),vz:Math.sin(a)*v+(o.dz||0),c:o.c,s:o.s*(.6+R()*.7),l:o.l*(.6+R()*.6),t:0,g:o.g??-6})}}
 wave(x,z,r,c,d=.45,k=0,ry=0,seed=0,y=.07){this.W.push({x,z,r,c,d,t:0,k,ry,seed,y})}
 bolt(x,z){this.B.push({x,z,t:0,s:R()*9})}
 arc(x,z,x2,z2,c){this.B.push({x,z,x2,z2,t:0,s:R()*9,c})}
 number(x,z,v,c,big){if(this.N.length>70)this.N.shift();this.N.push({x:x+rnd(-.25,.25),z,v:String(v),c,big,t:0})}
 begin(){for(const d of[this.dots,this.wisps,this.shade,this.marks,this.bolts,this.digits])d.begin()}
 shadow(x,z,r,a=.5,q=1){this.shade.put(x,.035,z,r,r*q,-1.5708,0,0,0,0,a,[0,0,0])}
 price(x,y,z,v,c,tilt){const s=String(v),w=.27;for(let i=0;i<s.length;i++)this.digits.put(x+(i-(s.length-1)/2)*w,y,z,.36,.5,-tilt,0,+s[i],0,0,1,c)}
 mark(k,x,z,rx,rz,ry,p,a,c,seed=0,y=.06){this.marks.put(x,y,z,rx,rz,-1.5708,ry,k,p,seed,a,c)}
 end(dt,cam,fov,H,tilt){const k=H/(2*Math.tan(fov*Math.PI/360));this.dots.k.value=this.wisps.k.value=k;
  for(const p of this.P){p.t+=dt;p.vy+=p.g*dt;const q=Math.exp(-dt*1.6);p.vx*=q;p.vz*=q;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;if(p.y<.03){p.y=.03;p.vy*=-.35;p.vx*=.6;p.vz*=.6}const f=1-p.t/p.l;if(f>0)this.dots.put(p.x,p.y,p.z,p.c[0]*f,p.c[1]*f,p.c[2]*f,p.s*(.5+.5*f))}this.P=this.P.filter(p=>p.t<p.l);
  for(const w of this.W){w.t+=dt;const p=Math.min(1,w.t/w.d);if(p<1)this.mark(w.k,w.x,w.z,w.r,w.r,w.ry,w.k===5?p:1-(1-p)**2.2,w.k===5?1:(1-p)**1.2,w.c,w.seed,w.y)}this.W=this.W.filter(w=>w.t<w.d);
  for(const b of this.B){b.t+=dt;const a=Math.max(0,1-b.t/.24);if(b.x2===undefined)this.bolts.put(b.x,4.6,b.z-3.6,2.6,11.6,-.66,0,0,1,b.s,a*(b.t<.05||R()>.3?1.6:.6),[.62,.78,1.3]);else{const dx=b.x2-b.x,dz=b.z2-b.z,l=Math.hypot(dx,dz)||1;this.bolts.put((b.x+b.x2)/2,.9,(b.z+b.z2)/2,.8,l,-1.5708,Math.atan2(-dx,-dz),0,1,b.s,a*1.3,b.c)}}this.B=this.B.filter(b=>b.t<.24);
  for(const n of this.N){n.t+=dt;const f=n.t/.75,s=(n.big?.62:.4)*(f<.15?.6+f*2.8:1),a=f>.6?Math.max(0,1-(f-.6)/.4):1,w=s*.52;for(let i=0;i<n.v.length;i++)this.digits.put(n.x+(i-(n.v.length-1)/2)*w,1.7+f*.9,n.z-f*.5,s*.66,s*.9,-tilt,0,+n.v[i],0,0,a,n.c)}this.N=this.N.filter(n=>n.t<.75);
  for(const d of[this.dots,this.wisps,this.shade,this.marks,this.bolts,this.digits])d.end()}
 clear(){this.P=[];this.W=[];this.N=[];this.B=[]}}
