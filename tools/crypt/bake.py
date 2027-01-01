"""python bake.py outdir [name …] : every thing in clay becomes a light model with its portrait, taken straight from the front: colour, slope, and how deep, rough and metal it is.
All portraits lie in one picture of 8 by 10 squares. Names: only make those again (the others come from outdir/cache)."""
import sys,os,json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
import embreex.rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
HERE=os.path.dirname(os.path.abspath(__file__));sys.path+=[HERE,HERE+'/../cellar']
import pieces
from clay import sm
from stone import Tile,srgb
PX=192;K=PX*2;TEX=HERE+'/../../the-cellar-below/tex/'
#: where every portrait lies in the picture, in squares from the lower left corner
PLACE=dict(cross=(0,0),leg=(3,0),spine=(5,0),skull=(7,0),bone0=(7,1),bone1=(7,2),stone=(0,3),trough=(3,3),arm=(6,3),ribs=(0,5),count=(2,5),bone=(6,5),coffin=(2,6),bone2=(5,6),wood0=(6,6),wood1=(7,6),wood2=(0,7),stone0=(1,7),stone1=(2,7),stone2=(3,7),open=(4,7),wild=(0,8),head=(3,8),sill=(0,9))
TINT=dict(skull=(.074,.056,.090),bone=(.104,.076,.046),arm=(.050,.072,.098),ribs=(.128,.046,.034),leg=(.050,.080,.040),spine=(.118,.085,.030),bone0=(.080,.068,.058),bone1=(.074,.068,.068),bone2=(.088,.072,.054))
TRIS=dict(head=1300,skull=1500,bone=1100,arm=2300,ribs=4200,leg=2600,spine=3000,coffin=1500,wild=3000,open=1300,count=2400,stone=1900,trough=2300,cross=2500)
lin=lambda c:np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
_T={}
def tex(name,u,v):
    """a surface of the cellar at u, v (in pictures): colour, slope to the right, slope up, roughness"""
    if name not in _T:_T[name]=[np.asarray(Image.open(TEX+name+e).convert('RGB'),np.float32)/255 for e in('.webp','-n.webp')]
    a,b=_T[name];g=lambda t,w:np.stack([nd.map_coordinates(t[...,i],[((1-v)%1)*t.shape[0]-.5,(u%1)*t.shape[1]-.5],order=1,mode='grid-wrap') for i in range(w)],-1)
    C=lin(g(a,3));n=g(b,3);x,y=n[...,0]*2-1,n[...,1]*2-1;z=np.sqrt(np.maximum(.08,1-x*x-y*y));return C,-x/z,-y/z,n[...,2]
def mix(a,b,k):return a+(b-a)*np.asarray(k)[...,None]
def cracks(w,h,n,seed,step=.05,long=(7,16),wide=(1,2.2)):
    """fine cracks that wander: 0 none, 1 in the middle of one"""
    q=np.random.default_rng(seed);im=Image.new('L',(w*K,h*K));d=ImageDraw.Draw(im)
    def go(x,y,a,m,t):
        for i in range(m):
            b=a+q.normal()*.55;l=step*q.uniform(.5,1.4);u,v=x+np.cos(b)*l,y+np.sin(b)*l;d.line([(x*K,y*K),(u*K,v*K)],fill=int(255*min(1,.45+t*.3)),width=max(1,int(t*(1-i/m)+.6)));x,y=u,v
            if q.random()<.16 and m-i>3:go(x,y,b+q.choice([-1,1])*q.uniform(.5,1.1),(m-i)//2,t*.7)
    for _ in range(n):go(q.uniform(0,w),q.uniform(0,h),q.uniform(0,6.28),int(q.integers(*long)),q.uniform(*wide))
    return nd.gaussian_filter(np.asarray(im,np.float32)[::-1]/255,.8)
def look(name,s,v,n,f):
    """straight from the front: what it is made of, how high, how it leans, how closed in"""
    w,h=s.w,s.h;sc=rs.EmbreeScene();KEEP=TriangleMesh(sc,v[f].astype(np.float32));x=-.5+(np.arange(w*K)+.5)/K;y=-.5+(np.arange(h*K)+.5)/K;X,Y=np.meshgrid(x,y);O=np.stack([X,Y,np.full_like(X,2)],-1).reshape(-1,3).astype(np.float32);r=sc.run(O,np.tile(np.float32([0,0,-1]),(len(O),1)),output=1);g=r['primID'];hit=g>=0;T=f[np.maximum(g,0)];a,b=r['u'][:,None],r['v'][:,None];N=n[T[:,0]]*(1-a-b)+n[T[:,1]]*a+n[T[:,2]]*b;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6);P=O.copy();P[:,2]=2-r['tfar'];P[~hit,2]=-.47;N[~hit]=[0,0,1];mats=list(s.f);M=np.full(len(O),-1);q=((P[hit]-s.lo)/s.px).T;M[hit]=np.stack([nd.map_coordinates(s.f[m],q,order=1,mode='nearest') for m in mats]).argmin(0);S=(h*K,w*K)
    # how much of the sky a point sees; the things next to it take some away low down
    k=2;ii=np.arange(len(O)).reshape(S)[::k,::k].ravel();PP=P[ii]+N[ii]*.006;q=np.random.default_rng(1);A=np.zeros(len(ii));R=72;i=np.arange(R)+.5;rr=np.sqrt(i/R);t=i*2.399963;D=np.c_[rr*np.cos(t),rr*np.sin(t),np.sqrt(1-i/R)];up=np.where(np.abs(N[ii][:,1:2])<.9,[[0,1,0]],[[1,0,0]]);tx=np.cross(up,N[ii]);tx/=np.linalg.norm(tx,axis=1,keepdims=True);ty=np.cross(N[ii],tx);ro=q.uniform(0,6.283,len(ii))
    for d in D:c,z=np.cos(ro),np.sin(ro);dx,dy=d[0]*c-d[1]*z,d[0]*z+d[1]*c;w_=tx*dx[:,None]+ty*dy[:,None]+N[ii]*d[2];o=sc.run(PP.astype(np.float32),w_.astype(np.float32),output=1);far=np.where(o['primID']<0,9,o['tfar']);A+=np.clip(far/.55,0,1)**.5
    A=(A/R).reshape(h*K//k,w*K//k);A=nd.zoom(nd.gaussian_filter(A,.7),k,order=1);return dict(X=X,Y=Y,Z=P[:,2].reshape(S),N=N.reshape(S+(3,)),M=M.reshape(S),hit=hit.reshape(S),ao=A,mats=mats)
def paint(name,s,L):
    w,h=s.w,s.h;X,Y,Z,N,M,ao=[L[k] for k in('X','Y','Z','N','M','ao')];S=X.shape;T=Tile(w,h,1/K,sum(map(ord,name)));no=lambda *a,**k:T.noise(*a,**k)[::-1];C=np.zeros(S+(3,));H=np.zeros(S);SX=np.zeros(S);SY=np.zeros(S);Ro=np.full(S,.9);Me=np.zeros(S);sx,sy=np.gradient(nd.gaussian_filter(Z,2),1/K)[::-1];cv=np.clip((Z-nd.gaussian_filter(Z,.030*K))/.016,-1.5,1.5);deep=1-ao;n1,n2,n3=no(.5,2.4),no(.12,2.),no(.03,1.3);q=np.random.default_rng(len(name)+5);gr=getattr(s,'grain',{})
    for i,mat in enumerate(L['mats']):
        m=nd.binary_dilation(M==i,iterations=2) if (M==i).any() else None
        if m is None:continue
        k=mat.split('#')[0];c=np.zeros(S+(3,));e=np.zeros(S);a=b=0.;r=np.full(S,.8);t=0.
        if k in('bone','gristle'):
            pore=sm(1.3,2.3,no(.016,.8))*sm(-.3,1.2,n1+.4*n2);cr=cracks(w,h,6*w*h,len(name)*7+i);c=np.array([.655,.545,.365])*np.exp(.10*n1+.07*n2+.05*n3)[...,None];c=mix(c,np.array([.70,.66,.56]),.55*sm(.1,1.3,cv+.4*n2));c=mix(c,np.array([.36,.215,.095]),.80*sm(.16,.72,deep*1.15+.10*n2));c=mix(c,np.array([.43,.285,.14]),.55*sm(.5,1.7,n1*.8+n2*.5));c=mix(c,np.array([.17,.10,.05]),.9*sm(.62,.95,deep+.05*n2));c=mix(c,np.array([.20,.125,.065]),.72*cr);c=c*(1-.42*pore)[...,None];e=.0016*n2+.0006*n3-.0042*pore-.0060*cr+.0010*no(.05,1.2,(.3,1));r=.56+.10*n2*.5+.20*sm(.3,.8,deep)+.18*pore
            if k=='gristle':c=c*np.array([.66,.60,.52]);r=r*.85
        elif k=='slab':
            # mortar with coarse sand and pebbles in it, black with age
            z=q.random(2);c,a,b,r=tex('trim',X/2.1+z[0],Y/2.1+z[1]);lo=(c@[.3,.6,.1]);lo=lo/lo.mean();base=np.array(TINT.get(name,(.08,.07,.063)));peb=sm(.9,1.25,no(.075,1.25,small=.02));pit=sm(1.35,2.0,no(.05,1.25));cr=cracks(w,h,3*w*h,len(name)*5+i,.07);c=base*(lo**1.25)[...,None]*np.exp(.22*n1+.14*n2)[...,None];g_=c.mean(-1)[...,None];c=mix(c,(.35*c+.65*g_)*1.7+.018,.8*peb);c=mix(c,base*1.25+.055,.8*sm(.45,1.3,cv));c=mix(c,base*.20,.9*sm(.28,.80,deep));c=mix(c,base*.18,.85*cr);c=c*(1-.6*pit)[...,None];e=.0075*peb+.0025*n2-.012*pit-.010*cr;a,b=a*1.1,b*1.1;r=np.clip(r*1.02,.5,1)
        elif k=='wood':
            g=gr.get(mat,0.);u=X*np.cos(g)+Y*np.sin(g);v=-X*np.sin(g)+Y*np.cos(g);off=q.random(2);edge=np.zeros(S)
            if not gr and w>1:
                # boards along the length, each from another tree
                lines=[-.165,.155];b_=np.digitize(Y+.006*np.sin(X*2.1),lines);up=Z>-.30;j=np.array([0,.37,.71])[b_];v=v+j*2.4;u=u+j*4.8;edge=np.minimum.reduce([np.abs(Y+.006*np.sin(X*2.1)-l) for l in lines]);edge=np.exp(-(edge/.0065)**2)*up*(N[...,2]>.5)
            c,a,b,r=tex('oak',u/4.8+off[0],v/2.4+off[1]);a,b=a*np.cos(g)-b*np.sin(g),a*np.sin(g)+b*np.cos(g);c=c*np.array([1.22,1.02,.86])*(1+.16*n1+.10*n2)[...,None]*(1+.5*np.clip(cv,-.6,1.4)*sm(.0,.4,ao))[...,None]
            if gr:c=c*q.uniform(.72,1.25)*(np.array([1,1,1]) if q.random()<.6 else np.array([.86,.92,1.0]))
            c=mix(c,np.array([.030,.018,.011]),.85*sm(.22,.80,deep));c=mix(c,np.array([.006,.004,.003]),.92*edge);e=-.020*edge;r=np.clip(r*.92,.35,1)
            c=mix(c,np.array([.31,.19,.095]),.45*sm(.5,1.3,cv)*(N[...,2]>.3))
        elif k=='iron':
            c,a,b,r=tex('iron',X/1.28+q.random(),Y/1.28+q.random());c=c*np.array([1.15,1.10,1.06]);rust=sm(.1,1.3,n2*.6+n1*.5+deep*1.6-.35);c=mix(c,np.array([.20,.075,.025])*np.exp(.3*n3)[...,None],.72*rust);c=mix(c,np.array([.26,.25,.24]),.40*sm(.5,1.3,cv));t=.72*(1-.75*rust);r=.46+.30*rust+.06*n3
        elif k=='brass':
            tar=sm(-.2,1.2,n2*.6+deep*2.0-.3);c=mix(np.array([.78,.53,.20]),np.array([.13,.095,.040]),.85*tar)*np.exp(.07*n3)[...,None];c=mix(c,np.array([.95,.70,.33]),.6*sm(.4,1.2,cv));t=1-.55*tar;r=.36+.34*tar+.05*n3;e=.0008*n3
        elif k=='gold':
            tar=sm(.05,1.2,n2*.45+deep*2.0-.2);c=mix(np.array([1.0,.69,.26]),np.array([.30,.16,.045]),.85*tar)*np.exp(.05*n3)[...,None];c=mix(c,np.array([1.0,.80,.42]),.5*sm(.4,1.2,cv));t=1-.25*tar;r=.27+.30*tar+.04*n3;e=.0007*n3
        elif k=='lacquer':
            du=sm(.2,1.8,n1*.6+n2*.5);wear=sm(.7,1.4,cv+.35*n2);c=np.array([.0135,.0095,.0120])*np.ones(S+(1,));c=mix(c,np.array([.055,.045,.038]),.35*du);c=mix(c,np.array([.16,.075,.035]),.7*wear);r=.20+.22*du+.35*wear;e=.0009*no(.2,1.5,(4,.4))+.0004*n3
        elif k=='velvet':
            if name=='open':deep=np.clip(deep*1.5+.12,0,1)
            c=np.array([.285,.0125,.021])*np.exp(.14*n1+.10*n2+.10*n3)[...,None]*(1+1.5*sm(.15,.75,np.hypot(sx,sy)))[...,None];c=c*(.35+.65*sm(.85,.30,deep))[...,None];r=.93+0*n1;e=.0012*n3
            if name=='open':
                cl=np.zeros(S);z=np.random.default_rng(8)
                for cx,cy,an in((1.05,.05,.3),(1.62,-.06,-.25),(.62,-.10,.15)):
                    for j in range(4):u=(X-cx)*np.cos(an)+(Y-cy)*np.sin(an);v=-(X-cx)*np.sin(an)+(Y-cy)*np.cos(an)-(j-1.5)*.052+.03*u*u;cl=np.maximum(cl,np.exp(-(v/.0085)**2)*sm(.25,.16,np.abs(u+.02*j)))
                c=mix(c,np.array([.20,.145,.085]),.85*cl);e=e-.012*cl
        elif k in('stone','marble'):
            o=q.random(2);c,a,b,r=tex('trim',X/2.56+o[0],Y/2.56+o[1]);lo=c@[.3,.6,.1];cr=cracks(w,h,w*h,len(name)*3+i,.09,(5,11));pit=sm(1.2,2.2,no(.040,1.3))
            if k=='stone':c=c*np.array([1.20,1.19,1.17]);hue=np.array([.94,1.,1.06])
            else:c=mix(np.array([.53,.50,.44])*(lo/lo.mean())[...,None]**.55,np.array([.34,.33,.33]),.40*np.exp(-(no(.5,2.6)/.10)**2)*sm(-.4,.9,n1));r=r*.80;hue=np.ones(3)
            c=c*hue*np.exp(.14*n1+.08*n2)[...,None];c=c*(1+.34*np.clip(cv,-1,1.4))[...,None];c=mix(c,np.array([.045,.040,.034]),.80*sm(.26,.82,deep));moss=sm(.55,1.5,n1*.7+n2*.55+deep*1.9-.35);c=mix(c,np.array([.085,.108,.036])*np.exp(.3*n3)[...,None],.62*moss*(1 if k=='stone' else .55));lich=sm(1.25,1.6,no(.09,1.7)+.25*n3)*sm(-.2,.8,n1);c=mix(c,np.array([.42,.43,.33]),.45*lich);c=mix(c,np.array([.03,.026,.022]),.8*cr);c=c*(1-.45*pit)[...,None];e=.0030*n2+.0012*n3-.0070*pit-.010*cr;r=np.clip(r*1.02+.06*moss,.4,1)
            if name=='stone':
                l=pieces.letters('R · I · P',X,Y,1,.185,.215);l=np.maximum(l,pieces.letters('HERE LIES WHAT IS LEFT',X,Y,1,-.245,.142,gap=.03));l=np.clip(nd.gaussian_filter(l,1.2),0,1)*(N[...,2]>.6);e=e-.030*nd.gaussian_filter(l,3.);c=mix(c,np.array([.030,.026,.022]),.78*l)
        m=m&True;C[m]=c[m];H[m]=e[m] if np.ndim(e) else e
        for D_,d_ in((SX,a),(SY,b),(Ro,r),(Me,t)):D_[m]=d_[m] if np.ndim(d_) else d_
    # slopes: of the clay itself, of the fine detail, and of the borrowed surface
    nz=np.maximum(N[...,2],.12);hx,hy=np.gradient(nd.gaussian_filter(H,.8),1/K)[::-1];fade=sm(.15,.55,N[...,2]);gx=-N[...,0]/nz-(hx+SX)*fade;gy=-N[...,1]/nz-(hy+SY)*fade;l=np.sqrt(gx*gx+gy*gy+1);NN=np.stack([gx/l,gy/l,1/l],-1)
    if name=='brass':pass
    C=C*(.34+.66*np.clip(ao*1.15,0,1))[...,None]
    return C,NN,np.clip(ao,0,1),np.clip(Ro,.05,1),np.clip(Me,0,1)
def fill(hit,*maps):
    """outside the thing the nearest colour goes on, so that no edge shows"""
    i=nd.distance_transform_edt(~hit,return_distances=False,return_indices=True);return [m[i[0],i[1]] for m in maps]
def light(name,s,v,n,f):
    """the model for the game: the back goes, pack.mjs takes care of the rest"""
    keep=(n[f][...,2].max(1)>-.30)|(name in('wild','head'));f=f[keep]
    if name=='wild':f=f[v[f][...,2].mean(1)>.19]
    u,i=np.unique(f,return_inverse=True);v,n,f=v[u],n[u],i.reshape(-1,3);X,Y=PLACE[name];uv=np.c_[(np.clip(v[:,0]+.5,.004,s.w-.004)+X)/8,(np.clip(v[:,1]+.5,.004,s.h-.004)+Y)/10];return v,n,uv,f
def sill():
    """the slab you stack on: REST IN PIECES, cut in stone"""
    w,h=8,1;y,x=np.meshgrid(-.5+(np.arange(h*K)+.5)/K,-.5+(np.arange(w*K)+.5)/K,indexing='ij');T=Tile(w,h,1/K,77);no=lambda *a,**k:T.noise(*a,**k)[::-1];n1,n2,n3=no(.5,2.4),no(.12,2.),no(.03,1.3);C,a,b,r=tex('trim',x/2.56+.3,y/2.56+.2);l=np.clip(nd.gaussian_filter(pieces.letters('REST IN PIECES',x,y,3.5,0,.50,gap=.16),1.4),0,1);line=np.exp(-((np.abs(y)-.40)/.012)**2)*(np.abs(x-3.5)<3.7);cut=np.maximum(l,line);d=nd.distance_transform_edt(l>.5)/K;V_=np.minimum(d,.045)+.006*line;cr=cracks(w,h,7,3,.09);e=.003*n2+.0012*n3-V_*.9-.012*cr;C=C*np.array([1.14,1.19,1.24])*np.exp(.15*n1+.08*n2)[...,None];C=mix(C,np.array([.030,.026,.022]),.80*sm(0,.030,V_)+.3*line);C=mix(C,np.array([.085,.105,.036]),.5*sm(.6,1.6,n1*.8+n2*.5+cut*.5));C=mix(C,np.array([.03,.026,.022]),.8*cr);hx,hy=np.gradient(nd.gaussian_filter(e,.9),1/K)[::-1];gx,gy=-(hx+a),-(hy+b);q=np.sqrt(gx*gx+gy*gy+1);return C,np.stack([gx/q,gy/q,1/q],-1),np.clip(1-sm(0,.045,V_)*.55,0,1),np.clip(r,.4,1),np.zeros_like(r)
if __name__=='__main__':
    out=sys.argv[1];only=sys.argv[2:];os.makedirs(out+'/cache',exist_ok=True);os.makedirs(out+'/parts',exist_ok=True);A=[np.zeros((10*PX,8*PX,c),np.float32) for c in(3,3,3)];parts=[]
    half=lambda a:a.reshape(a.shape[0]//2,2,a.shape[1]//2,2,-1).mean((1,3))
    for k,(px,py) in PLACE.items():
        c=f'{out}/cache/{k}.npz'
        if k in only or not os.path.exists(c):
            if k=='sill':q=sill();d={}
            else:s=pieces.ALL[k]();v,n,f=s.mesh(.45);L=look(k,s,v,n,f);q=fill(L['hit'],*paint(k,s,L));v,n,uv,f=light(k,s,v,n,f);d=dict(v=v.astype(np.float32),n=n.astype(np.float32),uv=uv.astype(np.float32),f=f.astype(np.uint32))
            C,N,ao,ro,me=[half(a) for a in q];N/=np.linalg.norm(N,axis=-1,keepdims=True);np.savez_compressed(c,C=C.astype(np.float32),N=N.astype(np.float16),O=np.concatenate([ao,ro,me],-1).astype(np.float16),**d);print(k,C.shape,np.round(C.mean((0,1)),3),flush=True)
        z=np.load(c);h,w=z['C'].shape[:2];q=(slice(py*PX,py*PX+h),slice(px*PX,px*PX+w))
        for a,m in zip(A,('C','N','O')):a[q]=z[m]
        if k!='sill':
            for e,a in(('pos','v'),('nor','n'),('uv','uv'),('idx','f')):z[a].tofile(f'{out}/parts/{k}.{e}')
            parts.append(dict(name=k,mat=k,uv=1,tris=TRIS.get(k,900),err=.03))
    json.dump(dict(bones=[],axes=[],extra={},parts=parts),open(out+'/parts/parts.json','w'));im=lambda a,f,q,s=None:(lambda p:(p.resize(s,Image.BOX) if s else p).save(f,quality=q,method=6))(Image.fromarray(np.uint8(np.clip(a[::-1],0,1)*255+.5)),)
    im(srgb(A[0]),out+'/things.webp',84);im(A[1]*.5+.5,out+'/things-n.webp',88);im(A[2],out+'/things-m.webp',80,(4*PX*2//2,5*PX*2//2));print([(f,os.path.getsize(f'{out}/{f}.webp')//1024) for f in('things','things-n','things-m')],'kB')
