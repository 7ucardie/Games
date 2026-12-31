"""Everything together: body, clothes, hair and pictures, ready for the packer. Run after cloth.py, dress.py and cape.py."""
import sys,time,numpy as np,bpy,shape,sitting,pose,geo,bones,mh,skin,hair,dress
from scipy.spatial import cKDTree
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
t0=time.time();say=lambda *a:print(f'{time.time()-t0:5.0f}s',*a,flush=True);TEX=0 if 'notex' in sys.argv else 1024
V,T,F=shape.count();r,G,P,hw=sitting.seat(V);S=sitting.S;names,par,piv,mp=bones.table(r);W=bones.merge(r.M,mp,len(names));names+=['jabot','chain'];par+=[1,1];piv=np.concatenate([piv,np.zeros((2,3))]);PV=G(piv);PV[-2]=[0,1.5,-6.75];PV[-1]=[0,1.3,-7.2];W=np.concatenate([W,np.zeros((len(W),2),np.float32)],1);B={n:i for i,n in enumerate(names)}
o=geo.Out('parts');o.J['bones']=[[a,b,*np.round(c,4).tolist()] for a,b,c in zip(names,par,PV)];parts=[]
Rh,Ph,Hh=r.R['head'],r.P['head'],r.head['head'];tohead=lambda p:G((p-Hh)@Rh.T+Ph);one=lambda n,b:np.tile(np.array([B[b],0,0,0,255,0,0,0],np.uint8),(n,1))
def add(name,P,T,N=None,uv=None,sk=None,col=None,morphs={},tris=0,err=.01,mat=None,ao=True,flip=False):parts.append(dict(name=name,P=np.asarray(P,float),T=np.asarray(T),N=geo.normals(P,T) if N is None else N,uv=uv,sk=sk,col=col,morphs=morphs,tris=tris,err=err,mat=mat,ao=ao))
# ---------- head ----------
inh=hair.inside(V);hid=(inh>.16)&(V[:,1]>7.0);ear=hair.earset()
for i in ear:hid[i]=False
L=[(f,t) for f,t in F['body'] if all(V[i,1]>6.35 and abs(V[i,0])<1.35 for i in f) and not all(hid[i] for i in f)]
# the inside of the head (sockets, throat) stays: it is dark there
q=geo.quads([f for f,_ in L]);qt=geo.quads([t for _,t in L]);q,ids=geo.compact(q);qt,it=geo.compact(qt);q2,A=geo.subdiv(q,len(ids));t2,At=geo.subdiv(qt,len(it),False);uv=skin.warp(np.asarray(At@T[it]));Hp=A@P[ids];Hr=A@V[ids];Hw=np.asarray(A@W[ids]);HA,HI=A,ids
tr=geo.tris(q2);Hn=geo.normals(Hp,tr);Hnr=geo.normals(Hr,tr);U='expression/units/caucasian/'
MO={'blink':{U+'eye-left-closure':1,U+'eye-right-closure':1},'slit':{U+'eye-left-slit':1,U+'eye-right-slit':1},'frown':{U+'eyebrows-left-down':1,U+'eyebrows-right-down':1},'lift':{U+'eyebrows-left-extern-up':1,U+'eyebrows-right-extern-up':1},'worry':{U+'eyebrows-left-inner-up':1,U+'eyebrows-right-inner-up':1},'open':{U+'mouth-open':1},'smile':{U+'mouth-corner-puller':1},'sneer':{U+'mouth-upward-retraction':1},'snarl':{U+'mouth-part-later':1},'purse':{U+'mouth-pursing':1}}
def delta(m):
    d=np.zeros_like(V)
    for k,w in m.items():
        i,e=mh.target(k);np.add.at(d,i,e*w)
    return d
D={k:delta(m) for k,m in MO.items()};seat=lambda d:d@Rh.T*S
# half way through a blink the lid has to go around the eye, not through it
E=np.array([[s*skin.EYE[0],*skin.EYE[1:]] for s in(1,-1)]);ER=.1435
def lids(p):
    for e in E:
        v=p-e;n=np.linalg.norm(v,axis=1);k=(n<ER+.012)&(n>.05)&(v[:,2]>.02);p[k]=e+v[k]/n[k,None]*(ER+.012)
    return p
half=lids((V+D['blink']*.5).copy())-V;move=np.abs(D['blink']).max(1)>1e-4;half[~move]=0;full=lids((V+D['blink']).copy())-V;full[~move]=0;D['blink']=full;D['half']=half
sv,si,sj=geo.seams(q2,t2);morphs={k:seat(np.asarray(A@d[ids]))[si] for k,d in D.items()}
add('head',Hp[si],geo.tris(sv),Hn[si],uv[sj],geo.top4(Hw)[si],None,morphs,mat='skin');say('head',len(si))
if TEX:
    st=geo.tris(sv);at,m=skin.raster(uv[sj],st,np.concatenate([Hr,Hnr],1)[si],TEX);at=skin.spread(at,m);h,C,R=skin.face(at[...,:3],at[...,3:]/np.linalg.norm(at[...,3:],axis=-1,keepdims=True));x,y=skin.bumps(h,at[...,:3],m);skin.save('face',C,x,y,R);say('face painted',m.mean().round(2))
# ---------- eyes, teeth ----------
o.J['extra']['eyes']=[[*np.round(tohead(e[None])[0],4).tolist(),round(.141*S,4)] for e in E];o.J['extra']['head']=np.round(Rh,5).tolist()
for g,n in(('helper-upper-teeth','teeth'),('helper-lower-teeth','jaw'),('helper-tongue','tongue')):
    q=geo.quads([f for f,_ in F[g]]);q,i=geo.compact(q);q2,A2=geo.subdiv(q,len(i));p=A2@V[i];mm={'open':seat(np.asarray(A2@D['open'][i]))} if n!='teeth' else {};t=geo.tris(q2)
    if n=='teeth':
        FP=[p];FT=[t];c=len(p)
        for s in(1,-1):
            for x,L_,w in((.128,.155,.030),(.062,.075,.026)):
                an=np.linspace(0,2*np.pi,12,endpoint=False);v=np.linspace(0,1,8);z0=1.392-.05*(x>.1);g=np.stack([np.stack([s*x+np.cos(an)*w*(1-k**1.7*.96)-s*.006*k,np.full(12,7.30-L_*k),z0+np.sin(an)*w*.8*(1-k**1.7*.96)+.012*np.sin(k*2)],1) for k in v]).reshape(-1,3);j=np.arange(96).reshape(8,12);a=j[:-1].ravel();b=np.roll(j,-1,1)[:-1].ravel();e=np.roll(j,-1,1)[1:].ravel();f=j[1:].ravel();FP.append(g);FT.append(np.concatenate([np.stack([a,b,e],1),np.stack([a,e,f],1)])+c);c+=96
        p=np.concatenate(FP);t=np.concatenate(FT)
    add(n,tohead(p),t,None,None,one(len(p),'head'),None,mm,mat='tongue' if n=='tongue' else 'teeth')
# ---------- one hand; the game mirrors it ----------
hv=(hw[:len(V)]>.02)|((V[:,0]>4.25)&(np.arange(len(V))<13380));L=[(f,t) for f,t in F['body'] if all(V[i,0]>3.9 and hv[i] for i in f)];q=geo.quads([f for f,_ in L]);qt=geo.quads([t for _,t in L]);q,ids=geo.compact(q);qt,it=geo.compact(qt);q2,A=geo.subdiv(q,len(ids));t2,At=geo.subdiv(qt,len(it),False);u=np.asarray(At@T[it]);isl=u[:,1]<.205;md=np.median(u[isl,0]);isl&=np.abs(u[:,0]-md)<.14;lo,hi=u[isl].min(0),u[isl].max(0);uvh=np.where(isl[:,None],(u-lo)/(hi-lo)*.96+.03,np.array([[.008,.008]]));print('hand island',isl.sum(),'of',len(u),lo.round(3),hi.round(3))
hp=A@P[ids];hr=A@V[ids];tr=geo.tris(q2);sv,si,sj=geo.seams(q2,t2);add('hand',hp[si],geo.tris(sv),geo.normals(hp,tr)[si],uvh[sj],geo.top4(np.asarray(A@W[ids]))[si],mat='hand');say('hand',len(si))
if TEX:
    J=np.array([[r.head[f'finger{k}-1.L'],r.head[f'finger{k}-2.L'],r.head[f'finger{k}-3.L'],r.tail[f'finger{k}-3.L']] for k in range(1,6)]);at,m=skin.raster(uvh[sj],geo.tris(sv),np.concatenate([hr,geo.normals(hr,tr)],1)[si],TEX*3//4);at=skin.spread(at,m);h,C,R=skin.hand(at[...,:3],at[...,3:]/np.linalg.norm(at[...,3:],axis=-1,keepdims=True),J);x,y=skin.bumps(h,at[...,:3],m);skin.save('hand',C,x,y,R);say('hand painted')
# ---------- coat and cape ----------
z=np.load('coat.npz');q2,A=geo.subdiv(z['F'],len(z['P']));cp=A@z['P'];cw=np.asarray(A@bones.merge(z['A'],mp,len(names)-2));cw=np.concatenate([cw,np.zeros((len(cw),2))],1);keep=cp[q2][:,:,1].max(1)>-3.4;t=geo.tris(q2[keep]);t,i=geo.compact(t);add('coat',cp[i],t,geo.normals(cp,geo.tris(q2))[i],None,geo.top4(cw[i]),tris=13000,err=.012,mat='coat')
z=np.load('cape.npz');q2,A=geo.subdiv(z['F'],len(z['P']));kp=A@z['P'];ku=A@z['uv'];d,j=cKDTree(cp).query(kp,k=6);w=np.exp(-d/.5)[...,None];kw=(cw[j]*w).sum(1)/w.sum(1);arm=sum(kw[:,B[n+s]] for n in('up','fore','hand') for s in'LR');f=np.exp(-np.maximum(d[:,0]-.12,0)/.9)*.9
cut=kw.copy();
for n in('up','fore','hand'):
    for s in'LR':cut[:,B[n+s]]*=f
cut[:,B['chest']]+=arm*(1-f);keep=kp[q2][:,:,1].max(1)>-3.2;t=geo.tris(q2[keep]);t,i=geo.compact(t);n_=geo.normals(kp,geo.tris(q2));edge=np.minimum(ku[:,0],1-ku[:,0]);add('cape',kp[i],t,n_[i],None,geo.top4(cut[i]),np.stack([np.zeros(len(i)),np.clip(edge[i]*18,0,1),ku[i,1]],1),tris=11000,err=.012,mat='cape');say('cloth')
# ---------- the rest of his clothes ----------
tree=cKDTree(cp);hb=[B[f'f{k}{j}L'] for k in range(1,6) for j in(1,2,3)]
fix={'chest':None}
for mat in('cape','silk','gold','linen','lace','ruby','satin','brocade','velvet','nail'):
    z=np.load(f'dress_{mat}.npz');p=z['P'];b=z['b'];f=z['F'];sm=mat in('lace','satin','brocade','silk','cape','linen')
    if sm and mat!='lace':q2,A=geo.subdiv(f,len(p));p2=A@p;u=np.asarray(A@z['uv']);src=cKDTree(p).query(p2)[1];b=b[src];p=p2;f=q2
    else:u=z['uv']
    sk=np.zeros((len(p),8),np.uint8);near=tree.query(p)[1];wn=geo.top4(cw[near])
    for i,n in enumerate(b):
        n=str(n)
        if n=='chest' and mat in('satin','brocade','gold'):sk[i]=wn[i]
        else:sk[i,0]=B[n];sk[i,4]=255
    t=geo.tris(f);a=np.linalg.norm(np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]),axis=1);t=t[a>1e-9];add('x-'+mat,p,t,None,u if mat in('lace','brocade') else None,sk,mat=mat if mat!='cape' else 'cape',tris=14000 if mat=='gold' else 0,err=.01,col=np.stack([np.zeros(len(p)),np.ones(len(p)),np.zeros(len(p))],1) if mat=='cape' else None)
say('clothes')
# ---------- hair ----------
sp,sq=hair.skull(V,F);sn=geo.normals(sp,geo.tris(sq));c,f,i,d=hair.cap(sp,sq,sn);add('cap',tohead(c),geo.tris(f),None,None,one(len(c),'head'),np.stack([np.zeros(len(c)),np.clip(d/.5+.5,0,1),np.zeros(len(c))],1),mat='cap')
p,f,u,n,tg,cl=hair.locks(sp,sq,sn,1900);tw=np.arctan2((tg@Rh.T)[:,0],(tg@Rh.T)[:,2])/6.2832+.5;add('locks',tohead(p),geo.tris(f),n@Rh.T,u,one(len(p),'head'),np.stack([cl[:,0]*0,cl[:,0],cl[:,1],cl[:,2]],1),mat='hair',ao=True)
p,f,u,n,tg,cl=hair.brows(sp,sq,sn);tt=cKDTree(Hr);j=tt.query(p)[1];add('brows',tohead(p),geo.tris(f),n@Rh.T,u,one(len(p),'head'),np.stack([cl[:,0]*0,cl[:,0],cl[:,1],cl[:,2]],1),{k:seat(np.asarray(HA@D[k][HI]))[j] for k in('frown','lift','worry')},mat='hair',ao=False);say('hair')
# ---------- how much light reaches every point ----------
sc=rs.EmbreeScene();mir=lambda p:p*np.array([-1,1,1])
for q in parts:
    if q['name'] in('locks','brows','x-lace'):continue
    TriangleMesh(sc,q['P'][q['T']].astype(np.float32))
    if q['name']=='hand':TriangleMesh(sc,mir(q['P'])[q['T']].astype(np.float32))
tb=np.array([[[-14,sitting.BED,-8.7],[14,sitting.BED,-8.7],[14,sitting.BED,4]],[[-14,sitting.BED,-8.7],[14,sitting.BED,4],[-14,sitting.BED,4]]],np.float32);TriangleMesh(sc,tb)
rng=np.random.default_rng(1);K=96;ds=rng.normal(size=(K,3));ds/=np.linalg.norm(ds,axis=1)[:,None]
def light(P,N,far=2.2,off=.012):
    n=len(P);a=np.zeros(n);w=np.zeros(n)
    for d in ds:
        c=(N@d);s=np.where(c<0,-1,1)[:,None];dd=(d[None]*s);c=np.abs(c);h=sc.run((P+N*off+dd*.004).astype(np.float32),dd.astype(np.float32),query='DISTANCE');h=np.where(np.isfinite(h)&(h>0)&(h<far),h/far,1.);a+=c*np.sqrt(h);w+=c
    return a/w
for q in parts:
    a=light(q['P'],q['N']) if q['ao'] else np.full(len(q['P']),.8)
    a=np.clip(a*1.12,.06,1);c=q['col'];q['col']=a[:,None] if c is None else np.concatenate([a[:,None],c[:,1:]],1)
    if q['col'].shape[1]==2:q['col']=np.concatenate([q['col'],np.zeros((len(a),1))],1)
say('light')
for q in parts:
    c=q['col'];c=np.concatenate([c,np.zeros((len(c),4-c.shape[1]))],1) if c.shape[1]<4 else c;o.part(q['name'],q['P'],q['N'],q['T'],q['uv'],q['sk'],c,q['morphs'],q['tris'],q['err'],q['mat'])
ax={}
for s in'LR':
    for k in range(1,6):
        a,b=G(r.P[f'finger{k}-1.{s}']),G(r.P[f'finger{k}-2.{s}']);d=b-a;d[1]=0;x=np.cross(d/np.linalg.norm(d),[0,-1,0]) if k>1 else np.cross(d/np.linalg.norm(d),[(-.8 if s=='L' else .8),-.6,0]);ax[f'f{k}{s}']=np.round(x/np.linalg.norm(x),4).tolist()
o.J['axes']=ax;o.done();say('done')
