"""python train.py texdir outdir : the pieces of tunnel for The Ghost Train, each with the light of its own candles, and everything that hangs in the way, the wagon and the train. How the rails run through a piece is in the-ghost-train/rules.js.
In metres. Every piece begins at 0, 0, 0 and runs towards -z; here they stand side by side, 90 metres apart, so that no candle shines into the next one."""
import sys,os,json,subprocess,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../ride',HERE+'/../crypt',HERE+'/../cellar']
import ride as RD,kit as KT
from ride import *
import room
K.SIZE.update(ember=(.64,.64),leaf=(.64,.64),rail=(.64,.64));K.GREY.update(ember=.3,leaf=.06,rail=K.GREY['iron']);GAME=os.path.abspath(HERE+'/../../the-ghost-train');FAR=90.
W_,H_,TOP=1.75,1.75,3.1
def mouth_(w=W_,h=H_,top=TOP):t=np.linspace(0,np.pi,25);return np.r_[[[-w+.02,0.]],np.c_[-(w-.02)*np.cos(t),h+(top-.02-h)*np.sin(t)],[[w-.02,0.]]]
class Train(Ride):
    def __init__(s,tex):
        s.name='train';s.ways={k:np.array(v) for k,v in json.loads(subprocess.check_output(['node','--input-type=module','-e',f"import('{GAME}/rules.js').then(m=>console.log(JSON.stringify(Object.fromEntries(Object.keys(m.PIECE).map(k=>[k,m.rails(k).map(p=>p.map(v=>+v.toFixed(5)))])))))"],stderr=subprocess.DEVNULL)).items()}
        s.q=dict(solids=[dict(a=[-900,900,900],b=[-899,901,901])],panels=[],water=[],moons=[]);s.parts={};s.extra=dict(flames=[],windows=[],webs=[],heads=[],bulbs=[],mirrors=[]);s.H=np.load(tex+'/wall.npy');s.H=s.H-s.H.mean();s.tex={k:np.load(f'{tex}/{k}.npy') for k in('brick','bones')};s.X={k:i*FAR for i,k in enumerate(s.ways)};s.F=[];s.mods={k:{} for k in s.ways}
    def rails(s,a,b,high=False):
        n={k:len(v) for k,v in s.parts.items()};super().rails(a,b,high);l=s.parts['iron'];i=n.get('iron',0);s.parts.setdefault('rail',[]).extend(l[i:]);del l[i:]
    def piece(s,k):
        """everything inside belongs to this piece"""
        s.now=k;s.P=s.ways[k];s.L=(len(s.P)-1)*.1;s.n0={q:len(s.extra[q]) for q in('webs','heads','bulbs')};return s.at(s.X[k])
    def note(s):
        """what stands here besides masonry, in the numbers of the piece itself"""
        for q in('webs','heads','bulbs'):
            l=s.extra[q][s.n0[q]:]
            if l:s.mods[s.now][q]=l
    def sec(s,w=W_,h=H_,top=TOP,lo=-.02,n=11):t=np.linspace(0,np.pi,n);return [(-w,lo)]+[(-w*np.cos(v),h+(top-h)*np.sin(v)) for v in t]+[(w,lo)]
    def shell(s,a=0.,b=None,w=W_,h=H_,top=TOP,mat='brick',floor='floor',wob=.03,step=.3,tone=-.45,lo=-.02,uv=(2.4,2.4)):
        b=s.L if b is None else b;s.sweep(mat,a,b,s.sec(w,h,top,lo-.10,15),step,uv,lambda P:np.clip(tone-.3*lump(P,1.3,1.,3)-.25*sm(.9,0,P[:,1]),-1,1),False,False,wob,True)
        if floor:s.sweep(floor,a,b,[(-w,lo),(-w*.5,lo),(0,lo),(w*.5,lo),(w,lo)],.4,(3.2,3.2),-.55,False,True,.02)
    def frame_at(s,d):
        """a place on the rails as a turn for put(): x, y, z and the heading"""
        p,f,r,u=s.at_(d);return p,np.arctan2(-f[0],-f[2])
    def rib(s,d,w=W_,h=H_,top=TOP,thick=.26,depth=.42):
        """a ring of dressed stone: it also hides the seam between two pieces"""
        p,a=s.frame_at(d)
        with s.at(*p,a):s.arch(0,mouth_(w,h,top),-.0,thick,depth,.36,False,depth/2,edge=False)
    def lamp(s,d,o,y=1.75,w=W_,i=5.5):p,f,r,u=s.at_(d);q=p+r*o*(w-.05)+u*y;s.sconce(*q,np.arctan2(-o*r[0],-o*r[2]),i)
    def arrows(s,o,ds,w=W_,y=1.45):
        """boards on the outside of a bend that point where it goes. o = which side they hang on; they point the other way"""
        for d in ds:
            p,f,r,u=s.at_(d);c=p+r*o*(w-.10)+u*y;a=np.arctan2(-o*r[0],-o*r[2])
            with s.at(*c,a):
                s.add('black',put(block(.95,.62,.03,.006,(3,2,1),.002,.3,-.2,2.4),0,0,0))
                for k in(-1,1):s.add('cream',put(block(.52,.12,.016,.004,(2,1,1),.001,.2,.5,2.4),.02,k*.150,.026,0,0,k*.70*(1 if o>0 else -1)))
        return s
    def iron_pipe(s,x,y,r,a=0.,b=None,every=3.1,tone=-.1):
        """a pipe that follows the rails, with its collars"""
        b=s.L if b is None else b;t=np.linspace(0,2*np.pi,13)[:-1];s.sweep('iron',a,b,[(x+r*np.cos(v),y+r*np.sin(v)) for v in t[::-1]],.5,(.64,.64),tone)
        for d in np.arange(a+1.3,b,every):p,f,rr,u=s.at_(d);c=p+rr*x+u*y;g=flange(r,.05,6);M=np.array([rr,f,np.cross(rr,f)]);s.add('iron',(g[0]@M+c,g[1]@M,*g[2:]))
    def bone_wall(s,o,x,a,b,y0,y1,depth=1.1):
        """skulls and long bones, stacked against the wall on side o"""
        s.face('bones',lambda u,v:np.c_[np.full(len(u),o*x),v,-u],np.linspace(a,b,int((b-a)/.085)+1),np.linspace(y0,y1,int((y1-y0)/.075)+1),lambda P:np.c_[P[:,2]*o,P[:,1]]/2.4,lambda P:np.clip(-.1-.3*lump(P,1.1,1.,4),-1,1),[-o,0,0],depth)
# ---------- the pieces ----------
def start(s):
    X=s.X['start'];s.F+=[f for f in s.rooms([[X-3.7,0,-9.5,X+3.7,4.3,6.2],[X-1.5,0,-10.4,X+1.5,2.9,-9.5]]) if not(f[0]==2 and abs(f[2]+10.4)<.01)]
    with s.piece('start'):
        s.vault(-3.7,3.7,6.2,-9.5,2.6,4.25,ribs=(-.9,4.2,-6.0));s.doorway(0,3.0,2.9,-9.5,-10.4,1.75);s.shell(10.4,16.);s.sweep('floor',9.4,10.5,[(-1.6,-.02),(1.6,-.02)],.4,(3.2,3.2),-.4,False,True,.0)
        s.casks(-2.75,0,-2.2,1.5708,3,True);s.casks(2.75,0,-5.6,-1.5708,2,True);s.crate(2.7,0,2.6,.3,.8);s.crate(2.65,.82,2.55,-.25,.55,.4);s.crate(-2.8,0,3.6,-.2,.7);s.rack(3.45,0,-.9,-1.5708,2.4)
        for x,z,ry in((-3.66,1.2,1.5708),(3.66,-3.4,-1.5708),(-3.66,-6.6,1.5708),(3.66,4.4,-1.5708),(1.9,-9.46,0),(-1.9,-9.46,0)):s.sconce(x,1.85,z,ry,5.5)
        # the buffer behind the wagon, and the door that somebody bolted
        for o in(-1,1):s.beam([o*.55,0,3.7],[o*.55,1.05,3.7],.16,.16);s.beam([o*.55,.05,4.6],[o*.55,.95,3.75],.12,.12)
        s.beam([-.95,.86,3.58],[.95,.86,3.58],.22,.14,'red')
        for i in range(8):s.add('oak',put(put(board(2.6,.27,.06,.006,.004,5,R.uniform(-.5,-.1)),0,0,0,0,0,1.5708),-1.0+i*.285,1.3,6.10,np.pi))
        for y in(.5,1.35,2.2):s.add('iron',put(block(2.3,.09,.02,.004,(6,1,1),.001,.3,0,.64),0,y,6.05,np.pi))
        s.add('iron',put(block(2.9,.16,.10,.01,(6,1,1),.002,.3,.1,.64),0,1.75,5.98,np.pi));s.extra['webs']+=[[-3.6,2.4,6.1,0.,1.1],[3.6,2.3,-9.4,np.pi,1.]];s.rails(-.0,16.)
        s.P=np.r_[[[0,0,4.,0,0]],s.P] ;s.P=np.c_[np.zeros(41),np.zeros(41),np.linspace(3.4,0,41)*1.,np.zeros(41),np.zeros(41)];s.sweep_short();s.note()
def straight(s,k):
    with s.piece(k):
        s.rails(0,s.L);s.rib(0)
        if k=='brick':s.shell();s.lamp(3.6,-1);s.lamp(11.2,1);
        else:
            s.shell(mat='brick',tone=-.35);s.rib(5.);s.rib(10.)
            for o in(-1,1):
                for a in(.35,5.35,10.35):s.bone_wall(o,W_-.10,a,a+4.3,.50,1.74,.55);s.sweep('trim',a,a+4.3,[(o*(W_-.16),.40),(o*(W_-.16),.50),(o*W_,.50)],.5,(1.28,1.28),-.1,False,o>0)
            for d,o in((1.4,-1),(3.3,-1),(6.6,1),(8.5,1),(11.6,-1),(13.2,-1)):p,f,r,u=s.at_(d);q=p+r*o*(W_-.11);s.light_(q[0],.50,q[2],R.uniform(.06,.15),3.6)
        s.note()
def bend_(s):
    with s.piece('bend'):s.rails(0,s.L);s.rib(0);s.rib(7.5);s.shell();s.arrows(1,(2.6,5.2,9.6,12.4));s.lamp(1.3,1,2.0);s.lamp(6.5,1,2.0);s.lamp(11.0,1,2.0);s.note()
def tip(s,k):
    with s.piece(k):s.rails(0,s.L);s.rib(0);s.shell(step=.24);s.lamp(3.0,-1,1.9);s.lamp(9.,1,1.9);s.note()
ROCK=[(-1.72,-.20),(-1.86,.25),(-1.95,.7),(-1.96,1.1),(-1.88,1.5),(-1.75,1.92),(-1.55,2.3),(-1.24,2.67),(-.85,2.95),(-.38,3.12),(.1,3.15),(.57,3.06),(1.0,2.9),(1.37,2.59),(1.65,2.2),(1.86,1.77),(1.95,1.3),(1.94,.89),(1.85,.5),(1.70,-.20)]
def mine(s,k):
    with s.piece(k):
        L=s.L;s.rails(0,L);s.sweep('wall',0,L,ROCK,.34,(5.6,2.8),lambda P:np.clip(-.55-.35*lump(P,1.6,1.,3)-.2*sm(.8,0,P[:,1]),-1,1),False,False,.13,True);s.sweep('earth',0,L,[(-1.95,-.04),(-1.,-.02),(0,-.03),(1.,-.02),(1.95,-.04)],.35,(3.2,3.2),-.35,False,True,.05)
        n=3 if k=='mine' else 4
        for i in range(n):
            d=.05+i*L/n;p,a=s.frame_at(d)
            with s.at(*p,a):
                for o in(-1,1):s.beam([o*1.60,-.05,0],[o*1.42,2.48,0],.20,.20);s.beam([o*1.46,1.85,0],[o*.95,2.46,0],.13,.12)
                s.beam([-1.72,2.58,0],[1.72,2.58,0],.26,.24);s.add('iron',put(block(.26,.05,.05,.006,(1,1,1),.001,.2,0,.64),-1.42,2.42,.10),put(block(.26,.05,.05,.006,(1,1,1),.001,.2,0,.64),1.42,2.42,.10))
            # boards against the roof, as far as there was wood
            for x in np.linspace(-1.25,1.25,7):
                if R.random()<.72:m=d+L/n/2;q,f,r,u=s.at_(m);b=board(L/n+.3,.28,.035,.006,.008,6,R.uniform(-.6,-.2));M=np.array([-f,u,r]) if False else np.array([f,u,np.cross(f,u)]);s.add('oak',(b[0]@M+q+r*x+u*(2.755+R.uniform(0,.03)-.10*abs(x)*0),b[1]@M,*b[2:]))
            o=1 if k=='minebend' else (-1)**i;q,f,r,u=s.at_(d);c=q+r*o*1.40+u*1.55+(-f)*.12;s.sconce(*c,a,5.2,.15)
        if k=='minebend':s.arrows(1,(2.1,5.4,8.9,12.2),1.72,1.35)
        for _ in range(26):
            d=R.uniform(.3,L-.3);o=R.choice([-1,1]);q,f,r,u=s.at_(d);z=.05+.16*R.random()**2;c=q+r*o*R.uniform(1.05,1.7);s.add('coal',put(KT.chunk(z*.9,R.uniform(-.3,.2)),c[0],c[1]+z*.35,c[2],R.uniform(0,6)))
        s.note()
CAVE=12.5
def cave(s,k):
    """a hole under the hill, so large that the candles do not reach the other side"""
    with s.piece(k):
        L=s.L;s.rails(0,L,-11.);n=int(L/.55);M_=105;A=np.linspace(0,2*np.pi,M_);D=np.linspace(0,L,n+1);P=[];C=[]
        for d in D:
            p,f,r,u=s.at_(d);e=np.sin(np.pi*d/L)**.5;q=np.c_[np.cos(A)*3,np.sin(A)*3,np.full(M_,d*.22+s.X[k])];w=1+e*(.20*lump(q,1.6,1.,31)+.07*lump(q,.6,1.,32)+.022*lump(q,.25,1.,33));R0=CAVE*w*(1-.22*np.clip(-np.sin(A),0,1)*0);P.append(p+np.outer(np.cos(A)*R0,r)+np.outer(np.sin(A)*R0*.92+.8,u));C.append(np.tile(p+[0,.8,0],(M_,1)))
        P=np.concatenate(P);C=np.concatenate(C);I=grid(M_-1,n);N=np.zeros_like(P);F_=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);F_*=np.sign((F_*(C-P)[I[:,0]]).sum(1))[:,None];[np.add.at(N,I[:,j],F_) for j in range(3)];N=unit(N);a=np.tile(A,n+1);dd=np.repeat(D,M_);s.add('wall',(P,N,np.c_[dd/5.6,a*CAVE/5.6],np.clip(-.6-.3*lump(P,3.,1.,3),-1,1),outward(P,N,I)))
        for _ in range(int(L*1.2)):
            d=R.uniform(0,L);v=R.uniform(.9,2.24);p,f,r,u=s.at_(d);h=R.uniform(1.,4.2);c=p+r*np.cos(v)*CAVE*.97+u*(np.sin(v)*CAVE*.89+.8)
            if abs(np.cos(v)*CAVE)<1.6:h=min(h,2.2)
            t=np.linspace(0,1,7);s.add('wall',rod(np.c_[c[0]+R.normal()*.05*t,c[1]+.6-h*t,c[2]+R.normal()*.05*t],.05+.26*h/4*(1-t)**1.3,7,2.8,-.45))
        for i,d in enumerate(np.arange(1.8,L,6.3)):
            o=(-1)**i;p,f,r,u=s.at_(d);c=p+r*o*1.22;s.beam(c+[0,-.3,0],c+[0,1.05,0],.09,.09);s.light_(c[0],c[1]+1.05,c[2],.14,6.5)
        # somebody keeps fires on the ledges, far away
        for d,o,y,i in((4.,-1,-3.4,70.),(11.,1,2.6,60.),(17.5,-1,3.6,60.),(20.5,1,-4.4,70.)):
            if d<L-1:
                p,f,r,u=s.at_(d);x=CAVE*.80*np.sqrt(max(.1,1-((y-.8)/(CAVE*.9))**2));c=p+r*o*x+u*y
                for _ in range(7):s.add('wall',put(rock(R.uniform(.35,.75),.6,1,R.uniform(-.7,-.3),5.6),*(c+[R.uniform(-.8,.8),-.85,R.uniform(-.8,.8)]),R.uniform(0,6)))
                s.extra['flames'].append([round(float(v),3) for v in(*(c-r*o*.1),i)])
        # a rail of rope and posts on both sides
        for o in(-1,1):
            for d in np.arange(.6,L,2.1):p,f,r,u=s.at_(d);c=p+r*o*1.22;s.beam(c+[0,-.25,0],c+[0,.82,0],.07,.07)
            m=[s.at_(d) for d in np.linspace(0,L,int(L/.35))];s.add('cloth',rod(np.array([p+r*o*1.22+[0,.78-.10*np.sin(np.pi*((i*.35-.6)%2.1)/2.1),0] for i,(p,f,r,u) in enumerate(m)]),.018,5))
        if k=='bridgebend':
            for d in(3.2,7.4,11.6,15.8):
                p,f,r,u=s.at_(d);c=p+r*1.35+u*1.15;a=np.arctan2(-r[0],-r[2])
                s.beam(c+[0,-1.4,0],c+[0,.3,0],.10,.10)
                with s.at(*c,a):s.add('black',put(block(.95,.62,.03,.006,(3,2,1),.002,.3,-.2,2.4),0,.1,.05));[s.add('cream',put(block(.52,.12,.016,.004,(2,1,1),.001,.2,.5,2.4),.02,.1+q*.150,.078,0,0,q*.70)) for q in(-1,1)]
        s.note()
def mouth(s,k):
    """the wall of the cave with the hole of a tunnel in it. in = you come out of the tunnel here"""
    with s.piece(k):
        g=-1 if k=='mouthin' else 1;s.rails(0,s.L);s.shell();A=np.linspace(0,2*np.pi,61);o=[];c=np.array(s.sec());i=np.linspace(0,len(c)-1,41);hole=np.c_[np.interp(i,np.arange(len(c)),c[:,0]),np.interp(i,np.arange(len(c)),c[:,1])];hole=np.r_[hole,np.c_[np.linspace(W_,-W_,21)[1:],np.full(20,-.02)]];z=-s.L if g<0 else 0.
        m=len(hole);a=np.arctan2(hole[:,1]-.8,hole[:,0]);far=np.c_[np.cos(a)*CAVE*1.2,.8+np.sin(a)*CAVE*1.1];n=12;P=[]
        for t in np.linspace(0,1,n+1):q=hole*(1-t**1.3)+far*t**1.3;P.append(np.c_[q,np.full(m,z)])
        P=np.concatenate(P);d=np.linalg.norm(P[:,:2]-[0,1.2],axis=1);P[:,2]+=g*(-.5*sm(2.2,7.,d)*(1+lump(P,2.4,.8,12))-.12*lump(P,.9,1.,13)*sm(1.9,2.6,d));N=np.tile([0,0,float(g)*1.],(len(P),1))*(-1 if g<0 else 1);N=np.tile([0,0,-1. if g<0 else 1.],(len(P),1));s.add('wall',(P,N,P[:,:2]/[5.6,2.8],np.clip(-.5-.3*lump(P,2.,1.,3),-1,1),outward(P,N,grid(m-1,n))))
        with s.at(0,0,z,np.pi if g<0 else 0):s.arch(0,mouth_(),-.0,.34,.5,.40,True,.25,edge=False)
        s.note()
def bones_(s,k):
    with s.piece(k):
        s.rails(0,s.L);w,h,t=2.15,2.0,3.75;v=np.linspace(0,np.pi,13)
        s.sweep('brick',0,s.L,[(-w*np.cos(q),h+(t-h)*np.sin(q)) for q in v],.3,(2.4,2.4),lambda P:np.clip(-.4-.3*lump(P,1.3,1.,3),-1,1),False,False,.03,True);s.sweep('floor',0,s.L,[(-w,-.02),(-1,-.02),(0,-.02),(1,-.02),(w,-.02)],.4,(3.2,3.2),-.45,False,True,.02)
        for o in(-1,1):
            s.bone_wall(o,w,0,s.L,.30,h+.05);s.sweep('trim',0,s.L,[(o*(w-.26),-.02),(o*(w-.26),.30),(o*(w-.24),.33),(o*w,.33)],.5,(1.28,1.28),-.1,False,o>0)
            for d in(0.,5.,10.):s.column(o*(w-.10),-d,.15,.0,h+.02,.40,.36,n=12)
        for d in(0.,5.,10.):s.rib(d,w-.02,h,t,.28,.40)
        if k=='bonesend':
            # the hall is wider and higher than the tunnel behind it
            i=mouth_();o=mouth_(w+.12,h,t+.12);o[[0,-1],1]=-.05;m=7;P=np.concatenate([np.c_[i*(1-v)+o*v,np.full(len(i),-s.L)] for v in np.linspace(-.04,1,m)]);N=np.tile([0,0,1.],(len(P),1));s.add('wall',(P,N,P[:,:2]/[5.6,2.8]+.3,np.clip(-.35-.3*lump(P,1.5,1.,3),-1,1),outward(P,N,grid(len(i)-1,m-1))))
        for d,o in((1.5,-1),(2.1,-1),(3.4,1),(6.4,1),(7.2,1),(8.6,-1),(11.4,-1),(12.2,-1),(13.5,1)):s.light_(o*(w-.13)+R.normal()*.02,.33,-d,R.uniform(.06,.2),3.8)
        for d,o in((2.8,-1),(7.9,1),(12.9,-1),(4.1,1)):s.extra['heads'].append([o*(w-.14),.33,-d,-o*1.5708+R.uniform(-.3,.3),.22])
        s.note()
def pipes_(s):
    with s.piece('pipes'):
        s.rails(0,s.L);s.shell(tone=-.6);s.rib(0);s.iron_pipe(-1.42,2.12,.16);s.iron_pipe(-1.56,1.70,.075,every=3.7);s.iron_pipe(1.38,.42,.22,every=3.3);s.iron_pipe(1.55,2.05,.10,every=2.9);s.iron_pipe(-1.58,.28,.09,every=4.)
        for d in(4.4,11.9):
            p,f,r,u=s.at_(d);c=p+r*-1.70+u*1.02
            with s.at(*c,1.5708):
                s.add('ember',put(block(.62,.46,.03,.004,(3,2,1),0,0,0,.64),0,0,-.01));[s.add('iron',put(block(.05,.56,.05,.006,(1,2,1),.001,.2,0,.64),x,0,.035)) for x in np.linspace(-.28,.28,6)];s.add('iron',*[put(block(.80,.09,.08,.008,(3,1,1),.002,.3,0,.64),0,v*.29,.03) for v in(-1,1)],*[put(block(.09,.66,.08,.008,(1,3,1),.002,.3,0,.64),v*.37,0,.03) for v in(-1,1)])
            s.extra['flames'].append([round(float(v),3) for v in(c[0]+.28,c[1],c[2],13.)]);s.mods['pipes'].setdefault('fire',[]).append([round(float(c[0]+.06),3),round(float(c[1]),3),round(float(c[2]),3)])
        for d,y,o in((7.8,1.62,1),(2.0,1.35,1)):
            i,f_=gauge(.17);p,f,r,u=s.at_(d);c=p+r*o*1.66+u*y;s.add('iron',put(i,*c,-1.5708));s.add('wax',put(f_,*c,-1.5708));s.add('iron',put(pipe([[0,-.15,0],[0,-.9,0]],.022),*c))
        for d in(1.,9.4):
            p,f,r,u=s.at_(d);c=p+r*-1.42+u*2.12;s.add('iron',put(lathe([(.02,-.02),(.10,-.02),(.11,0),(.10,.02),(.02,.02)],14,(.64,.64)),c[0]+.30,c[1],c[2],0,0,1.5708));s.add('iron',rod([c,c+[.30,0,0]],.03,7));s.mods['pipes'].setdefault('steam',[]).append([round(float(v),3) for v in(c[0]+.3,c[1]-.05,c[2])])
        s.note()
def flood_(s):
    with s.piece('flood'):
        s.rails(0,s.L,-1.);s.shell(lo=-1.0,floor='floor',tone=-.75);s.rib(0)
        for d,o in((3.2,-1),(10.8,1)):s.lamp(d,o,1.85)
        for d in(1.7,6.1,8.3,13.1):
            for o in(-1,1):
                if R.random()<.7:p,f,r,u=s.at_(d);n=int(R.integers(3,6));[s.add('leaf',rod([p+r*o*(W_-.06)+[0,2.1,0]+(-f)*i*.06,p+r*o*(W_-.10)+[0,2.1-R.uniform(.3,.9),0]+(-f)*i*.06],[.010,.004],4,.64,-.2)) for i in range(n)]
        s.mods['flood']['water']=[-.16];s.note()
def fork_(s):
    """two ways. Both are right, and both are wrong"""
    with s.piece('fork'):
        A=s.P.copy();B=A*[-1,1,1,-1,1];w=W_+.02
        def beside(P,Q):
            """how far to the side of the rails Q these points lie, and which way that is"""
            d=((P[:,None,[0,2]]-Q[None,::2][...,[0,2]])**2).sum(-1);i=d.argmin(1);q=Q[::2][i];r=np.c_[np.cos(q[:,3]),-np.sin(q[:,3])];return ((P[:,[0,2]]-q[:,[0,2]])*r).sum(1),r
        T_=TOP+.15
        for me,other in((A,B),(B,A)):
            s.P=me;n={k:len(v) for k,v in s.parts.items()};s.shell(w=w,top=T_,step=.16)
            for k,v in s.parts.items():
                for j in range(n.get(k,0),len(v)):
                    P,N,UV,W,I=v[j];x,r=beside(P,other);P=P.copy()
                    if k=='floor':
                        if me is A:continue
                        ins=np.abs(x)<w-.03;go=np.where(ins,np.sign(x)*w-x,0);P[:,[0,2]]+=r*go[:,None]
                    else:
                        # a wall inside the other tunnel is gone; where both meet, its edge lies on the skin of the other
                        u=np.abs(x)/w;q=np.maximum(0,P[:,1]-H_)/(T_-H_);rr=np.hypot(u,q);ins=rr<(.955 if me is A else 1.035);ins=ins&(P[:,2]<-5.3) if me is A else ins|(P[:,2]>-5.5);rr=np.maximum(rr,.05);go=np.where(ins,x/rr-x,0);P[:,[0,2]]+=r*go[:,None];P[:,1]+=np.where(ins&(q>0),(q/rr-q)*(T_-H_),0)
                    v[j]=(P,N,UV,W,I[~ins[I].all(1)])
            s.rails(0. if me is A else 5.7,s.L-.05)
        s.P=A;s.rib(0);z=-13.35
        # the pillar between both ways, and the sign
        s.column(0,z-.15,.42,0,2.45,.5,.42,n=20,tone=-.1)
        s.add('black',put(block(2.5,.86,.05,.008,(6,3,1),.003,.3,-.1,2.4),0,1.92,z+.50))
        for o in(-1,1):
            s.add('cream',put(block(.56,.10,.02,.004,(3,1,1),.001,.2,.5,2.4),o*.62,1.70,z+.535));[s.add('cream',put(block(.28,.10,.02,.004,(2,1,1),.001,.2,.5,2.4),o*.86,1.70+q*.08,z+.536,0,0,-o*q*.75)) for q in(-1,1)]
            s.beam([o*1.05,0,z+.42],[o*1.05,2.4,z+.42],.09,.09);s.sconce(o*.42,1.25,z+.25,0,6.5,.2)
        s.sconce(-1.72,1.9,-2.6,1.5708,5.5);s.sconce(1.72,1.9,-2.6,-1.5708,5.5);s.P=A;s.lamp(12.2,-1,1.9);s.P=B;s.lamp(12.2,1,1.9);s.extra['heads'].append([0,2.45,z-.15,0,.46]);s.P=A;s.note()
def exit_(s):
    with s.piece('exit'):s.rails(0,s.L);s.shell();s.rib(0);s.rib(7.);s.lamp(3.2,-1);s.lamp(9.6,1);s.note()
def yard_(s):
    """outside. The clock stops at the gate"""
    X=s.X['yard']
    with s.piece('yard'):
        L=s.L;s.rails(0,L-5.);U=np.linspace(-26,26,110);Z=np.linspace(3.,-L-10,118);zz,xx=np.meshgrid(Z,U,indexing='ij');P=np.c_[xx.ravel(),np.zeros(xx.size),zz.ravel()];d=np.abs(P[:,0]);h=(.20*lump(P,5.,1.,4)+.045*lump(P,1.4,1.,6)+.012*lump(P,.4,1.,7))*sm(.9,3.4,d)+1.6*sm(8,20,d)-.03-.0*d;h=h+5.2*sm(1.6,5.5,d)*sm(-5.5,.5,P[:,2])+4.0*sm(-3.,2.,P[:,2])*(d>1.8);P[:,1]=h;g=h.reshape(zz.shape);gz,gx=np.gradient(g,Z,U);N=unit(np.c_[-gx.ravel(),np.ones(g.size),-gz.ravel()]);keep=outward(P,N,grid(109,117));c=P[keep].mean(1);keep=keep[~((np.abs(c[:,0])<1.9)&(c[:,2]>-.4))];s.add('earth',(P,N,P[:,[0,2]]/3.2,np.clip(.05+.2*lump(P,1.9,1.,8),-1,1),keep));s.ground=lambda x,z:float(nd.map_coordinates(g,[[(z-Z[0])/(Z[-1]-Z[0])*117],[(x+26)/52*109]],order=1)[0])
        # the mouth of the tunnel in the hill
        with s.at(0,0,-.6,np.pi):s.arch(0,mouth_(),-.0,.42,.9,.44,True,.45,edge=False)
        for i in range(34):a=R.uniform(0,np.pi);q=2.3+R.uniform(0,.9);z=.25+.25*R.random();s.add('wall',put(rock(z,.7,1,R.uniform(-.6,-.1),5.6),-np.cos(a)*q,.2+np.sin(a)*(q+.9),-.75+R.uniform(-.2,.3),R.uniform(0,6)))
        s.P=s.ways['yard'][:12];s.shell(0,1.0);s.P=s.ways['yard']
        # the gate, where you are free
        zg=-16.
        for o in(-1,1):
            s.add('trim',*[put(block(.72,.44,.72,.02,(2,1,2),.005,.5,R.uniform(-.3,.1)),o*2.25+R.uniform(-.01,.01),.2+i*.445,zg) for i in range(7)]);s.add('trim',put(block(.96,.16,.96,.02,(2,1,2),.005,.5,0.),o*2.25,3.28,zg),put(lathe([(0,0),(.34,0),(.30,.10),(.16,.16),(.30,.34),(.34,.52),(.24,.72),(0,.80)],18,(1.28,1.28)),o*2.25,3.36,zg));s.sconce(o*1.86,1.9,zg+.0,-o*1.5708 if False else (1.5708 if o<0 else -1.5708),7.,.2);s.sconce(o*2.25,2.0,zg+.37,0,7.,.2)
        a=np.linspace(0,np.pi,21)
        for r_,w in((1.95,.03),(1.66,.022)):s.add('iron',rod(np.c_[-np.cos(a)*r_,3.05+np.sin(a)*r_*.55,np.full(21,zg)],w,8))
        for v in np.linspace(.25,np.pi-.25,11):s.add('iron',rod([[-np.cos(v)*1.66,3.05+np.sin(v)*1.66*.55,zg],[-np.cos(v)*1.95,3.05+np.sin(v)*1.95*.55,zg]],.012,5))
        for o in(-1,1):
            for i in range(54):x=o*(2.75+i*.20);y0=s.ground(x,zg);big=i%12==0;s.add('iron',put(block(.03 if not big else .07,1.7 if not big else 2.05,.03 if not big else .07,.005,(1,1,1),0,0,0,.64),x,y0+.75,zg,0,R.uniform(-.02,.02),R.uniform(-.03,.03)))
            for v in(.25,1.35):s.add('iron',rod([[o*x,s.ground(o*x,zg)+v,zg] for x in np.linspace(2.6,13.5,14)],.018,5))
        # buffers at the very end
        ze=-L+4.6
        for o in(-1,1):s.beam([o*.55,0,ze],[o*.55,1.05,ze],.16,.16);s.beam([o*.55,.05,ze-.9],[o*.55,.95,ze-.05],.12,.12)
        s.beam([-.95,.86,ze+.12],[.95,.86,ze+.12],.22,.14,'red');G=[];q=np.random.default_rng(8)
        for _ in range(90):
            x=q.uniform(-15,15);z=q.uniform(-L-4,-5)
            if abs(x)<2.6 or abs(z-zg)<1.6 or len(G)>=30 or any(abs(x-g_[1])<1.5 and abs(z-g_[3])<1.4 for g_ in G):continue
            G.append([['stone','cross','stone','cross','trough','coffin'][int(q.integers(6))],round(x,2),round(s.ground(x,z)-.04,3),round(z,2),round(float(q.uniform(-.5,.5)),2),round(float(q.uniform(.38,.52)),3),round(float(q.uniform(-.14,.14)),3)])
        s.mods['yard']['graves']=G
        for i,(x,z,h_) in enumerate(((-6.5,-9.,5.6),(7.4,-11.5,6.2),(-8.5,-24.,6.6),(6.2,-29.,5.2),(-5.6,-38.,5.8),(9.5,-41.,6.4))):deadtree(s,x,s.ground(x,z)-.1,z,h_,i+11)
        for x,z,i in((-3.6,-12.,5.),(3.4,-20.,5.),(-3.2,-29.,5.),(3.8,-36.,5.)):s.light_(x,s.ground(x,z)-.01,z,.15,i)
        s.note()
def build(tex):
    s=Train(tex);s.still=True;s.sweep_short=lambda:(s.rails(0.,3.9))
    start(s);[straight(s,k) for k in('brick','niche')];bend_(s);tip(s,'dip');tip(s,'crest');mine(s,'mine');mine(s,'minebend');cave(s,'bridge');cave(s,'bridgebend');mouth(s,'mouthin');mouth(s,'mouthout');bones_(s,'bones');bones_(s,'bonesend');pipes_(s);flood_(s);fork_(s);exit_(s);yard_(s)
    s.rock(lambda i,v:.16,more=s.F);Y=s.X['yard'];C=s.X['bridge'];C2=s.X['bridgebend'];s.q['moons']=[{'from':[Y+5.,22.,-72.],'to':[Y,0.,-20.],'w':.80,'i':74.}]
    s.cells=[[k,[x-FAR/2+.1,-60,-90],[x+FAR/2-.1,60,60]] for k,x in s.X.items()]
    for k,x in s.X.items():s.mods[k]['flames']=[[round(f[0]-x,3),*f[1:]] for f in s.extra['flames'] if abs(f[0]-x)<FAR/2]
    s.extra={**s.extra,'mods':s.mods,'X':s.X,'flames':s.extra['flames']};return s
def open_air(dir,J):
    """how closed in every spot is on what moves: the inside of the wagon is darker than its rim"""
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    G={};n=64;i=np.arange(n)+.5;z=np.sqrt(1-i/n);f=i*2.399963;D=np.stack([np.sqrt(i/n)*np.cos(f),np.sqrt(i/n)*np.sin(f),z],1)
    for p in J['parts']:
        k=p['name'].split('-')[0]
        if k in('wagon','beam','pipe','spine','door','cage','rock','axe','loco','rider','spider','frame'):G.setdefault('axe' if k=='frame' else k,[]).append(p['name'])
    for k,l in G.items():
        r=lambda q,e,t,w:np.fromfile(f'{dir}/parts/{q}.{e}',t).reshape(-1,w);sc=rs.EmbreeScene();keep=[TriangleMesh(sc,r(q,'pos',np.float32,3)[r(q,'idx',np.uint32,3)].astype(np.float32)) for q in l]
        for q in l:
            P,N=r(q,'pos',np.float32,3),unit(r(q,'nor',np.float32,3));C=r(q,'col',np.uint8,4);o=[]
            for a in range(0,len(P),20000):
                p_,n_=P[a:a+20000],N[a:a+20000];u=unit(np.cross(n_,np.where(np.abs(n_[:,:1])<.8,[[1.,0,0]],[[0,1.,0]])));e=np.cross(n_,u);ray=np.einsum('rk,nkj->nrj',D,np.stack([u,e,n_],1)).reshape(-1,3);d=sc.run(np.repeat(p_+n_*.004,n,0).astype(np.float32),ray.astype(np.float32),query='DISTANCE');o.append(np.sqrt(np.clip(d/.9,0,1)).reshape(-1,n).mean(1))
            C[:,2]=np.uint8(np.clip(.08+.95*np.concatenate(o),0,1)*255);C.tofile(f'{dir}/parts/{q}.col')
if __name__=='__main__':
    tex,dir=sys.argv[1:3];s=build(tex)
    if len(sys.argv)>3 and sys.argv[3]=='dry':print({k:sum(len(q[4]) for q in v) for k,v in s.parts.items()});sys.exit()
    import things as TH;rays=int(sys.argv[3]) if len(sys.argv)>3 else 128;room.moving=TH.moving;s.light=lambda rays=rays,f=s.light:f(rays);room.out(s,dir);f=dir+'/parts/parts.json';J=json.load(open(f));J['extra'].pop('flames');open_air(dir,J);T={'iron':70000,'wax':20000,'bones':30000,'wall':110000,'oak':60000,'earth':22000,**TH.TRIS}
    for p in J['parts']:
        if p['mat']=='rail':p['mat']='iron'
        if p['name'] in T:p.update(tris=T[p['name']],err=.03)
    json.dump(J,open(f,'w'))
