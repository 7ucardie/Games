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
/** old plaster in two colours of paint, flaking down to brick */
export const plaster=()=>pbr(1024,(u,v)=>{const a=fbm(u,v,5,6,9),b=fbm(u,v,9,5,71),flake=smooth(.53,.545,a),bare=smooth(.63,.65,a*.7+b*.3),n=fbm(u,v,34,4,4),R=16,r=Math.floor(v*R),f=v*R-r,x=u*22+(r&1)*.5,c=Math.floor(x),q=x-c,e=smooth(.03,.14,Math.min(Math.min(q,1-q)*2,Math.min(f,1-f))),id=cell(c%22+r*9,r+3),drip=smooth(.55,.8,fbm(u,v,26,3,15,3))*.45,ck=smooth(.012,0,Math.abs(fbm(u,v,6,5,33)-.5)),g=1-smooth(.4,.8,fbm(u,v,3,4,55))*.5;
 const p=[mix(.2,.34,flake),mix(.235,.31,flake),mix(.215,.235,flake)].map(k=>k*(.8+n*.4)*(1-drip)*(1-ck*.6)),k=[.27,.13,.09].map(o=>o*(.5+id*.6+n*.3)*mix(.3,1,e));
 return[(1-flake*.35-bare*.5)+n*.09+bare*e*.18-ck*.25,...[0,1,2].map(i=>mix(p[i],k[i],bare)*g),.8+n*.15-drip*.4]},{bump:1.5,rep:1});
export function canvas(w,h,draw,srgb=true){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);if(srgb)t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
