"""python organ.py texdir outdir [rays] : the organ of the house with its four keys, and the hall behind you that you see in the mirror above it. With the light of every candle.
In metres; you sit at z = 1 and look towards -z. The hall stands 60 metres to the right, seen from the mirror: its far end is at z = -9."""
import sys,os,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../train',HERE+'/../ride',HERE+'/../crypt',HERE+'/../cellar']
import ride as RD,room
from ride import *
K.SIZE.update(quilt=(1,1),hem=(1,1),silk=(1.28,1.28),linen=(1.28,1.28),rug=(1.24,1.24),tin=(.64,.64),ivory=(1.28,1.28),ebony=(1.2,2.4),gem=(1,1));K.GREY.update(quilt=.12,hem=.5,silk=.07,linen=.45,rug=.08,tin=.34,ivory=.42,ebony=.03,gem=.1);U_=(.64,.64);FAR=60.
#: the four lanes: where they are on the keys, and where the souls come out. The path of a soul goes straight from SKULL to RING
LANE=[-.375,-.125,.125,.375];RING=(.955,-.470);SKULL=(2.085,-.985);KEYTOP=.90;KEYZ=(-.42,.12)
#: the mirror: half as wide, where the arch begins, its top, its sill
MIR=(.60,2.70,3.09,2.335);MZ=-1.10
def skull2(k,open_=.42):
    """a skull with its mouth wide open"""
    a=block_((-.46,-.48,-.50),(.46,.54,.46),.0135);skull_(a,(0,0,0),1.,False);b=block_((-.40,-.62,-.20),(.40,-.02,.46),.0135);b.on('bone')
    for i in(-1,1):b.rod([(i*.285,-.12,-.03),(i*.265,-.30,.02),(i*.185,-.405,.16),(0,-.440,.285)],[.036,.046,.052,.058],.02,.02)
    for i in range(8):
        w=(i-3.5)*.285;c,n=np.cos(w),np.sin(w)
        if i!=2:b.box((n*.150,-.385,.190+c*.125),(.0155,.030,.013),.009,.008,rot(0,0,-w))
    q=solid(a.rough(.004,.07,5),uv=.64,k=k);j=solid(b.rough(.003,.07,6),uv=.64,k=k);c,w=np.cos(open_),np.sin(open_);M=np.array([[1,0,0],[0,c,-w],[0,w,c]]);pv=np.array([0,-.10,-.06])*k;return merge([q,((j[0]-pv)@M.T+pv,j[1]@M.T,*j[2:])])
class Organ(Ride):
    def __init__(s,tex):
        s.name='organ';s.beads=[];s.mouths=[];s.P=np.zeros((3,5));s.q=dict(solids=[dict(a=[-900,900,900],b=[-899,901,901])],panels=[],water=[],moons=[]);s.parts={};s.extra=dict(flames=[],windows=[],webs=[],heads=[],bulbs=[],mirrors=[]);s.H=np.load(tex+'/wall.npy');s.H=s.H-s.H.mean();s.tex={k:np.load(f'{tex}/{k}.npy') for k in('brick','bones')}
    def damp(s,P,N):return np.clip(-.30-.34*sm(-.5,1.5,lump(P,2.2,1.,92)+.3*lump(P,.5,1.,93)),-1,1)
    def put_(s,mat,b,x=0,y=0,z=0,*r,**k):s.add(mat,put(b,x,y,z,*r,**k))
    def pipe(s,x,z,y0,h,r,mat='tin',mouth=.0,n=24):
        """a speaking pipe: a foot, a mouth, a body. It looks towards you"""
        f=.26+.7*r;s.mouths.append([round(float(v),3) for v in(x,y0+f+r*.2,z+r,h)]);t=R.uniform(-.12,.12);s.put_(mat,lathe([(r*.22,0),(r*.97,f-.02),(r*1.0,f),(r*1.0,f+.004),(r*.985,f+.010),(r*.985,h-.030),(r*1.05,h-.026),(r*1.07,h-.012),(r*1.05,h),(r*.95,h),(r*.93,h-.05)],n,U_,t,.4),x,y0,z);s.put_('black',lathe([(r*.94,h-.06),(0,h-.06)],n,U_,-1.),x,y0,z)
        w=r*1.16;s.put_('black',bend(block(w,r*.34,.006,.001,(6,1,1),0,0,-1.,.64),lambda p:np.c_[p[:,0],p[:,1],np.sqrt(np.maximum(1e-6,(r*1.006)**2-p[:,0]**2))+p[:,2]-r*.0]),x,y0+f+r*.20,z)
        # the lips: a pointed shield above the mouth, a round one below
        a=np.linspace(-1,1,15);c=lambda u:np.sqrt(np.maximum(1e-6,(r*1.01)**2-(u*w/2)**2));up=f+r*.37+r*1.5*(1-np.abs(a)**1.35);lo=f+r*.03-r*.62*np.sqrt(np.maximum(0,1-a*a))
        for q in(up,lo):s.put_(mat,rod(np.c_[a*w/2,q,c(a)],r*.045,6,tone=.2),x,y0,z)
        for o in(-1,1):s.put_(mat,rod([[o*w/2,f+r*.02,c(1)],[o*w/2,f+r*.38,c(1)]],r*.05,6,tone=.2),x,y0,z)
    def moulding(s,pts,l=((0,0,.026),(-.030,.012,.011),(.034,-.006,.014)),mat='gold',bead=.0,closed=False,step=.045):
        """gilded rods along an outline [(x, y), …]; every rod = (outwards, forward, thick)"""
        p=np.array(pts,float);d=np.gradient(p,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);n=np.c_[-d[:,1],d[:,0]]
        for o,f,r in l:q=p+n*o;s.add(mat,rod(np.c_[q,np.full(len(q),f)]+[0,0,s.mz],r,9,tone=R.uniform(-.1,.2),closed=closed))
        if bead:
            L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];t=np.arange(step/2,L[-1],step);b=lathe([(0,-1),(.72,-.70),(1,0),(.72,.70),(0,1)],8,U_,.3,.1)
            for v in t:x,y=np.interp(v,L,p[:,0]),np.interp(v,L,p[:,1]);m=np.array([np.interp(v,L,n[:,0]),np.interp(v,L,n[:,1])])*.017;s.add(mat,put(b,x+m[0],y+m[1],s.mz+.020,R.uniform(0,6),k=bead));s.beads.append([round(float(x+m[0]),4),round(float(y+m[1]),4),round(s.mz+.020,4)])
def slab(f,nu,nv,uv=(2.4,1.2),tone=-.3):
    """a sheet: f(u, v) gives points for u, v from 0 to 1"""
    v,u=np.meshgrid(np.linspace(0,1,nv+1),np.linspace(0,1,nu+1),indexing='ij');u=u.ravel();v=v.ravel();P=f(u,v);e=1e-3;N=unit(np.cross(f(u+e,v)-f(u-e,v),f(u,v+e)-f(u,v-e)));return P,N,(np.c_[P[:,2],P[:,1]] if np.ptp(P[:,0])<1e-6 else np.c_[P[:,0],P[:,1]+P[:,2]])/uv+R.random(2),np.full(len(P),tone),outward(P,N,grid(nu,nv))
def front(s):
    """everything in front of you"""
    a=np.array([0,RING[0],RING[1]]);b=np.array([0,SKULL[0],SKULL[1]]);d=(b-a)/np.linalg.norm(b-a);n=np.array([0,-d[2],d[1]]);L=np.linalg.norm(b-a);s.path=dict(a=a[1:].tolist(),b=b[1:].tolist())
    at=lambda x,t,o=0.:np.stack(np.broadcast_arrays(np.asarray(x,float),a[1]+d[1]*t+n[1]*o,a[2]+d[2]*t+n[2]*o),-1)
    # the board with four channels, from the keys up to the skulls
    w=.066;xs=[-.56]+[q for c in LANE for q in(c-w,c+w)]+[.56];t0,t1=-.03,L+.06
    for i in range(0,len(xs),2):
        x0,x1=xs[i],xs[i+1];s.add('oak',slab(lambda u,v,x0=x0,x1=x1:at(x0+(x1-x0)*u,t0+(t1-t0)*v,.0)+lump(at(x0+(x1-x0)*u,t0+(t1-t0)*v),.3,.0006,3)[:,None]*n,2,26,(1.2,2.4),R.uniform(-.45,-.2)))
    for c in LANE:
        g=np.linspace(0,np.pi,13);s.add('black',slab(lambda u,v,c=c:at(c-w*np.cos(u*np.pi),t0+(t1-t0)*v,-.055*np.sin(u*np.pi)),12,12,(.64,.64),-.9))
        for o in(-1,1):s.add('gold',rod(at(c+o*(w+.006),np.linspace(t0,t1,9),.004),.0085,8,tone=.15))
        for v in(.30,.62,.94):q=np.linspace(0,np.pi,11);s.add('gold',rod(np.stack([c-(w+.014)*np.cos(q),*(at(0,L*v,.0)[...,1:]+np.outer(np.sin(q),n[1:])*-.0+0).T],-1) if False else np.array([at(c-(w+.012)*np.cos(u),L*v,.012+.030*np.sin(u)*0)for u in q]),.0055,7,tone=.1))
        # the ring where a soul meets the key
        q=np.linspace(0,2*np.pi,29)[:-1];M=lambda r,o:np.array([at(c+r*np.cos(u),r*np.sin(u),o) for u in q])
        for r,o,k in((.083,.012,.011),(.097,.004,.006),(.069,.006,.005)):s.add('gold',rod(M(r,o),k,8,tone=.25,closed=True))
        for u in(.785,2.356,3.927,5.498):e=at(c+.083*np.cos(u),.083*np.sin(u),.024);s.add('gold',put(lathe([(0,-.006),(.008,-.004),(.010,.0),(.006,.006),(0,.008)],8,U_),*e))
    # rails across, with nails
    for t,h in((-.055,.05),(L+.075,.07)):
        q=at(0,t,.006);s.add('oak',put(block(1.18,h,.045,.008,(6,1,1),.002,.35,-.15,(2.4,1.2)),*q,0,-np.arctan2(-d[2],d[1])));s.add('gold',rod([[-.58,*at(0,t,.030)[1:]],[.58,*at(0,t,.030)[1:]]],.006,6))
    sk=skull2(.245);tilt=-np.arctan2(-d[2],d[1])*.45
    for i,c in enumerate(LANE):q=at(c,L+.040,.065);s.put_('skin',sk,q[0],q[1]+.065,q[2],0,tilt+.10,R.uniform(-.06,.06))
    # the key bed: cheeks, a rail in front, a strip of red felt
    for o in(-1,1):
        s.put_('oak',block(.095,.17,.69,.014,(1,2,5),.003,.35,-.25,(1.2,2.4)),o*.565,KEYTOP-.020,-.145);s.put_('gold',lathe([(0,0),(.042,0),(.046,.008),(.040,.016),(.022,.022),(.026,.036),(.034,.050),(.026,.066),(0,.072)],18,U_,.1),o*.565,KEYTOP+.062,.125)
        x=np.linspace(-.48,.18,12);s.add('gold',rod(np.c_[np.full(12,o*.520),np.full(12,KEYTOP+.062),x],.0065,7))
    s.put_('oak',block(1.24,.13,.07,.014,(6,1,1),.003,.35,-.3,(2.4,1.2)),0,KEYTOP-.085,.175);s.put_('red',block(1.03,.02,.035,.006,(5,1,1),0,0,-.2,(1.2,.6)),0,KEYTOP-.030,-.415);s.put_('black',block(1.06,.02,.63,.004,(4,1,2),0,0,-1.,2.4),0,KEYTOP-.13,-.145);s.put_('oak',block(1.34,.70,.10,.014,(6,3,1),.003,.3,-.5,(2.4,1.2)),0,KEYTOP-.50,.125)
    for x in(-.25,0,.25):
        b=bend(block(.088,.040,.236,.007,(3,1,6),.0005,.1,-.75,(1.2,2.4)),lambda p:np.c_[p[:,0]*(1-.10*sm(-.02,.02,p[:,1])),p[:,1]-.012*sm(.085,.118,p[:,2])*sm(-.02,.02,p[:,1]),p[:,2]]);s.put_('ebony',b,x,KEYTOP+.008,KEYZ[0]+.122);s.add('gold',rod([[x-.040,KEYTOP+.0275,KEYZ[0]+.012],[x+.040,KEYTOP+.0275,KEYZ[0]+.012]],.0035,6))
    kn=put(lathe([(0,0),(.020,.0),(.0245,.006),(.0225,.014),(.012,.0185),(0,.0195)],18,(1.28,1.28),.2),0,0,.07,0,1.5708);ks=put(lathe([(.009,-.03),(.009,.05),(.016,.055),(.0235,.064),(.021,.072),(0,.073)],14,(1.2,1.2),-.3),0,0,0,0,1.5708)
    for o in(-1,1):
        for i in range(5):
            for j in range(3):x=o*(1.24+.115*i) if i>0 else o*1.24;y=1.12+.135*j;s.put_('ivory',kn,x,y,-1.005+.02*((i*7+j*3)%3));s.put_('oak',ks,x,y,-1.005+.02*((i*7+j*3)%3))
    # the case: boards on both sides of the channels, up to the pipes
    for o in(-1,1):
        s.put_('oak',block(1.44,2.18,.06,.012,(6,8,1),.003,.3,-.45,(2.4,1.2)),o*1.30,1.09,-1.06);s.put_('oak',block(1.50,.16,.12,.014,(6,1,1),.002,.3,-.3,(2.4,1.2)),o*1.31,.08,-1.02);s.put_('oak',block(.10,1.60,.16,.014,(1,6,1),.003,.3,-.25,(1.2,2.4),True),o*.645,1.45,-.995)
        # panels with a pointed arch in every one of them, and knobs to pull
        for k in range(3):
            cx=o*(1.06+k*.42);s.mz=-1.022;q=np.linspace(0,1,13);h=.34;e=[(cx-.17,1.54),(cx-.17,1.54+h)]+[(cx-.17+.17*u,1.54+h+.15*np.sin(u*np.pi/2)**.8) for u in q[1:]]+[(cx+.17*u,1.54+h+.15*np.cos(u*np.pi/2)**.8) for u in q[1:]]+[(cx+.17,1.54),(cx-.17,1.54)];s.moulding(e,((0,0,.012),(-.022,.004,.006)))
    s.mz=MZ;w,sp,top,sill=MIR
    # the wall around the mirror
    for o in(-1,1):s.put_('oak',block(.155,.80,.05,.010,(1,3,1),.002,.3,-.35,(1.2,2.4),True),o*(w+.070),sill+.40,MZ-.02)
    s.put_('oak',block(1.52,.13,.10,.012,(6,1,1),.002,.3,-.25,(2.4,1.2)),0,sill-.075,MZ+.02)
    m=33;ua=np.linspace(-w,w,m);arc=sp+(top-sp)*np.sqrt(np.maximum(0,1-(ua/w)**2));f=lambda u,v:np.c_[-w-.15+(2*w+.3)*u,(lambda x,lo:lo+(3.34-lo)*v)(0,np.interp(-w-.15+(2*w+.3)*u,np.r_[-w-.16,-w-1e-4,ua,w+1e-4,w+.16],np.r_[sp,sp,arc,sp,sp])),np.full(len(u),MZ+.005)];s.add('oak',slab(f,44,3,(2.4,1.2),-.35))
    o_=[(-w,sill)]+[(-w,sill+(sp-sill)*i/5) for i in range(1,5)]+list(zip(ua,arc))+[(w,sp-(sp-sill)*i/5) for i in range(1,5)]+[(w,sill)];s.moulding(o_,bead=.0115);s.add('gold',rod([[-w-.03,sill,MZ+.01],[w+.03,sill,MZ+.01]],.020,9));s.add('gold',rod([[-w-.03,sill-.030,MZ+.02],[w+.03,sill-.030,MZ+.02]],.010,8))
    # the inside of the frame: it is a deep one
    P=np.array(o_);g=slab(lambda u,v:np.c_[np.interp(u,np.linspace(0,1,len(P)),P[:,0]),np.interp(u,np.linspace(0,1,len(P)),P[:,1]),MZ+.01-.10*v],len(P)*2,1,(.64,.64),-.5);n=g[1]*np.sign(((np.array([0,sp-.05,MZ])-g[0])*g[1]).sum(1))[:,None];s.add('gold',(g[0],n,g[2],g[3],outward(g[0],n,g[4])))
    # a skull with wings on top
    s.put_('gold',skull2(.15,.10),0,top+.075,MZ+.050,0,.12)
    for k in(-1,1):
        t=[(.05,.03),(.15,.13),(.29,.16),(.44,.09),(.52,.02)];s.add('gold',rod([(k*u,top+.055+v,MZ+.030) for u,v in t],[.014,.012,.010,.008,.004],7))
        for u,v in((.44,.02),(.33,-.015),(.21,-.01),(.10,-.015)):s.add('gold',rod([(k*.15,top+.185,MZ+.030),(k*(.15+u)/2,top+.055+(.13+v)/2+.025,MZ+.026),(k*u,top+.055+v,MZ+.030)],[.007,.006,.004],6))
        a=[(k*.05,top+.085),(k*.15,top+.185),(k*.29,top+.215),(k*.44,top+.145),(k*.44,top+.075),(k*.33,top+.04),(k*.21,top+.045),(k*.10,top+.04)];P_=np.array([[x,y,MZ+.024] for x,y in a]);N_=np.tile([0,0,1.],(len(a),1));s.add('gold',(P_,N_,P_[:,:2]/.64,np.full(len(a),-.5),outward(P_,N_,np.array([[0,i,i+1] for i in range(1,len(a)-1)]))))
    # the pipes: four that speak for the keys, and the rest of the family
    for x,h,r in((.845,1.10,.056),(.985,1.34,.063),(1.145,1.62,.071),(1.325,1.94,.079),(1.52,2.22,.086),(1.715,1.92,.078),(1.89,1.60,.070)):
        for o in(-1,1):s.pipe(o*x,-1.14-.02*(x>1.2),2.22,h*1.02,r,'tin' if x<1.45 else 'gold')
    for i in range(13):x=(i-6)*.116;s.pipe(x,-1.16-.03*(i%2),3.42,1.15+.85*(1-abs(i-6)/6)**.8,.049,'tin' if i%2 else 'gold')
    s.put_('oak',block(1.66,.10,.30,.014,(6,1,1),.002,.3,-.2,(2.4,1.2)),0,3.385,-1.10);s.add('gold',rod([[-.83,3.44,-.955],[.83,3.44,-.955]],.012,8))
    for i in range(20):
        x=(i-9.5)*.205
        if abs(x)>1.0:s.pipe(x,-1.44,2.30,2.1+1.0*np.sin(i*1.3)**2,.080,'gold' if i%3 else 'tin')
    for o in(-1,1):s.put_('oak',block(1.34,.11,.30,.014,(6,1,1),.002,.3,-.2,(2.4,1.2)),o*1.43,2.195,-1.08);s.add('gold',rod([[o*.77,2.255,-.935],[o*2.08,2.255,-.935]],.012,8));s.put_('oak',block(.20,3.9,.24,.016,(1,12,1),.003,.3,-.3,(1.2,2.4),True),o*2.12,2.0,-1.08)
    # candles: on the cheeks, beside the channels, on arms
    for o in(-1,1):
        s.light_(o*.565,KEYTOP+.066,-.36,.10,3.4)
        bx,by,bz=o*.765,1.43,-.84;s.put_('gold',lathe([(0,0),(.034,.0),(.040,.008),(.030,.016),(.016,.024),(0,.026)],16,U_,.1),bx,1.30,-1.028,0,1.5708)
        for dx,dz,h in((.0,.03,.15),(.078,-.02,.11),(-.078,-.02,.12)):q=np.linspace(0,1,9);s.add('gold',rod(np.c_[bx+dx*sm(.15,1,q),1.30-.045*np.sin(q*np.pi)+(by-.012-1.30)*q**2.2,-1.01+(bz+dz+1.01)*np.sin(q*np.pi/2)],[.011,.011,.010,.010,.009,.009,.008,.008,.008],8));s.light_(bx+dx,by,bz+dz,h,4.2)
        s.light_(o*1.43,2.255,-.965,.16,5.2);s.light_(o*1.02,2.255,-.955,.12,4.2)
    for o in(-1,1):
        x,z=o*2.78,-1.18;s.put_('iron',lathe([(0,0),(.22,0),(.22,.022),(.06,.055),(.024,.13),(.020,.9),(.034,.95),(.020,1.0),(.018,1.58),(.055,1.61),(0,1.62)],14,U_),x,0,z)
        for a in range(5):
            w=a*1.2566+.3;q=0 if a==0 else .19
            if q:s.add('iron',rod([[x,1.46,z],[x+np.cos(w)*.11,1.42,z+np.sin(w)*.11],[x+np.cos(w)*q,1.58,z+np.sin(w)*q]],.010,6))
            s.light_(x+np.cos(w)*q,1.61 if not q else 1.57,z+np.sin(w)*q,R.uniform(.10,.18),2.0)
    # behind it all: the wall of the house
    for x0,x1,y0,y1 in((-5,-1,-.2,6.4),(1,5,-.2,6.4),(-1,1,-.2,2.0),(-1,1,3.85,6.4)):s.add('wall',slab(lambda u,v:np.c_[x0+(x1-x0)*u,y0+(y1-y0)*v,np.full(len(u),-1.95)],int((x1-x0)*4),int((y1-y0)*4),(5.6,2.8),-.5));turn=lambda g,n:(lambda N:(g[0],N,g[2],g[3],outward(g[0],N,g[4])))(g[1]*np.sign((g[1]*n).sum(1))[:,None]);s.add('floor',turn(slab(lambda u,v:np.c_[-3.6+7.2*u,np.zeros(len(u)),-2+5.3*v],30,22,(3.2,3.2),-.4),np.array([0,1.,0])))
    # a bench, and wood for your feet
    s.put_('oak',block(1.15,.06,.36,.014,(5,1,2),.003,.35,-.2,(2.4,1.2)),0,.57,1.12);s.put_('red',block(1.02,.05,.30,.022,(8,1,3),.002,0,-.1),0,.615,1.12)
    for o in(-1,1):s.put_('oak',block(.06,.54,.30,.012,(1,3,2),.003,.35,-.3,(1.2,2.4),True),o*.50,.27,1.12)
    s.put_('oak',block(.96,.07,.05,.01,(4,1,1),.002,.3,-.35,(2.4,1.2)),0,.20,1.12)
    for i in range(15):x=(i-7)*.078;s.put_('ebony' if i%7 in(1,3,6) else 'oak',block(.050,.035,.62 if i%7 not in(1,3,6) else .40,.008,(1,1,4),.001,.3,-.2,(1.2,2.4)),x,.10+(.03 if i%7 in(1,3,6) else 0),.28 if i%7 not in(1,3,6) else .12,0,.05)
    s.put_('oak',block(1.34,.16,.10,.012,(5,1,1),.002,.3,-.4,(2.4,1.2)),0,.08,-.06)
    # the room you sit in, for whoever looks in at the door: two walls, and beams overhead
    for o in(-1,1):s.add('wall',turn(slab(lambda u,v:np.c_[np.full(len(u),o*3.5),5.7*v,-1.95+5.2*u],22,24,(5.6,2.8),-.45),np.array([-o,0,0.])))
    s.add('oak',turn(slab(lambda u,v:np.c_[-3.6+7.2*u,np.full(len(u),5.6),-2+5.3*v],16,12,(2.4,1.2),-.7),np.array([0,-1.,0])))
    for z in(-1.0,.5,2.0):s.put_('oak',board(7.,.28,.24,.02,.008,10,-.35),0,5.40,z)
    s.put_('rug',put(block(2.4,.02,1.7,.006,(8,1,6),.002,0,-.1),0,0,0),0,.012,1.55)
def quilt(f,lu,lv,step=.022,deep=.020,d=.125):
    """padding with buttons: f(u, v) gives a point and which way is out, for u, v in metres"""
    U=np.linspace(0,lu,max(4,int(lu/step)));V_=np.linspace(0,lv,max(4,int(lv/step)));v,u=np.meshgrid(V_,U,indexing='ij');u=u.ravel();v=v.ravel();h=lambda u,v:deep*np.sqrt(np.abs(np.sin(np.pi*(u+v)/d/1.4142)*np.sin(np.pi*(u-v)/d/1.4142)))*sm(0,.02,v)*sm(0,.02,lv-v);g=lambda u,v:(lambda q:q[0]+q[1]*h(u,v)[:,None])(f(u,v));e=2e-3;P=g(u,v);N=unit(np.cross(g(u+e,v)-g(u-e,v),g(u,v+e)-g(u,v-e)));n=f(u,v)[1];N=N*np.sign((N*n).sum(1))[:,None];return P,N,np.c_[u,v]/1.28+R.random(2),-.55+.5*h(u,v)/deep,outward(P,N,grid(len(U)-1,len(V_)-1))
#: the bed: where the heels are, how much the head is higher
BED=dict(z=-7.05,y=.63,tilt=.30,l=2.08)
def coffin(s):
    """it stands on two trestles, with its head higher than its feet"""
    L=BED['l'];D=.40;O=np.array([(-.235,0),(.235,0),(.405,1.50),(.275,L),(-.275,L),(-.405,1.50)],float);to=lambda q,x=0,y=0,z=0:put((q[0]+[x,y,z],*q[1:]),0,BED['y'],BED['z'],0,BED['tilt']);box=lambda m,b:s.add(m,to(b))
    half=lambda q:np.interp(q,[0,1.50,L],[.235,.405,.275])
    for i in range(6):
        p,q=O[i],O[(i+1)%6];e=q-p;l=np.linalg.norm(e);e/=l;n=np.array([e[1],-e[0]]);c=(p+q)/2;ry=np.arctan2(e[1],e[0]);M=lambda b,h,o=0.,c=c,n=n,ry=ry:put(b,c[0]+n[0]*o,h,-(c[1]+n[1]*o),ry)
        box('oak',M(block(l+.012,D,.030,.005,(max(2,int(l/.3)),3,1),.0015,.3,-.45,(2.4,1.2)),D/2,-.015));box('oak',M(block(l+.040,.035,.050,.008,(max(2,int(l/.3)),1,1),.001,.3,-.3,(2.4,1.2)),D+.010,-.010));box('oak',M(block(l+.030,.055,.046,.010,(max(2,int(l/.3)),1,1),.001,.3,-.35,(2.4,1.2)),.030,-.002))
        for h,r in((D+.032,.0075),(.072,.006)):x=np.array([[p[0]+n[0]*.012,h,-(p[1]+n[1]*.012)],[q[0]+n[0]*.012,h,-(q[1]+n[1]*.012)]]);box('gold',rod(x,r,7))
        # the inside
        m=-n;f=lambda u,v,p=p,e=e,m=m:(np.c_[p[0]+e[0]*u+m[0]*.030,.03+v,-(p[1]+e[1]*u+m[1]*.030)],np.tile([m[0],0,-m[1]],(len(u),1)));box('silk',quilt(f,l,D-.035))
        if i in(1,2,4,5) and l>1:
            for k in(.25,.75) if l>1 else ():
                a=p+e*l*k;h=D*.56
                for o in(-.11,.11):w=a+e*o;box('gold',put(lathe([(0,0),(.026,0),(.030,.006),(.018,.012),(.010,.030),(0,.034)],14,U_),w[0],h,-w[1],np.arctan2(n[0],-n[1]),1.5708))
                t=np.linspace(0,np.pi,11);q3=[[*(a+e*(-np.cos(u)*.11)+n*(.030+.022*np.sin(u))),h-.055*np.sin(u)] for u in t];box('gold',rod(np.array([[x[0],x[2],-x[1]] for x in q3]),.0085,8))
    g=lambda u,v:(np.c_[(v/.81*2-1)*(half(u)-.030),np.full(len(u),.040),-u],np.tile([0,1.,0],(len(u),1)));box('silk',quilt(g,L,.81));P=np.array([[x*.99,.004,-y] for x,y in O]);box('oak',(P,np.tile([0,-1.,0],(6,1)),P[:,[0,2]]/2.4,np.full(6,-.8),outward(P,np.tile([0,-1.,0],(6,1)),np.array([[0,i,i+1] for i in range(1,5)]))))
    # a cushion
    u,v=np.meshgrid(np.linspace(0,2*np.pi,41),np.linspace(0,np.pi,21),indexing='ij');sg=lambda x,p:np.sign(x)*np.abs(x)**p;f=lambda u,v:np.c_[.215*sg(np.cos(u),.6)*sg(np.sin(v),.5),.105+.060*np.cos(v)-.018*np.exp(-((np.cos(u)*np.sin(v))**2+(np.sin(u)*np.sin(v))**2)*5)*(np.cos(v)>0),-L+.235+.145*sg(np.sin(u),.6)*sg(np.sin(v),.5)];u=u.ravel();v=v.ravel();P=f(u,v);N=unit(np.c_[sg(np.cos(u),1.4)*sg(np.sin(v),1.5)/.215,np.cos(v)/.060,sg(np.sin(u),1.4)*sg(np.sin(v),1.5)/.145]+1e-9);box('linen',(P,N,np.c_[u,v]/3,np.full(len(P),.1),outward(P,N,grid(20,40))))
    # a quilt over whoever lies there, and the sheet folded over its edge
    body=lambda x,d:(.150+.105*np.exp(-((d-.15)/.085)**2)+.055*sm(.62,.98,d)-.018*np.exp(-((d-.55)/.16)**2))*np.exp(-(np.abs(x)/(.150+.085*sm(.3,1.0,d)))**3.2)-.026*np.exp(-(x/.035)**2)*sm(.95,.55,d)*sm(.1,.3,d)
    def over(m,d0,d1,lift,nu,nv,tone,seed):
        v,u=np.meshgrid(np.linspace(0,1,nv+1),np.linspace(-1,1,nu+1),indexing='ij');u=u.ravel();v=v.ravel();w=lambda d:half(d)-.034;e=1e-3
        def g(u,v):
            d=d0+(d1-d0)*v;x=u*w(d);y=.085+lift+body(x,d);q=np.c_[x,y,-d];fold=.010*np.sin(u*5.1+v*9+seed)*np.sin(v*11.3+u*3.+seed*2)+lump(np.c_[x,y*0,-d],.20,.010,seed);q[:,1]+=fold*sm(1.,.86,np.abs(u))+.035*sm(.80,1.,np.abs(u));return q
        P=g(u,v);N=unit(np.cross(g(u+e,v)-g(u-e,v),g(u,v-e)-g(u,v+e)));N=N*np.where(N[:,1]<0,-1,1)[:,None];I=outward(P,N,grid(nu,nv));box(m,(P,N,np.c_[u*.5+.5,v],np.full(len(P),tone),I))
        # its edges have a thickness
        for a in(0,1):
            U=np.linspace(-1,1,nu+1);q=g(U,np.full(nu+1,float(a)));b=q-[0,.030,0];P2=np.r_[q,b];n=np.tile([0,0,1. if a==0 else -1.],(len(P2),1));box(m,(P2,n,np.c_[np.r_[U,U]*.5+.5,np.r_[np.full(nu+1,a),np.full(nu+1,a)]],np.full(len(P2),tone-.2),outward(P2,n,grid(nu,1))))
    over('quilt',.07,1.13,0.,46,70,-.05,1);over('hem',1.085,1.215,.016,46,12,.1,2)
    # two trestles
    for d in(.34,1.74):
        y=BED['y']+d*np.sin(BED['tilt'])-.012;z=BED['z']-d*np.cos(BED['tilt'])+.0
        for o in(-1,1):s.beam([o*.50,.32,z+.16],[o*.24,y,z],.055,.055,'black');s.beam([o*.50,.32,z-.16],[o*.24,y,z],.055,.055,'black')
        s.put_('black',block(1.06,.07,.08,.01,(4,1,1),.002,.3,-.3,(2.4,1.2)),0,y-.020,z,0,BED['tilt'])
    # the lid leans against the wall, with a bat on it
    a=[(-.235,0),(.235,0),(.405,1.50),(.275,L),(-.275,L),(-.405,1.50)];K_=lambda q:put(put(q,0,0,0,0,-.13),-1.72,.33,-9.28,.16)
    for z,k,h in((0,1.,.022),(.022,.90,.018),(.040,.70,.014)):
        P=np.array([[x*k,y*k+(1-k)*.95,z+h] for x,y in a]);n=6;N=np.tile([0,0,1.],(6,1));s.add('oak',K_((P,N,P[:,[1,0]]/[2.4,1.2],np.full(6,-.35-.1*(k<1)),outward(P,N,np.array([[0,i,i+1] for i in range(1,5)])))))
        for i in range(6):
            p,q=P[i],P[(i+1)%6];e=unit((q-p)[None])[0];m=np.array([e[1],-e[0],0]);Q=np.array([p,q,q-[0,0,h+(.002 if z else 0)],p-[0,0,h+(.002 if z else 0)]]);s.add('oak',K_((Q,np.tile(m,(4,1)),np.c_[[0,1,1,0],[0,0,.03,.03]],np.full(4,-.4),outward(Q,np.tile(m,(4,1)),np.array([[0,1,2],[0,2,3]])))));s.add('gold',K_(rod(np.array([p,q]),.006,6))) if k==.90 else None
    w=[(0,.03),(.05,.10),(.03,.02),(.10,.06),(.20,.13),(.27,.06),(.20,.045),(.16,-.02),(.10,.015),(.05,-.06),(0,-.10)];w=w+[(-x,y) for x,y in w[::-1][1:-1]];P=np.array([[x*1.05,1.42+y*1.05,.062] for x,y in w]);c=np.array([[0,1.42,.062]]);P=np.r_[c,P];N=np.tile([0,0,1.],(len(P),1));m=len(P)-1;s.add('gold',K_((P,N,P[:,:2]/.64,np.full(len(P),.1),outward(P,N,np.array([[0,1+i,1+(i+1)%m] for i in range(m)])))))
def keys(s):
    o=moving(s)
    for i,c in enumerate(LANE):
        for m in('ivory','oak','gold'):K.SIZE[f'{m}{i}']=K.SIZE.get(m,(1.2,2.4));K.GREY[f'{m}{i}']=K.GREY[m];s.put_(f'{m}{i}',o['key-'+m][1],c,KEYTOP,KEYZ[0])
def hall(s):
    """what you see in the mirror: benches on both sides, and at the far end somebody's bed. z = 0 is the mirror"""
    w,h,l=2.9,4.6,9.6;face=lambda g,n:(lambda N:(g[0],N,g[2],g[3],outward(g[0],N,g[4])))(g[1]*np.sign((g[1]*n).sum(1))[:,None]);sheet=lambda m,f,nu,nv,uv,n,t=-.45:s.add(m,face(slab(f,nu,nv,uv,t),np.array(n,float)))
    for o in(-1,1):sheet('wall',lambda u,v:np.c_[np.full(len(u),o*w),h*v,1.5-(l+1.5)*u],74,30,(5.6,2.8),[-o,0,0])
    a=.62;sp,top,sill=2.55,3.75,1.45;arc=lambda x:sp+(top-sp)*np.sqrt(np.maximum(0,1-(x/a)**2))**.85;back=lambda x0,x1,lo,hi,nu,nv:sheet('wall',lambda u,v:(lambda x:np.c_[x,(lambda q:q+(hi-q)*v)(lo(x) if callable(lo) else np.full(len(x),lo)),np.full(len(x),-l)])(x0+(x1-x0)*u),nu,nv,(5.6,2.8),[0,0,1])
    back(-w,-a,0,h,16,32);back(a,w,0,h,16,32);back(-a,a,0,sill,10,12);back(-a,a,arc,h,26,8)
    sheet('floor',lambda u,v:np.c_[-w+2*w*u,np.zeros(len(u)),1.5-(l+1.5)*v],36,70,(3.2,3.2),[0,1,0],-.4)
    # the carpet runs up the two steps
    c=np.array([(1.4,.012),(-6.21,.012),(-6.248,.030),(-6.256,.150),(-6.285,.180),(-6.77,.176),(-6.806,.194),(-6.815,.310),(-6.845,.340),(-7.3,.336)]);q=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];g=slab(lambda u,v:np.c_[-.62+1.24*u,np.interp(v*q[-1],q,c[:,1]),np.interp(v*q[-1],q,c[:,0])],10,150,(1,1),-.1);v=np.tile(np.linspace(0,1,151)[:,None],(1,11)).ravel();u=np.tile(np.linspace(0,1,11),151);s.add('rug',face((g[0],g[1],np.c_[u,v*q[-1]/1.24],g[3],g[4]),np.array([0,1,.3])))
    for i in range(5):
        z=-.9-i*1.12
        for o in(-1,1):
            s.put_('oak',board(1.85,.30,.045,.01,.004,5,R.uniform(-.5,-.2)),o*1.78,.44,z,0,1.5708);s.put_('oak',board(1.85,.52,.04,.01,.004,5,R.uniform(-.5,-.2)),o*1.78,.72,z+.16,0,-.10)
            for x in(.86,2.68):s.put_('oak',block(.06,.98,.44,.018,(1,3,2),.003,.35,R.uniform(-.4,-.15),(1.2,2.4),True),o*x,.49,z+.05);s.put_('oak',lathe([(0,0),(.05,0),(.055,.02),(.03,.04),(.045,.07),(.05,.095),(.03,.12),(0,.13)],12,(1.2,1.2),-.2),o*x,.98,z+.05)
            if i%2==(o>0):s.light_(o*.86,1.11,z+.05,.12,4.4)
    s.put_('trim',block(4.6,.16,3.32,.02,(10,1,7),.005,.5,-.2),0,.08,-l+1.66);s.put_('trim',block(3.7,.16,2.76,.02,(8,1,6),.005,.5,-.2),0,.24,-l+1.38)
    coffin(s)
    for o in(-1,1):
        for z in(-7.55,):
            x=o*1.18;s.put_('iron',lathe([(0,0),(.17,0),(.17,.02),(.05,.05),(.022,.12),(.018,1.0),(.03,1.05),(.018,1.10),(.016,1.48),(.05,1.51),(0,1.52)],12,U_),x,.32,z)
            for a_ in range(3):t=a_*2.0944+.5;s.add('iron',rod([[x,1.64,z],[x+np.cos(t)*.09,1.60,z+np.sin(t)*.09],[x+np.cos(t)*.16,1.78,z+np.sin(t)*.16]],.009,6));s.light_(x+np.cos(t)*.16,1.77,z+np.sin(t)*.16,.13,3.4)
    # pillars, beams and braces
    for i in range(5):
        z=-.4-i*2.1;s.put_('oak',board(2*w,.26,.22,.02,.008,10,-.3),0,h-.55,z)
        for o in(-1,1):s.put_('oak',board(1.35,.16,.14,.016,.006,4,-.3),o*(w-.45),h-1.05,z,0,0,-o*.80);s.column(o*(w-.05),z,.135,0,h-1.42,.34,.34,(),-.2,14)
    sheet('oak',lambda u,v:np.c_[-w+2*w*u,np.full(len(u),h),1.5-(l+1.5)*v],16,24,(2.4,1.2),[0,-1,0],-.7)
    t=np.linspace(0,np.pi,25);x=-a*np.cos(t);c=np.r_[[[-a,sill]],np.c_[x,arc(x)],[[a,sill]]]
    with s.at(0,0,-l+.02):s.arch(0,c,-.05,.24,.20,.30,True,.08,edge=False)
    s.put_('trim',block(1.9,.13,.30,.02,(4,1,1),.005,.5,-.1),0,1.40,-l+.08);s.glass=dict(a=a,sill=sill,sp=sp,top=top,z=-l-.05)
def moving(s):
    """what moves: the keys, the knobs, the lid of the bed"""
    o={};w=.243;z0,z1=KEYZ;L=z1-z0
    # a key: its hinge is at 0, 0, 0, at the back; the top is at y = 0
    top=[bend(block(w-.008,.014,L,.006,(3,1,10),.0006,.15,.25,1.28),lambda p:np.c_[p[:,0],p[:,1]-.0035*np.cos(np.clip(p[:,0]/(w/2),-1,1)*np.pi)-.010*sm(L/2-.05,L/2,p[:,2])**2,p[:,2]])];o['key-ivory']=('ivory',merge([put(q,0,-.007,L/2) for q in top]));o['key-oak']=('oak',merge([put(block(w-.014,.060,L-.012,.006,(2,1,4),.001,.2,-.35,(1.2,2.4)),0,-.046,L/2-.004)]))
    g=[rod(np.array([[(w/2-.030)*np.cos(t),.0022,L-.085+.045*np.sin(t)] for t in np.linspace(0,2*np.pi,29)[:-1]]),.0042,7,tone=.2,closed=True)];o['key-gold']=('gold',merge(g));
    a=np.linspace(0,2*np.pi,33)[:-1];r=np.linspace(0,1,7);P=[[0,.0062,L-.085]]+[[(w/2-.036)*k*np.cos(t),.0062*(1-k**2.4),L-.085+.040*k*np.sin(t)] for k in r[1:] for t in a];I=[[0,1+(i+1)%32,1+i] for i in range(32)]+[[1+32*j+i,1+32*j+(i+1)%32,1+32*(j+1)+i] for j in range(5) for i in range(32)]+[[1+32*j+(i+1)%32,1+32*(j+1)+(i+1)%32,1+32*(j+1)+i] for j in range(5) for i in range(32)];P=np.array(P);N=unit(np.c_[P[:,0]/(w/2-.036)**2*.0062*2,np.ones(len(P)),(P[:,2]-L+.085)/.040**2*.0062*2]);o['key-gem']=('gem',(P,N,np.c_[P[:,0]/(w/2-.036),(P[:,2]-L+.085)/.040]*.5+.5,np.zeros(len(P)),outward(P,N,np.array(I))))
    return o
def build(tex):
    s=Organ(tex);s.still=True;front(s);keys(s)
    with s.at(FAR,0,0):hall(s)
    s.q['moons']=[{'from':[FAR+1.3,11.9,-17.9],'to':[FAR-.1,.9,-8.1],'w':.2,'i':56.}]
    s.cells=[['front',[-9,-9,-9],[9,9,9]],['hall',[FAR-20,-9,-20],[FAR+20,20,9]]];fl=s.extra['flames'];s.extra={'front':[f for f in fl if f[0]<30],'hall':[[round(f[0]-FAR,4),*f[1:]] for f in fl if f[0]>30],'far':FAR,'lane':LANE,'path':s.path,'keyz':KEYZ,'keytop':KEYTOP,'mirror':[*MIR,MZ],'glass':s.glass,'bed':BED,'beads':s.beads,'pipes':sorted(s.mouths[:14],key=lambda p:-p[3]),'eyes':[[o*.15*.165,MIR[2]+.075+.15*.055,MZ+.050+.15*.40] for o in(-1,1)],'windows':[],'flames':fl};return s
if __name__=='__main__':
    tex,dir=sys.argv[1:3];s=build(tex)
    if len(sys.argv)>3 and sys.argv[3]=='dry':print({k:sum(len(q[4]) for q in v) for k,v in s.parts.items()});sys.exit()
    import train as TR;rays=int(sys.argv[3]) if len(sys.argv)>3 else 128;room.moving=moving;s.light=lambda rays=rays,f=s.light:f(rays);room.out(s,dir);f=dir+'/parts/parts.json';J=json.load(open(f));[J['extra'].pop(k) for k in('flames','windows')]
    T={'skin':26000,'gold':90000,'tin':60000,'oak':60000,'wax':16000,'iron':12000,'black':12000,'wall':16000,'silk':16000}
    J['parts']=[p for p in J['parts'] if p['name'] not in('key-ivory','key-oak','key-gold','knob','knob-oak')]
    for p in J['parts']:
        p['mat']=p['mat'].rstrip('0123')
        if p['name'] in T:p.update(tris=T[p['name']],err=.012)
    json.dump(J,open(f,'w'))
