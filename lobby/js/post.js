// Image chain: HDR scene -> AO + depth of field -> ground fog -> bloom -> ACES, colour grading, grain, vignette.
import * as T from 'three';
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
const vs='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
const depthFn=`uniform sampler2D tDepth;uniform mat4 iP;uniform vec2 px;
vec3 vp(vec2 u){vec4 c=iP*vec4(vec3(u,texture2D(tDepth,u).r)*2.-1.,1.);return c.xyz/c.w;}
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}`;
const mat=(u,fs,defines={})=>new T.ShaderMaterial({uniforms:u,vertexShader:vs,fragmentShader:fs,defines,depthTest:false,depthWrite:false});
const U=v=>({value:v}),V3=(x,y,z)=>new T.Vector3(x,y,z);
export class Post{
 constructor(r){this.r=r;this.o=v=>new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,...v});
  this.b=this.o({depthBuffer:false});this.ao=this.o({depthBuffer:false});
  const iP=U(new T.Matrix4()),px=U(new T.Vector2()),d=U(null);
  this.aoM=mat({tDepth:d,iP,px,P:U(new T.Matrix4())},`varying vec2 vUv;uniform mat4 P;${depthFn}
   void main(){vec3 p=vp(vUv);if(p.z<-60.){gl_FragColor=vec4(1.);return;}
    vec3 a=vp(vUv+vec2(px.x,0.))-p,b=p-vp(vUv-vec2(px.x,0.)),c=vp(vUv+vec2(0.,px.y))-p,e=p-vp(vUv-vec2(0.,px.y));
    vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(e.z)?c:e));float o=0.,t=h12(gl_FragCoord.xy)*6.283;
    for(int i=0;i<12;i++){float f=(float(i)+.5)/12.,g=t+float(i)*2.4;float R=i%2==0?.3:1.1;vec3 s=vec3(cos(g)*sqrt(f),sin(g)*sqrt(f),0.);s.z=.25+.75*(1.-f);
     vec3 k=normalize(abs(n.y)<.9?cross(n,vec3(0.,1.,0.)):cross(n,vec3(1.,0.,0.))),l=cross(n,k);vec3 q=p+n*.015+(k*s.x+l*s.y+n*s.z)*R*(.25+.75*f);
     vec4 w=P*vec4(q,1.);float z=vp(w.xy/w.w*.5+.5).z;o+=step(q.z+.02,z)*smoothstep(0.,1.,R*1.6/abs(p.z-z));}
    gl_FragColor=vec4(vec3(pow(1.-o/12.,1.5)),1.);}`);
  /* rush: a game that moves fast sets it before the first picture, and then the uniforms rush (how far it streaks) and mid (where you are going) */
  /* ground fog, off unless a game sets fog = {…}: thin layers above the ground, lit by the moon (with its shadows) and by one lamp */
  this.F={iV:U(new T.Matrix4()),sm:U(null),sM:U(new T.Matrix4()),fogC:U(new T.Color()),fogL:U(new T.Color()),lampP:U(V3(0,1,0)),lampC:U(new T.Color()),fogK:U(0),fT:U(0),hole:U(V3(0,0,0))};
  this.mixM=mat({rush:U(0),mid:U(new T.Vector2(.5,.5)),tC:U(null),tAO:U(null),tDepth:d,iP,px,focus:U(6),ap:U(1),useAO:U(1),...this.F},`varying vec2 vUv;uniform sampler2D tC,tAO;uniform float focus,ap,useAO,rush;uniform vec2 mid;${depthFn}
   #ifdef FOG
   uniform mat4 iV,sM;uniform sampler2D sm;uniform vec3 fogC,fogL,lampP,lampC;uniform float fogK,fT;
   float un(vec4 v){return dot(v,vec4(1.,1./256.,1./65536.,1./16777216.)*(255./256.));}
   float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h12(i),h12(i+vec2(1,0)),f.x),mix(h12(i+vec2(0,1)),h12(i+vec2(1,1)),f.x),f.y);}
   vec3 fog(vec3 c,vec3 p){vec3 w=(iV*vec4(p,1.)).xyz,e=iV[3].xyz,d=normalize(w-e);float a=0.,j=h12(gl_FragCoord.xy+fract(fT)*61.);vec3 g=vec3(0.);
    for(int i=0;i<FOG;i++){float y=(float(i)+j)*1.5/float(FOG)+.04;float in_=smoothstep(0.,.22,y-w.y);if(in_<=0.)continue;vec3 q=e+d*((y-e.y)/d.y);vec2 u=q.xz*.17+vec2(fT*.045,-fT*.028)+y*.35;float n=vn(u)*.55+vn(u*2.3+3.1)*.3+vn(u*5.1-fT*.05)*.15,k=smoothstep(.30,.82,n)*exp(-y*1.25)*in_;
     vec4 s=sM*vec4(q,1.);s.xyz/=s.w;float lit=1.;if(s.x>0.&&s.x<1.&&s.y>0.&&s.y<1.)lit=step(s.z-.0015,un(texture2D(sm,s.xy)));float L=dot(q-lampP,q-lampP);g+=k*(fogC+fogL*lit+lampC/(1.+L*.9));a+=k;}
    float m=1./float(FOG);a=1.-exp(-a*m*fogK);return c*(1.-a)+g*m*fogK*(1.-.4*a);}
   #endif
   /* A calculation without an answer (NaN) in one pixel would spread through the glow and turn the whole picture black. That is what iPhones do, and this browser may not. So: take the pixel next to it */
   bool bad(vec3 c){uvec3 b=floatBitsToUint(c)&0x7f800000u;return b.x==0x7f800000u||b.y==0x7f800000u||b.z==0x7f800000u;}
   vec3 pick(vec2 u){vec3 c=texture2D(tC,u).rgb;if(bad(c))c=texture2D(tC,u+px*vec2(2.,1.)).rgb;if(bad(c))c=texture2D(tC,u-px*vec2(1.,3.)).rgb;return bad(c)?vec3(0.):c;}
   float coc(float z){return clamp((abs(z-focus)-1.3)/z*ap,0.,.72);}
   void main(){float z=-vp(vUv).z;vec3 c=pick(vUv);
    #ifdef DOF
    float w=1.,r0=coc(z),t=h12(gl_FragCoord.xy)*6.283;for(int i=0;i<DOF;i++){float f=sqrt((float(i)+.5)/float(DOF)),g=t*.35+float(i)*2.39996;vec2 u=vUv+vec2(cos(g),sin(g))*f*15.*px*SC;float zz=-vp(u).z,k=zz>z+.4?min(coc(zz),r0):coc(zz);k=smoothstep(f-.12,f+.12,k*1.05);vec3 s=min(pick(u),vec3(5.));c+=s*k;w+=k;}c/=w;
    #endif
    #ifdef RUSH
    /* the edges of the picture streak by. Hands and wagon, right in front of you, stay sharp */
    if(z>1.9&&rush>.001){vec2 d=vUv-mid;float e=min(1.,dot(d,d)*3.4),w=1.,j=h12(gl_FragCoord.xy);for(int i=0;i<RUSH;i++){vec2 u=vUv-d*rush*e*(float(i)+j)/float(RUSH);if(-vp(u).z>1.9){c+=pick(u);w+=1.;}}c/=w;}
    #endif
    if(useAO>.5){float a=0.;for(int i=0;i<9;i++)a+=texture2D(tAO,vUv+vec2(float(i%3)-1.,float(i/3)-1.)*px*2.2).r;c*=mix(vec3(.62,.6,.66)*0.+a/9.,vec3(1.),smoothstep(1.2,4.,dot(c,vec3(.33))));}
    #ifdef FOG
    c=fog(c,vp(vUv));
    #endif
    gl_FragColor=vec4(c,1.);}`,{SC:'1.'});
  /* grade: contrast, saturation, warmth; toneA and toneB colour the dark and the light parts */
  this.end=mat({tC:U(null),time:U(0),px,exp:U(1.6),grade:U(V3(1,1,0)),toneA:U(V3(1,1,1)),toneB:U(V3(1,1,1))},`varying vec2 vUv;uniform sampler2D tC;uniform float time,exp;uniform vec2 px;uniform vec3 grade,toneA,toneB;
   float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
   vec3 aces(vec3 c){c=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*c;c=(c*(c+.0245786)-.000090537)/(c*(.983729*c+.4329510)+.238081);return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*c,0.,1.);}
   void main(){vec2 d=vUv-.5;float e=dot(d,d);vec3 c=vec3(texture2D(tC,vUv+d*e*.006).r,texture2D(tC,vUv).g,texture2D(tC,vUv-d*e*.006).b);
    c*=exp*(1.-e*.85)*vec3(1.+.16*grade.z,1.+.01*grade.z,1.-.18*grade.z);c=aces(c);{float l=dot(c,vec3(.2126,.7152,.0722));c*=mix(toneA,toneB,smoothstep(0.,.55,l));c=max(vec3(0.),mix(vec3(l),c,grade.y));}c=mix(c*12.92,1.055*pow(max(c,vec3(.0001)),vec3(1./2.4))-.055,step(.0031308,c));c=clamp((c-.42)*grade.x+.42,0.,1.);
    c+=(h12(gl_FragCoord.xy+fract(time)*431.)-.5)*.035*(1.-c*.6);gl_FragColor=vec4(c,1.);}`);
  this.bloom=new UnrealBloomPass(new T.Vector2(4,4),.3,.5,1.25);this.q=new FullScreenQuad();this.d=d;this.px=px;this.iP=iP}
 size(w,h,q){this.a?.dispose();this.a?.depthTexture?.dispose();this.a=this.o({samples:q>1?4:q===1?2:0});this.a.depthTexture=new T.DepthTexture(4,4,T.UnsignedIntType);
  this.level=q;this.ap??=1;this.a.setSize(w,h);this.b.setSize(w,h);this.ao.setSize(w>>1,h>>1);this.bloom.setSize(q>1?w:w>>1,q>1?h:h>>1);this.px.value.set(1/w,1/h);this.d.value=this.a.depthTexture;
  const D=this.mixM.defines;delete D.DOF;delete D.FOG;delete D.RUSH;if(this.rush)D.RUSH=q>1?9:q>0?5:3;if(q>0&&!this.sharp)D.DOF=q>1?26:14;if(this.fog)D.FOG=q>1?6:q>0?4:3;D.SC=(h/800).toFixed(3);this.mixM.needsUpdate=true}
 pass(m,to){this.q.material=m;this.r.setRenderTarget(to);this.q.render(this.r)}
 render(scene,cam,focus,time){const r=this.r;r.setRenderTarget(this.a);r.clear();r.render(scene,cam);
  this.iP.value.copy(cam.projectionMatrixInverse);const ao=this.level>1&&!this.plain;/* plain: a game that brings its own shade in corners */if(ao){this.aoM.uniforms.P.value.copy(cam.projectionMatrix);this.pass(this.aoM,this.ao)}
  const u=this.mixM.uniforms;u.tC.value=this.a.texture;u.tAO.value=this.ao.texture;u.useAO.value=ao?1:0;u.focus.value=focus;u.ap.value=this.ap;if(this.fog){const f=this.fog,F=this.F,s=f.moon.shadow;F.iV.value.copy(cam.matrixWorld);F.sm.value=s.map?.texture||null;F.sM.value.copy(s.matrix);F.fogC.value.copy(f.color);F.fogL.value.copy(f.light);F.lampP.value.copy(f.lamp);F.lampC.value.copy(f.glow);F.fogK.value=s.map?f.k:0;F.fT.value=time}this.pass(this.mixM,this.b);
  this.bloom.render(r,null,this.b,0,false);this.end.uniforms.tC.value=this.b.texture;this.end.uniforms.time.value=time;this.pass(this.end,null)}
}
