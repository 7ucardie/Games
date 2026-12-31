"""Everybody in The Garden Nights. python cast.py [names] -> parts/; then node pack.mjs parts ../../the-garden-nights/cast.bin"""
import sys
from tailor import *
TORSO=lambda y0=9.3,y1=15.6:(lambda P:(P[:,1]>y0)&(P[:,1]<y1))
def arms(P):return np.abs(P[:,0])>1.45+.10*(14.6-P[:,1])
def trunk(f):return (np.abs(f.P[:,0])<1.7)&(f.P[:,1]>8.4)&(f.P[:,1]<15)
HEAD=lambda f:(lambda P:(P[:,1]>f.at('neck')[1]-.5)&(np.abs(P[:,0])<1.6))
HANDS=lambda f,up=.25:(lambda P:(P[:,1]<f.at('handL')[1]+up)&(np.abs(P[:,0])>np.abs(f.at('handL')[0])-.75)&(P[:,1]>f.at('handL')[1]-2.6))
def flesh(f,c,red=.6,dark=.45):
    """a face in simple strokes: red nose and cheeks, dark eye sockets, lips"""
    h=f.at('head');V=f.V
    def col(P):
        d,j=f.tree.query(P);R=V[:13380][j];x=np.abs(R[:,0]);y=R[:,1];z=R[:,2];C=np.tile(np.asarray(c,float),(len(P),1))*(.85+.3*fbm(P,1.6,3,7))[:,None];k=np.exp(-(x/.17)**2-((y-7.05)/.2)**2)*smooth(1.2,1.5,z)+.6*np.exp(-((x-.42)/.2)**2-((y-7.05)/.2)**2)*smooth(.8,1.1,z);C=C*(1-red*k[:,None])+np.array(c)*[1.25,.62,.55]*red*k[:,None];e=np.exp(-((x-.29)/.19)**2-((y-7.42)/.13)**2)*smooth(.7,1.0,z);C*=(1-dark*e)[:,None];l=np.exp(-((y-6.70)/.055)**4)*smooth(.30,.22,x)*smooth(.9,1.1,z);C=C*(1-.6*l[:,None])+np.array(c)*[.8,.38,.36]*.6*l[:,None];return C
    return col
def eyes(f,col=(.75,.72,.66),glow=0.,iris=(.10,.06,.03),r=.155):
    for s in(1,-1):
        i=[k for g in(['helper-l-eye'] if s>0 else ['helper-r-eye']) for q,_ in f.F[g] for k in q];c=(f.P[i].max(0)+f.P[i].min(0))/2;f.orb(c,r,col,(.15,0,glow*.35),'head',14,10);d=nz([s*.05,-.03,1]);f.lathe(c+d*(r*.86),d,[[.082,0],[.07,.022],[.03,.030],[0,.031]],np.array([iris,iris,(.005,)*3,(.005,)*3]) if not glow else col,12,(.1,0,glow),'head')
def boots(f,c=(.035,.024,.018),top=4.6,cuff=True,push=.24):
    f.cloth(lambda P:P[:,1]<top+.5,lambda P:np.asarray(c)*(.75+.5*fbm(P,1.2,3,5))[:,None],push,2,1,(.45,0,0),.03)
    for s in'LR':
        a=f.at('foot'+s);sg=1 if s=='L' else -1;q=np.array([a[0],0,a[2]]);foot=lambda P:smax(smin(smin(bone(P,[a[0],.75,a[2]-.25],[a[0]+sg*.05,.52,a[2]+1.1],.62,.50),bone(P,[a[0],.55,a[2]-.45],[a[0],.45,a[2]+.2],.55,.5),.3),bone(P,[a[0],1.2,a[2]-.05],[a[0],2.0,a[2]-.05],.58,.62),.35),-(P[...,1]-.10),.05);f.sculpt(foot,[q[0]-1,0,q[2]-1.4],[q[0]+1,2.0,q[2]+2],.13,lambda P:np.where(P[:,1:2]<.24,.012,1)*np.asarray(c)*(.8+.4*fbm(P,2,2,6))[:,None],(.42,0,0),bone='foot'+s)
        if cuff:k=f.at('shin'+s)*(top/f.at('shin'+s)[1])*0+(f.at('foot'+s)+(f.at('shin'+s)-f.at('foot'+s))*((top-.7)/(f.at('shin'+s)[1]-.7)));f.lathe(k-[0,.55,0],[0,1,0],[[.80,0],[1.0,.10],[1.06,.55],[.98,.62],[.80,.58]],np.asarray(c)*1.7,20,(.5,0,0),'shin'+s)
def gloves(f,c,push=.05):f.skin(HANDS(f,.1),c,(.6,0,0),0,push,1)
def belt(f,y,c=(.05,.028,.015),buckle=(.6,.42,.16),r=.42,th=.17):
    a=np.linspace(0,2*np.pi,36,endpoint=False);K=f.waist(y);c0=np.array([0,0,K[:,2].mean()]);p=np.array([c0+np.array([np.sin(t),0,np.cos(t)])*(((K-c0)@[np.sin(t),0,np.cos(t)]).max()+r) for t in a]);p[:,1]=y
    for o in(-th*.6,th*.6):f.tube(p+[0,o,0],th*.75,c,6,(.5,0,0),W=f.near(p,only=trunk(f)),closed=True)
    if buckle:z=p[0];f.box(z+[0,0,.12],[.30,.27,.06],buckle,(.35,.9,0),'hips');f.box(z+[0,0,.16],[.19,.16,.06],(.02,.015,.01),(.6,0,0),'hips')
def scarf(f,c,y=None,r=1.0,ends=1,th=.30,seed=3):
    n=f.at('neck');y=y or n[1]+.45;a=np.linspace(0,2*np.pi,30,endpoint=False)
    for k in range(2):f.tube(np.stack([np.sin(a)*r*(1.05+.08*k),y-.18+.36*k+.14*np.cos(a*2+k)-.22*np.cos(a),n[2]-.05+np.cos(a)*r*.95+.08*np.sin(a*3)],1),th*(1+.12*np.sin(a*5+k)),np.asarray(c)*(1-.12*k),8,(.95,0,0),W=f.solid(30,'neck')*.5+f.solid(30,'chest')*.5,closed=True)
    for e in range(ends):
        t=np.linspace(0,1,10);x=.45-1.0*e;P=np.stack([x+.35*t*(1 if not e else -1),y-.1-3.0*t,n[2]+r*.95+.22+.35*np.sin(t*2.2)],1);G=np.stack([np.stack([P[:,0]+w*(.30+.06*np.sin(t*7)),P[:,1],P[:,2]-.12*w*w],1) for w in np.linspace(-1,1,5)],1);i=np.arange(50).reshape(10,5);q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);W=np.zeros((50,len(NAMES)));k=np.repeat(t,5);W[:,ID['chest']]=1-k*.7;W[:,ID['front']]=k*.7;f.add(G.reshape(-1,3),q,np.asarray(c)*(.8+.3*np.repeat(np.sin(t*20)>0,5))[:,None],(.95,0,0),W,two=True)
def lantern(f,side='L',c=(.05,.045,.05)):
    g=f.at('prop'+side);b='prop'+side;k=1.25;o=g-[0,1.95*k,0];f.tube([g+np.array([np.sin(a)*.42*k,-.72*k+np.cos(a)*.62*k,0]) for a in np.linspace(-2.3,2.3,12)],.045,c,6,(.4,.8,0),b)
    f.lathe(o,[0,1,0],np.array([[0,0],[.52,0],[.55,.08],[.50,.16],[.42,.2]])*k,c,16,(.4,.8,0),b);f.lathe(o+[0,.98*k,0],[0,1,0],np.array([[.42,0],[.56,.04],[.50,.12],[.22,.34],[.16,.46],[.20,.50],[0,.56]])*k,c,16,(.4,.8,0),b)
    for i in range(4):a=i*np.pi/2+.78;f.tube([o+np.array([np.sin(a)*.43,.18,np.cos(a)*.43])*k,o+np.array([np.sin(a)*.43,1.0,np.cos(a)*.43])*k],.035*k,c,5,(.4,.8,0),b)
    f.lathe(o+[0,.18*k,0],[0,1,0],np.array([[0,0],[.33,.02],[.37,.3],[.33,.72],[.0,.80]])*k,(1,.62,.25),14,(.2,0,1.),b)
# ------------------------------------------------------------------ the people you can be
def watchman():
    """The Night Watchman: greatcoat with a double cape, wide hat, red scarf, a lantern"""
    f=Fig(*person('male',.45,extra={'head/head-fat-decr':.3,'nose/nose-hump-incr':.4,'chin/chin-prominent-incr':.3}));navy=np.array([.040,.062,.115]);co=lambda P,*a:navy*(.70+.6*fbm(P,.9,3,2))[:,None]
    f.skin(HEAD(f),flesh(f,(.42,.27,.20)));eyes(f);boots(f);f.cloth(lambda P:(P[:,1]<9.9),(.045,.042,.045),.20,2);f.cloth(TORSO(9.2),co,lambda P:np.where(arms(P),.17,.30),4,1,wrinkle=.06);f.skirt(9.9,3.6,co,flare=1.05,open_=.10,folds=8,deep=.17,torn=.12);belt(f,9.9);gloves(f,(.075,.045,.028))
    f.cape(14.95,4.3,lambda P,v:navy*(.75+.5*fbm(P,.9,3,2))[:,None],r0=1.15,arc=(.50,2*np.pi-.50),torn=.05);f.cape(15.1,2.7,lambda P,v:navy*(.9+.5*fbm(P,.9,3,2))[:,None],r0=1.05,arc=(.55,2*np.pi-.55),lift=.30,torn=.05);scarf(f,(.32,.020,.018),ends=2)
    felt=lambda P,v,r:np.where(((v>.40)&(v<.52)&(r<1.35))[:,None],np.array([.20,.012,.012]),np.array([.030,.026,.030])*(.7+.6*fbm(P,1.1,3,4))[:,None]);f.hat([[1.02,-.02],[2.35,-.10],[2.42,-.02],[2.30,.03],[1.25,.10],[1.12,.16],[1.10,.55],[1.06,1.05],[.92,1.42],[.60,1.40],[0,1.22]],felt,brim=lambda a,r:smooth(1.2,2.4,r)*(.30*np.abs(np.sin(a))**1.5-.24*np.maximum(np.cos(a),0)),tilt=(.10,0,-.05))
    h=f.at('head');R=np.random.default_rng(2);n=90;x=R.uniform(-.42,.42,n);nose=f.P[:13380][np.argmax(np.where(np.abs(f.P[:13380,0])<.1,f.P[:13380,2],-9))];root=np.stack([x,nose[1]-.34-.10*np.abs(x),nose[2]-.42-.55*x*x],1);f.strips(root,np.stack([np.sign(x)*(.35+np.abs(x)*1.8),-.45-.2*np.abs(x),0*x+.45],1),.50,.045,(.16,.10,.06),'head',droop=.35)
    lantern(f);return f,15500
def hair(f,c,roots,dirs,L=1.2,w=.09,droop=.5,seed=1,bone='head'):f.strips(roots,dirs,L,w,np.asarray(c)*np.random.default_rng(seed).uniform(.6,1.4,(len(roots),1)),bone,None,droop,seed)
def scalp(f,c,y=.62,front=.35,push=.10,sub=1):
    """short hair or a bun: the top and back of the head, a little thicker"""
    h=f.at('head');k=lambda P:(P[:,1]>h[1]+y-1.15*smooth(front,-.9,P[:,2]-h[2]))&(np.abs(P[:,0])<1.2)&(P[:,1]>h[1]-.6)&~((np.abs(P[:,0])>.80)&(P[:,1]<h[1]+.95)&(P[:,2]>h[2]-.45));f.skin(k,lambda P:np.asarray(c)*(.6+.8*(np.sin(P[:,0]*16+2*np.sin(P[:,2]*3))>0)*.4+.4*fbm(P,2,3,3))[:,None],(.5,0,0),sub,push,2)
def staff(f,side,y0,y1,c=(.10,.055,.028),r=.13,bend=.10):
    g=f.at('prop'+side);t=np.linspace(0,1,9);p=np.stack([g[0]+bend*np.sin(t*7),y0+(y1-y0)*t,g[2]+bend*np.cos(t*5)],1);f.tube(p,r*(1-.25*t),c,7,(.7,0,0),'prop'+side);return p[-1]
def gardener():
    """The Gardener: straw hat, rolled sleeves, a leather apron and a spade"""
    f=Fig(*person('female',.6,mix={'african':.6,'caucasian':.4},weight={'average':.6,'max':.4}));sk=(.20,.105,.062);green=np.array([.075,.115,.048]);f.skin(HEAD(f),flesh(f,sk,.35));f.skin(lambda P:(np.abs(P[:,0])>1.6)&(P[:,1]<12.6)&(P[:,1]>8),flesh(f,sk,0,0));eyes(f);boots(f,(.05,.030,.018),3.4);gloves(f,(.17,.095,.04),.10)
    f.cloth(lambda P:TORSO(9.3)(P)&~((np.abs(P[:,0])>1.6)&(P[:,1]<12.1)),lambda P:np.array([.40,.35,.26])*(.7+.55*fbm(P,1.1,3,2))[:,None]*np.where(np.sin(P[:,0]*9)>.75,.62,1)[:,None],lambda P:np.where(arms(P),.24,.20),3,1,wrinkle=.07)
    for s in'LR':e=f.at('fore'+s);d=nz(f.at('hand'+s)-e);f.lathe(e+d*.02,d,[[.60,0],[.74,.06],[.78,.34],[.70,.50],[.56,.46]],(.36,.31,.23),16,(.9,0,0),'fore'+s)
    f.skirt(10.2,1.7,lambda P,v:green*(.7+.6*fbm(P,.8,3,2))[:,None]*(1-.35*smooth(.75,1,v))[:,None],flare=1.75,folds=11,deep=.20,torn=.08);le=np.array([.17,.085,.036]);ap=lambda P,v:le*(.65+.7*fbm(P,.9,3,5))[:,None];f.skirt(10.5,4.4,ap,flare=1.25,off=.52,arc=(-.95,.95),nu=22,folds=3,deep=.10,mat=(.6,0,0));f.cloth(lambda P:(P[:,2]>.2)&(np.abs(P[:,0])<1.05)&(P[:,1]>10.2)&(P[:,1]<13.8),lambda P:le*(.7+.6*fbm(P,.9,3,5))[:,None],.42,2,1,(.6,0,0),.02);belt(f,10.4,(.09,.045,.02),r=.62)
    for s in(1,-1):f.tube([[s*.85,13.7,1.35],[s*.95,14.7,.75],[s*.9,14.9,-.2],[s*.7,13.6,-1.25]],.10,(.12,.06,.025),6,(.6,0,0),'chest')
    scalp(f,(.16,.15,.145),.55);h=f.at('head');f.orb(h+[0,.55,-1.25],.62,(.17,.16,.155),(.6,0,0),'head',12,8);st=np.array([.46,.31,.11]);f.hat([[1.0,0],[2.75,-.22],[2.85,-.14],[2.70,-.06],[1.25,.10],[1.10,.2],[1.05,.8],[.80,1.15],[0,1.22]],lambda P,v,r:np.where(((v>.52)&(v<.68)&(r<1.3))[:,None],np.array([.16,.030,.025]),st*(.55+.5*(np.sin(r*26)>0)*.5+.45*fbm(P,2,2,3))[:,None]),brim=lambda a,r:smooth(1.2,2.8,r)*(.22*np.sin(a*3+1)+.18*np.sin(a*2)),tilt=(.06,0,.05),mat=(.95,0,0),n=44)
    g=f.at('propR');p=staff(f,'R',4.2,15.6,(.20,.115,.05),.13,.02);b='propR';f.tube([p-[.42,0,0],p+[.42,0,0]],.12,(.20,.115,.05),6,(.7,0,0),b);bl=lambda P:smax(smax(np.abs(P[...,2]-g[2]-.16*((P[...,0]-g[0])/.8)**2)-.055,np.abs(P[...,0]-g[0])-.82*np.clip(1.05-(np.maximum(2.9-P[...,1],0)/2.2)**2,.05,1)**.5,.05),np.abs(P[...,1]-2.7)-1.9,.08);f.sculpt(bl,[g[0]-1.1,.6,g[2]-.4],[g[0]+1.1,4.8,g[2]+.6],.09,lambda P:np.array([.32,.33,.35])*(.5+.8*fbm(P,1.5,3,8))[:,None],(.38,.85,0),b);return f,15000
def vicar():
    """The Vicar: long black robe, purple stole, a round hat, a staff with a cross and holy water"""
    f=Fig(*person('male',.85,weight={'average':.6,'min':.4},extra={'head/head-fat-decr':.3,'nose/nose-hump-incr':.5,'nose/nose-scale-depth-incr':.3}));sk=(.40,.26,.20);bl=np.array([.022,.020,.026]);cl=lambda P,*a:bl*(.7+.8*fbm(P,.9,3,2))[:,None];f.skin(HEAD(f),flesh(f,sk,.7,.55));f.skin(HANDS(f),flesh(f,sk,0,0));eyes(f);boots(f,(.02,.017,.018),2.2,False);f.cloth(TORSO(9.2),cl,lambda P:np.where(arms(P),.24,.24),4,1,wrinkle=.07);f.skirt(9.9,.9,cl,flare=1.25,folds=10,deep=.20,nv=14);f.cape(14.9,3.2,lambda P,v:bl*1.25*(.7+.8*fbm(P,.9,3,2))[:,None],r0=1.05,arc=(.35,2*np.pi-.35))
    n=f.at('neck');a=np.linspace(0,2*np.pi,24,endpoint=False);f.tube(np.stack([np.sin(a)*.86,n[1]+.30-.16*np.cos(a),n[2]+np.cos(a)*.84],1),.17,(.62,.60,.55),8,(.8,0,0),'neck',closed=True);pu=np.array([.13,.018,.17])
    for s in(1,-1):
        t=np.linspace(0,1,16);y=14.9-9.6*t;z=np.interp(y,[5,9.5,10.5,13,14,14.9],[2.05,1.62,1.50,1.72,1.5,.75]);x=s*(.62-.05*t);G=np.stack([np.stack([x+w*.34,y,z+.02-.05*w*w],1) for w in np.linspace(-1,1,4)],1);i=np.arange(64).reshape(16,4);q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);W=np.zeros((64,len(NAMES)));k=np.repeat(smooth(9.8,7,y),4);W[:,ID['chest']]=(1-k);W[:,ID['front']]=k;C=np.repeat(pu[None],64,0);C[np.repeat((t>.90)&(t<.97),4)]=[.52,.36,.10];C[(np.repeat((t>.74)&(t<.86),4))&(np.tile([0,1,1,0],16)>0)]=[.52,.36,.10];f.add(G.reshape(-1,3),q,C,(.8,0,0),W,two=True)
    for i in range(9):f.orb([0,13.6-.95*i,np.interp(13.6-.95*i,[5,9.5,10.5,13,14],[1.95,1.52,1.42,1.62,1.4])],.075,(.45,.32,.12),(.35,.9,0),'chest' if i<4 else 'front',7,5)
    f.tube([[0,12.6,1.92],[0,11.3,1.86]],.075,(.55,.56,.60),6,(.25,.95,0),'chest');f.tube([[-.36,12.25,1.92],[.36,12.25,1.92]],.075,(.55,.56,.60),6,(.25,.95,0),'chest');h=f.at('head');R=np.random.default_rng(5);t=np.concatenate([R.uniform(1.0,2.4,40),R.uniform(3.9,5.3,40),R.uniform(2.4,3.9,30)]);hair(f,(.42,.41,.39),np.stack([np.sin(t)*.82,h[1]+R.uniform(.15,.75,110),h[2]+.05+np.cos(t)*.95],1),np.stack([np.sin(t)*.9,-.5+0*t,np.cos(t)*.6-.2],1),.75,.08,.5)
    f.hat([[1.0,-.02],[2.05,-.06],[2.12,.02],[2.0,.08],[1.12,.12],[1.02,.24],[.95,.62],[.62,.86],[0,.92]],lambda P,v,r:bl*1.3*(.7+.7*fbm(P,1,3,4))[:,None],brim=lambda a,r:smooth(1.2,2.1,r)*.12*np.abs(np.sin(a)),mat=(.7,0,0))
    p=staff(f,'R',.2,18.4,(.13,.075,.04),.12,.03);b='propR';si=(.62,.64,.68);f.tube([p-[0,.2,0],p+[0,2.1,0]],.10,si,7,(.22,.95,.05),b);f.tube([p+[-.68,1.3,0],p+[.68,1.3,0]],.10,si,7,(.22,.95,.05),b);f.orb(p+[0,1.3,0],.20,(.75,.88,1),(.2,0,.55),b,10,7);g=f.at('propL');f.lathe(g-[0,1.45,0],[0,1,0],[[0,0],[.34,.02],[.44,.25],[.40,.62],[.14,.95],[.13,1.25],[.18,1.30],[.17,1.36],[0,1.38]],(.45,.75,1),14,(.1,0,.42),'propL');return f,14500
def maid():
    """The Kitchen Maid: black dress, white apron and cap, a belt full of knives"""
    f=Fig(*person('female',.05,mix={'asian':.4,'caucasian':.6},weight={'min':.5,'average':.5}));sk=(.46,.30,.225);bl=np.array([.030,.029,.040]);wh=np.array([.56,.54,.49]);cl=lambda P,*a:bl*(.7+.8*fbm(P,.9,3,2))[:,None];f.skin(HEAD(f),flesh(f,sk,.55,.3));f.skin(HANDS(f),flesh(f,sk,.0,0));eyes(f);boots(f,(.025,.020,.022),3.0,False,.16);f.cloth(lambda P:P[:,1]<8,(.030,.029,.034),.05,1,1,wrinkle=.0);f.cloth(TORSO(9.6),cl,lambda P:np.where(arms(P),.15+.26*smooth(12.4,14.2,P[:,1]),.12),3,1,wrinkle=.05);f.skirt(10.9,3.6,cl,flare=2.3,folds=13,deep=.22,off=.22)
    f.skirt(3.95,3.1,lambda P,v:wh*.8*(.8+.3*fbm(P,2,2,3))[:,None],flare=.35,folds=26,deep=.16,off=2.42,nv=3,nu=90) if 0 else None;ap=lambda P,v:wh*(.75+.35*fbm(P,1.2,3,5))[:,None]*np.where(v>.9,.8,1)[:,None];f.skirt(11.0,4.7,ap,flare=1.95,off=.36,arc=(-1.05,1.05),nu=30,folds=7,deep=.15);f.cloth(lambda P:(P[:,2]>.2)&(np.abs(P[:,0])<.8)&(P[:,1]>10.8)&(P[:,1]<13.7),lambda P:wh*(.75+.35*fbm(P,1.2,3,5))[:,None],.26,2,1,(.9,0,0),.02);belt(f,11.0,tuple(wh*.8),None,.36,.22)
    for s in(1,-1):
        t=np.linspace(-.9,1.0,16);R0=np.stack([np.full(16,s*.98)+s*.30*np.exp(-(t*1.6)**2),13.9+1.2*np.cos(t*1.2),.35+t*-1.05],1);n=nz([s*.8,.6,0]);i=np.arange(32).reshape(16,2);G=np.stack([R0,R0+n*(.55+.10*np.sin(t*24))[:,None]+np.stack([0*t,.12*np.sin(t*24+1),0*t],1)],1);f.add(G.reshape(-1,3),np.stack([i[:-1,0],i[1:,0],i[1:,1],i[:-1,1]],-1),wh*.9,(.9,0,0),bone='chest',two=True)
        f.lathe(f.at('hand'+('L' if s>0 else 'R'))+[0,.25,0],nz(f.at('hand'+('L' if s>0 else 'R'))-f.at('fore'+('L' if s>0 else 'R'))),[[.42,-.3],[.50,-.2],[.52,.1],[.44,.16]],tuple(wh),14,(.9,0,0),'fore'+('L' if s>0 else 'R'))
    br=(.085,.040,.020);scalp(f,br,.45,.45,.13);h=f.at('head');f.orb(h+[0,.75,-1.20],.58,br,(.45,0,0),'head',12,8);R=np.random.default_rng(6);t=np.concatenate([R.uniform(.35,1.2,26),R.uniform(5.1,5.95,26)]);hair(f,br,np.stack([np.sin(t)*.80,h[1]+1.0+0*t,h[2]+.12+np.cos(t)*.85],1),np.stack([np.sin(t)*.8,-.7+0*t,np.cos(t)*.35],1),.85,.09,.5)
    f.hat([[1.28,-.28],[1.42,-.10],[1.22,.06],[1.30,.4],[1.16,.85],[.70,1.12],[0,1.18]],lambda P,v,r:wh*(.72+.4*fbm(P,1.5,3,3))[:,None],at=h+[0,.92,-.15],brim=lambda a,r:smooth(1.2,1.42,r)*.13*np.sin(a*17),tilt=(-.22,0,0),mat=(.92,0,0),n=68);y=10.55
    for i in range(6):a=-1.3+.34*i-(.0 if i<3 else -.9);x=np.sin(a)*1.85;z=.45+np.cos(a)*1.62;f.lathe([x,y-.1,z],[0,-1,0],[[0,-.62],[.085,-.6],[.085,-.05],[.16,0],[.12,.08],[.10,.9],[0,1.25]],np.array([[.10,.05,.02]]*3+[[.5,.36,.12]]+[[.55,.56,.60]]*3),7,(.3,.6,0),'hips')
    g=f.at('propR');f.lathe(g+[0,.45,0],[0,-1,0],[[0,0],[.11,.02],[.11,.75],[.20,.80],[.16,.88],[.13,.95],[.12,2.1],[0,2.75]],np.array([[.10,.05,.02]]*3+[[.5,.36,.12]]*2+[[.60,.62,.66]]*3),7,(.25,.7,0),'propR');return f,14500
def undertaker():
    """The Undertaker: tall hat with mourning ribbons, tailcoat, mallet and stakes"""
    f=Fig(*person('male',.45,weight='min',muscle='average',extra={'head/head-scale-vert-incr':.4,'head/head-fat-decr':.6,'cheek/l-cheek-volume-decr':.7,'cheek/r-cheek-volume-decr':.7,'nose/nose-scale-vert-incr':.4}),out=.30);sk=(.42,.36,.31);bl=np.array([.020,.020,.024]);cl=lambda P,*a:bl*(.7+.9*fbm(P,.9,3,2))[:,None];f.skin(HEAD(f),flesh(f,sk,.2,.62));f.skin(HANDS(f),(.03,.028,.03),(.6,0,0),0,.05,1);eyes(f);boots(f,(.018,.015,.016),1.9,False)
    f.cloth(lambda P:P[:,1]<9.9,lambda P:np.array([.070,.070,.078])*(.7+.5*fbm(P,1,3,8))[:,None]*np.where(np.sin(np.arctan2(P[:,0]-np.sign(P[:,0])*1.2,P[:,2])*9)>.55,.45,1)[:,None],.15,2,1,wrinkle=.05);f.cloth(lambda P:TORSO(9.6)(P)&~((P[:,2]>.55)&(np.abs(P[:,0])<.62-.05*(P[:,1]-12))&(P[:,1]<14.6)),cl,lambda P:np.where(arms(P),.13,.24),3,1,wrinkle=.05);f.cloth(lambda P:TORSO(9.6)(P)&(P[:,2]>.1)&(np.abs(P[:,0])<1.1),lambda P:np.where((P[:,1:2]<12.4),np.array([.055,.05,.06]),np.array([.55,.53,.48])),.12,2,1,wrinkle=.02)
    f.skirt(10.1,2.3,cl,flare=1.0,arc=(1.15,2*np.pi-1.15),folds=5,deep=.16,back=1.8,nu=44,torn=.05);belt(f,10.0,(.02,.018,.02),None,.24,.12);n=f.at('neck');f.tube([[-.62,14.75,.75],[0,14.5,1.35],[.62,14.75,.75]],.26,tuple(bl*1.5),8,(.5,0,0),'chest');f.box([0,14.25,1.62],[.42,.20,.12],tuple(bl*1.6),(.5,0,0),'chest')
    for s in(1,-1):G=np.array([[[s*.42,14.6,1.22],[s*1.15,14.35,.95]],[[s*.42,13.4,1.72],[s*1.35,13.3,1.42]],[[s*.40,12.2,1.80],[s*.95,12.2,1.62]],[[s*.42,11.1,1.62],[s*.55,11.1,1.60]]])+[0,0,.10];i=np.arange(8).reshape(4,2);f.add(G.reshape(-1,3),np.stack([i[:-1,0],i[1:,0],i[1:,1],i[:-1,1]],-1)[:,::-1 if s<0 else 1],bl*2.2,(.35,0,0),bone='chest',two=True)
    scalp(f,(.045,.04,.04),.60);h=f.at('head');R=np.random.default_rng(5);t=np.concatenate([R.uniform(1.0,1.55,40),R.uniform(4.73,5.28,40)]);hair(f,(.07,.065,.065),np.stack([np.sin(t)*.80,h[1]+R.uniform(-.35,.75,80),h[2]+.05+np.cos(t)*.8],1),np.stack([np.sin(t)*.7,-.8+0*t,.35+0*t],1),.55,.09,.3)
    f.hat([[1.0,-.02],[1.72,.0],[1.80,.09],[1.70,.16],[1.10,.14],[1.04,.3],[.98,1.2],[1.02,2.2],[1.12,2.95],[1.06,3.05],[0,3.02]],lambda P,v,r:np.where(((v>.44)&(v<.60)&(r<1.2))[:,None],np.array([.008,.008,.010]),bl*1.7*(.7+.6*fbm(P,1,3,4))[:,None]),brim=lambda a,r:smooth(1.1,1.8,r)*.34*np.abs(np.sin(a))**2,mat=(.32,0,0),n=34);c0=f.crown()
    for s in(1,-1):t=np.linspace(0,1,9);P=np.stack([s*(.35+.15*t),c0[1]+.7-3.8*t,c0[2]-1.1-.75*np.sin(t*1.9)],1);G=np.stack([P-[.24,0,0],P+[.24,0,0]],1);i=np.arange(18).reshape(9,2);W=np.zeros((18,len(NAMES)));k=np.repeat(t,2);W[:,ID['hat']]=1-k*.8;W[:,ID['cape']]=k*.8;f.add(G.reshape(-1,3),np.stack([i[:-1,0],i[1:,0],i[1:,1],i[:-1,1]],-1),(.02,.02,.026),(.6,0,0),W,two=True)
    for i in range(7):x=-.75+.25*i;f.lathe([x*.8,11.0+.15*(i%3),-1.75-.12*(i%2)],nz([.10*x,1,-.08]),[[0,0],[.16,.02],[.15,2.7],[.03,3.4],[0,3.42]],np.array([.24,.14,.065])*(.7+.15*(i%4)),7,(.85,0,0),'chest')
    f.tube([[-1.2,13.0,-1.6],[0,13.0,-2.05],[1.2,13.0,-1.6]],.09,(.09,.045,.02),6,(.6,0,0),'chest');g=f.at('propR');b='propR';f.tube([g+[0,.6,0],g-[0,2.6,0]],.11,(.17,.095,.045),7,(.7,0,0),b);f.lathe(g+[0,-2.6,-.85],[0,0,1],[[0,0],[.40,.02],[.46,.14],[.42,.85],[.46,1.56],[.40,1.68],[0,1.70]],(.20,.11,.05),12,(.7,0,0),b);return f,14500
def crowkeeper():
    """The Crow Keeper: a cloak of feathers, a deep hood and a crow that never leaves"""
    f=Fig(*person('male',.9,weight={'min':.5,'average':.5},extra={'nose/nose-scale-depth-incr':.5,'nose/nose-hump-incr':.8,'nose/nose-point-down':.6}));sk=(.34,.23,.17);R=np.random.default_rng(12);f.skin(HEAD(f),flesh(f,sk,.6,.6));f.skin(HANDS(f),flesh(f,sk,0,0));eyes(f);boots(f,(.05,.034,.022),3.8);br=np.array([.085,.062,.042]);cl=lambda P,*a:br*(.6+.9*fbm(P,1,3,2))[:,None];f.cloth(TORSO(9.2),cl,lambda P:np.where(arms(P),.24,.30),3,1,wrinkle=.10);f.cloth(lambda P:P[:,1]<9.9,(.05,.044,.038),.2,2,1);f.skirt(9.8,3.6,cl,flare=1.0,folds=8,deep=.2,torn=.9,open_=.15);belt(f,9.8,(.10,.06,.03),None,.45,.16)
    bk=np.array([.024,.026,.038]);f.cape(15.0,9.8,lambda P,v:bk*(.7+.7*fbm(P,1,3,2))[:,None],r0=1.15,arc=(.62,2*np.pi-.62),lift=.40,folds=6,deep=.2,torn=.12,arms=.45,nu=60,nv=16)
    P,T,N,C,M,W,_=f.parts[-2];k=R.permutation(len(P))[:560];k=k[P[k,1]>5.2];dn=np.tile([0,-1.,0],(len(k),1))+N[k]*.38+R.normal(0,.12,(len(k),3));f.strips(P[k]+N[k]*.03,dn,1.55,.20,np.array([.032,.036,.058])*R.uniform(.5,1.9,(len(k),1)),None,W[k],.12,3,(.42,0,0));n=130;t=R.uniform(.45,2*np.pi-.45,n);nk=f.at('neck');f.strips(np.stack([np.sin(t)*1.25,15.05+R.uniform(-.35,.25,n),nk[2]-.1+np.cos(t)*1.15],1),np.stack([np.sin(t),R.uniform(-.5,.35,n),np.cos(t)],1),1.35,.20,np.array([.034,.038,.060])*R.uniform(.5,1.9,(n,1)),'chest',droop=.35,mat=(.42,0,0))
    h=f.at('head');op=lambda P:smax(np.abs(smin(egg(P,h+[0,.62,-.12],[1.30,1.66,1.50]),bone(P,h+[0,-.6,-.35],h+[0,-1.5,-.5],1.05,1.40),.5))-.08,(P[...,2]-h[2]-.62-.30*(P[...,1]-h[1]-.4)),.05);f.sculpt(op,h+[-2,-3.2,-2.4],h+[2,2.8,2],.13,lambda P:np.array([.040,.040,.054])*(.6+.9*fbm(P,1.2,3,4))[:,None],(.9,0,0),W=lambda P:(lambda k:np.stack([k if i==ID['head'] else 1-k if i==ID['chest'] else 0*k for i in range(len(NAMES))],1))(smooth(h[1]-1.9,h[1]-.7,P[:,1])))
    n=70;x=R.uniform(-.42,.42,n);nose=f.P[:13380][np.argmax(np.where(np.abs(f.P[:13380,0])<.1,f.P[:13380,2],-9))];hair(f,(.34,.33,.31),np.stack([x,nose[1]-.95-.2*R.random(n)+.55*np.abs(x),nose[2]-.55-.7*x*x],1),np.stack([x*.5,-1+0*x,.35+0*x],1),1.7,.11,.25,4)
    p=staff(f,'R',.1,17.6,(.11,.07,.04),.17,.22);b='propR';f.sculpt(lambda P:smin(ball(P,p+[0,.35,.05],.42),bone(P,p+[0,.30,.3],p+[0,.10,1.15],.24,.03),.15),p+[-.6,-.3,-.6],p+[.6,1,1.4],.09,(.50,.46,.36),(.6,0,0),b)
    for s in(1,-1):f.orb(p+[s*.24,.42,.34],.11,(.6,.9,1),(.3,0,.8),b,8,6)
    n=24;t=R.uniform(0,6.28,n);f.strips(p+np.stack([.15*np.sin(t),-.3+0*t,.15*np.cos(t)],1),np.stack([np.sin(t)*.6,-1+0*t,np.cos(t)*.6],1),1.5,.15,np.array([.03,.034,.055])*R.uniform(.5,1.8,(n,1)),b,droop=.1,mat=(.42,0,0));q=np.array([2.0,15.35,-.05]);cw=(.022,.024,.036);f.sculpt(lambda P:smin(smin(egg(P,q+[0,.42,-.1],[.36,.40,.72]),ball(P,q+[0,.98,.36],.30),.22),bone(P,q+[0,.95,.6],q+[0,.86,1.0],.10,.015),.05),q+[-.7,-.3,-1.2],q+[.7,1.6,1.3],.08,cw,(.35,0,0),'chest');f.strips(q+np.array([[x,.35,-.55] for x in np.linspace(-.2,.2,7)]),np.array([[x*.4,-.35,-1] for x in np.linspace(-1,1,7)]),1.3,.13,cw,'chest',droop=.1)
    for s in(1,-1):f.orb(q+[s*.24,1.06,.50],.055,(1,.75,.3),(.2,0,.7),'chest',6,5)
    return f,16500
def scarecrow():
    """straw in an old coat: sack for a face, bent hat, rags"""
    f=Fig(*person('male',.2,weight='min',muscle='min',extra={'armslegs/l-lowerarm-scale-vert-incr':.6,'armslegs/r-lowerarm-scale-vert-incr':.6}),out=.40);R=np.random.default_rng(4);ST=np.array([.50,.33,.10])
    def patch(P,*a):
        q=np.floor(P*[.62,.55,.62]+.3*np.sin(P[:,[1,2,0]]*.8)).astype(int);k=h1(q[:,0]+40,q[:,1]+40,q[:,2]+40,3);C=np.where((k>.80)[:,None],[.21,.065,.032],np.where((k>.64)[:,None],[.070,.082,.060],np.where((k<.12)[:,None],[.26,.17,.07],[.135,.072,.034])));return C*(.62+.76*fbm(P,1.1,3,2))[:,None]
    f.cloth(lambda P:P[:,1]<9.9,lambda P:np.array([.085,.080,.070])*(.6+.8*fbm(P,1,3,8))[:,None]*np.where(noise(P,.8,31)>.74,2.1,1)[:,None],.42,2,1,wrinkle=.20);f.cloth(TORSO(9.0,15.4),patch,lambda P:np.where(arms(P),.26,.46),3,1,wrinkle=.13);f.skirt(9.8,5.6,patch,flare=1.0,open_=.22,folds=7,deep=.22,torn=1.5,off=.45,nu=44,nv=8)
    a=np.linspace(0,2*np.pi,24,endpoint=False);K=f.waist(9.9);rr=K[:,0].max()+.62;f.tube(np.stack([np.sin(a)*rr,9.9+.05*np.sin(a*3),K[:,2].mean()+np.cos(a)*rr*.82],1),.16,(.36,.27,.14),7,(.95,0,0),W=f.near(np.stack([np.sin(a)*rr,0*a+9.9,np.cos(a)*rr*.8],1),only=trunk(f)),closed=True)
    # a sack for a head, tied with rope
    h=f.at('head')+np.array([0,.95,.12]);sack=lambda P:smin(smin(egg(P,h,[1.12,1.30,1.14])+.05*np.sin(P[...,0]*4+P[...,1]*3)*np.sin(P[...,1]*5+P[...,2]*4),bone(P,h-[0,1.2,.1],h-[0,1.75,.12],.55,.60),.5),bone(P,h-[0,1.85,.1],h-[0,2.4,.1],.55,1.0),.12)+.05*np.sin(np.arctan2(P[...,0],P[...,2])*9)*smooth(.3,-1.5,P[...,1]-h[1])
    def face(P):
        q=P-h;C=np.array([.36,.25,.13])*(.62+.75*fbm(P,1.5,3,6))[:,None]*(1-.22*((np.sin(q[:,0]*26)*np.sin(q[:,1]*26))>.35))[:,None];z=q[:,2]>.2;x=q[:,0];y=q[:,1]
        for s in(1,-1):e=(np.maximum(np.abs(x-s*.40)*1.0+np.maximum(0,(y-.10-s*(x-s*.40)*.45))*1.6,-(y+.16)*1.5)<.25)&(y<.36)&z;C[e]=[.008,.005,.004]
        m=np.abs(y+.50-.42*x*x+.05*np.sin(x*9))<.055;C[m&z&(np.abs(x)<.72)]=[.01,.006,.004];t=(np.abs(((x*5.2+.5)%1)-.5)<.12)&(np.abs(y+.50-.42*x*x)<.17)&z&(np.abs(x)<.74);C[t]=[.02,.013,.009];return C
    f.sculpt(sack,h-[1.6,2.7,1.6],h+[1.6,1.6,1.6],.085,face,(.96,0,0),'head')
    for s in(1,-1):f.orb(h+[s*.40,.02,.98],.13,(1,.40,.08),(.4,0,1.),'head',10,7)
    b=np.linspace(0,2*np.pi,20,endpoint=False);f.tube(h+np.stack([np.sin(b)*.66,-1.78+.05*np.sin(b*2),np.cos(b)*.66-.1],1),.10,(.42,.32,.17),6,(.95,0,0),'head',closed=True)
    old=np.array([.050,.034,.026]);bend=lambda G:G+np.stack([.62*smooth(1.0,3.2,G[...,1])**1.5*1.3,-.35*smooth(1.6,3.2,G[...,1]),-.35*smooth(.8,3.2,G[...,1])],-1)
    f.hat([[1.05,0],[2.05,-.12],[2.15,-.04],[2.0,.04],[1.2,.10],[1.08,.25],[.92,.9],[.62,1.7],[.34,2.5],[.12,3.1],[0,3.2]],lambda P,v,r:np.where(((v>.42)&(v<.56)&(r<1.3))[:,None],np.array([.20,.10,.03]),old*(.6+.8*fbm(P,1.2,3,4))[:,None]),at=h+[0,.62,-.05],n=30,brim=lambda a,r:smooth(1.2,2.2,r)*(.26*np.sin(a*2+.6)-.10+.10*np.sin(a*5)),tilt=(-.13,0,.10),bend=bend,mat=(.95,0,0))
    # straw where the cloth ends
    def tuft(c,d,n,spread,L,w=.055,bone=None,W=None,droop=.35):dv=np.asarray(d,float)+R.normal(0,spread,(n,3));r=np.asarray(c)+R.normal(0,.16,(n,3));f.strips(r,dv,L,w,ST*R.uniform(.6,1.35,(n,1)),bone,None if W is None else np.repeat(W,n,0),droop,int(R.integers(99)))
    for s in'LR':
        w=f.at('hand'+s);e=f.at('fore'+s);d=nz(w-e);tuft(w-d*.1,d,46,.30,1.45,bone='hand'+s,droop=.2)
        for k in range(4):x=nz(d+np.array([(k-1.5)*.24,0,.18+.10*k]));p=[w+x*.3,w+x*1.1+[0,-.05,.05],w+x*1.75+[(k-1.5)*.10,-.35,.16],w+x*2.2+[(k-1.5)*.12,-.85,.12]];f.tube(p,[.10,.085,.06,.012],(.11,.065,.035),6,(.9,0,0),'hand'+s)
        k=f.at('foot'+s);tuft(k+[0,.9,0],[0,-1,.2],40,.35,1.0,bone='foot'+s,droop=.0);f.tube([k+[0,1.2,0],k+[0,.4,0],[k[0],.05,k[2]+.05]],[.20,.16,.13],(.12,.07,.04),7,(.9,0,0),'foot'+s)
    n=54;t=R.uniform(0,2*np.pi,n);f.strips(np.stack([np.sin(t)*.85,14.75+R.normal(0,.12,n),f.at('neck')[2]+np.cos(t)*.8],1),np.stack([np.sin(t),R.uniform(-.1,.8,n),np.cos(t)],1),1.15,.055,ST*R.uniform(.6,1.35,(n,1)),'chest',droop=.45)
    n=60;t=R.uniform(.3,2*np.pi-.3,n);rr=1.75;p=np.stack([np.sin(t)*rr*1.25,6.6+R.normal(0,.35,n),f.piv[0][2]+.35+np.cos(t)*rr*1.05],1);W=np.zeros((n,len(NAMES)));sd=np.sin(t);W[:,ID['legL']]=smooth(-.4,.4,sd);W[:,ID['legR']]=1-smooth(-.4,.4,sd);f.strips(p,np.stack([np.sin(t)*.5,-1+0*t,np.cos(t)*.5],1),1.3,.055,ST*R.uniform(.55,1.25,(n,1)),W=W,droop=.0)
    f.tube([[-4.4,14.35,f.at('chest')[2]-1.05],[0,14.5,f.at('chest')[2]-1.15],[4.4,14.3,f.at('chest')[2]-1.05]],[.13,.15,.13],(.13,.08,.045),7,(.9,0,0),'chest');return f,8500
def dead():
    """somebody who did not stay down: torn shirt, bare feet, earth all over"""
    f=Fig(*person('male',.75,weight='min',muscle='min',extra={'head/head-fat-decr':.8,**{f'cheek/{s}-cheek-volume-decr':.9 for s in'lr'}}),out=.30);SK=np.array([.21,.25,.155]);R=np.random.default_rng(8);mud=lambda P:smooth(.52,.68,fbm(P,.8,3,44))[:,None]
    sk=lambda P:flesh(f,SK,.25,.75)(P)*(1-.62*mud(P))+np.array([.035,.026,.018])*.62*mud(P);bare=lambda P:~((P[:,1]>5.6)&(P[:,1]<14.6)&(np.abs(P[:,0])<1.9));f.skin(bare,sk,(.62,0,0));eyes(f,(.45,1,.55),1.,r=.15)
    sh=np.array([.30,.29,.22]);hole=lambda P:noise(P,.62,21)<.70;torn=lambda P:(P[:,1]>9.2)&(P[:,1]<15.0)&~((np.abs(P[:,0])>2.35)&(P[:,1]<11.2+1.0*noise(P*[1,0,1],2,5)))&hole(P);f.skin(lambda P:(P[:,1]>5)&(P[:,1]<14.7),lambda P:sk(P)*(.65+.45*(np.sin(P[:,1]*7.5)>.2))[:,None],(.6,0,0));f.cloth(torn,lambda P:(sh*(.55+.8*fbm(P,1,3,12))[:,None])*(1-.7*mud(P))+np.array([.05,.035,.022])*.7*mud(P),.26,2,1,wrinkle=.16)
    f.cloth(lambda P:(P[:,1]<9.9)&(P[:,1]>3.6+1.8*noise(P*[1,0,1],1.6,6)),lambda P:np.array([.052,.048,.050])*(.6+.9*fbm(P,1,3,14))[:,None],.26,2,1,wrinkle=.14);f.skirt(9.7,7.9,lambda P,v:sh*(.35+.6*fbm(P,1,3,12))[:,None],flare=.5,open_=.35,folds=6,deep=.16,torn=1.3)
    n=70;t=R.uniform(.9,2*np.pi-.9,n);h=f.at('head');f.strips(np.stack([np.sin(t)*.72,h[1]+R.uniform(.75,1.45,n),h[2]+.1+np.cos(t)*.85],1),np.stack([np.sin(t)*.5,-.3+0*t,np.cos(t)*.5-.15],1),1.5,.05,(.17,.17,.14),'head',droop=.7);f.tube([[.25,14.7,1.15],[.2,13.7,1.5],[.05,12.6,1.45]],[.14,.20,.05],(.10,.02,.02),6,(.8,0,0),'chest');f.err=.03;return f,9000
ALL=dict(watchman=watchman,gardener=gardener,vicar=vicar,maid=maid,undertaker=undertaker,crowkeeper=crowkeeper,straw=scarecrow,dead=dead)
if __name__=='__main__':
    names=[a for a in sys.argv[1:] if a in ALL] or list(ALL);o=geo.Out('parts');o.J['names']=NAMES;o.J['parent']=PARENT
    for n in names:f,t=ALL[n]();f.done(o,n,t)
    o.done()
