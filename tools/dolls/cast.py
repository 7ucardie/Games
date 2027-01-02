"""The six dolls of The Doll's House: python cast.py outdir [names]. Bodies with clothes (cast/*.bin, the same kind as in The Garden Nights) and heads with painted faces (faces.bin and the pictures)."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE]
import body,faces
from wear import *
from tailor import Beast
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
TAU=2*np.pi
def soft(f,n=1):
    for p in f.parts[-n:]:p[6]=1
    return f
def quads(nv,nu):i=np.arange((nv+1)*(nu+1)).reshape(nv+1,nu+1);return np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
class Over:
    """lays something over a head: C = its middle; directions by how far from straight up (th) and around (ph, 0 = the face)"""
    def __init__(s,f,C,P=None,T=None):
        s.C=np.asarray(C,float);s.sc=rs.EmbreeScene()
        if P is None:q=f.body[(f.P[:19158][f.body][:,:,1]>C[1]-1.6).all(1)];P,T=f.P,geo.tris(q)
        TriangleMesh(s.sc,P[T].astype(np.float32))
    def r(s,th,ph,soft=0):
        d=np.stack([np.sin(th)*np.sin(ph),np.cos(th),np.sin(th)*np.cos(ph)],-1);f=d.reshape(-1,3);h=s.sc.run((s.C+f*4).astype(np.float32),(-f).astype(np.float32),query='DISTANCE');r=np.where(np.isfinite(h)&(h>0)&(h<4),4-h,np.nan).reshape(th.shape);m=np.nanmedian(r);r=np.where(np.isnan(r),m,r)
        if soft:from scipy.ndimage import gaussian_filter as g;r=g(r,soft,mode=['nearest','wrap'])
        return r,d
    def sheet(s,end,off,nv=18,nu=72,arc=(0,TAU),start=.04,soft=(1.,2.)):
        """from the crown down to end(ph); off(t, th, ph) = how far above the skin. Gives points, t and ph"""
        ph=np.linspace(*arc,nu+1);t=np.linspace(0,1,nv+1)[:,None];th=start+(end(ph)[None]-start)*t;p=np.broadcast_to(ph,th.shape);r,d=s.r(th,p,soft);o=off(t,th,p);return (s.C+d*(r+o)[...,None]).reshape(-1,3),np.broadcast_to(t,th.shape).ravel(),p.ravel()
def strands(ph,t,c,n=46,seed=1):
    """hair in locks: light and dark along the way it lies"""
    g=np.random.default_rng(seed);k=g.uniform(.55,1.35,n);x=(ph/TAU*n+.35*np.sin(t*5+ph*3))%n;i=x.astype(int);f=x-i;v=k[i%n]*(1-f)+k[(i+1)%n]*f;return np.asarray(c)*(v*(.80+.28*np.sin(ph*170+6*np.sin(ph*9)))*(1-.25*np.exp(-((f-.02)/.08)**2)))[:,None]
def curl(f,path,r,c,turns=5,bone='head',seed=0,n=12,m=34):
    """a sausage curl: a lock wound around a finger"""
    p=np.asarray(path,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];u=np.linspace(0,1,m);p=np.stack([np.interp(u*L[-1],L,p[:,i]) for i in range(3)],1)
    for _ in range(3):p[1:-1]=(p[:-2]+2*p[1:-1]+p[2:])/4
    t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];x=np.cross(t,[.13,.2,1.]);x/=np.linalg.norm(x,axis=1)[:,None];y=np.cross(t,x);a=np.linspace(0,TAU,n,endpoint=False);w=np.cos(a[None]-turns*TAU*u[:,None]+seed);en=np.clip(np.minimum(u*9+.35,(1-u)*7+.12),0,1)[:,None];R=r*en*(.80+.20*w)*(1-.18*u[:,None]);g=p[:,None]+R[...,None]*(np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None]);i=np.arange(m*n).reshape(m,n);j=np.roll(i,-1,1);q=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4);k=(.55+.50*smooth(-.9,.7,w))*(.82+.22*np.sin(a[None]*3+u[:,None]*40));return soft(f.add(g.reshape(-1,3),q,np.asarray(c)*k.ravel()[:,None],(.40,0,0),bone=bone))
def ribbon(f,path,wide,up,c,bone='head',mat=(.45,0,0),W=None,curve=.0):
    """a strip of cloth along a path; up = which way its width lies, per point or once"""
    p=np.asarray(path,float);m=len(p);up=np.broadcast_to(np.asarray(up,float),(m,3));w=np.broadcast_to(wide,(m,));t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;u=up-t*(up*t).sum(1)[:,None];u/=np.linalg.norm(u,axis=1)[:,None]+1e-9;n=np.cross(t,u);v=np.linspace(-1,1,5);g=p[:,None]+u[:,None]*(v[None,:]*w[:,None])[...,None]+n[:,None]*(curve*(1-v*v))[None,:,None];return f.add(g.reshape(-1,3),quads(m-1,4),np.asarray(c)*np.repeat(.8+.3*np.sin(np.arange(m)*.9)[:,None]*.4+.1,5,1).ravel()[:,None],mat,None if W is None else np.repeat(W,5,0),bone=bone,two=True)
def bow(f,c0,ax,up,s,c,bone='head',tails=1.,mat=(.45,0,0)):
    """two loops, a knot and two ends"""
    ax,up=nz(ax),nz(up);n=np.cross(ax,up);t=np.linspace(0,1,15)
    for k in(1,-1):
        a=t*np.pi*2;ribbon(f,c0+np.outer(np.sin(a/2)**.8*s,ax*k)+np.outer(np.sin(a)*s*.34,n)+np.outer(.25*s*np.sin(a/2),up),s*(.14+.30*np.sin(t*np.pi)),up,c,bone,mat)
        if tails:ribbon(f,c0+np.outer(t*s*.55,ax*k)-np.outer(t*s*1.25*tails,up)+np.outer(.18*s*np.sin(t*4),n),s*(.14+.16*t),ax,c,bone,mat)
    f.orb(c0+n*s*.03,s*.20,c,mat,bone,10,7,(1,1.1,.8))
def shoe(f,S,c,long=1.,tip=0.,top=.62,strap=None,d=.055,mat=(.22,0,0)):
    """a small round shoe"""
    a=f.at('foot'+S);g=1 if S=='L' else -1;k=f.P[:13380];k=k[(k[:,1]<.4)&(np.sign(k[:,0])==g)];z0,z1=k[:,2].min(),k[:,2].max();L=(z1-z0);r=np.ptp(k[:,0])/2;x=k[:,0].mean();zc=(z0+z1)/2
    def F(P):q=smin(bone_(P,[x,r*.72,z0+r*.95],[x,r*.66,z1-r*.55],r*1.02,r*1.0),bone_(P,[a[0],r*.9,a[2]],[a[0],top,a[2]],r*.80,r*.74),.14);q=smax(q,-(P[...,1]-.02),.03);return smax(q,-bone_(P,[a[0],top*.9,a[2]+.02],[a[0],top*2,a[2]],r*.62,r*.62),.03) if 0 else q
    f.sculpt(F,[x-r*1.5,-.02,z0-.25],[x+r*1.5,top+.35,z1+.35],d,lambda P:np.where(P[:,1:2]<.07,.4,1)*np.asarray(c)*(.85+.3*fbm(P,2,2,6))[:,None],mat,bone='foot'+S)
    if strap is not None:f.tube([[a[0]+np.sin(q)*r*.95,top+.02,a[2]+.03+np.cos(q)*r*.92] for q in np.linspace(0,TAU,16,endpoint=False)],.045,strap,6,mat,'foot'+S,closed=True);f.orb([a[0]+g*r*.97,top+.02,a[2]+.05],.07,(.6,.45,.2),(.3,.9,0),'foot'+S,8,6)
bone_=bone
def limb(f):
    """is this place of the body part of an arm?"""
    w=lambda W:W[:,[ID[a+b] for a in('arm','fore','hand') for b in'LR']].sum(1)>.5;k,kt=w(f.W),w(f.tw);return lambda P:kt if P is f.tp else k[:19158] if len(P)==19158 else k[f.tree.query(P)[1]]
def slim(f,h=.16):f.waist=lambda y,_=0:f.tp[(np.abs(f.tp[:,1]-y)<h)&f.ta]*[1,0,1];return f
def girdle(f,y,r=.05,n=40):
    """a ring around the waist, and which bones it belongs to"""
    K=f.waist(y);c=np.array([0,0,K[:,2].mean()]);a=np.linspace(0,TAU,n,endpoint=False);d=np.stack([np.sin(a),0*a,np.cos(a)],1);p=c+d*(((K-c)@d.T).max(0)+r)[:,None];p[:,1]=y;return p,c,f.near(p,only=(np.abs(f.P[:,0])<1.05)&(np.abs(f.P[:,1]-y)<1.2))
def child(who,cl,sash,hair_,dark=False):
    """Clara and her sister: a dress with puffed sleeves and lace, ringlets, a fringe and a bow"""
    f=slim(Fig(*body.WHO[who](),out=.30));R=np.random.default_rng(5 if dark else 4);h=f.at('head');lace=np.array((.60,.56,.47) if not dark else (.30,.27,.22));tone=np.array(faces.LOOK[who]['tone'])*.96;cl=np.asarray(cl,float);dye=lambda P,*a:cl*(.74+.5*fbm(P,1.1,3,2))[:,None]*(1-.35*smooth(.55,.75,fbm(P,.8,3,8)))[:,None];arm=limb(f)
    glaze=lambda P:tone*(.95+.08*fbm(P,2,2,3))[:,None]*(1-.55*np.exp(-((lambda q:np.abs(q-.5))(fbm(P*[1,.5,1],3.1,3,7))/.012)**2)*smooth(.45,.6,noise(P,1.3,4)))[:,None]
    f.skin(lambda P:arm(P)&(P[:,1]<6.25),glaze,(.30,0,0),1)
    # a ball for the elbow and one for the wrist, as such dolls have
    for S in'LR':e=f.at('fore'+S);f.orb(e+[0,-.03,.01],.235,tone*.9,(.30,0,0),'fore'+S,14,10)
    f.cloth(lambda P:P[:,1]<3.4,lambda P:lace*(.75+.3*fbm(P,1.5,3,4))[:,None]*(1-.4*smooth(1.2,.5,P[:,1])*fbm(P,2,2,9))[:,None],.045,2,1,(.85,0,0),.012)
    for S in'LR':shoe(f,S,(.020,.016,.018),strap=(.020,.016,.018),top=.50)
    puff=lambda P:np.where(arm(P),.07+.30*np.clip(np.sin(np.clip((7.95-P[:,1])/1.35,0,1)*np.pi),0,1)**.8,.075)
    f.cloth(lambda P:(P[:,1]>5.0)&(P[:,1]<8.42)&~(arm(P)&(P[:,1]<6.62)),dye,puff,2,1,(.9,0,0),.035)
    for S in'LR':
        e=f.at('fore'+S)+[0,.33,0];d=nz(f.at('arm'+S)-f.at('fore'+S));t=np.linspace(0,TAU,40,endpoint=False);x=nz(np.cross(d,[0,0,1]));y=np.cross(d,x);rr=.33;G=[e+d*q+np.outer(np.cos(t),x)*(rr+w+z_*np.sin(t*11))[:,None]+np.outer(np.sin(t),y)*(rr+w+z_*np.sin(t*11))[:,None] for q,w,z_ in((.10,-.03,0),(.02,.0,.01),(-.10,.07,.03),(-.22,.13,.05))];i=np.arange(160).reshape(4,40);j=np.roll(i,-1,1);f.add(np.concatenate(G),np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4),lace,(.9,0,0),bone='arm'+S,two=True)
    # the skirt: a band of ribbon, and lace along the hem
    red=np.asarray(sash);co=lambda P,v:np.where((v>.925)[:,None],lace*(.70+.35*np.abs(np.sin(np.arctan2(P[:,0],P[:,2])*34)))[:,None],np.where(((v>.80)&(v<.845))[:,None],red*.9,dye(P)*(1-.16*(np.sin(np.arctan2(P[:,0],P[:,2])*26)>.5)*(v<.25))[:,None]))*(1-.45*smooth(.75,1.,v)*smooth(.45,.7,fbm(P,1.3,3,12)))[:,None]
    f.skirt(5.72,1.98,co,flare=1.34,off=.05,folds=13,deep=.115,nu=130,nv=26,torn=.30 if dark else .012);soft(f)
    p,c0,W=girdle(f,5.72,.055)
    for o in(-.085,0,.085):f.tube(p+[0,o,0],.060,red*(1-.9*abs(o)),7,(.45,0,0),W=W,closed=True)
    bow(f,c0+[0,5.72,(p[:,2]-c0[2]).min()-.10],[1,.05,0],[0,1,0],.62,sash,'hips')
    # buttons and tucks down the front
    for y in(7.55,7.10,6.65,6.20):k=f.tree.query([0,y,1.4])[1];f.orb([0,y,f.P[k,2]+.140],.060,(.55,.50,.42) if not dark else (.10,.09,.09),(.25,0,0),'chest' if y>6.4 else 'spine',9,7,(1,1,.6))
    for s in(1,-1):
        q=[]
        for y in np.linspace(7.85,5.85,14):x=s*(.13+.03*(y-5.8));k=f.tree.query([x,y,1.4])[1];q.append([x,y,f.P[k,2]+.118])
        q=np.array(q);q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4;f.tube(q,.022,lace*.9,5,(.85,0,0),W=f.near(q,only=(np.abs(f.P[:,0])<.9)))
    n=f.at('neck');f.cape(n[1]+.18,.98,lambda P,v:lace*(.80+.25*fbm(P,3,2,3))[:,None]*np.where((v>.78)&(v<.84),.55,1)[:,None],r0=.50,arc=(.06,TAU-.06),nu=90,nv=8,folds=15,deep=.035,lift=.11,arms=.85);a=np.linspace(0,TAU,26,endpoint=False);f.tube(np.stack([np.sin(a)*.47,n[1]+.28-.05*np.cos(a),n[2]+.06+np.cos(a)*.47],1),.065,lace*.95,7,(.85,0,0),'neck',closed=True);bow(f,np.array([0,n[1]+.13,n[2]+.66]),[1,0,0],[0,1,.1],.26,sash,'chest')
    # ---------- hair ----------
    O=Over(f,h+[0,.42,.10]);hc=np.asarray(hair_);side=lambda ph:np.abs((ph+np.pi)%TAU-np.pi)
    gone=(lambda ph:smooth(.15,.55,ph)*smooth(1.9,1.4,ph)) if dark else(lambda ph:0*ph)
    def end(ph):q=side(ph);e=1.30-.03*np.sin(ph*9)+(2.05-1.30)*smooth(.95,1.15,q)+.25*smooth(1.7,2.6,q);return e*(1-gone(ph))+.52*gone(ph)+.07*gone(ph)*np.sin(ph*23)
    P,t,ph=O.sheet(end,lambda t,th,p:.075+.05*np.sin(np.clip(t*1.1,0,1)*np.pi)+.010*np.sin(p*52+3*np.sin(t*4))-.035*(t>.97),20,120);f.add(P,quads(20,120)[:,::-1],strands(ph,t,hc,60),(.40,0,0),bone='head',two=hc*.5);soft(f)
    for k in range(19):
        q=1.02+(TAU-2.04)*k/18;s=side(q)
        if dark and 1.0<q<2.2:continue
        r0=O.r(np.array([[1.62]]),np.array([[q]]))[0][0,0];b=O.C+np.array([np.sin(q),0,np.cos(q)])*(r0+.01)+[0,.42,0];o=np.array([np.sin(q),0,np.cos(q)]);l=1.42+.16*np.sin(k*2.4)+(.25 if s>2 else 0);curl(f,[b,b+o*.12-[0,.30,0],b+o*.19-[0,.75,0],b+o*.17-[0,l+.18,0]+R.normal(0,.05,3)],.155+.015*np.sin(k*3),hc*R.uniform(.85,1.2),4.6+.4*np.sin(k),seed=k)
    bow(f,O.C+np.array([.50,.80,.05]) if not dark else O.C+np.array([-.52,.78,.05]),[.72,-.62,.25] if not dark else [.72,.62,-.1],[.62,.72,.1] if not dark else [-.62,.72,.1],.52,sash,'head',.35)
    return f,who,15000
def baby():
    """the baby: a romper with frills, a bonnet, bare hands and feet"""
    f=slim(Fig(*body.WHO['baby'](),out=.34),.12);tone=np.array(faces.LOOK['baby']['tone'])*.95;wh=np.array([.56,.50,.38]);pk=np.array([.34,.085,.080]);arm=limb(f);n=f.at('neck');h=f.at('head')
    glaze=lambda P:tone*(.95+.08*fbm(P,3,2,3))[:,None]*(1-.55*np.exp(-((lambda q:np.abs(q-.5))(fbm(P*[1,.5,1],4.1,3,7))/.012)**2)*smooth(.45,.6,noise(P,1.6,4)))[:,None]
    f.skin(lambda P:arm(P)&(P[:,1]<3.75),glaze,(.30,0,0),1);f.skin(lambda P:P[:,1]<1.55,glaze,(.30,0,0),1)
    dye=lambda P,*a:wh*(.78+.42*fbm(P,1.6,3,2))[:,None]*(1-.35*smooth(.55,.75,fbm(P,1.1,3,8)))[:,None]*np.where((np.abs(np.sin(P[:,0]*17))<.16)|(np.abs(np.sin(P[:,1]*17))<.12),.80,1.)[:,None]
    f.cloth(lambda P:(P[:,1]>1.45)&(P[:,1]<4.98)&~(arm(P)&(P[:,1]<3.55)),dye,lambda P:np.where(arm(P),.07+.14*np.clip(np.sin(np.clip((4.5-P[:,1])/.95,0,1)*np.pi),0,1),np.where(P[:,1]<2.7,.06+.22*np.clip(np.sin(np.clip((2.75-P[:,1])/1.3,0,1)*np.pi),0,1),.10)),2,1,(.9,0,0),.03)
    def frill(e,d,rr,bone,s=1.,c=wh):
        d=nz(d);t=np.linspace(0,TAU,36,endpoint=False);x=nz(np.cross(d,[0,.1,1]));y=np.cross(d,x);G=[e+d*q*s+np.outer(np.cos(t),x)*(rr+(w+z_*np.sin(t*10))*s)[:,None]+np.outer(np.sin(t),y)*(rr+(w+z_*np.sin(t*10))*s)[:,None] for q,w,z_ in((.08,-.02,0),(.0,.01,.01),(-.10,.07,.035),(-.19,.11,.05))];i=np.arange(144).reshape(4,36);j=np.roll(i,-1,1);f.add(np.concatenate(G),np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4),c*1.05,(.9,0,0),bone=bone,two=True)
    for S in'LR':
        e=f.at('fore'+S);d=f.at('arm'+S)-e;frill(e+nz(d)*.05,d,.25,'arm'+S);k=f.at('shin'+S);frill(k+[0,.18,.0],[0,1,0],.33,'leg'+S);f.orb(e+[0,-.06,0],.17,tone*.9,(.30,0,0),'fore'+S,12,9)
    frill(np.array([0,n[1]+.12,n[2]+.08]),[0,1,-.1],.36,'chest',1.6);bow(f,np.array([0,n[1]-.05,n[2]+.66]),[1,0,0],[0,1,0],.24,pk,'chest')
    for y in(4.2,3.75,3.3):k=f.tree.query([0,y,1.2])[1];f.orb([0,y,f.P[k,2]+.15],.05,(.50,.36,.14),(.3,.9,0),'chest' if y>3.7 else 'spine',8,6,(1,1,.6))
    # the bonnet
    O=Over(f,h+[0,.36,.12]);side=lambda ph:np.abs((ph+np.pi)%TAU-np.pi);end=lambda ph:(lambda q:1.02+(2.20-1.02)*smooth(.75,1.35,q)+.10*smooth(2.,3.,q))(side(ph));P,t,ph=O.sheet(end,lambda t,th,p:.11+.10*np.sin(np.clip(t,0,1)*np.pi)+.014*np.sin(p*30)*smooth(.1,.5,t),16,96);f.add(P,quads(16,96)[:,::-1],dye(P)*(.86+.2*np.cos(ph*30)*smooth(.1,.5,t))[:,None],(.9,0,0),bone='head',two=wh*.5);soft(f)
    a=np.linspace(-1.42,1.42,64);th=end(a);p=np.stack([np.sin(th)*np.sin(a),np.cos(th),np.sin(th)*np.cos(a)],-1);r=O.r(th[None],a[None],(0,2))[0][0];b=O.C+p*(r+.10)[:,None];out=nz3(p*[1,1,.35]+[0,0,.45]);G=np.stack([b,b+out*(.16+.03*np.sin(a*24))[:,None],b+out*(.34+.06*np.sin(a*24))[:,None]+[0,0,.05]],0);f.add(G.reshape(-1,3),quads(2,63),wh*1.08,(.9,0,0),bone='head',two=True);f.tube(b+p*.02,.035,pk,6,(.45,0,0),'head')
    for s in(1,-1):ribbon(f,[b[-1 if s>0 else 0],[s*.34,h[1]-.28,.34],[s*.06,h[1]-.50,.48]],.06,[0,0,1],pk,'head')
    bow(f,np.array([0,h[1]-.50,.50]),[1,0,0],[0,1,.2],.24,pk,'head',.7)
    R=np.random.default_rng(3);q=R.uniform(-.55,.55,26);hair(f,(.36,.21,.09),O.C+np.stack([np.sin(q)*.34,.66+0*q,.50+.05*np.cos(q*3)],1),np.stack([q*.9,-.05+0*q,1+0*q],1),.30,.035,.9,4);return f,'baby',13000
nz3=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def jester():
    """Giggles: half red, half black, a ruff, a cap with three bells"""
    f=slim(Fig(*body.WHO['jester'](),out=.34),.22);red=np.array([.36,.016,.018]);bk=np.array([.030,.026,.034]);cr=np.array([.58,.51,.38]);go=(.62,.42,.14);n=f.at('neck');h=f.at('head');arm=limb(f);S_=lambda P:np.sign(P[:,0]+1e-6)*np.where(P[:,1]<f.at('hips')[1]-.2,-1,1)
    def dye(P,*a):
        L=S_(P)>0;c=np.where(L[:,None],red,bk);g=P[:,1]<f.at('hips')[1]-.2;u=np.arctan2(P[:,2]-.1,P[:,0]-np.sign(P[:,0])*.85)*2.2;w=P[:,1]*2.1;dia=np.abs((u+w)/TAU*2%1-.5)+np.abs((u-w)/TAU*2%1-.5);c=np.where((g&(dia<.42))[:,None],cr*.9,c);return c*(.72+.5*fbm(P,1.1,3,2))[:,None]*(1-.3*smooth(.55,.75,fbm(P,.8,3,8)))[:,None]
    f.cloth(lambda P:(P[:,1]>.9)&(P[:,1]<11.3),dye,lambda P:np.where(arm(P),.14+.16*smooth(9.5,7.2,P[:,1]),np.where(P[:,1]<6.6,.10+.16*np.sin(np.clip((6.6-P[:,1])/5.4,0,1)*np.pi),.15)),3,1,(.55,0,0),.06)
    f.skin(HANDS(f,.35),cr*1.05,(.75,0,0),1,.05)
    for S in'LR':
        g=1 if S=='L' else -1;a=f.at('foot'+S);c=red if g<0 else bk
        # long shoes that curl up, with a bell
        q=np.array([[a[0],.50,a[2]-.45],[a[0],.34,a[2]+.5],[a[0]+g*.05,.30,a[2]+1.4],[a[0]+g*.08,.45,a[2]+2.05],[a[0]+g*.08,.95,a[2]+2.35],[a[0]+g*.08,1.35,a[2]+2.15]]);F=lambda P,q=q:smax(smin(smin(smin(bone_(P,q[0],q[1],.46,.44),bone_(P,q[1],q[2],.44,.33),.15),bone_(P,q[2],q[3],.33,.20),.1),smin(bone_(P,q[3],q[4],.20,.12),bone_(P,q[4],q[5],.12,.06),.05),.06),-(P[...,1]-.03),.04);f.sculpt(lambda P,a=a,F=F:smin(F(P),bone_(P,[a[0],.6,a[2]],[a[0],1.35,a[2]-.02],.44,.42),.2),[a[0]-.8,0,a[2]-1.1],[a[0]+.8,1.8,a[2]+2.8],.075,lambda P,c=c:np.where(P[:,1:2]<.10,.5,1)*c*(.8+.4*fbm(P,2,2,6))[:,None],(.45,0,0),'foot'+S);f.orb(q[-1]+[0,.05,-.10],.14,go,(.25,.95,0),'foot'+S,10,8)
        w=f.at('hand'+S);d=f.at('fore'+S)-w;t=np.linspace(0,TAU,40,endpoint=False);d=nz(d);x=nz(np.cross(d,[0,.1,1]));y=np.cross(d,x);rr=.33;G=[w+d*(.35+v)+np.outer(np.cos(t),x)*(rr+o_+z_*np.sin(t*8))[:,None]+np.outer(np.sin(t),y)*(rr+o_+z_*np.sin(t*8))[:,None] for v,o_,z_ in((.25,.0,0),(.05,.10,.03),(-.18,.26,.07),(-.30,.33,.09))];i=np.arange(160).reshape(4,40);j=np.roll(i,-1,1);f.add(np.concatenate(G),np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4),cr,(.9,0,0),bone='fore'+S,two=True)
    # the jacket hangs in points, each with a bell
    def co(P,v):a=np.arctan2(P[:,0],P[:,2]-.1);k=np.floor(a/TAU*8+.5).astype(int);return np.where((k%2==0)[:,None],red,cr*.8)*(.72+.5*fbm(P,1.1,3,2))[:,None]
    nu=128;f.skirt(7.35,5.5,co,flare=.62,off=.16,folds=8,deep=.05,nu=nu,nv=12);soft(f);P=f.parts[-1][0];a=np.linspace(0,TAU,nu+1);pt=np.abs((a/TAU*8+.5)%1-.5)*2;v=np.repeat(np.linspace(0,1,13),nu+1);P[:,1]+=v*(np.tile(pt,13)*-1.0+.45);f.parts[-1][2]=geo.normals(P,f.parts[-1][1]);last=P[-(nu+1):];WW=f.parts[-1][5][-(nu+1):]
    for k in range(8):i=int(round((k+.5)*nu/8))%nu;f.orb(last[i]-[0,.10,0],.13,go,(.25,.95,0),W_(WW[i]),10,8)
    p,c0,W=girdle(f,7.35,.10);f.tube(p,.13,go,8,(.35,.9,0),W=W,closed=True)
    for y in(10.3,9.6,8.9,8.2):k=f.tree.query([0,y,1.8])[1];f.orb([0,y,f.P[k,2]+.24],.16,cr,(.85,0,0),'chest' if y>8.6 else 'spine',12,9)
    # the ruff
    a=np.linspace(0,TAU,160,endpoint=False);d=np.stack([np.sin(a),0*a,np.cos(a)],1);c0=np.array([0,n[1]+.22,n[2]+.10])
    for lay,(r1,y0) in enumerate(((1.55,0.),(1.30,.20))):G=np.stack([c0+d*(.50+(r1-.50)*v)+np.outer(y0-.14*v**2+.15*v**.7*np.sin(a*17+lay),[0,1,0]) for v in np.linspace(0,1,6)],0);i=np.arange(960).reshape(6,160);j=np.roll(i,-1,1);f.add(G.reshape(-1,3),np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4),np.repeat(np.linspace(.62,1.05,6),160)[:,None]*cr*1.05,(.85,0,0),bone='neck',two=True)
    # the cap
    O=Over(f,h+[0,.48,.05]);side=lambda ph:np.abs((ph+np.pi)%TAU-np.pi);end=lambda ph:(lambda q:1.05+(2.25-1.05)*smooth(.80,1.45,q))(side(ph));P,t,ph=O.sheet(end,lambda t,th,p:.13+.05*np.sin(np.clip(t,0,1)*np.pi),18,96);cc=lambda P:np.where((P[:,0]>0)[:,None],red,bk)*(.72+.5*fbm(P,1.1,3,2))[:,None];f.add(P,quads(18,96)[:,::-1],cc(P),(.5,0,0),bone='head',two=bk);soft(f)
    a=np.linspace(-1.5,1.5,50);th=end(a);p=np.stack([np.sin(th)*np.sin(a),np.cos(th),np.sin(th)*np.cos(a)],-1);r=O.r(th[None],a[None],(0,2))[0][0];b=O.C+p*(r+.13)[:,None];f.tube(b,.085,go,8,(.35,.9,0),'head')
    for g,c,pts in((1,red,[[.55,.95,0],[1.25,1.35,.05],[1.95,1.05,.10],[2.20,.25,.12]]),(-1,bk,[[.55,.95,0],[1.25,1.35,.05],[1.95,1.05,.10],[2.20,.25,.12]]),(1,cr,[[0,1.05,-.25],[0,1.75,-.9],[0,1.55,-1.7],[0,.75,-2.05]])):
        q=np.array(pts,float);q[:,0]*=g;q=O.C+q*[.9,.9,.9];u=np.linspace(0,1,22);L=np.linspace(0,1,4);from_=np.stack([np.interp(u,L,q[:,i]) for i in range(3)],1)
        for _ in range(8):from_[1:-1]=(from_[:-2]+2*from_[1:-1]+from_[2:])/4
        f.tube(from_,np.interp(u,[0,.12,.5,1],[.62,.52,.30,.09]),c*(.9),14,(.5,0,0),'hat');soft(f);f.orb(from_[-1]-[0,.12,0],.17,go,(.25,.95,0),'hat',12,9)
    return f,'jester',17000
class Puppet(Beast):
    """wood or plush: the same bones as a person, but its own measures. B = {bone: place}"""
    def __init__(s,B,H):
        E={**{n:B[n] for n in B}};h,c,n,k=B['hips'],B['chest'],B['neck'],B['head'];X_=dict(tailL=h+V(.6,.3,0),tailR=h+V(-.6,.3,0),back=h+V(0,.3,-.6),front=h+V(0,.3,.6),cape=c+V(0,.8,-.6),hat=k+V(0,1.2,0),jaw=B.get('jaw',k+V(0,.2,.2)),propL=B['handL']+V(0,-.4,.1),propR=B['handR']+V(0,-.4,.1));E.update({a:b for a,b in X_.items() if a not in E});s.parts=[];s.nm=list(NAMES);s.id=dict(ID);s.par=list(PARENT);s.piv=np.array([E[n] for n in NAMES],float);s.end=s.piv.copy();s.thick=np.full(len(NAMES),.2);s.soft=.35;s.H=H
V=lambda *a:np.array(a,float)
def man(**k):
    """the bones of both sides from those of the left"""
    o={}
    for n,p in k.items():
        p=V(*p);o[n]=p
        if n.endswith('L'):o[n[:-1]+'R']=p*[-1,1,1]
    return o
def soldier():
    """the Corporal: a nutcracker with a tall hat, all turned wood and fresh teeth"""
    f=Puppet(man(hips=(0,4.45,0),spine=(0,4.9,0),chest=(0,5.9,0),neck=(0,7.55,0),head=(0,7.85,0),armL=(1.22,7.05,0),foreL=(1.50,5.65,0),handL=(1.56,4.35,.10),legL=(.52,4.35,0),shinL=(.55,2.45,0),footL=(.56,.50,0),jaw=(0,8.45,-.15)),12.6);red=V(.40,.018,.016);blue=V(.020,.032,.085);wh=V(.60,.56,.47);bk=V(.018,.016,.018);go=(.66,.46,.15);sk=V(.66,.43,.30);gm=(.28,.95,0);gl=(.26,0,0);worn=lambda c:(lambda P,*a:np.asarray(c)*(.86+.24*fbm(P,1.6,3,5))[:,None]*np.where((fbm(P*[1,.5,1],3.2,3,15)>.70)[:,None],V(.9,.75,.55)*.5/np.maximum(np.asarray(c).max(),.05)*.55,1.))
    L=lambda c,pr,col,b,n=26,mat=gl:soft(f.lathe(V(*c),[0,1,0],pr,col,n,mat,b))
    for S,g in(('L',1),('R',-1)):
        x=f.at('leg'+S)[0]*1.;L((x,0,0),[[0,4.62],[.34,4.60],[.50,4.35],[.50,3.9],[.44,3.0],[.42,2.52],[0,2.50]],wh,'leg'+S);L((g*.55,0,0),[[0,2.62],[.40,2.60],[.47,2.45],[.47,2.35],[.42,2.2],[.40,1.2],[.42,.75],[.40,.52],[0,.5]],bk,'shin'+S,mat=(.16,0,0));L((g*.55,0,0),[[.40,2.16],[.52,2.18],[.54,2.30],[.52,2.42],[.40,2.44]],go,'shin'+S,mat=gm)
        f.sculpt(lambda P,g=g:smax(smin(bone_(P,[g*.56,.40,-.28],[g*.58,.34,.92],.44,.36),bone_(P,[g*.56,.45,0],[g*.56,.85,0],.41,.40),.15),-(P[...,1]-.02),.05),[g*.56-.7,0,-1.],[g*.56+.7,1.2,1.5],.07,bk,(.16,0,0),'foot'+S);f.box([g*.57,.06,.30],[.42,.06,.80],V(.09,.05,.025),(.5,0,0),'foot'+S)
        # arms: turned wood with a gold cuff, hands like mittens
        a,e,h=f.at('arm'+S),f.at('fore'+S),f.at('hand'+S);ax=nz(a-e);f.lathe(e,ax,[[0,-.05],[.26,-.02],[.32,.2],[.35,.9],[.37,1.3],[.30,1.52],[0,1.60]],red,22,gl,'arm'+S);soft(f);f.orb(a+[g*.02,.02,0],.40,red,gl,'arm'+S,18,12);f.orb(e,.27,red*.9,gl,'fore'+S,16,10);ax=nz(e-h);f.lathe(h,ax,[[0,.10],[.30,.12],[.31,.5],[.29,.9],[.26,1.25],[0,1.3]],red,20,gl,'fore'+S);soft(f);f.lathe(h,ax,[[.26,.06],[.36,.08],[.39,.22],[.36,.36],[.28,.38]],go,20,gm,'fore'+S)
        f.sculpt(lambda P,h=h,g=g:smin(smin(egg(P,h+[0,-.28,.03],[.15,.30,.24]),egg(P,h+[-g*.02,-.62,.10],[.12,.26,.20]),.12),bone_(P,h+[0,-.18,.20],h+[-g*.02,-.48,.40],.085,.07),.08),h-[.5,1.1,.5],h+[.5,.3,.8],.055,sk,gl,'hand'+S)
        # epaulettes with a fringe
        q=a+[0,.34,0];f.lathe(q,[g*.25,1,0],[[0,.12],[.36,.11],[.44,.04],[.42,-.03],[.30,-.05]],go,22,gm,'chest');t=np.linspace(0,TAU,30,endpoint=False);f.strips(q+np.stack([np.sin(t)*.40,-.02+0*t,np.cos(t)*.40],1),np.stack([np.sin(t)*.35,-1+0*t,np.cos(t)*.35],1),.32,.035,go,'chest',droop=0,mat=gm)
    L((0,0,0),[[0,4.25],[.80,4.28],[1.02,4.45],[1.04,4.75],[.96,5.20],[.98,5.6],[1.12,6.5],[1.12,6.9],[.98,7.25],[.66,7.48],[.50,7.56],[0,7.58]],red,'chest',34);P,W=f.parts[-1][0],f.parts[-1][5];k=smooth(4.7,5.6,P[:,1]);W[:]=0;W[:,ID['hips']]=1-k;W[:,ID['chest']]=k
    f.lathe([0,0,0],[0,1,0],[[.98,4.86],[1.22,4.2],[1.34,3.75],[1.30,3.73],[1.16,4.2],[.95,4.8]],red*.95,34,gl,'hips');soft(f);f.lathe([0,0,0],[0,1,0],[[1.30,3.86],[1.37,3.80],[1.37,3.70],[1.30,3.68]],go,34,gm,'hips');f.lathe([0,0,0],[0,1,0],[[.92,4.98],[1.06,5.0],[1.07,5.28],[.94,5.30]],bk,34,(.2,0,0),'hips');f.box([0,5.14,1.06],[.24,.20,.05],go,gm,'hips');f.box([0,5.14,1.09],[.15,.11,.05],bk,gl,'hips')
    for i in range(5):  # gold cords with buttons
        y=5.62+i*.33;r=np.interp(y,[5.6,6.5,6.9],[.98,1.12,1.12])+.02;t=np.linspace(-.62,.62,15);f.tube(np.stack([np.sin(t)*r,y+.10*np.abs(t/.62)**1.5*0+.03*np.cos(t*5),np.cos(t)*r],1),.045,go,6,gm,'chest')
        for s in(-.62,0,.62):f.orb([np.sin(s)*(r+.03),y+.02,np.cos(s)*(r+.03)],.085,go,gm,'chest',10,7)
    f.lathe([0,7.50,0],[0,1,0],[[.50,-.06],[.62,0],[.60,.16],[.52,.20]],go,26,gm,'chest')
    # the head: a block of wood, with a mouth that really bites
    hd=lambda P:smax(smin(egg(P,[0,8.75,0],[.98,1.16,.96]),bone_(P,[0,7.75,0],[0,9.5,0],.80,.84),.25),-smax(smax(np.abs(P[...,0])-.50,P[...,1]-8.42,.03),-(P[...,2]-.10),.03),.04)
    def face(P):
        C=np.ones((len(P),3))*sk*(.90+.2*fbm(P,1.6,3,5))[:,None];r=np.hypot(np.abs(P[:,0])-.52,(P[:,1]-8.72));k=(smooth(.24,.18,r)*(P[:,2]>.3))[:,None]*.85;C=C*(1-k)+V(.62,.07,.05)*k;return np.where((P[:,1:2]<8.45)&(P[:,2:3]<.45)&(np.abs(P[:,0:1])<.49),.02,C)
    f.sculpt(hd,[-1.2,7.3,-1.2],[1.2,10.1,1.2],.050,face,gl,'head');f.orb([0,8.86,1.02],.15,sk*[1.1,.72,.62],gl,'head',14,10,(1,1,1.25))
    zz=np.linspace(0,1.4,281)
    def skin_at(x,y):
        d=hd(np.stack([np.repeat(np.ravel(x)[:,None],281,1),np.repeat(np.ravel(y)[:,None],281,1),np.repeat(zz[None],np.size(x),0)],-1));return zz[280-np.argmax(d[:,::-1]<0,1)]
    def disc(x,y,rx,ry,c,up,mat=gl,n=36):
        a=np.linspace(0,TAU,n+1)[:-1];r=np.linspace(0,1,5)[1:];X=np.r_[x,(x+np.outer(r,np.cos(a))*rx).ravel()];Y=np.r_[y,(y+np.outer(r,np.sin(a))*ry).ravel()];P=np.stack([X,Y,skin_at(X,Y)+up],1);I=[[0,1+i,1+(i+1)%n] for i in range(n)]
        for j in range(3):I+=[q for i in range(n) for q in([1+j*n+i,1+(j+1)*n+i,1+(j+1)*n+(i+1)%n],[1+j*n+i,1+(j+1)*n+(i+1)%n,1+j*n+(i+1)%n])]
        f.add(P,np.array(I),c,mat,bone='head')
    for s in(1,-1):
        x=s*.33;disc(x,9.12,.265,.325,bk,.010);disc(x,9.12,.228,.288,V(.74,.71,.64),.018);disc(x,9.085,.145,.150,V(.02,.07,.13),.026);disc(x,9.085,.120,.125,V(.05,.20,.30),.030);disc(x,9.085,.068,.070,V(.003,.003,.004),.036,(.10,0,0));disc(x+.05,9.145,.030,.032,V(.95,.95,.95),.042)
        t=np.linspace(0,1,13);bx=s*(.14+.46*t);by=9.55+.11*np.sin(t*2.7);f.tube(np.stack([bx,by,skin_at(bx,by)+.01],1),.055*np.sin(np.clip(t*.9+.1,0,1)*np.pi)**.5+.012,bk,8,gl,'head')
    w=.108
    for i in range(8):f.box([(i-3.5)*w,8.38,.78+.06*np.cos((i-3.5)*.42)],[w*.46,.13,.07],V(.74,.70,.58),(.22,0,0),'head');f.box([(i-3.5)*w,8.08,.80+.06*np.cos((i-3.5)*.42)],[w*.46,.13,.07],V(.74,.70,.58),(.22,0,0),'jaw')
    f.sculpt(lambda P:smax(smax(np.abs(P[...,0])-.46,np.abs(P[...,1]-7.70)-.36,.05),np.hypot(P[...,0],P[...,2])-.97,.05),[-.7,7.2,-.2],[.7,8.2,1.2],.055,lambda P:sk*(.88+.2*fbm(P,1.6,3,5))[:,None],gl,'jaw')
    R=np.random.default_rng(4);ha=V(.50,.48,.44)
    for s in(1,-1):t=np.linspace(0,1,12);f.tube(np.stack([s*(.04+.60*t),8.60-.10*np.sin(t*3.1)+.16*t**2,1.02-.30*t*t],1),.10*np.sin(np.clip(t*.92+.08,0,1)*np.pi)**.6+.02,bk*1.6,9,(.35,0,0),'head')
    n=64;x=R.uniform(-.40,.40,n);hair(f,ha,np.stack([x,7.52+.10*np.abs(x),.94-.4*x*x],1),np.stack([x*.3,-1+0*x,.22+0*x],1),.75,.085,.2,4,'jaw');t=np.r_[R.uniform(1.15,2.6,60),R.uniform(3.68,5.13,60)];hair(f,ha,np.stack([np.sin(t)*.93,8.9+R.uniform(-.5,.55,120),np.cos(t)*.93],1),np.stack([np.sin(t)*.5,-1+0*t,np.cos(t)*.5],1),.85,.085,.3,6)
    # the hat
    L((0,0,0),[[.90,9.72],[1.02,9.74],[1.02,10.0],[1.06,10.8],[1.16,11.9],[1.12,12.0],[0,12.06]],bk,'hat',34,(.20,0,0));f.lathe([0,0,0],[0,1,0],[[1.0,9.70],[1.10,9.74],[1.10,9.98],[1.0,10.02]],go,34,gm,'hat');f.lathe([0,0,0],[0,1,0],[[1.10,11.72],[1.22,11.76],[1.23,11.94],[1.12,11.98]],go,34,gm,'hat');a=np.linspace(-1.15,1.15,24);f.add(np.concatenate([np.stack([np.sin(a)*r,9.76-d*np.cos(a)+0*a,np.cos(a)*r],1) for r,d in((1.02,0),(1.30,.10),(1.42,.20))]),quads(2,23)[:,::-1],bk,(.16,0,0),bone='hat',two=True);f.orb([0,10.75,1.08],.30,go,gm,'hat',14,9,(1,1.15,.35));f.tube(np.stack([np.sin(np.linspace(-1.3,1.3,20))*1.13,10.95-.55*np.cos(np.linspace(-1.3,1.3,20))+.1,np.cos(np.linspace(-1.3,1.3,20))*1.13+.03],1),.04,go,6,gm,'hat')
    n=90;t=R.uniform(0,TAU,n);u=R.random(n);f.strips(np.stack([.10*np.sin(t),11.5+u*1.3,1.02+.10*np.cos(t)+.1*u],1),np.stack([np.sin(t)*.7,.75+0*t,np.cos(t)*.7],1),.42,.05,V(.55,.03,.03)*R.uniform(.7,1.3,(n,1)),'hat',droop=.3,mat=(.8,0,0))
    # the key in his back
    f.tube([[0,6.3,-1.0],[0,6.3,-1.75]],.09,go,10,gm,'cape')
    for s in(1,-1):t=np.linspace(0,TAU,22,endpoint=False);f.tube(np.stack([s*.34+.30*np.cos(t),6.3+.24*np.sin(t),-1.75+0*t],1),.07,go,8,gm,'cape',closed=True)
    return f,None,17000
def bear():
    """Mr. Button: an old bear. One eye is a button, where the other was there are only threads"""
    f=Puppet(man(hips=(0,2.75,0),spine=(0,3.2,0),chest=(0,4.3,0),neck=(0,5.75,.05),head=(0,6.05,.05),armL=(1.18,5.35,.05),foreL=(1.72,4.25,.10),handL=(1.98,3.20,.25),legL=(.72,2.45,.05),shinL=(.84,1.45,.08),footL=(.88,.48,.0)),8.9);R=np.random.default_rng(8);fur=V(.235,.125,.052);pale=V(.42,.29,.155);pink=V(.34,.10,.085);P_=[];wool=(.95,0,0)
    co=lambda P:fur*(.60+.75*fbm(P,1.6,3,3))[:,None]*(1-.35*smooth(.6,.8,fbm(P,.7,3,9)))[:,None]
    def piece(F,lo,hi,b=None,W=None,col=co,d=.085,mat=wool,seed=1):
        f.sculpt(F,lo,hi,d,col,mat,b,W);P,T,N=f.parts[-1][:3]
    tr=lambda P:(lambda k:np.stack([(1-k) if n=='hips' else k if n=='chest' else 0*k for n in NAMES],1))(smooth(2.9,4.5,P[:,1]))
    body_=lambda P:smin(egg(P,[0,3.35,.05],[1.30,1.35,1.12]),egg(P,[0,4.75,0],[1.06,1.05,.90]),.5);piece(body_,[-1.6,1.8,-1.4],[1.6,6.1,1.5],W=tr)
    for S,g in(('L',1),('R',-1)):
        a,e,h=f.at('arm'+S),f.at('fore'+S),f.at('hand'+S);piece(lambda P,a=a,e=e:bone_(P,a+[-g*.15,.05,0],e,.46,.38),np.minimum(a,e)-.7,np.maximum(a,e)+.7,'arm'+S,seed=2);piece(lambda P,e=e,h=h:smin(bone_(P,e,h,.38,.36),egg(P,h+[g*.02,-.20,.06],[.36,.42,.38]),.15),np.minimum(e,h)-.8,np.maximum(e,h)+.7,'fore'+S,seed=3);f.orb(h+[-g*.02,-.34,.24],.25,pale*.9,(.9,0,0),'fore'+S,14,9,(1,1.05,.55))
        a,e,h=f.at('leg'+S),f.at('shin'+S),f.at('foot'+S);piece(lambda P,a=a,e=e:bone_(P,a,e,.62,.50),np.minimum(a,e)-.9,np.maximum(a,e)+.9,'leg'+S,seed=4);piece(lambda P,e=e,h=h:bone_(P,e,h,.50,.44),np.minimum(e,h)-.7,np.maximum(e,h)+.7,'shin'+S,seed=5);piece(lambda P,h=h:smax(smin(egg(P,h+[0,-.02,.35],[.46,.46,.78]),bone_(P,h,h+[0,.5,0],.42,.42),.2),-(P[...,1]-.02),.05),h-[.8,.6,.8],h+[.8,.9,1.5],'foot'+S,seed=6);f.orb(h+[0,.10,1.04],.30,pale*.9,(.9,0,0),'foot'+S,14,9,(1,1.05,.35))
    hd=f.at('head')-[0,.30,0];sk=lambda P:smin(egg(P,hd+[0,1.05,.0],[1.18,1.05,1.02]),egg(P,hd+[0,.78,.86],[.52,.44,.52]),.22);mz=lambda P:np.where(((P[:,2]>hd[2]+.90)&(np.hypot(P[:,0],P[:,1]-hd[1]-.78)<.52))[:,None],pale*(.8+.4*fbm(P,2,3,4))[:,None],co(P));piece(sk,hd-[1.5,.4,1.4],hd+[1.5,2.4,1.8],'head',col=mz,mat=lambda P:np.stack([np.where((P[:,2]>hd[2]+1.02)&(np.hypot(P[:,0],P[:,1]-hd[1]-.78)<.46),.99,.95),0*P[:,0],0*P[:,0]],1))
    for s in(1,-1):piece(lambda P,s=s:smax(egg(P,hd+[s*.92,1.88,-.05],[.44,.46,.26]),-egg(P,hd+[s*.94,1.86,.22],[.28,.30,.20]),.06),hd+[s*.92-.6,1.3,-.5],hd+[s*.92+.6,2.5,.4],'head',seed=8);f.orb(hd+[s*.93,1.86,.06],.26,pale*.8,(.9,0,0),'head',12,8,(1,1.05,.35))
    # the nose, a mouth of thread, and a tongue of felt that somebody has chewed on
    nz_=hd+[0,1.00,1.37];bk=V(.016,.013,.014);f.orb(nz_,.17,bk,(.35,0,0),'head',14,9,(1.25,.85,.7));th=lambda q,r=.022,c=bk,b='head':f.tube(np.array(q,float),r,c,6,(.7,0,0),b)
    th([hd+[0,.90,1.42],hd+[0,.66,1.42]]);[th([hd+[0,.66,1.42],hd+[s*.13,.55,1.38],hd+[s*.27,.56,1.28],hd+[s*.36,.64,1.17]]) for s in(1,-1)]
    for i in range(7):x=(i-3)*.095;y=.60-.05*np.cos(x*6);z=1.41-.9*x*x;th([hd+[x-.015,y+.07,z],hd+[x+.015,y-.07,z]],.014)
    # his one eye, sewn on with a cross; of the other only the threads are left
    e=hd+[-.43,1.28,.86];n=nz(V(-.30,.10,.95));e=e+n*.09;f.lathe(e+n*.05,n,[[0,-.03],[.262,-.03],[.287,.015],[.262,.065],[.210,.07],[.190,.035],[0,.035]],bk*1.5,28,(.16,0,0),'head');x=nz(np.cross([0,1,0],n));y=np.cross(n,x)
    for a,b in((1,1),(1,-1)):th([e+n*.09-x*.055*a-y*.055*b,e+n*.115,e+n*.09+x*.055*a+y*.055*b],.016,pale*1.2)
    e=hd+[.43,1.28,.86];n=nz(V(.30,.10,.95));e=e+n*.07;x=nz(np.cross([0,1,0],n));y=np.cross(n,x);[th([e+n*.05-x*.16*a-y*.16*b,e+n*.11,e+n*.05+x*.16*a+y*.16*b],.022,V(.30,.03,.03)) for a,b in((1,1),(1,-1))];th([e+n*.08,e+n*.16-[0,.25,0],e+n*.13-[-.03,.62,0],e+n*.16-[.02,.92,-.05]],.014,V(.30,.03,.03))
    # the seam down his belly has given way
    t=np.linspace(0,1,24);y=5.5-3.0*t;z=np.array([np.interp(0,-body_(np.stack([0*np.linspace(0,1.6,60),np.full(60,v),np.linspace(0,1.6,60)],1)),0) if 0 else np.linspace(0,1.6,160)[np.argmax(body_(np.stack([np.zeros(160),np.full(160,v),np.linspace(0,1.6,160)],1))>0)] for v in y])
    wd=.17*np.exp(-((t-.55)/.16)**2);W=tr(np.stack([0*y,y,z],1))
    for s in(1,-1):f.tube(np.stack([s*(wd+.012),y,z+.035-.05*wd],1),.030,fur*.55,6,(.9,0,0),W=W)
    k=t[:-1][(t[:-1]>.32)&(t[:-1]<.80)];n=70;u=R.uniform(.36,.74,n);f.strips(np.stack([R.normal(0,.05,n),5.5-3.0*u,np.interp(u,t,z)-.06],1),np.stack([R.normal(0,.6,n),R.normal(-.2,.5,n),1+0*u],1),.24,.05,V(.66,.60,.48),None,tr(np.stack([0*u,5.5-3*u,0*u],1)),.9,9,(.95,0,0),3)
    for i in range(13):
        u=i/12;j=int(u*23);w=wd[j]+.10;
        if .38<u<.72 and i%2:continue
        f.tube([[-w,y[j]+.05,z[j]+.01],[0,y[j],z[j]+.075],[w,y[j]-.05,z[j]+.01]],.018,V(.30,.03,.03),5,(.7,0,0),W=np.repeat(W[j][None],3,0))
    # a patch, and a ribbon around his neck
    a=np.linspace(0,TAU,40,endpoint=False);ng=V(0,5.78,.05);r=.80;f.tube(np.stack([np.sin(a)*r,ng[1]-.08*np.cos(a),ng[2]+np.cos(a)*r*.93],1),.10,pink,8,(.45,0,0),'neck',closed=True);bow(f,ng+[0,-.10,.90],[1,0,0],[0,1,.1],.72,pink,'neck',.8);return f,None,11000
class W_:
    """the bones of one point, for something small that hangs there"""
    def __init__(s,w):s.w=w
def clara():return child('clara',(.50,.455,.375),(.20,.022,.026),(.085,.036,.016))
def twin():return child('twin',(.036,.034,.040),(.055,.045,.050),(.40,.27,.115),True)
ALL=dict(clara=clara,twin=twin,baby=baby,jester=jester,soldier=soldier,bear=bear)
# ---------- the end ----------
def shade(f,h,far=4.5):
    """how open every point of the head is, with hair and clothes around it"""
    P,N=h['P'],h['N'];R=np.random.default_rng(1);a=np.zeros(len(P));w=np.zeros(len(P))
    for d in R.normal(size=(96,3)):
        d/=np.linalg.norm(d);c=N@d;k=np.where(c<0,-1,1)[:,None];dd=d*k;c=np.abs(c);q=f.air.run((P+N*.03+dd*.01).astype(np.float32),dd.astype(np.float32),query='DISTANCE');q=np.where(np.isfinite(q)&(q>0)&(q<far),q/far,1.);a+=c*np.sqrt(q);w+=c
    return np.clip(a/w*1.15,.05,1)
def main(out,names):
    from PIL import Image
    os.makedirs(out+'/faces',exist_ok=True);os.makedirs(out+'/cast',exist_ok=True);o=geo.Out(out+'/cast');o.J['names']=NAMES;o.J['parent']=PARENT;fo=geo.Out(out+'/faces');fo.J['extra']={};old=out+'/faces/parts.json'
    if os.path.exists(old):q=json.load(open(old));fo.J['extra']=q['extra'];fo.J['parts']=[p for p in q['parts'] if p['name'].replace('-s','') not in names]
    for n in names:
        f,who,tris=ALL[n]();h=faces.head(f,who) if who else None
        if h:f.also=[h['P'][h['T']]]
        f.done(o,n,tris,extra={'names':f.nm,'parent':f.par} if hasattr(f,'nm') else {})
        if h:
            h['col'][:,0]=shade(f,h);p=dict(name=n,uv=1,col=4,dir=4,morphs=[],mat=n,tris=6400,err=.006);g=f'{out}/faces/{n}'
            for k,a,t in(('pos',h['P']*.1,np.float32),('nor',h['N'],np.float32),('uv',h['uv'],np.float32),('idx',h['T'],np.uint32),('col',np.clip(h['col']*255+.5,0,255),np.uint8),('dir',np.clip(h['dir']*255+.5,0,255),np.uint8)):np.asarray(a,t).tofile(f'{g}.{k}')
            for k in('pos','nor','uv','idx','col','dir'):open(f'{g}-s.{k}','wb').write(open(f'{g}.{k}','rb').read())
            fo.J['parts'].append(p);fo.J['parts'].append({**p,'name':n+'-s','tris':520,'err':.05});fo.J['extra'][n]=dict(eyes=np.round(np.array(h['eyes'])*.1,5).tolist(),head=np.round(f.at('head')*.1,4).tolist(),jaw=np.round(f.at('jaw')*.1,4).tolist());Image.fromarray((np.clip(h['pic'],0,1)**(1/2.2)*255+.5).astype(np.uint8)).save(f'{g}.webp',quality=84,method=6)
    o.done();fo.done()
if __name__=='__main__':main(sys.argv[1],[a for a in sys.argv[2:] if a in ALL] or list(ALL))
