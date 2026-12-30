// Procedurele PBR-texturen: elke functie levert kleur, normal en roughness uit hetzelfde hoogteveld.
import * as T from 'three';
const TAU=Math.PI*2;
export const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),mix=(a,b,t)=>a+(b-a)*t,smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
const PERM=new Float32Array(65536);{let s=1234567;for(let i=0;i<65536;i++){s=Math.imul(s^s>>>15,s|1);s^=s+Math.imul(s^s>>>7,s|61);PERM[i]=((s^s>>>14)>>>0)/4294967296;s=s+0x6D2B79F5|0}}
const cell=(x,y)=>PERM[((y&255)<<8|x&255)];
/** tegelbare value-noise: u,v in 0..1, fx/fy = hele aantallen cellen */
export function noise(u,v,fx,fy=fx,o=0){let x=u*fx,y=v*fy;const i=Math.floor(x),j=Math.floor(y);x-=i;y-=j;x=x*x*(3-2*x);y=y*y*(3-2*y);const m=(a,n)=>((a%n)+n)%n+o,a=m(i,fx),b=m(i+1,fx),c=m(j,fy),d=m(j+1,fy);return mix(mix(cell(a,c),cell(b,c),x),mix(cell(a,d),cell(b,d),x),y)}
export function fbm(u,v,f,n=4,o=0,fy=f){let s=0,a=.5,t=0;for(let i=0;i<n;i++){s+=a*noise(u,v,f<<i,fy<<i,o+i*17);t+=a;a*=.5}return s/t}
const tex=(data,w,h,srgb,rep)=>{const t=new T.DataTexture(data,w,h);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=8;if(srgb)t.colorSpace=T.SRGBColorSpace;t.repeat.set(rep,rep);t.needsUpdate=true;return t};
/** fn(u,v) => [hoogte, r,g,b (sRGB 0..1), roughness] */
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
export const mat=()=>pbr(1024,(u,v)=>{
 const g=(x,n,w)=>{const f=Math.abs(x*n-Math.round(x*n));return smooth(w,w*.35,f)},line=Math.max(g(u,8,.012),g(v,8,.012))*.8,grain=noise(u,v,256,256,3),d=fbm(u,v,4,5,40),sc=scratch(u,v,50,90);
 const wear=smooth(.45,.62,d),l=line*mix(1,.35,wear),c=mix(.75,1.15,d)*(.92+grain*.16);
 return[grain*.09-sc*.16+l*.03,c*.055+l*.35+sc*.05,c*.2+l*.38+sc*.05,c*.225+l*.36+sc*.05,.66+grain*.15-wear*.14+sc*.1]},{bump:1.1,rep:.3});
export const brick=()=>pbr(1024,(u,v)=>{
 const R=12,r=Math.floor(v*R),fy=v*R-r,x=u*5+(r&1)*.5,c=Math.floor(x),fx=x-c,wob=(fbm(u,v,24,3,33)-.5)*.09,e=Math.min(Math.min(fx,1-fx)*2.4+wob,Math.min(fy,1-fy)+wob),b=smooth(.05,.13,e),id=cell((c%5)+r*7,r+11),n=fbm(u,v,32,4,70),grime=smooth(.35,.75,fbm(u,v,3,4,9));
 const k=(.55+id*.45)*(.7+n*.6)*mix(1,.5,grime);
 return[b*.5+n*.24,mix(.25*(.6+n*.5),k*.44,b),mix(.235*(.6+n*.5),k*.2,b),mix(.22*(.6+n*.5),k*.15,b),.95-grime*.25]},{bump:1.6,rep:.22});
/** fijne kunststofkorrel, krassen en vuil; de kleur is bijna wit zodat het materiaal zelf kleurt */
export const plastic=()=>pbr(512,(u,v)=>{const g=noise(u,v,256,256,2)*.6+noise(u,v,128,128,8)*.4,d=smooth(.5,.8,fbm(u,v,3,5,31)),s=Math.max(scratch(u,v,7,60),scratch(v,u,5,200))*smooth(.45,.7,fbm(u,v,4,3,77)),k=1-d*.16-s*.05;return[g*.05-s*.03,k,k*(1-d*.03),k*(1-d*.09),.4+g*.08+d*.2+s*.12]},{bump:.8,rep:.8});
export const metal=()=>pbr(512,(u,v)=>{const b=noise(u,v,4,256,2)*.6+noise(u,v,9,512,6)*.4,d=smooth(.5,.85,fbm(u,v,4,4,21)),k=.82+b*.18-d*.22;return[b*.05,k,k,k*(1-d*.06),.25+b*.17+d*.3]},{bump:.7,rep:1});
export const char=()=>{const p=pbr(256,(u,v)=>{const a=fbm(u,v,6,5,14),c=smooth(.04,0,Math.abs(a-.5)),k=.035+fbm(u,v,24,3,4)*.075;return[a-c*.35,k,k*.92,k*.86,.72+a*.28]},{bump:3.4,rep:1.4});
 const n=256,E=new Uint8Array(n*n*4);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const c=smooth(.028,0,Math.abs(fbm(x/n,y/n,6,5,14)-.5))*smooth(.4,.7,noise(x/n,y/n,5,5,90)),i=(y*n+x)*4;E[i]=255*c;E[i+1]=90*c*c;E[i+2]=14*c*c;E[i+3]=255}
 p.emissiveMap=tex(E,n,n,true,1.4);return p};
export const cloth=()=>pbr(256,(u,v)=>{const w=fbm(u,v,3,5,44),t=noise(u,v,128,128,1);return[w*1.1+t*.03,1,1,1,.42+w*.3]},{bump:1.2,rep:1});

export function canvas(w,h,draw,srgb=true){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);if(srgb)t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
/** printplaat in twee lagen: kleur en hoogte, met dezelfde banen */
export function pcb(D,comps,names){
 const [px,py,w,h]=D.pcb,S=1024/w,H=Math.round(h*S),R=Math.random,ops=[];
 for(let i=0;i<46;i++){const a=comps[R()*comps.length|0],b=comps[R()*comps.length|0],o=()=>(R()*9-4.5|0)*5.5;let x=a.x-px+o(),y=a.y-py+o(),X=b.x-px+o(),Y=b.y-py+o();if(R()<.45){X=R()<.5?4:w-4}const m=Math.min(Math.abs(X-x),Math.abs(Y-y))*(.3+R()*.7),sx=Math.sign(X-x),sy=Math.sign(Y-y),mx=x+(X-x)*R()*.6;ops.push([[x,y],[mx,y],[mx+sx*m*.5,y+sy*m*.5],[mx+sx*m*.5,Y],[X,Y],R()<.2?2.6:1.1])}
 const smd=[...Array(26)].map(()=>[8+R()*(w-16),8+R()*(h-16),R()<.5,R()]).filter(s=>!comps.some(c=>Math.abs(c.x-px-s[0])<44&&Math.abs(c.y-py-s[1])<44));
 const paint=bump=>canvas(1024,H,c=>{c.scale(S,S);c.fillStyle=bump?'#555':'#0b3a22';c.fillRect(0,0,w,h);
  if(!bump){const g=c.createRadialGradient(w*.4,h*.3,10,w*.5,h*.5,w);g.addColorStop(0,'#1a6a3e66');g.addColorStop(1,'#04180e88');c.fillStyle=g;c.fillRect(0,0,w,h)}
  c.lineJoin='round';for(const o of ops){c.lineWidth=o[5];c.strokeStyle=bump?'#999':'#1d7a48';c.beginPath();o.slice(0,5).forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.stroke();for(const p of[o[0],o[4]]){c.fillStyle=bump?'#ccc':'#c9a24a';c.beginPath();c.arc(...p,2.1,0,7);c.fill();c.fillStyle=bump?'#111':'#08130c';c.beginPath();c.arc(...p,.9,0,7);c.fill()}}
  for(const[x,y,v,k]of smd){c.save();c.translate(x,y);if(v)c.rotate(Math.PI/2);c.fillStyle=bump?'#eee':'#cfd2d4';c.fillRect(-4,-2,8,4);c.fillStyle=bump?'#fff':k<.5?'#17181a':'#a8845c';c.fillRect(-2.5,-2.1,5,4.2);c.restore()}
  c.strokeStyle=c.fillStyle=bump?'#777':'#e6eee6';c.lineWidth=.8;c.textAlign='center';for(const k of comps){const x=k.x-px,y=k.y-py;c.strokeRect(x-42,y-37,84,61);if(!bump){c.font='600 12.5px Arial,Helvetica,sans-serif';c.fillText(names[k.t],x,y+37)}}
  c.strokeRect(2,2,w-4,h-4)},!bump);
 return{map:paint(false),bumpMap:paint(true)};
}
export const radial=(stops,n=256)=>canvas(n,n,(c)=>{const g=c.createRadialGradient(n/2,n/2,0,n/2,n/2,n/2);stops.forEach(([o,k])=>g.addColorStop(o,k));c.fillStyle=g;c.fillRect(0,0,n,n)});
