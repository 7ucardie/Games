"""What moves in The Ghost Train: your wagon, whoever rides along, everything that hangs in the way, and the train behind you.
In metres; whatever drives looks towards -z, whatever hangs in the way looks towards +z, where you come from. The top of the rails is at .163."""
import numpy as np
from ride import *
from kit import chunk,turn3,ball
U=(.64,.64)
#: how many triangles may stay of each
TRIS={'loco-skull':9000,'loco-jaw':3200,'rider':6000,'sk-head':1500,'sk-chest':3600,'sk-upper':260,'sk-fore':900,'sk-thigh':300,'sk-shin':380,'spider':1500,'leg':150,'spine':5200,'rock':1400,'axe':1100,'cage-skin':1300}
def aim(q,a,b):
    """turns a limb that hangs down from 0, 0, 0 so that it runs from a to b"""
    a,b=np.array(a,float),np.array(b,float);d=-(b-a)/np.linalg.norm(b-a);x=np.cross(d,[0,0,1.]);x/=np.linalg.norm(x);M=np.stack([x,d,np.cross(x,d)],1);return q[0]@M.T+a,q[1]@M.T,*q[2:]
def elbow(s,h,l1,l2,pole):
    """where the elbow is between shoulder and wrist"""
    s,h=np.array(s,float),np.array(h,float);d=h-s;L=min(np.linalg.norm(d),(l1+l2)*.999);d/=np.linalg.norm(d);a=(l1*l1-l2*l2+L*L)/2/L;p=np.array(pole,float);p-=d*(p@d);p/=np.linalg.norm(p);return s+d*a+p*np.sqrt(max(0,l1*l1-a*a)),s+d*L
def tub(o):
    """the wagon for coal that you stand in, with a bar in front of you and a lantern"""
    I=[];O=[];C=[];f=lambda l,b,**k:l.append(put(b,**k));tone=lambda:R.uniform(-.25,.10)
    # low sides: you have to see where you are going
    HH=.48;Y=.42+HH/2;xs=lambda y:.42+.197*(y-.42);TOP_=.42+HH
    for s in(-1,1):
        f(I,bend(block(1.74,HH,.018,.004,(9,4,1),.0025,.3,tone(),.64),lambda p:np.c_[p[:,0],p[:,1],p[:,2]+.197*p[:,1]]),x=s*xs(Y),y=Y,z=-.06,ry=s*1.5708)
        for z in(-.80,-.34,.12,.58):
            f(I,bend(block(.055,HH,.016,.003,(1,4,1),.001,.3,0,.64),lambda p:np.c_[p[:,0],p[:,1],p[:,2]+.197*p[:,1]]),x=s*(xs(Y)+.014),y=Y,z=z,ry=s*1.5708)
            for y in(.47,.60,.73,.85):f(I,rodhead(.0125),x=s*(xs(y)+.023),y=y,z=z,ry=s*1.5708);f(I,rodhead(.0095),x=s*(xs(y)-.011),y=y,z=z,ry=-s*1.5708)
    for g,z in((1,.81),(-1,-.93)):
        f(I,bend(block(.915,HH,.018,.004,(6,4,1),.0025,.3,tone(),.64),lambda p:np.c_[p[:,0]*(1+.30*p[:,1]),p[:,1],p[:,2]+.06*p[:,1]]),y=Y,z=z,ry=0 if g>0 else np.pi)
        for x in(-.38,-.13,.13,.38):
            f(I,bend(block(.05,HH,.016,.003,(1,4,1),.001,.3,0,.64),lambda p:np.c_[p[:,0],p[:,1],p[:,2]+.06*p[:,1]]),x=x,y=Y,z=z+g*.014,ry=0 if g>0 else np.pi)
            for y in(.47,.64,.84):f(I,rodhead(.0115),x=x,y=y,z=z+g*(.024+.06*(y-Y)),ry=0 if g>0 else np.pi);f(I,rodhead(.0085),x=x,y=y,z=z-g*(.008-.06*(y-Y)),ry=np.pi if g>0 else 0)
        for s in(-1,1):f(I,rod([[s*.422,.42,z],[s*xs(TOP_),TOP_,z+g*.015]],.016,7))
    w_=xs(TOP_)+.002;q=np.array([[-w_,TOP_+.005,-.945],[w_,TOP_+.005,-.945],[w_,TOP_+.005,.825],[-w_,TOP_+.005,.825]]);e=np.concatenate([np.linspace(a,b,12)[:-1] for a,b in zip(q,np.roll(q,-1,0))]);f(I,rod(e,.0185,9,tone=.15,closed=True))
    # the bar that you hold, on two curved irons. From your own eyes the bar comes with your hands (bar.py)
    Q=[];f(Q,rod([[-.47,1.278,-.930],[-.24,1.280,-.934],[0,1.281,-.935],[.24,1.280,-.934],[.47,1.278,-.930]],.0118,10,tone=.35))
    for s in(-1,1):
        f(I,rod([[s*.44,.80,-.910],[s*.44,.92,-.893],[s*.44,1.06,-.878],[s*.44,1.18,-.888],[s*.44,1.278,-.931]],[.015,.0145,.0140,.0130,.013],8));f(Q,put(lathe([(0,-.018),(.019,-.018),(.021,-.012),(.021,.012),(.019,.018),(0,.018)],14,U,.3),s*.44,1.278,-.931,0,0,1.5708));f(Q,put(lathe([(0,-.014),(.016,-.014),(.019,-.006),(.016,.010),(0,.014)],12,U,.3),s*.475,1.278,-.930,0,0,s*1.5708))
    # wood: floor, two beams, a bumper
    for i in range(6):f(O,board(1.72,.145,.035,.005,.003,4,R.uniform(-.6,-.3)),x=-.37+i*.148,y=.425,z=-.06,rx=1.5708,rz=0,ry=0) if False else O.append(put(put(board(1.72,.145,.035,.005,.003,4,R.uniform(-.6,-.3)),0,0,0,0,1.5708),-.37+i*.148,.425,-.06,1.5708))
    for s in(-1,1):f(O,board(2.02,.14,.12,.012,.003,5,-.3),x=s*.25,y=.345,z=-.05,ry=1.5708)
    f(O,board(.98,.17,.10,.014,.003,4,-.2),y=.50,z=-1.0);f(O,board(.98,.17,.10,.014,.003,4,-.2),y=.50,z=.88)
    for z in(-1.056,):
        for x in(-.38,.38):f(I,rodhead(.022),x=x,y=.50,z=z,ry=np.pi)
    f(I,rod([[0,.47,-1.05],[0,.47,-1.12],[.03,.455,-1.18],[0,.43,-1.20],[-.03,.44,-1.16]],.014,7))
    for s in(-1,1):
        z=s*.50;f(I,rod([[-.38,.333,z],[.38,.333,z]],.024,9))
        for x in(-.30,.30):
            g=1 if x>0 else -1;f(I,lathe([(.030,-.035),(.055,-.035),(.060,-.012),(.125,-.010),(.135,-.030),(.168,-.030),(.172,.012),(.200,.016),(.200,.030),(.140,.030),(.060,.018),(.055,.045),(0,.047)],26,U,.0,.5),x=x,y=.333,z=z,rz=g*1.5708);f(I,block(.10,.13,.10,.012,(1,1,1),.002,.3,-.1,.64),x=x*.84,y=.385,z=z)
    # what was in it before you: a bit of coal in front, a sack
    x,z=np.meshgrid(np.linspace(-.42,.42,13),np.linspace(-.90,.78,19));h=.52+.15*sm(-.35,-.85,z)+.05*sm(.3,.7,z);P=np.c_[x.ravel(),h.ravel(),z.ravel()];P[:,1]+=lump(P,.25,.022,3);N=unit(np.c_[P[:,0]*.3,np.ones(len(P)),P[:,2]*.1]);C.append((P,N,P[:,[0,2]]/1.6,np.full(len(P),-.3),outward(P,N,grid(12,18))))
    for _ in range(70):u,v=R.uniform(-.39,.39),R.uniform(-.88,-.25);z_=.026+.055*R.random()**1.7;C.append(put(chunk(z_),u,.52+.15*float(sm(-.35,-.85,v))+z_*.4,v))
    # the lantern on its bracket, in front on the left: low, so that you look over it
    L=(-.43,.735,-1.085);lan=lambda p,**k:f(I,lathe(p,20,U,**k),x=L[0],y=L[1]-1.135,z=L[2]);lan([(0,1.135),(.088,1.135),(.092,1.142),(.090,1.156),(.074,1.162),(.070,1.176),(.074,1.186),(0,1.186)]);lan([(0,1.392),(.060,1.390),(.100,1.372),(.104,1.378),(.098,1.390),(.070,1.412),(.046,1.438),(.042,1.450),(.050,1.456),(.046,1.466),(.020,1.476),(0,1.478)]);D=dict(x=L[0],y=L[1]-1.135,z=L[2])
    for i in range(6):t=i*np.pi/3+.26;c_=.0665;f(I,rod([[c_*np.cos(t),1.178,c_*np.sin(t)],[c_*1.03*np.cos(t),1.28,c_*1.03*np.sin(t)],[c_*np.cos(t),1.384,c_*np.sin(t)]],.0048,6),**D)
    a_=np.linspace(0,2*np.pi,25)[:-1]
    for y in(1.245,1.325):f(I,rod(np.c_[.0680*np.cos(a_),np.full(24,y),.0680*np.sin(a_)],.0032,6,closed=True),**D)
    f(I,rod(np.c_[.034*np.cos(a_),1.506+.034*np.sin(a_),0*a_],.0042,6,closed=True),**D);f(I,rod([[-.43,.60,-.955],[-.43,.645,-1.01],[L[0],.712,L[2]]],.012,7));f(I,lathe([(0,0),(.060,0),(.064,.008),(.060,.016),(0,.018)],18,U),x=L[0],y=.718,z=L[2])
    o['wagon-glow']=('glow',put(lathe([(0,1.187),(.052,1.187),(.056,1.196),(.058,1.28),(.056,1.366),(.050,1.378),(0,1.380)],20,U),**D));o['wagon-iron']=('iron',merge(I));o['wagon-bar']=('iron',merge(Q));o['wagon-oak']=('oak',merge(O));o['wagon-coal']=('coal',merge(C))
def rider(o,S):
    """whoever set the record: nothing but bones, in the same wagon, holding the same bar, with the cap of the railway"""
    B=[];t=.27;c,s_=np.cos(t),np.sin(t);M=np.array([[1,0,0],[0,c,-s_],[0,s_,c]]);at=np.array([0,1.42,.43]);P=lambda *v:M@np.array(v,float)+at;mv=lambda q,o_:(q[0]@M.T+o_,q[1]@M.T,*q[2:]);T=lambda c:solid(c,uv=.64);up,fore=T(S['upper']),T(S['fore'])
    B.append(mv(T(S['chest']),at));h=P(0,.345,.01);tt=-.02;M2=np.array([[1,0,0],[0,np.cos(tt),-np.sin(tt)],[0,np.sin(tt),np.cos(tt)]]);q=T(S['head']);B.append((q[0]@M2.T+h,q[1]@M2.T,*q[2:]))
    for k in(-1,1):a=P(k*.178,.168,-.02);w=np.array([k*.195,1.325,.86]);e,w=elbow(a,w,.29,.255,(k*.9,-.8,-.2));B.append(aim(up,a,e));B.append(aim(fore,e,w+(w-e)*.1+[0,-.02,.03]))
    cap=cap_();B.append((cap[0]@M2.T+h,cap[1]@M2.T,*cap[2:]));q=merge(B);o['rider']=('skin',put(q,ry=np.pi))
def cap_():
    """the cap of a station master, on a skull whose middle is at 0, .03, .008"""
    a=np.linspace(-1.15,1.15,11);k=[lathe([(.100,.092),(.103,.095),(.103,.128),(.100,.131),(.108,.140),(.128,.168),(.126,.176),(.100,.182),(0,.186)],26,U,-.2),rod(np.c_[np.cos(np.linspace(0,6.283,27)[:-1])*.1035,np.full(26,.112),np.sin(np.linspace(0,6.283,27)[:-1])*.1035],.0045,6,tone=.5,closed=True)]
    for i in range(5):r=.105+i*.0125;k.append(rod(np.c_[np.sin(a)*r,np.full(11,.097)-.006*i-.10*(r-.10)*np.cos(a)*1.4,np.cos(a)*r],[.0045]+[.0085]*9+[.0045],6,tone=-.3))
    return put(merge(k),z=.0)
def stripes(l,x0,x1,y,h,z,lean=.45,w=.19):
    """boards side by side, red and cream in turn, that run up at a slant: mind this"""
    n=max(1,round((x1-x0)/w));w=(x1-x0)/n
    for i in range(n):b=bend(put(board(h,w-.004,.026,.004,.002,2,R.uniform(-.25,.15)),0,0,0,0,0,1.5708),lambda p:np.c_[p[:,0]+lean*p[:,1],p[:,1],p[:,2]]);l[i%2].append(put(b,x0+(i+.5)*w,y,z+R.uniform(-.002,.002)))
def redlamp(iron,glow,x,y,z):
    """a little red lamp on a hook: here is something"""
    f=lambda b:iron.append(put(b,x,y,z));f(lathe([(0,-.175),(.040,-.175),(.044,-.168),(.040,-.155),(.030,-.150)],14,U));f(lathe([(.034,-.055),(.046,-.050),(.040,-.036),(.018,-.016),(.012,-.004),(0,0)],14,U));f(rod([[0,0,0],[0,.03,0],[.010,.045,0],[.02,.035,0]],.0035,5));[f(rod([[.033*np.cos(a),-.155,.033*np.sin(a)],[.037*np.cos(a),-.10,.037*np.sin(a)],[.033*np.cos(a),-.052,.033*np.sin(a)]],.0030,5)) for a in np.arange(4)*1.5708+.4];glow.append(put(lathe([(0,-.152),(.028,-.152),(.032,-.10),(.028,-.055),(0,-.055)],12,U),x,y,z))
def chain(x,y0,y1,z,r=.030):
    a=np.linspace(0,6.283185,11)[:-1];n=max(1,int((y0-y1)/(r*1.55)));return merge([put(rod(np.c_[np.cos(a)*r*.62,np.sin(a)*r,np.zeros(10)],r*.22,5,closed=True),x,y0-i*r*1.55,z,(i%2)*1.5708+.3) for i in range(n)])
def hindrance(o,S):
    """everything that hangs in the way. Whatever is striped can hit you; where the wagon goes (55 cm to both sides, up to 1.25) it stays free"""
    # a beam that came down: duck
    oak=[];red=[];cream=[];iron=[];glow=[];stone=[];oak.append(put(block(3.64,.27,.25,.022,(12,2,2),.010,.5,-.2,(2.4,1.2)),0,1.735,0,0,0,.022));f=lambda l,b,**k:l.append(put(b,**k));m0=len(red),len(cream);stripes((red,cream),-1.50,1.50,0,.25,.142);M=lambda l:[put(b,0,1.735,0,0,0,.022) for b in l];red=M(red);cream=M(cream)
    for x in(-1.56,1.56,-.02):f(iron,block(.055,.315,.30,.004,(1,3,2),.001,.3,0,.64),x=x,y=1.735+.022*x,rz=.022);[f(iron,rodhead(.014),x=x,y=1.735+.022*x+v,z=.152) for v in(-.09,.09)]
    for x,a,l,z in((-1.1,.35,1.0,-.08),(-.35,-.55,.9,-.05),(.5,.25,1.3,-.10),(1.15,-.4,.8,-.04),(.1,.9,.9,-.12)):f(oak,board(l,.17,.035,.006,.006,3,R.uniform(-.6,-.1)),x=x,y=1.90+abs(np.sin(a))*l*.42,z=z,rz=a,ry=R.uniform(-.2,.2))
    for _ in range(9):f(stone,rock(R.uniform(.05,.13),.7,1,R.uniform(-.5,0),2.8),x=R.uniform(-1.3,1.3),y=1.885,z=R.uniform(-.09,.05),ry=R.uniform(0,6))
    for x in(-1.25,1.25):redlamp(iron,glow,x,1.60+.022*x,.06)
    for n,m,l in(('oak','oak',oak),('red','red',red),('cream','cream',cream),('iron','iron',iron),('glow','glow',glow),('stone','trim',stone)):o['beam-'+n]=(m,merge(l))
    # a pipe with bands: duck
    iron=[];red=[];cream=[];glow=[];y=1.735;h=lambda b,x=0.:put(b,x,y,0,0,0,1.5708);iron.append(h(lathe([(.150,-1.80),(.150,1.80)],22,U,-.1)));n=12
    for i in range(n):x=-1.5+3.0*(i+.5)/n;(red if i%2 else cream).append(h(lathe([(.148,-.122),(.154,-.120),(.154,.120),(.148,.122)],22,(2.4,1.2),R.uniform(-.3,.1)),-x))
    for x in(-1.62,1.62,0.):iron.append(put(flange(.150,.05,8),x,y,0,0,0,1.5708))
    a=np.linspace(0,6.283,23)[:-1];w=[rod(np.c_[np.cos(a)*.13,np.sin(a)*.13,0*a],.013,8,closed=True),lathe([(0,-.02),(.026,-.02),(.026,.02),(0,.02)],10,U)];w[1]=put(w[1],rx=1.5708);w+=[rod([[0,0,0],[.13*np.cos(k),.13*np.sin(k),0]],.009,6) for k in(.3,1.87,3.44,5.01)];iron+=[put(merge(w),.62,y+.30,.05,0,-.35),rod([[.62,y+.12,.02],[.62,y+.30,.05]],.020,8),put(lathe([(.05,-.03),(.06,0),(.05,.03)],12,U),.62,y+.16,.02)]
    for x in(-1.25,1.25):redlamp(iron,glow,x,y-.145,.0)
    for n,m,l in(('iron','iron',iron),('red','red',red),('cream','cream',cream),('glow','glow',glow)):o['pipe-'+n]=(m,merge(l))
    # the backbone of something that did not fit through the tunnel: duck
    c=block_((-1.85,-.24,-.30),(1.85,1.15,.30),.0175);c.on('bone');q=np.random.default_rng(4)
    for i in range(15):
        x=-1.68+i*.24;yy=.02*np.sin(i*.9);c.egg((x,yy,0),(.098,.135,.135),.02);c.egg((x+.105,yy,0),(.05,.112,.112),.03);c.rod([(x,yy+.08,-.02),(x-.05,yy+.27,-.06)],[.045,.020],.03)
        for k in(-1,1):c.rod([(x,yy+.03,k*.08),(x-.02,yy+.06,k*.24)],[.036,.018],.02)
        if i%2==1 and 1<i<14:
            for k in(-1,1):L=q.uniform(.6,1.0);c.rod([(x,yy+.05,k*.10),(x-.03,yy+.30*L,k*.235),(x-.05,yy+.75*L,k*.25),(x-.04,yy+1.08*L,k*.12)],[.030,.030,.025,.010],.015)
    o['spine']=('skin',put(solid(c.rough(.005,.12,4),uv=1.28),0,1.72,0));iron=[];glow=[]
    for x in(-1.25,1.25):redlamp(iron,glow,x,1.60,.02)
    o['spine-iron']=('iron',merge(iron));o['spine-glow']=('glow',merge(glow))
    # half a door on two chains, on your left: lean to the right, as its arrow says
    oak=[];black=[];cream=[];red=[];iron=[];glow=[]
    for i in range(5):y=1.44+i*.245;r_=R.uniform(-.07,.05) if i else 0;f(oak,board(1.50+r_,.238,.055,.010,.005,5,R.uniform(-.45,-.05)),x=-1.44+(1.50+r_)/2,y=y,z=R.uniform(-.004,.004),rz=R.uniform(-.006,.006))
    for x in(-1.20,-.20):f(oak,board(1.20,.15,.05,.010,.003,4,-.35),x=x,y=1.93,z=-.055,rz=1.5708)
    for y in(1.56,2.30):f(iron,block(1.30,.055,.014,.003,(7,1,1),.001,.3,0,.64),x=-.76,y=y,z=.036);[f(iron,rodhead(.014),x=x,y=y,z=.046) for x in(-1.34,-1.0,-.6,-.28)]
    f(black,block(.86,.50,.028,.006,(4,2,1),.002,.3,-.2,2.4),x=-.66,y=1.93,z=.045)
    f(cream,block(.44,.11,.016,.004,(2,1,1),.001,.2,.5,2.4),x=-.76,y=1.93,z=.064)
    for k in(-1,1):f(cream,block(.34,.11,.016,.004,(2,1,1),.001,.2,.5,2.4),x=-.455,y=1.93+k*.095,z=.066,rz=-k*.80)
    l=[[],[]];stripes(l,-.06,.06,0,1.16,0,0.,.12);e=[[],[]]
    for i in range(6):b=bend(put(board(.11,.20,.03,.004,.001,1,R.uniform(-.25,.15)),0,0,0,0,0,0),lambda p:np.c_[p[:,0],p[:,1]+.5*p[:,0],p[:,2]]);e[i%2].append(put(b,.035,1.43+i*.198,.040))
    red+=e[0];cream+=e[1]
    for x in(-1.16,-.24):iron.append(chain(x,3.4,2.52,0));f(iron,rod([[x,2.46,.045],[x,2.53,.02],[x,2.53,-.02],[x,2.46,-.045]],.012,6))
    redlamp(iron,glow,.02,1.34,.03)
    for n,m,l in(('oak','oak',oak),('black','black',black),('cream','cream',cream),('red','red',red),('iron','iron',iron),('glow','glow',glow)):o['door-'+n]=(m,merge(l))
    # a cage with somebody's head and a light in it, in the middle: lean to either side
    iron=[];a=np.linspace(0,6.283,19)[:-1]
    for y,r_,t in((1.36,.105,.010),(1.52,.150,.007),(1.74,.150,.007),(1.90,.085,.010)):iron.append(rod(np.c_[np.cos(a)*r_,np.full(18,y),np.sin(a)*r_],t,6,closed=True))
    for i in range(8):t=i*.7854;iron.append(rod([[np.cos(t)*q_,y,np.sin(t)*q_] for q_,y in((.105,1.36),(.148,1.50),(.152,1.63),(.145,1.76),(.085,1.90),(.02,1.98))],.0065,6))
    iron+=[put(lathe([(0,-.010),(.110,-.010),(.116,0),(.110,.010),(0,.010)],20,U),0,1.36,0),chain(0,3.4,2.02,0),rod([[0,1.96,0],[0,2.03,0]],.014,7)];o['cage-iron']=('iron',merge(iron));o['cage-skin']=('skin',put(solid(S['head'],uv=.64),0,1.545,.0,0,.10));o['cage-glow']=('glow',merge([put(lathe([(0,0),(.018,.004),(.022,.02),(.018,.05),(0,.055)],10,U),*p) for p in((.06,1.375,.075),(-.075,1.375,.03))]))
    # a stone that grew down from the roof
    c=block_((-.42,1.22,-.42),(.42,3.45,.42),.0235);c.on('stone').rod([(0,3.45,0),(.02,2.6,.01),(-.01,2.0,0),(.0,1.62,.01),(.005,1.33,0)],[.34,.21,.135,.085,.022],0,.10)
    for x,z,y,r_ in((.17,.05,2.5,.12),(-.16,-.06,2.7,.13),(.05,-.15,2.85,.13),(-.10,.12,2.25,.07)):c.rod([(x*1.2,3.45,z*1.2),(x,y+.3,z),(x*.8,y-.25,z*.8)],[r_*1.3,r_,.015],.05)
    o['rock']=('wall',solid(c.rough(.014,.16,6),uv=2.8));iron=[];glow=[];redlamp(iron,glow,0,1.34,.02);a=np.linspace(0,6.283,15)[:-1];iron.append(rod(np.c_[np.cos(a)*.085,1.56+.01*np.sin(3*a),np.sin(a)*.085],.007,5,closed=True));o['rock-iron']=('iron',merge(iron));o['rock-glow']=('glow',merge(glow))
    # the axe. It hangs from 0, 0, 0
    c=block_((-.80,-1.86,-.06),(.80,-.90,.06),.0115);c.on('iron');X=c.at((slice(0,c.n[0]),slice(0,c.n[1]),slice(0,c.n[2])));x,y,z=X[...,0],X[...,1],X[...,2];out=np.hypot(x,y+1.02)-.74;d=np.maximum(out,.66-np.hypot(x,y+.62));c.f['iron']=np.maximum(d,np.abs(z)-(.0050+.021*np.clip(-out/.17,0,1))).astype(np.float32);c.rod([(0,-1.10,0),(0,-1.45,0)],[.032,.036],.02);c.rod([(-.14,-1.27,0),(0,-1.31,0),(.14,-1.27,0)],[.012,.026,.012],.02);o['axe']=('steel',solid(c,uv=.64))
    iron=[rod([[0,0,0],[0,-.6,0],[0,-1.22,0]],[.024,.021,.024],10),put(lathe([(0,-.09),(.050,-.09),(.055,-.08),(.055,.08),(.050,.09),(0,.09)],18,U),0,0,0,0,1.5708),put(lathe([(.024,-.03),(.045,-.025),(.048,0),(.045,.025),(.024,.03)],14,U),0,-1.17,0)];[iron.append(put(lathe([(.024,-.02),(.034,-.014),(.034,.014),(.024,.02)],12,U),0,-v,0)) for v in(.3,.75)];o['axe-iron']=('iron',merge(iron));l=([],[]);stripes(l,-.035,.035,0,.5,0,0.,.07)
    red=[];cream=[];[(red if i%2 else cream).append(put(lathe([(.022,-.07),(.0285,-.068),(.0285,.068),(.022,.07)],12,(2.4,1.2)),0,-.16-i*.145,0)) for i in range(7)];o['axe-red']=('red',merge(red));o['axe-cream']=('cream',merge(cream))
    # what it hangs from: a plate in the roof, or a frame over the bridge
    fr=[board(.17,.17,.03)] ;fr=[]
    for k in(-1,1):fr.append(put(block(.16,3.9,.16,.016,(1,9,1),.006,.5,-.35,(1.2,2.4),True),k*1.62,1.50,0));fr.append(put(block(.12,.9,.11,.014,(1,2,1),.005,.5,-.35,(1.2,2.4),True),k*1.33,2.98,0,0,0,k*.78))
    fr.append(put(board(3.7,.22,.18,.016,.006,8,-.3),0,3.32,0));o['frame']=('oak',merge(fr));o['hook']=('iron',merge([put(block(.30,.05,.24,.006,(1,1,1),.002,.3,0,.64),0,3.13,0),*[put(block(.035,.17,.10,.006,(1,1,1),.001,.2,0,.64),0,3.045,k*.085) for k in(-1,1)]]))
def loco(o):
    """the train behind you: a boiler with a face. Its front is at z = 0"""
    c=block_((-.56,-.60,-.56),(.56,.62,.60),.0098);skull_(c,(0,0,0),1.,False)
    # teeth on the upper side only go so far; the brow is heavier, the cheeks deeper, and it has been riveted together
    for k in(-1,1):c.rod([(k*.05,.130,.375),(k*.17,.165,.350),(k*.31,.085,.235)],[.034,.046,.034],.05);c.egg((k*.300,-.235,.13),(.075,.12,.12),.05,cut=True)
    c.rough(.0032,.07,5);K_=1.72;sk=put(solid(c,uv=.64,k=K_),0,1.60,.42,np.pi);o['loco-skull']=('iron',sk)
    c=block_((-.40,-.62,-.20),(.40,-.02,.46),.0095);c.on('bone')
    for i in(-1,1):c.rod([(i*.300,-.085,-.03),(i*.288,-.30,.02),(i*.200,-.415,.17),(0,-.452,.300)],[.045,.055,.062,.068],.02,.03)
    for i in range(8):a=(i-3.5)*.285;cc,n=np.cos(a),np.sin(a);c.box((n*.150,-.378,.195+cc*.130),(.0165,.046,.015),.010,.008,rot(0,0,-a))
    o['loco-jaw']=('iron',put(solid(c.rough(.003,.07,6),uv=.64,k=K_),0,1.60,.42,np.pi));B=[];f=lambda b,**k:B.append(put(b,**k));turn=lambda p,z=0.,x=0.,y=1.60,n=40:B.append(put(lathe([(r_,v) for r_,v in p],n,U),x,y,z,0,1.5708))
    # the ring that holds the face, and the boiler behind it
    turn([(.60,.26),(.745,.28),(.775,.31),(.775,.40),(.745,.43),(.720,.45),(.720,1.28),(.742,1.30),(.742,1.36),(.720,1.38),(.720,2.28),(.742,2.30),(.742,2.36),(.720,2.38),(.720,3.28),(.742,3.30),(.742,3.36),(.720,3.38),(.720,4.25)])
    for i in range(22):a=i*2*np.pi/22;f(put(rodhead(.030),0,0,0,np.pi),x=.752*np.cos(a),y=1.60+.752*np.sin(a),z=.305)
    f(lathe([(.25,-.10),(.20,.0),(.165,.07),(.155,.42),(.175,.50),(.235,.60),(.250,.63),(.235,.68),(.170,.685),(.15,.60)],26,U),y=2.315,z=.80);f(lathe([(.34,-.10),(.30,.02),(.285,.08),(.285,.24),(.24,.36),(.13,.43),(0,.445)],26,U),y=2.30,z=2.0);f(lathe([(.10,-.05),(.085,.02),(.085,.16),(.05,.20),(.03,.34),(0,.36)],14,U),y=2.31,z=3.0)
    # a lamp above the brow
    f(lathe([(.02,-.16),(.10,-.15),(.125,-.10),(.13,.10),(.145,.12),(.145,.15),(.12,.15),(.115,.11),(0,.125)],22,U),y=2.47,z=.28,rx=-1.5708);f(block(.20,.16,.20,.01,(1,1,1),.002,.2,0,.64),y=2.33,z=.32)
    for k in(-1,1):
        f(block(.44,.035,4.0,.008,(1,1,8),.002,.2,0,.64),x=k*.90,y=1.06,z=2.35);f(lathe([(0,-.42),(.25,-.42),(.27,-.38),(.27,-.33),(.235,-.31),(.235,.31),(.27,.33),(.27,.38),(.25,.42),(0,.42)],24,U),x=k*.92,y=.70,z=.72,rx=1.5708)
        for y,x_,r_ in((1.96,.66,.028),(1.30,.72,.036),(1.20,.80,.022)):f(rod([[k*x_,y,.5],[k*(x_+.05),y,.7],[k*(x_+.05),y,4.0],[k*x_,y,4.2]],r_,8))
        f(lathe([(.05,-.02),(.10,.0),(.085,.03),(.065,.05),(.065,.33),(.075,.34),(.20,.36),(.215,.375),(.21,.40),(.15,.415),(0,.420)],22,U),x=k*.74,y=.86,z=-.02,rx=-1.5708)
    f(block(2.16,.30,.14,.02,(8,2,1),.004,.3,0,.64),y=.86,z=.05);f(block(1.9,.26,4.6,.02,(4,1,8),.004,.3,0,.64),y=.86,z=2.5)
    # ribs in front of the wheels: whatever lies on the rails goes up
    for i in range(11):x=-1.0+i*.2;e=abs(x);f(rod([[x,.78,-.02],[x*.96,.62,-.16-.10*(1-e)],[x*.80,.36,-.42-.30*(1-e)],[x*.58,.20,-.56-.42*(1-e)]],[.044,.046,.038,.020],8))
    f(rod([[-.60,.215,-.55],[-.3,.20,-.86],[0,.195,-.99],[.3,.20,-.86],[.60,.215,-.55]],.030,8));f(rod([[-.90,.46,-.29],[-.45,.44,-.52],[0,.43,-.63],[.45,.44,-.52],[.90,.46,-.29]],.024,8))
    # the cab
    for k in(-1,1):f(block(.05,1.25,1.35,.012,(1,4,4),.003,.2,0,.64),x=k*1.02,y=1.45,z=4.9);f(block(.06,.72,.10,.01,(1,2,1),.002,.2,0,.64),x=k*1.02,y=2.38,z=4.28);f(block(.06,.72,.10,.01,(1,2,1),.002,.2,0,.64),x=k*1.02,y=2.38,z=5.5)
    f(block(.62,.75,.05,.01,(2,2,1),.002,.2,0,.64),x=-.72,y=2.38,z=4.28);f(block(.62,.75,.05,.01,(2,2,1),.002,.2,0,.64),x=.72,y=2.38,z=4.28);a=np.linspace(-1.16,1.16,15);f(bend(block(2.36,.05,1.75,.012,(14,1,3),.002,.2,0,.64),lambda p:np.c_[p[:,0],p[:,1]-.16*(p[:,0]/1.16)**2,p[:,2]]),y=2.90,z=4.85);f(block(2.1,.10,1.5,.02,(3,1,2),.003,.2,0,.64),y=.95,z=5.0)
    o['loco-body']=('iron',merge(B));w=[lathe([(.40,-.05),(.455,-.05),(.455,.03),(.490,.035),(.490,.055),(.40,.055),(.395,.0),(.40,-.05)],32,U),lathe([(0,-.07),(.085,-.07),(.095,-.05),(.095,.06),(.07,.075),(0,.075)],16,U)]
    for i in range(10):a=i*np.pi/5;w.append(rod([[.07*np.cos(a),0,.07*np.sin(a)],[.24*np.cos(a),0,.24*np.sin(a)],[.41*np.cos(a),0,.41*np.sin(a)]],[.030,.022,.028],7))
    w.append(put(lathe([(0,-.05),(.05,-.05),(.05,.12),(0,.12)],12,U),.20,0,0));o['loco-wheel']=('iron',put(merge(w),0,0,0,0,0,-1.5708));o['loco-rod']=('iron',merge([put(block(.045,.10,2.34,.012,(1,1,6),.002,.2,0,.64),0,0,0),*[put(lathe([(0,-.045),(.085,-.045),(.09,-.03),(.09,.03),(.085,.045),(0,.045)],18,U),0,0,z,0,0,1.5708) for z in(-1.1,0,1.1)]]))
def moving(s):
    o={};S=skeleton();tub(o);rider(o,S);hindrance(o,S);loco(o)
    for k,c in S.items():o['sk-'+k]=('skin',solid(c,uv=.64))
    for k,c in creatures().items():
        if k!='rat':o[k]=('hair',solid(c,uv=.64))
    o['cap']=('black',cap_());return o
