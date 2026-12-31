"""Puts the body at the table: a chain of bones, two arms that reach for a point, and fingers that lie down."""
import numpy as np, mh
from numpy.linalg import norm
def rot(ax,a):
    x,y,z=np.array(ax,float)/norm(ax);c,s=np.cos(a),np.sin(a);C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def frame(d,n):
    d=d/norm(d);n=n-d*(n@d);n=n/norm(n);return np.stack([d,n,np.cross(d,n)],1)
def log(R):
    a=np.arccos(np.clip((np.trace(R)-1)/2,-1,1))
    if a<1e-6:return np.array([1.,0,0]),0.
    v=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]);return v/norm(v),a
class Rig:
    def __init__(s,V):
        s.B,s.J,s.W=mh.rig();s.head={n:V[s.J[b['head']]].mean(0) for n,b in s.B.items()};s.tail={n:V[s.J[b['tail']]].mean(0) for n,b in s.B.items()}
        s.order=[];todo=list(s.B)
        while todo:
            for n in list(todo):
                p=s.B[n]['parent']
                if p is None or p in s.order:s.order.append(n);todo.remove(n)
        n=len(V);s.names=s.order;s.id={b:i for i,b in enumerate(s.names)};s.M=np.zeros((n,len(s.names)),np.float32)
        for b,l in s.W.items():
            if b in s.id:
                for i,w in l:
                    if i<n:s.M[i,s.id[b]]=w
        # helper parts have weights too; whatever is left without follows its nearest neighbour on the body
        sw=s.M.sum(1);bad=np.where(sw<1e-4)[0];ok=np.where(sw[:13380]>1e-4)[0]
        from scipy.spatial import cKDTree
        if len(bad):s.M[bad]=s.M[ok[cKDTree(V[ok]).query(V[bad])[1]]]
        s.M/=s.M.sum(1,keepdims=True)
    def solve(s,loc,root=np.zeros(3)):
        """loc: bone -> own rotation (world axes, on top of the parent). Gives R and P per bone"""
        s.R={};s.P={}
        for b in s.order:
            p=s.B[b]['parent'];q=loc.get(b)
            if p is None:s.R[b]=np.eye(3) if q is None else q;s.P[b]=s.head[b]+root
            else:s.P[b]=s.R[p]@(s.head[b]-s.head[p])+s.P[p];s.R[b]=s.R[p] if q is None else q@s.R[p]
        return s
    def at(s,b,v):return s.R[b]@(v-s.head[b])+s.P[b]
    def skin(s,V):
        o=np.zeros_like(V)
        for b in s.order:
            w=s.M[:,s.id[b]]
            k=np.where(w>0)[0]
            if len(k):o[k]+=w[k,None]*((V[k]-s.head[b])@s.R[b].T+s.P[b])
        return o
X,Y,Z=np.eye(3)
def seated(V,lean=40,neck=(-14,-14,-12),head=-14,wrist=(2.55,-1.45,.75),pole=(1,-.45,-.55),yaw=24,scale=1.7,spread=1.,root=np.zeros(3),shrug=8,press=0.,bend=None,spreads=(0,0,0,0),thumb=(0,0,0)):
    """all in dm of the body; wrist is where the left wrist goes, measured from the base of the neck (x to his left, y up, z towards the board)"""
    d=np.radians;r=Rig(V);L={}
    for b,k in [('spine05',.3),('spine04',.24),('spine03',.2),('spine02',.15),('spine01',.11)]:L[b]=rot(X,d(lean*k))
    for b,a in zip(['neck01','neck02','neck03'],neck):L[b]=rot(X,d(a))
    L['head']=rot(X,d(head));r.solve(L,root)
    base=r.P['neck01'].copy()
    for sd in 'LR':
        m=np.array([1 if sd=='L' else -1,1,1.]);cl,sh,u1,u2,f1,f2,wr=[n+'.'+sd for n in ['clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist']]
        L[cl]=rot(Z,m[0]*d(shrug))@rot(Y,-m[0]*d(10));r.solve(L,root)
        S=r.P[u1];Wt=base+np.array(wrist)*m;a=norm(r.head[f1]-r.head[u1]);b=norm(r.head[wr]-r.head[f1]);v=Wt-S;D=min(norm(v),(a+b)*.995);v=v/norm(v);x=(a*a-b*b+D*D)/(2*D);h=np.sqrt(max(a*a-x*x,0))
        pl=np.array(pole)*m;pl=pl-v*(pl@v);pl/=norm(pl);E=S+v*x+pl*h;Wt=S+v*D
        u0=r.head[f1]-r.head[u1];f0=r.head[wr]-r.head[f1];n0=np.cross(u0,f0);n1=np.cross(E-S,Wt-E)
        Ru=frame(E-S,n1)@frame(u0,n0).T;Rf=frame(Wt-E,n1)@frame(f0,n0).T
        # the hand: palm down, fingers forward and a little inward
        mc=r.tail['metacarpal2.'+sd];h0=mc-r.head[wr];side=r.tail['metacarpal1.'+sd]-r.tail['metacarpal4.'+sd];p0=np.cross(h0,side)*(1 if sd=='L' else -1)
        fd=np.array([-np.sin(d(yaw))*m[0],-.10-press,np.cos(d(yaw))]);Rh=frame(fd,-Y if True else Y)@frame(h0,p0).T
        # share the twist of the wrist over the lower arm
        T=Rh@Rf.T;ax=(Wt-E)/norm(Wt-E);q,an=log(T);tw=an*(q@ax)
        Rp=r.R[sh];L[u1]=Ru@Rp.T;L[u2]=np.eye(3);L[f1]=rot(ax,tw*.3)@Rf@Ru.T;L[f2]=rot(ax,tw*.45);L[wr]=Rh@(rot(ax,tw*.75)@Rf).T;r.solve(L,root)
        # fingers: bend around the axis across the hand
        for k in range(1,6):
            n1=f'finger{k}-1.{sd}';dr=Rh@(r.tail[f'finger{k}-2.{sd}']-r.head[n1]);dr[1]=0;ax=np.cross(dr/norm(dr),-Y)
            for j in range(1,4):
                n=f'finger{k}-{j}.{sd}';q=np.eye(3)
                if k>1 and bend is not None:q=rot(ax,d(bend[k-2][j-1]))
                if k>1 and j==1:q=rot(Y,d(spreads[k-2])*m[0])@q
                if k==1:q=rot(np.cross(dr/norm(dr),-Y),d(thumb[j-1]))
                L[n]=q
        r.solve(L,root);r.hand={**getattr(r,'hand',{}),sd:(Rh,fd)}
    r.L=L;r.root=root;return r,base
