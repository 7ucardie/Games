"""Shapes for the cellar: dressed blocks, boards, lathed things, rods, loose stones. All with soft edges, in metres, y is up.
Every shape is (points, normals, uv, tone, triangles). Tone: 0 plain, below 0 dark and damp, above 0 pale and dry."""
import numpy as np
R=np.random.default_rng(5)
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def outward(P,N,I):
    """turns every triangle so that it looks the way its points do"""
    a,b,c=P[I[:,0]],P[I[:,1]],P[I[:,2]];f=(np.cross(b-a,c-a)*(N[I].sum(1))).sum(1)<0;I=I.copy();I[f]=I[f][:,::-1];return I
def grid(nu,nv,o=0):i=np.arange(nu)[:,None]+(nu+1)*np.arange(nv)[None];i=i.T.ravel()+o;return np.r_[np.c_[i,i+1,i+nu+2],np.c_[i,i+nu+2,i+nu+1]]
def lump(P,size,amp,seed):
    """smooth unevenness in space, without a file of noise"""
    r=np.random.default_rng(seed);o=np.zeros(len(P))
    for _ in range(5):k=unit(r.normal(size=3))*6.283/(size*r.uniform(.7,1.6));o+=np.sin(P@k+r.uniform(0,6.283))
    return o*amp/1.6
def block(w,h,d,r=.012,seg=(1,1,1),rough=.003,chip=.35,tone=0.,scale=1.28,turn=False,seed=None):
    """a block w wide (x), h high (y), d deep (z) around the middle; its front looks along +z. The edges are worn, here and there something is missing"""
    seed=int(R.integers(1e9)) if seed is None else seed;q=np.random.default_rng(seed);H=np.array([w,h,d])/2;r=min(r,H.min()*.45);P=[];N=[];T=[];at={};n=0
    for a in range(3):
        b,c=[(1,2),(0,2),(0,1)][a]
        for s in(-1,1):
            nb,nc=seg[b],seg[c];u=np.linspace(-1,1,nb+1)*(H[b]-r);v=np.linspace(-1,1,nc+1)*(H[c]-r);V,U=np.meshgrid(v,u,indexing='ij');p=np.zeros((U.size,3));p[:,a]=s*H[a];p[:,b]=U.ravel();p[:,c]=V.ravel();m=np.zeros_like(p);m[:,a]=s;P.append(p);N.append(m);T.append(grid(nb,nc,n));at[a,s]=(n,nb,nc,b,c);n+=len(p)
    def side(a,sa,b,sb):
        """the points of face a along the edge it shares with face b"""
        o,nb,nc,B,C=at[a,sa]
        if b==B:return o+(nb if sb>0 else 0)+(nb+1)*np.arange(nc+1)
        return o+(nb+1)*(nc if sb>0 else 0)+np.arange(nb+1)
    for a,b in((0,1),(0,2),(1,2)):
        for sa in(-1,1):
            for sb in(-1,1):e=side(a,sa,b,sb);f=side(b,sb,a,sa);T.append(np.r_[np.c_[e[:-1],e[1:],f[1:]],np.c_[e[:-1],f[1:],f[:-1]]])
    for x in(-1,1):
        for y in(-1,1):
            for z in(-1,1):pk=lambda a,sa,b,sb,c,sc:np.intersect1d(side(a,sa,b,sb),side(a,sa,c,sc))[0];T.append(np.array([[pk(0,x,1,y,2,z),pk(1,y,0,x,2,z),pk(2,z,0,x,1,y)]]))
    P=np.concatenate(P);N=np.concatenate(N);I=outward(P,N,np.concatenate(T));x,y,z=P.T;k=np.argmax(np.abs(N),1);sg=np.sign(N[np.arange(len(N)),k]);dz=H[2]-z;UV=np.c_[np.where(k==0,sg*(H[0]+dz),np.where((k==2)&(sg<0),x+w+d,x)),np.where(k==1,sg*(H[1]+dz),y)]
    if turn:UV=UV[:,::-1]
    UV=UV/np.atleast_1d(scale)+q.random(2)
    if chip:
        edge=np.abs(np.abs(P)-H+r).min(1)<r*.01;far=(np.abs(P)>H-r*1.01).sum(1)>=2;bad=far&(q.random(len(P))<chip);P=P-unit(P/np.maximum(H,1e-6))*(bad*q.uniform(.2,1.4,len(P))*r)[:,None]
    if rough:P=P+N*(lump(P,max(w,h,d)*.5+.05,rough,seed)+q.uniform(-.35,.35,len(P))*rough)[:,None]
    return P,N,UV,np.full(len(P),tone+0.),I
def board(l,w,t,r=.006,bend=.004,seg=None,tone=0.,end=True,seed=None):
    """sawn or split oak, l long (x), w wide (y), t thick (z); the grain runs along it"""
    seed=int(R.integers(1e9)) if seed is None else seed;P,N,UV,W,I=block(l,w,t,r,(seg or max(1,round(l/.5)),1,1),.0012,.25,tone,(2.4,1.2),False,seed);q=np.random.default_rng(seed+1);x=P[:,0]/l;P=P.copy();P[:,2]+=bend*(q.uniform(-1,1)*(4*x*x-.5)+q.uniform(-1,1)*np.sin(x*5+q.uniform(0,6))*.5)+q.uniform(-1,1)*bend*.6*P[:,1]/w*x*2;P[:,1]+=bend*q.uniform(-1,1)*(4*x*x-.5);return P,N,UV,W,I
def lathe(prof,n=24,uv=(1,1),tone=0.,sharp=.55,wob=0.,arc=6.283185):
    """a turned thing: prof = [(radius, height), …] from bottom to top"""
    p=np.array(prof,float);d=np.diff(p,axis=0);l=np.hypot(*d.T);nn=np.c_[d[:,1],-d[:,0]]/np.maximum(l,1e-9)[:,None];Q=[];M=[];L=[];s=0;rows=[]
    for i in range(len(p)):
        a=nn[i-1] if i else nn[0];b=nn[i] if i<len(d) else nn[-1];s+=l[i-1] if i else 0
        if a@b>sharp:rows.append([len(Q)]*2);Q.append(p[i]);M.append(a+b);L.append(s)
        else:rows.append([len(Q),len(Q)+1]);Q+=[p[i],p[i]];M+=[a,b];L+=[s,s]
    Q=np.array(Q);M=unit(np.array(M));t=np.linspace(0,arc,n+1);c,si=np.cos(t),np.sin(t);P=np.stack([Q[:,0][:,None]*c,np.repeat(Q[:,1][:,None],n+1,1),Q[:,0][:,None]*si],-1);N=np.stack([M[:,0][:,None]*c,np.repeat(M[:,1][:,None],n+1,1),M[:,0][:,None]*si],-1);r0=max(1e-6,p[:,0].max());UV=np.stack([np.repeat((t*r0/uv[0])[None],len(Q),0),np.repeat((np.array(L)/uv[1])[:,None],n+1,1)],-1)+R.random(2);I=[]
    for i in range(len(p)-1):
        if l[i]<1e-7:continue
        a=rows[i][1]*(n+1)+np.arange(n);b=rows[i+1][0]*(n+1)+np.arange(n);I+=[np.c_[a,a+1,b+1],np.c_[a,b+1,b]]
    P=P.reshape(-1,3);N=N.reshape(-1,3);I=np.concatenate(I);ar=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1);I=I[ar>1e-10]
    if wob:P=P+N*lump(P,.12,wob,int(R.integers(1e9)))[:,None]
    return P,N,UV.reshape(-1,2),np.full(len(P),tone+0.),outward(P,N,I)
def rod(pts,r,n=8,uv=.64,tone=0.,closed=False,flat=1.):
    """iron bent along points; r may change along the way"""
    p=np.array(pts,float);m=len(p);t=unit(np.roll(p,-1,0)-np.roll(p,1,0) if closed else np.gradient(p,axis=0));up=np.array([0,1,0.]) if abs(t[0][1])<.9 else np.array([1.,0,0]);a=unit(np.cross(t[0],up));A=[a]
    for i in range(1,m):a=unit(a-t[i]*(a@t[i]));A.append(a)
    A=np.array(A);B=np.cross(t,A);k=np.linspace(0,6.283185,n+1);r=np.broadcast_to(r,m);P=p[:,None]+(A[:,None]*np.cos(k)[None,:,None]+B[:,None]*np.sin(k)[None,:,None]*flat)*r[:,None,None];N=unit(A[:,None]*np.cos(k)[None,:,None]+B[:,None]*np.sin(k)[None,:,None]/flat);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];UV=np.stack([np.repeat(L[:,None]/uv,n+1,1),np.repeat((k*r.max()/uv)[None],m,0)],-1)+R.random(2);I=grid(n,m-1)
    if closed:a=(m-1)*(n+1)+np.arange(n);b=np.arange(n);I=np.r_[I,np.c_[a,a+1,b+1],np.c_[a,b+1,b]]
    P=P.reshape(-1,3);N=N.reshape(-1,3);return P,N,UV.reshape(-1,2),np.full(len(P),tone+0.),outward(P,N,I)
def ball(n=1):
    """points evenly over a ball"""
    t=(1+5**.5)/2;V=[[-1,t,0],[1,t,0],[-1,-t,0],[1,-t,0],[0,-1,t],[0,1,t],[0,-1,-t],[0,1,-t],[t,0,-1],[t,0,1],[-t,0,-1],[-t,0,1]];F=[[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]];V=[np.array(v)/np.linalg.norm(v) for v in V]
    for _ in range(n):
        mid={};G=[]
        def m(a,b):
            k=(min(a,b),max(a,b))
            if k not in mid:mid[k]=len(V);q=V[a]+V[b];V.append(q/np.linalg.norm(q))
            return mid[k]
        for a,b,c in F:x,y,z=m(a,b),m(b,c),m(c,a);G+=[[a,x,z],[b,y,x],[c,z,y],[x,y,z]]
        F=G
    return np.array(V),np.array(F)
def rock(size,flat=.6,n=1,tone=0.,scale=1.28):
    """a loose stone with broken sides"""
    V,F=ball(n);q=np.random.default_rng(int(R.integers(1e9)));d=np.full(len(V),1.)
    for _ in range(9):a=unit(q.normal(size=3));d=np.minimum(d,q.uniform(.55,.9)/np.maximum(V@a,1e-3))
    P=V*d[:,None]*size*[1,flat,q.uniform(.7,1)];P=P@turn3(q.uniform(0,6.28),0,0).T;f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);N=np.zeros_like(P)
    for i in range(3):np.add.at(N,F[:,i],f)
    N=unit(N);P[:,1]-=P[:,1].min()+size*.06;return P,N,np.c_[P[:,0]+P[:,1]*.6,P[:,2]+P[:,1]*.6]/scale+q.random(2),np.full(len(P),tone+0.),outward(P,N,F)
def turn3(ry=0,rx=0,rz=0):
    c,s=np.cos,np.sin;return np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]])@np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]])@np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]])
def put(s,x=0,y=0,z=0,ry=0,rx=0,rz=0,k=1.):M=turn3(ry,rx,rz);return s[0]*k@M.T+[x,y,z],s[1]@M.T,s[2],s[3],s[4]
def merge(l):
    o=0;I=[]
    for s in l:I.append(s[4]+o);o+=len(s[0])
    return tuple(np.concatenate([s[i] for s in l]) for i in range(4))+(np.concatenate(I),)
def bend(s,f,e=1e-3):
    """moves every point with f and turns the normals along"""
    P,N=s[0],s[1];J=np.stack([(f(P+np.eye(3)[i]*e)-f(P-np.eye(3)[i]*e))/(2*e) for i in range(3)],-1);C=np.linalg.inv(J).transpose(0,2,1);n=unit((C@N[:,:,None])[:,:,0]);q=f(P);flip=np.linalg.det(J).mean()<0;return q,n,s[2],s[3],s[4][:,::-1] if flip else s[4]
# ---------- things ----------
def cask(l=1.5,r=.62,K=22,hoops=(-.90,-.72,-.34,.34,.72,.90),rows=10,tone=0.,seed=None):
    """a cask standing up, l long and r thick in the middle: staves, two heads, hoops. Gives oak and iron"""
    q=np.random.default_rng(int(R.integers(1e9)) if seed is None else seed);b=lambda t:r*(1-.17*t*t);oak=[];iron=[];w=q.uniform(.8,1.2,K);a=np.r_[0,np.cumsum(w)];a=a/a[-1]*6.283185+q.uniform(0,6.28);t=np.linspace(-1,1,rows)
    for j in range(K):
        A=(a[j]+a[j+1])/2;h=(a[j+1]-a[j])/2;k=np.array([-1,-.90,0,.90,1]);dr=np.array([-.007,0,.0012,0,-.007]);ang=A+k*h*.995;rr=b(t)[:,None]+dr+q.uniform(-.0015,.0015);P=np.stack([rr*np.cos(ang),np.repeat((t*l/2)[:,None],5,1),rr*np.sin(ang)],-1).reshape(-1,3);N=unit(np.stack([np.repeat(np.cos(A+k*h*np.array([2.2,1.,1.,1.,2.2]))[None],rows,0),np.repeat(.34*t[:,None]*r/l*2,5,1),np.repeat(np.sin(A+k*h*np.array([2.2,1.,1.,1.,2.2]))[None],rows,0)],-1).reshape(-1,3));UV=np.stack([np.repeat((t*l/2/2.4)[:,None],5,1),np.repeat((k*h*r/1.2)[None],rows,0)],-1).reshape(-1,2)+q.random(2);oak.append((P,N,UV,np.full(len(P),tone+q.uniform(-.28,.22)),outward(P,N,grid(4,rows-1))))
    e=b(1.)
    for s in(-1,1):
        # the rim of the staves, and the head set back in it
        y=s*l/2;oak.append(lathe([(e*.90,y-s*.045),(e*.90,y-s*.002),(e*.995,y-s*.002)] if s>0 else [(e*.995,y-s*.002),(e*.90,y-s*.002),(e*.90,y-s*.045)],K*2,(2.4,1.2),tone-.25));oak.append((lambda P:(P,np.tile([0.,s,0.],(25,1)),P[:,[0,2]]/2.4,np.full(25,-1.),outward(P,np.tile([0.,s,0.],(25,1)),np.c_[np.full(24,24),np.arange(24),(np.arange(24)+1)%24])))(np.r_[np.c_[e*.92*np.cos(np.arange(24)*.2618),np.full(24,y-s*.056),e*.92*np.sin(np.arange(24)*.2618)],[[0,y-s*.056,0]]]));m=6;x=np.r_[0,np.cumsum(q.uniform(.85,1.15,m))];x=(x/x[-1]*2-1)*e*.905
        for i in range(m):
            lo,hi=x[i]+.0015,x[i+1]-.0015;v=np.array([lo,lo+.005,(lo+hi)/2,hi-.005,hi]);dn=np.array([-.005,0,0,0,-.005]);c=np.sqrt(np.maximum((e*.905)**2-v**2,0));u=np.linspace(-1,1,5);P=np.stack([np.repeat(v[None],5,0),np.repeat((y-s*.040+s*dn)[None],5,0),u[:,None]*c[None]],-1).reshape(-1,3);N=np.zeros_like(P);N[:,1]=s;N[:,0]=np.tile([-.6,-.1,0,.1,.6],5);UV=np.c_[P[:,2]/2.4,P[:,0]/1.2]+q.random(2);oak.append((P,unit(N),UV,np.full(len(P),tone+q.uniform(-.22,.18)),outward(P,N,grid(4,4))))
    for g in hoops:
        y=g*l/2;h=.021 if abs(g)<.6 else .018;f=lambda d:b((y+d)/(l/2));iron.append(lathe([(f(-h)+.001,y-h),(f(-h)+.0065,y-h+.002),(f(h)+.0065,y+h-.002),(f(h)+.001,y+h)],36,(.64,.64),0.,.3,.0008));t0=q.uniform(0,6.28);rv=rodhead(.007);iron.append(put(rv,(f(0)+.006)*np.cos(t0),y,(f(0)+.006)*np.sin(t0),-t0+1.5708,0,0))
    return merge(oak),merge(iron)
def rodhead(r):return put(lathe([(r,0),(r*.95,r*.35),(r*.6,r*.62),(0,r*.72)],8,(.64,.64)),0,0,0,0,1.5708)
def bottle(seed,cork=True):
    q=np.random.default_rng(seed);k=q.uniform(.95,1.05);g=lathe([(0,.022),(.030,.006),(.0375,0),(.039,.010),(.039,.175*k),(.034,.200*k),(.0165,.232*k),(.0145,.292*k),(.0180,.294*k),(.0180,.306*k),(.0125,.307*k)],12,(.4,.4),q.uniform(-.2,.5));c=lathe([(.0120,.300*k),(.0120,.314*k),(0,.3145*k)],8,(.4,.4));return g,c
def candle(h=.16,r=.024,seed=0):
    """a burnt candle with its tears, on a little iron dish. Gives wax, iron and where the flame stands"""
    q=np.random.default_rng(seed);w=[lathe([(r*1.35,0),(r*1.12,.010),(r*1.0,h*.35),(r*.96,h*.86),(r*1.02,h*.97),(r*.80,h*1.0),(r*.45,h*.955),(0,h*.945)],14,(.3,.3),0.,.3,.0014)]
    for _ in range(int(q.integers(3,6))):
        a=q.uniform(0,6.28);l=q.uniform(.35,.95)*h;y=np.linspace(h*.985,h*.985-l,6);rr=np.array([.0035,.0042,.0040,.0040,.0052,.0015])*q.uniform(.8,1.3);w.append(rod(np.c_[np.cos(a)*(r*.97+.0006)*np.ones(6),y,np.sin(a)*(r*.97+.0006)*np.ones(6)],rr,7,.3))
    w.append(lathe([(r*2.1*q.uniform(.9,1.15),.0045),(r*1.7,.0095),(r*1.2,.014),(r*.9,.02)],14,(.3,.3),0.,.1,.004));i=[lathe([(0,0),(.056,.0),(.062,.006),(.066,.016),(.062,.017),(.056,.006),(0,.0045)],20,(.64,.64))]
    i.append(rod([[.060,.012,0],[.085,.018,0],[.100,.032,0],[.090,.050,0],[.070,.044,0],[.064,.020,0]],.0032,6));return merge(w),merge(i),h+.052,rod([[0,h*.94,0],[.001,h*.94+.012,0],[.003,h*.94+.021,0]],[.0016,.0014,.0009],5,.1,-1.)
# ---------- the coal room ----------
def chunk(size,tone=0.,seed=None):
    """a lump of coal: it breaks along flat faces with sharp edges"""
    from scipy.spatial import ConvexHull,HalfspaceIntersection
    q=np.random.default_rng(int(R.integers(1e9)) if seed is None else seed);A=turn3(*q.uniform(0,6.283,3));d=unit(np.r_[A,-A,q.normal(size=(6,3))]+q.normal(size=(12,3))*.16);r=np.r_[q.uniform(.50,.95,6),q.uniform(.72,1.,6)]*size;H=ConvexHull(HalfspaceIntersection(np.c_[d,-r],np.zeros(3)).intersections);P=H.points[H.simplices].reshape(-1,3);N=np.repeat(H.equations[:,:3],3,0);a=unit(np.cross(N,np.where(np.abs(N[:,1:2])<.9,[[0,1,0]],[[1,0,0]])));b=np.cross(N,a);k=np.round(N*40)@[1,97,911];uv=np.stack([(P*a).sum(1),(P*b).sum(1)],-1)/.64+np.stack([k*.137%1,k*.271%1],-1)+q.random(2);_,i,j=np.unique(np.round(np.c_[P*2e4,k]).astype(np.int64),axis=0,return_index=True,return_inverse=True);I=j.ravel().reshape(-1,3);return P[i],N[i],uv[i],np.full(len(i),tone+q.uniform(-.35,.30)),outward(P[i],N[i],I)
def tub(seed=7):
    """a bucket full of coal. Gives iron and coal"""
    q=np.random.default_rng(seed);f=lambda y:.205+.062*(y+.36)/.58;iron=[lathe([(0,-.352),(.196,-.352),(.205,-.36),(.212,-.352),(f(-.20),-.20),(f(-.19)+.006,-.198),(f(-.16)+.006,-.162),(f(-.15),-.158),(f(.10),.10),(f(.11)+.006,.102),(f(.14)+.006,.138),(f(.15),.142),(f(.205),.205),(f(.21)+.010,.212),(f(.21)+.010,.226),(f(.21)-.006,.230),(f(.18)-.010,.19),(f(.0)-.010,.02)],30,(.64,.64),0.,.6,.0012)];t=np.linspace(0,np.pi,15);iron.append(rod(np.c_[np.cos(t)*.286,.165+np.sin(t)*.100,np.sin(t)*.275],.0075,7));iron.append(put(lathe([(.020,-.07),(.022,-.05),(.022,.05),(.020,.07)],9,(.64,.64),.4),0,.265,.275,0,0,1.5708))
    for s in(-1,1):iron.append(put(block(.06,.10,.008,.003,(1,1,1),.001,.2,0,.64),s*.272,.155,0,s*1.5708));iron.append(put(rodhead(.012),s*.277,.165,0,s*1.5708))
    for i in range(4):a=i*1.5708+.5;iron.append(put(rodhead(.008),f(.12)*np.cos(a)+.006*np.cos(a),.12,f(.12)*np.sin(a)+.006*np.sin(a),-a+1.5708))
    coal=[lathe([(.262,.10),(.20,.17),(.10,.225),(0,.24)],14,(.64,.64),-.4,.2,.02)]
    for i in range(70):r=.228*np.sqrt(q.random());a=q.uniform(0,6.283);s=q.uniform(.020,.052);coal.append(put(chunk(s,0,int(q.integers(1e9))),r*np.cos(a),.245-.10*(r/.24)**2+s*.1,r*np.sin(a)))
    return merge(iron),merge(coal)
def shovel():
    """standing up, the blade down. Gives oak and iron"""
    o=[rod([[0,.30,0],[.004,.75,.012],[0,1.22,.0]],[.0165,.0155,.0165],9,1.2,.15),put(rod([[-.055,0,0],[.055,0,0]],.0145,8,1.2,.2),0,1.325,0)];i=[bend(block(.25,.34,.006,.002,(6,6,1),.001,.3,.2,.64),lambda p:np.c_[p[:,0]*(1-.30*sm_(.06,.17,-p[:,1])),p[:,1]+.17,p[:,2]+.9*p[:,0]**2+.10*(.17+p[:,1])**2-.01]),rod([[0,.30,.008],[0,.44,.0]],[.024,.0195],9,tone=.2)]
    for s in(-1,1):o.append(rod([[0,1.20,0],[s*.045,1.26,0],[s*.055,1.325,0]],.010,7,1.2,.1))
    return merge(o),merge(i)
def sm_(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def pipe(pts,r,tone=-.1,n=16):
    """an iron pipe along points; where it turns, the points make the bend"""
    return rod(pts,r,n,tone=tone)
def flange(r,d=.05,bolts=6):
    """a collar with bolts, around a pipe along y"""
    l=[lathe([(r*.98,-d/2),(r+.050,-d/2),(r+.056,-d/2+.006),(r+.056,-.003),(r+.050,-.001),(r+.050,.001),(r+.056,.003),(r+.056,d/2-.006),(r+.050,d/2),(r*.98,d/2)],18 if r<.3 else 28,(.64,.64),-.05,.6)]
    for i in range(bolts):
        a=i*6.283185/bolts
        for s in(-1,1):l.append(put(put(rodhead(.013),0,0,0,0,-s*1.5708),(r+.028)*np.cos(a),s*d/2,(r+.028)*np.sin(a)))
    return merge(l)
def gauge(r=.2):
    """a dial that looks along +z, without its needle. Gives iron and the pale face"""
    i=[put(lathe([(r*.60,-.10),(r*.92,-.075),(r*1.12,-.06),(r*1.16,.0),(r*1.12,.035),(r*1.02,.040),(r*.98,.012)],30,(.64,.64),.05,.5),rx=1.5708)];f=put(lathe([(r,.010),(r*.5,.0105),(0,.011)],30,(.3,.3),.3),rx=1.5708)
    for k in range(13):a=-2.3+4.6*k/12;b=k%3==0;i.append(put(put(block(.014 if b else .008,r*(.17 if b else .10),.003,.001,(1,1,1),0,0,-.8,.64),0,r*.84,.014),rz=a))
    i.append(put(lathe([(r*.15,.010),(r*.15,.030),(r*.10,.040),(0,.042)],14,(.64,.64),-.8),rx=1.5708));return merge(i),f
def cart():
    """a small wagon for coal, 2 m along z, on a track of 60 cm. Gives iron, oak and coal"""
    i=[];o=[];c=[];w=lambda y:.40+.16*(y-.50)/.66
    for s in(-1,1):
        i.append(put(bend(block(1.78,.68,.012,.004,(8,4,1),.005,.3,R.uniform(-.2,.1),.64),lambda p:np.c_[p[:,0],p[:,1],p[:,2]+.24*p[:,1]]),s*.48,.84,0,s*1.5708));i.append(put(bend(block(.94,.68,.012,.004,(5,4,1),.005,.3,R.uniform(-.2,.1),.64),lambda p:np.c_[p[:,0]*(1+.34*(p[:,1])),p[:,1],p[:,2]]),0,.84,s*.885,0 if s>0 else 3.14159))
        i.append(rod([[s*.565,1.18,-.90],[s*.565,1.18,.90]],.018,8));i.append(rod([[-.565,1.18,s*.90],[.565,1.18,s*.90]],.018,8))
        for z in(-.58,0,.58):
            i.append(put(bend(block(.05,.68,.014,.003,(1,5,1),.001,.3,0,.64),lambda p:np.c_[p[:,0],p[:,1],p[:,2]+.24*p[:,1]]),s*.492,.84,z,s*1.5708))
            for y in(.58,.72,.86,1.0,1.12):i.append(put(rodhead(.012),s*(.50+.24*(y-.84)),y,z,s*1.5708))
        for x in(-.36,.36):
            i.append(put(block(.05,.68,.014,.003,(1,3,1),.001,.3,0,.64),x,.84,s*.897,0 if s>0 else 3.14159))
            for y in(.60,.80,1.0):i.append(put(rodhead(.012),x,y,s*.905,0 if s>0 else 3.14159))
        o.append(put(board(2.06,.13,.11,.010,.003,5,-.3),s*.26,.40,0,1.5708));i.append(rod([[0,.40,s*1.02],[0,.40,s*1.10],[.03,.385,s*1.16],[0,.36,s*1.18],[-.03,.37,s*1.14]],.013,7))
        z=s*.52;i.append(rod([[-.40,.19,z],[.40,.19,z]],.024,9))
        for x in(-.30,.30):
            g=1 if x>0 else -1;i.append(put(lathe([(.030,-.035),(.055,-.035),(.060,-.012),(.135,-.010),(.145,-.030),(.182,-.030),(.186,.012),(.215,.016),(.215,.030),(.150,.030),(.060,.018),(.055,.045),(0,.047)],26,(.64,.64),.0,.5),x,.19,z,0,0,g*1.5708));i.append(put(block(.10,.16,.10,.012,(1,1,1),.002,.3,-.1,.64),x*.84,.28,z))
    i.append(put(block(.82,1.76,.012,.004,(3,6,1),.002,.2,-.3,.64),0,.50,0,0,1.5708));x,z=np.meshgrid(np.linspace(-.53,.53,15),np.linspace(-.88,.88,23));h=1.10+.20*(1-np.maximum(np.abs(x/.55)**2.2,np.abs(z/.9)**2.2));P=np.c_[x.ravel(),h.ravel(),z.ravel()];P[:,1]+=lump(P,.25,.022,3);N=unit(np.c_[P[:,0]*1.0,np.ones(len(P)),P[:,2]*.5]);c.append((P,N,P[:,[0,2]]/1.6,np.full(len(P),-.2),outward(P,N,grid(14,22))));l=[]
    for _ in range(95):u,v=R.uniform(-.48,.48),R.uniform(-.82,.82);s=.026+.055*R.random()**1.7;l.append(put(chunk(s),u,1.10+.20*(1-max(abs(u/.55)**2.2,abs(v/.9)**2.2))+s*.25,v))
    return merge(i),merge(o),merge(c),merge(l)
