"""python ride.py texdir outdir : everything that stands still along The Spook Ride, and the light of its candles and bulbs. Where the rails go is in the-spook-ride/rules.js.
In metres; x to the right, y up, and the ride begins towards -z."""
import sys,os,json,subprocess,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../crypt',HERE+'/../cellar']
import rock as K
from wall import *
from clay import Clay,rot
from pieces import skull_
K.SIZE.update(red=(2.4,1.2),cream=(2.4,1.2),night=(2.4,1.2),black=(2.4,1.2),gold=(.64,.64),skin=(1.28,1.28),earth=(3.2,3.2),glow=(.64,.64),cloth=(1.28,1.28));K.GREY.update(red=.07,cream=.26,night=.05,black=.015,gold=.35,skin=.38,earth=.06,glow=.5,cloth=.05,mirror=.0)
GAME=os.path.abspath(HERE+'/../../the-spook-ride')
def cut(l,q):return K.cut(l,q)
class Ride(Crypt):
    def __init__(s,tex):
        s.name='ride';s.P=np.array(json.loads(subprocess.check_output(['node','--input-type=module','-e',f"import('{GAME}/rules.js').then(m=>console.log(JSON.stringify(m.PATH.map(p=>[...p].map(v=>+v.toFixed(4))))))"])));s.q=dict(solids=[dict(a=[900,900,900],b=[901,901,901])],panels=[],water=[],moons=[]);s.parts={};s.extra=dict(flames=[],windows=[],webs=[],heads=[],bulbs=[],mirrors=[]);s.H=np.load(tex+'/wall.npy');s.H=s.H-s.H.mean();s.tex={k:np.load(f'{tex}/{k}.npy') for k in('brick','bones')}
    def at_(s,d):
        """the rails after d metres: place, forward, right, up"""
        i=min(len(s.P)-2,max(0,d/.1));j=int(i);f=i-j;p=s.P[j]*(1-f)+s.P[j+1]*f;a,g=p[3],p[4];F=np.array([-np.sin(a)*np.cos(g),np.sin(g),-np.cos(a)*np.cos(g)]);Rr=np.array([np.cos(a),0,-np.sin(a)]);return p[:3],F,Rr,np.cross(Rr,F)
    def sweep(s,mat,a,b,sec,step=.25,uv=(1.28,1.28),tone=0.,closed=True,inside=False,wob=0.,smooth=False):
        """a shape sec = [(right, up), …] that follows the rails from a to b. smooth = it bends, it has no edges"""
        n=max(2,int(round((b-a)/step)));d=np.linspace(a,b,n+1);fr=[s.at_(v) for v in d];c=np.array(sec,float);c=np.r_[c,c[:1]] if closed else c;e=np.diff(c,axis=0);l=np.hypot(*e.T);P=[];N=[];UV=[];I=[];o=0;L=np.r_[0,np.cumsum(l)]
        M=np.c_[e[:,1],-e[:,0]]/np.maximum(l,1e-9)[:,None]*(-1 if inside else 1)
        for k in range(len(e)):
            for v in(0,1):
                m=M[k];j=k+(1 if v else -1);m=unit(m+M[j%len(e)]) if smooth and (closed or 0<=j<len(e)) and m@M[j%len(e)]>.6 else m;q=c[k+v];P.append(np.array([p+r*q[0]+u*q[1] for p,f,r,u in fr]));N.append(np.array([r*m[0]+u*m[1] for p,f,r,u in fr]));UV.append(np.c_[d/uv[0],np.full(n+1,L[k+v]/uv[1])])
            i=np.arange(n)+o;I+=[np.c_[i,i+1,i+n+2],np.c_[i,i+n+2,i+n+1]];o+=2*(n+1)
        P=np.concatenate(P);N=np.concatenate(N);I=np.concatenate(I)
        if wob:P=P+N*lump(P,1.1,wob,7)[:,None]
        s.add(mat,(P,N,np.concatenate(UV)+R.random(2),tone(P) if callable(tone) else np.full(len(P),tone+0.),outward(P,N,I)))
    def rails(s,a,b,high=False):
        """two rails on sleepers; high = a bridge of beams underneath, down to the height high"""
        for o in(-.30,.30):
            for w,h,v in((.034,.022,.079),(.010,.050,.045),(.070,.012,.014)):y=.085+v-.012;s.sweep('iron',a,b,[(o-w/2,y-h/2),(o+w/2,y-h/2),(o+w/2,y+h/2),(o-w/2,y+h/2)],.3,(.64,.64),.25 if v>.07 else -.1)
        for d in np.arange(a+.3,b,.66):
            p,f,r,u=s.at_(d+R.uniform(-.03,.03));ry=np.arctan2(-r[2],r[0]);q=board(1.14+R.uniform(-.05,.05),.17,.10,.012,.006,2,R.uniform(-.55,-.25));q=put(q,0,0,0,0,1.5708);s.add('oak',(q[0]@np.array([r,u,-f])+p+u*.040,q[1]@np.array([r,u,-f]),*q[2:]))
            for o in(-.30,.30):k=block(.15,.02,.10,.004,(1,1,1),0,0,0,.64);s.add('iron',(k[0]@np.array([r,u,-f])+p+u*.098+r*o,k[1]@np.array([r,u,-f]),*k[2:]))
        if high is not False:
            for o in(-.52,.52):s.sweep('oak',a,b,[(o-.07,-.25),(o+.07,-.25),(o+.07,-.01),(o-.07,-.01)],.8,(2.4,1.2),-.35)
            for d in np.arange(a+.6,b-.2,2.1):
                p,f,r,u=s.at_(d);y=high
                for o in(-1,1):
                    t=p+r*o*.52+[0,-.24,0];e=p+r*o*1.02;e[1]=y;s.beam(t,e,.17,.17)
                s.beam(p-r*.95+[0,-.36,0],p+r*.95+[0,-.36,0],.20,.15);m=(p[1]-.3+y)/2;k=(p[1]-m)/(p[1]-y);s.beam([*(p-r*(.55+.5*k))[[0]],m,(p-r*(.55+.5*k))[2]],[*(p+r*(.55+.5*k))[[0]],m,(p+r*(.55+.5*k))[2]],.14,.12);a0=p-r*(.52+.5*k);b0=p+r*.55;s.beam([a0[0],m,a0[2]],[b0[0],p[1]-.35,b0[2]],.11,.07)
    def beam(s,a,b,w,h,mat='oak',tone=None):
        """a timber from a to b"""
        a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);x=(b-a)/L;z=unit(np.cross(x,[0,1,0] if abs(x[1])<.95 else [1,0,0]));y=np.cross(z,x);q=board(L,h,w,.012,.006,None,R.uniform(-.5,-.2) if tone is None else tone);M=np.array([x,y,z]);s.add(mat,(q[0]@M+(a+b)/2,q[1]@M,*q[2:]))
    def rooms(s,boxes):
        """boxes of air that run into each other: gives the walls around them, as rock() wants them"""
        F=[]
        for n,q in enumerate(boxes):
            for ax in range(3):
                a,b=K.FLAT[ax]
                for g in(1,-1):
                    c=q[ax] if g>0 else q[3+ax];l=[[q[a],q[b],q[3+a],q[3+b]]]
                    for m,p in enumerate(boxes):
                        if m!=n and p[ax]<c-g*1e-4<p[3+ax]:l=cut(l,[p[a],p[b],p[3+a],p[3+b]])
                    # two boxes with the same wall: only once
                        elif m<n and abs((p[ax] if g>0 else p[3+ax])-c)<1e-6:l=cut(l,[p[a],p[b],p[3+a],p[3+b]])
                    F+=[[ax,g,c,r] for r in l]
        return F
    def damp(s,P,N):return np.clip(-.12-.34*sm(-.5,1.5,lump(P,2.2,1.,92)+.3*lump(P,.5,1.,93)),-1,1)
    def planks(s,a,b,y0,y1,n,mats,w=.19,t=.028,tone=(-.35,.15)):
        """a wall of upright boards from a to b (x, z), looking along n; mats take turns"""
        a,b,n=np.array(a,float),np.array(b,float),np.array(n,float);L=np.linalg.norm(b-a);u=(b-a)/L;k=int(round(L/w));ry=np.arctan2(n[0],n[1]);h=y1-y0
        for i in range(k):
            c=a+u*L*(i+.5)/k;m=mats[i%len(mats)];s.add(m,put(put(board(h-R.uniform(0,.02),L/k-.004,t,.004,.006,max(2,int(h/.5)),R.uniform(*tone)),0,0,0,0,0,1.5708),c[0]+n[0]*t/2,(y0+y1)/2,c[1]+n[1]*t/2,ry))
    def bulb(s,x,y,z,c=0,i=.55,r=.045):
        """a bulb; c = which colour: 0 warm, 1 red, 2 green. It gives a little light of its own"""
        s.extra['bulbs'].append([round(float(v),3) for v in(x,y,z)]+[c]);s.extra['flames'].append([round(float(v),4) for v in(x,y,z,i)]) if i else 0
# ---------- what has a shape of its own ----------
def solid(c,tris=1.,k=1.,uv=1.28,tone=0.,at=(0,0,0),shade=None):
    """clay as a part of the building: k = metres per square"""
    v,n,f=c.mesh(.5);v=v*k+at;i=np.argmax(np.abs(n),1);t=np.where(i[:,None]==0,v[:,[2,1]],np.where(i[:,None]==1,v[:,[0,2]],v[:,:2]))/uv
    # every side gets its own piece of the picture, so points on a border are doubled
    w=np.argmax(np.abs(n[f].sum(1)),1);P=[];N=[];T=[];I=[];o=0
    for a in range(3):
        g=f[w==a]
        if not len(g):continue
        u,j=np.unique(g,return_inverse=True);q=v[u];P.append(q);N.append(n[u]);T.append(q[:,[2,1]]/uv if a==0 else q[:,[0,2]]/uv if a==1 else q[:,:2]/uv);I.append(j.reshape(-1,3)+o);o+=len(u)
    P=np.concatenate(P);return P,np.concatenate(N),np.concatenate(T),(shade(P) if shade else np.full(len(P),tone+0.)),np.concatenate(I)
def giant():
    """the way in: a skull as high as a house, with its mouth open. One square is 5.4 metres; the ground is y = 0"""
    s=Clay(1,2,.0125);s.lo=np.array([-.62,-.04,-.42]);n=[int(1.24/.0125),int(1.30/.0125),int(.98/.0125)];s.g=[(s.lo[i]+np.arange(n[i])*s.px).astype(np.float32) for i in range(3)];s.n=n;s.f={};s.on('skin')
    s.egg((0,.84,-.08),(.47,.36,.36),0);s.egg((0,.66,.02),(.36,.24,.30),.08)
    for o in(-1,1):s.egg((o*.47,.66,.10),(.09,.16,.20),.08,cut=True);s.rod([(o*.10,.595,.315),(o*.235,.590,.285),(o*.36,.620,.12),(o*.39,.66,-.06)],[.040,.068,.052,.040],.05,.02);s.rod([(o*.02,.80,.300),(o*.15,.855,.300),(o*.29,.79,.215)],[.036,.054,.040],.05,.02)
    s.egg((0,.530,.230),(.215,.085,.130),.05);s.rod([(0,.79,.30),(0,.70,.355)],[.040,.032],.04)
    for o in(-1,1):s.egg((o*.165,.700,.30),(.112,.105,.20),.025,rot(o*-.18,0,o*.14),True);s.egg((o*.032,.590,.335),(.030,.062,.10),.014,rot(o*-.22),True)
    # the mouth: a hole you can ride through, with the jaw down on the ground on both sides
    s.box((0,.235,.0),(.232,.245,.7),.03,.03,cut=True)
    for o in(-1,1):s.rod([(o*.375,.60,-.02),(o*.365,.33,.00),(o*.345,.08,.06),(o*.300,.03,.22),(o*.262,.02,.335)],[.050,.060,.072,.070,.058],.03,.03)
    for i in range(10):
        x=(i-4.5)*.0455;z=.318-.55*x*x
        if i!=3:s.box((x,.430,z),(.0195,.052,.020),.012,.008)
    for o in(-1,1):
        for i in range(5):z=.315-i*.062;x=.262+.014*i+.004*i*i;s.box((o*x,.102+.006*i,z),(.021,.040,.022),.012,.010,rot(0,0,0))
    return s.rough(.0032,.22,5)
# ---------- the ride, scene by scene ----------
def tree(s,x,z,ry,h=3.2,seed=1,mat='black',t=.022):
    """a dead tree, sawn out of a board"""
    q=np.random.default_rng(seed);c,w=np.cos(ry),np.sin(ry);l=[]
    def grow(a,d,L,r,n):
        b=a+d*L;l.append((a,b,r));
        if n==0:return
        for _ in range(2 if n>1 else 1+int(q.random()<.6)):e=np.arctan2(d[1],d[0])+q.uniform(-.75,.75);grow(b,np.array([np.cos(e),np.sin(e)*.9+.15]),L*q.uniform(.62,.85),r*.66,n-1)
    grow(np.array([0.,0.]),np.array([q.uniform(-.1,.1),1.]),h*.34,.17,4)
    for a,b,r in l:
        L=np.linalg.norm(b-a)+r*.5;e=np.arctan2(b[1]-a[1],b[0]-a[0]);m=(a+b)/2;s.add(mat,put(put(block(L,r,t,.003,(2,1,1),.002,0,0,2.4),m[0],m[1],0,0,0,e),x,0,z,ry))
def front(s):
    """outside: the skull, the striped boards on both sides, the booth, and the ground in front"""
    for o in(-1,1):
        for i in range(34):
            x=2.35+i*.165;top=4.9+.5*np.sin(i*.42)*.4;mat='red' if (i//4)%2 else 'cream';s.add(mat,put(put(board(top-.0,.160,.03,.004,.006,8,R.uniform(-.45,.1)),0,0,0,0,0,1.5708),o*x,top/2,-.32+R.uniform(-.006,.006)))
        for i in range(9):x=2.6+i*.66;y=5.02+.2*np.sin((x-2.35)/.165*.42);s.add('gold',put(lathe([(0,-.02),(.26,-.02),(.30,0),(.26,.025),(.20,.03),(.16,.055),(0,.07)],18,(.64,.64)),o*x,y,-.28,0,1.5708));s.bulb(o*x,y,-.17,1 if i%2 else 0,.5)
        for z in(-.1,):s.beam([o*8.05,0,z],[o*8.05,6.6,z],.20,.20)
        # platform
        for i in range(14):z=.5+i*.34;s.add('oak',put(board(1.75,.325,.045,.005,.008,3,R.uniform(-.55,-.1)),o*1.78,.225,z,0,-1.5708))
        for x in(1.0,2.6):s.beam([o*x,.14,.4],[o*x,.14,5.2],.10,.16)
        for z in(.7,2.8,4.9):s.beam([o*2.62,.1,z],[o*2.62,1.25,z],.09,.09,'red')
        for y in(.72,1.24):s.beam([o*2.62,y,.66],[o*2.62,y,4.94],.05,.07,'cream')
        # two poles with a string of bulbs
        s.beam([o*5.6,0,6.4],[o*5.6,5.4,6.4],.14,.14);t=np.linspace(0,1,13)
        for i,u in enumerate(t[1:-1]):x=o*(5.6+(3.4-5.6)*u);z=6.4-6.5*u;y=5.3+1.1*u-1.1*4*u*(1-u)*.55;s.bulb(x,y-.07,z,[0,1,2][i%3],.35)
        s.add('black',rod(np.c_[o*(5.6+(3.4-5.6)*t),5.3+1.1*t-1.1*4*t*(1-t)*.55,6.4-6.5*t],.009,5))
    # black boards around the doors: nobody has to see how it is done
    for o in(-1,1):
        for i in range(8):s.add('black',put(board(4.3,.155,.03,.004,.005,6,R.uniform(-.5,.0)),o*(1.46+i*.16),2.15,-.47,0,0,1.5708))
    for i in range(19):s.add('black',put(board(1.75,.155,.03,.004,.005,4,R.uniform(-.5,.0)),-1.43+i*.159,3.40,-.47,0,0,1.5708))
    g=giant();s.add('skin',solid(g,k=6.1,at=(0,0,-.55),shade=lambda P:np.clip(-.15-.55*sm(1.6,.0,P[:,1])+.25*lump(P,.8,1.,5),-1,1)))
    # the board with the name, above the forehead
    s.add('black',put(block(5.6,1.25,.10,.02,(8,2,1),.004,.2,0,2.4),0,7.75,-.15))
    for w,h,y,x in((5.76,.10,8.40,0),(5.76,.10,7.10,0),(.10,1.4,7.75,2.84),(.10,1.4,7.75,-2.84)):s.add('gold',put(block(w,h,.16,.02,(8 if w>1 else 1,1 if w>1 else 3,1),.003,.3,0,.64),x,y,-.10))
    for i in range(17):
        for y in(8.40,7.10):s.bulb(-2.72+i*.34,y,.02,0,.42 if i%2 else 0)
    for i in range(3):
        for x in(-2.84,2.84):s.bulb(x,7.43+i*.32,.02,0,.3)
    for x in(-2.3,2.3):s.beam([x,4.6,-.38],[x,8.4,-.38],.16,.16)
    # the booth of whoever sells the tickets
    for a,b,n in(((-5.15,1.5),(-3.75,1.5),(0,1)),((-3.75,1.5),(-3.75,.1),(1,0)),((-5.15,.1),(-5.15,1.5),(-1,0))):s.planks(a,b,0,1.05,n,('red','red','cream','cream'),.14);s.planks(a,b,2.05,2.5,n,('cream','red'),.14)
    for x in(-5.15,-3.75):
        for z in(.1,1.5):s.beam([x,0,z],[x,2.5,z],.10,.10,'red')
    s.add('oak',put(block(1.7,.06,.42,.012,(3,1,1),.003,.3,-.1,(2.4,1.2)),-4.45,1.08,1.58));P=[(0,3.55),(.10,3.3),(.55,2.85),(1.12,2.52),(1.14,2.46)];s.add('red',put(lathe(P[::-1],8,(2.4,1.2)),-4.45,0,.8,.39));s.bulb(-4.45,2.36,.9,0,2.2);s.bulb(-4.45,3.62,.8,1,.4)
    # the ground
    U=np.linspace(-11,11,56);Z=np.linspace(-.6,14,42);zz,xx=np.meshgrid(Z,U,indexing='ij');P=np.c_[xx.ravel(),np.zeros(xx.size),zz.ravel()];P[:,1]=-.02+.03*lump(P,2.2,1.,4)+.012*lump(P,.5,1.,6);s.add('earth',(P,np.tile([0.,1.,0.],(len(P),1)),P[:,[0,2]]/3.2,np.clip(-.1+.3*lump(P,1.7,1.,8),-1,1),outward(P,np.tile([0.,1.,0.],(len(P),1)),grid(55,41))))
def painted(s):
    """boards painted like a wood at night. Everything in here is fake, and proud of it"""
    a,b=-.75,-18.9
    for x,n in((-2.2,(1,0)),(2.2,(-1,0))):
        for z0,z1 in(((a,b),) if x<0 else ((a,-14.95),(-18.25,b))):s.planks((x,z0),(x,z1),0,3.4,n,('night',),.21)
    s.planks((2.2,-14.95),(2.2,-18.25),2.9,3.4,(-1,0),('night',),.21);s.planks((-2.2,b),(2.2,b),0,3.4,(0,1),('red','red','cream','cream'),.20)
    for i in range(int((a-b)/.24)):z=a-.12-i*.24;s.add('black',put(board(4.4,.235,.03,.003,.006,4,R.uniform(-.3,.2)),0,3.42,z,0,1.5708))
    for z in np.arange(a-.2,b,-2.4):s.beam([-2.2,3.30,z],[2.2,3.30,z],.12,.18,'black')
    for i in range(int((a-b)/.3)):z=a-.15-i*.3;s.add('oak',put(board(4.4,.295,.03,.003,.006,4,R.uniform(-.75,-.35)),0,-.005,z,0,-1.5708))
    for i,z in enumerate(np.arange(-2.2,-14.4,-1.75)):
        for o in(-1,1):tree(s,o*(1.72+.1*((i*7)%3)),z-(.6 if o>0 else 0),.14*o,3.1,i*2+(o>0)+3)
    for z,o in((-3.4,-1),(-7.2,1),(-11.0,-1),(-14.6,-1)):s.sconce(o*2.14,1.75,z,-o*1.5708,4.2)
    s.beam([-1.5,0,-18.3],[-1.5,2.5,-18.3],.10,.10);s.beam([1.5,0,-18.3],[1.5,2.5,-18.3],.10,.10);s.add('black',put(block(3.3,1.0,.06,.01,(5,2,1),.003,.2,0,2.4),0,2.0,-18.25))
    for i in range(9):
        for y in(1.50,2.50):s.bulb(-1.6+i*.4,y,-18.2,0,.35 if i%2 else 0)
def cellar(s):
    """a vault full of casks. The wine has gone off, and so has the staff"""
    with s.at(0,0,-16.6,1.5708):s.vault(-3.5,3.5,3.0,19.4,2.75,4.55,ribs=(3.25,7.3,11.3,15.3,19.15));s.casks(2.62,0,6.2,-1.5708,3,True);s.casks(2.62,0,14.2,-1.5708,2,True);s.rack(-3.28,0,8.6,1.5708,3.1);s.rack(-3.28,0,13.2,1.5708,2.4);s.crate(-2.9,0,4.3,.3,.7);s.crate(-2.95,.72,4.35,-.2,.5,.34);s.crate(-2.9,0,16.9,-.25,.8);s.casks(-2.95,0,18.2,0,1)
    for x,z,n in((5.3,-19.3,1),(9.3,-13.95,-1),(11.9,-19.3,1),(17.6,-13.95,-1)):s.light_(x,1.366 if n>0 else 2.06,z,.14,5.5)
    for x,z,ry in((7.3,-13.14,np.pi),(15.3,-13.14,np.pi),(3.04,-14.2,1.5708),(19.36,-18.9,-1.5708)):s.sconce(x,1.8,z,ry,5.5)
    with s.at(2.2,0,-16.6,1.5708):s.doorway(0,3.0,2.9,.8,0,1.75)
    with s.at(19.4,0,-16.6,1.5708):s.doorway(0,3.0,2.9,.8,0,1.75)
    s.extra['webs']+=[[3.05,2.7,-13.2,1.5708,1.0],[19.35,2.7,-20.0,-1.5708,1.1]]
def cocoon(seed,l=1.5):
    """somebody who was here before you"""
    c=Clay(1,2,.03);c.lo=np.array([-.5,-1.1,-.5]);n=[34,74,34];c.g=[(c.lo[i]+np.arange(n[i])*.03).astype(np.float32) for i in range(3)];c.n=n;c.f={};c.on('cloth');q=np.random.default_rng(seed);c.egg((0,-.20,0),(.23,.30,.20),0);c.egg((0,-.58,0),(.20,.36,.18),.1);c.egg((0,.16,.01),(.13,.16,.14),.06);c.egg((0,-.92,0),(.10,.18,.12),.08);c.rod([(0,.28,0),(0,.40,0)],[.05,.02],.05)
    for _ in range(26):y=q.uniform(-.95,.25);a=q.uniform(0,6.28);t=np.linspace(0,2.6,9)+a;r=np.interp(y,[-1,-.9,-.58,-.2,.05,.16,.3],[.06,.12,.205,.235,.15,.14,.05]);c.rod(np.c_[np.cos(t)*r,y+q.uniform(-.12,.12)*np.linspace(0,1,9),np.sin(t)*r*.88],.012,.012,.01)
    return c.rough(.006,.12,seed)
def shaft_(s):
    """a deep shaft with a bridge of beams. Look up"""
    s.rails(40.6,57.9,-5.0)
    for x,y,z,ry in((20.25,1.9,-22.,1.5708),(26.55,2.6,-19.5,-1.5708),(20.25,2.4,-28.6,1.5708),(26.55,1.7,-27.0,-1.5708),(23.4,2.2,-14.05,np.pi),(26.55,-2.6,-23.2,-1.5708),(20.25,-3.0,-25.0,1.5708)):s.sconce(x,y,z,ry,6.)
    for x,y,z,w in((24.6,4.3,-22.3,5),(21.3,5.0,-25.2,9),(25.2,3.7,-28.9,14),(24.9,4.9,-17.6,21)):
        v,n,t,o,f=solid(cocoon(w),k=1.25,uv=1.28);s.add('cloth',put((v,n,t,o,f),x,y,z,w*1.3));s.add('cloth',rod([[x,y+.48,z],[x+.05,y+2.2,z],[x,8.5,z]],.012,5))
    s.window((26.6,6.6,-24.5),[-1,0,0],1.4,1.5)
    for z in(-16.,-20.5,-25,-29.5):s.beam([20.2,7.6,z],[26.6,7.6,z],.30,.34)
    s.extra['webs']+=[[20.3,3.2,-14.1,1.5708,2.6],[26.5,5.0,-14.1,3.1416,3.4],[20.3,6.9,-32.5,0,3.6],[26.5,3.3,-32.5,-1.5708,2.6],[20.3,1.2,-32.5,0,1.8]]
    with s.at(22.6,0,0):s.doorway(0,3.0,2.9,-32.6,-33.4,1.75)
def mirrors(s):
    """a gallery with tall mirrors. Count how many of you there are"""
    x0,x1,a,b=20.3,24.9,-33.4,-52.0;Z=(-36.0,-38.7,-41.4,-44.1);w,lo,hi=1.5,.55,2.65
    for x,n in((x0,1),(x1,-1)):
        e=a
        for z in Z+(None,):
            z1=z+w/2 if z else b
            if x==x0 and not z:
                s.planks((x,e),(x,-47.9),0,3.4,(n,0),('red',),.16);s.planks((x,-51.3),(x,b),0,3.4,(n,0),('red',),.16);s.planks((x,-47.9),(x,-51.3),3.0,3.4,(n,0),('red',),.16);break
            s.planks((x,e),(x,z1),0,3.4,(n,0),('red',),.16)
            if not z:break
            s.planks((x,z1),(x,z1-w),0,lo,(n,0),('red',),.16);s.planks((x,z1),(x,z1-w),hi,3.4,(n,0),('red',),.16);e=z1-w;s.extra['mirrors'].append([x,(lo+hi)/2,z,n,w,hi-lo])
            f=lambda l,h,y,zz,t=.07:s.add('gold',put(block(l,h,t,.018,(max(1,int(l/.3)),max(1,int(h/.3)),1),.003,.2,R.uniform(-.1,.2),.64),x+n*.05,y,zz,n*1.5708))
            f(w+.26,.13,lo-.05,z);f(w+.26,.13,hi+.05,z);f(.13,hi-lo+.2,(lo+hi)/2,z-w/2-.05);f(.13,hi-lo+.2,(lo+hi)/2,z+w/2+.05);s.add('gold',put(lathe([(0,0),(.22,0),(.24,.02),(.20,.05),(.10,.06),(.05,.10),(0,.11)],16,(.64,.64)),x+n*.06,hi+.13,z,0,0,-n*1.5708))
    for z0,z1,z in((a,b,None),):
        s.planks((x0,b),(x1,b),0,3.4,(0,1),('red',),.16)
        for o in(-1,1):s.planks((22.6+o*1.5,a),(22.6+o*2.3,a),0,3.4,(0,-1),('red',),.16)
        s.planks((21.1,a),(24.1,a),2.9,3.4,(0,-1),('red',),.16)
    for i in range(int((a-b)/.3)):z=a-.15-i*.3;s.add('oak',put(board(4.6,.295,.03,.003,.006,4,R.uniform(-.55,-.15)),22.6,-.005,z,0,-1.5708))
    for i in range(int((a-b)/.3)):z=a-.15-i*.3;s.add('black',put(board(4.6,.295,.03,.003,.006,4,R.uniform(-.2,.3)),22.6,3.42,z,0,1.5708))
    for x,n in((x0,1),(x1,-1)):
        for y,h in((.95,.05),(3.25,.12),(.10,.20)):s.add('gold' if y<3 and y>.5 else 'oak',put(block(14. if n>0 else 18.4,h,.05,.012,(20,1,1),.002,.2,0,.64),x+n*.045,y,a-(7. if n>0 else 9.2),n*1.5708))
        for z in(-34.6,-37.35,-40.05,-42.75,-45.5):s.sconce(x+n*.05,1.85,z,n*1.5708,4.8)
def tube(s,a,b,w=1.65,h=1.75,top=2.95,mat='brick'):
    """a tunnel of brick around the rails"""
    t=np.linspace(0,np.pi,11);sec=[(-w,-.02)]+[(-w*np.cos(v),h+(top-h)*np.sin(v)) for v in t]+[(w,-.02)];s.sweep(mat,a,b,sec,.3,(2.4,2.4),lambda P:np.clip(-.45-.3*lump(P,1.3,1.,3),-1,1),False,False,.03);s.sweep('wall',a,b,[(-w,-.02),(w,-.02)],.4,(5.6,2.8),-.7,False,True,.02)
    for d in np.arange(a+1.,b,3.1):
        p,f,r,u=s.at_(d)
        for o in(-1,1):q=p+r*o*(w-.05)+u*1.75;s.sconce(*q,np.arctan2(-o*r[0],-o*r[2]),4.6)
def crypt(s):
    """the crypt: pillars, arches full of bones, coffins on their feet"""
    y=-5.;X=(5.6,1.6,-2.4,-6.4)
    for x in X:
        for z in(-47.35,-51.85):s.column(x,z,.24,y,-1.7,.62,.60,n=16,tone=-.1)
    for z,n in((-45.0,-1),(-54.2,1)):
        for a,b in zip((8.4,)+X,X+(-10.4,)):
            if a-b<2:continue
            cx=(a+b)/2
            if z<-50 and cx<-7:continue
            A=1.45;h=1.7;sp=y+2.15;r=(A*A+h*h)/2/A;t=np.linspace(0,np.arctan2(h,r-A),19);L=np.c_[-A+r*(1-np.cos(t)),sp+r*np.sin(t)];c=np.r_[L,(L*[-1,1])[::-1][1:]]
            with s.at(cx,0,z,0 if n>0 else np.pi):
                s.arch(0,c,-.02,.24,.30,.34,True,.14);yy=lambda u:sp+np.sqrt(np.maximum(r*r-(np.abs(u)+r-A)**2,0))
                s.face('bones',lambda u,v:np.c_[u,y+v*(yy(u)-y-.01),np.full(len(u),.03)],np.linspace(-A+.01,A-.01,56),np.linspace(0,1,66),lambda P:(P[:,:2]+[cx*.37,0])/2.4,lambda P:np.clip(-.1-.3*lump(P,1.1,1.,4),-1,1),[0,0,1],1.1)
    for x in X:
        for z0,z1 in((-45.0,-47.35),(-47.35,-51.85),(-51.85,-54.2)):
            l=abs(z1-z0);a=l/2-.18;rise=min(1.35,a*.8);r=(a*a+rise*rise)/2/rise;t=np.linspace(-1,1,25)*np.arcsin(min(1,a/r))
            with s.at(x,0,(z0+z1)/2,1.5708):s.arch(0,np.c_[r*np.sin(t),-1.7+rise-r+r*np.cos(t)],-.0,.30,.34,.34,False,.17)
    for x,z in((3.6,-46.6),(-.4,-52.7),(-4.4,-46.5),(7.3,-52.9),(-9.3,-46.4),(3.4,-52.8)):
        for i in range(5):s.light_(x+R.normal()*.30,y,z+R.normal()*.22,R.uniform(.07,.24),4.2)
    for x,z in((5.6,-47.35),(1.6,-51.85),(-2.4,-47.35),(-6.4,-51.85)):s.sconce(x,y+2.0,z+(-.24 if z>-50 else .24),np.pi if z>-50 else 0,5.)
    for x,z,ry,k in((3.0,-46.2,2.8,.24),(-1.2,-53.2,.3,.24),(-5.1,-46.0,3.4,.23),(6.4,-53.3,.1,.24),(-8.8,-46.0,2.9,.24)):s.extra['heads'].append([x,y,z,ry,k])
    s.extra['webs']+=[[-12.8,.5,-45.1,1.5708,1.9],[8.3,.5,-54.1,-1.5708,1.8]]
def yard(s):
    """outside, where it ought to feel better"""
    y=-1.;X0,X1,Z0,Z1=-27.,6.,-62.9,-85.3;U=np.linspace(X0,X1,100);Z=np.linspace(Z0,Z1,70);zz,xx=np.meshgrid(Z,U,indexing='ij');P=np.c_[xx.ravel(),np.zeros(xx.size),zz.ravel()];d=np.abs(P[:,0]+10.6);h=(.22*lump(P,5.,1.,4)+.09*lump(P,1.4,1.,6)+.03*lump(P,.4,1.,7))*sm(.8,3.2,d)+.9*sm(9,16,d)-.03;P[:,1]=y+h;g=h.reshape(zz.shape);gz,gx=np.gradient(g,Z,U);N=unit(np.c_[-gx.ravel(),np.ones(g.size),-gz.ravel()]);s.add('earth',(P,N,P[:,[0,2]]/3.2,np.clip(-.15+.3*lump(P,1.9,1.,8),-1,1),outward(P,N,grid(99,69))));s.ground=lambda x,z:float(nd.map_coordinates(g,[[(z-Z0)/(Z1-Z0)*69],[(x-X0)/(X1-X0)*99]],order=1)[0])+y
    with s.at(-10.6,y,0):s.doorway(0,3.0,2.9,-62.7,-61.6,1.75,far=False);s.row((-4.2,3.5,-62.72),(4.2,3.5,-62.72),[0,0,-1],.3,.5,.2,.8)
    F=[]
    for a,b in((X0,-12.1),(-9.1,X1)):F.append([2,-1,-62.9,[a,-1.6,b,2.3]])
    F.append([2,-1,-62.9,[-12.1,1.9,-9.1,2.3]])
    # the chapel
    F+=[[2,1,-84.5,[-18.2,-1.5,-12.15,8.2]],[2,1,-84.5,[-9.05,-1.5,-3.0,8.2]],[2,1,-84.5,[-12.15,2.5,-9.05,8.2]]]
    for x in(-18.2,-14.6,-6.6,-3.0):s.row((x-.35,-.5,-84.5),(x+.35,-.5,-84.5),[0,0,1],1.6,.5,.45,.8);[s.add('trim',put(block(.62,.52,.5,.02,(2,2,1),.006,.5,R.uniform(-.3,.1)),x+R.uniform(-.01,.01),.55+i*.53,-84.28)) for i in range(12)]
    a=1.5;h=1.9;sp=.55;r=(a*a+h*h)/2/a;t=np.linspace(0,np.arctan2(h,r-a),19);L=np.c_[-a+r*(1-np.cos(t)),sp+r*np.sin(t)];c=np.r_[L,(L*[-1,1])[::-1][1:]]
    with s.at(-10.6,0,-84.5):
        s.arch(0,c,-.9,.34,.40,.36,True,.12);yy=lambda u:sp+np.sqrt(np.maximum(r*r-(np.abs(u)+r-a)**2,0));u=np.linspace(-a-.02,a+.02,41);v=np.linspace(0,1,8);V_,U_=np.meshgrid(v,u,indexing='ij');e=yy(np.clip(U_.ravel(),-a,a));P=np.c_[U_.ravel(),e+(2.55-e)*V_.ravel(),np.zeros(e.size)];N=np.tile([0,0,1.],(len(P),1));s.add('wall',(P,N,P[:,:2]/[5.6,2.8]+.3,s.damp(P,N),outward(P,N,grid(40,7))));t=np.linspace(0,2*np.pi,33);s.add('trim',rod(np.c_[np.cos(t)*1.25,5.2+np.sin(t)*1.25,np.full(33,.06)],.13,10,1.28,0.))
        for i in range(8):w=i*np.pi/4;s.add('trim',rod([[np.cos(w)*.3,5.2+np.sin(w)*.3,.02],[np.cos(w)*1.2,5.2+np.sin(w)*1.2,.02]],.05,7));
        s.add('trim',rod(np.c_[np.cos(t)*.3,5.2+np.sin(t)*.3,np.full(33,.03)],.06,8))
    for o in(-1,1):s.sconce(-10.6+o*2.25,1.35,-84.42,0,7.5)
    for x,z,i in((-13.2,-68.5,5.),(-8.2,-73.2,5.),(-13.9,-78.4,5.),(-7.4,-81.0,4.)):s.light_(x,s.ground(x,z)-.01,z,.15,i)
    # graves. Kind, place, how it is turned, how large, how far it has sunk over
    G=[];q=np.random.default_rng(21);lay=[('stone',-13.1,-66.3),('cross',-8.0,-65.6),('stone',-7.9,-69.2),('trough',-14.2,-69.9),('cross',-13.3,-72.9),('stone',-8.2,-74.3),('stone',-13.6,-76.4),('coffin',-7.4,-77.2),('cross',-8.3,-80.9),('stone',-13.0,-81.3)]
    for k,x,z in lay:G.append([k,x,round(s.ground(x,z),3),z,round(float(q.uniform(-.25,.25)),2),round(float(q.uniform(.40,.52)),3),round(float(q.uniform(-.10,.10)),3)])
    for _ in range(60):
        x=q.uniform(-24,3);z=q.uniform(-82.5,-65)
        if abs(x+10.6)<4.4 or len(G)>=34 or any(abs(x-g[1])<1.5 and abs(z-g[3])<1.3 for g in G):continue
        G.append([['stone','cross','stone','cross','trough'][int(q.integers(5))],round(x,2),round(s.ground(x,z)-.05,3),round(z,2),round(float(q.uniform(-.5,.5)),2),round(float(q.uniform(.36,.50)),3),round(float(q.uniform(-.16,.16)),3)])
    s.extra['graves']=G
    for i,(x,z,h) in enumerate(((-16.3,-70.5,5.4),(-4.6,-67.5,6.2),(-5.2,-79.5,5.),(-18.5,-78.5,6.6),(-20.5,-66.2,5.6),(.5,-75.5,6.4))):deadtree(s,x,s.ground(x,z)-.1,z,h,i+3)
    # a fence around it
    for a,b in(((-22.5,-64.),(-22.5,-83.5)),((1.6,-64.),(1.6,-83.5))):
        L=abs(b[1]-a[1]);n=int(L/.19)
        for i in range(n):z=a[1]-L*i/n;y0=s.ground(a[0],z);big=i%13==0;s.add('iron',put(block(.035 if not big else .07,1.75 if not big else 2.1,.035 if not big else .07,.006,(1,1,1),0,0,0,.64),a[0],y0+.8,z,R.uniform(-.1,.1),R.uniform(-.03,.03),R.uniform(-.03,.03)))
        for v in(.25,1.45):s.add('iron',rod([[a[0],s.ground(a[0],z)+v,z] for z in np.linspace(a[1],b[1],12)],.018,5))
    return F
def deadtree(s,x,y,z,h,seed):
    """a bare tree: every branch splits, bends and thins out"""
    q=np.random.default_rng(seed)
    def grow(p,d,L,r,n):
        m=5 if n>2 else 4;P=[p];e=d.copy()
        for i in range(m):e=unit(e+q.normal(size=3)*[.17,.10,.17]+[0,.05,0]);P.append(P[-1]+e*L/m)
        P=np.array(P);w=r*np.linspace(1,.62,m+1)
        if n==5:w[0]*=1.45
        s.add('oak',rod(P,w,8 if n>3 else 5 if n>1 else 3,1.2,-.55))
        if n==0:return
        for i in range(3 if n>3 else 2):
            t=q.uniform(.55,1.);a=P[-1]*(t) if False else P[0]+(P[-1]-P[0])*t if i else P[-1];f=unit(e+q.normal(size=3)*[.85,.45,.85]+[0,.18,0]);grow(a if i==0 else P[int(t*m)],f,L*q.uniform(.62,.82),r*.62*q.uniform(.8,1.02),n-1)
    grow(np.array([x,y,z],float),np.array([0,1.,0]),h*.33,.055*h**.8*.62,5)
def hall(s):
    """where the music comes from"""
    y=-1.;x0,x1=-15.8,-5.4;z0,z1=-85.4,-99.6
    for x in(-13.9,-7.3):
        for z in(-88.,-91.4,-94.8):s.column(x,z,.27,y,3.6,.66,.64,n=18)
    # the organ: three towers of pipes on a case of oak
    s.add('oak',put(block(7.4,2.2,1.1,.03,(10,4,2),.004,.3,-.3,(2.4,1.2)),-10.6,y+1.1,-98.7))
    for i in range(33):
        x=-13.9+i*.206;k=abs(i-16)/16;t=abs(((i+5.5)%11)-5.5)/5.5;h=2.1+1.7*(1-t)+1.1*(1-k);r=.085+.010*(h-2);s.add('gold',put(lathe([(.02,0),(r*.98,.34),(r,.36),(r,h-.03),(r*1.06,h-.02),(r*1.06,h),(r*.9,h)],12,(.64,.64),R.uniform(-.1,.2)),x,y+2.2,-98.55+.12*(1-t)));s.add('black',put(block(r*1.1,.10,.03,.004,(1,1,1),0,0,-.5),x,y+2.2+.52,-98.55+.12*(1-t)+r*.92))
    for w,h,v in((7.6,.16,2.25),(7.6,.12,.35)):s.add('gold',put(block(w,h,.16,.02,(12,1,1),.003,.2,0,.64),-10.6,y+v,-98.12))
    s.add('oak',put(block(2.3,.95,.8,.02,(3,2,1),.003,.3,-.2,(2.4,1.2)),-10.6,y+.47,-97.8));s.add('wax',put(block(1.7,.03,.30,.006,(1,1,1),0,0,.3,.3),-10.6,y+.97,-97.55,0,.12))
    # carpet
    s.add('red',(lambda P,N:(P,N,P[:,[2,0]]/[2.4,1.2],np.full(len(P),-.2),outward(P,N,grid(6,30))))(*(lambda X,Z:(np.c_[X.ravel(),np.full(X.size,y+.012)+0*X.ravel(),Z.ravel()],np.tile([0.,1.,0.],(X.size,1))))(*np.meshgrid(np.linspace(-12.3,-8.9,7),np.linspace(z0,-96.9,31)))))
    for x,z in((-12.6,-97.3),(-8.6,-97.3),(-12.8,-90),(-8.4,-90),(-12.8,-93.6),(-8.4,-93.6)):
        # tall iron stands with candles
        s.add('iron',put(lathe([(0,0),(.20,0),(.20,.02),(.05,.05),(.022,.12),(.018,.9),(.03,.95),(.018,1.0),(.016,1.5),(.05,1.53),(0,1.54)],12,(.64,.64)),x,y,z))
        for a in range(5):w=a*1.2566;q=(0 if a==0 else .17);s.add('iron',rod([[x,y+1.38,z],[x+np.cos(w)*.10*(q>0),y+1.34,z+np.sin(w)*.10*(q>0)],[x+np.cos(w)*q,y+1.50,z+np.sin(w)*q]],.009,6)) if q else None;s.light_(x+np.cos(w)*q,y+(1.53 if not q else 1.49),z+np.sin(w)*q,R.uniform(.10,.17),3.6)
    for x,n in((x0,1),(x1,-1)):
        for z in(-89.7,-93.1):s.window((x,2.9,z),[n,0,0],1.1,2.3,5)
def build(tex):
    s=Ride(tex);s.still=True;front(s);painted(s);cellar(s);shaft_(s);mirrors(s)
    s.rails(0,40.6);s.rails(57.9,149.4);tube(s,76.6,88.7);crypt(s);tube(s,108.9,119.2);F=yard(s);hall(s)
    F+=[f for f in s.rooms([[2.2,0,-18.1,3.0,2.9,-15.1],[3.0,0,-20.1,19.4,4.6,-13.1],[19.4,0,-18.1,20.2,2.9,-15.1],[20.2,-5,-32.6,26.6,8.5,-14.0],[21.1,0,-33.4,24.1,2.9,-32.6]]) if not (f[0]==0 and abs(f[2]-2.2)<.01) and not(f[0]==2 and abs(f[2]+33.4)<.01)]
    c=[[-12.9,-5,-54.2,8.4,.8,-45.0]];F+=s.rooms(c);F+=s.rooms([[-15.8,-1,-99.6,-5.4,7.2,-85.4]])
    # holes where a tunnel comes in or goes out
    G=[]
    for ax,g,c_,r in F:
        l=[r]
        if ax==0 and abs(c_-8.4)<.01:l=cut(l,[-51.25,-5.1,-47.95,-2.1] if K.FLAT[0][0]==2 else [-5.1,-51.25,-2.1,-47.95])
        if ax==2 and abs(c_+54.2)<.01:l=cut(l,[-12.25,-5.1,-8.95,-2.1])
        if ax==2 and abs(c_+85.4)<.01:l=cut(l,[-12.1,-1.1,-9.1,2.4])
        G+=[[ax,g,c_,q] for q in l]
    step=lambda i,v:.15 if i!=1 else .15 if v<3 else .25
    s.rock(step,more=G);s.extra['moon']=[[14.,26.,-58.],[-10.6,-1.,-76.]];s.q['moons']=[{'from':[16.,30.,-54.],'to':[-10.6,-1.,-76.],'w':.62,'i':46.},{'from':[10.,20.,22.],'to':[0,2.,0.],'w':.5,'i':22.}]
    s.cells=[['out',[-60,-9,-.5],[60,60,60]],['paint',[-2.9,-9,-19.5],[2.9,9,-.5]],['wine',[2.9,-1,-21],[19.9,9,-12]],['deep',[19.9,-9,-33.2],[28,12,-12]],['glass',[19.9,-1,-52.9],[28,6,-33.2]],['fall',[8.4,-9,-52.9],[19.9,6,-45]],['bones',[-14,-9,-54.5],[8.4,1.6,-44]],['lift',[-14,-9,-62.2],[-7,6,-54.5]],['yard',[-60,-9,-85],[60,60,-61]],['hall',[-60,-9,-120],[60,60,-85]]];return s
# ---------- what moves ----------
def block_(lo,hi,px):
    """an empty block of clay of any size"""
    c=Clay(1,1,px);c.lo=np.array(lo,float);n=[int(np.ceil((b-a)/px))+1 for a,b in zip(lo,hi)];c.g=[(c.lo[i]+np.arange(n[i])*px).astype(np.float32) for i in range(3)];c.n=n;c.f={};return c
def skeleton():
    """somebody thin. Real size, in metres; every limb hangs from its own joint at 0, 0, 0 and points down"""
    o={}
    c=block_((-.14,-.16,-.15),(.14,.16,.15),.0052);skull_(c,(0,.030,.008),.26,True);o['head']=c.rough(.0006,.05,5)
    c=block_((-.24,-.46,-.17),(.24,.24,.17),.0070);c.on('bone')
    for i in range(17):y=.19-i*.0335;c.rod([(0,y-.011,-.062+.018*np.sin(i*.24)),(0,y+.011,-.062+.018*np.sin(i*.24))],[.020+.0006*i]*2,.004,.006);[c.rod([(k*.012,y,-.07),(k*.040,y+.004,-.080)],[.008,.006],.006) for k in(-1,1)]
    w=[.072,.100,.122,.136,.142,.141,.134,.120]
    for k in(-1,1):
        for i in range(8):t=np.linspace(-.35,2.55 if i<6 else 2.0,11);x=w[i]*np.sin(t+.25)*1.02;z=-.062*np.cos(t)*1.55+.004;y=.155-i*.0345-.050*np.clip(t/2.5,0,1)**1.3;c.rod(np.c_[k*np.maximum(x,.006),y,z],.0072,.004,.006)
        c.rod([(k*.016,.150,.098),(k*.075,.172,.086),(k*.150,.178,.020),(k*.176,.170,-.02)],[.009,.008,.008,.011],.006);c.rod([(k*.085,.135,-.085),(k*.135,.155,-.072),(k*.170,.165,-.03)],[.012,.010,.012],.008);c.egg((k*.105,.08,-.092),(.036,.062,.009),.008,rot(k*.25))
    c.rod([(0,.145,.098),(0,.06,.108),(0,.005,.100)],[.015,.014,.008],.008,flat=.6)
    for k in(-1,1):c.egg((k*.070,-.385,-.025),(.062,.058,.020),.02,rot(k*-.5,-.4,k*.6));c.rod([(k*.045,-.43,.03),(k*.012,-.435,.045)],[.014,.013],.012);c.egg((k*.088,-.418,-.005),(.026,.026,.026),.012)
    c.egg((0,-.385,-.062),(.040,.052,.022),.015);o['chest']=c.rough(.0006,.05,6)
    def bone_(n,l,r,e0,e1,two=0):
        c=block_((-.07,-l-.06,-.05),(.07,.05,.05),.0050);c.on('bone')
        if not two:c.rod([(0,0,0),(0,-l*.3,.003),(0,-l*.7,.003),(0,-l,0)],[r*1.35,r,r,r*1.3],0,.003);c.egg((0,0,0),e0,.012)
        else:c.rod([(-.012,0,0),(-.016,-l*.5,.004),(-.010,-l,0)],[r*1.1,r*.8,r],0,.003);c.rod([(.014,0,.002),(.018,-l*.5,.002),(.012,-l,.002)],[r,r*.7,r*.9],0,.003);c.egg((0,.004,0),e0,.010)
        for k in(-1,1):c.egg((k*e1[0]*.5,-l,0),e1,.008)
        return c
    o['upper']=bone_('u',.29,.0110,(.021,.021,.021),(.018,.016,.016)).rough(.0005,.05,7);o['thigh']=bone_('t',.42,.0140,(.026,.026,.026),(.024,.021,.022)).rough(.0005,.05,8);o['shin']=bone_('s',.40,.0120,(.032,.020,.024),(.014,.013,.014),1).rough(.0005,.05,9)
    c=bone_('f',.25,.0085,(.019,.016,.017),(.012,.012,.012),1);c2=block_((-.07,-.47,-.06),(.07,.05,.06),.0042);c2.on('bone').rod([(-.010,0,0),(-.014,-.125,.004),(-.008,-.245,0)],[.0095,.0070,.0085],0,.002);c2.rod([(.012,0,.002),(.015,-.125,.002),(.011,-.245,.002)],[.0085,.0062,.0078],0,.002);c2.egg((0,.004,0),(.019,.016,.017),.010);c2.egg((0,-.262,0),(.022,.016,.012),.008)
    for i in range(4):x=(i-1.5)*.0125;L=.085+.006*(1.5-abs(i-1.3));c2.rod([(x*.8,-.268,0),(x*1.35,-.318,.002)],[.0052,.0050],.003);c2.rod([(x*1.35,-.322,.002),(x*1.6,-.322-L*.48,.008),(x*1.65,-.322-L*.95,.024)],[.0050,.0044,.0034],.002)
    c2.rod([(-.018,-.262,.004),(-.040,-.300,.014),(-.048,-.335,.022)],[.0056,.0050,.0036],.003);o['fore']=c2.rough(.0004,.05,10);return o
def creatures():
    o={};c=block_((-.30,-.20,-.50),(.30,.26,.36),.0125);c.on('hair').egg((0,.02,.20),(.155,.120,.170),0);c.egg((0,.07,-.19),(.235,.195,.270),.03)
    for k in(-1,1):
        c.rod([(k*.050,-.02,.33),(k*.050,-.075,.345),(k*.030,-.120,.335)],[.030,.022,.006],.015);c.rod([(k*.085,.0,.32),(k*.100,-.05,.40),(k*.085,-.10,.43)][:3],[.018,.014,.010],.01)
        for x,y,z,r in((.036,.085,.335,.027),(.090,.095,.290,.020),(.030,.130,.290,.016),(.120,.065,.255,.015)):c.egg((k*x,y,z),r,.004)
    c.egg((0,.02,-.46),(.030,.030,.05),.02);o['spider']=c.rough(.0045,.05,3)
    c=block_((-.03,-.03,-.03),(.03,.03,.60),.007);c.on('hair').rod([(0,0,0),(0,.006,.15),(0,0,.28),(0,.004,.42),(0,0,.56)],[.018,.022,.016,.013,.005],0);o['leg']=c.rough(.0022,.03,4)
    c=block_((-.06,-.05,-.16),(.06,.10,.13),.0048);c.on('hair').egg((0,.018,-.05),(.046,.047,.085),0);c.egg((0,.026,.045),(.028,.030,.050),.03);c.egg((0,.018,.095),(.012,.012,.022),.02)
    for k in(-1,1):c.egg((k*.024,.055,.040),(.014,.016,.005),.004);c.rod([(k*.026,-.01,.03),(k*.030,-.038,.045)],[.011,.006],.01);c.rod([(k*.034,.0,-.07),(k*.040,-.036,-.05)],[.020,.007],.01)
    c.rod([(0,.01,-.12),(.01,.0,-.155)],[.010,.008],.01);o['rat']=c.rough(.0012,.03,5);return o
def moving(s):
    """everything that is not nailed down: the cart, the doors, the pistol, a skeleton in parts, a spider, a rat"""
    o={};P=lambda n,mat,l:o.__setitem__(n,(mat,merge(l)));T=lambda c,**k:solid(c,uv=.64,**k)
    for k,c in skeleton().items():o['sk-'+k]=('skin',T(c))
    for k,c in creatures().items():o[k]=('hair',T(c))
    # the cart: you look over its front
    red=[];gold=[];oak=[];iron=[];f=lambda l,b,**k:l.append(put(b,**k));arc=lambda x:.985+.16*np.sqrt(np.maximum(0,1-(x/.66)**2))-.02
    for i in range(9):x=-.60+i*.15;h=arc(x)-.28;f(red,board(h,.147,.03,.005,.002,3,R.uniform(-.25,.1)),x=x,y=.28+h/2,z=-1.0-.10*(1-(x/.66)**2),rz=1.5708,ry=-.0)
    t=np.linspace(-.67,.67,23);f(gold,rod(np.c_[t,arc(t)+.006,-1.0-.10*(1-(t/.66)**2)],.022,9,.64));f(gold,rod(np.c_[t*.97,np.full(23,.40),-1.025-.10*(1-(t/.66)**2)],.014,7,.64))
    for k in(-1,1):
        for i in range(4):f(red,board(1.5,.135,.028,.005,.003,4,R.uniform(-.25,.1)),x=k*.67,y=.35+i*.137,z=-.25,ry=1.5708)
        f(gold,rod([[k*.67,.985,-1.0],[k*.68,.90,-.86],[k*.68,.845,-.6],[k*.68,.84,.45]],.020,8,.64));f(iron,rod([[k*.60,.35,-.46],[k*.60,.80,-.50],[k*.57,.93,-.50],[k*.45,.965,-.50]],.018,8))
    f(gold,rod([[-.47,.965,-.50],[0,.972,-.515],[.47,.965,-.50]],.020,10,.64));f(oak,block(1.3,.03,1.5,.006,(3,1,3),.002,.2,-.5,(2.4,1.2)),y=.285,z=-.25)
    # two bat wings and a lamp on the front
    for k in(-1,1):
        tip=[(.06,.02),(.20,.13),(.36,.15),(.52,.06)];q=[(.44,-.02),(.32,-.06),(.20,-.05),(.09,-.06)]
        f(gold,rod([(k*u,1.17+v,-1.10) for u,v in tip],[.016,.014,.011,.006],7,.64))
        for u,v in q:f(gold,rod([(k*.20,1.29,-1.10),(k*(.20+u)/2,1.17+(.13+v)/2+.02,-1.105),(k*u,1.17+v,-1.10)],[.009,.008,.005],6,.64))
    # the lantern stands on the left: whoever comes straight at you must not hide behind it
    lan=lambda l,**k:f(iron,lathe(l,20,(.64,.64),**k),x=-.47,y=-.06,z=-1.06);lan([(0,1.135),(.088,1.135),(.092,1.142),(.090,1.156),(.074,1.162),(.070,1.176),(.074,1.186),(0,1.186)]);lan([(0,1.392),(.060,1.390),(.100,1.372),(.104,1.378),(.098,1.390),(.070,1.412),(.046,1.438),(.042,1.450),(.050,1.456),(.046,1.466),(.020,1.476),(0,1.478)])
    for i in range(6):t=i*np.pi/3+.26;c_=.0665;f(iron,rod([[c_*np.cos(t),1.178,c_*np.sin(t)],[c_*1.03*np.cos(t),1.28,c_*1.03*np.sin(t)],[c_*np.cos(t),1.384,c_*np.sin(t)]],.0048,6),x=-.47,y=-.06,z=-1.06)
    a_=np.linspace(0,2*np.pi,25)[:-1]
    for y in(1.245,1.325):f(iron,rod(np.c_[.0680*np.cos(a_),np.full(24,y),.0680*np.sin(a_)],.0032,6,closed=True),x=-.47,y=-.06,z=-1.06)
    f(iron,rod(np.c_[.034*np.cos(a_),1.506+.034*np.sin(a_),0*a_],.0042,6,closed=True),x=-.47,y=-.06,z=-1.06);P('cart-glow','glow',[put(lathe([(0,1.187),(.052,1.187),(.056,1.196),(.058,1.28),(.056,1.366),(.050,1.378),(0,1.380)],20,(.64,.64)),x=-.47,y=-.06,z=-1.06)])
    c=block_((-.10,-.12,-.09),(.10,.12,.08),.0042);c.on('gold').egg((0,0,0),(.042,.038,.044),0);c.egg((0,-.010,-.042),(.019,.015,.020),.012);c.egg((0,-.060,.004),(.032,.052,.028),.014)
    for k in(-1,1):c.rod([(k*.022,.024,.004),(k*.034,.060,.002),(k*.043,.098,-.002)],[.018,.014,.004],.006);c.egg((k*.030,.055,-.016),(.008,.022,.010),.003,rot(0,0,-k*.25),cut=True);c.egg((k*.017,.010,-.040),(.008,.007,.008),.002,cut=True);f(iron,rodhead(.0062),x=k*.0165,y=1.244,z=-1.136,rx=-1.5708)
    f(gold,solid(c,uv=.64),y=1.235,z=-1.10)
    for n,l in(('red',red),('gold',gold),('oak',oak),('iron',iron)):P('cart-'+n,n,l)
    # the doors, painted by somebody who meant well. Hinges at x = 0
    for k,n in((1,'l'),(-1,'r')):
        red=[];gold=[]
        for i in range(7):f(red,board(2.5,.196,.04,.005,.003,5,R.uniform(-.25,.15)),x=k*(.10+i*.2),y=1.27,rz=1.5708)
        for y in(.3,1.27,2.25):f(gold,block(1.38,.07,.014,.003,(5,1,1),.001,.2,0,.64),x=k*.70,y=y,z=.028)
        f(gold,lathe([(0,0),(.05,0),(.055,.02),(.03,.04),(.02,.07),(.045,.09),(.05,.12),(.03,.14),(0,.145)],12,(.64,.64)),x=k*1.28,y=1.12,z=.02,rx=1.5708);P(f'door-{n}-red','red',red);P(f'door-{n}-gold','gold',gold)
    g,ck=bottle(11);o['bottle-glass']=('glass',put(g,k=1.15));o['bottle-cork']=('cork',put(ck,k=1.15))
    # a pumpkin with a face: hollow, so that the light inside shines out
    c=block_((-.26,-.03,-.26),(.26,.42,.26),.0088);c.on('pumpkin')
    for i in range(11):a=i*2*np.pi/11+.14;c.egg((np.sin(a)*.085,.165,np.cos(a)*.085),(.135,.155,.135),.012)
    c.egg((0,.17,0),(.165,.125,.165),.02,cut=True)
    for k in(-1,1):c.plate(lambda X,Y,k=k:(Y>.185)&(Y<.262)&(np.abs(X-k*.078)<(.262-Y)*.62),.02,.30,.004,.0,True)
    c.plate(lambda X,Y:(Y>.155)&(Y<.190)&(np.abs(X)<(.190-Y)*.6),.02,.30,.004,.0,True);c.plate(lambda X,Y:(np.abs(X)<.125)&(Y<.140-.6*X*X)&(Y>.085+2.6*X*X)&~((np.abs(np.abs(X)-.045)<.014)&(Y>.112))&~((np.abs(X)<.014)&(Y<.112)),.02,.30,.004,.0,True);o['pumpkin']=('pumpkin',solid(c.rough(.0012,.06,3),uv=.64))
    o['pumpkin-stem']=('oak',rod([[0,.30,0],[.01,.345,.0],[.035,.385,.01]],[.026,.018,.020],7,1.2,.1))
    c=block_((-.10,-.10,-.10),(.10,.10,.10),.0052);c.on('rose').egg((0,0,0),(.030,.040,.030),0)
    for i in range(11):a=i*2.4;r=.018+.0045*i;c.egg((np.cos(a)*r,-.004*i+.018,np.sin(a)*r),(.034,.036,.010),.003,rot(0,0,0)@np.array([[np.sin(a),0,np.cos(a)],[0,1,0],[-np.cos(a),0,np.sin(a)]]))
    o['rose']=('rose',solid(c,uv=.3));o['rose-stem']=('leaf',rod([[0,-.03,0],[.012,-.14,.0],[0,-.27,.01]],[.0055,.005,.004],6,.3))
    c=block_((-.03,-.03,-.03),(.03,.03,.03),.004);c.on('cork').rod([(0,0,-.014),(0,0,.016)],[.0165,.0195],0);o['cork']=('cork',solid(c,uv=.3));return o
if __name__=='__main__':
    import room;room.moving=moving;tex,dir=sys.argv[1:3];s=build(tex);s.light=lambda rays=96,f=s.light:f(rays);room.out(s,dir)
    # what moves must be light as well
    T={'sk-head':1500,'sk-chest':3600,'sk-upper':260,'sk-fore':900,'sk-thigh':300,'sk-shin':380,'spider':1500,'leg':150,'rat':900,'pumpkin':2200,'rose':700,'cork':60,'bottle-glass':260,'skin':16000,'bones':30000,'iron':60000,'wax':26000,'glass':22000,'earth':12000};f=dir+'/parts/parts.json';J=json.load(open(f))
    for p in J['parts']:
        if p['name'] in T:p.update(tris=T[p['name']],err=.03)
    json.dump(J,open(f,'w'))
