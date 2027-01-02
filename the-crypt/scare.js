// Who is down there with you. Four of them, filmed by tools/scare: eight pictures each, and they come at you out of the dark between two levels.
import {T} from './look.js';
const R=Math.random;
/** what they do. key = [second, picture, how large (1 = as high as the screen), how far up, how bright, how hard it shakes, only the eyes]; hear = [second, sound, how loud] */
const ACT={
 hand:{key:[[0,0,1.2,-.60,0],[.06,0,1.3,-.45,.5],[.13,1.2,1.36,-.16,.9],[.17,2,1.50,-.12,1.15,2.4],[.24,2,1.44,-.11,1.05,1],[.80,2.1,1.43,-.11,.95,.2],[1.50,7,1.45,-.46,.8,.3],[1.74,7,1.46,-1.15,.5],[1.80,7,1.46,-1.35,0]],hear:[[.145,'slap',1],[.82,'slide',1]]},
 wolf:{key:[[0,0,.62,.04,0,0,1],[.22,0,.62,.04,1,0,1],[.52,0,.64,.04,1,0,1],[.55,0,.64,.04,0,0,1],[.61,0,.64,.04,0,0,1],[.65,0,.65,.04,1,0,1],[.98,0,.70,.03,1,0,1],[1.05,1.4,.86,.01,1,.6,0],[1.32,7,1.22,0,1.2,2.8,0],[1.64,7,1.32,0,1.1,2.2,0],[1.68,7,1.33,0,0,0,0]],hear:[[.12,'growl',.8],[1.0,'roar',1]]},
 dead:{key:[[0,0,1,0,0],[.34,0,1,0,.95],[.88,0,1.01,0,1],[.90,1,1.01,0,1],[1.06,1,1.02,0,1],[1.36,7,1.18,0,1.15,2.6],[1.68,7,1.27,0,1.05,2],[1.72,7,1.28,0,0]],hear:[[.10,'breath',.8],[.89,'bone',.9],[1.07,'shriek',1]]},
 count:{key:[[0,0,1,0,0],[.26,0,1,0,.75],[.66,0,1,0,.8],[.69,1,1,0,.85],[1.02,1,1.02,0,.9],[1.32,7,1.18,0,1.15,2.6],[1.64,7,1.27,0,1.05,2],[1.68,7,1.28,0,0]],hear:[[0,'lid',.9],[1.02,'hiss',1]]}};
export const ALL=Object.keys(ACT);
export function scares(G,hear){const got={},have={},u={m:{value:null},pic:{value:0},box:{value:new T.Vector4(1,0,0,1)},light:{value:0},eyes:{value:0},edge:{value:.02}};let now=null,t=0,n=0;
 const q=new T.Mesh(new T.PlaneGeometry(1,1),new T.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,uniforms:u,
  vertexShader:'uniform vec4 box;varying vec2 v;void main(){v=uv;gl_Position=vec4((uv*2.-1.)*vec2(.6*box.x/box.w,box.x)+box.yz*2.,0.,1.);}',
  fragmentShader:'uniform sampler2D m;uniform float pic,light,eyes,edge;varying vec2 v;vec4 one(float i){vec2 c=vec2(mod(i,4.),floor(i/4.));vec4 x=texture2D(m,(vec2(clamp(v.x,.003,.997),clamp(1.-v.y,.002,.998))+c)/vec2(4.,2.));x.rgb*=x.a;return x;}void main(){float i=floor(pic);vec4 x=mix(one(i),one(min(i+1.,7.)),pic-i);float l=max(x.r,max(x.g,x.b));x.rgb*=light*mix(1.,smoothstep(.16,.55,l)*1.5,eyes);x.a*=mix(1.,.0,eyes);x*=smoothstep(0.,edge,v.x)*smoothstep(1.,1.-edge,v.x);gl_FragColor=vec4(x.rgb,x.a*min(1.,light*6.));}'}));q.frustumCulled=false;q.renderOrder=90;q.visible=false;G.scene.add(q);
 /** gets somebody ready: the picture is fetched and unpacked, long before he is needed */
 const ready=k=>{if(!got[k])got[k]=(async()=>{const i=new Image();i.src=new URL(`scare/${k}.webp`,import.meta.url).href+new URL(import.meta.url).search;await i.decode();const x=new T.Texture(i);x.colorSpace=T.SRGBColorSpace;x.flipY=false;x.generateMipmaps=false;x.minFilter=x.magFilter=T.LinearFilter;x.needsUpdate=true;have[k]=x})().catch(()=>{delete got[k]});return got[k]};
 return{ready,/** is he there? Without his picture he stays away */has:k=>!!have[k],/** in the last moment the picture goes to the graphics card */load(k){G.r.initTexture(have[k])},
  get on(){return!!now},/** how long somebody takes */time:k=>ACT[k].key.at(-1)[0],
  /** here he comes */play(k){t=n=0;u.m.value=have[k];now=k;q.visible=true},
  stop(){now=null;q.visible=false},
  frame(dt){if(!now)return;t+=dt;const a=ACT[now],K=a.key;while(n<a.hear.length&&t>=a.hear[n][0]){hear(a.hear[n][1],{v:a.hear[n][2]});n++}let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const A=K[i],B=K[i+1],f=Math.min(1,Math.max(0,(t-A[0])/(B[0]-A[0]))),g=j=>(A[j]||0)+((B[j]||0)-(A[j]||0))*f;if(t>=K.at(-1)[0]){/* the graphics card may forget him again */have[now].dispose();now=null;q.visible=false;return}
   const s=g(5)*.006,w=innerWidth/innerHeight,wide=w>.62?Math.min(1.35,1+(w-.62)*.3):Math.max(1,w/.6);u.pic.value=Math.min(7,g(1));u.box.value.set(g(2)*wide,(R()-.5)*s,g(3)+(R()-.5)*s-(wide-1)*.06,w);u.light.value=g(4)*(.93+.07*Math.sin(t*61)*Math.sin(t*37));u.eyes.value=g(6);u.edge.value=w>.6*g(2)*wide?.22:.01}}}
