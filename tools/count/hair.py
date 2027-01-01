"""Hair: a dark cap on the skull and a couple of thousand combed locks on top of it; eyebrows the same way, hair by hair. Everything in dm on the standing body."""
import numpy as np,bpy,geo
from dress import Cloth,nz,smooth
C0=np.array([0,8.1,.42])
LINE=np.array([[0,8.60],[4,8.66],[9,8.80],[16,8.95],[26,9.03],[37,9.0],[47,8.84],[56,8.60],[64,8.40],[71,8.27],[76,8.16],[81,8.12],[88,8.22],[91,8.32],[95,8.42],[103,8.50],[113,8.36],[120,8.0],[127,7.55],[138,7.28],[160,7.18],[180,7.16]])
def alpha(p):return np.degrees(np.arctan2(np.abs(p[...,0]),p[...,2]-C0[2]))
def inside(p):
    """how far inside the hair a spot on the skull is (dm, about); negative = skin"""
    a=alpha(p);h=np.interp(a,LINE[:,0],LINE[:,1]);sl=np.abs(np.gradient(LINE[:,1],LINE[:,0]));k=np.interp(a,LINE[:,0],sl);r=np.hypot(p[...,0],p[...,2]-C0[2]);s=k*57.3/np.maximum(r,.35);return (p[...,1]-h)/np.sqrt(1+s*s)
def flow(p,n):
    """slicked straight back, down behind the ears"""
    b=smooth(.15,-.75,p[...,2]-C0[2]);sd=smooth(.55,.95,np.abs(p[...,0]));w=np.stack([-p[...,0]*.35*(1-b),.12*(1-b)-1.25*b-.20*sd*(1-b),-1*np.ones_like(b)*(1-.65*b)],-1);w-=n*(w*n).sum(-1,keepdims=True);return w/(np.linalg.norm(w,axis=-1,keepdims=True)+1e-9)
def earset():
    import mh;e=set()
    for s in'lr':
        for t,k in(('scale-incr',.045),('wing-incr',.05),('shape-pointed',.02)):a,b=mh.target(f'ears/{s}-ear-{t}');e|=set(a[np.linalg.norm(b,axis=1)>k].tolist())
    return e
def skull(V,F):
    """head without the ears: hair must not climb over those"""
    e=earset();q=geo.quads([f for f,_ in F['body'] if all(V[i,1]>6.6 for i in f) and not all(i in e for i in f)]);q,i=geo.compact(q);q2,A=geo.subdiv(q,len(i));P=A@V[i];return P,q2
def cap(P,Q,N,inside=inside,C0=C0):
    """the part of the head under the hair, a little thicker"""
    d=inside(P);k=(d>-.14);f=Q[k[Q].all(1)];f,i=geo.compact(f);t=.006+.105*smooth(0,.5,d[i])+.05*smooth(.2,.9,d[i])*smooth(.5,-.3,np.abs(P[i,0]))*smooth(-.3,.6,P[i,2]-C0[2]);return P[i]+N[i]*(t-.03*smooth(.05,.3,d[i]))[:,None],f,i,d[i]
def locks(P,Q,N,n=2000,seed=3,steps=10,inside=inside,flow=flow,C0=C0,long=(.9,1.9),grey=lambda h,a:np.exp(-((a-76)/19)**2)*smooth(8.95,8.25,h[1])*.85,thick=1.,full=lambda c:1.):
    """combed along flow, from every spot where inside > 0; grey: how much of a lock is the second colour"""
    R=np.random.default_rng(seed);S=Cloth(P,Q);d=inside(P);t=geo.tris(Q);c=P[t].mean(1);dc=inside(c);ar=np.linalg.norm(np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]),axis=1);w=ar*(dc>.0)*(1+3.2*np.exp(-(dc/.10)**2)+1.2*(c[:,2]>C0[2]+.2))*full(c);w/=w.sum();k=R.choice(len(t),n,p=w);u=R.random((n,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);p=P[t[k,0]]+(P[t[k,1]]-P[t[k,0]])*u[:,:1]+(P[t[k,2]]-P[t[k,0]])*u[:,1:]
    out=[];uv=[];col=[];tan=[];nor=[];order=R.permutation(n)
    for i in order:
        q=p[i];h,nn=S.near(q);nn=nn if nn@(h-C0)>0 else -nn;dq=float(inside(h));L=R.uniform(*long)*(1.15 if dq<.15 else 1);st=L/(steps-1);lift=R.uniform(.0,.05);wob=R.normal(0,.10);pts=[];ns=[];s=h.copy()
        for j in range(steps):
            m,nn=S.near(s);nn=nn if nn@(m-C0)>0 else -nn;di=float(inside(m));x=j*st;th=(.012+.115*thick*smooth(0,.5,max(di,0)))*(.25+.75*smooth(0,.30,x))+lift*smooth(0,.35,x)+.05*smooth(.2,.9,di)*smooth(.5,-.3,abs(m[0]))*smooth(-.3,.6,m[2]-C0[2])
            pts.append(m+nn*th);ns.append(nn);f=flow(m[None],nn[None])[0];f=f+np.cross(nn,f)*wob*np.sin(x*2.2+i);s=m+nz(f)*st
        pts=np.array(pts);ns=np.array(ns);tg=np.gradient(pts,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9;b=np.cross(tg,ns);roll=R.normal(0,.30);b=b*np.cos(roll)+ns*np.sin(roll);v=np.linspace(0,1,steps);wd=R.uniform(.026,.050)*(.35+.65*smooth(0,.16,v))*(1-smooth(.62,1.02,v)*.88)
        out.append(np.stack([pts-b*wd[:,None],pts+b*wd[:,None]],1));nor.append(np.stack([nz1(ns-b*.75),nz1(ns+b*.75)],1));tan.append(np.stack([tg,tg],1));r=R.random();uv.append(np.stack([np.stack([np.zeros(steps),v],1),np.stack([np.ones(steps),v],1)],1))
        g=grey(h,alpha(h))+.05*R.random();col.append(np.array([r,min(1,g*R.uniform(.5,1.4)),smooth(.0,.14,max(dq,0)),1.]))
    G=np.array(out);f=[]
    for i in range(n):
        o=i*steps*2;a=o+np.arange(steps-1)*2;f.append(np.stack([a,a+1,a+3,a+2],1))
    return G.reshape(-1,3),np.concatenate(f),np.array(uv).reshape(-1,2),np.array(nor).reshape(-1,3),np.array(tan).reshape(-1,3),np.repeat(np.array(col),steps*2,0)
def nz1(a):return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
def brows(P,Q,N,per=330,seed=5,steps=5):
    """eyebrow hairs, swept up at the ends"""
    R=np.random.default_rng(seed);S=Cloth(P,Q);out=[];nor=[];tan=[];uv=[];col=[]
    for s in(1,-1):
        for i in range(per):
            u=.94*R.random()**.9;x=.135+.50*u;y=8.085+.125*np.sin(min(1,u*1.10)*1.70)+.050*u*u;wd=(.034+.018*np.sin(u*np.pi))*(1-.75*smooth(.5,1,u));e=R.uniform(-1,1);h=S.hit(np.array([s*x,y+e*wd,4.]),[0,0,-1])
            if not h:continue
            m,nn,_=h;nn=nn if nn[2]>0 else -nn;ang=np.radians(np.interp(u,[0,.2,.5,1],[62,32,20,16])-e*11+R.normal(0,5));dr=np.array([s*np.cos(ang),np.sin(ang),0]);L=R.uniform(.10,.17)*(1-.35*u);pts=[]
            for j in range(steps):
                v=j/(steps-1);q=m+dr*L*v;k,kn=S.near(q+nn*.02);kn=kn if kn[2]>-.2 else -kn;pts.append(k+kn*(.004+.030*np.sin(v*2.2)))
            pts=np.array(pts);tg=np.gradient(pts,axis=0);tg=nz1(tg);b=nz1(np.cross(tg,nn));v=np.linspace(0,1,steps);w=.0036*(1-.9*v**1.5)*R.uniform(.7,1.3);out.append(np.stack([pts-b*w[:,None],pts+b*w[:,None]],1));nor.append(np.stack([nz1(nn-b*.5)]*2,1) if False else np.repeat(nz1(nn)[None,None],steps,0).repeat(2,1));tan.append(np.stack([tg,tg],1));uv.append(np.stack([np.stack([np.zeros(steps),v*.5],1),np.stack([np.ones(steps),v*.5],1)],1));col.append(np.array([R.random(),1. if R.random()<.16 else 0.,1.,1.]))
    G=np.array(out);n=len(G);f=[]
    for i in range(n):a=i*steps*2+np.arange(steps-1)*2;f.append(np.stack([a,a+1,a+3,a+2],1))
    return G.reshape(-1,3),np.concatenate(f),np.array(uv).reshape(-1,2),np.array(nor).reshape(-1,3),np.array(tan).reshape(-1,3),np.repeat(np.array(col),steps*2,0)
