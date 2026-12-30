// Procedural PBR textures: each function derives colour, normal and roughness from one height field.
import * as T from 'three';
const TAU=Math.PI*2;
export const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),mix=(a,b,t)=>a+(b-a)*t,smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
const PERM=new Float32Array(65536);{let s=1234567;for(let i=0;i<65536;i++){s=Math.imul(s^s>>>15,s|1);s^=s+Math.imul(s^s>>>7,s|61);PERM[i]=((s^s>>>14)>>>0)/4294967296;s=s+0x6D2B79F5|0}}
const cell=(x,y)=>PERM[((y&255)<<8|x&255)];
/** tileable value noise: u,v in 0..1, fx/fy = whole numbers of cells */
export function noise(u,v,fx,fy=fx,o=0){let x=u*fx,y=v*fy;const i=Math.floor(x),j=Math.floor(y);x-=i;y-=j;x=x*x*(3-2*x);y=y*y*(3-2*y);const m=(a,n)=>((a%n)+n)%n+o,a=m(i,fx),b=m(i+1,fx),c=m(j,fy),d=m(j+1,fy);return mix(mix(cell(a,c),cell(b,c),x),mix(cell(a,d),cell(b,d),x),y)}
export function fbm(u,v,f,n=4,o=0,fy=f){let s=0,a=.5,t=0;for(let i=0;i<n;i++){s+=a*noise(u,v,f<<i,fy<<i,o+i*17);t+=a;a*=.5}return s/t}
const tex=(data,w,h,srgb,rep)=>{const t=new T.DataTexture(data,w,h);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=8;if(srgb)t.colorSpace=T.SRGBColorSpace;t.repeat.set(rep,rep);t.needsUpdate=true;return t};
/** fn(u,v) => [height, r,g,b (sRGB 0..1), roughness] */
export function pbr(n,fn,{bump=2,rep=1}={}){
 const H=new Float32Array(n*n),C=new Uint8Array(n*n*4),N=new Uint8Array(n*n*4),Q=new Uint8Array(n*n*4);
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const i=y*n+x,o=fn(x/n,y/n);H[i]=o[0];for(let k=0;k<3;k++)C[i*4+k]=clamp(o[k+1])*255;C[i*4+3]=255;Q[i*4+1]=clamp(o[4],.03,1)*255;Q[i*4+3]=255}
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const i=y*n+x,dx=(H[y*n+(x+1)%n]-H[y*n+(x+n-1)%n])*bump*n/64,dy=(H[(y+1)%n*n+x]-H[(y+n-1)%n*n+x])*bump*n/64,l=1/Math.hypot(dx,dy,1);N[i*4]=(-dx*l*.5+.5)*255;N[i*4+1]=(-dy*l*.5+.5)*255;N[i*4+2]=(l*.5+.5)*255;N[i*4+3]=255}
 return{map:tex(C,n,n,true,rep),normalMap:tex(N,n,n,false,rep),roughnessMap:tex(Q,n,n,false,rep)};
}
const scratch=(u,v,f,o)=>{const a=noise(u,v,f,3,o),w=Math.abs(a-.5);return w<.006?1-w/.006:0};
export const wood=()=>pbr(1024,(u,v)=>{
 const pl=5,p=Math.floor(v*pl),f=v*pl-p,uu=u+cell(p,9)*.77,gap=smooth(0,.018,f)*smooth(0,.018,1-f);
 const w=fbm(uu%1,v,3,3,p*7,6)*.09,ring=.5+.5*Math.sin((f*5+w*60+cell(p,3)*9)*TAU*.6),fib=noise(uu%1,v,10,256,p*3)*.6+noise(uu%1,v,24,512,5)*.4;
 const st=smooth(.52,.75,fbm(u,v,3,4,60)),sc=Math.max(scratch(u,v,40,80),scratch(v,u,28,120)),burn=smooth(.76,.82,fbm(u,v,9,3,150));
 let k=.62+ring*.2+fib*.26;k*=mix(1,.55,st)*mix(.18,1,gap)*mix(1,.25,burn);
 return[gap*.35+fib*.07+ring*.04-sc*.1,k*.47+sc*.05,k*.3+sc*.05,k*.175+sc*.05,.46+fib*.24+st*-.12+sc*.2+(1-gap)*.3]},{bump:1.5,rep:.16});
export const metal=()=>pbr(512,(u,v)=>{const b=noise(u,v,4,256,2)*.6+noise(u,v,9,512,6)*.4,d=smooth(.5,.85,fbm(u,v,4,4,21)),k=.82+b*.18-d*.22;return[b*.05,k,k,k*(1-d*.06),.25+b*.17+d*.3]},{bump:.7,rep:1});
/** lap siding, 10 boards per tile, with peeling paint and moss along the seams */
export const siding=()=>pbr(1024,(u,v)=>{const n=10,p=Math.floor(v*n),f=v*n-p,sh=cell(p,4),seam=smooth(.004,.0015,Math.abs(((u+sh)%1)-.5)),fib=noise(u,v,7,400,p*5),peel=smooth(.5,.6,fbm(u,v,7,5,40)),moss=smooth(.55,.75,fbm(u,v,5,4,90))*smooth(.6,0,f),k=(.5+sh*.22+fib*.3)*mix(.35,1,smooth(0,.1,f))*(1-seam*.35);
 return[(1-f)*.55+fib*.06-peel*.05-seam*.3,mix(k*.36,k*.26,peel)+moss*.02,mix(k*.42,k*.3,peel)+moss*.07,mix(k*.5,k*.34,peel),.62+fib*.2+peel*.15]},{bump:1.6,rep:.5});
export const shingle=()=>pbr(1024,(u,v)=>{const R=9,r=Math.floor(v*R),f=v*R-r,x=u*11+(r&1)*.5+cell(r,2)*.2,c=Math.floor(x),q=x-c,id=cell(((c%11)+11)%11+r*13,r+5),e=smooth(0,.07,Math.min(q,1-q)),cut=smooth(0,.12,f-id*.1),n=fbm(u,v,40,3,9),moss=smooth(.52,.72,fbm(u,v,5,5,63)),k=(.3+id*.4+n*.25)*mix(.25,1,e*cut);
 return[(1-f)*.6*cut+e*.12+n*.1+id*.12,k*.3+moss*.05,k*.34+moss*.1,k*.42,.7+n*.2-id*.12]},{bump:1.7,rep:.45});
export const stone=()=>pbr(1024,(u,v)=>{const R=7,r=Math.floor(v*R),w=(fbm(u,v,12,3,3)-.5)*.2,f=v*R-r,x=u*5+(r&1)*.5+cell(r,8)*.3,c=Math.floor(x),q=x-c,id=cell(((c%5)+5)%5+r*7,r+31),e=smooth(.02,.16,Math.min(Math.min(q,1-q)*1.4,Math.min(f,1-f))+w*.5),n=fbm(u,v,30,4,7),moss=smooth(.5,.7,fbm(u,v,4,5,19)),k=(.35+id*.3+n*.4)*mix(.3,1,e);
 return[e*.6+n*.3,k*.4+moss*.02,k*.42+moss*.07,k*.45,.85-e*.2]},{bump:1.6,rep:.4});
export const earth=()=>pbr(1024,(u,v)=>{const a=fbm(u,v,5,6,5),b=fbm(u,v,40,4,71),p=smooth(.62,.68,noise(u,v,30,30,9)),wet=smooth(.5,.36,a),k=.35+a*.5+b*.3;return[a*.7+b*.35+p*.12,k*.13,k*.14,k*.115,mix(.95,.42,wet)]},{bump:1.8,rep:.16});
export const damask=()=>pbr(1024,(u,v)=>{const X=u*3,Y=v*3,R=Math.floor(Y),x=(X+(R&1)*.5)%1-.5,y=Y-R-.5,r=Math.hypot(x*1.25,y),a=Math.atan2(y,x*1.25),pet=.3+.09*Math.cos(a*6)+.05*Math.cos(a*2),lf=smooth(.012,-.012,Math.abs(r-pet)-.022)+smooth(.012,-.012,r-pet*.52)*(.5+.5*Math.sign(Math.cos(a*8+r*20))),stem=smooth(.012,0,Math.abs(x-Math.sin(y*9)*.05)-.008)*smooth(.3,.36,r),m=clamp(lf+stem),st=smooth(.48,.72,fbm(u,v,3,5,12)),rip=smooth(.7,.72,fbm(u,v,5,4,55)),g=noise(u,v,256,256,4),k=(.75+g*.2)*(1-st*.55);
 return[m*.25+g*.04-rip*.5,mix(k*mix(.24,.5,m),k*.42,rip),mix(k*mix(.045,.17,m),k*.36,rip),mix(k*mix(.075,.13,m),k*.28,rip),.75-m*.25+st*.1]},{bump:1.1,rep:.33});
export const carpet=()=>pbr(512,(u,v)=>{const g=noise(u,v,200,200,2),b=smooth(.09,.08,Math.min(u,1-u))*smooth(.03,.04,Math.min(u,1-u)),d=Math.abs(u-.5)*2+Math.abs((v*2)%1-.5)*1.4,o=smooth(.03,.0,Math.abs(d-.7)-.03)+smooth(.03,0,Math.abs(d-.42)-.015),w=smooth(.4,.7,fbm(u,v,4,4,8)),k=(.6+g*.5)*(1-w*.45),m=clamp(b+o);return[g*.3,k*mix(.36,.55,m),k*mix(.028,.33,m),k*mix(.04,.12,m),.95]},{bump:1,rep:1});
/** worn checkerboard marble, 2 x 2 tiles */
export const marble=()=>pbr(1024,(u,v)=>{const X=u*2,Y=v*2,a=Math.floor(X)+Math.floor(Y)&1,f=Math.min(X%1,1-X%1,Y%1,1-Y%1),j=smooth(.006,.012,f),w=fbm(u,v,4,5,a?11:47),vein=smooth(.035,0,Math.abs(fbm(u,v,5,5,a?71:23)-.5)),d=smooth(.45,.8,fbm(u,v,3,5,90)),k=a?.055+vein*.2+w*.04:.42+w*.2-vein*.22;return[j*.25-d*.03,k*(1-d*.4)*j,k*(1-d*.45)*j*.97,k*(1-d*.5)*j*.9,mix(.8,.24+d*.4,j)]},{bump:.6,rep:.5});
export function canvas(w,h,draw,srgb=true){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);if(srgb)t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
