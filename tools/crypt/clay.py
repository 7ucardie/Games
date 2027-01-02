"""Soft shapes that flow into each other: eggs, rods and boxes are added and taken away, and the skin around what is left becomes the mesh.
One square of the grave is 1 wide. Every thing lies with the middle of its first square at 0, 0; z comes towards you, from -.5 to .5."""
import numpy as np
from skimage import measure
from scipy import ndimage as nd
V=lambda *a:np.array(a,float)
def sm(a,b,x):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def rot(z=0,x=0,y=0):
    c,s=np.cos,np.sin;return np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])@np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])@np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])
class Clay:
    """a block of w by h squares. Every material has its own field (how far it is to its skin, negative = inside)"""
    def __init__(s,w,h,px=.0165):
        s.w=w;s.h=h;s.px=px;s.lo=V(-.53,-.53,-.53);n=[int(np.ceil((b-a)/px))+1 for a,b in zip(s.lo,(w-.47,h-.47,.53))];s.g=[(s.lo[i]+np.arange(n[i])*px).astype(np.float32) for i in range(3)];s.n=n;s.f={};s.mat=None
    def on(s,mat):
        """from here on everything is made of mat"""
        if mat not in s.f:s.f[mat]=np.full(s.n,9.,np.float32)
        s.mat=mat;return s
    def near(s,lo,hi):return tuple(slice(max(0,int((a-o)/s.px)),max(0,min(n,int((b-o)/s.px)+2))) for a,b,o,n in zip(lo,hi,s.lo,s.n))
    def at(s,q):x,y,z=[s.g[i][q[i]] for i in range(3)];return np.stack(np.broadcast_arrays(x[:,None,None],y[None,:,None],z[None,None,:]),-1)
    def _do(s,lo,hi,fn,k,cut):
        m=abs(k)+s.px*3;q=s.near(np.asarray(lo)-m,np.asarray(hi)+m)
        if any(i.stop<=i.start for i in q):return s
        d=fn(s.at(q)).astype(np.float32)
        for f in (s.f.values() if cut=='all' else [s.f[s.mat]]):
            o=f[q]
            if cut:
                if k>0:h=np.clip(.5-.5*(o+d)/k,0,1);o=o*(1-h)-d*h+k*h*(1-h)
                else:o=np.maximum(o,-d)
            elif k>0:h=np.clip(.5+.5*(o-d)/k,0,1);o=o*(1-h)+d*h-k*h*(1-h)
            else:o=np.minimum(o,d)
            f[q]=o
        return s
    def egg(s,c,r,k=.05,turn=None,cut=False):
        c,r=V(*c),V(*(r if np.ndim(r) else (r,)*3));m=r.max() if turn is not None else r
        def f(X):p=X-c;p=p@turn if turn is not None else p;a=np.linalg.norm(p/r,axis=-1);b=np.linalg.norm(p/(r*r),axis=-1);return a*(a-1)/np.maximum(b,1e-6)
        return s._do(c-m,c+m,f,k,cut)
    def rod(s,pts,r,k=.02,soft=.02,cut=False,flat=1.):
        """a rod along points; r may change along the way. flat below 1 = thinner towards you"""
        p=np.array(pts,float);r=np.broadcast_to(np.asarray(r,float),len(p));z=V(1,1,1/flat);p=p*z
        def f(X):
            X=X*z;o=None
            for a,b,r0,r1 in zip(p,p[1:],r,r[1:]):
                q=b-a;h=np.clip(((X-a)@q)/max(q@q,1e-9),0,1);e=np.linalg.norm(X-a-h[...,None]*q,axis=-1)-(r0+(r1-r0)*h)
                if o is None:o=e
                else:h=np.clip(.5+.5*(o-e)/soft,0,1);o=o*(1-h)+e*h-soft*h*(1-h)
            return o*(flat if flat<1 else 1)
        m=r.max();return s._do(p.min(0)/z-m,p.max(0)/z+m,f,k,cut)
    def box(s,c,h,r=.02,k=.0,turn=None,cut=False):
        c,h=V(*c),V(*h);m=np.linalg.norm(h) if turn is not None else h
        def f(X):p=X-c;p=p@turn if turn is not None else p;q=np.abs(p)-h+r;return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
        return s._do(c-m,c+m,f,k,cut)
    def plate(s,mask,z0,z1,r=.03,k=.0,cut=False,inset=.0):
        """something flat with the outline of mask(x, y), from z0 to z1, with round edges"""
        u=3;x=s.lo[0]-.2+np.arange(int((s.w+.5)/s.px*u))*s.px/u;y=s.lo[1]-.2+np.arange(int((s.h+.5)/s.px*u))*s.px/u;X,Y=np.meshgrid(x,y,indexing='ij');M=mask(X,Y);e=s.px/u;D=((nd.distance_transform_edt(~M)-nd.distance_transform_edt(M))*e+inset).astype(np.float32);D=nd.gaussian_filter(D,u*.5);i,j=np.argwhere(M).min(0),np.argwhere(M).max(0)
        def f(p):
            d=nd.map_coordinates(D,[(p[...,0]-x[0])/e,(p[...,1]-y[0])/e],order=1);a=d+r;b=np.abs(p[...,2]-(z0+z1)/2)-(z1-z0)/2+r;return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
        return s._do((x[i[0]],y[i[1]],z0),(x[j[0]],y[j[1]],z1),f,k,cut)
    def rough(s,a=.004,big=.18,seed=1,mats=None):
        """nothing that grew, or that lay in the ground for long, is quite smooth"""
        q=np.random.default_rng(seed);n=nd.gaussian_filter(q.normal(size=s.n).astype(np.float32),big/s.px/2.5);m=nd.gaussian_filter(q.normal(size=s.n).astype(np.float32),big/s.px/8);n=a*n/n.std()+a*.55*m/m.std()
        for k in(mats or s.f):s.f[k]=s.f[k]+n
        return s
    def mesh(s,soft=.55):
        """the skin of everything together: points, normals, triangles"""
        d=nd.gaussian_filter(np.minimum.reduce(list(s.f.values())),soft);d=np.pad(d,1,constant_values=.2);v,f,_,_=measure.marching_cubes(d,0.,gradient_direction='ascent');g=np.gradient(d);n=np.stack([nd.map_coordinates(g[i],v.T,order=1) for i in range(3)],-1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];bad=(np.cross(b-a,c-a)*n[f].sum(1)).sum(1)<0;f=f.copy();f[bad]=f[bad][:,::-1];return (v-1)*s.px+s.lo,n,f
    def which(s,P):
        """what every point of the skin is made of"""
        k=list(s.f);q=((P-s.lo)/s.px).T;d=np.stack([nd.map_coordinates(s.f[m],q,order=1,mode='nearest') for m in k]);return np.array(k)[d.argmin(0)]
