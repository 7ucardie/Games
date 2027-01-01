"""From light to painting: backdrop, brush strokes, varnish; and the pictures the game needs.
python finish.py outdir   reads <name>.npz of the whole family; writes <outdir>/<name>.jpg, and one eyes.jpg with for everybody the shut eyes and where the ball of the eye shows.
Puts the places of the eyes in shared/family.js, and writes <name>_look.png here: the picture as the game shows it."""
import sys,os,re,json,numpy as np,cv2
from numba import njit,prange
sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),d) for d in('.','../count','../cast')]
smooth=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# backdrop: colour in the light and in the dark, where the light falls; expo and warmth of the paint
LOOK={'vesper':dict(a=(.105,.018,.014),b=(.012,.004,.004),at=(.34,.60)),'fang':dict(a=(.115,.105,.050),b=(.014,.013,.008),at=(.36,.60)),'mourne':dict(a=(.125,.120,.115),b=(.016,.014,.016),at=(.36,.62)),'grimsby':dict(a=(.150,.110,.060),b=(.018,.013,.009),at=(.62,.62)),'unwrapped':dict(a=(.150,.105,.045),b=(.020,.013,.007),at=(.38,.60))}
# hung too wide: the part of the render that is used (middle from the left, top, size)
CROP={'grimsby':(.53,.085,.80)}
ORDER=['vesper','fang','mourne','grimsby','unwrapped']
def noise(h,w,f,s,n=4):
    R=np.random.default_rng(s);o=np.zeros((h,w),np.float32);a=1;t=0
    for k in range(n):g=R.random((max(2,int(h*f/w))+3,int(f)+3)).astype(np.float32);o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);t+=a;a*=.5;f*=2
    return o/t
def aces(x):x=np.clip(x,0,None);return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
srgb=lambda c:np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-6,None)**(1/2.4)-.055)
@njit(parallel=True,fastmath=True)
def kuwahara(a,r,q,th):
    """every spot gets the calmest of eight wedges around it, along the direction th of the brush"""
    h,w,_=a.shape;o=np.empty_like(a)
    for y in prange(h):
        for x in range(w):
            m=np.zeros((8,3));s=np.zeros(8);n=np.zeros(8);c,si=np.cos(th[y,x]),np.sin(th[y,x])
            for j in range(-r,r+1):
                for i in range(-r,r+1):
                    u=(c*i+si*j)*.72;v=(-si*i+c*j)*1.35;d=u*u+v*v
                    if d>r*r:continue
                    yy=min(max(y+j,0),h-1);xx=min(max(x+i,0),w-1);k=int((np.arctan2(v,u)+np.pi)/(np.pi/4))%8;g=np.exp(-d/(r*r)*1.6);p=a[yy,xx];l=.3*p[0]+.59*p[1]+.11*p[2]
                    m[k]+=p*g;s[k]+=l*l*g;n[k]+=g
            t=0.;z=np.zeros(3)
            for k in range(8):
                if n[k]<=0:continue
                e=m[k]/n[k];l=.3*e[0]+.59*e[1]+.11*e[2];va=max(s[k]/n[k]-l*l,0.);wt=1/(1e-5+va)**(q/2);z+=e*wt;t+=wt
            o[y,x]=z/t
    return o
def lic(h,w,th,L=14,s=3):
    """bristle marks that follow the direction of the brush"""
    R=np.random.default_rng(s);n=R.random((h,w)).astype(np.float32);yy,xx=np.mgrid[0:h,0:w].astype(np.float32);o=np.zeros((h,w),np.float32);dx=np.cos(th).astype(np.float32);dy=np.sin(th).astype(np.float32)
    for sg in(1,-1):
        x=xx.copy();y=yy.copy()
        for k in range(L):o+=cv2.remap(n,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);ux=cv2.remap(dx,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);uy=cv2.remap(dy,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);x+=sg*ux;y+=sg*uy
    o/=2*L;return (o-o.mean())/o.std()
def backdrop(h,w,k):
    l=LOOK[k];y,x=np.mgrid[0:h,0:w];u=x/w;v=1-y/h;d=np.hypot((u-l['at'][0])*1.0,(v-l['at'][1])*.95);g=smooth(.72,.02,d)[...,None];c=np.array(l['b'])*(1-g)+np.array(l['a'])*g;n=noise(h,w,3,11)-.5;m=noise(h,w,14,12)-.5;return c*np.exp((1.5*n+.7*m))[...,None]
def brush(img,a):
    """direction of the strokes: along the edges where there are any, slanted elsewhere"""
    g=cv2.cvtColor(np.float32(img),cv2.COLOR_RGB2GRAY);gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=5);gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=5);s=6.;E=cv2.GaussianBlur(gx*gx,(0,0),s);G=cv2.GaussianBlur(gy*gy,(0,0),s);F=cv2.GaussianBlur(gx*gy,(0,0),s);th=.5*np.arctan2(2*F,E-G)+np.pi/2;co=np.sqrt((E-G)**2+4*F*F)/(E+G+1e-5);n=noise(*g.shape,2.5,21);base=-.9+2.2*(n-.5);w=np.clip(co*1.4,0,1);c=w*np.cos(2*th)+(1-w)*np.cos(2*base);q=w*np.sin(2*th)+(1-w)*np.sin(2*base);return .5*np.arctan2(q,c)
def cracks(h,w,s=5):
    """the fine net of old varnish"""
    R=np.random.default_rng(s);n=int(h*w/900);p=R.random((n,2))*[h,w];from scipy.spatial import cKDTree;y,x=np.mgrid[0:h,0:w];j=np.stack([y+6*(noise(h,w,30,31)-.5)*3,x+6*(noise(h,w,30,32)-.5)*3],-1).reshape(-1,2);d,_=cKDTree(p).query(j,2);e=(d[:,1]-d[:,0]).reshape(h,w);return np.exp(-(e/.55)**2)*smooth(.52,.72,noise(h,w,5,33))
def paint(img,th,r=3,keep=.35,bristle=.022):
    k=kuwahara(np.float64(img),r,8.,np.float64(th));o=k*(1-keep)+img*keep;l=o.mean(-1,keepdims=True);return np.clip(o*(1+bristle*lic(*img.shape[:2],th)[...,None]*(.5+1.2*np.sqrt(np.clip(l,0,1)))),0,1)
def tidy(z):
    """what shows of the eyeballs: one piece per eye. A sliver that peeps out over a lid is painted dark, and an eye that is half hidden looks from the middle of the part you can see"""
    m=z['mask'];h,w=m.shape;n,l,st,c=cv2.connectedComponentsWithStats(np.uint8(m>.25));y,x=np.mgrid[0:h,0:w];keep=np.zeros((h,w),bool)
    for e in z['eyes']:
        r=e[2]*h;near=[i for i in range(1,n) if np.hypot(c[i][0]-e[0]*w,c[i][1]-(1-e[1])*h)<1.4*r]
        if not near:continue
        i=max(near,key=lambda i:st[i][4]);keep|=l==i;g=np.array([c[i][0]/w,1-c[i][1]/h]);d=np.hypot((g[0]-e[0])*w,(g[1]-e[1])*h)/r;e[:2]+=(g-e[:2])*smooth(.50,.68,d)
    k=cv2.GaussianBlur(np.float32(cv2.dilate(np.uint8(keep),np.ones((5,5),np.uint8))),(0,0),1.);bad=np.clip(cv2.GaussianBlur(m,(0,0),1.2)*1.8,0,1)*(1-k);z['open'][...,:3]=z['open'][...,:3]*(1-bad[...,None])+np.array([.012,.008,.006])*bad[...,None];z['mask']=m*np.clip(k*1.4,0,1);return z
def main(out,W=640,H=853):
    os.makedirs(out,exist_ok=True);EW,EH=256,112;at=np.zeros((EH*5,EW*2,3),np.float32)
    for i,k in enumerate(ORDER):
        if not os.path.exists(k+'.npz'):print(k,'is not there yet');continue
        z=dict(np.load(k+'.npz'))
        if k in CROP:
            h,w=z['open'].shape[:2];cx,top,s=CROP[k];x,y=int((cx-s/2)*w),int(top*h);q=slice(y,y+int(s*h)),slice(x,x+int(s*w));z={n:v[q] if n in('open','shut','mask') else v for n,v in z.items()};o=np.array([x/w,1-top-s]);z['eyes']=np.c_[(z['eyes'][:,:2]-o)/s,z['eyes'][:,2]/s];z['band']=(z['band']-np.r_[o,o])/s
        z=tidy(z);a=z['open'];h,w=a.shape[:2];bd=backdrop(h,w,k);full=lambda q:q[...,:3]+(1-np.clip(q[...,3:],0,1))*bd;ex=float(z['expo']) if 'expo' in z else 1.
        o=srgb(aces(full(a)*ex));th=brush(o,a);rr=max(2,round(3*w/960));P=paint(o,th,rr);u0,v0,u1,v1=z['band'];y0,y1=int((1-v1)*h),int((1-v0)*h);x0,x1=int(u0*w),int(u1*w)
        # shut: only a band around the eyes was made; the rest is the open picture
        sh=o.copy();m=np.zeros((h,w),np.float32);m[y0+3:y1-3,x0+3:x1-3]=1;m=cv2.GaussianBlur(m,(0,0),5)*m;s=srgb(aces(full(z['shut'])*ex));sh=o*(1-m[...,None])+s*m[...,None];S=paint(sh,th,rr)
        # a picture of some age: warm varnish, a little dark at the edges, hairline cracks
        y,x=np.mgrid[0:h,0:w];e=np.hypot(x/w-.5,(y/h-.5)*1.05);vg=(1-.42*smooth(.38,.78,e))[...,None];cr=(1-.20*cracks(h,w))[...,None];va=np.array([1.,.955,.84]);fin=lambda q:np.clip(q*vg*cr*va+.012*np.array([1,.8,.5]),0,1)
        P,S=fin(P),fin(S);cv2.imwrite(f'{out}/{k}.jpg',cv2.resize(np.uint8(P[...,::-1]*255+.5),(W,H),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,86,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        crop=lambda q:cv2.resize(np.float32(q[y0:y1,x0:x1]),(EW,EH),interpolation=cv2.INTER_AREA);at[i*EH:(i+1)*EH,:EW]=crop(S);at[i*EH:(i+1)*EH,EW:]=crop(np.clip(cv2.GaussianBlur(z['mask'],(0,0),.8),0,1))[...,None]
        n=lambda q:json.dumps([[round(float(v),4) for v in e] if np.ndim(e) else round(float(e),4) for e in q]).replace(' ','').replace('0.','.');js=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../shared/family.js');t=open(js).read();t,c=re.subn(rf"(file:'{k}'.*?)eyes:\[\[.*?\]\],band:\[.*?\]",lambda m:f"{m[1]}eyes:{n(z['eyes'])},band:{n([x0/w,1-y1/h,x1/w,1-y0/h])}",t);assert c==1,k;open(js,'w').write(t);print(k,'painted');cv2.imwrite(f'{k}_look.png',np.uint8(look(P,S,z['mask'],z['eyes'],k)[...,::-1]*255))
    cv2.imwrite(f'{out}/eyes.jpg',np.uint8(at[...,::-1]*255+.5),[cv2.IMWRITE_JPEG_QUALITY,90,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
IRIS={'vesper':(.55,.03,.02),'fang':(1.,.45,.0),'mourne':(.22,.45,.58),'grimsby':(.10,.19,.12),'unwrapped':(.15,1.,.32)}
def look(P,S,mask,eyes,k,go=(0.,0.)):
    """what the game will show: the same sum as the shader"""
    h,w=P.shape[:2];y,x=np.mgrid[0:h,0:w];u=x/w;v=1-y/h;o=P.copy();c=np.array(IRIS[k])
    for e in eyes:
        q=np.stack([(u-e[0])*.75/e[2],(v-e[1])/e[2]],-1);n=q-np.array(go)*.40;r=np.hypot(n[...,0],n[...,1]);ir=smooth(.50,.44,r);an=np.arctan2(n[...,1],n[...,0]);ray=.72+.28*np.sin(an*23+3*np.sin(an*5));i=c*(.30+.95*smooth(.46,.16,r))[...,None]*ray[...,None]*(1-.7*smooth(.37,.47,r))[...,None]*(1.15-.55*q[...,1:2]);i=i*(1-smooth(.20,.165,r))[...,None]
        lum=(P.mean(-1,keepdims=True)/.62);c2=np.clip(i,0,None)**(1/1.6)*np.clip(lum,.25,1.15)+np.exp(-((n[...,0]+.17)**2+(n[...,1]-.19)**2)/.0042)[...,None]*.85;m=(mask*ir*(np.hypot(q[...,0],q[...,1])<1.3))[...,None];o=o*(1-m)+np.clip(c2,0,1)*m
    return np.clip(o,0,1)
if __name__=='__main__':main(sys.argv[1])
