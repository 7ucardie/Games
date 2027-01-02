"""The surfaces of the cellar, worked out in metres: rubble walls, brick vaults, flagstones, dressed stone, oak, iron, moonstone, coal.
Every picture repeats without a seam.   python stone.py outdir [wall brick floor trim oak iron moon coal]
<name>.webp = colour, <name>-n.webp = slope to the right, slope up, roughness; <name>.npy = height, for the shape of the wall itself"""
import sys,os,numpy as np
from numba import njit,prange
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image
def smooth(a,b,x):t=np.clip((np.asarray(x,np.float32)-a)/(b-a),0,1);return t*t*(3-2*t)
mix=lambda a,b,k:a+(b-a)*(k[...,None] if {np.ndim(a),np.ndim(b)}&{1,3} and np.ndim(k)==2 else k)
class Tile:
    """a surface of w by h metres, px metres per point, that repeats"""
    def __init__(s,w,h,px,seed):
        s.w=w;s.h=h;s.nx=round(w/px);s.ny=round(h/px);s.px=w/s.nx;s.seed=seed;s.R=np.random.default_rng(seed);s.y,s.x=np.meshgrid((np.arange(s.ny)[::-1]+.5)*s.px,(np.arange(s.nx)+.5)*s.px,indexing='ij');s.fy,s.fx=np.meshgrid(np.fft.fftfreq(s.ny,s.px),np.fft.rfftfreq(s.nx,s.px),indexing='ij');s.k=0
    def noise(s,big,beta=2.,long=(1,1),small=0):
        """cloudy noise, 0 on average, spread 1. big = size of the largest spots in metres, beta = how fast small detail fades, long = stretch along x and y"""
        s.k+=1;R=np.random.default_rng(s.seed*1000+s.k);r=np.hypot(s.fx*long[0],s.fy*long[1]);A=np.where(r>0,np.maximum(r,1e-6)**(-beta/2-.5),0)*np.exp(-(.5/big/np.maximum(r,1e-6))**4)*(np.exp(-(r*small)**2) if small else 1);o=np.fft.irfft2(np.fft.rfft2(R.standard_normal((s.ny,s.nx)))*A,s=(s.ny,s.nx));return (o/o.std()).astype(np.float32)
    def blur(s,a,m):return nd.gaussian_filter(a,m/s.px,mode='wrap')
    def slopes(s,h):return (np.roll(h,-1,1)-np.roll(h,1,1))/(2*s.px),-(np.roll(h,-1,0)-np.roll(h,1,0))/(2*s.px)
    def far(s,mask,top):
        """distance in metres to the nearest point of mask, at most about top"""
        k=int(top/s.px)+2;m=np.pad(mask,k,mode='wrap');return (nd.distance_transform_edt(~m)[k:-k,k:-k]*s.px).astype(np.float32)
    def cells(s,p,W,sx,wx=0,wy=0,k=7):
        """stones around the points p; W = how greedy each one is, sx below 1 makes them long. Gives number, distance to the edge, and the place inside the stone"""
        m=len(p);q=np.concatenate([p+[i*s.w,j*s.h] for i in(-1,0,1) for j in(-1,0,1)]);ids=np.tile(np.arange(m),9);z=np.tile(np.sqrt(W.max()-W),9);t=cKDTree(np.c_[q*[sx,1],z]);I=np.empty(s.nx*s.ny,np.int32);E=np.empty(s.nx*s.ny,np.float32);DX=E.copy();DY=E.copy();X=(s.x+wx).ravel();Y=(s.y+wy).ravel()
        for o in range(0,len(X),400000):
            x=X[o:o+400000];y=Y[o:o+400000];d,j=t.query(np.c_[x*sx,y,np.zeros(len(x))],k,workers=-1);e=np.full(len(x),9.);a=q[j[:,0]]
            for i in range(1,k):b=q[j[:,i]]-a;l=np.hypot(b[:,0]*sx*sx,b[:,1]);e=np.minimum(e,(d[:,i]**2-d[:,0]**2)/2/np.maximum(l,1e-6))
            I[o:o+400000]=ids[j[:,0]];E[o:o+400000]=e;DX[o:o+400000]=x-a[:,0];DY[o:o+400000]=y-a[:,1]
        f=lambda v:v.reshape(s.ny,s.nx);return f(I),f(E),f(DX),f(DY)
    def pack(s,n,sx,spread,rows=0,turns=6):
        """n points that fill the surface evenly, as stones of very different size"""
        R=s.R;p=R.random((n,2))*[s.w,s.h];a=s.w*s.h/n;W=(R.lognormal(0,spread,n)-1)*a*.16;g=Tile(s.w,s.h,s.h/240,1)
        for _ in range(turns):
            I,_,dx,dy=g.cells(p,W,sx);c=np.maximum(np.bincount(I.ravel(),minlength=n),1);p=p+np.c_[np.bincount(I.ravel(),dx.ravel(),n)/c,np.bincount(I.ravel(),dy.ravel(),n)/c]
            if rows:p[:,1]+=((np.round(p[:,1]/s.h*rows-.5)+.5)*s.h/rows-p[:,1])*.25
            p%=[s.w,s.h]
        return p,W
@njit(parallel=True,fastmath=True)
def hollow(h,px,far,nd_,ns):
    """how much of the sky every point of a landscape sees"""
    n,m=h.shape;o=np.empty_like(h)
    for y in prange(n):
        for x in range(m):
            a=0.
            for d in range(nd_):
                t=(d+.5*((x*7+y*13)%4)/4)*6.2831853/nd_;c=np.cos(t);s=np.sin(t);b=0.
                for k in range(1,ns+1):
                    r=far*(k/ns)**1.6;v=(h[int(round(y+s*r/px))%n,int(round(x+c*r/px))%m]-h[y,x])/r
                    if v>b:b=v
                a+=1-b/np.sqrt(1+b*b)
            o[y,x]=a/nd_
    return o
@njit(parallel=True,fastmath=True)
def planes(ids,dx,dy,C,G):
    """a broken face: the lowest of a handful of planes that lean every way"""
    h=np.empty_like(dx)
    for y in prange(dx.shape[0]):
        for x in range(dx.shape[1]):
            i=ids[y,x];b=1e9
            for k in range(C.shape[1]):b=min(b,C[i,k]-G[i,k,0]*dx[y,x]-G[i,k,1]*dy[y,x])
            h[y,x]=b
    return h
@njit(parallel=True,fastmath=True)
def which(ids,dx,dy,C,G):
    """which of those planes it is"""
    h=np.zeros(dx.shape,np.int32)
    for y in prange(dx.shape[0]):
        for x in range(dx.shape[1]):
            i=ids[y,x];b=1e9
            for k in range(C.shape[1]):
                v=C[i,k]-G[i,k,0]*dx[y,x]-G[i,k,1]*dy[y,x]
                if v<b:b=v;h[y,x]=k
    return h
srgb=lambda c:np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-6,None)**(1/2.4)-.055)
def save(out,name,s,C,h,rough,size,q=(80,82),k=1.):
    os.makedirs(out,exist_ok=True);sx,sy=s.slopes(h*k);l=1/np.sqrt(1+sx*sx+sy*sy);N=np.stack([-sx*l*.5+.5,-sy*l*.5+.5,rough],-1);im=lambda a:Image.fromarray(np.uint8(np.clip(a,0,1)*255+.5)).resize(size,Image.LANCZOS)
    im(srgb(C)).save(f'{out}/{name}.webp',quality=q[0],method=6);im(N).save(f'{out}/{name}-n.webp',quality=q[1],method=6);np.save(f'{out}/{name}.npy',np.asarray(Image.fromarray(s.blur(h,.010)).resize((size[0]//8,size[1]//8),Image.BOX)).astype(np.float32));print(name,'%.1f to %.1f cm'%tuple(np.percentile(h,[.5,99.5])*100),'colour',np.round(C.mean((0,1)),3),[os.path.getsize(f'{out}/{name}{e}')//1024 for e in('.webp','-n.webp')],'kB',flush=True)
def stones(s,ids,e,dx,dy,joint,round_,prof,facet,lift,tilt):
    """the face of every stone and how far a point lies inside its edge"""
    R=s.R;m=ids.max()+1;u=lambda a,b:R.uniform(a,b,m);inner=e>joint/2+round_;d=s.far(inner,.2);t=np.where(inner,round_+np.maximum(e-joint/2-round_,0),round_-d)
    K=7;C=np.c_[u(*facet[0])[:,None],R.uniform(*facet[1],(m,K-1))];a=R.uniform(0,6.283,(m,K));g=np.c_[np.zeros(m)[:,None],R.uniform(*facet[2],(m,K-1))];f=planes(ids,dx,dy,C,np.stack([np.cos(a)*g*.75,np.sin(a)*g],-1));f=f+(u(-lift,lift)+0)[ids]+u(-tilt,tilt)[ids]*dx+u(-tilt,tilt)[ids]*dy;w=prof*(.6+.8*R.random(m))[ids]*(1+.35*s.noise(.12,2.4));q=np.clip(t/np.maximum(w,.002),0,1);return f*np.sqrt(np.clip(1-(1-q)**2,0,1))-.012*(1-q)**3,t
def wall(out):
    """rubble laid in lime: stones as they came out of the ground, with small ones to fill the holes"""
    s=Tile(5.6,2.8,.0018,11);R=s.R;p,W=s.pack(215,.60,.55,11);I,e,_,_=Tile(s.w,s.h,s.h/300,1).cells(p,W,.60);c=np.argwhere(e<.004);c=c[R.permutation(len(c))[:900]];g=s.h/300;add=[]
    for y,x in c:
        v=np.array([(x+.5)*g,s.h-(y+.5)*g])
        if len(add)<70 and all(np.abs((v-o+[s.w/2,s.h/2])%[s.w,s.h]-[s.w/2,s.h/2]).max()>.30 for o in add):add.append(v)
    p=np.r_[p,np.array(add)];W=np.r_[W,np.full(len(add),W.min()-.0035)]
    wx=.010*s.noise(.5,3.2)+.0035*s.noise(.09,3.);wy=.009*s.noise(.5,3.2)+.0035*s.noise(.09,3.);ids,e,dx,dy=s.cells(p,W,.60,wx,wy);m=len(p);u=lambda a,b:R.uniform(a,b,m)
    f,t=stones(s,ids,e,dx,dy,.016+.006*s.noise(.3,2.4),.022,.026,((.026,.040),(.030,.062),(.05,.42)),.007,.06)
    strat=s.noise(.05,1.9,(5,1))*(R.random(m)<.35)[ids];f=f+.0022*s.noise(.16,2.6)+.0011*s.noise(.03,2.)+.0006*s.noise(.012,1.)+.0010*strat-.0035*smooth(1.5,2.6,s.noise(.03,1.6))-.005*smooth(.06,.0,np.abs(s.noise(.5,2.8)))*smooth(.5,1.3,s.noise(.7,2.4))
    sand=s.noise(.012,.5);flush=smooth(.1,1.9,s.noise(.9,2.6));mort=-.0075+.0115*flush-.006*smooth(.6,1.8,s.noise(.35,2.2))+.0022*s.noise(.07,2.2)+.0007*sand;k=smooth(-.0012,.0022,f-mort)*smooth(-.002,.003,t);h=np.maximum(mort,f*smooth(-.006,.0,t)+mort*(1-smooth(-.006,.0,t)))
    ao=s.blur(hollow(h.astype(np.float32),s.px,.12,10,9),.003);cv=(h-s.blur(h,.010))/.0035
    # ---------- colour: every stone its own, then weather ----------
    pal=np.array([[.300,.272,.232],[.345,.300,.232],[.250,.242,.232],[.200,.196,.196],[.390,.352,.290],[.290,.222,.158],[.225,.200,.165]]);C=(R.dirichlet([.30]*7,m)@pal)*u(.70,1.25)[:,None];C=C[ids]*np.exp(.13*s.noise(.20,2.)+.10*s.noise(.025,1.4)+.16*strat+.05*sand)[...,None]
    iron=smooth(1.0,2.4,s.noise(.35,2.2))*(R.random(m)<.45)[ids];C=mix(C,np.array([.300,.165,.075])*np.exp(.2*s.noise(.03,1.5))[...,None],.6*iron)
    M=np.array([.405,.368,.305])*np.exp(.12*s.noise(.25,2.)+.10*sand)[...,None];C=mix(M,C,k);C=C*(1+.13*np.clip(cv,-1,1.6)*k)[...,None]
    sp=s.noise(.10,1.8);lich=smooth(1.35,1.75,sp+.30*s.noise(.02,1.2))*smooth(-.5,.8,s.noise(1.1,2.4));C=mix(C,np.array([.36,.37,.30])*np.exp(.12*sand)[...,None],.6*lich);moss=smooth(.9,1.8,s.noise(.5,2.2)+.5*(1-ao)*3-.3)*smooth(.95,.6,ao);C=mix(C,np.array([.075,.090,.035])*np.exp(.3*sand)[...,None],.45*moss)
    salt=smooth(1.1,2.3,s.noise(.8,2.2)+.35*s.noise(.03,1.1));C=mix(C,np.array([.56,.54,.50]),.38*salt);soot=smooth(.3,1.9,s.noise(1.3,2.6));C=C*(1-.28*soot)[...,None]
    d=ao**1.25;C=C*(.26+.74*d)[...,None]*np.array([1.,.965,.90])**(1.6*(1-ao))[...,None];rough=np.clip(.84+.05*(1-k)-.10*smooth(.4,1.8,s.noise(.4,2.2))*k-.05*np.clip(cv,0,1.5)*k,.4,.98);save(out,'wall',s,np.clip(C,.006,.85),h,rough,(2048,1024))
def brick(out):
    """the inside of a vault: old hand-made bricks in lime, black from candles"""
    s=Tile(2.4,2.4,.0016,29);R=s.R;rows=32;k=10;H=2.4/rows;wx=.0030*s.noise(.10,3.)+.004*s.noise(.9,3.);wy=.0026*s.noise(.16,3.)+.006*s.noise(1.,3.2);X=(s.x+wx)%2.4;Y=(s.y+wy)%2.4;r=np.minimum((Y/H).astype(int),rows-1);off=(np.arange(rows)%2*.5+R.uniform(-.09,.09,rows))*.24;xx=(X+off[r])%2.4/.24;c=np.minimum(xx.astype(int),k-1);ids=r*k+c;m=rows*k;u=lambda a,b:R.uniform(a,b,m);dx=(xx-c-.5)*.24-u(-.004,.004)[ids];dy=Y-(r+.5)*H-u(-.0025,.0025)[ids]
    hx=u(.1075,.1135)[ids];hy=u(.0285,.0330)[ids];rot=u(-.03,.03)[ids];ax=np.abs(dx-rot*dy)-hx;ay=np.abs(dy+rot*dx)-hy;q=.007;e=-(np.hypot(np.maximum(ax+q,0),np.maximum(ay+q,0))+np.minimum(np.maximum(ax,ay)+q,0)-q)+.0016*s.noise(.05,2.2)-.010*smooth(1.1,2.2,s.noise(.06,2.))
    f=u(.004,.0125)[ids]+u(-.05,.05)[ids]*dx+u(-.14,.14)[ids]*dy+.0011*s.noise(.05,2.3)+.0005*s.noise(.012,1.4)-.0022*smooth(1.6,2.6,s.noise(.016,1.5))-.006*(R.random(m)<.07)[ids]*(.6+.4*s.noise(.05,2.2));w=.007*(1+.3*s.noise(.08,2.2));p=np.sqrt(np.clip(1-(1-np.clip(e/w,0,1))**2,0,1));sand=s.noise(.010,.5);mort=-.0015+.0045*smooth(-.6,1.6,s.noise(.7,2.4))-.006*smooth(.9,2.,s.noise(.25,2.2))+.0011*s.noise(.04,2.1)+.0004*sand;h=np.maximum(mort,f*p-.010*(1-p));t=smooth(-.0008,.0014,f*p-mort)*smooth(-.001,.002,e);ao=s.blur(hollow(h.astype(np.float32),s.px,.05,10,8),.0022);cv=(h-s.blur(h,.006))/.0016
    pal=np.array([[.200,.102,.068],[.245,.132,.088],[.155,.078,.058],[.112,.074,.062],[.275,.172,.115],[.172,.112,.084]]);C=((R.dirichlet([.4]*6,m)@pal)*u(.72,1.22)[:,None])[ids]*np.exp(.14*s.noise(.05,1.8)+.07*sand+.10*s.noise(.5,2.))[...,None];M=np.array([.340,.305,.250])*np.exp(.12*s.noise(.12,2.)+.10*sand)[...,None];C=mix(M,C,t);C=C*(1+.14*np.clip(cv,-1,1.6)*t)[...,None]
    lime=smooth(.75,1.9,s.noise(.45,2.)+.45*s.noise(.03,1.2));C=mix(C,np.array([.40,.375,.33]),.42*lime);salt=smooth(1.2,2.2,s.noise(.35,2.)+.3*s.noise(.02,1.));C=mix(C,np.array([.55,.53,.50]),.40*salt);soot=smooth(-.3,1.7,s.noise(1.1,2.5));C=C*(1-.50*soot)[...,None];C=C*(.30+.70*ao**1.2)[...,None];save(out,'brick',s,np.clip(C,.005,.8),h,np.clip(.88-.05*t-.05*np.clip(cv,0,1.4)*t,.5,.98),(1024,1024))
def floor(out):
    """flagstones, worn by three hundred years of feet, with sand in the joints and here and there something wet"""
    s=Tile(3.2,3.2,.0016,23);R=s.R;B=[];ys=np.cumsum([0,.60,.46,.72,.54,.66]);ys=ys/ys[-1]*3.2
    for r in range(5):
        k=[4,5,4,5,4][r];x=np.sort((np.arange(k)+R.uniform(-.20,.20,k)+R.random())/k*3.2)
        for i in range(k):a=x[i];b=x[i+1] if i<k-1 else x[0]+3.2;B.append([a,ys[r],b,ys[r+1]])
    B=np.array(B);m=len(B);u=lambda a,b:R.uniform(a,b,m);X=s.x+.006*s.noise(.6,3.2)+.0022*s.noise(.10,3.);Y=s.y+.006*s.noise(.6,3.2)+.0022*s.noise(.10,3.);ids=np.zeros(X.shape,np.int32);e=np.full(X.shape,-9.,np.float32);dx=e.copy();dy=e.copy();rot=u(-.010,.010)
    for i,(a,b,c,d) in enumerate(B):
        for o in(-3.2,0,3.2):
            for q in(-3.2,0,3.2):
                x=X+o-(a+c)/2;y=Y+q-(b+d)/2;x,y=x-rot[i]*y,y+rot[i]*x;r=.030;ux=np.abs(x)-(c-a)/2+r;v=np.abs(y)-(d-b)/2+r;t=r-np.hypot(np.maximum(ux,0),np.maximum(v,0))-np.minimum(np.maximum(ux,v),0);k=t>e;e[k]=t[k];ids[k]=i;dx[k]=x[k];dy[k]=y[k]
    f=u(-.0035,.0035)[ids]+u(-.011,.011)[ids]*dx+u(-.011,.011)[ids]*dy-.0045*np.exp(-(dx*dx+dy*dy)/.04)+.0022*s.noise(.30,2.6)+.0007*s.noise(.045,2.)+.00028*s.noise(.010,1.2)-.0026*smooth(1.5,2.6,s.noise(.030,1.7));cr=np.zeros(X.shape,np.float32)
    for i in R.choice(m,7,replace=False):a=R.uniform(0,3.14);t=dx*np.cos(a)+dy*np.sin(a)+.045*s.noise(.5,2.6)+.004*s.noise(.05,2.2);cr=np.maximum(cr,np.exp(-(t/(.0016+.0012*(s.noise(.3,2.)>0)))**2)*(ids==i))
    chip=.016*smooth(1.0,2.1,s.noise(.14,2.));w=.011*(1+.5*s.noise(.3,2.4));g=e-.006-.002*s.noise(.3,2.2)-chip;p=np.sqrt(np.clip(1-(1-np.clip(g/np.maximum(w,.003),0,1))**2,0,1));f=f*p-.013*(1-p)-.006*cr;grit=s.noise(.007,.3);sand=-.0078+.0016*s.noise(.10,2.2)+.0006*grit+.0045*smooth(.0,1.8,s.noise(.8,2.4));t=smooth(-.0006,.0016,f-sand);h=np.maximum(f,sand);ao=s.blur(hollow(h.astype(np.float32),s.px,.06,10,8),.0022);cv=(h-s.blur(h,.008))/.0014
    pal=np.array([[.265,.245,.215],[.310,.275,.225],[.215,.208,.200],[.180,.176,.178],[.345,.300,.235],[.270,.215,.160]]);C=((R.dirichlet([.4]*6,m)@pal)*u(.76,1.20)[:,None])[ids]*np.exp(.14*s.noise(.35,2.1)+.09*s.noise(.03,1.3)+.05*grit)[...,None];C=C*(1+.13*np.clip(cv,-1,1.6))[...,None];C=mix(C,np.array([.250,.205,.145])*np.exp(.18*grit+.10*s.noise(.3,2.))[...,None],1-t);st=smooth(.8,2.,s.noise(.6,2.1));C=mix(C,C*np.array([.66,.56,.48]),.38*st);dirt=smooth(-.4,1.6,s.noise(.9,2.4));C=C*(1-.22*dirt)[...,None];C=C*(.32+.68*ao**1.2)[...,None]*(1-.55*cr)[...,None]
    low=(s.blur(h,.06)-s.blur(h,.35))/.003;wet=smooth(.5,1.3,s.noise(1.1,2.6)-.75*low);C=C*(1-.32*wet)[...,None];pol=smooth(-.3,1.6,s.noise(.8,2.3))*t;rough=np.clip(.78-.14*pol-.05*np.clip(cv,0,1.5)-.52*wet+.10*(1-t)*(1-wet),.13,.97);h=mix(h,np.maximum(h,s.blur(h,.02)+.0002),.75*wet);save(out,'floor',s,np.clip(C,.005,.8),h,rough,(1280,1280))
def trim(out):
    """stone that a mason dressed: marks of his chisel, worn, stained, with little holes. The blocks themselves are shapes, not paint"""
    s=Tile(1.28,1.28,.0010,41);R=s.R;a=np.zeros((s.ny,s.nx),np.float32)
    for k,(t,l) in enumerate(((.9,.9),(1.25,.7))):
        c,si=np.cos(t),np.sin(t);ph=(s.x*round(c*58)/1.28+s.y*round(si*58)/1.28)+.55*s.noise(.20,2.4)+.35*s.noise(.05,2.);b=np.abs((ph%1)-.5)*2;a=np.maximum(a,(b**1.5)*smooth(-.3,1.0,s.noise(.16,2.2)+.25*s.noise(.03,1.6))*l)
    sand=s.noise(.006,.4);h=-.0013*a+.0016*s.noise(.20,2.5)+.0005*s.noise(.03,2.)+.00018*sand-.0024*smooth(1.7,2.7,s.noise(.02,1.6))-.0015*smooth(1.2,2.2,s.noise(.10,2.2));ao=s.blur(hollow(h.astype(np.float32),s.px,.02,10,8),.0016);cv=(h-s.blur(h,.005))/.0008;C=np.array([.335,.300,.245])*np.exp(.13*s.noise(.5,2.1)+.09*s.noise(.05,1.7)+.07*sand+.08*np.clip(cv,-1.5,1.5))[...,None];C=mix(C,np.array([.27,.17,.095]),.30*smooth(.9,2.2,s.noise(.3,2.2)));C=mix(C,np.array([.20,.195,.185]),.45*smooth(.1,1.8,s.noise(.6,2.4)));li=smooth(1.35,1.8,s.noise(.08,1.8)+.3*s.noise(.015,1.2));C=mix(C,np.array([.40,.40,.33]),.45*li);C=C*(.45+.55*ao)[...,None];save(out,'trim',s,np.clip(C,.005,.8),h,np.clip(.84-.05*np.clip(cv,0,1.5)-.08*smooth(.4,1.8,s.noise(.3,2.2)),.4,.97),(768,768))
def oak(out):
    """old oak, the grain runs along x. Boards, staves and beams each cut their own piece out of it"""
    s=Tile(2.4,1.2,.0010,37);R=s.R;L=(14,1);v=s.y+.030*s.noise(.9,3.4,(3.2,1))+.0045*s.noise(.25,2.8,(7,1));dark=np.zeros(v.shape,np.float32);ring=np.zeros(v.shape,np.float32)
    for _ in range(9):
        x0,y0,r=R.uniform(0,2.4),R.uniform(0,1.2),R.uniform(.007,.019);dx=(s.x-x0+1.2)%2.4-1.2;dy=(s.y-y0+.6)%1.2-.6;v=v+np.sign(dy)*r*1.5*np.exp(-(np.hypot(dx*.30,dy)/(r*2.1))**2);d=np.hypot(dx*.80,dy)/r;dark=np.maximum(dark,np.exp(-d**4));ring=np.maximum(ring,np.exp(-(np.abs(d-1.05)/.20)**2))
    dens=(1+.5*smooth(-1,1,s.noise(.5,3.,(3,1))));g=(v*round(1.2*62)/1.2+1.6*s.noise(.7,3.2,(3,1)));p=g%1;late=smooth(.15,.95,p)*(1-smooth(.95,1.,p));fib=s.noise(.05,.9,(60,1),.0010);fine=s.noise(.02,.6,(30,1));pore=smooth(1.15,2.2,s.noise(.03,.7,(26,1)))*(1-.7*late);ray=smooth(1.6,2.6,s.noise(.05,1.2,(3.5,1)));split=smooth(.045,.0,np.abs(s.noise(.22,2.6,(9,1))))*smooth(.9,1.7,s.noise(.35,2.2,(4,1)));worm=smooth(2.55,2.75,s.noise(.011,1.,(1,1)))*smooth(.3,1.3,s.noise(.5,2.2));h=.00055*late+.00032*fib+.00012*fine-.0010*pore-.0030*split-.0009*dark+.0013*s.noise(.35,2.8,(3,1))-.0016*worm;ao=s.blur(hollow(h.astype(np.float32),s.px,.012,8,6),.0010)
    C=np.array([.235,.150,.085])*np.exp(-.40*late+.16*fib+.08*fine-.55*pore+.16*ray+.15*s.noise(.5,2.1,(4,1))+.10*s.noise(.12,2.,(5,1)))[...,None];C=mix(C,np.array([.060,.034,.019]),.82*dark+.45*ring*(1-dark));grey=smooth(-.6,1.5,s.noise(.45,2.2,(3,1))+.35*fib);l=C.mean(-1,keepdims=True);C=mix(C,l*np.array([1.16,1.03,.92]),.42*grey);stain=smooth(.8,2.,s.noise(.5,2.2,(2,1)));C=C*(1-.42*stain)[...,None];C=C*(1-.75*split-.7*worm)[...,None]*(.35+.65*ao)[...,None];save(out,'oak',s,np.clip(C,.003,.8),h,np.clip(.70+.06*late+.05*pore*2-.05*fib*.5-.12*smooth(.5,1.8,s.noise(.4,2.3,(2,1))),.3,.95),(1536,768))
def iron(out):
    """wrought iron that has been damp for a hundred years. Roughness below one half shines: that is where hands still touch it"""
    s=Tile(.64,.64,.0010,53);b=s.noise(.05,2.2);sand=s.noise(.005,.5);r=smooth(-.7,.9,s.noise(.18,1.9)+.3*s.noise(.02,1.4));fl=smooth(.9,1.7,s.noise(.05,1.9))*r;h=.0010*s.noise(.06,2.6)+.0005*r*s.noise(.008,1.1)+.0006*fl-.0009*smooth(1.5,2.4,s.noise(.015,1.5));ao=s.blur(hollow(h.astype(np.float32),s.px,.012,8,6),.001);C=mix(np.array([.050,.047,.046])*np.exp(.18*b)[...,None],np.array([.084,.045,.027])*np.exp(.30*s.noise(.04,1.6)+.16*sand)[...,None],r*.85);C=mix(C,np.array([.135,.068,.032])*np.exp(.2*sand)[...,None],.45*smooth(.8,1.9,s.noise(.07,1.8))*r);C=mix(C,np.array([.060,.028,.020]),.6*fl);C=C*(.5+.5*ao)[...,None];save(out,'iron',s,np.clip(C,.003,.8),h,np.clip(.46+.40*r+.05*sand*.5-.06*b,.3,.97),(512,512))
def moon(out):
    """moonstone: pale and polished, with long veins. The veins are rough, and that is how the game finds them: they give a little light"""
    s=Tile(2.56,2.56,.0020,71);n=s.noise;line=lambda big,w,wob:(lambda f:np.exp(-(np.abs(f)/(w*(1+.6*smooth(-1,1.5,n(.5,2.6)))))**1.25))(n(big,4.6)+wob*n(.22,3.4)+wob*.28*n(.06,2.8));v1=line(1.35,.022,.085)*smooth(-1.1,.5,n(.9,3.));v2=line(.80,.018,.075)*smooth(-.5,.9,n(.8,3.));v3=line(.42,.016,.07)*smooth(.2,1.4,n(.6,2.8));v=np.maximum(v1,np.maximum(.75*v2,.5*v3));halo=s.blur(v,.022);halo=halo/np.percentile(halo,99.5);cl=smooth(-1.6,1.6,n(.8,3.)+.20*n(.08,2.2));C=mix(np.array([.400,.420,.470]),np.array([.545,.560,.590]),cl)*np.exp(.030*n(.02,1.2)+.03*n(.005,.5))[...,None];C=mix(C,np.array([.215,.255,.370]),.55*np.clip(halo,0,1));C=mix(C,np.array([.105,.135,.235]),.80*v);h=.0004*n(.5,2.8)-.0006*v-.0006*smooth(2.,2.8,n(.03,1.5));save(out,'moon',s,np.clip(C,.01,.85),h,np.clip(.24+.05*n(.3,2.2),.16,.34)+.55*v,(768,768),q=(84,84))
def coal(out):
    """a heap of coal: lumps of every size, broken along straight faces. Some faces shine, others are dull, and grey dust lies in between"""
    s=Tile(1.6,1.6,.0012,83);R=s.R;n=s.noise;p,W=s.pack(560,.86,.75,0,8);ids,e,dx,dy=s.cells(p,W,.86,.0016*n(.05,2.6),.0016*n(.05,2.6));m=len(p);K=7;big=np.sqrt(np.bincount(ids.ravel(),minlength=m)/ids.size*2.56);u=lambda a,b:R.uniform(a,b,m)
    C=np.c_[big*u(.20,.42),big[:,None]*R.uniform(.24,.62,(m,K-1))];a=R.uniform(0,6.283,(m,K));g=np.c_[u(.0,.35),R.uniform(.45,1.25,(m,K-1))];G=np.stack([np.cos(a)*g,np.sin(a)*g],-1);f=planes(ids,dx,dy,C,G);k=which(ids,dx,dy,C,G);edge=np.clip(e/.006,0,1);f=f+u(-.006,.006)[ids];bed=n(.03,1.4,(7,1))*(R.random(m)<.6)[ids];h=f*np.sqrt(edge*(2-edge))-.020*(1-edge)**2+.00035*bed+.0003*n(.02,1.8)-.0016*smooth(1.4,2.4,n(.03,1.9))
    dust=-.0105+.003*n(.10,2.2)+.0009*n(.008,.6);h=np.maximum(h,dust);d=smooth(.0016,-.0002,h-dust);ao=s.blur(hollow(h.astype(np.float32),s.px,.06,12,9),.0015);face=R.random((m,K))[ids,k];tone=(R.random((m,K))*.5+R.random(m)[:,None]*.5)[ids,k]
    C=np.array([.0330,.0320,.0335])*(.50+1.15*tone)[...,None]*np.exp(.22*n(.02,1.4)+.12*bed)[...,None];brown=(R.random(m)<.12)[ids]*smooth(-.4,1.2,n(.04,1.8));C=mix(C,np.array([.085,.058,.038]),.5*brown);ash=smooth(.2,1.6,n(.16,2.)+.5*n(.012,.9))*(1-.5*face);C=mix(C,np.array([.080,.076,.071]),.34*ash);C=mix(C,np.array([.036,.033,.031])*np.exp(.3*n(.006,.4))[...,None],d);C=C*(.22+.78*ao**1.1)[...,None]
    rough=np.clip(.30+.34*face**.8+.05*n(.01,1.)+.22*ash+.10*brown,.22,.9);save(out,'coal',s,np.clip(C,.002,.5),h,mix(rough,np.full_like(rough,.93),d),(1024,1024),q=(84,80))
if __name__=='__main__':
    for k in sys.argv[2:]:globals()[k](sys.argv[1])
