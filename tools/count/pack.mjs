// parts/ (raw arrays from Blender and numpy) -> one small file for the game: node pack.mjs parts out.bin
import fs from 'fs';import zlib from 'zlib';import {MeshoptSimplifier as S,MeshoptEncoder as M} from 'meshoptimizer';
await S.ready;await M.ready;const [,,dir,out]=process.argv,J=JSON.parse(fs.readFileSync(dir+'/parts.json')),rd=(f,A)=>{const b=fs.readFileSync(`${dir}/${f}`);return new A(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};
const chunks=[];let at=0;const put=u8=>{const o=at;chunks.push(u8);at+=u8.length;return o};
/** whole numbers -> difference with the one before -> low bytes, then high bytes: that packs small */
const planes=(a,n,w)=>{const o=[];for(let c=0;c<w;c++){let p=0;for(let i=0;i<n;i++){const v=a[i*w+c],d=v-p;p=v;o.push((d<<1^d>>31)&0xffff)}}const u=new Uint8Array(o.length*2);for(let i=0;i<o.length;i++){u[i]=o[i]&255;u[i+o.length]=o[i]>>8}return put(u)};
const bytes=(a,n,w)=>{const u=new Uint8Array(n*w);for(let c=0;c<w;c++){let p=0;for(let i=0;i<n;i++){const v=a[i*w+c];u[c*n+i]=v-p;p=v}}return put(u)};
const head={bones:J.bones,axes:J.axes,extra:J.extra,parts:[]};let tris=0;
for(const p of J.parts){let P=rd(p.name+'.pos',Float32Array),N=rd(p.name+'.nor',Float32Array),I=rd(p.name+'.idx',Uint32Array);const n=P.length/3,opt=(k,A)=>p[k]?rd(`${p.name}.${k}`,A):null,U=opt('uv',Float32Array),K=opt('skin',Uint8Array),C=opt('col',Uint8Array),Mo=(p.morphs||[]).map(m=>[m,rd(`${p.name}.${m}`,Float32Array)]);
 if(p.tris&&I.length/3>p.tris){const w=3+(U?2:0),at=new Float32Array(n*w);for(let i=0;i<n;i++){at.set(N.subarray(i*3,i*3+3),i*w);if(U)at.set(U.subarray(i*2,i*2+2),i*w+3)}const[q,e]=S.simplifyWithAttributes(I,P,3,at,w,U?[.5,.5,.5,.6,.6]:[.6,.6,.6],null,p.tris*3,p.err||.02,p.lock?['LockBorder']:[]);I=q;console.log(p.name,'simplified to',I.length/3,'error',e.toFixed(4))}
 I=new Uint32Array(I);const[re,un]=M.reorderMesh(I,true,true),map=new Int32Array(un);for(let i=0;i<n;i++)if(re[i]!==0xffffffff)map[re[i]]=i;
 const take=(a,w,A)=>{const o=new A(un*w);for(let i=0;i<un;i++)for(let c=0;c<w;c++)o[i*w+c]=a[map[i]*w+c];return o};P=take(P,3,Float32Array);N=take(N,3,Float32Array);
 const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(let i=0;i<P.length;i++){lo[i%3]=Math.min(lo[i%3],P[i]);hi[i%3]=Math.max(hi[i%3],P[i])}const st=Math.max(...hi.map((h,i)=>h-lo[i]))/16383,h={name:p.name,n:un,i:I.length,mat:p.mat,lo:lo.map(v=>+v.toFixed(5)),st};
 h.pos=planes(P.map((v,i)=>Math.round((v-lo[i%3])/st)),un,3);
 const O=new Int32Array(un*2);for(let i=0;i<un;i++){let[x,y,z]=[N[i*3],N[i*3+1],N[i*3+2]];const s=Math.abs(x)+Math.abs(y)+Math.abs(z)||1;x/=s;y/=s;z/=s;if(z<0){const a=(1-Math.abs(y))*(x<0?-1:1),b=(1-Math.abs(x))*(y<0?-1:1);x=a;y=b}O[i*2]=Math.round(x*1023);O[i*2+1]=Math.round(y*1023)}h.nor=planes(O,un,2);
 if(U)h.uv=planes(Int32Array.from(take(U,2,Float32Array),v=>Math.round(v*8191)),un,2);if(C)h.col=bytes(take(C,p.col,Uint8Array),un,p.col),h.cw=p.col;
 if(K){const k=take(K,8,Uint8Array);h.skin=bytes(k,un,8)}
 {/* index = how far below the highest number so far */const o=[];let top=0;for(const v of I){o.push(top-v);if(v===top)top++}const u=new Uint8Array(o.length*2);for(let i=0;i<o.length;i++){u[i]=o[i]&255;u[i+o.length]=o[i]>>8}h.idx=put(u)}
 h.morphs=[];for(const[m,a]of Mo){const d=take(a,3,Float32Array);let mx=1e-6;for(const v of d)mx=Math.max(mx,Math.abs(v));const q=mx/2047,ids=[],vs=[];for(let i=0;i<un;i++){const v=[0,1,2].map(c=>Math.round(d[i*3+c]/q));if(v.some(x=>x))ids.push(i),vs.push(...v)}h.morphs.push({name:m,n:ids.length,q,ids:planes(ids,ids.length,1),d:planes(vs,ids.length,3)})}
 tris+=I.length/3;console.log(p.name,'points',un,'triangles',I.length/3);head.parts.push(h)}
const j=Buffer.from(JSON.stringify(head)),pad=Buffer.alloc((4-(j.length+4)%4)%4,32),l=Buffer.alloc(4);l.writeUInt32LE(j.length+pad.length);const raw=Buffer.concat([l,j,pad,...chunks.map(c=>Buffer.from(c))]),z=zlib.gzipSync(raw,{level:9});fs.writeFileSync(out,z);console.log('triangles',tris,'raw',(raw.length/1024)|0,'kB, packed',(z.length/1024)|0,'kB')
