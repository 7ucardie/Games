"""python shoot.py name [frame …] : films one of the four who scare you in The Crypt, a picture at a time, with the camera in motion. -> OUT/name_0.npy …
python shoot.py pack : puts the pictures of each of them in one file for the game (the-crypt/scare/<name>.webp), eight to a sheet."""
import sys,os,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../family']
import numpy as np
OUT=os.environ.get('OUT','/tmp/scare');W,H,SPP=480,800,int(os.environ.get('SPP','36'));os.makedirs(OUT,exist_ok=True)
lerp=lambda a,b,t:np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
def film(S,a0,a1,to0,to1,fov,c=0,blur=.55):
    """the camera goes from a0 to a1 while the picture is taken; fov = how much of the world it sees, as height divided by distance"""
    import bpy;from studio import B
    c=np.asarray(c,float);o=S.camera(a0+c,to0+c,fov,1.);sc=S.sc;sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=blur;sc.render.motion_blur_position='CENTER';S.cam.data.clip_start=.02;o.rotation_mode='QUATERNION'
    from mathutils import Vector
    for f,a,t in((0,a0,to0),(2,a1,to1)):o.location=B(np.asarray(a)+c);o.rotation_quaternion=(Vector(B(np.asarray(t)+c))-o.location).to_track_quat('-Z','Y');o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
    sc.frame_set(1)
def lamps(S,c,fw=(0,0,1),rt=(1,0,0),up=(0,1,0),k=1.,low=1.):
    """a candle on the floor in front of somebody, and the cold of the vault from behind"""
    fw,rt,up=map(lambda v:np.asarray(v,float),(fw,rt,up));w=lambda x,y,z:np.asarray(c,float)+rt*x+up*y+fw*z;S.area(w(-4.2,-4.6,5.6),c,360*k*low,1.8,(1,.80,.56));S.area(w(4.5,4.2,-4.),c,300*k,2.5,(.55,.74,1));S.area(w(-4.2,3.2,-4.),c,190*k,2.,(.60,.78,1));S.area(w(2.5,1.5,8),c,26*k,4,(.70,.82,1));S.sky((.3,.35,.45),.03)
def path(pts,i,n):
    """where the camera is just before and just after picture i"""
    p=np.array(pts,float);t=np.arange(len(p));g=lambda q:np.array([np.interp(q,t,p[:,k]) for k in range(p.shape[1])]);d=.5;a=g(max(0,i-d));b=g(min(len(p)-1,i+d));m=g(i);return m-(b-a)*.5,m+(b-a)*.5
def wolf(S,R,i):
    import wolf as w;op=[.06,.14,.30,.48,.64,.76,.82,.80][i];cam=[[1.9,.9,12.5],[1.6,.7,9.6],[1.25,.45,7.4],[.95,.15,5.9],[.65,-.15,4.8],[.4,-.40,4.0],[.2,-.58,3.4],[.1,-.68,3.0]];to=[[0,-.2,.3]]*3+[[0,-.30,.6],[0,-.38,.8],[0,-.44,1.],[0,-.48,1.],[0,-.5,1.]];a0,a1=path(cam,i,8);b0,b1=path(to,i,8);w.build(S,R,op,min(1,.45+.15*i),.55,ears=.15+.12*i,cam=(a0+a1)/2);film(S,a0,a1,b0,b1,[.46,.50,.56,.64,.74,.86,.98,1.06][i]);lamps(S,np.array([0,-.3,.6]))
def dead(S,R,i):
    import dead as d;P=[dict(open=0,tip=.06,tilt=.36,turn=.10,part=.115,wide=.9,locks=190),dict(open=.06,tip=-.02,tilt=-.12,turn=-.04,part=.10,wide=1.1,locks=190),dict(open=.35,tip=-.06,tilt=-.05,part=.20,wide=1.2,fling=[0,.1,-.2]),dict(open=.70,tip=-.10,tilt=.04,part=.15,wide=1.3,fling=[0,.2,-.4]),dict(open=1.0,tip=-.13,tilt=.08,part=.11,wide=1.3,fling=[0,.25,-.55]),dict(open=1.2,tip=-.15,tilt=.10,part=.09,wide=1.3,fling=[0,.3,-.7]),dict(open=1.3,tip=-.16,tilt=.08,part=.08,wide=1.3,fling=[0,.3,-.7]),dict(open=1.34,tip=-.16,tilt=.04,part=.08,wide=1.3,fling=[0,.3,-.6])][i]
    cam=[[0,-.6,12.],[0,-.6,11.6],[.15,-.7,9.2],[.3,-.85,7.2],[.35,-.95,5.7],[.3,-1.,4.6],[.2,-1.,3.8],[.1,-1.,3.3]];to=[[0,-.9,0],[0,-.9,0],[0,-.75,0],[0,-.65,0],[0,-.60,0],[0,-.60,.1],[0,-.62,.2],[0,-.64,.2]];a0,a1=path(cam,i,8);b0,b1=path(to,i,8);P['look']=[0,15.,20];s=d.build(S,R,P,.85,1280);c=s.E.mean(0);film(S,a0,a1,b0,b1,[.42,.42,.46,.50,.56,.64,.74,.82][i],c,.2 if i<2 else .55);lamps(S,c,k=.9 if i>1 else .8)
def count(S,R,i):
    import count as k;P=[dict(open=0,rage=0,shut=1),dict(open=0,rage=.35),dict(open=.25,rage=.7),dict(open=.55,rage=1.),dict(open=.85,rage=1.),dict(open=1.05,rage=1.),dict(open=1.15,rage=1.),dict(open=1.15,rage=1.)][i];cam=[[0,.1,11.5],[0,.1,11.],[.2,-.1,8.8],[.3,-.3,7.],[.35,-.5,5.6],[.3,-.65,4.5],[.2,-.7,3.7],[.1,-.7,3.2]];to=[[0,-.45,0]]*3+[[0,-.45,0],[0,-.45,0],[0,-.45,.1],[0,-.45,.2],[0,-.45,.2]];a0,a1=path(cam,i,8);b0,b1=path(to,i,8);P['near']=float((a0+a1)[2]/2);f=k.build(S,R,P,1.);M=np.stack([f['right'],f['up'],f['fw']]);film(S,a0@M,a1@M,b0@M,b1@M,[.40,.40,.44,.48,.54,.62,.72,.80][i],f['c'],.2 if i<2 else .55);lamps(S,f['c'],f['fw'],f['right'],f['up'],.95)
def hand(S,R,i):
    import hand as h;A,B_,C=h.POSE['reach'],h.POSE['slap'],h.POSE['drag'];mixp=lambda a,b,t:{k:(np.asarray(a.get(k,b.get(k)),float)*(1-t)+np.asarray(b.get(k,a.get(k)),float)*t) for k in('bend','splay','thumb')}|dict(fd=lerp(a.get('fd',(0,1,0)),b.get('fd',(0,1,0)),t),pn=lerp(a.get('pn',(0,0,1)),b.get('pn',(0,0,1)),t),glass=a.get('glass',0)*(1-t)+b.get('glass',0)*t)
    P=[A,mixp(A,B_,.45),B_,mixp(B_,C,.15),mixp(B_,C,.4),mixp(B_,C,.65),mixp(B_,C,.85),C][i];d=[17.,12.5,9.2,9.,9.,9.,9.,9.];y=[3.4,1.9,.55,.55,.55,.55,.55,.55];h.build(S,R,P,1.);a0,a1=path([[0,q,e] for q,e in zip(y,d)],i,8) if i<2 else (np.array([0,.55,d[i]]),)*2;k=np.array([0,0,1.]);film(S,a0,a1,a0*[1,1,0],a1*[1,1,0],.44,0,.7 if i<2 else .1);lamps(S,np.array([0,.55,0]),k=.95)
def tone(x):c=np.clip(x[...,:3],0,None);a=x[...,3:].clip(0,1);c=c/np.maximum(a,1e-3);c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);return np.concatenate([np.clip(c,0,1)**(1/2.2),a],-1)
def pack():
    from PIL import Image,ImageFilter
    for n in('hand','wolf','dead','count'):
        if not all(os.path.exists(f'{OUT}/{n}_{i}.npy') for i in range(8)):print(n,'is not complete');continue
        A=np.zeros((2*H,4*W,4),np.uint8)
        for i in range(8):
            x=tone(np.load(f'{OUT}/{n}_{i}.npy').astype(float));a=x[...,3:];im=Image.fromarray(np.uint8(x[...,:3]*255));
            if n=='wolf':
                # his mane stays in the dark
                y=np.linspace(0,1,H)[:,None,None];x[...,:3]*=1-.72*np.clip((y-.50)/.34,0,1)**1.2;im=Image.fromarray(np.uint8(x[...,:3]*255))
            if n=='dead':y=np.linspace(0,1,H)[:,None,None];x[...,:3]*=1-.80*np.clip((y-.66)/.30,0,1)**1.1;im=Image.fromarray(np.uint8(x[...,:3]*255))
            # behind the edge the colour goes on, so that no dark line is left around it
            f=np.asarray(im.filter(ImageFilter.GaussianBlur(5))).astype(float);w=np.asarray(Image.fromarray(np.uint8(a[...,0]*255)).filter(ImageFilter.GaussianBlur(5))).astype(float)/255;rgb=np.where(a>.04,x[...,:3]*255,np.where(w[...,None]>.02,f/np.maximum(w[...,None],.02)*.9,0)).clip(0,255);A[(i//4)*H:(i//4+1)*H,(i%4)*W:(i%4+1)*W]=np.concatenate([rgb,a*255],-1)
        to=os.environ.get('TO',HERE+'/../../the-crypt/scare');os.makedirs(to,exist_ok=True);Image.fromarray(A).save(f'{to}/{n}.webp',quality=74,alpha_quality=70,method=6);print(n,os.path.getsize(f'{to}/{n}.webp')//1024,'kB')
if __name__=='__main__':
    n=sys.argv[1]
    if n=='pack':pack();sys.exit()
    from studio import Studio;l=list(map(int,sys.argv[2:])) or list(range(8));t=time.time()
    for i in l:
        S=Studio(W,H,SPP);S.sc.cycles.adaptive_threshold=.03;globals()[n](S,np.random.default_rng(7),i);x=S.shoot();np.save(f'{OUT}/{n}_{i}.npy',x.astype(np.float16));from PIL import Image;q=tone(x.astype(float));Image.fromarray(np.uint8((q[...,:3]*q[...,3:]+.07*(1-q[...,3:]))*255)).save(f'{OUT}/{n}_{i}.png');print(n,i,f'{time.time()-t:.0f} s',flush=True)
