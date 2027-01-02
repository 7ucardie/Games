"""Clothes and things for the figures: everything is laid over a standing body and knows which bone it belongs to."""
from people import *
import numpy as np,geo,json,os
from scipy.spatial import cKDTree
from scipy import sparse
from skimage import measure
smooth=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
nz=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def h1(i,j,k,s=0):
    h=(i*374761393+j*668265263+k*2147483647+s*1274126177)&0xffffffff;h=((h^(h>>13))*1274126177)&0xffffffff;return((h^(h>>16))&0xffff)/65535.
def noise(p,f=1.,s=0):
    q=np.asarray(p)*f+50;i=np.floor(q).astype(np.int64);t=q-i;t=t*t*(3-2*t);o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o=o+h1(i[...,0]+a,i[...,1]+b,i[...,2]+c,s)*(t[...,0] if a else 1-t[...,0])*(t[...,1] if b else 1-t[...,1])*(t[...,2] if c else 1-t[...,2])
    return o
def fbm(p,f=1.,n=3,s=0):
    o=0;a=.5;w=0
    for k in range(n):o=o+a*noise(p,f*2.03**k,s+k*17);w+=a;a*=.5
    return o/w
# ---------- distance shapes, for numpy ----------
smin=lambda a,b,k:np.minimum(a,b)-np.maximum(k-np.abs(a-b),0)**2/(4*k)
smax=lambda a,b,k:-smin(-a,-b,k)
ball=lambda P,c,r:np.linalg.norm(P-np.asarray(c),axis=-1)-r
def egg(P,c,r):q=(P-np.asarray(c))/np.asarray(r);a=np.linalg.norm(q,axis=-1);b=np.linalg.norm(q/np.asarray(r),axis=-1)+1e-9;return a*(a-1)/b
def bone(P,a,b,r,s=None):
    s=r if s is None else s;a,b=np.asarray(a,float),np.asarray(b,float);ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1);return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-r-(s-r)*t
def carve(f,lo,hi,d):
    lo,hi=np.asarray(lo,float),np.asarray(hi,float);n=np.ceil((hi-lo)/d).astype(int)+1;g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*d for i in range(3)],indexing='ij'),-1);v,t,_,_=measure.marching_cubes(f(g),0,spacing=(d,d,d));return v+lo,t
class Fig:
    def __init__(s,V,T,F,**k):
        s.V=V;s.F=F;s.r,s.P,s.W,s.piv=stand(V,**k);s.parts=[];q=geo.quads([f for f,_ in F['body']]);s.body=q;s.N=geo.normals(s.P[:19158],geo.tris(q));t=geo.quads([f for f,_ in F['helper-tights']]);t,i=geo.compact(t);s.tq=t;s.tp=s.P[i].copy();s.tw=s.W[i];s.tn=geo.normals(s.tp,geo.tris(t));s.tree=cKDTree(s.P[:13380]);s.ta=s.tw[:,[ID[a+b] for a in('arm','fore','hand') for b in'LR']].sum(1)<.25;s.H=s.P[:13380,1].max();s.low=s.r.P['head'][1]-s.piv[ID['head']][1]
    def at(s,b):return s.piv[ID[b]]
    def tip(s,q,sd):
        """end of a finger and where it points"""
        b=f'finger{q}-3.{sd}';d=s.r.R[b]@(s.r.tail[b]-s.r.head[b]);return s.r.P[b]+d-[0,s.low,0],nz(d)
    def wide(s,b,y,h=.35):
        """how thick an arm or leg is around its axis at bone b"""
        c=s.at(b);k=(np.abs(s.P[:13380,1]-y)<h)&(np.abs(s.P[:13380,0]-c[0])<1.1)&(np.abs(s.P[:13380,2]-c[2])<1.4)&(np.sign(s.P[:13380,0])==np.sign(c[0]));Q=s.P[:13380][k];return np.percentile(np.hypot(Q[:,0]-Q[:,0].mean(),Q[:,2]-Q[:,2].mean()),92)
    def near(s,P,k=4,only=None):
        """the bones of the skin nearest to each point"""
        if only is None:d,j=s.tree.query(P,k=k);W=s.W
        else:i=np.where(only[:13380])[0];d,j=cKDTree(s.P[i]).query(P,k=k);j=i[j]
        w=1/(d+.05);w/=w.sum(1,keepdims=True);return (s.W[j]*w[...,None]).sum(1)
    def solid(s,n,b):W=np.zeros((n,len(NAMES)),np.float32);W[:,ID[b]]=1;return W
    def add(s,P,F,col,mat=(.8,0,0),W=None,bone=None,sm=True,flip=False,two=False,lod=0):
        """col, mat: one value or one per point. mat = roughness, metal, glow. two: thin cloth that you also see from the inside"""
        P=np.asarray(P,float);T=geo.tris(np.asarray(F)) if np.asarray(F).shape[1]==4 else np.asarray(F)
        if flip:T=T[:,::-1]
        n=len(P);W,bone=(np.repeat(np.asarray(bone.w)[None],n,0),None) if hasattr(bone,'w') else (W,bone);C=np.broadcast_to(np.asarray(col,float),(n,3)).copy();M=np.broadcast_to(np.asarray(mat,float),(n,3)).copy();W=s.solid(n,bone) if bone else(s.near(P) if W is None else W);assert len(W)==n,(len(W),n);N=geo.normals(P,T)
        if not sm:P=P[T].reshape(-1,3);C=C[T].reshape(-1,3);M=M[T].reshape(-1,3);W=W[T].reshape(-1,W.shape[1]);T=np.arange(len(P)).reshape(-1,3);N=geo.normals(P,T)
        if two is not False:
            # thin cloth is one layer; the game paints the inside: darker (.02), or in the colour of the lining (.04)
            M[:,1]=.02 if two is True else .04
            if two is not True:s.inner=[round(float(v),4) for v in np.asarray(two,float)]
        s.parts.append([P,T,N,C,M,W,lod])
        return s
    # ---------- skin and cloth taken from the body itself ----------
    def skin(s,keep,col,mat=(.55,0,0),sub=0,push=0.,soft=0):
        """a piece of the body; keep(P) says which points"""
        k=keep(s.P[:19158]);q=s.body[k[s.body].all(1)];q,i=geo.compact(q);P=s.P[i]+s.N[i]*(push(s.P[i])[:,None] if callable(push) else push);W=s.W[i];P=s.relax(P,q,soft)
        for _ in range(sub):q,A=geo.subdiv(q,len(P));P=A@P;W=np.asarray(A@W)
        return s.add(P,q,col(P) if callable(col) else col,mat(P) if callable(mat) else mat,W,lod=1)
    def relax(s,P,q,n):
        if not n:return P
        E,_=geo.edges(q);m=len(P);A=sparse.csr_matrix((np.ones(len(E)*2),(np.concatenate([E[:,0],E[:,1]]),np.concatenate([E[:,1],E[:,0]]))),(m,m));A.data[:]=1;D=sparse.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A;_,Q=geo.edges(q);c=np.bincount(Q.ravel());rim=np.zeros(m,bool);rim[E[c==1].ravel()]=True;k=(~rim)[:,None]*.5
        for _ in range(n):P=P+(D@P-P)*k
        return P
    def cloth(s,keep,col,push=.25,soft=3,sub=1,mat=(.9,0,0),wrinkle=.05,seed=1):
        """tights of the base, made wider: trousers, sleeves, a coat"""
        k=keep(s.tp);q=s.tq[k[s.tq].all(1)];q,i=geo.compact(q);p=s.tp[i];P=p+s.tn[i]*(push(p)[:,None] if callable(push) else push);W=s.tw[i];P=s.relax(P,q,soft)
        for _ in range(sub):q,A=geo.subdiv(q,len(P));P=A@P;W=np.asarray(A@W)
        if wrinkle:N=geo.normals(P,geo.tris(q));P=P+N*(wrinkle*(np.sin(P[:,1]*5+6*noise(P,.9,seed))*noise(P,.7,seed+3)))[:,None]
        return s.add(P,q,col(P) if callable(col) else col,mat(P) if callable(mat) else mat,W,lod=1)
    # ---------- pieces that hang ----------
    def waist(s,y,h=.55):return s.tp[(np.abs(s.tp[:,1]-y)<h)&s.ta]*[1,0,1]
    def skirt(s,y0,y1,col,r=lambda t:0,flare=1.2,open_=0.,folds=9,deep=.16,nu=64,nv=12,mat=(.92,0,0),off=.32,torn=0.,seed=2,front=0.,back=0.,arc=None,two=True):
        """from the waist down; moves with the legs and with bones of its own"""
        a=np.linspace(*(arc or(open_,2*np.pi-open_)),nu+1);ring=[]
        for f in a:
            d=np.array([np.sin(f),0,np.cos(f)]);Q=s.waist(y0);c=np.array([0,0,s.piv[0][2]+.35]);ring.append(c+d*((Q-c)@d).max())
        ring=np.array(ring);c=np.array([0,0,s.piv[0][2]+.35]);G=[];t=np.linspace(0,1,nv+1);low=y1+torn*(fbm(np.stack([np.sin(a)*3,np.cos(a)*3,a*0],1),1.6,3,seed)-.5)*2-front*np.maximum(np.cos(a),0)-back*np.maximum(-np.cos(a),0)
        for v in t:
            d=ring-c;l=np.linalg.norm(d,axis=1)[:,None];w=off+flare*v**.85+r(v)+deep*v**.7*np.sin(a*folds+2*np.sin(a*3+seed));p=c+d/l*(l+w[:,None]);p[:,1]=y0+(low-y0)*v;G.append(p)
        G=np.array(G);i=np.arange(G[...,0].size).reshape(nv+1,nu+1);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)[:,::-1];P=G.reshape(-1,3);v=np.repeat(t,nu+1);an=np.tile(a,nv+1);W=np.zeros((len(P),len(NAMES)),np.float32);k=smooth(.05,.6,v);side=np.sin(an);fr=np.cos(an);wl=np.maximum(side,0)**2;wr=np.maximum(-side,0)**2;wf=np.maximum(fr,0)**2;wb=np.maximum(-fr,0)**2;W[:,0]=1-k;leg=.52*k;W[:,ID['tailL']]=wl*(k-leg);W[:,ID['tailR']]=wr*(k-leg);W[:,ID['front']]=wf*(k-leg);W[:,ID['back']]=wb*(k-leg);W[:,ID['legL']]=leg*smooth(-.5,.5,side);W[:,ID['legR']]=leg*(1-smooth(-.5,.5,side));return s.add(P,q,col(P,v) if callable(col) else col,mat,W,two=two)
    def cape(s,y0,length,col,r0=1.15,width=2.6,arc=(.75,2*np.pi-.75),nu=56,nv=10,folds=7,deep=.14,lift=.42,bone='chest',arms=.55,torn=0.,mat=(.92,0,0),seed=4,lining=True):
        """over the shoulders; length 3 = to the elbow"""
        a=np.linspace(arc[0],arc[1],nu+1);c=np.array([0,y0,s.at('neck')[2]-.12]);t=np.linspace(0,1,nv+1);G=[];K=s.tp[s.tp[:,1]>y0-6.5];Kn=s.tn[s.tp[:,1]>y0-6.5];L=length*(1+torn*(fbm(np.stack([np.sin(a)*4,np.cos(a)*4,a*0],1),1.4,3,seed)-.5)*2)
        d=np.stack([np.sin(a),0*a,np.cos(a)],1);p=c+d*r0*np.array([1.05,1,.95]);p[:,1]+=.05;G.append(p.copy());st=1/nv;T=cKDTree(K)
        for v in t[1:]:
            q=p+d*(st*L*(.75*(1-v)**.6+.10))[:,None]+np.array([0,-1,0])*(st*L*(.35+.62*v))[:,None]
            for _ in range(3):D,j=T.query(q);n=Kn[j];e=((q-K[j])*n).sum(1);push=np.maximum(lift+.06-e,0)*(D<1.6);q=q+n*push[:,None]
            q=q+d*(deep*st*3*np.sin(a*folds+seed)*v)[:,None];p=q;G.append(p.copy())
        G=np.array(G)
        for _ in range(2):G[1:-1,1:-1]=(G[1:-1,1:-1]*2+G[:-2,1:-1]+G[2:,1:-1]+G[1:-1,:-2]+G[1:-1,2:])/6
        i=np.arange(G[...,0].size).reshape(nv+1,nu+1);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)[:,::-1];P=G.reshape(-1,3);v=np.repeat(t,nu+1);W=s.near(P);k=smooth(.1,.9,v)*(1-arms);W=W*(1-k[:,None]*.9);W[:,ID['cape']]+=k*.9;return s.add(P,q,col(P,v) if callable(col) else col,mat,W,two=lining)
    def hat(s,prof,col,at=None,n=40,brim=lambda a,r:0*a,tilt=(-.08,0,0),mat=(.85,0,0),bend=None,sc=1.):
        """turned on a lathe: (radius, height); brim(angle, radius) lifts the edge"""
        p=np.asarray(prof,float)*sc;a=np.linspace(0,2*np.pi,n,endpoint=False);r=p[:,:1];G=np.stack([np.sin(a)[None]*r*.97,np.repeat(p[:,1:],n,1)+brim(a[None]+0*r,r+0*a[None]),np.cos(a)[None]*r*1.08],-1)
        if bend is not None:G=bend(G)
        from pose import rot as R;M=R(X,tilt[0])@R(Z,tilt[2]);c=s.crown() if at is None else np.asarray(at);P=G.reshape(-1,3)@M.T+c;m=len(p);i=np.arange(m*n).reshape(m,n);j=np.roll(i,-1,1);q=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4);v=np.repeat(np.arange(m)/(m-1),n);return s.add(P,q,col(P,v,np.repeat(p[:,0],n)) if callable(col) else col,mat,bone='hat')
    def crown(s,drop=1.05):h=s.at('head');k=s.P[:13380];k=k[(k[:,1]>s.H-1.2)];return np.array([0,s.H-drop,(k[:,2].max()+k[:,2].min())/2])
    # ---------- loose things ----------
    def tube(s,path,r,col,n=8,mat=(.7,0,0),bone=None,W=None,closed=False):
        p=np.asarray(path,float);m=len(p);r=np.broadcast_to(r,(m,));t=np.gradient(p,axis=0) if not closed else np.roll(p,-1,0)-np.roll(p,1,0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;u=np.cross(t,[.13,.31,.9]);u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(t,u);a=np.linspace(0,2*np.pi,n,endpoint=False);g=p[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*v[:,None])
        if W is not None and np.ndim(W)==2:W=np.concatenate([W,W[:1]]) if closed else np.concatenate([W[:1],W,W[-1:]])
        if closed:g=np.concatenate([g,g[:1]])
        else:g=np.concatenate([p[:1,None].repeat(n,1),g,p[-1:,None].repeat(n,1)])
        m=len(g);i=np.arange(m*n).reshape(m,n);j=np.roll(i,-1,1);q=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4);return s.add(g.reshape(-1,3),q,col,mat,W=None if bone or W is None else np.repeat(W,n,0),bone=bone)
    def lathe(s,c,ax,prof,col,n=18,mat=(.6,0,0),bone='hips'):
        z=nz(ax);x=nz(np.cross([.1,.2,1],z)) if abs(z[2])<.9 else nz(np.cross([0,1,.1],z));y=np.cross(z,x);a=np.linspace(0,2*np.pi,n,endpoint=False);p=np.asarray(prof,float);g=np.asarray(c)+p[:,None,:1]*(np.cos(a)[None,:,None]*x+np.sin(a)[None,:,None]*y)+p[:,None,1:]*z;m=len(p);i=np.arange(m*n).reshape(m,n);j=np.roll(i,-1,1);q=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4);return s.add(g.reshape(-1,3),q,np.repeat(np.asarray(col,float),n,0) if np.ndim(col)==2 else col,mat if np.ndim(mat)==1 else np.repeat(np.asarray(mat,float),n,0),bone=bone)
    def orb(s,c,r,col,mat=(.5,0,0),bone='head',n=12,m=8,sq=(1,1,1)):
        th=np.linspace(0,np.pi,m);ph=np.linspace(0,2*np.pi,n,endpoint=False);g=np.stack([np.sin(th)[:,None]*np.sin(ph)*sq[0],np.cos(th)[:,None]*np.ones(n)*sq[1],np.sin(th)[:,None]*np.cos(ph)*sq[2]],-1)*r+np.asarray(c);i=np.arange(m*n).reshape(m,n);j=np.roll(i,-1,1);q=np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4);return s.add(g.reshape(-1,3),q,col,mat,bone=bone)
    def box(s,c,h,col,mat=(.7,0,0),bone='hips',R=np.eye(3),bev=.0):
        h=np.asarray(h,float);v=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)])*h;q=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]);return s.add(v@np.asarray(R).T+np.asarray(c),q,col,mat,bone=bone,sm=False)
    def sculpt(s,f,lo,hi,d,col,mat=(.7,0,0),bone=None,W=None):
        P,T=carve(f,lo,hi,d);return s.add(P,T,col(P) if callable(col) else col,mat(P) if callable(mat) else mat,W=W(P) if callable(W) else W,bone=bone,lod=1)
    def strips(s,roots,dirs,L,w,col,bone=None,W=None,droop=.6,seed=1,mat=(.95,0,0),n=3):
        """straw, fur, rags: thin leaves that start at roots"""
        R=np.random.default_rng(seed);roots=np.asarray(roots,float);dirs=np.asarray(dirs,float);dirs/=np.linalg.norm(dirs,axis=1)[:,None]+1e-9;m=len(roots);L=np.broadcast_to(L,(m,))*R.uniform(.7,1.3,m);w=np.broadcast_to(w,(m,));sd=np.cross(dirs,R.normal(size=(m,3)));sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-9;P=[];t=np.linspace(0,1,n+1)
        for v in t:c=roots+dirs*(L*v)[:,None]+np.array([0,-1,0])*(L*droop*v*v)[:,None];k=(w*(1-v**1.5*.92))[:,None];P+=[c-sd*k,c+sd*k]
        P=np.stack(P,1).reshape(-1,3);k=2*(n+1);b=np.arange(m)[:,None]*k;q=np.concatenate([b+np.array([[2*i,2*i+1,2*i+3,2*i+2]]) for i in range(n)]);C=np.asarray(col,float);C=np.broadcast_to(C,(m,3)) if C.ndim==1 else C;C=np.repeat(C,k,0)*np.tile(np.repeat(np.linspace(.55,1.1,n+1),2),m)[:,None]
        if W is not None:W=np.repeat(W,k,0)
        return s.add(P,q,C,mat,W=W,bone=bone,two=False)
    # ---------- the end: light in the folds, and out ----------
    def done(s,out,name,tris,scale=.1,extra={}):
        from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
        P=np.concatenate([p[0] for p in s.parts]);o=np.cumsum([0]+[len(p[0]) for p in s.parts]);s.parts=[p for p in s.parts];T=np.concatenate([p[1]+o[i] for i,p in enumerate(s.parts)]);keep=np.concatenate([np.full(len(p[1]),1-p[6]) for p in s.parts]);N,C,M,W=[np.concatenate([p[k] for p in s.parts]) for k in(2,3,4,5)];sc=rs.EmbreeScene();TriangleMesh(sc,P[T].astype(np.float32));[TriangleMesh(sc,q.astype(np.float32)) for q in getattr(s,'also',[])];s.air=sc;g=np.array([[[-60,-.02,-60],[60,-.02,-60],[60,-.02,60]],[[-60,-.02,-60],[60,-.02,60],[-60,-.02,60]]],np.float32);TriangleMesh(sc,g);R=np.random.default_rng(1);a=np.zeros(len(P));w=np.zeros(len(P))
        for d in R.normal(size=(72,3)):
            d/=np.linalg.norm(d);c=N@d;k=np.where(c<0,-1,1)[:,None];dd=d*k;c=np.abs(c);h=sc.run((P+N*.03+dd*.01).astype(np.float32),dd.astype(np.float32),query='DISTANCE');h=np.where(np.isfinite(h)&(h>0)&(h<4.5),h/4.5,1.);a+=c*np.sqrt(h);w+=c
        if not hasattr(s,'nm'): # the ankle bends softly: from foot to shin over a hand's breadth
            for sd in'LR':q=W[:,ID['foot'+sd]]+W[:,ID['shin'+sd]];i=(q>.5)&(P[:,1]<2.6);f=smooth(1.70,.75,P[i,1]);W[i,ID['foot'+sd]]=q[i]*f;W[i,ID['shin'+sd]]=q[i]*(1-f)
        ao=np.clip(a/w*1.15,.08,1);C=np.clip(C*(.90+.20*fbm(P,1.3,3,9))[:,None],0,1);i=np.argsort(-W,1)[:,:2];ww=np.take_along_axis(W,i,1);ww/=ww.sum(1,keepdims=True)+1e-9;sk=np.stack([i[:,0],i[:,1],np.round(ww[:,0]*255)],1)
        T=np.concatenate([T[keep==0],T[keep==1]]);nk=int((keep==1).sum());out.part(name,P*scale,N,T,None,None,np.concatenate([C**(1/2.2),ao[:,None]],1),{},tris,.02,name);d=out.d;np.asarray(sk,np.uint8).tofile(f'{d}/{name}.sk2');np.uint8(np.clip(M*255,0,255)).tofile(f'{d}/{name}.mat3');out.J['parts'][-1].update(sk2=1,mat3=1,keep=nk,**({'err':s.err} if hasattr(s,'err') else {'err':.01}),bones=np.round(s.piv*scale,4).tolist(),**({'inner':s.inner} if hasattr(s,'inner') else {}),**extra);print(name,'points',len(P),'triangles',len(T),'of which fixed',nk,'->',tris,flush=True)

class Beast(Fig):
    """not a person: its own bones, [(name, parent, pivot, end, thickness)]"""
    def __init__(s,bones,soft=.35):
        s.parts=[];s.nm=[b[0] for b in bones];s.id={n:i for i,n in enumerate(s.nm)};s.par=[-1 if b[1] is None else s.id[b[1]] for b in bones];s.piv=np.array([b[2] for b in bones],float);s.end=np.array([b[3] for b in bones],float);s.thick=np.array([b[4] for b in bones],float);s.soft=soft
    def at(s,b):return s.piv[s.id[b]]
    def solid(s,n,b):W=np.zeros((n,len(s.nm)),np.float32);W[:,s.id[b]]=1;return W
    def near(s,P,k=4,only=None):
        D=np.stack([bone(P,a,b+1e-3,r) for a,b,r in zip(s.piv,s.end,s.thick)],1);w=np.exp(-(D-D.min(1,keepdims=True))/s.soft);return w/w.sum(1,keepdims=True)
