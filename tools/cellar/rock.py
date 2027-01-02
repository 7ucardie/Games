"""The walls around the blocks of the rules: cut into small squares, pushed out along the stones in the picture, so that corners are really uneven.
And the light that never moves: candles, moon, everything that bounces, worked out once for every point."""
import json,os,subprocess,sys,numpy as np
from multiprocessing import get_context
from scipy import ndimage as nd
from kit import *
HERE=os.path.dirname(os.path.abspath(__file__));GAME=os.path.abspath(HERE+'/../../the-cellar-below');FLAT=[[2,1],[0,2],[0,1]]
SIZE=dict(wall=(5.6,2.8),brick=(2.4,2.4),floor=(3.2,3.2),trim=(1.28,1.28),oak=(2.4,1.2),iron=(.64,.64),moon=(2.56,2.56),wax=(.3,.3),glass=(.4,.4),coal=(1.6,1.6),lump=(.64,.64))
GREY=dict(wall=.21,brick=.13,floor=.17,trim=.26,oak=.12,iron=.06,moon=.45,wax=.45,glass=.05,coal=.022,lump=.022,ember=.03,sky=0.)
def sm(a,b,x):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def cut(l,q):
    o=[]
    for r in l:
        a,b,c,d=max(r[0],q[0]),max(r[1],q[1]),min(r[2],q[2]),min(r[3],q[3])
        if c-a<1e-5 or d-b<1e-5:o.append(r);continue
        o+=[k for k in([r[0],r[1],r[2],b],[r[0],d,r[2],r[3]],[r[0],b,a,d],[c,b,r[2],d]) if k[2]-k[0]>1e-5 and k[3]-k[1]>1e-5]
    return o
class Room:
    def __init__(s,name,tex):
        s.name=name;s.q=json.loads(subprocess.check_output(['node','--input-type=module','-e',f"import('{GAME}/rooms.js').then(m=>console.log(JSON.stringify(m.{name}())))"]));s.parts={};s.extra=dict(flames=[],windows=[],webs=[]);s.H=np.load(tex+'/wall.npy');s.H=s.H-s.H.mean();s.tex={k:np.load(f'{tex}/{k}.npy') for k in('coal',) if os.path.exists(f'{tex}/{k}.npy')}
    def add(s,mat,*l):
        for q in l:s.parts.setdefault(mat,[]).append(q)
    def relief(s,P,ax,sg,c):
        """how far the stone stands out at these points of a wall, and where they lie in the picture"""
        k=(int(round(c*100))*7919+ax*31+(sg>0)*17)%997/997;u=(-P[:,2] if ax==0 else P[:,0])*sg+k*5.6;v=P[:,1]+k*1.1;h,w=s.H.shape;d=nd.map_coordinates(s.H,[((1-v/2.8)%1)*h-.5,(u/5.6%1)*w-.5],order=1,mode='grid-wrap');return d*1.15+lump(P,1.5,.016,ax*2+(sg>0)+3),np.c_[u/5.6,v/2.8]
    def rock(s,step,roof=(),more=(),gone=()):
        """all walls and floors. step(axis, coordinate) = how fine; roof = boxes where a flat ceiling stays; more = extra pieces of wall (ax, s, c, [low a, low b, high a, high b])"""
        S=[q for q in s.q['solids'] if not q.get('k')];lo=np.min([q['a'] for q in S],0);hi=np.max([q['b'] for q in S],0);F=[list(f) for f in more];inside=lambda p,l:any(all(b[0][i]-1e-4<=p[i]<=b[1][i]+1e-4 for i in range(3)) for b in l)
        for q in S:
            for ax in range(3):
                for g in(1,-1):
                    c=q['b'][ax] if g>0 else q['a'][ax];a,b=FLAT[ax]
                    if c>=hi[ax]-1e-5 or c<=lo[ax]+1e-5:continue
                    l=[[q['a'][a],q['a'][b],q['b'][a],q['b'][b]]]
                    for p in S:
                        if p is not q and (p['a'][ax]<=c+1e-5 and p['b'][ax]>c+1e-5 if g>0 else p['b'][ax]>=c-1e-5 and p['a'][ax]<c-1e-5):l=cut(l,[p['a'][a],p['a'][b],p['b'][a],p['b'][b]])
                    for p in s.q['panels']:
                        if p['ax']==ax and p['s']==g and abs(p['c']-c)<.01:l=cut(l,[*p['lo'],*p['hi']])
                    for r in l:
                        m=[0,0,0];m[ax]=c;m[a]=(r[0]+r[2])/2;m[b]=(r[1]+r[3])/2
                        if (ax!=1 or g>0 or inside(m,roof)) and not inside(m,gone):F.append([ax,g,c,r])
        L=[set(),set(),set()]
        for ax,g,c,r in F:
            a,b=FLAT[ax];L[ax].add(round(c,5));L[a]|={round(r[0],5),round(r[2],5)};L[b]|={round(r[1],5),round(r[3],5)}
        for i in range(3):
            l=sorted(L[i]);o=[l[0]]
            for x,y in zip(l,l[1:]):n=max(1,int(np.ceil((y-x)/step(i,(x+y)/2)-.01)));o+=list(x+(y-x)*np.arange(1,n+1)/n)
            L[i]=np.array(o)
        P=[];K=[];T=[];n=0
        for ax,g,c,r in F:
            a,b=FLAT[ax];U=L[a][(L[a]>=r[0]-1e-5)&(L[a]<=r[2]+1e-5)];W=L[b][(L[b]>=r[1]-1e-5)&(L[b]<=r[3]+1e-5)];vv,uu=np.meshgrid(W,U,indexing='ij');p=np.zeros((uu.size,3));p[:,ax]=c;p[:,a]=uu.ravel();p[:,b]=vv.ravel();P.append(p);K.append(np.full(len(p),ax*2+(g>0)));T.append(grid(len(U)-1,len(W)-1,n));n+=len(p)
        P=np.concatenate(P);K=np.concatenate(K);T=np.concatenate(T);key=np.c_[np.round(P*1e4).astype(np.int64),K];_,i,j=np.unique(key,axis=0,return_index=True,return_inverse=True);j=j.ravel();P=P[i];K=K[i];T=j[T];N=np.zeros_like(P);N[np.arange(len(P)),K//2]=K%2*2-1.;UV=np.zeros((len(P),2));D=np.zeros(len(P))
        for k in np.unique(K):
            ax,g=k//2,k%2*2-1
            if ax==1:m=K==k;UV[m]=np.c_[P[m,0],-P[m,2]*g]/3.2;continue
            for c in np.unique(np.round(P[K==k][:,ax],4)):m=(K==k)&(np.abs(P[:,ax]-c)<1e-3);D[m],UV[m]=s.relief(P[m],ax,g,c)
        # a point on a corner belongs to two walls and moves with both
        _,w=np.unique(np.round(P*1e4).astype(np.int64),axis=0,return_inverse=True);w=w.ravel();O=np.zeros((w.max()+1,3));np.add.at(O,w,N*D[:,None]);Q=P+O[w];W=s.damp(P,N);T=outward(P,N,T)
        for mat,m in(('wall',K//2!=1),('floor',K==3),('roof',K==2)):
            t=T[m[T[:,0]]]
            if len(t):u,x=np.unique(t,return_inverse=True);s.add('wall' if mat=='roof' else mat,(Q[u],N[u],UV[u],W[u],x.reshape(-1,3)))
        for z,p in enumerate(s.q['panels']):
            a,b=FLAT[p['ax']];nu,nv=[max(2,int(np.ceil((p['hi'][i]-p['lo'][i])/.16))) for i in(0,1)];v,u=np.meshgrid(np.linspace(p['lo'][1],p['hi'][1],nv+1),np.linspace(p['lo'][0],p['hi'][0],nu+1),indexing='ij');q=np.zeros((u.size,3));q[:,p['ax']]=p['c'];q[:,a]=u.ravel();q[:,b]=v.ravel();m=np.zeros_like(q);m[:,p['ax']]=p['s'];s.add('moon',(q,m,np.c_[u.ravel()*(1 if z%2 else -1),v.ravel()]/2.56+[z*.37,z*.61],np.zeros(len(q)),outward(q,m,grid(nu,nv))));s.frame(p)
    def damp(s,P,N):
        """water climbs into the stone: dark and wet near the water, blotches elsewhere"""
        t=.10*lump(P,1.1,1.,91)-.42*sm(.25,1.3,lump(P,1.7,1.,92)+.35*lump(P,.5,1.,93));y=P[:,1]
        if s.q.get('heaps'):t=-.16-.16*sm(-.9,1.4,lump(P,2.6,1.,92)+.25*lump(P,.6,1.,93))-.16*(N[:,1]>.5)
        for w in s.q.get('water',[]):
            m=(P[:,0]>w['a'][0]-.6)&(P[:,0]<w['b'][0]+.6)&(P[:,2]>w['a'][1]-.6)&(P[:,2]<w['b'][1]+.6)&(y<0);t=t-m*(.55*sm(4.2,.6,y-w['y'])+.35*sm(.9,.2,y-w['y']+.25*lump(P,.5,1.,94)))
        for q in s.q.get('heaps',[]):
            x,f,z=q['at'];r=min(q['rx'],q['rz']);d=(np.hypot((P[:,0]-x)/q['rx'],(P[:,2]-z)/q['rz'])-1)*r;up=y-f-np.maximum(0,-d/r)*q['h'];b=q['box'];m=(P[:,0]>b[0]-1.6)&(P[:,0]<b[2]+1.6)&(P[:,2]>b[1]-1.6)&(P[:,2]<b[3]+1.6)&(up>-.3);t=t-m*.95*sm(1.5,-.1,np.maximum(d,0)+.25*lump(P,.7,1.,95))*sm(1.1,.0,up+.2*lump(P,.5,1.,96))
        return np.clip(t-.20*(np.abs(N[:,1])<.5)*sm(.55,.0,y)*(y>=-.01),-1,1)
    def frame(s,p):
        """dressed stones around a slab of moonstone, and iron that holds it"""
        ax,g,c=p['ax'],p['s'],p['c'];a,b=FLAT[ax];lo,hi=p['lo'],p['hi'];w=.14;low=ax!=1 and abs(lo[1]-round(lo[1]*2)/2)<1e-6 and lo[1] in(0,3.5)
        def at(u,v,l,h,d=.11,mat=None,z=.0,**k):
            q=[0,0,0];q[ax]=c+g*z;q[a]=u;q[b]=v;rot=dict(ry=(1.5708 if g>0 else -1.5708)) if ax==0 else dict(ry=0 if g>0 else 3.14159) if ax==2 else dict(rx=-1.5708 if g>0 else 1.5708);s.add(mat or 'trim',put(block(l,h,d,.012,(max(1,round(l/.3)),max(1,round(h/.3)),1),.003,.4,R.uniform(-.25,.2),**k),*q,**rot))
        def run(x0,x1,f):
            n=max(1,round((x1-x0)/.55));e=np.r_[0,np.cumsum(R.uniform(.8,1.2,n))];e=x0+(x1-x0)*e/e[-1]
            for i in range(n):f((e[i]+e[i+1])/2,e[i+1]-e[i]-.006)
        z=.012 if ax!=1 else -.035
        for k,o in((hi[1]+w/2,1),(lo[1]-w/2,0)):
            if o or not low:run(lo[0]-w,hi[0]+w,lambda m,l,k=k:at(m,k,l,w,z=z))
        for k in(lo[0]-w/2,hi[0]+w/2):run(lo[1],hi[1],lambda m,l,k=k:at(k,m,w,l,z=z))
        if ax!=1:
            for u in(lo[0],hi[0]):
                for v in((lo[1]+hi[1])/2,hi[1]-.35):at(u+(-.045 if u==lo[0] else .045),v,.13,.045,.014,'iron',.070,scale=.64);s.add('iron',put(rodhead(.011),*[(c+g*.076 if i==ax else (u+(-.08 if u==lo[0] else .08)) if i==a else v) for i in range(3)],**(dict(ry=(1.5708 if g>0 else -1.5708)) if ax==0 else dict(ry=0 if g>0 else 3.14159))))
    # ---------- light ----------
    def light(s,rays=192,amb=.0):
        names=[];l=[]
        for k,v in s.parts.items():names.append(k);l.append(merge(v))
        off=np.cumsum([0]+[len(q[0]) for q in l]);P=np.concatenate([q[0] for q in l]);N=unit(np.concatenate([q[1] for q in l]));F=np.concatenate([q[4]+o for q,o in zip(l,off)]);alb=np.concatenate([np.full(len(q[4]),GREY[k]) for k,q in zip(names,l)]);W=np.concatenate([q[3] for q in l]);moons=s.q.get('moons',[])
        sky=[]
        for w in s.extra['windows']:
            c=np.array(w['at']);n=np.array(w['n']);u,v=([1,0,0],[0,0,1]) if n[1] else (np.cross([0,1,0],n),[0,1,0]);a,b=w['w']*.8,w['h']*.8;c=c-n*1.0;o=len(P)+4*len(sky);sky.append((c+np.array([[-1,-1],[1,-1],[1,1],[-1,1]])@np.stack([np.array(u)*a,np.array(v)*b]),np.array([[0,1,2],[0,2,3]])+o))
        if sky:V=np.r_[P,np.concatenate([q[0] for q in sky])];G=np.r_[F,np.concatenate([q[1] for q in sky])]
        else:V,G=P,F
        print('light:',len(P),'points',len(F),'triangles',len(s.extra['flames']),'candles',flush=True);args=(V,G,P,N,s.extra['flames'],moons,rays);ctx=get_context('fork');cut_=np.array_split(np.arange(len(P)),16)
        global JOB;JOB=args
        with ctx.Pool(2) as p:r=p.map(gather,cut_,1)
        E=np.concatenate([q[0] for q in r]);live=E*[0,0 if getattr(s,'still',0) else 1]/1;E=E-live;D0=np.concatenate([q[1] for q in r]);ao=np.concatenate([q[2] for q in r]);nf=len(F);al=np.r_[alb,np.zeros(len(G)-nf)]/np.pi;FF=np.r_[F,np.zeros((len(G)-nf,3),int)];T=frame_(N);tot=E+live;B=np.zeros_like(E);wd=np.zeros((len(P),3))
        # light that bounces: what a point sees gives back part of what it got itself
        for turn in range(4):
            T0=(tot*(1-.45*np.clip(-W,0,1))[:,None]).astype(np.float32);o=0
            for q in r:
                hit,bar,rot=q[3],q[4],q[6];n=len(hit);h=np.maximum(hit,0);f=FF[h];u,v=bar[...,0:1],bar[...,1:2];rad=(T0[f[...,0]]*(1-u-v)+T0[f[...,1]]*u+T0[f[...,2]]*v)*al[h][...,None];rad[hit<0]=0;rad[hit>=nf]=[0,.55];B[o:o+n]=rad.mean(1)*np.pi
                if turn==3:wd[o:o+n]=np.einsum('nrk,nkj->nj',turned(q[5],rot)*(rad.sum(-1)*np.pi/rays)[...,None],T[o:o+n])
                o+=n
            tot=E+live+B
        tot=E+B;Dv=D0+wd*1.5;L=np.clip(np.linalg.norm(Dv,axis=1)/np.maximum(tot.sum(1),1e-6),0,1);Dv=unit(Dv)
        print('warm up to',tot[:,0].max().round(1),'middle',np.median(tot[:,0]).round(3),'cool up to',tot[:,1].max().round(1),'middle',np.median(tot[:,1]).round(3));o=[]
        for k,a,b,q in zip(names,off,off[1:],l):o.append((k,q,tot[a:b],ao[a:b],Dv[a:b],L[a:b]))
        return o
def frame_(N):
    a=np.where(np.abs(N[:,1:2])<.9,[[0,1,0]],[[1,0,0]]);t=unit(np.cross(a,N));return np.stack([t,np.cross(N,t),N],1)
def turned(d,r):
    c,s=np.cos(r)[:,None],np.sin(r)[:,None];return np.stack([d[None,:,0]*c-d[None,:,1]*s,d[None,:,0]*s+d[None,:,1]*c,np.repeat(d[None,:,2],len(r),0)],-1)
SC=None;KEEP=[]
def gather(ix):
    """for the points ix: direct light of candles, where every ray ends, how closed in it is"""
    global SC
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    V,G,P,N,fl,moons,n=JOB
    if SC is None:SC=rs.EmbreeScene();KEEP.append(TriangleMesh(SC,V[G].astype(np.float32)))
    P,N=P[ix],N[ix];q=np.random.default_rng(int(ix[0]));m=len(P);O=(P+N*.022).astype(np.float32);E=np.zeros((m,2));D=np.zeros((m,3))
    def dark(o,d,far):return SC.run(o.astype(np.float32),d.astype(np.float32),np.maximum(far,0).astype(np.float32),query='OCCLUDED')>=0
    for f in fl:
        v=np.array(f[:3])-O;d=np.linalg.norm(v,axis=1);c=(v*N).sum(1)/d;k=np.flatnonzero((c>0)&(d<16))
        if not len(k):continue
        see=np.zeros(len(k))
        for _ in range(5):w=np.array(f[:3])+q.normal(size=(len(k),3))*.020-O[k];r=np.linalg.norm(w,axis=1);see+=~dark(O[k],w/r[:,None],r-.045)
        e=f[3]*see/5*c[k]/(d[k]**2+.01);E[k,0]+=e;D[k]+=v[k]/d[k][:,None]*e[:,None]
    for w in moons:
        a=np.array(w['from']);ax=unit(np.array(w['to'])-a);v=a-O;d=np.linalg.norm(v,axis=1);u=v/d[:,None];c=(u*N).sum(1);cone=sm(np.cos(w['w']),np.cos(w['w']*(1-.55)),-(u@ax));k=np.flatnonzero((c>0)&(cone>0))
        if not len(k):continue
        see=np.zeros(len(k))
        for _ in range(6):x=a+q.normal(size=(len(k),3))*.10-O[k];r=np.linalg.norm(x,axis=1);b=x/r[:,None];see+=~shut(O[k],b)
        # this light is drawn live, with its sharp shadow: here it only counts for what bounces off, so it is kept apart
        E[k,1]+=w['i']*see/6*c[k]*cone[k]/d[k]**.9
    i=np.arange(n)+.5;r=np.sqrt(i/n);t=i*2.399963;dirs=np.c_[r*np.cos(t),r*np.sin(t),np.sqrt(1-i/n)];rot=q.uniform(0,6.2832,m);W=np.einsum('nrk,nkj->nrj',turned(dirs,rot),frame_(N)).reshape(-1,3);h=SC.run(np.repeat(O,n,0),W.astype(np.float32),output=1);far=np.where(h['primID']<0,9,h['tfar']).reshape(m,n);return E,D,np.sqrt(np.clip(far/1.6,0,1)).mean(1),h['primID'].reshape(m,n).astype(np.int32),np.stack([h['u'],h['v']],-1).reshape(m,n,2).astype(np.float32),dirs,rot
def shut(o,d):
    """is there stone between here and the moon? The pane with the night sky does not count"""
    h=SC.run(o.astype(np.float32),d.astype(np.float32),query='INTERSECT');return (h>=0)&(h<JOB[1].shape[0]-2*len(JOB[5]))
