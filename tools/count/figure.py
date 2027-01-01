"""Somebody who sits at the chess board. The Count (build.py), the butler and the maid (guests.py) all start here:
a body from the MakeHuman base sits down and gets a head with a face that moves, eyes, teeth and hands. At the end it is measured how much light reaches every point."""
import time,numpy as np,sitting,geo,bones,mh,skin
from scipy.spatial import cKDTree
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
U='expression/units/caucasian/'
both=lambda n,w=1:{U+n.replace('*','left'):w,U+n.replace('*','right'):w}
FACES={'blink':both('eye-*-closure'),'slit':both('eye-*-slit'),'frown':both('eyebrows-*-down'),'lift':both('eyebrows-*-extern-up'),'worry':both('eyebrows-*-inner-up'),'open':{U+'mouth-open':1},'smile':{U+'mouth-corner-puller':1},'sneer':{U+'mouth-upward-retraction':1},'snarl':{U+'mouth-part-later':1},'purse':{U+'mouth-pursing':1}}
class Figure:
    def __init__(s,V,T,F,ref=None,eyes=None,tex=1024):
        """ref: the same points on the head that the skin is painted on (the Count himself when empty); eyes: their middles and how big they are"""
        s.t0=time.time();s.V,s.T,s.F=V,T,F;s.ref=V if ref is None else ref;s.tex=tex;s.parts=[];s.r,s.G,s.P,s.hw=sitting.seat(V);names,par,piv,s.mp=bones.table(s.r)
        W=bones.merge(s.r.M,s.mp,len(names));s.n=len(names);names+=['jabot','chain'];par+=[1,1];PV=s.G(np.concatenate([piv,np.zeros((2,3))]));PV[-2]=[0,1.5,-6.75];PV[-1]=[0,1.3,-7.2];s.W=s.wide(W);s.B={n:i for i,n in enumerate(names)};s.bones=[[a,b,*np.round(c,4).tolist()] for a,b,c in zip(names,par,PV)];s.E,s.ER=eyes if eyes else (s._eyes() if ref is not None else (np.array([[k*skin.EYE[0],*skin.EYE[1:]] for k in(1,-1)]),.141))
    def wide(s,W):return np.concatenate([W,np.zeros((len(W),2),np.float32)],1)
    def _eyes(s):
        o=[]
        for g in('helper-l-eye','helper-r-eye'):p=s.V[np.unique([j for f,_ in s.F[g] for j in f])];x=np.linalg.lstsq(np.c_[2*p,np.ones(len(p))],(p*p).sum(1),rcond=None)[0];o.append(x[:3]);r=float(np.sqrt(x[3]+x[:3]@x[:3]))
        return np.array(o),r
    def say(s,*a):print(f'{time.time()-s.t0:5.0f}s',*a,flush=True)
    def tohead(s,p):return s.G((p-s.r.head['head'])@s.r.R['head'].T+s.r.P['head'])
    def seat(s,d):return d@s.r.R['head'].T*sitting.S
    def one(s,n,b):return np.tile(np.array([s.B[b],0,0,0,255,0,0,0],np.uint8),(n,1))
    def add(s,name,P,T,N=None,uv=None,sk=None,col=None,morphs={},tris=0,err=.01,mat=None,ao=True):s.parts.append(dict(name=name,P=np.asarray(P,float),T=np.asarray(T),N=geo.normals(P,T) if N is None else N,uv=uv,sk=sk,col=col,morphs=morphs,tris=tris,err=err,mat=mat,ao=ao))
    def delta(s,m):
        d=np.zeros_like(s.V)
        for k,w in m.items():i,e=mh.target(k);np.add.at(d,i,e*w)
        return d
    def cut(s,keep):
        """part of the body, twice as fine, and its place on the skin"""
        L=[(f,t) for f,t in s.F['body'] if keep(f)];q=geo.quads([f for f,_ in L]);qt=geo.quads([t for _,t in L]);q,ids=geo.compact(q);qt,it=geo.compact(qt);q2,A=geo.subdiv(q,len(ids));t2,At=geo.subdiv(qt,len(it),False);return q2,A,ids,t2,np.asarray(At@s.T[it])
    def painted(s,name,paint,uv,sv,P,N,n,q=(86,88)):
        """the picture of a piece of skin: paint(P,N) gives height, colour and shine"""
        at,m=skin.raster(uv,geo.tris(sv),np.concatenate([P,N],1),n);at=skin.spread(at,m);h,C,R=paint(at[...,:3],at[...,3:]/np.linalg.norm(at[...,3:],axis=-1,keepdims=True));x,y=skin.bumps(h,at[...,:3],m);skin.save(name,C,x,y,R,q);s.say(name,'painted')
    def head(s,name,paint,hid=None,low=6.35,q=(86,88),stray=None,wide=1.35):
        """wide: how far the skin goes sideways below the chin; stray: where on the picture the shoulders find their colour, they have no place of their own there"""
        V=s.V;hid=np.zeros(len(V),bool) if hid is None else hid;q2,A,ids,t2,u=s.cut(lambda f:all(s.ref[i,1]>low and abs(s.ref[i,0])<(1.35 if s.ref[i,1]>6.8 else wide) for i in f) and not all(hid[i] for i in f));uv=skin.warp(u)
        if stray:uv[(u[:,0]<.63)|(u[:,1]<.14)|(u[:,1]>.83)]=stray
        Hp=A@s.P[ids];s.Hr=A@s.ref[ids];Hw=np.asarray(A@s.W[ids]);s.HA,s.HI=A,ids;tr=geo.tris(q2);Hn=geo.normals(Hp,tr);D=s.D={k:s.delta(m) for k,m in FACES.items()}
        # half way through a blink the lid has to go around the eye, not through it
        ER=s.ER+.0025
        def lids(p):
            for e in s.E:v=p-e;n=np.linalg.norm(v,axis=1);k=(n<ER+.012)&(n>.05)&(v[:,2]>.02);p[k]=e+v[k]/n[k,None]*(ER+.012)
            return p
        half=lids((V+D['blink']*.5).copy())-V;still=np.abs(D['blink']).max(1)<=1e-4;half[still]=0;full=lids((V+D['blink']).copy())-V;full[still]=0;D['blink']=full;D['half']=half
        sv,si,sj=geo.seams(q2,t2);s.add('head',Hp[si],geo.tris(sv),Hn[si],uv[sj],geo.top4(Hw)[si],None,{k:s.seat(np.asarray(A@d[ids]))[si] for k,d in D.items()},mat='skin');s.say('head',len(si))
        if s.tex:s.painted(name,paint,uv[sj],sv,s.Hr[si],geo.normals(s.Hr,tr)[si],s.tex,q)
    def teeth(s,extra=None):
        for g,n in(('helper-upper-teeth','teeth'),('helper-lower-teeth','jaw'),('helper-tongue','tongue')):
            q=geo.quads([f for f,_ in s.F[g]]);q,i=geo.compact(q);q2,A=geo.subdiv(q,len(i));p=A@s.V[i];t=geo.tris(q2)
            if n=='teeth' and extra:p,t=extra(p,t)
            s.add(n,s.tohead(p),t,None,None,s.one(len(p),'head'),None,{'open':s.seat(np.asarray(A@s.D['open'][i]))} if n!='teeth' else {},mat='tongue' if n=='tongue' else 'teeth')
    def hand(s,name,paint=None,push=0.,mat='hand',q=(86,88)):
        """one hand; the game mirrors it. push: how thick the glove is"""
        V=s.V;hv=(s.hw[:len(V)]>.02)|((V[:,0]>4.25)&(np.arange(len(V))<13380));q2,A,ids,t2,u=s.cut(lambda f:all(V[i,0]>3.9 and hv[i] for i in f));isl=u[:,1]<.205;md=np.median(u[isl,0]);isl&=np.abs(u[:,0]-md)<.14;lo,hi=u[isl].min(0),u[isl].max(0);uv=np.where(isl[:,None],(u-lo)/(hi-lo)*.96+.03,np.array([[.008,.008]]))
        p=A@s.P[ids];hr=A@V[ids];tr=geo.tris(q2);sv,si,sj=geo.seams(q2,t2);N=geo.normals(p,tr);s.add('hand',(p+N*push)[si],geo.tris(sv),N[si],uv[sj],geo.top4(np.asarray(A@s.W[ids]))[si],mat=mat);s.say('hand',len(si))
        if s.tex and paint:r=s.r;J=np.array([[r.head[f'finger{k}-1.L'],r.head[f'finger{k}-2.L'],r.head[f'finger{k}-3.L'],r.tail[f'finger{k}-3.L']] for k in range(1,6)]);s.painted(name,lambda P,N:paint(P,N,J),uv[sj],sv,hr[si],geo.normals(hr,tr)[si],s.tex*3//4,q)
    def wear(s,name,p,f,u,b,fine=False,follow=False,uv=False,col=None,**k):
        """clothes from dress.py: every point comes with the name of its bone. follow: what lies on the chest moves like the cloth below it (s.cloth)"""
        if fine:q2,A=geo.subdiv(f,len(p));p2=A@p;u=np.asarray(A@u);b=b[cKDTree(p).query(p2)[1]];p=p2;f=q2
        sk=np.zeros((len(p),8),np.uint8);near=geo.top4(s.cloth[1][s.cloth[0].query(p)[1]])
        for i,n in enumerate(b):
            if n=='chest' and follow:sk[i]=near[i]
            else:sk[i,0]=s.B[str(n)];sk[i,4]=255
        t=geo.tris(f);a=np.linalg.norm(np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]),axis=1);s.add(name,p,t[a>1e-9],None,u if uv else None,sk,col=None if col is None else np.tile(np.array(col,float),(len(p),1)),**k)
    def hair(s,cap,locks,brows,brow='hair'):
        """from hair.py: a dark cap, locks of hair on top of it, and eyebrows that move along with the forehead"""
        R=s.r.R['head']
        if cap:c,f,i,d=cap;s.add('cap',s.tohead(c),geo.tris(f),None,None,s.one(len(c),'head'),np.stack([np.zeros(len(c)),np.clip(d/.5+.5,0,1),np.zeros(len(c))],1),mat='cap')
        for n,(p,f,u,nn,tg,cl) in(('locks',locks),('brows',brows)):j=cKDTree(s.Hr).query(p)[1];s.add(n,s.tohead(p),geo.tris(f),nn@R.T,u,s.one(len(p),'head'),np.stack([cl[:,0]*0,cl[:,0],cl[:,1],cl[:,2]],1),{k:s.seat(np.asarray(s.HA@s.D[k][s.HI]))[j] for k in('frown','lift','worry')} if n=='brows' else {},mat=brow if n=='brows' else 'hair',ao=n=='locks')
    def light(s,skip=()):
        """how much light reaches every point"""
        sc=rs.EmbreeScene();mir=lambda p:p*np.array([-1,1,1]);b=sitting.BED
        for q in s.parts:
            if q['name'] in skip:continue
            TriangleMesh(sc,q['P'][q['T']].astype(np.float32))
            if q['name']=='hand':TriangleMesh(sc,mir(q['P'])[q['T']].astype(np.float32))
        TriangleMesh(sc,np.array([[[-14,b,-8.7],[14,b,-8.7],[14,b,4]],[[-14,b,-8.7],[14,b,4],[-14,b,4]]],np.float32));rng=np.random.default_rng(1);ds=rng.normal(size=(96,3));ds/=np.linalg.norm(ds,axis=1)[:,None]
        def go(P,N,far=2.2,off=.012):
            n=len(P);a=np.zeros(n);w=np.zeros(n)
            for d in ds:c=(N@d);k=np.where(c<0,-1,1)[:,None];dd=(d[None]*k);c=np.abs(c);h=sc.run((P+N*off+dd*.004).astype(np.float32),dd.astype(np.float32),query='DISTANCE');h=np.where(np.isfinite(h)&(h>0)&(h<far),h/far,1.);a+=c*np.sqrt(h);w+=c
            return a/w
        for q in s.parts:
            a=np.clip((go(q['P'],q['N']) if q['ao'] else np.full(len(q['P']),.8))*1.12,.06,1);c=q['col'];c=np.zeros((len(a),0)) if c is None else c[:,1:];q['col']=np.concatenate([a[:,None],c,np.zeros((len(a),3-c.shape[1]))],1)
        s.say('light')
    def done(s,d):
        o=geo.Out(d);o.J['bones']=s.bones;o.J['extra']=dict(eyes=[[*np.round(s.tohead(e[None])[0],4).tolist(),round(s.ER*sitting.S,4)] for e in s.E],head=np.round(s.r.R['head'],5).tolist())
        for q in s.parts:o.part(q['name'],q['P'],q['N'],q['T'],q['uv'],q['sk'],q['col'],q['morphs'],q['tris'],q['err'],q['mat'])
        for m in'LR':
            for k in range(1,6):a,b=s.G(s.r.P[f'finger{k}-1.{m}']),s.G(s.r.P[f'finger{k}-2.{m}']);e=b-a;e[1]=0;x=np.cross(e/np.linalg.norm(e),[0,-1,0] if k>1 else [(-.8 if m=='L' else .8),-.6,0]);o.J['axes'][f'f{k}{m}']=np.round(x/np.linalg.norm(x),4).tolist()
        o.done();s.say('done')
