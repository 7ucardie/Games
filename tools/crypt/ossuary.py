"""python ossuary.py outdir : a wall of bones as in an old charnel house, 2.4 by 2.4 metres, that repeats without a seam: rows of skulls between the heads of thigh bones.
bones.webp = colour, bones-n.webp = slope to the right, slope up, roughness; bones.npy = height in metres, for the shape of the wall itself."""
import sys,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__));sys.path+=[HERE,HERE+'/../cellar']
import embreex.rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
from clay import *
from pieces import skull_,knobs
from stone import Tile,srgb,save
mix=lambda a,b,k:a+(b-a)*np.asarray(k)[...,None]
W=2.4;PX=W/2048;R=np.random.default_rng(12)
def head():s=Clay(1,1,.024);skull_(s,(0,.10,.0),1.,False);return s.rough(.004,.2,5).mesh()
def knob():
    """the head of a thigh bone, seen from the end"""
    s=Clay(1,1,.030);s.on('bone').rod([(0,0,-.5),(0,.0,.1)],[.20,.26],0);s.egg((-.20,-.03,.10),(.235,.25,.27),.06);s.egg((.20,.02,.10),(.215,.235,.27),.06);s.egg((0,-.30,.16),(.06,.13,.20),.05,cut=True);return s.rough(.004,.2,6).mesh()
V_=[];N_=[];F_=[];I_=[];o=0
def put(m,x,y,z,k,t,lean,who):
    """also once more on the other side, so that it repeats"""
    global o
    v,n,f=m;M=rot(t,lean[0],lean[1])
    for dx in(-W,0,W):
        for dy in(-W,0,W):
            if not(-.2<x+dx<W+.2 and -.2<y+dy<W+.2):continue
            V_.append(v@M.T*k+[x+dx,y+dy,z]);N_.append(n@M.T);F_.append(f+o);I_.append(np.full(len(f),who));o+=len(v)
H_,K_=head(),knob();who=0;tone=[]
for b in range(4):
    y0=b*.6;n=12
    for i in range(n):
        if R.random()<.04:continue
        put(H_,(i+.5+R.uniform(-.08,.08))*W/n,y0+.098+R.uniform(-.010,.010),-.055+R.uniform(-.018,.012),.238*R.uniform(.93,1.06),R.uniform(-.10,.10),(R.uniform(-.10,.16),R.uniform(-.28,.28)),who);tone.append(0);who+=1
    for j in range(5):
        m=24
        for i in range(m):
            if R.random()<.03:continue
            put(K_,(i+.5*(j%2)+R.uniform(-.10,.10))*W/m,y0+.243+j*.0775+R.uniform(-.007,.007),-.062+R.uniform(-.030,.022),.134*R.uniform(.86,1.08),R.choice([0,np.pi])+R.uniform(-.5,.5),(R.uniform(-.2,.2),R.uniform(-.2,.2)),who);tone.append(1);who+=1
V_=np.concatenate(V_);N_=np.concatenate(N_);F_=np.concatenate(F_);I_=np.concatenate(I_);tone=np.array(tone);print(who,'bones',len(F_),'triangles',flush=True)
sc=rs.EmbreeScene();KEEP=TriangleMesh(sc,V_[F_].astype(np.float32));n=round(W/PX);a=(np.arange(n)+.5)*PX;X,Y=np.meshgrid(a,a[::-1]);O=np.stack([X,Y,np.full_like(X,1)],-1).reshape(-1,3).astype(np.float32);r=sc.run(O,np.tile(np.float32([0,0,-1]),(len(O),1)),output=1);g=r['primID'];hit=(g>=0)&(r['tfar']<1.16);T=F_[np.maximum(g,0)];u,v=r['u'][:,None],r['v'][:,None];N=N_[T[:,0]]*(1-u-v)+N_[T[:,1]]*u+N_[T[:,2]]*v;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6);Z=np.where(hit,1-r['tfar'],-.16);N[~hit]=[0,0,1];ids=np.where(hit,I_[np.maximum(g,0)],-1).reshape(n,n);Z=Z.reshape(n,n);N=N.reshape(n,n,3);hit=hit.reshape(n,n)
P=np.c_[O[:,:2],Z.ravel()]+N.reshape(-1,3)*.0015;k=2;ii=np.arange(n*n).reshape(n,n)[::k,::k].ravel();q=np.random.default_rng(1);A=np.zeros(len(ii));m=64;i=np.arange(m)+.5;rr=np.sqrt(i/m);t=i*2.399963;nn=N.reshape(-1,3)[ii];up=np.where(np.abs(nn[:,1:2])<.9,[[0,1,0]],[[1,0,0]]);tx=np.cross(up,nn);tx/=np.linalg.norm(tx,axis=1,keepdims=True);ty=np.cross(nn,tx);ro=q.uniform(0,6.283,len(ii));co,si=np.cos(ro)[:,None],np.sin(ro)[:,None]
for d in np.c_[rr*np.cos(t),rr*np.sin(t),np.sqrt(1-i/m)]:w=tx*(d[0]*co-d[1]*si)+ty*(d[0]*si+d[1]*co)+nn*d[2];h=sc.run(P[ii].astype(np.float32),w.astype(np.float32),output=1);A+=np.clip(np.where(h['primID']<0,9,h['tfar'])/.16,0,1)**.5
ao=nd.zoom(nd.gaussian_filter((A/m).reshape(n//k,n//k),.7,mode='wrap'),k,order=1)
T=Tile(W,W,PX,77);n1,n2,n3=T.noise(.5,2.4),T.noise(.06,2.),T.noise(.012,1.2);pore=sm(1.2,2.3,T.noise(.007,.9));deep=1-ao;cv=np.clip((Z-nd.gaussian_filter(Z,7,mode='wrap'))/.0028,-1.5,1.5);u=R.random(who+1);hue=R.random(who+1)
C=mix(np.array([.47,.375,.235]),np.array([.40,.275,.145]),hue[ids])*(.62+.62*u[ids])[...,None]*np.exp(.16*n1+.09*n2+.07*n3)[...,None];C=mix(C,np.array([.55,.49,.38]),.35*sm(.2,1.3,cv));C=mix(C,np.array([.16,.085,.036]),.85*sm(.22,.80,deep));C=mix(C,np.array([.10,.115,.045]),.40*sm(.8,1.9,n1+.4*n2));C=C*(1-.4*pore)[...,None];C[~hit]=[.020,.014,.010];C=C*(.10+.90*np.clip(ao*1.25,0,1)**1.7)[...,None]
e=.0009*n2+.0004*n3-.0022*pore;h=nd.gaussian_filter(Z,1.1,mode='wrap')+e*hit
out=sys.argv[1]
# the slopes come from the bones themselves: far too steep for a picture, so they level off
sx,sy=T.slopes(h);l=np.hypot(sx,sy);f=np.where(l>1e-6,np.minimum(l,1.1+.28*np.log1p(np.maximum(l-1.1,0)))/np.maximum(l,1e-6),1);sx,sy=sx*f,sy*f;l=1/np.sqrt(1+sx*sx+sy*sy);S=(1024,1024);im=lambda a:Image.fromarray(np.uint8(np.clip(a,0,1)*255+.5)).resize(S,Image.LANCZOS);im(srgb(C)).save(out+'/bones.webp',quality=78,method=6);im(np.stack([-sx*l*.5+.5,-sy*l*.5+.5,np.clip(.66+.10*n2*.3-.38*sm(.35,.95,deep),0,1)],-1)).save(out+'/bones-n.webp',quality=80,method=6);np.save(out+'/bones.npy',np.asarray(Image.fromarray(nd.gaussian_filter(Z,10,mode='wrap').astype(np.float32)).resize((192,192),Image.BOX)));print([os.path.getsize(f'{out}/{k}')//1024 for k in('bones.webp','bones-n.webp')],'kB')
