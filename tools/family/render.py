"""One portrait as light, not yet a painting: python render.py <name> -> <name>.npz. With the word look: a quick small picture, <name>.png.
With patch u0,v0,u1,v1 (parts of the picture, from the bottom left): only those parts of an existing <name>.npz again."""
import sys,importlib;from family import np
from PIL import Image
def show(a,f):x=np.clip(a[...,:3],0,None);x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14)+(1-a[...,3:])*.02;Image.fromarray(np.uint8(np.clip(x,0,1)**(1/2.2)*255)).save(f)
n,*how=sys.argv[1:];p=importlib.import_module(n).paint('look' in how)
if 'look' in how:show(p.S.shoot(),n+'.png')
elif 'patch' in how:
    z=dict(np.load(n+'.npz'));h,w=z['open'].shape[:2]
    for a in how[how.index('patch')+1:]:u0,v0,u1,v1=map(float,a.split(','));q=slice(int((1-v1)*h)+2,int((1-v0)*h)-2),slice(int(u0*w)+2,int(u1*w)-2);z['open'][q]=p.S.shoot((u0,v0,u1,v1))[q]
    np.savez_compressed(n+'.npz',**z)
else:p.finish(n)
