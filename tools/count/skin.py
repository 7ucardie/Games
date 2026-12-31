"""Paints his skin: colour, small bumps (pores and wrinkles) and shine, on the flat layout of the face and of one hand."""
import numpy as np,geo,shape,mh
from scipy import ndimage as nd
from PIL import Image
smooth=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# ---------- noise in space ----------
def hsh(i,j,k,s):
    h=(i*374761393+j*668265263+k*2147483647+s*1274126177)&0xffffffff;h=((h^(h>>13))*1274126177)&0xffffffff;return((h^(h>>16))&0xffff)/65535.
def noise(p,f,s=0):
    q=p*f;i=np.floor(q).astype(np.int64);t=q-i;t=t*t*(3-2*t);o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o=o+hsh(i[...,0]+a,i[...,1]+b,i[...,2]+c,s)*(t[...,0] if a else 1-t[...,0])*(t[...,1] if b else 1-t[...,1])*(t[...,2] if c else 1-t[...,2])
    return o
def fbm(p,f,n=4,s=0):
    o=0;a=.5;w=0
    for k in range(n):o=o+a*noise(p,f*2.03**k,s+k*17);w+=a;a*=.5
    return o/w
def cells(p,f,s=0):
    """distance to the nearest random point: pores"""
    q=p*f;i=np.floor(q).astype(np.int64);d=np.full(p.shape[:-1],9.);e=np.full(p.shape[:-1],9.)
    for a in(-1,0,1):
        for b in(-1,0,1):
            for c in(-1,0,1):
                j=i+np.array([a,b,c]);x=np.stack([hsh(j[...,0],j[...,1],j[...,2],s+m) for m in(1,2,3)],-1)+j-q;r=np.sqrt((x*x).sum(-1));m=r<d;e=np.where(m,d,np.minimum(e,r));d=np.where(m,r,d)
    return d,e
# ---------- flat layout ----------
def raster(UV,T,A,n):
    """fills the layout with the attributes A of the corners; returns the picture and where there is skin"""
    o=np.zeros((n,n,A.shape[1]),np.float32);m=np.zeros((n,n),bool);P=UV*[n,n]-.5
    for t in T:
        a,b,c=P[t];x0,y0=np.floor(np.min([a,b,c],0)).astype(int);x1,y1=np.ceil(np.max([a,b,c],0)).astype(int);x0=max(x0,0);y0=max(y0,0);x1=min(x1,n-1);y1=min(y1,n-1)
        if x1<x0 or y1<y0:continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9:continue
        u=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d;v=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d;w=1-u-v;k=(u>=-.02)&(v>=-.02)&(w>=-.02)
        if k.any():o[Y[k],X[k]]=u[k,None]*A[t[0]]+v[k,None]*A[t[1]]+w[k,None]*A[t[2]];m[Y[k],X[k]]=True
    return o,m
def spread(img,m):
    i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);return img[i[0],i[1]]
def bumps(h,P,m):
    """slopes of the height h (in dm) the way three.js wants them for its own idea of a tangent"""
    du=lambda a:(np.roll(a,-1,1)-np.roll(a,1,1))/2;dv=lambda a:(np.roll(a,-1,0)-np.roll(a,1,0))/2
    Pu,Pv=du(P),dv(P);E=(Pu*Pu).sum(-1);F=(Pu*Pv).sum(-1);G=(Pv*Pv).sum(-1);D=np.maximum(E*G-F*F,1e-14);gu=np.sqrt(G/D);gv=np.sqrt(E/D);k=np.maximum(gu,gv);x=-du(h)*k;y=-dv(h)*k;edge=nd.binary_erosion(m,iterations=2);x=np.where(edge,x,0);y=np.where(edge,y,0);return np.clip(x,-1.4,1.4),np.clip(y,-1.4,1.4)
def line(P,pts,w=(1,1,1)):
    """distance to a line through points, and how far along"""
    pts=np.asarray(pts,float);d=np.full(P.shape[:-1],9.);s=np.zeros(P.shape[:-1]);n=len(pts)-1;W=np.asarray(w,float)
    for i in range(n):
        a,b=pts[i]*W,pts[i+1]*W;ab=b-a;t=np.clip(((P*W-a)@ab)/(ab@ab),0,1);r=np.sqrt((((P*W-a)-t[...,None]*ab)**2).sum(-1));m=r<d;d=np.where(m,r,d);s=np.where(m,(i+t)/n,s)
    return d,s
# ---------- the face ----------
from scipy.interpolate import PchipInterpolator as Pch
WU=Pch([.63,.76,.985,1.0],[.0,.10,.975,1.0]);WV=Pch([.14,.30,.665,.83],[.0,.07,.93,1.0])
EYE=np.array([.279,7.998,1.257]);MD=.045 # how far the mouth was moved down
def warp(uv):return np.stack([WU(np.clip(uv[:,0],.63,1)),WV(np.clip(uv[:,1],.14,.83))],1)
def face(P,N):
    """height (dm), colour and shine for places P (on the standing body) with outward direction N"""
    X=np.abs(P[...,0]);Y=P[...,1];Z=P[...,2];Q=np.stack([X,Y,Z],-1);h=np.zeros(X.shape);front=smooth(.1,.6,N[...,2]);n1=fbm(P,2.2,4,3);n2=fbm(P,9,3,8);n3=fbm(P,34,3,21);wob=(fbm(P,3.1,3,40)-.5)
    crease=np.zeros(X.shape)
    def groove(pts,w,dp,ends=(.12,.2),k=(1,1,1),jag=.0):
        nonlocal h,crease
        ends=(max(ends[0],1e-6),max(ends[1],1e-6));d,s=line(Q+wob[...,None]*jag,pts,k);g=np.exp(-(d/w)**2)*smooth(0,ends[0],s)*smooth(1,1-ends[1],s);h=h-dp*g+dp*.42*np.exp(-((d-w*2.1)/(w*1.1))**2)*smooth(0,ends[0],s)*smooth(1,1-ends[1],s);crease=np.maximum(crease,g*min(1,dp/.010))
    # forehead: long lines that break off here and there
    for i,(y,dp) in enumerate([(8.36,.0060),(8.47,.0078),(8.585,.0085),(8.70,.0070),(8.82,.0045)]):
        yy=y+.030*np.cos(X*3.4+i)+.045*(fbm(np.stack([P[...,0]*1.2,Y*0+i*3.1,Z*0],-1),1.6,2,60)-.5)-.10*X*X;d=np.abs(Y-yy);f=smooth(.72,.5,X)*smooth(.25,.45,noise(np.stack([P[...,0]*2.3+i*7.7,Y*0,Z*0],-1),1.,70+i)+.35*smooth(.46,.22,X));g=np.exp(-(d/.014)**2)*f;h-=dp*g;h+=dp*.40*np.exp(-((d-.031)/.018)**2)*f;crease=np.maximum(crease,g*.75)
    # between the brows, and from the inner eye down
    groove([[.058,8.05,1.5],[.072,8.14,1.5],[.070,8.30,1.52]],.013,.0065,(.35,.5))
    # crow's feet
    for i,a in enumerate([.62,.30,.02,-.26,-.52]):
        L=.20+.05*np.sin(i*2.3);c=np.array([.452,8.005-.012*i,1.20]);e=c+np.array([L*np.cos(a)*.62,L*np.sin(a)+.02,-L*.62]);m=(c+e)/2+np.array([0,.012*(i-2),.02]);groove([c,m,e],.0085,.0072,(.1,.55))
    # under the eyes: bags and fine lines
    for i,(r,dp,w) in enumerate([(.175,.010,.011),(.215,.006,.009),(.265,.0125,.015),(.315,.0045,.009)]):
        a=np.linspace(-2.75,-.35,9);pts=np.stack([EYE[0]+r*1.12*np.cos(a),EYE[1]+.01+r*.86*np.sin(a)-.10*r*np.cos(a),1.36+.02*np.sin(a)],1);groove(pts,w,dp,(.18,.25),(1,1,.35))
    # upper lid fold
    a=np.linspace(2.85,.30,9);groove(np.stack([EYE[0]+.185*np.cos(a),EYE[1]+.028+.118*np.sin(a)+.018*np.cos(a),1.36+0*a],1),.0095,.010,(.1,.15),(1,1,.3))
    # nose to mouth, mouth to chin, cheeks
    groove([[.170,7.56,1.52],[.262,7.47,1.42],[.345,7.34,1.34],[.392,7.20,1.27],[.402,7.10,1.22]],.018,.016,(.05,.4),(1,1,.6));groove([[.350,7.215,1.35],[.372,7.10,1.30],[.352,6.96,1.28]],.013,.011,(.1,.4),(1,1,.6));groove([[.56,7.52,1.12],[.545,7.32,1.10],[.500,7.12,1.10]],.017,.0075,(.25,.35),(1,1,.5));groove([[.655,7.45,.95],[.64,7.25,.93],[.60,7.05,.92]],.014,.0055,(.25,.35),(1,1,.5))
    # lips: a groove above, small upright lines on and around them
    inlip=np.exp(-((Y+MD-7.245)/.080)**2)*smooth(.37,.29,X)*front;li=np.sin(P[...,0]*92+3*n2)*.5+.5;h-=.0042*inlip*li**2*(.5+n2);pl=smooth(.42,.26,X)*front*np.exp(-((np.abs(Y-7.275)-.115)/.06)**2);h-=.0022*pl*np.clip(np.sin(P[...,0]*74+wob*26),0,1)**3
    groove([[0,7.10,1.44],[.14,7.09,1.43],[.24,7.12,1.40]],.022,.009,(.0,.4),(1,1,.5))
    # neck: rings and slack skin
    ne=smooth(6.75,6.55,Y)*smooth(1.35,1.1,Z);h-=.010*ne*np.exp(-((((Y*3.6+n1*.5)%1)-.5)/.10)**2);h+=.010*ne*(fbm(P*[7,1.6,7],1.,2,90)-.5)
    # everywhere: soft unevenness, a net of fine lines, pores on nose and cheeks
    ch=np.exp(-((X-.42)/.22)**2-((Y-7.62)/.22)**2)*front;no=np.exp(-(X/.17)**2-((Y-7.55)/.22)**2)*smooth(1.4,1.62,Z);h+=.014*(n1-.5)*.7+.0075*(n2-.5)+.0030*(n3-.5);d1,d2=cells(P+wob[...,None]*.05,41,5);h-=.0007*np.exp(-((d2-d1)/.12)**2);p1,_=cells(P,46,11);h-=(.0012+.0034*np.clip(no+ch*.75,0,1))*np.exp(-(p1/.30)**2)
    # an old scar through his left eyebrow
    ds,ss=line(P,[[.40,8.36,1.42],[.36,8.20,1.45],[.385,8.075,1.42]],(1,1,.5));sc=np.exp(-(ds/.013)**2)*smooth(0,.1,ss)*smooth(1,.85,ss);h+=.006*sc-.008*np.exp(-(ds/.005)**2)*smooth(0,.1,ss)*smooth(1,.85,ss)
    # ---- colour, linear light ----
    base=np.array([.405,.312,.262]);C=np.ones(P.shape)*base*(.90+.22*n1)[...,None];mixc=lambda k,c:C*(1-k[...,None])+np.array(c)*k[...,None]
    C=mixc(.34*smooth(.35,.65,fbm(P,1.3,3,31)),[.40,.33,.265]);red=np.clip(1.05*no+.35*ch*(.4+n2)+.55*smooth(.80,1.0,X)*smooth(7.4,7.7,Y)*smooth(.6,.3,Z),0,1);C=mixc(.50*red,[.42,.185,.145]);ca=cells(P*[1,1.6,1],15,77);C=mixc(.30*np.exp(-((ca[1]-ca[0])/.05)**2)*np.clip(no+ch,0,1),[.36,.10,.09])
    ex=(X-EYE[0])/.31;ey=(Y-EYE[1]+.035)/.255;er=np.sqrt(ex*ex+ey*ey);soc=smooth(1.18,.35,er)*smooth(.95,1.15,Z);C=mixc(.66*soc,[.150,.085,.098]);C=mixc(.42*np.exp(-((er-.52)/.12)**2)*(Y<EYE[1])*smooth(.9,1.1,Z),[.235,.10,.095])
    lid=np.exp(-((np.sqrt((X-EYE[0])**2+((Y-EYE[1])*1.35)**2)-.135)/.022)**2)*smooth(1.1,1.25,Z);C=mixc(.55*lid,[.17,.055,.055])
    up=np.interp(X,[0,.045,.10,.22,.345,.40],[7.300,7.314,7.310,7.282,7.216,7.19])-MD;lo=np.interp(X,[0,.10,.22,.345,.40],[7.158,7.162,7.184,7.214,7.20])-MD;lip=smooth(-.012,.014,np.minimum(up-Y,Y-lo))*front*smooth(.375,.34,X);C=mixc(.72*lip,[.215,.085,.088]);C=mixc(.75*np.exp(-((Y+MD-7.250+.28*X*X)/.012)**2)*front*smooth(.37,.33,X),[.055,.016,.018])
    be=np.clip(smooth(7.72,7.3,Y)*smooth(6.55,6.8,Y)*(1-lip)*smooth(.25,.45,Z)*(1-.85*ch)*smooth(.30,.42,np.hypot(X/.9,(Y-7.55)/.75)+.12),0,1);C=mixc(.24*be*(.6+.8*n2),[.17,.165,.175]);C*=(1-.20*be*(cells(P,62,33)[0]<.22))[...,None]
    ve=np.abs(fbm(P+[0,0,9],2.6,3,51)-.5);C=mixc(.26*np.exp(-(ve/.013)**2)*smooth(.45,.7,X)*smooth(8.05,8.4,Y),[.17,.20,.27]);sp=cells(P,3.3,63)[0];C=mixc(.42*smooth(.22,.10,sp+.10*(n2-.5))*smooth(.40,.60,noise(P,2.1,64))*smooth(7.3,7.6,Y),[.21,.125,.082])
    import hair;hi=hair.inside(P);ro=np.stack([P[...,0]*46,Y*9,Z*9],-1);C=mixc(.80*smooth(-.055,.03,hi+.05*(noise(ro,1.,81)-.5)),[.035,.032,.036]);br=np.exp(-((Y-(8.085+.125*np.sin(np.clip((X-.135)/.5,0,1)*1.87)+.05*np.clip((X-.135)/.5,0,1)**2))/.034)**2)*smooth(.10,.17,X)*smooth(.66,.52,X)*smooth(.8,1.1,Z);C=mixc(.55*br,[.06,.05,.05])
    C*=(1-.42*crease)[...,None];C=mixc(.22*crease,[.23,.10,.085]);C=mixc(.55*sc,[.47,.33,.30]);C*=(.94+.12*n3)[...,None]
    R=.56-.10*no-.06*smooth(8.2,8.6,Y)*smooth(.6,.3,X)-.17*lip+.06*be+.06*(n2-.5)-.10*lid+.10*smooth(-.02,.05,hi);return h,np.clip(C,.004,1),np.clip(R,.25,.9)
def srgb(c):return np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-6,None)**(1/2.4)-.055)
def save(name,C,x,y,R,q=(86,88)):
    """two pictures: colour; and slope x, slope y, shine"""
    Image.fromarray(np.uint8(np.clip(srgb(C),0,1)*255+.5)[::-1]).save(name+'.jpg',quality=q[0],subsampling=0,optimize=True);z=1/np.sqrt(1+x*x+y*y);Image.fromarray(np.uint8(np.clip(np.stack([x*z*.5+.5,y*z*.5+.5,R],-1),0,1)*255+.5)[::-1]).save(name+'-n.jpg',quality=q[1],subsampling=0,optimize=True)
# ---------- the hand ----------
def hand(P,N,J):
    """J: joints of the fingers on the standing body, five times four"""
    h=np.zeros(P.shape[:-1]);n1=fbm(P,3,4,103);n2=fbm(P,13,3,108);kn=np.zeros_like(h);cr=np.zeros_like(h);B=J[1:,0].mean(0);up=np.cross(J[1,0]-J[4,0],J[2,1]-J[2,0]);up/=np.linalg.norm(up);bk=smooth(-.05,.35,(N*up).sum(-1));bk=bk if bk.mean()>.3 else 1-bk
    for k in range(5):
        for j in range(3):
            d=np.sqrt(((P-J[k,j])**2).sum(-1));kn=np.maximum(kn,np.exp(-(d/(.12 if j else .15))**2)*(1. if j else .7));
            if j or k==0:
                ax=J[k,j+1]-J[k,j];ax/=np.linalg.norm(ax);t=((P-J[k,j])*ax).sum(-1);near=np.exp(-(d/.14)**2)
                for o in(-.055,-.028,0,.026,.052):g=np.exp(-((t-o-.010*(n2-.5)*4)/.0062)**2)*near;h-=.0050*g;cr=np.maximum(cr,g*.7)
    # veins and tendons on the back
    for k in range(1,5):d,s=line(P,[J[k,0]+(J[k,0]-J[k,1])*.05,J[k,0]*.35+J[2,0]*.65*0+ (J[k,0]+(J[0,0]-J[k,0])*.0)*.0+(J[k,0]-(J[k,1]-J[k,0])*1.5)*.65]);h+=.011*np.exp(-(d/.040)**2)*bk*smooth(1,.6,s)
    q=P+.16*(np.stack([fbm(P,2.6,2,120+i) for i in range(3)],-1)-.5);ve=np.abs(fbm(q*[1,1,1],1.9,2,131)-.5);v=np.exp(-(ve/.020)**2)*bk*(1-kn);h+=.0095*v;h+=.010*(n1-.5)+.005*(n2-.5);d1,d2=cells(P,34,140);h-=.0011*np.exp(-((d2-d1)/.12)**2)
    C=np.ones(P.shape)*np.array([.400,.308,.258])*(.88+.24*n1)[...,None];mixc=lambda k,c:C*(1-k[...,None])+np.array(c)*k[...,None];C=mixc(.42*kn,[.40,.20,.165]);C=mixc(.34*v,[.20,.215,.27]);C=mixc(.40*smooth(.24,.10,cells(P,4.2,150)[0]+.1*(n2-.5))*smooth(.45,.6,noise(P,2.6,151))*bk,[.21,.125,.082])
    tip=np.zeros_like(h)
    for k in range(5):tip=np.maximum(tip,np.exp(-(np.sqrt(((P-J[k,3])**2).sum(-1))/.13)**2))
    C=mixc(.45*tip,[.30,.135,.125]);C*=(1-.40*cr)[...,None];return h,np.clip(C,.004,1),np.clip(.60-.05*kn+.06*(n2-.5),.3,.9)
