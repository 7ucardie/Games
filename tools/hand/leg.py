"""Your own leg on the stairs: a laced leather boot and a trouser leg, a right one (the game mirrors it for the left). Units: decimetres.
The boot stands on y=0 with its toe to -z. The trouser leg is a straight tube along y from the hem (0) to the hip (1): the game bends it over ankle, knee and hip."""
import sys,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.join(H,'..','count'),os.path.join(H,'..','cast')]
import geo,skin,hand
from skimage import measure
smooth=skin.smooth
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def bone(P,a,b,r,s=None):
    s=r if s is None else s;a,b=np.asarray(a,float),np.asarray(b,float);ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1);return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-r-(s-r)*t
def carve(f,lo,hi,d):
    lo,hi=np.asarray(lo,float),np.asarray(hi,float);n=np.ceil((hi-lo)/d).astype(int)+1;g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*d for i in range(3)],indexing='ij'),-1);v,t,_,_=measure.marching_cubes(f(g),0,spacing=(d,d,d));v=v+lo;N=grad(f,v);return v,(t if (np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])*N[t[:,0]]).sum(1).mean()>0 else t[:,::-1]),N
def grad(f,P,e=.012):
    g=np.stack([f(P+np.eye(3)[k]*e)-f(P-np.eye(3)[k]*e) for k in range(3)],-1);return g/(np.linalg.norm(g,axis=-1,keepdims=True)+1e-9)
def last(P):
    """the smooth shape of the foot in the boot"""
    Q=P.copy();Q[...,1]=(Q[...,1]-.45)/np.where(Q[...,1]>.45,.92,1)+.45
    a=bone(Q,[-.07,.46,-1.30],[-.02,.57,-.62],.35,.48);b=bone(Q,[-.02,.58,-.62],[.03,.98,.28],.49,.44);c=bone(Q,[.02,.56,-.2],[.02,.60,.80],.40,.42);d=bone(Q,[.02,1.05,.48],[.02,2.6,.60],.46,.50)
    return smin(smin(smin(a,b,.22),c,.25),d,.38)
def boot(P):
    x,y,z=P[...,0],P[...,1],P[...,2];d=last(P);up=smooth(.45,.8,y)
    d=d-.030*smooth(-.93,-.99,z-.35*x*x)                                                     # toe cap
    d=d+.026*sum(np.exp(-((z+o+.10*np.abs(x)+.02*np.sin(x*9+o*20))/.028)**2) for o in(.76,.64,.53))*up*smooth(1.25,1.05,y)   # creases where the foot bends
    d=d-.022*smooth(.62,.68,z)*smooth(1.35,1.27,y)                                          # heel
    s=lace(P);d=d-.045*smooth(.135,.165,np.abs(x))*smooth(.44,.40,np.abs(x))*smooth(-.06,.0,s)*smooth(.62,.74,y)*(z<.62)            # the two flaps with the laces
    d=d+.030*smooth(.15,.10,np.abs(x))*smooth(-.02,.06,s)*smooth(.62,.74,y)*(z<.62)
    d=d-.012*np.sin(y*15+3*z+2*x)*smooth(1.0,1.5,y)*smooth(.1,.5,np.abs(z-.0))               # soft folds around the ankle
    return smax(d,.235-y,.05)
def lace(P):
    """how far up the laces a place is: 0 at the bottom, 1 at the top"""
    return np.clip((P[...,2]+.40)/.62,-1,1)*.55+np.clip((P[...,1]-1.05)/1.2,-1,1)*.45
def outline(P,g=0.):
    F=np.stack([P[...,0],np.zeros(P.shape[:-1]),P[...,2]],-1);a=bone(F,[-.07,0,-1.29],[-.02,0,-.60],.40,.52);b=bone(F,[-.02,0,-.60],[.04,0,.12],.52,.40);c=bone(F,[.04,0,.12],[.02,0,.80],.40,.455);return smin(smin(a,b,.12),c,.12)-g
def sole(P):
    y,z=P[...,1],P[...,2];f=outline(P,.012);w=smax(f,np.abs(y-.200)-.050,.035);h=smax(smax(f+.03,y-.18,.03),smax(-y,-(z-.28-.15*P[...,0]**2),.03),.03);t=smax(smax(f+.03,y-.18,.03),smax(-(y-.06-.055*smooth(-.9,-1.7,z)+.055*smooth(-.2,.12,z)*0),z-.10,.05),.03)
    return np.minimum(np.minimum(w,h),t+.0)
def tubes(L,r,k=6):
    P=[];T=[];c=0
    for p in L:
        p=np.asarray(p,float);n=len(p);t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];u=np.cross(t,[0,0,1.]);u/=np.linalg.norm(u,axis=1)[:,None]+1e-9;v=np.cross(t,u);a=np.linspace(0,2*np.pi,k,endpoint=False);q=(p[:,None]+(u[:,None]*np.cos(a)[None,:,None]+v[:,None]*np.sin(a)[None,:,None])*r).reshape(-1,3)
        f=np.array([[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j] for i in range(n-1) for j in range(k)]);tt=geo.tris(f);m=geo.normals(q,tt);cen=np.repeat(p,k,0)
        if ((q-cen)*m).sum()<0:tt=tt[:,::-1]
        P.append(q);T.append(tt+c);c+=len(q)
    P=np.concatenate(P);T=np.concatenate(T);return P,T,geo.normals(P,T)
def on(x,y0,z0,dy,dz,g):
    """the skin of the boot, seen from (y0,z0) in the direction (dy,dz)"""
    s=np.linspace(0,1.6,400);p=np.stack([np.full(400,x),y0-dy*s,z0-dz*s],-1);i=np.argmax(boot(p)<g);return p[i]
def main(out):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    parts=[];uv=lambda P:np.stack([P[:,0]+P[:,1]*.7,P[:,2]+P[:,1]*.7],1)
    P,T,N=carve(boot,[-.75,.1,-1.95],[.75,2.35,1.45],.068);parts.append(dict(name='leather',P=P,N=N,T=T,uv=uv(P)))
    P,T,N=carve(sole,[-.8,-.1,-1.95],[.8,.4,1.45],.070);parts.append(dict(name='sole',P=P,N=N,T=T,uv=uv(P)))
    # laces: crossed, over the tongue
    row=[(.86,-.50),(1.02,-.33),(1.20,-.16),(1.42,.00),(1.68,.09)];L=[];g=.030;dr=np.array([.86,-.50]);dr/=np.linalg.norm(dr)
    eye=lambda s,i:on(s*.20,row[i][0]+dr[0]*.7,row[i][1]+dr[1]*.7,*dr,g)
    for i in range(4):
        for s in(-1,1):
            a,b=eye(s,i),eye(-s,i+1);m=on(0.,(row[i][0]+row[i+1][0])/2+dr[0]*.7,(row[i][1]+row[i+1][1])/2+dr[1]*.7,*dr,g+(.03 if s>0 else .0));t=np.linspace(0,1,9)[:,None];c=(1-t)**2*a+2*t*(1-t)*(2*m-(a+b)/2)+t*t*b;L.append(c)
    for i in range(5):L.append(np.linspace(eye(-1,i),eye(1,i),7)+np.sin(np.linspace(0,np.pi,7))[:,None]*np.array([0,dr[0],dr[1]])*-.004)
    P,T,N=tubes(L,.026);parts.append(dict(name='lace',P=P,N=N,T=T,uv=uv(P)))
    # the trouser leg: soft folds on the shoe and behind the knee; closed at the top
    nt=44;S=np.concatenate([[.030,.008,0.,.004,.018],np.linspace(.034,1,44),[1.02,1.035,1.04]]);A=np.linspace(0,2*np.pi,nt,endpoint=False);LEN=9.4;n1=lambda x,y,z,f,s:skin.fbm(np.stack([x*f,y*f,z*f],-1),1.,3,s)-.5;Q=[];U=[];SH=[]
    for i,s in enumerate(S):
        x,z=np.cos(A),np.sin(A);y=np.full(nt,s*LEN);w=n1(x*.8,y*.55,z*.8,1.0,3);w2=n1(x*1.5+5,y*1.3,z*1.5,1.0,9);low=np.exp(-((s-.05)/.09)**2);kn=np.exp(-((s-.50)/.10)**2);ph=y*5.2+2.4*np.sin(A*1.+.8)+7*w;fold=(np.sin(ph)*.5+.5)**2
        r=np.interp(s,[0,.05,.25,.48,.60,.85,1.],[.64,.64,.57,.64,.70,.86,.94])+low*(.15*fold-.03)+kn*(.13*(np.sin(y*4.2+5*w+A)*.5+.5)**2*(.5-.5*z*.6)-.03)+.10*w+.09*w2+.020*np.sin(A*2+1.2);crease=.05*np.exp(-((np.arctan2(np.sin(A+np.pi/2),np.cos(A+np.pi/2)))/.16)**2)*smooth(.10,.25,s);r=r+crease
        flat=np.interp(s,[0,.05,.25,.48,.60,.85,1.],[.64,.64,.57,.64,.70,.86,.94]);SH.append(np.clip(.80+(r-flat-low*.02-kn*.01)*3.4,.35,1.))
        if i<2:r=r-.075+.02*i
        if i==2:r=r-.02
        if i>=len(S)-3:r=r*[.86,.5,.0][i-len(S)+3]+(1e-4)
        Q.append(np.stack([x*r,y,z*r],1));U.append(np.stack([A/(2*np.pi)*4.4,np.full(nt,s*LEN)],1))
    Q=np.concatenate(Q);q=np.array([[i*nt+j,i*nt+(j+1)%nt,(i+1)*nt+(j+1)%nt,(i+1)*nt+j] for i in range(len(S)-1) for j in range(nt)]);T=geo.tris(q)[:,::-1];N=geo.normals(Q,T);ring=slice(nt*20,nt*21)
    if (N[ring]*np.stack([np.cos(A),0*A,np.sin(A)],1)).sum()<0:T=T[:,::-1];N=-N
    W=Q.copy();W[:,1]=Q[:,1]/LEN;parts.append(dict(name='trouser',P=W,N=N,T=T,uv=np.concatenate(U),Q=Q+[.02,1.02,.56],QN=N,shade=np.concatenate(SH)))
    sc=rs.EmbreeScene()
    for p in parts:TriangleMesh(sc,p.get('Q',p['P'])[p['T']].astype(np.float32))
    g=9.;TriangleMesh(sc,np.array([[[-g,-.02,-g],[g,-.02,g],[g,-.02,-g]],[[-g,-.02,-g],[-g,-.02,g],[g,-.02,g]]],np.float32))
    hand.pack(parts,sc,os.path.join(out,'leg.bin'))
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else '.')
