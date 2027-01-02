// What The Crypt looks like: the wall with its arches full of bones, the candles, the moon that falls in from above, and every coffin, bone and stone that comes down.
// The things are light models that carry a portrait made with great care (tools/crypt): colour, slope, and how deep, rough and metal every spot is.
import * as T from 'three';
import {V,R,rnd,flames} from '../lobby/js/kit.js';
import {unpack} from '../shared/unpack.js';
import {AIR,lit,surfaces,web} from '../shared/stone.js';
import {CANDLE,stuff,spectre,things} from '../shared/things.js';
const here=f=>new URL(f,import.meta.url).href+new URL(import.meta.url).search,std=o=>new T.MeshStandardMaterial(o);
export async function furnish(r,root){const[S,{P,geo},B]=await Promise.all([surfaces(r,['wall','brick','trim','oak','iron','the-crypt/tex/bones']),things(r),unpack(here('wall.bin'))]),X=B.extra;
 const M={wall:lit(std({...S.wall}),{stone:1,grain:13}),brick:lit(std({...S.brick,color:'#8a8c98'}),{stone:1,grain:6.1}),trim:lit(std({...S.trim}),{stone:1,grain:3.1}),oak:lit(std({...S.oak}),{grain:5.1,rough:.12}),iron:lit(std({...S.iron,metalness:.35}),{grain:2.3,rough:.12}),bones:lit(std({...S.bones}),{grain:5.3,rough:.10}),wax:lit(std({normalMap:S.trim.normalMap,normalScale:new T.Vector2(.2,.2),color:'#a8977a',roughness:.62,emissive:'#6a3c14',emissiveIntensity:.30}),{grain:2,rough:.05})};
 const wings=[];for(const p of B.parts){const o=new T.Mesh(B.geo[p.name],M[p.mat]);if(!p.name.endsWith('@mid'))wings.push(o);o.castShadow=/^(wall|trim)@mid/.test(p.name);o.receiveShadow=true;o.matrixAutoUpdate=false;root.add(o)}
 /* the one in the middle is the last to go out, and the first to burn again */X.flames.sort((a,b)=>Math.abs(a[0])-Math.abs(b[0]));const F=flames(X.flames.map(f=>[f[0],f[1]+.022,f[2]]));F.userData.big=.72;root.add(F);{const W_=web();for(const[x,y,z,ry,s]of X.webs){const o=new T.Mesh(new T.PlaneGeometry(s,s).translate(s/2,-s/2,0),W_);o.position.set(x,y,z);o.rotation.y=ry;root.add(o)}}
 const plain=stuff(P),around=[-1,0,1].map(s=>s?stuff(P,{near:{uC:{value:X.flames.filter(f=>f[0]*s>3).sort((a,b)=>b[3]-a[3]).slice(0,6).map(f=>new T.Vector4(f[0],f[1]+.05,f[2],f[3]))}}}):plain);for(const[x,y,z,ry,k]of X.heads){const o=new T.Mesh(geo.head,around[x<-3?0:x>3?2:1]);o.scale.setScalar(k);o.position.set(x,y+.40*k,z);o.rotation.y=ry;o.castShadow=o.receiveShadow=true;root.add(o);if(Math.abs(x)>3)wings.push(o)}
 /* REST IN PIECES */{const g=new T.PlaneGeometry(4,.5,16,2),u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*.997+.0015,.9+.1*(.01+.98*u.getY(i)));const o=new T.Mesh(g,plain);o.position.set(0,-.25,.128);o.receiveShadow=true;root.add(o)}
 return{M,P,geo,X,F,plain,/** the arches with bones, which you do not see on a narrow screen */wings:v=>wings.forEach(o=>o.visible=v)}}
/** light that throws shadows: an old lantern that hangs in front of the wall, and the moon that falls in from above */
export function lamps(root){const key=new T.SpotLight('#ffcf9a',500,40,.50,.55,1.9);key.position.set(-5.6,11.2,7.4);key.target.position.set(.15,3.5,-.3);key.castShadow=true;key.shadow.camera.near=6;key.shadow.camera.far=22;key.shadow.bias=-.0006;key.shadow.normalBias=.012;
 const moon=new T.SpotLight('#9dbdff',240,30,.26,.5,1.4);moon.position.set(.9,14.5,-.12);moon.target.position.set(-.05,0,-.30);moon.castShadow=true;moon.shadow.camera.near=4;moon.shadow.camera.far=18;moon.shadow.bias=-.0008;moon.shadow.normalBias=.012;root.add(key,key.target,moon,moon.target);return{key,moon}}
export {V,R,rnd,T,AIR,CANDLE,stuff,spectre};
