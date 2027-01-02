"""python nursery.py texdir outdir [rays] : the nursery with the big doll's house, and the light of every candle and of the moon.
In metres. You kneel at 0, 0 with your eyes at 1.02 and look towards -z, where the doll's house stands. The dolls come from the left (-x), from the right (+x) and from behind (+z)."""
import sys,os,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE]+[HERE+'/../'+d for d in('organ','train','ride','crypt','cellar')]
import room as OLD
from organ import *
K.SIZE.update(paper=(1,1),rooms=(1,1),cream=(2.4,1.2),white=(1.28,1.28),sheet=(1.28,1.28),velvet=(1.28,1.28),rug=(1,1),facade=(1.2,.6),shingle=(1.2,.6),plank=(.60,.30),dark=(2.4,1.2),toy=(1.2,.6),toyblue=(1.2,.6),toygold=(.64,.64),globe=(1,1),horse=(1.28,1.28))
K.GREY.update(paper=.16,rooms=.34,cream=.26,white=.50,sheet=.46,velvet=.07,rug=.10,facade=.18,shingle=.06,plank=.17,dark=.04,toy=.10,toyblue=.09,toygold=.3,globe=.6,horse=.40)
W_,Z0,Z1,H_,WA=2.5,-1.95,2.65,2.6,.95          # half as wide, front wall, back wall, height, height of the boards
WIN=dict(z=-.15,w=1.20,y=1.05,h=1.25)           # the window on the left
DOOR=dict(x=1.02,w=.90,h=2.02)                  # the door behind you
HX,HZ,HB=.55,-1.35,-1.71                        # the doll's house: half as wide, its front, its back
FL=[.062,.322,.582];TOPF=.842;RH=.243;WALL=.016 # its floors, the attic, how high a room is
MINI=dict(k=1/12.,y=.930,z=-1.532,tilt=.42)     # the nursery in the attic of the doll's house
CANDLE=[(-.82,.205,-.92),(.80,.170,-1.00),(-1.62,.735,2.30)]
up=lambda g,n:(lambda N:(g[0],N,g[2],g[3],outward(g[0],N,g[4])))(g[1]*np.where((g[1]*np.array(n,float)).sum(1)<0,-1,1)[:,None])
class Nursery(Organ):
    def __init__(s,tex):Organ.__init__(s,tex);s.name='nursery'
    def damp(s,P,N):return np.clip(-.05-.30*sm(-.3,1.4,lump(P,1.9,1.,92)+.3*lump(P,.5,1.,93)),-1,1)
    def sheet(s,m,f,nu,nv,uv,n,t=-.25):s.add(m,up(slab(f,nu,nv,uv,t),n))
    def bar(s,m,a,b,w,h,r=.006,t=None,ry=0):
        """a straight piece of wood from a to b"""
        a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);d/=L;yaw=np.arctan2(-d[2],d[0]);pit=np.arcsin(np.clip(d[1],-1,1));s.add(m,put(put(block(L,h,w,r,(max(1,round(L/.3)),1,1),.0008,.2,R.uniform(-.25,.1) if t is None else t,(1.2,.6)),0,0,0,0,0,pit),*((a+b)/2),yaw))
def walls(s):
    # floor boards
    z=Z0
    while z<Z1-.01:
        w=min(R.uniform(.16,.20),Z1-z);x=-W_-R.uniform(0,1.5)
        while x<W_:l=R.uniform(1.6,2.6);a,b=max(x,-W_),min(x+l,W_);x+=l;(b-a>.03) and s.put_('oak',board(b-a-.003,w-.003,.03,.003,.0015,max(1,int((b-a)/.35)),R.uniform(-.42,.02)),(a+b)/2,-.015,z+w/2,0,-1.5708)
        z+=w
    # the walls: paper above, boards below
    P=lambda m,ax,c,a,b,y0,y1,n,t=-.22:s.sheet(m,(lambda u,v:np.c_[np.full(len(u),c),y0+(y1-y0)*v,a+(b-a)*u]) if ax==0 else (lambda u,v:np.c_[a+(b-a)*u,y0+(y1-y0)*v,np.full(len(u),c)]),max(2,int(abs(b-a)/.11)),max(2,int((y1-y0)/.11)),(1,1),n,t)
    wz0,wz1,wy0,wy1=WIN['z']-WIN['w']/2,WIN['z']+WIN['w']/2,WIN['y'],WIN['y']+WIN['h'];P('paper',0,-W_,Z0,wz0,WA,H_,[1,0,0]);P('paper',0,-W_,wz1,Z1,WA,H_,[1,0,0]);P('paper',0,-W_,wz0,wz1,wy1,H_,[1,0,0]);P('paper',0,-W_,wz0,wz1,WA,wy0,[1,0,0]);P('paper',0,W_,Z0,Z1,WA,H_,[-1,0,0]);P('paper',2,Z0,-W_,W_,WA,H_,[0,0,1]);dx0,dx1=DOOR['x']-DOOR['w']/2,DOOR['x']+DOOR['w']/2;P('paper',2,Z1,-W_,dx0,WA,H_,[0,0,-1]);P('paper',2,Z1,dx1,W_,WA,H_,[0,0,-1]);P('paper',2,Z1,dx0,dx1,DOOR['h'],H_,[0,0,-1])
    s.sheet('white',lambda u,v:np.c_[-W_+2*W_*u,np.full(len(u),H_),Z0+(Z1-Z0)*v],40,36,(1.28,1.28),[0,-1,0],-.35)
    def boards(ax,c,a,b,g):
        n=int(round(abs(b-a)/.125));w=(b-a)/n
        for i in range(n):
            q=a+w*(i+.5);t=R.uniform(-.30,-.02);o=bend(block(abs(w)-.004,WA-.10,.016,.005,(1,4,1),.0006,.2,t,(1.2,2.4),True),lambda p:p);s.put_('cream',o,*((c+g*.006,.08+(WA-.10)/2,q) if ax==0 else (q,.08+(WA-.10)/2,c+g*.006)),(0 if ax==2 else 1.5708)*1.+(0 if g>0 else 3.14159))
        A=(lambda q:(c+g*.018,q)) if ax==0 else (lambda q:(q,c+g*.018))
        for y,h,d in((.075,.15,.030),(WA,.05,.046),(WA-.055,.05,.022)):p,q=A(a),A(b);s.bar('white',(p[0],y,p[1]),(q[0],y,q[1]),d*2 if ax else d*2,h,.008)
    boards(0,-W_,Z0,Z1,1);boards(0,W_,Z0,Z1,-1);boards(2,Z0,-W_,W_,1);boards(2,Z1,-W_,dx0,-1);boards(2,Z1,dx1,W_,-1)
    for a,b in(((-W_,Z0),(W_,Z0)),((-W_,Z1),(W_,Z1)),((-W_,Z0),(-W_,Z1)),((W_,Z0),(W_,Z1))):s.bar('white',(a[0],H_-.05,a[1]),(b[0],H_-.05,b[1]),.13,.07,.02);s.bar('white',(a[0],H_-.11,a[1]),(b[0],H_-.11,b[1]),.06,.06,.015)
    # the window, with curtains
    x=-W_;zc,yc=WIN['z'],(wy0+wy1)/2;f=lambda a,b,w=.05,h=.05,d=0.:s.bar('white',(x+d,*a),(x+d,*b),h,w,.006,-.1)
    for z in(wz0,wz1):s.bar('white',(x-.05,wy0,z),(x-.05,wy1,z),.05,.16,.006);s.put_('white',block(.11,wy1-wy0+.2,.035,.006,(1,4,1),.0006,.2,-.1,(.64,.64)),x+.016,yc,z+(.05 if z>zc else -.05),1.5708)
    for y in(wy0,wy1):s.bar('white',(x-.05,y,wz0),(x-.05,y,wz1),.16,.05);s.put_('white',block(wz1-wz0+.26,.11,.04,.006,(5,1,1),.0006,.2,-.1,(.64,.64)),x+.018,y+(.05 if y>yc else -.05),zc,1.5708)
    s.put_('white',block(wz1-wz0+.30,.035,.16,.008,(5,1,1),.0006,.2,-.05,(.64,.64)),x+.06,wy0-.01,zc,1.5708)
    for z in(zc-.20,zc+.20):s.bar('white',(x-.07,wy0,z),(x-.07,wy1,z),.030,.022,.004)
    for y in(wy0+.42,wy0+.84):s.bar('white',(x-.07,y,wz0),(x-.07,y,wz1),.022,.030,.004)
    s.bar('dark',(x+.10,wy1+.20,wz0-.35),(x+.10,wy1+.20,wz1+.35),.03,.03,.012)
    for o in(-1,1):
        s.put_('gold',lathe([(0,0),(.03,.01),(.035,.03),(.015,.05),(0,.055)],12,U_),x+.10,wy1+.20,zc+o*(WIN['w']/2+.35),0 if o>0 else 3.14159,1.5708);e=zc+o*(WIN['w']/2+.10)
        def cur(u,v,o=o,e=e):
            tie=np.exp(-((v-.42)/.16)**2);w=(.36-.20*tie)*(1+.10*(1-v));z=e+o*(-.10+u*w+.03*tie)+0*v;z=z+o*.0;d=.045*np.sin(u*26+1.2*np.sin(v*4+o))*(1-.45*tie)*(.55+.45*(1-v));return np.c_[x+.105+d,wy1+.21-(wy1+.21-.10)*(1-v)*1.0,z]
        for q in(1,-1):g=up(slab(cur,64,26,(.64,.64),-.2),[q,0,0]);s.add('sheet',(g[0]+g[1]*.002,*g[1:]))
        s.add('velvet',rod([[x+.10+.075*np.cos(t),wy1+.21-(1-.42)*(wy1+.11),e+o*(-.03+.10*np.sin(t)*1.0+.05)] for t in np.linspace(0,6.283,18)[:-1]],.016,8,closed=True))
    # the door behind you stands ajar; behind it there is nothing
    for o in(-1,1):s.put_('white',block(.11,DOOR['h']+.05,.05,.006,(1,6,1),.0006,.2,-.15,(.64,.64)),DOOR['x']+o*(DOOR['w']/2+.05),DOOR['h']/2,Z1-.02)
    s.put_('white',block(DOOR['w']+.26,.13,.06,.006,(4,1,1),.0006,.2,-.15,(.64,.64)),DOOR['x'],DOOR['h']+.06,Z1-.025)
    D=[(dx0,dx1,0,DOOR['h'],Z1,Z1+1.3)];a,b,c,d,e,g=D[0]
    for F,n in((lambda u,v:np.c_[np.full(len(u),a),c+(d-c)*v,e+(g-e)*u],[1,0,0]),(lambda u,v:np.c_[np.full(len(u),b),c+(d-c)*v,e+(g-e)*u],[-1,0,0]),(lambda u,v:np.c_[a+(b-a)*u,c+(d-c)*v,np.full(len(u),g)],[0,0,-1]),(lambda u,v:np.c_[a+(b-a)*u,np.full(len(u),c),e+(g-e)*v],[0,1,0]),(lambda u,v:np.c_[a+(b-a)*u,np.full(len(u),d),e+(g-e)*v],[0,-1,0])):s.sheet('dark',F,5,8,(1.2,1.2),n,-.6)
    with s.at(dx1,0,Z1-.03,2.15):
        w=DOOR['w']-.02;s.put_('white',block(w,DOOR['h']-.02,.040,.005,(5,8,1),.0006,.2,-.2,(1.2,1.2)),w/2,DOOR['h']/2,0)
        for y,h in((.46,.62),(1.42,.98)):
            for x_ in(w*.28,w*.72):
                for q in(-1,1):s.put_('white',block(w*.34,h,.012,.010,(2,3,1),.0004,.1,-.3,(.64,.64)),x_,y,q*.022)
        for q in(-1,1):s.put_('gold',lathe([(0,.0),(.028,.0),(.028,.006),(.011,.010),(.011,.035),(.026,.045),(.030,.060),(.022,.074),(0,.078)],14,U_),w-.07,1.0,q*.02,0,q*1.5708)
def shelf(s,a,b,y,d,n,m='white'):s.bar(m,a,b,d,.026)
def toys(s):
    # ---- left: a low bench with toys under it. Clara sits on it ----
    x0,x1=-W_+.03,-W_+.45;za,zb=-1.15,.20
    s.put_('white',block(zb-za+.04,.035,x1-x0+.02,.006,(7,1,2),.0006,.2,-.1,(.64,.64)),(x0+x1)/2,.432,(za+zb)/2,1.5708)
    for z in(za,(za+zb)/2,zb):s.put_('white',block(x1-x0,.41,.026,.005,(2,2,1),.0006,.2,-.15,(.64,.64)),(x0+x1)/2,.21,z)
    s.put_('white',block(zb-za,.03,x1-x0-.01,.005,(5,1,1),.0006,.2,-.25,(.64,.64)),(x0+x1)/2,.05,(za+zb)/2,1.5708)
    def book(x,y,z,w,h,d,m,ry=0,rz=0):
        with s.at(x,y,z,ry):s.put_(m,block(w,h,.004,.0015,(1,1,1),0,0,-.1,.64),0,h/2,d/2,0,0,rz);s.put_(m,block(w,h,.004,.0015,(1,1,1),0,0,-.1,.64),0,h/2,-d/2,0,0,rz);s.put_(m,block(.004,h,d+.004,.0015,(1,1,1),0,0,-.1,.64),-w/2,h/2,0);s.put_('sheet',block(w-.012,h-.010,d-.004,.0005,(1,1,1),0,0,.1,.64),.001,h/2,0)
    z=za+.06
    for i in range(9):d=R.uniform(.022,.045);book(x1-.13,.068,z+d/2,.19,R.uniform(.22,.31),d,['toy','toyblue','dark','velvet','toygold','toy','toyblue','velvet','dark'][i],3.14159);z+=d+.006
    ball_=K.ball(3);P=ball_[0]*.115;s.add('toy',put((P,ball_[0],np.c_[np.arctan2(P[:,0],P[:,2])*.115,P[:,1]]/.64,np.full(len(P),-.1),outward(P,ball_[0],ball_[1])),x1-.16,.18,-.16))
    for r,y in((.116,0.),):s.add('toygold',put(rod([[r*np.cos(t),y,r*np.sin(t)] for t in np.linspace(0,6.283,33)[:-1]],.007,7,closed=True),x1-.16,.18,-.16,.4,.5))
    def cube(x,y,z,ry,k=.095,m='toy'):s.put_(m,block(k,k,k,.007,(1,1,1),.0005,.3,R.uniform(-.2,.15),(.64,.64)),x,y+k/2,z,ry);[s.put_('white',block(k*.66,k*.66,.004,.001,(1,1,1),0,0,-.1,.64),*(np.array([x,y+k/2,z])+np.array([np.sin(ry+a),0,np.cos(ry+a)])*k*.5),ry+a) for a in(0,1.5708,3.14159,4.7124)]
    cube(x1-.12,.066,.02,.3);cube(x1-.20,.066,.11,-.4,.095,'toyblue')
    # ---- the box of Giggles, its lid thrown back ----
    bx,bz,k=-2.07,.66,.56;with_=lambda:s.at(bx,0,bz,1.5708)
    with with_():
        for o in(-1,1):s.put_('toy',block(k,.50,.026,.006,(3,3,1),.0008,.3,-.1,(1.2,1.2)),0,.25,o*(k/2-.013));s.put_('toy',block(k-.05,.50,.026,.006,(3,3,1),.0008,.3,-.1,(1.2,1.2)),o*(k/2-.013),.25,0,1.5708)
        s.put_('dark',block(k-.05,.02,k-.05,.003,(1,1,1),0,0,-.8,.64),0,.05,0)
        for a in(-1,1):
            for b in(-1,1):s.put_('toygold',block(.05,.52,.05,.008,(1,3,1),.0006,.2,0,(.64,.64)),a*(k/2-.008),.26,b*(k/2-.008))
        for y in(.03,.49):
            for o in(-1,1):s.put_('toygold',block(k+.02,.04,.016,.005,(3,1,1),.0005,.2,0,(.64,.64)),0,y,o*(k/2+.004));s.put_('toygold',block(k+.02,.04,.016,.005,(3,1,1),.0005,.2,0,(.64,.64)),o*(k/2+.004),y,0,1.5708)
        for a in range(4):  # a star on every side
            t=np.linspace(0,2*np.pi,11)[:-1];r=np.where(np.arange(10)%2,.062,.145);c=np.c_[r*np.sin(t),.26+r*np.cos(t),np.zeros(10)];V=np.r_[[[0,.26,.020]],c+[0,0,.004]];I=np.array([[0,1+(i+1)%10,1+i] for i in range(10)]);q=V[I].reshape(-1,3);n=np.repeat(unit(np.cross(q[1::3]-q[::3],q[2::3]-q[::3])),3,0);n*=np.sign(n[:,2:3]);s.put_('toygold',put((q,n,q[:,:2]/.64,np.zeros(30),outward(q,n,np.arange(30).reshape(-1,3))),0,0,k/2+.002),0,0,0,a*1.5708)
        s.put_('toy',block(k,.026,k,.006,(3,1,3),.0008,.3,-.15,(1.2,1.2)),0,.50+k/2*np.cos(.35),-k/2-k/2*np.sin(.35),0,1.5708-.35)
    # ---- a rocking horse in the corner ----
    c=block_((-.22,.10,-.62),(.22,1.20,.66),.014);c.on('horse').egg((0,.66,-.05),(.135,.150,.300),0);c.egg((0,.70,-.25),(.130,.145,.150),.06);c.rod([(0,.74,.16),(0,.92,.28),(0,1.02,.34)],[.105,.080,.065],.05,.03);c.rod([(0,1.03,.32),(0,.96,.47),(0,.90,.55)],[.070,.056,.045],.03,.03)
    for o in(-1,1):c.rod([(o*.035,1.07,.30),(o*.045,1.14,.28)],[.020,.006],.01);c.rod([(o*.075,.60,.16),(o*.10,.42,.30),(o*.10,.24,.42)],[.062,.036,.030],.04,.02);c.rod([(o*.075,.60,-.26),(o*.10,.44,-.36),(o*.10,.24,-.48)],[.072,.038,.030],.04,.02);c.egg((o*.10,.215,.44),(.035,.035,.050),.01);c.egg((o*.10,.215,-.50),(.035,.035,.050),.01);c.egg((o*.048,.985,.425),(.012,.016,.018),.004,cut=True)
    hs=solid(c.rough(.0015,.06,4),uv=1.28,tone=-.1);dap=np.sin(hs[0][:,0]*31)*np.sin(hs[0][:,1]*27+1)*np.sin(hs[0][:,2]*29+2);hs=(*hs[:3],np.where(dap>.16,-.75,-.05)+0.,hs[4])
    with s.at(-1.72,0,1.52,2.15):
        s.add('horse',hs)
        for o in(-1,1):t=np.linspace(-1,1,17);q=np.c_[np.full(17,o*.115),.045+.15*np.abs(t)**2.2,t*.70];s.add('toy',put(bend(block(1.40,.050,.034,.008,(16,1,1),.0005,.2,-.1,(1.2,.6)),lambda p,o=o:np.c_[np.full(len(p),o*.115)+p[:,2],.045+.15*np.abs(p[:,0]/.70)**2.2+p[:,1],p[:,0]])))
        for z in(-.42,0,.40):s.bar('toy',(-.14,.075 if z==0 else .12,z),(.14,.075 if z==0 else .12,z),.05,.025)
        c=block_((-.20,.60,-.26),(.20,.90,.18),.012);c.on('velvet').egg((0,.655,-.05),(.155,.170,.150),0);c.egg((0,.62,-.05),(.30,.14,.30),.01,cut=True);c.egg((0,.84,-.18),(.09,.05,.05),.05);s.add('velvet',solid(c,uv=1.28))
        for i in range(34):  # mane and tail of wool
            t=i/33;a=np.array([0,1.10-.42*t,.27-.16*t])+[R.uniform(-.02,.02),0,0];q=R.choice([-1,1]);s.add('dark',rod([a,a+[q*.05,-.02,-.04],a+[q*.09,-.13,-.05+R.uniform(-.03,.03)],a+[q*.095,-.22,-.03+R.uniform(-.04,.04)]],[.012,.014,.012,.004],5,tone=R.uniform(-.3,.3)))
        for i in range(22):a=np.array([R.uniform(-.03,.03),.74,-.34]);s.add('dark',rod([a,a+[R.uniform(-.03,.03),.02,-.09],a+[R.uniform(-.06,.06),-.20,-.15+R.uniform(-.04,.04)],a+[R.uniform(-.07,.07),-.44,-.10+R.uniform(-.05,.05)]],[.014,.016,.013,.004],5,tone=R.uniform(-.3,.3)))
        for o in(-1,1):s.add('dark',put(lathe([(0,-.012),(.011,-.006),(.013,0),(.011,.006),(0,.012)],10,U_,-.8),o*.052,.985,.428,0,0,1.5708))
        s.add('gold',rod([[-.05,.93,.50],[-.056,1.00,.44],[-.03,1.10,.34],[.03,1.10,.34],[.056,1.00,.44],[.05,.93,.50]],.006,6))
    # ---- right: the toy cupboard. The Corporal stands on guard in it, and next to it a little chair ----
    with s.at(W_-.02,0,-.52,-1.5708):
        w,h,d=.96,2.02,.44;B=lambda m,a,b,c,x,y,z,t=-.15:s.put_(m,block(a,b,c,.006,(max(1,int(a/.25)),max(1,int(b/.25)),1),.0006,.2,t,(1.2,1.2)),x,y,z)
        for o in(-1,1):B('cream',.03,h,d,o*w/2,h/2,d/2)
        B('cream',w,h,.02,0,h/2,.01,-.4);B('cream',w+.10,.06,d+.07,0,h+.03,d/2+.01);B('cream',w+.05,.035,d+.04,0,h-.03,d/2+.01);B('cream',w,.10,d-.02,0,.05,d/2);B('cream',.026,h-.1,d-.03,-.02,h/2,d/2,-.3)
        for y in(.66,1.10,1.52):B('cream',w/2-.03,.022,d-.03,-w/4-.005,y,d/2)
        B('cream',w/2-.03,.022,d-.03,w/4-.01,1.52,d/2)
        # doors, wide open
        for o in(-1,1):
            with s.at(o*w/2,0,d,o*2.05):x_=-o*w/4;B('cream',w/2-.01,h-.16,.024,x_,h/2+.03,0,-.1);B('white',w/2-.14,h-.34,.010,x_,h/2+.03,.014,-.2);B('white',w/2-.14,h-.34,.010,x_,h/2+.03,-.014,-.2);s.put_('gold',lathe([(0,0),(.010,0),(.007,.012),(.015,.020),(.013,.030),(0,.033)],10,U_),-o*(w/2-.05),1.0,.012,0,1.5708)
        # what stands on the shelves: a drum, a top, a ship, a row of skittles
        s.put_('toy',lathe([(0,0),(.095,0),(.095,.13),(0,.13)],22,U_),-.25,.672,.22)
        for y in(.006,.124):s.put_('toygold',lathe([(.095,-.010),(.102,-.008),(.102,.008),(.095,.010)],22,U_),-.25,.672+y,.22)
        for i in range(8):t=i*.7854;s.add('sheet',rod([[-.25+.099*np.cos(t),.684,.22+.099*np.sin(t)],[-.25+.099*np.cos(t+.39),.790,.22+.099*np.sin(t+.39)],[-.25+.099*np.cos(t+.7854),.684,.22+.099*np.sin(t+.7854)]],.003,5))
        for i,x_ in enumerate((-.40,-.33,-.25,-.17,-.10)):s.put_('white' if i!=2 else 'dark',lathe([(0,0),(.022,0),(.030,.05),(.024,.10),(.011,.135),(.018,.155),(.016,.178),(0,.184)],12,U_,0),x_,1.112,.20+.02*np.sin(i*3));s.put_('toy',lathe([(.0125,.128),(.0145,.132),(.0125,.138)],12,U_),x_,1.112,.20+.02*np.sin(i*3))
        with s.at(-.25,1.534,.20,.5):
            s.put_('dark',bend(block(.26,.06,.08,.02,(6,1,2),.0004,.1,0,(.64,.64)),lambda p:np.c_[p[:,0],p[:,1]+.9*p[:,0]**2,p[:,2]*(1-9*np.abs(p[:,0])**2.2)]),0,.05,0);s.add('toygold',rod([[-.05,.07,0],[-.05,.30,0]],.004,6));s.add('toygold',rod([[.05,.07,0],[.05,.27,0]],.004,6))
            for x_,y,w2,h2 in((-.05,.16,.09,.08),(-.05,.245,.07,.05),(.05,.15,.08,.07),(.05,.225,.06,.045)):s.add('sheet',up(slab(lambda u,v:np.c_[x_+.012+.02*np.sin(u*3.14)*np.sin(v*3.14),y+(v-.5)*h2,(u-.5)*w2],5,4,(.64,.64)),[1,0,0]));s.add('sheet',up(slab(lambda u,v:np.c_[x_+.011+.02*np.sin(u*3.14)*np.sin(v*3.14),y+(v-.5)*h2,(u-.5)*w2],5,4,(.64,.64)),[-1,0,0]))
        for i,(a,b) in enumerate(((.10,.3),(-.12,.5),(.02,-.6))):cube(.25+a*.8,1.534,.20+b*.08,b,.085,['toy','toyblue','toy'][i])
        cube(.26,1.619,.21,.2,.085,'toyblue')
    with s.at(2.02,0,.62,-1.5708):
        k=.36
        for a in(-1,1):
            for b in(-1,1):s.add('toyblue',put(lathe([(0,0),(.016,0),(.020,.10),(.015,.16),(.022,.22),(.018,k-.03),(0,k-.03)],10,(.64,.64)),a*.155,0,.02+b*.15))
        s.put_('toyblue',block(.40,.032,.38,.010,(2,1,2),.0008,.2,-.1,(1.2,1.2)),0,k-.016,.02)
        for a in(-1,1):s.add('toyblue',rod([[a*.17,k-.02,-.15],[a*.175,k+.18,-.18],[a*.165,k+.40,-.225]],.016,9))
        for y,z in((k+.14,-.175),(k+.25,-.195),(k+.37,-.22)):s.add('toyblue',put(bend(block(.34,.055,.018,.006,(5,1,1),.0005,.2,-.1,(1.2,1.2)),lambda p:np.c_[p[:,0],p[:,1],p[:,2]-.6*p[:,0]**2+.01]),0,y,z-.0))
    # ---- behind you: a cot with bars, and a small table with a candle ----
    with s.at(-.72,0,2.18,3.14159):
        w,d=1.22,.66
        for a in(-1,1):
            for b in(-1,1):s.add('white',put(lathe([(0,0),(.022,0),(.026,.02),(.022,.05),(.022,.80),(.028,.82),(.018,.845),(.030,.87),(.028,.90),(0,.915)],12,(.64,.64),-.1),a*w/2,0,b*d/2))
        for b in(-1,1):
            for y in(.26,.76 if b<0 else .70):s.bar('white',(-w/2,y,b*d/2),(w/2,y,b*d/2),.028,.036)
            for i in range(13):
                x_=-w/2+w*(i+1)/14
                if b>0 and i in(5,6):continue   # two bars are gone
                s.add('white',rod([[x_,.26,b*d/2],[x_,.76 if b<0 else .70,b*d/2]],.0085,8,tone=-.1))
        for a in(-1,1):
            for y in(.26,.76):s.bar('white',(a*w/2,y,-d/2),(a*w/2,y,d/2),.028,.036)
            for i in range(6):z=-d/2+d*(i+1)/7;s.add('white',rod([[a*w/2,.26,z],[a*w/2,.76,z]],.0085,8,tone=-.1))
        s.sheet('sheet',lambda u,v:np.c_[-w/2+.03+(w-.06)*u,.345+.030*np.sin(u*3.14)**.5*np.sin(v*3.14)**.5+.006*np.sin(u*17+v*9),-d/2+.03+(d-.06)*v],26,16,(.64,.64),[0,1,0],-.15)
        for b in(-1,1):s.put_('sheet',block(w-.05,.10,.02,.008,(6,1,1),.002,.1,-.2,(.64,.64)),0,.30,b*(d/2-.035))
        s.put_('sheet',bend(block(.26,.07,.40,.034,(6,1,7),.002,.1,-.05,(.64,.64)),lambda p:np.c_[p[:,0],p[:,1]-.9*p[:,0]**2*np.sign(p[:,1])*.6,p[:,2]]),w/2-.19,.395,0)
        s.sheet('velvet',lambda u,v:np.c_[-w/2+.05+.55*u,.372+.020*np.sin(u*9+v*4)*np.sin(v*7)+.02*np.sin(v*3.14),-d/2+.02+(d-.10)*v+.05*np.sin(u*6)],22,20,(.64,.64),[0,1,0],-.1)
    with s.at(CANDLE[2][0],0,CANDLE[2][2],3.14159):
        for a in(-1,1):
            for b in(-1,1):s.add('dark',put(lathe([(0,0),(.012,0),(.018,.08),(.013,.16),(.020,.30),(.016,.60),(.022,.68),(0,.69)],10,(.64,.64)),a*.15,0,b*.14))
        s.put_('dark',block(.40,.028,.38,.008,(2,1,2),.0006,.2,-.1,(1.2,1.2)),0,.704,0);s.put_('dark',block(.34,.07,.32,.005,(2,1,2),.0006,.2,-.2,(1.2,1.2)),0,.655,0);s.put_('sheet',block(.26,.004,.25,.001,(6,1,6),.002,0,.1,(.64,.64)),.01,.7205,0)
    # ---- in front: pictures of people without a face, and a chest ----
    for x_,y,w,h in((-1.55,1.62,.38,.50),(1.42,1.70,.34,.44),(-.98,1.86,.22,.28)):
        with s.at(x_,y,Z0+.02):
            t=np.linspace(0,2*np.pi,49)[:-1]
            for r,k,o in((1.,.016,.014),(.90,.009,.020),(1.10,.008,.008)):s.add('gold',rod(np.c_[w/2*r*np.cos(t),h/2*r*np.sin(t),np.full(48,o)],k,8,closed=True))
            s.sheet('sheet',lambda u,v:np.c_[w*.47*v**.5*np.cos(u*6.2832),h*.47*v**.5*np.sin(u*6.2832),np.full(len(u),.006)],32,6,(.64,.64),[0,0,1],-.1)
            c=block_((-.5,-.62,-.05),(.5,.62,.05),.018);c.on('dark').egg((0,.10,0),(.17,.22,.03),0);c.egg((0,.27,0),(.20,.14,.03),.06);c.rod([(0,-.05,0),(0,-.26,0)],[.075,.085],.05,flat=.3);c.egg((0,-.44,0),(.34,.20,.03),.10);c.egg((.17,.02,0),(.045,.05,.03),.04);b=solid(c,uv=.64,k=w*.82,tone=-.9);s.add('dark',put(b,0,-.01*h,.010))
    with s.at(1.72,0,-1.58,-.35):
        for y,h,m in((.17,.30,'toyblue'),(.37,.09,'toyblue')):s.put_(m,block(.74,h,.42,.012,(5,2,3),.001,.3,-.15,(1.2,1.2)),0,y,0)
        for x_ in(-.30,.30):s.put_('toygold',block(.05,.44,.445,.006,(1,3,3),.0006,.2,0,(.64,.64)),x_,.21,0)
        s.put_('gold',block(.07,.10,.02,.005,(1,1,1),.0004,.2,0,.64),0,.31,.215)
    # ---- on the floor ----
    cube(*[-.82,.012,-.92],.2,.095);cube(-.82+.0,.107,-.92,-.35,.095,'toyblue');cube(-.955,.012,-.84,.7,.085);cube(-.70,.012,-.80,-.2,.085,'toyblue')
    for i,(x_,z,a) in enumerate(((1.10,-.72,.5),(1.24,-.84,-.3),(-1.66,-1.36,.9),(-1.52,-1.54,.1))):cube(x_,.0 if abs(x_)>1.25 else .012,z,a,.095,['toy','toyblue'][i%2])
    s.put_('gold',lathe([(0,0),(.072,0),(.076,.010),(.060,.018),(.022,.030),(.014,.050),(.020,.066),(.013,.082),(.018,.112),(.040,.126),(.046,.140),(.030,.146),(.024,.158),(0,.158)],26,U_),CANDLE[1][0],.012,CANDLE[1][2])
    b=K.ball(3);P=b[0]*.10;s.add('toy',put((P,b[0],np.c_[np.arctan2(P[:,0],P[:,2])*.1,P[:,1]]/.64,np.full(len(P),-.1),outward(P,b[0],b[1])),1.34,.10,-1.18))
    # the rug: an oval, hardly thicker than a finger
    a,b=1.62,1.38;n,m=72,14;t=np.linspace(0,2*np.pi,n+1);r=np.linspace(0,1,m+1);Rr,T=np.meshgrid(r,t,indexing='ij');P=np.stack([a*Rr*np.cos(T),.012-.011*sm(.985,1.,Rr)+.0015*np.sin(Rr*40+3*np.sin(T*3)),-.42+b*Rr*np.sin(T)],-1).reshape(-1,3);N=np.tile([0.,1.,0.],(len(P),1));s.add('rug',(P,N,np.stack([Rr*np.cos(T)*.5+.5,Rr*np.sin(T)*.5+.5],-1).reshape(-1,2),np.zeros(len(P)),outward(P,N,grid(n,m))))
def house(s):
    """the doll's house: three floors of two rooms, and an attic"""
    d=HZ-HB;zc=(HZ+HB)/2;B=lambda m,a,b,c,x,y,z,t=-.1,seg=.12,uv=(.64,.64),r=.003:s.put_(m,block(a,b,c,r,(max(1,int(a/seg)),max(1,int(b/seg)),max(1,int(c/seg))),.0002,.1,t,uv),x,y,z)
    B('dark',2*HX+.10,.05,d+.10,0,.025,zc+.01,0);B('dark',2*HX+.06,.010,d+.06,0,.0500,zc+.01,.1)
    top=TOPF-.012
    for o in(-1,1):  # the side walls: boards outside, paper inside
        for i in range(13):y=.062+i*(top-.062)/13;s.put_('facade',block(d,(top-.062)/13+.006,.010,.002,(3,1,1),.0002,.1,R.uniform(-.25,.05),(.6,.3)),o*(HX+.001),y+(top-.062)/26,zc,o*1.5708,o*0-.10)
        B('facade',WALL-.006,top-.06,d,o*(HX-WALL/2+.002),(top+.06)/2,zc,-.4);B('white',.030,top-.03,.026,o*(HX-.006),(top+.06)/2,HZ-.004);B('white',.030,top-.03,.026,o*(HX-.006),(top+.06)/2,HB+.01)
    B('facade',2*HX,top-.06,.012,0,(top+.06)/2,HB-.004,-.5)
    for i,y in enumerate(FL+[TOPF]):  # floors, with their front edge
        if i:B('white',2*HX-.012,.014,.020,0,y-.009,HZ-.006,-.05)
        for k in range(9):w=(d-.012)/9;s.put_('plank',board(2*HX-.03,w-.001,.006,.001,.0002,8,R.uniform(-.25,.15)),0,y-.003,HB+.012+w*(k+.5),0,-1.5708)
        if i:s.sheet('white',lambda u,v:np.c_[-HX+2*HX*u,np.full(len(u),y-.016),HB+d*v],16,7,(.64,.64),[0,-1,0],-.2)
    B('white',.016,top-.06,.020,0,(top+.06)/2,HZ-.006);B('white',.010,top-.06,d-.02,0,(top+.06)/2,zc-.008,-.3)
    for r in range(6):  # six papered rooms, and a lamp in every one
        f,sd=r>>1,r&1;x0,x1=(-HX+WALL-.004,-.006) if not sd else(.006,HX-WALL+.004);y0=FL[f];y1=y0+RH;cu,cv=(r%2)/2,(2-f)/3;U3=lambda a,b:np.c_[cu+.5*np.clip(a,.004,.996),1-cv-1/3+np.clip(b,.006,.994)/3]
        w=x1-x0;ring=2*d*.9+w
        def wall(F,nu,nv,n,ua,ub):g=up(slab(F,nu,nv,(1,1),-.1),n);v,u=np.meshgrid(np.linspace(0,1,nv+1),np.linspace(0,1,nu+1),indexing='ij');s.add('rooms',(g[0],g[1],U3(ua+(ub-ua)*u.ravel(),v.ravel()),g[3],g[4]))
        z0=HB+.008;wall(lambda u,v:np.c_[x0+w*u,y0+(y1-y0)*v,np.full(len(u),z0)],18,9,[0,0,1],.22,.78);wall(lambda u,v:np.c_[np.full(len(u),x0),y0+(y1-y0)*v,HZ-.01-(HZ-.01-z0)*u],12,9,[1,0,0],0,.22);wall(lambda u,v:np.c_[np.full(len(u),x1),y0+(y1-y0)*v,z0+(HZ-.01-z0)*u],12,9,[-1,0,0],.78,1)
        B('white',w,.014,.006,(x0+x1)/2,y0+.007,z0+.003);[B('white',.006,.014,d-.03,x,y0+.007,zc) for x in(x0+.003,x1-.003)]
        x=(x0+x1)/2;s.put_('gold',lathe([(0,-.012),(.010,-.011),(.012,-.006),(.016,0)],12,U_),x,y1-.002,zc+.02);s.add('gold',rod([[x,y1-.012,zc+.02],[x,y1-.034,zc+.02]],.0018,5));q=K.ball(2);s.add('globe',put((q[0]*.0135,q[0],np.c_[q[0][:,0],q[0][:,1]]*.5+.5,np.zeros(len(q[0])),outward(q[0],q[0],q[1])),x,y1-.046,zc+.02))
    # ---- the roof, with the attic open to the front ----
    ey,ry_=TOPF-.030,1.310;ex=HX+.065;L=np.hypot(ex,ry_-ey);an=np.arctan2(ry_-ey,ex)
    for o in(-1,1):
        u=np.array([-o*np.cos(an),np.sin(an),0]);n=np.array([o*np.sin(an),np.cos(an),0]);c0=np.array([o*ex,ey,zc])
        s.put_('dark',block(L,.012,d+.05,.002,(8,1,4),.0002,.1,-.3,(.6,.6)),*(c0+u*L/2-n*.004),0,0,-o*an if o>0 else an)
        m=15
        for i in range(m):
            a=(i+.5)/m*L;k=11+(i%2);e=np.linspace(-d/2-.03,d/2+.035,k+1)
            for j in range(k):w=e[j+1]-e[j];b=put(block(w-.003,.006,L/m*1.35,.0015,(1,1,1),.0005,.4,R.uniform(-.45,.25),(.6,.3)),0,0,0,0,.09+R.uniform(-.015,.015));q=turn3(o*1.5708,0,0);M=np.stack([np.array([0,0,1.])*1.,n,-u*1.],1);P=b[0];p=c0+u*a+n*.008+np.outer(P[:,0]+(e[j]+e[j+1])/2,[0,0,1])+np.outer(P[:,1],n)+np.outer(P[:,2],-u);N=np.outer(b[1][:,0],[0,0,1])+np.outer(b[1][:,1],n)+np.outer(b[1][:,2],-u);s.add('shingle',(p,N,b[2],b[3],outward(p,N,b[4])))
        for z in(HZ+.022,HB-.022):  # boards along the gable, cut like lace
            s.put_('white',block(L+.01,.040,.010,.002,(10,1,1),.0002,.1,-.05,(.64,.64)),*(c0*[1,1,0]+[0,0,z]+u*(L/2)-n*.012),0,0,-o*an if o>0 else an)
            for i in range(14):q=c0*[1,1,0]+[0,0,z]+u*(L*(i+.5)/14)-n*.034;s.put_('white',lathe([(0,-.004),(.012,-.004),(.012,.004),(0,.004)],10,U_),*q,0,1.5708)
        # the slope seen from inside, with beams
        s.sheet('dark',lambda a,b,u=u,n=n,c0=c0:c0+np.outer(.03+a*(L-.03),u)-n*.012+np.outer((b-.5)*d,[0,0,1]),12,6,(.6,.6),-n,-.45)
        for z in(-.13,0,.13):s.add('plank',put(block(L-.06,.016,.014,.002,(6,1,1),.0002,.1,-.2,(.6,.3)),*(c0+u*(L/2)-n*.020+[0,0,z]),0,0,-o*an if o>0 else an))
    q=np.array([[-ex+.03,ey+.01],[ex-.03,ey+.01],[0,ry_-.012]]);P=np.c_[q,np.full(3,HB+.006)];g=18;V=[];I=[]
    for i in range(g+1):
        for j in range(g+1-i):V.append(P[0]+(P[1]-P[0])*j/g+(P[2]-P[0])*i/g)
    k=0
    for i in range(g):
        r=g+1-i
        for j in range(r-1):
            I.append([k+j,k+j+1,k+r+j])
            if j<r-2:I.append([k+j+1,k+r+j+1,k+r+j])
        k+=r
    V=np.array(V);N=np.tile([0,0,1.],(len(V),1));s.add('plank',(V,N,V[:,:2]/[.6,.3],np.full(len(V),-.35),outward(V,N,np.array(I))));N=-N;V=V-[0,0,.012];s.add('facade',(V,N,V[:,:2]/[.6,.3],np.full(len(V),-.4),outward(V,N,np.array(I))))
    s.bar('white',(0,ry_+.008,HB-.03),(0,ry_+.008,HZ+.03),.022,.018,.004);s.put_('gold',lathe([(0,0),(.010,.004),(.006,.016),(.012,.028),(.005,.042),(0,.070)],10,U_),0,ry_+.014,HZ+.012)
    with s.at(.30,0,zc-.05):
        for i in range(6):
            y=1.04+i*.045
            for a in range(2):[s.put_('brick',block(.050,.020,.044,.002,(1,1,1),.0006,.4,R.uniform(-.3,.3),(.4,.4)),(b-.5)*.052*(1 if (a+i)%2 else 1),y+a*.022,(c-.5)*.046) for b in(0,1) for c in(0,1)]
        s.put_('white',block(.124,.014,.110,.003,(1,1,1),.0003,.2,-.1,.64),0,1.320,0)
        for o in(-1,1):s.put_('brick',lathe([(.0,0),(.017,0),(.014,.030),(.018,.034),(.018,.040),(.011,.040),(.010,.012)],12,(.4,.4)),o*.026,1.325,0)
    # in the attic: old boards, a trunk, and the board on which a very small nursery stands
    k,y,z=MINI['k'],MINI['y'],MINI['z'];c,w=np.cos(MINI['tilt']),np.sin(MINI['tilt']);hw,z0,z1=W_*k+.008,Z0*k-.006,Z1*k+.006;M=lambda x,h,t:np.array([x,y+h*c-t*w,z+h*w+t*c])
    b=block(2*hw+.014,.008,z1-z0+.012,.002,(6,1,6),.0001,.1,-.1,(.6,.3));p=b[0]@np.array([[1,0,0],[0,c,-w],[0,w,c]]).T;n=b[1]@np.array([[1,0,0],[0,c,-w],[0,w,c]]).T;s.add('dark',(p+M(0,-.0065,(z0+z1)/2),n,b[2],b[3],b[4]))
    for o in(-1,1):s.bar('dark',M(o*hw,.002,z0),M(o*hw,.002,z1),.006,.014,.001)
    s.bar('dark',M(-hw,.000,z1),M(hw,.000,z1),.006,.010,.001);a=M(0,-.012,z0+.02);s.bar('dark',(-hw*.8,(a[1]+TOPF)/2,a[2]),(hw*.8,(a[1]+TOPF)/2,a[2]),.012,a[1]-TOPF,.002)
    for o,m,sz in((-1,'toyblue',(.11,.060,.075)),(1,'velvet',(.10,.050,.070))):
        with s.at(o*.395,TOPF,zc+.03,o*-.3):B(m,*sz,0,sz[1]/2,0,-.2,.05);B(m,sz[0]+.004,.022,sz[2]+.004,0,sz[1]+.008,0,-.1,.05);[B('toygold',.007,sz[1]+.022,sz[2]+.008,q*sz[0]*.33,(sz[1]+.022)/2,0,0,.05,r=.0015) for q in(-1,1)]
def build(tex):
    s=Nursery(tex);s.still=True;walls(s);toys(s);house(s)
    # what stands between the door and you is kept apart: for the picture of this room through its door it has to go
    for m in('white','sheet','velvet','dark'):
        K.SIZE[m+'2']=K.SIZE[m];K.GREY[m+'2']=K.GREY[m];k=[q[0][:,2].min()>1.5 for q in s.parts[m]];s.parts[m+'2']=[q for q,b in zip(s.parts[m],k) if b];s.parts[m]=[q for q,b in zip(s.parts[m],k) if not b]
    for (x,y,z),i in zip(CANDLE,(3.1,3.1,2.4)):s.light_(x,y,z,.13 if y>.5 else .11,i)
    wy=WIN['y']+WIN['h']/2;s.q['moons']=[{'from':[-10.,wy+4.9,WIN['z']-1.0],'to':[-2.5+wy/4.9*7.5,0.,WIN['z']+wy/4.9*1.0],'w':.22,'i':30.}]
    s.cells=[['house',[-.66,.014,-1.86],[.66,1.60,-1.30]],['front',[-9,-9,-9],[9,9,-.62]],['left',[-9,-9,-9],[-1.05,9,1.25]],['right',[1.05,-9,-9],[9,9,1.25]],['back',[-9,-9,.95],[9,9,9]],['room',[-9,-9,-9],[9,9,9]]]
    s.extra=dict(candles=s.extra['flames'],mini=MINI,fl=FL,top=TOPF,rh=RH,hx=HX,hz=HZ,hb=HB,win=WIN,door=DOOR,w=W_,z0=Z0,z1=Z1,h=H_,wa=WA,windows=[],flames=s.extra['flames']);return s
if __name__=='__main__':
    tex,dir=sys.argv[1:3];s=build(tex)
    if len(sys.argv)>3 and sys.argv[3]=='dry':print({k:sum(len(q[4]) for q in v) for k,v in s.parts.items()},sum(len(q[4]) for v in s.parts.values() for q in v));sys.exit()
    rays=int(sys.argv[3]) if len(sys.argv)>3 else 192;OLD.moving=lambda s:{};s.light=lambda rays=rays,f=s.light:f(rays);OLD.out(s,dir);f=dir+'/parts/parts.json';J=json.load(open(f));[J['extra'].pop(k) for k in('flames','windows')]
    # the same nursery for the attic of the doll's house: one part, with the colour of every surface in it instead of pictures
    C=dict(oak=(.26,.17,.10),paper=(.105,.135,.115),cream=(.20,.25,.21),white=(.56,.52,.44),dark=(.035,.022,.014),sheet=(.50,.46,.37),velvet=(.14,.012,.016),toy=(.28,.030,.018),toyblue=(.032,.075,.17),toygold=(.50,.34,.09),horse=(.60,.54,.44),rug=(.20,.055,.050),facade=(.085,.135,.135),shingle=(.045,.034,.036),rooms=(.35,.30,.22),plank=(.30,.20,.11));rd=lambda n,k,ty,w:np.fromfile(f'{dir}/parts/{n}.{k}',ty).reshape(-1,w);L=[];o=0;keep=[]
    for p in J['parts']:
        n=p['name'];C.setdefault(n,C.get(n.rstrip('2')))
        if not C[n]:continue
        P=rd(n,'pos',np.float32,3);I=rd(n,'idx',np.uint32,3);N=rd(n,'nor',np.float32,3);E=rd(n,'col',np.uint8,4);c=np.tile(np.uint8([*(np.array(C[n])**(1/2.2)*255),255]),(len(P),1));m=P[I].mean(1)
        # the shingles and the boards of the small house are too small to see: its roof is one sheet. What is high on the walls is cut off
        if n in('shingle','facade','white','dark','plank','rooms'):hs=(np.abs(m[:,0])<.68)&(m[:,2]<-1.30)&(m[:,2]>-1.87)&(m[:,1]>.014)
        else:hs=np.zeros(len(m),bool)
        ok=(m[:,1]<1.08)&((~hs)|(n in('rooms','dark')))
        if n in('horse','dark','facade','rooms'):ok=(m[:,1]<1.35)&((~hs)|(n in('rooms','dark')))
        # the wall behind you would be in the way: you look into the small nursery from there
        if n!='oak':ok&=~((m[:,2]>2.52)&(np.abs(m[:,0]-1.02)>.44)|(m[:,2]>2.72))
        # nor does the open door
        if n in('white2','gold'):ok&=~((m[:,0]>.48)&(m[:,0]<1.62)&(m[:,2]>1.6))
        I=I[ok];u,inv=np.unique(I,return_inverse=True);L.append((P[u],N[u],inv.reshape(-1,3)+o,E[u],c[u]));o+=len(u)
    # the roof and the sides of the small house
    def quad(a,b,c_,d,col):
        global_=np.array([a,b,c_,d],np.float32);n=np.cross(global_[1]-global_[0],global_[2]-global_[0]);n/=np.linalg.norm(n);return global_,np.tile(n.astype(np.float32),(4,1)),np.array([[0,1,2],[0,2,3]]),np.tile(np.uint8([40,255,128,110]),(4,1)),np.tile(np.uint8([*(np.array(C[col])**(1/2.2)*255),255]),(4,1))
    x,y,r,f0,b0=HX+.065,TOPF-.03,1.315,HZ+.03,HB-.02
    for q in(quad((-x,y,f0),(0,r,f0),(0,r,b0),(-x,y,b0),'shingle'),quad((0,r,f0),(x,y,f0),(x,y,b0),(0,r,b0),'shingle'),quad((-HX-.005,0,b0),(-HX-.005,0,f0-.03),(-HX-.005,y+.03,f0-.03),(-HX-.005,y+.03,b0),'facade'),quad((HX+.005,0,f0-.03),(HX+.005,0,b0),(HX+.005,y+.03,b0),(HX+.005,y+.03,f0-.03),'facade')):L.append((q[0],q[1] if q[1][0,1]>-.1 else -q[1],q[2]+o,q[3],q[4]));L.append((q[0],-q[1],q[2][:,::-1]+o+4,q[3],q[4]));o+=8
    g=dir+'/parts/mini'
    for k,i,ty in(('pos',0,np.float32),('nor',1,np.float32),('idx',2,np.uint32),('col',3,np.uint8),('dir',4,np.uint8)):np.concatenate([q[i] for q in L]).astype(ty).tofile(f'{g}.{k}')
    J['parts'].append(dict(name='mini',mat='mini',col=4,dir=4,tris=15000,err=.03,light=.01,whole=1))
    T=dict(horse=6000,dark=13000,sheet=6500,white=12500,white2=5200,sheet2=3000,cream=11000,gold=7000,globe=900,velvet=4200,toy=4200)
    for p in J['parts']:
        p['mat']=p['mat'].rstrip('2')
        if p['name'] in T:p.update(tris=T[p['name']],err=.010)
    json.dump(J,open(f,'w'))
