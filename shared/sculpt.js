// Carving stone: describe a shape as a distance function (negative = inside) and get a smooth mesh, made with surface nets.
import * as T from 'three';
export const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25},smax=(a,b,k)=>-smin(-a,-b,k),clamp=(x,a,b)=>x<a?a:x>b?b:x;
export const ball=(x,y,z,r)=>Math.sqrt(x*x+y*y+z*z)-r;
export const egg=(x,y,z,a,b,c)=>{const p=Math.hypot(x/a,y/b,z/c),q=Math.hypot(x/(a*a),y/(b*b),z/(c*c));return p<1e-6?-Math.min(a,b,c):p*(p-1)/q};
/** a limb from a to b, r thick at the start and s at the end */
export const bone=(x,y,z,a,b,r,s=r)=>{const u=b[0]-a[0],v=b[1]-a[1],w=b[2]-a[2],X=x-a[0],Y=y-a[1],Z=z-a[2],h=clamp((X*u+Y*v+Z*w)/(u*u+v*v+w*w),0,1);return Math.hypot(X-u*h,Y-v*h,Z-w*h)-r-(s-r)*h};
export const slab=(x,y,z,a,b,c,r=0)=>{const p=Math.abs(x)-a+r,q=Math.abs(y)-b+r,s=Math.abs(z)-c+r;return Math.hypot(Math.max(p,0),Math.max(q,0),Math.max(s,0))+Math.min(Math.max(p,q,s),0)-r};
export const disc=(x,y,z,r,h,e=0)=>{const p=Math.hypot(x,z)-r+e,q=Math.abs(y)-h+e;return Math.hypot(Math.max(p,0),Math.max(q,0))+Math.min(Math.max(p,q),0)-e};
export const ring=(x,y,z,R,r)=>Math.hypot(Math.hypot(x,z)-R,y)-r;
/** a round profile: list of [radius, height], straight in between */
export const spin=(x,y,z,p)=>{const r=Math.hypot(x,z);let d=1e9,s=1;const n=p.length;for(let i=0,j=n-1;i<n;j=i++){const[a,b]=p[i],[c,e]=p[j],u=c-a,v=e-b,w=r-a,q=y-b,h=clamp((w*u+q*v)/(u*u+v*v||1),0,1),X=w-u*h,Y=q-v*h;d=Math.min(d,X*X+Y*Y);const A=y>=b,B=y<e,C=u*q>v*w;if(A&&B&&C||!A&&!B&&!C)s=-s}return s*Math.sqrt(d)};
export const turn=(a,b,q)=>{const c=Math.cos(q),s=Math.sin(q);return[a*c-b*s,a*s+b*c]};
/** f(x,y,z) = distance; lo and hi are the corners of the block of stone, d the size of the chisel. The geometry has a colour attribute with only red: how open that spot is to the light */
export function sculpt(f,lo,hi,d){const n=[0,1,2].map(i=>Math.ceil((hi[i]-lo[i])/d/4)*4),[A,B,C]=n,X=A+1,Y=B+1,v=new Float32Array(X*Y*(C+1)),done=new Uint8Array(v.length),B4=4,far=B4*d*Math.sqrt(3)/2*1.25;
 for(let k=0;k<C;k+=B4)for(let j=0;j<B;j+=B4)for(let i=0;i<A;i+=B4){const c=f(lo[0]+(i+2)*d,lo[1]+(j+2)*d,lo[2]+(k+2)*d),skip=Math.abs(c)>far;for(let q=0;q<=B4;q++)for(let p=0;p<=B4;p++)for(let o=0;o<=B4;o++){const e=i+o+X*(j+p+Y*(k+q));if(skip){if(!done[e])v[e]=c}else if(done[e]!==1){done[e]=1;v[e]=f(lo[0]+(i+o)*d,lo[1]+(j+p)*d,lo[2]+(k+q)*d)}}}
 const id=new Int32Array(A*B*C).fill(-1),P=[],I=[],at=(i,j,k)=>i+X*(j+Y*k),E=[[0,0,0,1,0,0],[0,1,0,1,1,0],[0,0,1,1,0,1],[0,1,1,1,1,1],[0,0,0,0,1,0],[1,0,0,1,1,0],[0,0,1,0,1,1],[1,0,1,1,1,1],[0,0,0,0,0,1],[1,0,0,1,0,1],[0,1,0,0,1,1],[1,1,0,1,1,1]];
 for(let k=0;k<C;k++)for(let j=0;j<B;j++)for(let i=0;i<A;i++){let s=0;const e=at(i,j,k);for(const o of[0,1,X,X+1])s+=(v[e+o]<0)+(v[e+o+X*Y]<0);if(!s||s===8)continue;let x=0,y=0,z=0,m=0;for(const[a,b,c,p,q,r]of E){const g=v[at(i+a,j+b,k+c)],h=v[at(i+p,j+q,k+r)];if(g<0===h<0)continue;const t=g/(g-h);x+=a+(p-a)*t;y+=b+(q-b)*t;z+=c+(r-c)*t;m++}id[i+A*(j+B*k)]=P.length/3;P.push(lo[0]+(i+x/m)*d,lo[1]+(j+y/m)*d,lo[2]+(k+z/m)*d)}
 const cell=(i,j,k)=>id[i+A*(j+B*k)],quad=(a,b,c,e,w)=>w?I.push(a,b,c,a,c,e):I.push(a,c,b,a,e,c);
 for(let k=1;k<C;k++)for(let j=1;j<B;j++)for(let i=1;i<A;i++){const a=v[at(i,j,k)]<0;if(a!==v[at(i+1,j,k)]<0)quad(cell(i,j-1,k-1),cell(i,j,k-1),cell(i,j,k),cell(i,j-1,k),a);if(a!==v[at(i,j+1,k)]<0)quad(cell(i-1,j,k-1),cell(i-1,j,k),cell(i,j,k),cell(i,j,k-1),a);if(a!==v[at(i,j,k+1)]<0)quad(cell(i-1,j-1,k),cell(i,j-1,k),cell(i,j,k),cell(i-1,j,k),a)}
 const N=new Float32Array(P.length),K=new Float32Array(P.length),h=d*.6;for(let i=0;i<P.length;i+=3){const x=P[i],y=P[i+1],z=P[i+2];let a=f(x+h,y,z)-f(x-h,y,z),b=f(x,y+h,z)-f(x,y-h,z),c=f(x,y,z+h)-f(x,y,z-h);const l=Math.hypot(a,b,c)||1;a/=l;b/=l;c/=l;N[i]=a;N[i+1]=b;N[i+2]=c;let o=1;for(const[e,w]of[[2.2,.45],[5,.35],[10,.25]]){const g=e*d;o-=w*clamp(1-f(x+a*g,y+b*g,z+c*g)/g,0,1)}K[i]=clamp(o*1.08,.12,1)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(N,3));g.setAttribute('color',new T.BufferAttribute(K,3));g.setIndex(I);return g}
