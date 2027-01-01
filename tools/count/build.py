"""The Count: body, clothes, hair and pictures, ready for the packer. Run after cloth.py, dress.py and cape.py."""
import sys,numpy as np,shape,geo,bones,skin,hair
from scipy.spatial import cKDTree
from figure import Figure
V,T,F=shape.count();s=Figure(V,T,F,tex=0 if 'notex' in sys.argv else 1024);B=s.B
# ---------- head: the skin under his hair is left out; the inside (sockets, throat) stays, it is dark there ----------
hid=(hair.inside(V)>.16)&(V[:,1]>7.0);hid[list(hair.earset())]=False;s.head('face',skin.face,hid)
def fangs(p,t):
    FP=[p];FT=[t];c=len(p)
    for s in(1,-1):
        for x,L_,w in((.128,.155,.030),(.062,.075,.026)):
            an=np.linspace(0,2*np.pi,12,endpoint=False);v=np.linspace(0,1,8);z0=1.392-.05*(x>.1);g=np.stack([np.stack([s*x+np.cos(an)*w*(1-k**1.7*.96)-s*.006*k,np.full(12,7.30-L_*k),z0+np.sin(an)*w*.8*(1-k**1.7*.96)+.012*np.sin(k*2)],1) for k in v]).reshape(-1,3);j=np.arange(96).reshape(8,12);a=j[:-1].ravel();b=np.roll(j,-1,1)[:-1].ravel();e=np.roll(j,-1,1)[1:].ravel();f=j[1:].ravel();FP.append(g);FT.append(np.concatenate([np.stack([a,b,e],1),np.stack([a,e,f],1)])+c);c+=96
    return np.concatenate(FP),np.concatenate(FT)
s.teeth(fangs);s.hand('hand',skin.hand)
# ---------- coat and cape ----------
z=np.load('coat.npz');q2,A=geo.subdiv(z['F'],len(z['P']));cp=A@z['P'];cw=np.asarray(A@bones.merge(z['A'],s.mp,s.n));cw=s.wide(cw);keep=cp[q2][:,:,1].max(1)>-3.4;t=geo.tris(q2[keep]);t,i=geo.compact(t);s.add('coat',cp[i],t,geo.normals(cp,geo.tris(q2))[i],None,geo.top4(cw[i]),tris=13000,err=.012,mat='coat')
z=np.load('cape.npz');q2,A=geo.subdiv(z['F'],len(z['P']));kp=A@z['P'];ku=A@z['uv'];d,j=cKDTree(cp).query(kp,k=6);w=np.exp(-d/.5)[...,None];kw=(cw[j]*w).sum(1)/w.sum(1);arm=sum(kw[:,B[n+m]] for n in('up','fore','hand') for m in'LR');f=np.exp(-np.maximum(d[:,0]-.12,0)/.9)*.9
cut=kw.copy()
for n in('up','fore','hand'):
    for m in'LR':cut[:,B[n+m]]*=f
cut[:,B['chest']]+=arm*(1-f);keep=kp[q2][:,:,1].max(1)>-3.2;t=geo.tris(q2[keep]);t,i=geo.compact(t);n_=geo.normals(kp,geo.tris(q2));edge=np.minimum(ku[:,0],1-ku[:,0]);s.add('cape',kp[i],t,n_[i],None,geo.top4(cut[i]),np.stack([np.zeros(len(i)),np.clip(edge[i]*18,0,1),ku[i,1]],1),tris=11000,err=.012,mat='cape');s.say('cloth')
# ---------- the rest of his clothes ----------
s.cloth=cKDTree(cp),cw
for mat in('cape','silk','gold','linen','lace','ruby','satin','brocade','velvet','nail'):
    z=np.load(f'dress_{mat}.npz');s.wear('x-'+mat,z['P'],z['F'],z['uv'],z['b'],fine=mat in('satin','brocade','silk','cape','linen'),follow=mat in('satin','brocade','gold'),uv=mat in('lace','brocade'),mat=mat,tris=14000 if mat=='gold' else 0,col=[0,1,0] if mat=='cape' else None)
s.say('clothes')
# ---------- hair ----------
sp,sq=hair.skull(V,F);s.hair(hair.cap(sp,sq,geo.normals(sp,geo.tris(sq))),hair.locks(sp,sq,None,1900),hair.brows(sp,sq,None));s.say('hair')
s.light(('locks','brows','x-lace'));s.done('parts')
