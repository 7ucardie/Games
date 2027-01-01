"""Meshes as arrays: smooth subdivision that also carries weights and face shapes, normals, seams and the output for the packer."""
import numpy as np, json, os
from scipy import sparse
def edges(F):
    E=np.concatenate([np.stack([F[:,k],F[:,(k+1)%4]],1) for k in range(4)]);s=np.sort(E,1);u,inv=np.unique(s,axis=0,return_inverse=True);return u,inv.reshape(4,-1).T
def subdiv(F,n,smooth=True):
    """F: quads (m,4). Returns new quads and a matrix that makes the new points from the old ones (Catmull-Clark)"""
    m=len(F);E,Q=edges(F);e=len(E)
    fc=sparse.csr_matrix((np.full(m*4,.25),(np.repeat(np.arange(m),4),F.ravel())),(m,n))
    cnt=np.bincount(Q.ravel(),minlength=e);mid=sparse.csr_matrix((np.full(e*2,.5),(np.repeat(np.arange(e),2),E.ravel())),(e,n))
    if not smooth:A=[sparse.identity(n,format='csr'),mid,fc]
    else:
        ef=sparse.csr_matrix((np.ones(m*4),(Q.ravel(),np.repeat(np.arange(m),4))),(e,m));inner=cnt==2
        a=sparse.diags(np.where(inner,.5,1.));b=sparse.diags(np.where(inner,.25,0.));ep=a@mid+b@(ef@fc)
        # old points
        edgeB=E[~inner];isB=np.zeros(n,bool);isB[edgeB.ravel()]=True
        vf=sparse.csr_matrix((np.ones(m*4),(F.ravel(),np.repeat(np.arange(m),4))),(n,m));k=np.asarray(vf.sum(1)).ravel();ve=sparse.csr_matrix((np.ones(e*2),(E.ravel(),np.repeat(np.arange(e),2))),(n,e));ke=np.asarray(ve.sum(1)).ravel();k=np.maximum(k,1);ke=np.maximum(ke,1)
        In=sparse.diags(1/k)@(sparse.diags(1/k)@(vf@fc))+sparse.diags(2/k)@(sparse.diags(1/ke)@(ve@mid))+sparse.diags((k-3)/k)
        bw=sparse.csr_matrix((np.ones(len(edgeB)*2),(edgeB.ravel(),edgeB[:,::-1].ravel())),(n,n));Bd=.25*sparse.diags(1/np.maximum(np.asarray(bw.sum(1)).ravel(),1))@bw+.75*sparse.identity(n)
        vp=sparse.diags((~isB).astype(float))@In+sparse.diags(isB.astype(float))@Bd;A=[vp,ep,fc]
    f=n+e+np.arange(m);N=np.concatenate([np.stack([F[:,k],n+Q[:,k],f,n+Q[:,(k+3)%4]],1) for k in range(4)]);return N,sparse.vstack(A).tocsr()
def quads(l):return np.array([f if len(f)==4 else [*f,f[-1]] for f in l])
def tris(F):t=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]);return t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
def normals(P,T):
    a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]];n=np.cross(b-a,c-a);o=np.zeros_like(P)
    for k in range(3):
        u=P[T[:,(k+1)%3]]-P[T[:,k]];v=P[T[:,(k+2)%3]]-P[T[:,k]];w=np.arccos(np.clip((u*v).sum(1)/(np.linalg.norm(u,axis=1)*np.linalg.norm(v,axis=1)+1e-12),-1,1));nn=n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)*w[:,None]
        for c in range(3):o[:,c]+=np.bincount(T[:,k],nn[:,c],len(P))
    return o/(np.linalg.norm(o,axis=1)[:,None]+1e-12)
def compact(F,*arrs):
    ids=np.unique(F);m=np.full(ids.max()+1,-1);m[ids]=np.arange(len(ids));return m[F],ids
def seams(F,FT):
    """one point per (position, place on the skin)"""
    k=F.ravel().astype(np.int64)*(FT.max()+1)+FT.ravel();u,i,inv=np.unique(k,return_index=True,return_inverse=True);return inv.reshape(F.shape),F.ravel()[i],FT.ravel()[i]
def top4(M):
    i=np.argsort(-M,1)[:,:4];w=np.take_along_axis(M,i,1);w=w/(w.sum(1,keepdims=True)+1e-9);q=np.floor(w*255+.5).astype(int);q[:,0]+=255-q.sum(1);i=np.where(q>0,i,0);return np.concatenate([i,q],1).astype(np.uint8)
class Out:
    def __init__(s,d):s.d=d;os.makedirs(d,exist_ok=True);s.J=dict(bones=[],axes={},extra={},parts=[])
    def part(s,name,P,N,T,uv=None,skin=None,col=None,morphs={},tris=0,err=.02,mat=None):
        w=lambda k,a,t:np.asarray(a,t).tofile(f'{s.d}/{name}.{k}');w('pos',P,np.float32);w('nor',N,np.float32);w('idx',T,np.uint32);p=dict(name=name,tris=tris,err=err,mat=mat or name)
        if uv is not None:w('uv',uv,np.float32);p['uv']=1
        if skin is not None:w('skin',skin,np.uint8);p['skin']=1
        if col is not None:w('col',np.clip(np.asarray(col)*255+.5,0,255),np.uint8);p['col']=col.shape[1]
        p['morphs']=list(morphs)
        for k,m in morphs.items():w(k,m,np.float32)
        s.J['parts'].append(p)
    def done(s):json.dump(s.J,open(s.d+'/parts.json','w'))
