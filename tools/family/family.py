"""What the portraits share: somebody who sits for the painter, hair, clothes, light, and the picture itself."""
import sys,os;sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),d) for d in('.','../count','../cast')]
import numpy as np,time,flesh,geo,mh
from studio import Studio
from people import person,stand
from skin import smooth,fbm,noise,cells
t0=time.time();say=lambda *a:print(f'{time.time()-t0:5.0f}s',*a,flush=True)
U='expression/units/caucasian/'
def both(n,w):return{n.replace('*','l'):w,n.replace('*','r'):w}
def rotY(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rotX(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rotZ(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
class Sitter:
    """somebody from the MakeHuman base, standing, turned for the painter: the body by `body`, the head a bit further by `turn`, `tip` forward and `tilt` to the side"""
    def __init__(s,who,body=0.,turn=0.,tip=0.,tilt=0.,face={},**k):
        s.V,s.T,s.F=person(**who);
        for n,w in face.items():mh.apply(s.V,n,w)
        s.r,s.P,s.W,s.piv=stand(s.V,**k);n=len(s.V);R=rotY(turn)@rotX(tip)@rotZ(tilt);s.Rb=rotY(body);neck=s.piv[3];head=s.piv[4]
        s.morph={};s.blink=s._delta({U+'eye-left-closure':1,U+'eye-right-closure':1});
        # the head turns on the neck: full for the head, half way in the neck
        y=s.P[:,1];k=smooth(neck[1]+.05,head[1]+.25,y)*(np.abs(s.P[:,0])<1.6);s.k=k;s.Rh=R;s.pivot=neck+[0,.3,0]
        s.P0=s.P.copy();s.E0=np.array([s._eye(g) for g in('helper-l-eye','helper-r-eye')]);s.P=s.turned(s.P,k);s.E=np.array([s._eye(g) for g in('helper-l-eye','helper-r-eye')]);s.ER=s.er
    def _delta(s,m):
        d=np.zeros_like(s.V)
        for n,w in m.items():i,e=mh.target(n);np.add.at(d,i,e*w)
        return d
    def turned(s,P,k):
        """points of the standing body, in the pose of the portrait; k = how much they follow the head"""
        q=P-s.pivot;from scipy.spatial.transform import Rotation as Ro;v=Ro.from_matrix(s.Rh).as_rotvec();R=Ro.from_rotvec(np.asarray(k)[...,None]*v).as_matrix();return (np.einsum('...ij,...j->...i',R,q)+s.pivot)@s.Rb.T
    def _eye(s,g):
        i=np.unique([j for f,_ in s.F[g] for j in f]);p=s.P[i];c=(p.max(0)+p.min(0))/2;A=np.c_[2*p,np.ones(len(p))];x=np.linalg.lstsq(A,(p*p).sum(1),rcond=None)[0];s.er=float(np.sqrt(x[3]+x[:3]@x[:3]));return x[:3]
    @property
    def M(s):return s.Rb@s.Rh
    def drape(s,p):
        """cloth made on the standing body, turned along with the neck and the head"""
        p=np.asarray(p,float);return s.turned(p,smooth(s.piv[3][1]+.05,s.piv[4][1]+.25,p[...,1])*(np.abs(p[...,0])<1.6))
    def world(s,p,k=1.):return s.turned(np.asarray(p,float),np.full(np.shape(p)[:-1],k))
# ---------- hair ----------
from mathutils.bvhtree import BVHTree
from mathutils import Vector
nz=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
class Scalp:
    """the skull without ears as a round map: how far the skin lies from the middle of the head in every direction. Works in the numbers of the standing body; out() brings points to the portrait"""
    def __init__(s,sit,low=6.3):
        import hair;V0=flesh.ref();e=hair.earset();q=geo.quads([f for f,_ in sit.F['body'] if all(V0[i,1]>low for i in f) and not all(i in e for i in f)]);q,i=geo.compact(q);q2,A=geo.subdiv(q,len(i));s.sit=sit;s.P=np.asarray(A@sit.P0[i]);s.Q=q2;s.ref=np.asarray(A@V0[i]);s.N=geo.normals(s.P,geo.tris(q2))
        s.C=sit.P0[i].mean(0)*0+(sit.P0[np.argmin(np.linalg.norm(V0-[0,9.15,.35],axis=1))]*.42+(sit.E0.mean(0)+[0,.0,-.95])*.58);s.C[0]=0;s.t=BVHTree.FromPolygons([Vector(p) for p in s.P],[list(map(int,f)) for f in q2])
        n,m=90,180;th=np.linspace(0,np.pi,n);ph=np.linspace(-np.pi,np.pi,m+1);D=np.stack([np.sin(th)[:,None]*np.sin(ph),np.cos(th)[:,None]*np.ones(m+1),np.sin(th)[:,None]*np.cos(ph)],-1);R=np.zeros((n,m+1))
        for a in range(n):
            for b in range(m+1):h=s.t.ray_cast(Vector(s.C+D[a,b]*6),Vector(-D[a,b]));R[a,b]=np.linalg.norm(np.array(h[0])-s.C) if h[0] is not None else np.nan
        bad=np.isnan(R);
        if bad.any():
            from scipy import ndimage as nd;j=nd.distance_transform_edt(bad,return_distances=False,return_indices=True);R=R[j[0],j[1]]
        from scipy.ndimage import gaussian_filter;s.R=gaussian_filter(R,1.2,mode=('nearest','wrap'));from scipy.interpolate import RegularGridInterpolator as G;s.f=G((th,ph),s.R)
    def r(s,d):d=nz(d);return s.f(np.stack([np.arccos(np.clip(d[...,1],-1,1)),np.arctan2(d[...,0],d[...,2])],-1))
    def at(s,d,h=0.):d=nz(d);return s.C+d*(s.r(d)+h)[...,None]
    def dir(s,p):return nz(np.asarray(p)-s.C)
    def out(s,p):return s.sit.world(p)
    def roots(s,w,n,R):
        """n places on the skin; w(ref) = how likely"""
        t=geo.tris(s.Q);c=s.ref[t].mean(1);ar=np.linalg.norm(np.cross(s.P[t[:,1]]-s.P[t[:,0]],s.P[t[:,2]]-s.P[t[:,0]]),axis=1)*np.maximum(w(c),0);k=R.choice(len(t),n,p=ar/ar.sum());u=R.random((n,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);g=lambda A:A[t[k,0]]*(1-u[:,:1]-u[:,1:])+A[t[k,1]]*u[:,:1]+A[t[k,2]]*u[:,1:]
        return g(s.P),g(s.ref),nz(g(s.N))
def clump(G,R,n,pull=.7,start=.1,root=None):
    """hairs near each other at the root come together further on: that makes locks"""
    from scipy.spatial import cKDTree;r=G[:,0] if root is None else root;k=R.choice(len(G),n,replace=False);j=k[cKDTree(r[k]).query(r)[1]];t=np.linspace(0,1,G.shape[1]);w=(pull*smooth(start,.9,t))[None,:,None];return G*(1-w)+G[j]*w,j
def wave(G,R,amp,freq,grow=True):
    """gentle waves, a bit different for every hair"""
    n,k,_=G.shape;t=np.linspace(0,1,k);T=nz(np.gradient(G,axis=1));a=nz(np.cross(T,nz(R.normal(size=(n,1,3)))));b=np.cross(T,a);p=R.uniform(0,6.3,(n,2,1));f=R.uniform(.7,1.3,(n,2,1))*freq;g=(t if grow else np.ones(k))[None]*amp;return G+(a*(np.sin(t*f[:,0]+p[:,0])*g)[...,None]+b*(np.sin(t*f[:,1]+p[:,1])*g)[...,None])
def slerp(a,b,t):o=np.arccos(np.clip((a*b).sum(-1),-1,1))[:,None];so=np.sin(o)+1e-9;return (np.sin((1-t)*o)/so)[...,None]*a[:,None]+(np.sin(t*o)/so)[...,None]*b[:,None]
def dye(R,n,c,light=.35,odd=None,share=0.):
    """a colour per hair"""
    o=np.asarray(c)*np.exp(R.normal(0,light,(n,1)));
    if odd is not None:k=R.random(n)<share;o[k]=np.asarray(odd)*np.exp(R.normal(0,.2,(k.sum(),1)))
    return np.clip(o,.002,.95)
# ---------- clothes ----------
class Body:
    """the standing body as something to lay cloth on"""
    def __init__(s,sit,low=9.):
        q=geo.quads([f for f,_ in sit.F['body'] if all(sit.P0[i,1]>low for i in f)]);q,i=geo.compact(q);s.P=sit.P0[i];s.Q=q;s.N=geo.normals(s.P,geo.tris(q));s.t=BVHTree.FromPolygons([Vector(p) for p in s.P],[list(map(int,f)) for f in q]);s.sit=sit
    def cast(s,o,d):h=s.t.ray_cast(Vector(o),Vector(d));return None if h[0] is None else np.array(h[0])
    def ring(s,c,axis,n,phi=None,far=3.):
        """where the skin lies around a point: n directions, phi 0 = to the front"""
        ax=nz(np.asarray(axis,float));f=np.array([0,0,1.]);f=nz(f-ax*(f@ax));x=np.cross(ax,f);o=[];
        for a in(np.linspace(0,2*np.pi,n,endpoint=False) if phi is None else phi):d=f*np.cos(a)+x*np.sin(a);h=s.cast(c+d*far,-d);o.append(h if h is not None else c+d*.5)
        return np.array(o)
    def shell(s,keep,off,sub=2,fold=None,calm=0):
        """cloth over the skin where keep(P) holds; off = distance (number or function), fold(P,N) adds folds"""
        k=keep(s.P);f=s.Q[k[s.Q].all(1)];f,i=geo.compact(f);P=s.P[i]+s.N[i]*(off(s.P[i]) if callable(off) else off)[...,None] if callable(off) else s.P[i]+s.N[i]*off
        if calm:
            # cloth does not follow every muscle
            from scipy import sparse;E=np.concatenate([f[:,[a,(a+1)%4]] for a in range(4)]);E=np.concatenate([E,E[:,::-1]]);m=sparse.csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(P),)*2);d=sparse.diags(1/np.maximum(np.asarray(m.sum(1)).ravel(),1))@m;u,c=np.unique(np.sort(np.concatenate([f[:,[a,(a+1)%4]] for a in range(4)]),1),axis=0,return_counts=True);rim=np.unique(u[c==1])
            for _ in range(calm):Q=.5*P+.5*(d@P);Q[rim]=P[rim];P=Q
        for _ in range(sub):f,A=geo.subdiv(f,len(P));P=np.asarray(A@P)
        if fold is not None:N=geo.normals(P,geo.tris(f));P=P+N*np.asarray(fold(P,N))[:,None]
        return P,f
def grid(G,wrap=False):h,w=G.shape[:2];i=np.arange(h*w).reshape(h,w);j=np.roll(i,-1,1) if wrap else i[:,1:];a=i if wrap else i[:,:-1];return G.reshape(-1,3),np.stack([a[:-1],j[:-1],j[1:],a[1:]],-1).reshape(-1,4),np.stack(np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h)),-1).reshape(-1,2)
def orb(c,r,n=40):th=np.linspace(0,np.pi,n//2);ph=np.linspace(0,2*np.pi,n,endpoint=False);g=np.stack([np.sin(th)[:,None]*np.cos(ph),np.sin(th)[:,None]*np.sin(ph),np.cos(th)[:,None]*np.ones(n)],-1)*r+np.asarray(c);return grid(g,True)[:2]
def inside(p,line):
    """how far inside the hair a place on the skull is (dm, about); line: angle from the front, height"""
    line=np.asarray(line,float);c=np.array([0,8.1,.42]);a=np.degrees(np.arctan2(np.abs(p[...,0]),p[...,2]-c[2]));h=np.interp(a,line[:,0],line[:,1]);sl=np.interp(a,line[:,0],np.abs(np.gradient(line[:,1],line[:,0])));r=np.hypot(p[...,0],p[...,2]-c[2]);k=sl*57.3/np.maximum(r,.35);return (p[...,1]-h)/np.sqrt(1+k*k)
def brows(s,R,n,wid=1.,up=0.,arch=0.,inn=0.,outr=0.,far=.96,L=(.09,.15),thick=.0030,out=.02):
    """eyebrows, hair by hair, on the standing head"""
    sc=Body(s,13.);V0=flesh.ref();G=[]
    from scipy.spatial import cKDTree;i=np.where((V0[:13380,1]>7.9)&(V0[:13380,1]<8.6)&(V0[:13380,2]>.9))[0];t=cKDTree(V0[i])
    for sd in(1,-1):
        for _ in range(n):
            u=R.random()**.9*far;q=np.array([sd*(.135+.5*u),8.085+up+(.125+arch)*np.sin(min(1,u*1.05)*1.75)+.05*u*u+inn*(1-u)**2-outr*u*u+R.uniform(-1,1)*(.032+.016*np.sin(u*3.1))*wid*(1-.72*smooth(.5,1,u)),1.35]);d,j=t.query(q,4);w=1/(d+.02);w/=w.sum();c=s.P0[i[j]].T@w+(q-V0[i[j]].T@w)*[.95,1,0];h=sc.t.ray_cast(Vector(c+[0,0,1.2]),Vector([0,0,-1]))
            if h[0] is None:continue
            m=np.array(h[0]);N=np.array(h[1]);N=N if N[2]>0 else -N;a=np.radians(np.interp(u,[0,.2,.5,1],[66,36,16,4])+R.normal(0,7));v=np.array([sd*np.cos(a),np.sin(a),0]);v-=N*(v@N);l=R.uniform(*L)*(1-.3*u);x=np.linspace(0,1,6)[:,None];G.append(m+v*l*x+N*(.004+out*np.sin(x*2.3))+np.array([0,-1,0])*.03*l*x*x)
    return np.array(G),thick*(1-.85*np.linspace(0,1,6)**1.5)
def lashes(s,R,n,L=.10,low=.5,thick=.0022):
    """along the edge of the upper and the lower lid"""
    V0=flesh.ref();G=[];i=np.where((V0[:13380,2]>1.0)&(np.abs(np.hypot(np.abs(V0[:13380,0])-.279,V0[:13380,1]-7.998)-.13)<.07))[0];P=s.P0[i]
    for e,sd in zip(s.E0,(1,-1)):
        k=np.sign(P[:,0])==np.sign(e[0]);p=P[k];r=np.linalg.norm(p-e,axis=1);p=p[np.argsort(r)[:max(18,int(k.sum()*.45))]];a=np.arctan2(p[:,1]-e[1],(p[:,0]-e[0])*np.sign(e[0]));o=np.argsort(a);a=a[o];p=p[o]
        for _ in range(n):
            up=R.random()<.68;t=R.uniform(.25,2.75) if up else R.uniform(-2.5,-.5);w=np.exp(-((np.angle(np.exp(1j*(a-t))))/.16)**2)+1e-9;c=(p*w[:,None]).sum(0)/w.sum();d=c-e;f=nz(d*[1.1,1.,.75]+np.array([np.sign(e[0])*.05*np.cos(t),0,.06]));l=L*(1 if up else low)*R.uniform(.7,1.15)*(.75+.25*np.cos(t));x=np.linspace(0,1,6)[:,None];G.append(c+f*l*x+np.array([0,(1 if up else -.6),.1])*l*.55*x*x)
    return np.array(G),thick*(1-.9*np.linspace(0,1,6))
class Portrait:
    def __init__(s,quick,h=6.0):s.q=quick;s.S=Studio(480,640,48) if quick else Studio(960,1280,72);s.R=np.random.default_rng(7);s.tex=640 if quick else 2048;s.h=h
    def head(s,sit,spec,low=5.4,wide=2.4,**k):
        s.sit=sit;h=s.hd=flesh.head(sit.V,sit.T,sit.F,sit.P,s.tex,spec,low,wide);S=s.S;s.skin=S.mat('skin',**{**dict(sub=.35,radius=(.05,.018,.010),tex=S.image(h['C'],'c',True),rtex=S.image(h['R'],'r',True),bump=S.image(h['h'],'h',True),dist=1.,strength=.9,spec=.45),**k});s.face=S.mesh('head',h['P'],h['Q'],s.skin,uv=h['uv']);return h
    def eyes(s,c=(.74,.70,.66)):
        S=s.S;s.white=S.mat('white',c,.25,sub=.2,radius=(.03,.02,.015),spec=.3);s.balls=[S.mesh('eye',*orb(e,s.sit.ER*.995,48),s.white) for e in s.sit.E]
    def close(s):
        """the same head with the eyes shut: the lids slide over the ball"""
        t=s.sit;p=t.P0+t.blink
        for e in t.E0:v=p-e;n=np.linalg.norm(v,axis=1);k=(n<t.ER+.012)&(n>.05)&(v[:,2]>.02);p[k]=e+v[k]/n[k,None]*(t.ER+.012)
        P=t.turned(p,t.k);h=s.hd;q=np.asarray(h['A']@P[h['ids']])[h['si']];me=s.face.data;from studio import B;me.vertices.foreach_set('co',B(q).astype(np.float32).ravel());me.update()
    def hang(s,to=(0,0,0),dist=22,key=900,fill=70,rim=420,warm=(1,.86,.70),side=-1,low=6.5):
        """camera and light; to: how far the middle of the picture lies from between the eyes"""
        S=s.S;c=s.c=s.sit.E.mean(0);t=c+np.asarray(to,float);S.camera(t+[0,.15,dist],t,s.h,dist);S.area(c+[side*7.5,low,9],c,key,5,warm);S.area(c+[-side*9,0,8],c,fill,8,(.72,.82,1));S.area(c+[-side*5.5,4.5,-8],c+[0,-1,0],rim,3.2,(1,.88,.75));S.sky((.55,.5,.5),.05)
    def finish(s,name,extra=None):
        S=s.S;a=S.shoot();say('open');E=S.see(s.sit.E);up=S.see(s.sit.E+[0,s.sit.ER,0]);o=dict(open=a,eyes=np.c_[E[:,:2],np.abs(up[:,1]-E[:,1])])
        u0=E[:,0].min()-.10;u1=E[:,0].max()+.10;v0=E[:,1].min()-.055;v1=E[:,1].max()+.065;o['band']=np.array([u0,v0,u1,v1])
        # where the ball of the eye can be seen: everything else black, the ball gives light
        import bpy;S.sc.cycles.use_denoising=False;em=S.mat('e',(0,0,0),1,emit=(1,1,1));ol={}
        for b in s.balls:ol[b]=b.data.materials[0];b.data.materials[0]=em
        L=[x for x in S.sc.objects if x.type=='LIGHT'];[setattr(x,'hide_render',True) for x in L];S.sky((0,0,0),0);o['mask']=S.shoot((u0,v0,u1,v1),32)[...,0]
        for b,m in ol.items():b.data.materials[0]=m
        [setattr(x,'hide_render',False) for x in L];S.sky((.55,.5,.5),.05);S.sc.cycles.use_denoising=True;s.close();o['shut']=S.shoot((u0,v0,u1,v1),48 if s.q else 96);say('shut');np.savez_compressed(name+'.npz',**{k:(v.astype(np.float32) if hasattr(v,'astype') else v) for k,v in o.items()})
