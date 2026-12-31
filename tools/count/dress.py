"""Everything he wears besides the coat and the cape: collar, shirt, jabot, brooch, lapels, waistcoat, cuffs, lace, rings and nails."""
import numpy as np,bpy,geo,shape,sitting
from mathutils.bvhtree import BVHTree
from mathutils import Vector
nz=lambda v:np.asarray(v,float)/np.linalg.norm(v)
UP=np.array([0,1,0.])
C=np.array([0,2.2,-7.9]);A=nz([0,.72,.69]);FW=np.array([0,-A[2],A[1]]);SX=np.array([1.,0,0])
smooth=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
class Cloth:
    """a surface you can lay things on"""
    def __init__(s,P,F):s.t=BVHTree.FromPolygons([Vector(p) for p in P],[list(map(int,f)) for f in F]);s.P=P
    def hit(s,o,d,far=30.):
        h=s.t.ray_cast(Vector(o),Vector(nz(d)),far);return None if h[0] is None else (np.array(h[0]),np.array(h[1]),h[3])
    def near(s,p):h=s.t.find_nearest(Vector(p));return np.array(h[0]),np.array(h[1])
class Part:
    """a grid or a list of grids with one material and one bone per point"""
    def __init__(s,mat):s.mat=mat;s.P=[];s.F=[];s.U=[];s.B=[];s.n=0
    def grid(s,P,U=None,bone='chest',flip=False,wrap=False,cap=False):
        h,w=P.shape[:2];i=np.arange(h*w).reshape(h,w);j=np.roll(i,-1,1) if wrap else i[:,1:];a=i if wrap else i[:,:-1];q=np.stack([a[:-1],j[:-1],j[1:],a[1:]],-1).reshape(-1,4)
        s.add(P.reshape(-1,3),q[:,::-1] if flip else q,(U if U is not None else np.stack(np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h)),-1)).reshape(-1,2),bone);return s
    def add(s,P,F,U=None,bone='chest'):
        s.P.append(np.asarray(P,float));s.F.append(np.asarray(F)+s.n);s.U.append(np.zeros((len(P),2)) if U is None else np.asarray(U,float));s.B+=[bone]*len(P) if isinstance(bone,str) else list(bone);s.n+=len(P);return s
    def done(s):return np.concatenate(s.P),np.concatenate(s.F),np.concatenate(s.U),s.B
def tube(path,r,n=8,closed=False):
    """a round cord along a path; r may change along the way"""
    p=np.asarray(path,float);m=len(p);r=np.broadcast_to(r,(m,));t=np.gradient(p,axis=0) if not closed else np.roll(p,-1,0)-np.roll(p,1,0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;u=np.cross(t,[.13,.9,.31]);u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(t,u);a=np.linspace(0,2*np.pi,n,endpoint=False)
    g=p[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*v[:,None]);return np.concatenate([g,g[:1]]) if closed else g
def ball(c,r,n=14,m=9,sq=(1,1,1),ax=None):
    th=np.linspace(0,np.pi,m);ph=np.linspace(0,2*np.pi,n,endpoint=False);g=np.stack([np.sin(th)[:,None]*np.cos(ph)*sq[0],np.sin(th)[:,None]*np.sin(ph)*sq[1],np.cos(th)[:,None]*np.ones(n)*sq[2]],-1)*r
    if ax is not None:z=nz(ax);x=nz(np.cross([.1,1,.05],z));y=np.cross(z,x);g=g[...,:1]*x+g[...,1:2]*y+g[...,2:]*z
    return g+np.asarray(c)
def lathe(c,ax,prof,n=26):
    """turned on a lathe around ax: list of (radius, height)"""
    z=nz(ax);x=nz(np.cross([.1,1,.05],z));y=np.cross(z,x);a=np.linspace(0,2*np.pi,n,endpoint=False);p=np.asarray(prof,float);return np.asarray(c)+p[:,None,:1]*(np.cos(a)[None,:,None]*x+np.sin(a)[None,:,None]*y)+p[:,None,1:]*z
# ---------------------------------------------------------------------------
def neckline(coat,phi,R,off=.05):
    """where a line around the neck at distance R touches the coat; phi 0 = front"""
    o=[]
    for f in np.atleast_1d(phi):
        d=np.cos(f)*FW+np.sin(f)*SX;h=coat.hit(C+d*R*np.array([1.06,1,1])+A*3.2,-A);o.append((h[0] if h else C+d*R)+A*off)
    return np.array(o)
def smoothloop(p,k=3):
    for _ in range(k):p[1:-1]=(p[:-2]+2*p[1:-1]+p[2:])/4
    return p
OPEN=.78
def cape_ring(coat,phi,off=.05):return smoothloop(neckline(coat,phi,1.42,off))
def collar(coat):
    """the big standing collar of the cape: black outside, red silk inside, gold along the edge"""
    n=72;m=14;u=np.linspace(0,1,n+1);ph=OPEN+(2*np.pi-2*OPEN)*u;b=cape_ring(coat,ph,.0);out=np.cos(ph)[:,None]*FW*np.array([0,.25,1])+np.sin(ph)[:,None]*SX;out/=np.linalg.norm(out,axis=1)[:,None];w=1-np.abs(u-.5)*2
    side=np.exp(-((np.abs(u-.5)-.315)/.085)**2);H=.75+1.75*smooth(0,.3,w)-.25*smooth(.55,1,w)+1.15*side;fl=.55+.55*side+.25*smooth(.5,1,w);t=np.linspace(0,1,m+1)
    up=nz([0,1,.06]);P=b[None]+up*(H[None,:]*t[:,None])[...,None]+out[None]*(fl[None,:]*(t[:,None]**1.55)+.10*np.sin(t[:,None]*np.pi))[...,None]
    P[...,2]+=(.35*smooth(.35,0,w)[None,:]*t[:,None]**1.2) # the points come forward beside his face
    N=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0));N/=np.linalg.norm(N,axis=-1)[...,None]+1e-9;s=np.sign((N*out[None]).sum(-1).mean());N*=s;th=.045
    a=Part('cape').grid(P+N*th,flip=s<0,bone='chest');i=Part('silk').grid(P-N*th,flip=s>0,bone='chest');e=np.concatenate([P[:,0],P[-1,1:-1],P[::-1,-1]]);g=Part('gold').grid(tube(e,.058,8),wrap=True);return[a,i,g]
def shirt(coat,skin):
    """white collar with two wings, and the silk that hangs from his throat"""
    out=[];n=60;ph=np.linspace(.30,2*np.pi-.30,n);H=np.linspace(0,1,8);g=[]
    for h in H:
        row=[]
        for f in ph:
            d=np.cos(f)*FW+np.sin(f)*SX;o=C+A*(-.28+h*.78-.18*np.cos(f));k=skin.hit(o+d*3,-d);r=np.linalg.norm(k[0]-o) if k else .8;row.append(o+d*(min(r,1.3)+.05+.05*h))
        g.append(row)
    g=np.array(g)
    for _ in range(5):g[:,1:-1]=(g[:,:-2]+2*g[:,1:-1]+g[:,2:])/4;g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4
    p=Part('linen');p.grid(g,bone='neck');rim=g[-1];p.grid(tube(rim,.035,6),wrap=True,bone='neck')
    for s in(1,-1):# the wings, folded over at the front
        a=g[-1,0 if s>0 else -1];b=g[-1,7 if s>0 else -8];q=g[2,0 if s>0 else -1]+FW*.42-A*.1+SX*s*.38;W=[];
        for i in np.linspace(0,1,7):W.append([(a*(1-j)+b*j)*(1-i)+q*i+(FW*.10)*np.sin(i*np.pi*.6) for j in np.linspace(0,1,6)])
        p.grid(np.array(W),flip=s>0,bone='neck')
    out.append(p)
    # jabot: four falls of ruffled silk, one over the other
    top=np.array([0,1.52,-6.72]);j=Part('lace');fall=nz([0,-1,-.16])
    for k,(y,L,w0,w1,amp,nw) in enumerate([(.0,.62,.16,.46,.10,5),(.26,.78,.20,.60,.13,6),(.58,.86,.24,.70,.15,7),(.92,.95,.26,.74,.16,7)][::-1]):
        nu,nv=nw*12+1,16;U=np.linspace(-1,1,nu);G=[]
        for v in np.linspace(0,1,nv):
            w=w0+(w1-w0)*v**.7;a=amp*(.35+.65*v);ph=U*np.pi*nw/1.0+k*1.3;x=U*w+.35*a*np.sin(2*ph);z=a*np.sin(ph)+.10*(1-U*U);l=L*v*(1-.16*U*U)+.03*np.sin(ph+.5)*v
            G.append(np.stack([x,np.zeros(nu),z],1)+top+fall*(y+l)[:,None]+np.array([0,0,.30-.07*(3-k)+.10*np.sin(v*np.pi)]))
        j.grid(np.array(G),bone='jabot')
    out.append(j);return out
def brooch():
    c=np.array([0,1.42,-6.36]);d=nz([0,.42,.9]);g=Part('gold').grid(lathe(c-d*.05,d,[[0,0],[.25,0],[.27,.03],[.26,.08],[.22,.10],[.185,.09],[.18,.05]],30)*np.array([1,1,1]),wrap=True,flip=True,bone='jabot')
    for i in range(12):
        a=i*np.pi/6;x=nz(np.cross(UP,d));y=np.cross(d,x);g.grid(ball(c+(x*np.cos(a)+y*np.sin(a))*.285+d*.02,.036,8,6),wrap=True,bone='jabot')
    r=Part('ruby').grid(ball(c+d*.03,.185,26,14,(1,1,.62),d),wrap=True,bone='jabot');return[g,r]
def chain(coat):
    """two lion heads and a chain hold the cape"""
    g=Part('gold');e=[]
    for s in(1,-1):
        p=cape_ring(coat,np.array([s*OPEN*k for k in(.9,1,1.1)]))[1];h=coat.near(p);d=nz(nz(h[1]*np.sign(h[1]@(p-h[0]+A*.1)))+np.array([0,.2,.5]));q=p+d*.14;g.grid(lathe(q-d*.06,d,[[0,0],[.27,0],[.29,.04],[.26,.09],[.2,.1],[.17,.07],[.12,.12],[0,.15]],26),wrap=True,flip=True)
        for i in range(14):a=i*np.pi/7;x=nz(np.cross(UP,d));y=np.cross(d,x);g.grid(ball(q+(x*np.cos(a)+y*np.sin(a))*.255+d*.02,.036,7,5),wrap=True)
        e.append(q+d*.05)
    a,b=e;n=34
    for i in range(n):
        t0,t1=(i+.02)/n,(i+.98)/n;f=lambda t:a*(1-t)+b*t+np.array([0,-.95*4*t*(1-t),1.28*(4*t*(1-t))**.55]);p,q=f(t0),f(t1);d=nz(q-p);c=(p+q)/2;L=np.linalg.norm(q-p)*.66;x=nz(np.cross(d,[0,.3,1]));y=np.cross(d,x);w=x if i%2 else y;an=np.linspace(0,2*np.pi,14,endpoint=False);loop=c+np.cos(an)[:,None]*d*L+np.sin(an)[:,None]*w*L*.55;g.grid(tube(loop,.021,6,True),wrap=True,bone='chain')
    return[g]
def front(coat):
    """lapels and waistcoat, laid on his chest"""
    ax=nz([0,-.80,-.42]);nr=nz([0,-.36,.93]);o0=np.array([0,1.45,-7.1]);out=[]
    def lay(x,s,off):h=coat.hit(o0+SX*x+ax*s+nr*3,-nr);p=h[0] if h else o0+SX*x+ax*s;return p+nr*off
    ns=40;S=np.linspace(-.1,3.6,ns)
    for sd in(1,-1):
        L=[];
        for s in S:
            t=np.clip(s/3.4,0,1);a=.62-.42*t;w=.30+.52*np.sin(np.clip(t*1.15+.1,0,1)*np.pi)**.8*(1-.35*t);notch=.16*np.exp(-((s-.55)/.05)**2);L.append([lay(sd*(a+(w-notch)*k),s,.10*np.sin(min(1,k*1.25+.12)*np.pi*.5)+.02-.05*(k>.98)) for k in np.linspace(0,1,9)])
        L=np.array(L);out.append(Part('satin').grid(L,flip=sd>0));out.append(Part('gold').grid(tube(L[:,-1]+nr*.01,.026,6),wrap=True))
    W=np.array([[lay(x*(.72-.10*np.clip(s/3.4,0,1)),s,.05) for x in np.linspace(-1,1,13)] for s in S]);out.append(Part('brocade').grid(W,np.stack(np.meshgrid(np.linspace(0,1,13),np.linspace(0,2.6,ns)),-1),flip=True));b=Part('gold')
    for s in np.arange(1.0,3.5,.42):p=lay(.07,s,.10);b.grid(ball(p,.085,14,8,(1,1,.55),nr),wrap=True)
    out.append(b);return out
def sleeves(coat,r,G):
    """turned-back cuffs with gold braid, and lace over his hands"""
    out=[];cu=Part('velvet');go=Part('gold');la=Part('lace')
    for s in'LR':
        m=1 if s=='L' else -1;E=G(r.P['lowerarm01.'+s]);W=G(r.P['wrist.'+s]);a=nz(W-E);L=np.linalg.norm(W-E);x=nz(np.cross(UP,a));y=np.cross(a,x);n=44;th=np.linspace(0,2*np.pi,n,endpoint=False);D=np.cos(th)[:,None]*x+np.sin(th)[:,None]*y;rows=[]
        for t in np.linspace(.60,.985,9):
            o=E+a*L*t;rr=[]
            for d in D:h=coat.hit(o+d*2.2,-d,2.15);rr.append(np.linalg.norm(h[0]-o) if h else .7)
            rows.append(np.clip(rr,.45,1.15))
        R=np.array(rows)
        for _ in range(8):R=(np.roll(R,1,1)+2*R+np.roll(R,-1,1))/4;R[1:-1]=(R[:-2]+2*R[1:-1]+R[2:])/4
        R=np.maximum(R,np.roll(R,1,1)*.98);T=np.linspace(0,1,9);fl=(.10+.13*(1-T)**1.3)[:,None];pt=lambda R,t:E+a*(L*t)[:,None,None]+R[...,None]*D[None];tt=np.linspace(.60,.985,9);O=pt(R+fl,tt);I=pt(R+fl-.07,tt)
        for g in(O,I):g[...,1]=np.maximum(g[...,1],sitting.BED+.025)
        cu.grid(O,wrap=True,bone='fore'+s,flip=True);cu.grid(I,wrap=True,bone='fore'+s);cu.grid(np.stack([I[0],O[0]]),wrap=True,bone='fore'+s);cu.grid(np.stack([I[-1],O[-1]]),wrap=True,bone='fore'+s,flip=True)
        for k,rad in((0,.036),(1,.02),(7,.02),(8,.036)):p=(O[k]+(O[k]-pt(R*0,tt)[k])*.012);go.grid(tube(p,rad,7,True),wrap=True,bone='fore'+s)
        for t in(2,4,6):i=int(n*(.12 if m>0 else .38));p=O[t,i];go.grid(ball(p+D[i]*.02,.085,14,8,(1,1,.5),D[i]),wrap=True,bone='fore'+s)
        # lace: two rows of ruffles
        H=G(r.P['wrist.'+s]);hd=nz(G(r.P['finger3-1.'+s])-H);hx=nz(np.cross(UP,hd));hy=np.cross(hd,hx);n=168;th=np.linspace(0,2*np.pi,n,endpoint=False)
        for row,(l,r0,r1,w,amp,back) in enumerate([(1.02,.50,.80,13,.12,-.42),(.74,.52,.86,11,.12,-.42)]):
            g=[];b=[]
            for v in np.linspace(0,1,11):
                q=.5+.5*np.sin(th);rad=(r0+(r1-r0)*v**1.2);wv=amp*v**.8*np.sin(th*w+row);c=H+hd*(back+l*v*(.80+.20*q))[:,None]-hy*.02;p=c+(np.cos(th)*(rad*1.12+wv))[:,None]*hx+(np.sin(th)*(rad*.70+wv*.8)+.05*v)[:,None]*hy;p[:,1]=np.maximum(p[:,1],sitting.BED+.03+.02*(1+np.sin(th*w))*v);g.append(p);b+=['hand'+s if v>.25 else 'fore'+s]*n
            g=np.array(g);U=np.stack(np.meshgrid(np.arange(n)/n*12,np.linspace(0,1,11)),-1);g=np.concatenate([g,g[:,:1]],1);U=np.concatenate([U,U[:,:1]+np.array([12,0])],1);bb=[('hand'+s if v>.25 else 'fore'+s) for v in np.linspace(0,1,11) for _ in range(n+1)];la.grid(g,U,bone=bb,flip=True)
    return[cu,go,la]
def fingers(r,G,P,V,F):
    """long nails, and two rings that have been in the family for a while"""
    na=Part('nail');go=Part('gold');ru=Part('ruby')
    for s in'LR':
        for k in range(1,6):
            b=f'finger{k}-3.{s}';w=r.M[:13380,r.id[b]]>.6;Q=P[:13380][w];a=G(r.P[b]);d=nz(G(r.at(b,r.tail[b]))-a);far=(Q-a)@d;tip=a+d*far.max();up=UP-d*(UP@d);up=nz(up)
            if k==1:up=nz(up+np.array([-.7 if s=='L' else .7,0,0]));up=nz(up-d*(up@d))
            sd=np.cross(d,up);R=np.percentile(np.abs((Q-a)@sd),92);top=np.percentile((Q[far>far.max()*.45]-a)@up,96);L=.46 if k>1 else .40;g=[]
            for v in np.linspace(0,1,11):
                wd=R*.80*(1-.10*v)*(1-smooth(.45,1.02,v)**1.6*.97);c=a+d*(far.max()*.62+v*L)+up*(top*(.93-.10*v)-.16*v*v*L*1.1);g.append([c+sd*wd*u+up*(-.42*wd*u*u*(1.1-.3*v)) for u in np.linspace(-1,1,9)])
            g=np.array(g);na.grid(g,bone=f'f{k}3{s}',flip=False);na.grid(g-up*.022,bone=f'f{k}3{s}',flip=True)
        for k,gem in(((4,1),) if s=='L' else((2,0),(4,1))):
            b=f'finger{k}-1.{s}';a=G(r.P[b]);e=G(r.P[f'finger{k}-2.{s}']);d=nz(e-a);c=a+(e-a)*.62;up=nz(UP-d*(UP@d));sd=np.cross(d,up);an=np.linspace(0,2*np.pi,26,endpoint=False);w=(r.M[:13380,r.id[b]]>.5);Q=P[:13380][w]-c;m=np.abs(Q@d)<.12;Q=Q[m];cx=(Q@sd);cy=(Q@up);R=(np.ptp(cx)/2,np.ptp(cy)/2);c=c+sd*(cx.max()+cx.min())/2+up*(cy.max()+cy.min())/2;loop=c+np.cos(an)[:,None]*sd*(R[0]+.03)+np.sin(an)[:,None]*up*(R[1]+.03);go.grid(tube(loop,.042,8,True),wrap=True,bone=f'f{k}1{s}');q=c+up*(R[1]+.06)
            if gem:go.grid(lathe(q-up*.03,up,[[0,0],[.13,.0],[.15,.05],[.135,.09],[.11,.08]],18),wrap=True,flip=True,bone=f'f{k}1{s}');ru.grid(ball(q+up*.05,.115,16,9,(1,1,.7),up),wrap=True,bone=f'f{k}1{s}')
    return[na,go,ru]
def everything(coat,skin,r,G,P,V,F):
    L=collar(coat)+shirt(coat,skin)+brooch()+chain(coat)+front(coat)+sleeves(coat,r,G)+fingers(r,G,P,V,F);o={}
    for p in L:
        a=o.setdefault(p.mat,Part(p.mat));q,f,u,b=p.done();a.add(q,f,u,b)
    return{k:v.done() for k,v in o.items()}
if __name__=='__main__':
    V,T,F=shape.count();r,G,P,h=sitting.seat(V);z=np.load('coat.npz');q=geo.quads([f for f,_ in F['body']]);D=everything(Cloth(z['P'],z['F']),Cloth(P[:13380],q),r,G,P,V,F)
    for k,(p,f,u,b) in D.items():np.savez('dress_'+k+'.npz',P=p,F=f,uv=u,b=np.array(b));print(k,len(p),len(f)*2)
