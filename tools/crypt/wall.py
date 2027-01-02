"""python wall.py texdir outdir : the wall of The Crypt. In the middle the shaft where everything comes down (4 by 7.5 metres, a square of the game is half a metre), beside it the niches for what comes next and what you keep,
further out two arches full of bones. And the light of the candles on all of it. The front of the wall is z = 0."""
import sys,os,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE+'/../cellar')
import rock as K
from room import *
K.SIZE['bones']=(2.4,2.4);K.GREY['bones']=.16
S=2.;TOP=7.5;BACK=-.56;HOLE=9.4;BAY=5.36;A=1.60
#: holes in the wall: x0, y0, x1, y1, how deep
NICHE=[(-2.77,6.62),(2.21,6.62),(2.21,5.77),(2.21,4.92)]
HOLES=[(-S,0,S,HOLE,-BACK)]+[(x,y,x+.56,y+.66,.50) for x,y in NICHE]+[(o*BAY-A,0,o*BAY+A,6.9,.56) for o in(-1,1)]
class Crypt(Plan):
    def __init__(s,tex):
        s.name='crypt';xs=sorted({-11.5,11.5,*[v for h in HOLES for v in(h[0],h[2])]});ys=sorted({-1.2,10.6,*[v for h in HOLES for v in(h[1],h[3])]});q=[]
        for x,X in zip(xs,xs[1:]):
            run=None
            for y,Y in zip(ys,ys[1:]):
                d=next((h[4] for h in HOLES if h[0]<(x+X)/2<h[2] and h[1]<(y+Y)/2<h[3]),0)
                if run and run[2]==d:run[1]=Y;continue
                if run:q.append(dict(a=[x,run[0],-1.8],b=[X,run[1],-run[2]]))
                run=[y,Y,d]
            q.append(dict(a=[x,run[0],-1.8],b=[X,run[1],-run[2]]))
        for o in(-1,1):q.append(dict(a=[o*BAY-A-.10,-1.2,0],b=[o*BAY+A+.10,0,.40]))
        q.append(dict(a=[-11.5,-3,-1.8],b=[11.5,-1.2,9]))
        s.q=dict(solids=q,panels=[],water=[],moons=[{'from':[.9,14.,-.05],'to':[-.1,0,-.30],'w':.34,'i':26.}]);s.parts={};s.extra=dict(flames=[],windows=[],webs=[],heads=[]);s.H=np.load(tex+'/wall.npy');s.H=s.H-s.H.mean();s.tex={k:np.load(f'{tex}/{k}.npy') for k in('brick','bones')}
    def damp(s,P,N):return np.clip(-.10-.34*sm(-.5,1.5,lump(P,2.2,1.,92)+.3*lump(P,.5,1.,93))-.25*sm(2.5,-1.,P[:,1])-.3*sm(6.5,9.,P[:,1]),-1,1)
    def face(s,mat,f,U,V_,uv,tone,n,depth=1.):
        """a surface point by point: f(u, v) = where, n = which way it looks; the picture on it also pushes it out"""
        v,u=np.meshgrid(V_,U,indexing='ij');u=u.ravel();v=v.ravel();P=f(u,v);N=n(u,v) if callable(n) else np.tile(np.array(n,float),(len(u),1));t=uv(P);H=s.tex[mat];h,w=H.shape;d=nd.map_coordinates(H,[((1-t[:,1])%1)*h-.5,(t[:,0]%1)*w-.5],order=1,mode='grid-wrap')*depth;s.add(mat,(P+N*d[:,None],N,t,tone(P),outward(P,N,grid(len(U)-1,len(V_)-1))))
    def spandrel(s,cx,a,y,top):
        """the wall above an arch: y(x) = its lower edge"""
        U=np.linspace(-a,a,int(2*a/.085)+1);V_=np.linspace(0,1,int((top-y(0.)+.5)/.10)+2);v,u=np.meshgrid(V_,U,indexing='ij');u=u.ravel();v=v.ravel();e=y(u);P=np.c_[cx+u,e+(top-e)*v,np.zeros(len(u))];N=np.tile([0,0,1.],(len(u),1));d,t=s.relief(P,2,1,0.);s.add('wall',(P+N*(d*sm(0,.08,np.abs(np.abs(u)-a)))[:,None],N,t,s.damp(P,N),outward(P,N,grid(len(U)-1,len(V_)-1))))
    def arch(s,cx,curve,z1,thick=.24,depth=.30,l=.34,key=True,out=.05,mat='trim',edge=True):
        """dressed stones along a curve of points (from the left foot to the right one), and the underside behind them"""
        c=np.array(curve);d=np.hypot(*np.diff(c,axis=0).T);L=np.r_[0,np.cumsum(d)];t=unit(np.gradient(c,axis=0));m=np.c_[-t[:,1],t[:,0]];n=max(5,int(round(L[-1]/l)))|1;X=np.r_[-.6,L,L[-1]+.6];cc=np.r_[[c[0]-t[0]*.6],c,[c[-1]+t[-1]*.6]];mm=np.r_[m[:1],m,m[-1:]];g=lambda q,o:np.stack([np.interp(q,X,cc[:,0])+np.interp(q,X,mm[:,0])*o,np.interp(q,X,cc[:,1])+np.interp(q,X,mm[:,1])*o],-1)
        for i in range(n):
            q=L[-1]*(i+.5)/n;hh=thick+(.09 if key and i==n//2 else 0)+R.uniform(-.008,.008);b=block(L[-1]/n-.006,hh,depth,.013,(3,1,1),.004,.45,R.uniform(-.30,.14));f=lambda p,q=q,hh=hh:(lambda e:np.stack([cx+e[...,0],e[...,1],out-depth/2+p[:,2]],-1))(g(q+p[:,0],p[:,1]+hh/2-.02));s.add(mat,bend(b,f))
        u=np.linspace(0,L[-1],int(L[-1]/.10)+1);z=np.linspace(.0,z1,7);Z,U=np.meshgrid(z,u,indexing='ij');e=g(U.ravel(),0);P=np.c_[cx+e[:,0],e[:,1],Z.ravel()];k=g(U.ravel(),-1.)-e;N=np.c_[k,np.zeros(len(k))];s.add('brick',(P,N,np.c_[Z.ravel(),U.ravel()]/2.4,np.full(len(P),-.5),outward(P,N,grid(len(u)-1,6))))
        # a round moulding along the edge
        if edge:s.add('trim',rod(np.c_[g(L,-.018)+[cx,0],np.full(len(L),out-.015)],.040,8,1.28,-.1))
    def column(s,x,z,r,y0,y1,base=.34,cap=.36,rings=(),tone=0.,n=16):
        """a round column with a foot, a head, and joints between its drums"""
        f=lambda b:s.add('trim',put(b,x,0,z));B=r*1.75;f(put(block(2*B,base*.42,2*B,.012,(1,1,1),.003,.4,tone-.2),0,y0+base*.21,0));y=y0+base*.42;f(lathe([(r*1.70,y),(r*1.74,y+base*.10),(r*1.62,y+base*.20),(r*1.28,y+base*.27),(r*1.24,y+base*.36),(r*1.40,y+base*.42),(r*1.36,y+base*.50),(r*1.04,y+base*.57),(r,y+base*.58)],n,(1.28,1.28),tone,.35));y=y0+base;e=y1-cap;m=max(1,round((e-y)/.78));c=np.r_[0,np.cumsum(R.uniform(.85,1.15,m))];c=y+(e-y)*c/c[-1]
        for a,b in zip(c,c[1:]):f(lathe([(r-.006,a+.001),(r,a+.008),(r*R.uniform(.985,1.01),(a+b)/2),(r,b-.008),(r-.006,b-.001)],n,(1.28,1.28),tone+R.uniform(-.25,.15),.4,.0018))
        for v in rings:f(lathe([(r,v-.05),(r*1.35,v-.03),(r*1.45,v),(r*1.35,v+.03),(r,v+.05)],n,(1.28,1.28),tone-.1,.2))
        f(lathe([(r,e),(r*1.32,e+cap*.05),(r*1.32,e+cap*.12),(r*1.02,e+cap*.17),(r*1.10,e+cap*.36),(r*1.42,e+cap*.58),(r*1.86,e+cap*.72),(r*1.90,e+cap*.76)],n,(1.28,1.28),tone,.3))
        # eight leaves that curl over under the edge
        for i in range(8):
            a=i*.7854+.39;t=np.linspace(0,1,7);q=np.c_[np.zeros(7),e+cap*(.18+.52*t-.10*sm(.75,1,t)),r*(1.06+.62*t**2.2+.34*sm(.7,1,t))];f(put(rod(q,r*np.array([.20,.24,.25,.22,.20,.20,.13]),6,1.28,tone+.1,flat=.5),ry=a))
        f(put(block(2*r*2.05,cap*.24,2*r*2.05,.010,(1,1,1),.003,.4,tone),0,y1-cap*.12,0))
    def niche(s,x,y,w=.56,h=.66):
        """a hole in the wall for one thing: a frame, a sill, and a roof with a small pointed arch in it"""
        f=lambda b,u,v,z:s.add('trim',put(b,x+w/2+u,y+v,z))
        for o in(-1,1):
            e=0;i=int(o>0)
            for g in(.37,.29) if i else (.27,.39):f(block(.075,g-.004,.22,.009,(1,1,1),.0025,.45,R.uniform(-.3,.1)),o*(w/2+.022),e+g/2,-.055+R.uniform(-.006,.006));e+=g
        f(block(w+.21,.085,.28,.012,(3,1,1),.003,.5,-.05),0,-.040,-.030);f(block(w+.19,.12,.24,.012,(3,1,1),.003,.5,-.1),0,h+.052,-.065)
        # the arch itself: a plate with a pointed hole
        a=w/2-.01;rise=.24;r=(a*a+rise*rise)/2/a;u=np.linspace(-a,a,23);yl=h-rise-.01+np.sqrt(np.maximum(r*r-(np.abs(u)+r-a)**2,0));V_=np.linspace(0,1,3);v,U=np.meshgrid(V_,u,indexing='ij');e=np.tile(yl,3);P=np.c_[x+w/2+U.ravel(),y+e+(h-e)*v.ravel(),np.full(len(e),-.035)];N=np.tile([0,0,1.],(len(P),1));s.add('trim',(P,N,P[:,:2]/1.28+R.random(2),np.full(len(P),-.15),outward(P,N,grid(22,2))));q=np.c_[x+w/2+u,y+yl,np.full(23,-.035)];s.add('trim',rod(q,.014,6,1.28,0.))
def build(tex):
    s=Crypt(tex);step=lambda i,v:.088 if i==0 and abs(v)<7.5 else .13 if i==0 else .088 if i==1 and v<7.6 else .15 if i==1 else .14 if v<0 else .8
    gone=[((-S-.01,-.01,BACK-.02),(S+.01,HOLE+.01,BACK+.02)),((-12,-1.21,0),(12,-1.19,9)),((-S-.01,-.01,BACK-.05),(S+.01,.01,.05))]+[((o*BAY-A-.01,-.01,-.58),(o*BAY+A+.01,7,-.54)) for o in(-1,1)]
    s.rock(step,roof=[((-12,0,-1),(12,11,0))],gone=gone);f=s.parts.pop('floor',[])
    for P,N,UV,W,I in f:s.add('trim',(P,N,UV*3.2/1.28,W,I))
    # the shaft: old brick, darker towards the top and the bottom
    s.face('brick',lambda u,v:np.c_[u,v,np.full(len(u),BACK)+lump(np.c_[u,v,u*0],1.1,.012,5)],np.linspace(-S,S,47),np.linspace(-.02,HOLE,105),lambda P:P[:,:2]/2.4,lambda P:np.clip(-.42-.25*sm(-.4,1.4,lump(P,1.5,1.,9))-.22*sm(6.,9.,P[:,1])-.15*sm(1.,0,P[:,1]),-1,1),[0,0,1],1.2)
    for o in(-1,1):
        y=0;i=int(o>0)
        while y<HOLE:g=R.uniform(.27,.38);l=.30 if i%2 else .20;s.add('trim',put(block(l,g-.006,.62,.013,(1,1,3),.003,.45,R.uniform(-.45,.02)),o*(S-.012+l/2),y+g/2,-.285+R.uniform(-.004,.004)));y+=g;i+=1
        s.column(o*2.088,.035,.058,0,TOP+.02,.30,.30,(2.55,5.05),n=14)
    # its arch
    rise=.86;r=(S*S+rise*rise)/2/rise;t=np.linspace(-1,1,61)*np.arcsin(S/r);c=np.c_[r*np.sin(t),TOP+rise-r+r*np.cos(t)];yc=lambda u:TOP+rise-r+np.sqrt(np.maximum(r*r-u*u,0));s.spandrel(0,S,yc,HOLE);s.arch(0,c,BACK,.30,.34,.36)
    # the slab you build on: the middle of its front is a portrait of its own (REST IN PIECES), here are the rest of it and the course under it
    s.add('trim',put(block(2*S+.02,.16,.70,.016,(12,1,2),.003,.5,-.12),0,-.082,-.225))
    for o in(-1,1):s.add('trim',put(block(.66,.50,.40,.020,(2,2,1),.005,.5,-.1),o*(S+.335),-.252,-.055),put(block(.50,.14,.46,.016,(2,1,1),.004,.5,.0),o*(S+.42),-.071,-.02))
    s.row((-S-.7,-.70,0),(S+.7,-.70,0),[0,0,1],.36,.30,.16,.8);s.row((-S-.7,-1.05,0),(S+.7,-1.05,0),[0,0,1],.34,.34,.22,.7)
    for q in NICHE:s.niche(*q)
    # the arches with the bones, each between two heavy columns
    for o in(-1,1):
        a=A;h=2.05;sp=4.5;r=(a*a+h*h)/2/a;t=np.linspace(0,np.arctan2(h,r-a),25);left=np.c_[-a+r*(1-np.cos(t)),sp+r*np.sin(t)];c=np.r_[left,(left*[-1,1])[::-1][1:]];yy=lambda u:sp+np.sqrt(np.maximum(r*r-(np.abs(u)+r-a)**2,0));s.spandrel(o*BAY,a,yy,6.9);s.arch(o*BAY,c,-.56,.26,.34,.34,False)
        s.face('bones',lambda u,v:np.c_[o*BAY+u,v,np.full(len(u),-.40)],np.linspace(-a,a,82),np.linspace(.0,6.7,168),lambda P:(P[:,:2]+[.3*o,0.])/2.4,lambda P:np.clip(.10-.45*sm(5.,6.6,P[:,1])-.3*sm(.0,1.5,lump(P,1.3,1.,9)),-1,1),[0,0,1],1.15)
        for x in(BAY-A-.17,BAY+A+.17):s.column(o*x,.05,.150,-1.2,sp+.04,.62,.52,(1.9,));s.column(o*(x+.175*np.sign(x-BAY)*-1),-.04,.055,-1.2,sp+.04,.5,.4,(1.9,),n=10)
        for i in range(4):y=sp+.04;s.column(o*(BAY+(A+.17)*(1 if i%2 else -1)),.03,.095,y,9.9,.30,.3,n=12) if i<2 else None
        # the bench in front of them, with panels
        s.row((o*BAY-A-.14,-.055,.40),(o*BAY+A+.14,-.055,.40),[0,0,1],.13,.52,.06,.9);s.row((o*BAY-A-.10,-1.11,.40),(o*BAY+A+.10,-1.11,.40),[0,0,1],.18,.2,.05,.8)
        for i in range(5):s.add('trim',put(block(.10,.86,.10,.014,(1,2,1),.003,.4,-.1),o*BAY-1.5+i*.75,-.57,.42))
    # flagstones
    z=-.02
    while z<5.2:
        d=R.uniform(.55,.8);x=-11.4+R.uniform(0,.5)
        while x<11.3:w=R.uniform(.6,1.15);s.add('trim',put(block(w-.012,.10,d-.012,.016,(1,1,1),.006,.5,R.uniform(-.65,-.20)),x+w/2,-1.245+R.uniform(-.007,.007),z+d/2));x+=w
        z+=d
    s.debris(90,[(-3,.35,3,.35,-1.19),(-7.2,.55,-3.6,.55,-1.19),(3.6,.55,7.2,.55,-1.19),(-10,.1,-7.6,.1,-1.19),(7.6,.1,10,.1,-1.19)])
    # light: on iron arms beside the shaft, and groups of candles among the bones
    for x,y,h in((-2.49,5.52,0),(2.49,3.98,0),(-2.49,2.95,0),(2.49,2.35,0)):s.sconce(x,y,.03,0,3.9)
    for o in(-1,1):
        for x,z,h,i in((-1.28,.16,.20,4.6),(-1.10,.24,.11,3.0),(-.98,.10,.15,3.4),(1.22,.20,.13,3.6),(1.05,.10,.22,4.4),(.12,.20,.08,2.6),(-.06,.10,.14,3.0)):s.light_(o*BAY+o*x,0,z,h,i)
        s.sconce(o*(BAY+A+.17),5.35,.15,0,5.2)
        for x,z,ry,k in((-.60,.12,.25,.235),(.52,.17,-.35,.24),(.76,.10,.5,.22),(-.34,.20,-.15,.22)):s.extra['heads'].append([round(v,3) for v in(o*BAY+o*x,.0,z,ry*o,k)])
    s.extra['heads']+=[[-2.62,.0,.02,.5,.24],[2.60,.0,.0,-.45,.235]]
    o,i=shovel();s.add('oak',put(put(o,0,0,0,0,-.13,.05),3.02,-1.18,.38,.35));s.add('iron',put(put(i,0,0,0,0,-.13,.05),3.02,-1.18,.38,.35))
    s.extra['webs']=[[-1.98,8.05,-.05,0,.8],[3.78,6.3,-.05,0,1.2],[2.235,7.24,-.06,0,.26]]
    s.cells=[['mid',[-3.06,-9,-9],[3.06,20,20]],['left',[-30,-9,-9],[-3.06,20,20]],['right',[3.06,-9,-9],[30,20,20]]];return s
if __name__=='__main__':
    tex,dir=sys.argv[1:3];s=build(tex);out(s,dir)
