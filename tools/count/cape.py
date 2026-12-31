"""The cape: a big half circle of cloth, held at the neck and dropped over the coat."""
import sys,numpy as np,bpy,geo,shape,sitting
from cloth import *
import dress
from dress import OPEN,smooth
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.gravity=(0,0,-9.8*1.6);sc.render.fps=24
    V,T,F=shape.count();r,G,P,h=sitting.seat(V);z=np.load('coat.npz')
    c=obj('coatk',z['P'],z['F']);collider(c,.05)
    fb=[f for f,_ in F['body'] if all(V[i,1]>5.7 for i in f)];fb=geo.quads(fb);fb,ib=geo.compact(fb);collider(obj('bodyk',P[ib],fb),.05)
    t=obj('tablek',np.array([[x,sitting.BED,zz] for x in(-14,14) for zz in(-8.7,2)]),[[0,1,3,2]]);collider(t,.03)
    nu,nv=112,44;L=7.4;u=np.linspace(0,1,nu+1);v=np.linspace(0,1,nv+1);ph=OPEN+(2*np.pi-2*OPEN)*u;Q=[]
    a=dress.cape_ring(dress.Cloth(z['P'],z['F']),ph,.06);LL=2.5+4.9*smooth(.07,.36,np.minimum(u,1-u))
    for j in range(nv+1):
        # a little more cloth than needed gives folds
        w=v[j];d=np.stack([np.sin(ph),np.zeros_like(ph),np.cos(ph)*.9-.1],1);wave=.16*np.sin(ph*13)*min(1,w*4)
        p=a+d*(w*LL)[:,None];p=p+np.array([0,1,0])*(wave[:,None]+.10*min(1,w*9)+.9*w*(1-w*.3));Q.append(p)
    Q=np.concatenate(Q);f=[[j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i] for j in range(nv) for i in range(nu)];f=np.array(f)[:,::-1]
    pin=np.zeros(len(Q));pin[:nu+1]=1;pin[nu+1:2*(nu+1)]=.6;o=obj('cape',Q,f);group(o,'pin',pin)
    cloth(o,mass=.32,tension=26,comp=26,shear=9,bend=.35,q=9,cq=3,dist=.05,air=1.2,selfc=False)
    end=int(sys.argv[1]) if len(sys.argv)>1 else 60;X=simulate(o,1,end);np.savez('cape.npz',P=X,F=f,uv=np.stack([np.tile(u,nv+1),np.repeat(v,nu+1)],1));print('cape',X.min(0),X.max(0),np.isnan(X).sum())
if __name__=='__main__':main()
