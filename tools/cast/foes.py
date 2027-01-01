"""The family and their creatures."""
from wear import *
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
    sh=np.array([.30,.29,.22]);hole=lambda P:noise(P,.62,21)<.70;torn=lambda P:(P[:,1]>9.2)&(P[:,1]<15.0)&~((np.abs(P[:,0])>2.35)&(P[:,1]<11.2+1.0*noise(P*[1,0,1],2,5)))&hole(P);f.skin(lambda P:(P[:,1]>5)&(P[:,1]<14.7)&(np.abs(P[:,0])<2.1),lambda P:sk(P)*(.65+.45*(np.sin(P[:,1]*7.5)>.2))[:,None],(.6,0,0),0,.015);f.cloth(torn,lambda P:(sh*(.55+.8*fbm(P,1,3,12))[:,None])*(1-.7*mud(P))+np.array([.05,.035,.022])*.7*mud(P),.26,2,1,wrinkle=.16)
    f.cloth(lambda P:(P[:,1]<9.9)&(P[:,1]>3.6+1.8*noise(P*[1,0,1],1.6,6)),lambda P:np.array([.052,.048,.050])*(.6+.9*fbm(P,1,3,14))[:,None],.26,2,1,wrinkle=.14);f.skirt(9.7,7.9,lambda P,v:sh*(.35+.6*fbm(P,1,3,12))[:,None],flare=.5,open_=.35,folds=6,deep=.16,torn=1.3)
    n=70;t=R.uniform(.9,2*np.pi-.9,n);h=f.at('head');f.strips(np.stack([np.sin(t)*.72,h[1]+R.uniform(.75,1.45,n),h[2]+.1+np.cos(t)*.85],1),np.stack([np.sin(t)*.5,-.3+0*t,np.cos(t)*.5-.15],1),1.5,.05,(.17,.17,.14),'head',droop=.7);f.tube([[.25,14.7,1.15],[.2,13.7,1.5],[.05,12.6,1.45]],[.14,.20,.05],(.10,.02,.02),6,(.8,0,0),'chest');return f,8600

def collar(f,c,inner,h=2.0,r=1.25,arc=.62,seed=1):
    """a stiff collar that stands up behind the head"""
    n=f.at('neck');a=np.linspace(arc,2*np.pi-arc,30);t=np.linspace(0,1,5);bk=.5-.5*np.cos(a);G=np.stack([np.stack([np.sin(a)*r*(1+.42*v),n[1]-.15+v*h*(.55+.45*bk),n[2]-.10+np.cos(a)*r*(.95+.22*v)-.10*v],1) for v in t]);i=np.arange(150).reshape(5,30);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)[:,::-1];f.add(G.reshape(-1,3),q,c,(.7,0,0),bone='chest',two=inner)
def nails(f,c,L=.34,r=.075,sd='LR',mat=(.3,0,0)):
    for s in sd:
        for q in range(1,6):p,d=f.tip(q,s);f.lathe(p-d*.10,nz(d+[0,-.1,.12]),[[r,0],[r*.8,L*.45],[0,L]],c,6,mat,'hand'+s)
def cutlass(f,side='R',L=5.2):
    g=f.at('prop'+side);b='prop'+side;t=np.linspace(0,1,12);y=g[1]-.35-L*t;z=g[2]+.10+1.1*t*t;w=.42*(1+.35*np.sin(t*2.6))*np.where(t>.8,1-((t-.8)/.2)**2*.95,1);G=np.stack([np.stack([g[0]+o*.05+0*t,y,z+d*w],1) for o,d in((1,0),(0,1),(-1,0),(0,-1))],1);i=np.arange(48).reshape(12,4);j=np.roll(i,-1,1);q=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)[:,::-1];f.add(G.reshape(-1,3),q,np.array([.50,.53,.56])*(.7+.5*fbm(G.reshape(-1,3),2,3,4))[:,None],(.28,.9,0),bone=b)
    f.tube([g+[0,.55,-.05],g-[0,.35,0]],.10,(.09,.05,.025),7,(.6,0,0),b);a=np.linspace(-1.6,1.6,9);f.tube(np.stack([g[0]+0*a,g[1]+.10+.55*np.sin(a),g[2]+.12+.48*np.cos(a)],1),.07,(.62,.44,.16),6,(.35,.9,0),b);f.box(g-[0,.36,-.05],[.10,.05,.42],(.62,.44,.16),(.35,.9,0),b)
def weed(f,roots,L=1.6,seed=3,W=None,bone=None,c=(.045,.085,.030),w=.10,out=.25):
    R=np.random.default_rng(seed);n=len(roots);f.strips(roots,np.stack([R.normal(0,out,n),-1+0*R.random(n),R.normal(.1,out,n)],1),L,w,np.array(c)*R.uniform(.5,1.7,(n,1)),bone,W,.0,seed,(.35,0,0))
SEA=np.array([.17,.235,.225])
def seaskin(f,k=1.):return lambda P:flesh(f,SEA*k,.35,.7)(P)*(1-.45*smooth(.5,.7,fbm(P,.9,3,61))[:,None])+np.array([.03,.055,.03])*.45*smooth(.5,.7,fbm(P,.9,3,61))[:,None]
def beard(f,c,n=80,L=1.8,w=.12,seed=4,fr=.42):
    R=np.random.default_rng(seed);x=R.uniform(-fr*1.25,fr*1.25,n);nose=f.P[:13380][np.argmax(np.where(np.abs(f.P[:13380,0])<.1,f.P[:13380,2],-9))];hair(f,c,np.stack([x,nose[1]-.92-.25*R.random(n)+.60*np.abs(x),nose[2]-.50-.75*x*x],1),np.stack([x*.6,-1+0*x,.30+0*x],1),L,w,.2,seed,'jaw')
def sailor():
    """a drowned sailor: oilskin coat, sou'wester, seaweed, a cutlass"""
    f=Fig(*person('male',.45,weight={'average':.7,'max':.3},extra={'head/head-fat-incr':.3}),out=.40);R=np.random.default_rng(4);oil=np.array([.26,.175,.040]);co=lambda P,*a:oil*(.45+.95*fbm(P,.8,3,2))[:,None]*(1-.55*smooth(.55,.7,fbm(P,.7,3,9))[:,None])
    f.skin(HEAD(f),seaskin(f));f.skin(HANDS(f),seaskin(f),(.4,0,0),0);eyes(f,(.35,.95,1.),1.,r=.165);boots(f,(.030,.030,.030),4.2,True)
    st=lambda P:np.where((np.sin(P[:,1]*7.2)>0)[:,None],np.array([.045,.060,.115]),np.array([.36,.37,.33]))*(.55+.7*fbm(P,1,3,3))[:,None];f.cloth(lambda P:TORSO(9.2)(P)&(P[:,2]>-.2)&(np.abs(P[:,0])<1.6),st,.22,2,1,wrinkle=.08);f.cloth(lambda P:(P[:,1]<9.9)&(P[:,1]>3.5),(.040,.044,.055),.24,2,1)
    f.cloth(lambda P:TORSO(9.2)(P)&~((P[:,2]>.35)&(np.abs(P[:,0])<.72)),co,lambda P:np.where(arms(P),.30,.40),3,1,(.38,0,0),wrinkle=.12);f.skirt(9.8,4.2,co,flare=1.15,open_=.34,folds=7,deep=.2,torn=.8,mat=(.38,0,0),nu=48,nv=9);h=f.at('head')
    f.hat([[1.08,-.05],[1.85,-.42],[1.92,-.36],[1.30,.02],[1.20,.42],[1.00,.88],[.62,1.16],[0,1.24]],lambda P,v,r:co(P)*1.1,n=30,brim=lambda a,r:smooth(1.2,1.9,r)*(-.55*np.maximum(-np.cos(a),0)+.15*np.maximum(np.cos(a),0)),tilt=(-.06,0,.06),mat=(.36,0,0));c0=f.crown()
    beard(f,(.050,.085,.035),70,1.5,.13);t=R.uniform(.7,2*np.pi-.7,46);weed(f,np.stack([np.sin(t)*1.6,14.35+R.uniform(-.1,.3,46),f.at('neck')[2]-.1+np.cos(t)*1.35],1),2.0,5,bone='chest',out=.35);t=R.uniform(0,6.28,24);weed(f,np.stack([np.sin(t)*1.6,c0[1]-.25+0*t,c0[2]+np.cos(t)*1.7],1),1.5,6,bone='hat')
    for s in'LR':w=f.at('hand'+s);weed(f,w+R.normal(0,.22,(12,3)),1.4,7,bone='hand'+s)
    cutlass(f);return f,8600
def captain():
    """Captain Grimsby: two-pointed hat, gold on his coat, a beard that moves"""
    f=Fig(*person('male',.7,weight={'average':.4,'max':.6},extra={'head/head-fat-incr':.4,'nose/nose-scale-depth-incr':.4}),out=.42);R=np.random.default_rng(9);nv=np.array([.030,.050,.085]);co=lambda P,*a:nv*(.5+1.*fbm(P,.8,3,2))[:,None];gold=(.62,.42,.13)
    f.skin(HEAD(f),seaskin(f,1.1));f.skin(HANDS(f),seaskin(f,1.1),(.4,0,0),0);eyes(f,(.35,1.,.85),1.,r=.17);boots(f,(.022,.022,.024),5.0,True);f.cloth(lambda P:TORSO(9.2)(P)&(P[:,2]>-.2)&(np.abs(P[:,0])<1.7),lambda P:np.array([.38,.36,.30])*(.5+.8*fbm(P,1,3,3))[:,None],.24,2,1,wrinkle=.06);f.cloth(lambda P:(P[:,1]<9.9)&(P[:,1]>4.3),(.16,.155,.14),.24,2,1)
    f.cloth(lambda P:TORSO(9.2)(P)&~((P[:,2]>.35)&(np.abs(P[:,0])<.62)),co,lambda P:np.where(arms(P),.30,.42),3,1,(.7,0,0),wrinkle=.08);f.skirt(9.8,3.2,co,flare=1.35,open_=.26,folds=8,deep=.2,torn=.8);f.cape(14.9,8.6,lambda P,v:nv*.6*(.6+.9*fbm(P,1,3,2))[:,None],r0=1.1,arc=(1.05,2*np.pi-1.05),torn=.25,arms=.3);belt(f,9.8,(.07,.035,.018),gold,.52,.22);collar(f,nv*1.2,np.array([.30,.05,.03]),1.1,1.2,.9)
    for s in(1,-1):
        c=np.array([s*1.95,14.25,f.at('neck')[2]-.05]);f.lathe(c,[s*.35,1,0],[[.92,-.05],[.95,.05],[.6,.20],[0,.26]],gold,16,(.35,.85,0),'arm'+('L' if s>0 else 'R'));t=np.linspace(0,2*np.pi,22,endpoint=False);f.strips(c+np.stack([np.cos(t)*.86,0*t-.02,np.sin(t)*.86],1),np.stack([np.cos(t)*.3,-1+0*t,np.sin(t)*.3],1),.62,.075,gold,'arm'+('L' if s>0 else 'R'),droop=0,mat=(.4,.8,0),n=2)
        for i in range(5):f.orb([s*.80,13.9-.85*i,np.interp(13.9-.85*i,[9.5,10.5,13,14],[1.95,1.95,2.05,1.72])],.12,gold,(.3,.9,0),'chest',8,6)
    c0=f.crown();a=np.linspace(0,2*np.pi,40,endpoint=False)
    c=c0+[0,.12,.0]
    def plate(P):q=P-c;zc=1.22*np.sqrt(np.maximum(1-(q[...,0]/2.85)**2,0))+.04;return smax(smax(np.abs(np.abs(q[...,2])-zc)-.11,(np.hypot(q[...,0]/2.85,(q[...,1]+.45)/2.35)-1)*1.7,.08),-(q[...,1]+.42)+.12*(q[...,0])**2*.25,.05)
    def hc(P):q=P-c;e=(np.hypot(q[:,0]/2.85,(q[:,1]+.45)/2.35)-1)*1.7;return np.where((e>-.30)[:,None],np.array(gold)*.9,nv*.7*(.6+.8*fbm(P,1.2,3,4))[:,None])
    f.sculpt(plate,c-[3.1,.9,1.7],c+[3.1,2.3,1.7],.11,hc,lambda P:np.where(((np.hypot((P-c)[:,0]/2.85,((P-c)[:,1]+.45)/2.35)-1)*1.7>-.30)[:,None],[.35,.8,0],[.8,0,0]),'hat');f.sculpt(lambda P:smax(egg(P,c,(1.12,1.15,1.28)),-(P[...,1]-c[1]+.4),.05),c-[1.4,.7,1.5],c+[1.4,1.4,1.5],.14,nv*.5,(.85,0,0),'hat');f.orb(c+[0,.95,1.36],.30,(.55,.60,.55),(.4,.6,0),'hat',10,7);x=R.uniform(-.55,.55,16);nose=f.P[:13380][np.argmax(np.where(np.abs(f.P[:13380,0])<.1,f.P[:13380,2],-9))]
    for i in range(13):
        x=(-.62+1.24*i/12);b=np.array([x,nose[1]-.88+.55*abs(x),nose[2]-.42-.8*x*x]);t=np.linspace(0,1,8);L=2.6-1.0*abs(x)+.4*np.sin(i*7);f.tube(np.stack([b[0]+x*.9*t+.16*np.sin(t*6+i),b[1]-L*t,b[2]+.42*np.sin(t*2.6)+.10*np.cos(t*7+i*2)],1),.155*(1-.85*t),SEA*np.array([.9,.7,.8])*(.7+.1*(i%4)),7,(.28,0,0),'jaw')
    beard(f,(.07,.10,.06),46,1.7,.10,8);t=R.uniform(.7,2*np.pi-.7,44);weed(f,np.stack([np.sin(t)*1.7,14.5+0*t,f.at('neck')[2]-.1+np.cos(t)*1.4],1),2.6,5,bone='chest',out=.35);cutlass(f,'R',6.2);return f,13000
def suit(f,cl,waist=(.10,.012,.016),shirt=(.55,.53,.50)):
    """evening dress: trousers, waistcoat, shirt and a coat with tails"""
    f.cloth(lambda P:P[:,1]<9.9,cl,.17,2,1,wrinkle=.06);f.cloth(lambda P:TORSO(9.6)(P)&(P[:,2]>.0)&(np.abs(P[:,0])<1.15),lambda P:np.where((P[:,1:2]<12.9+1.6*np.abs(P[:,:1])),np.asarray(waist),np.asarray(shirt)),.13,2,1,(.55,0,0),wrinkle=.02);f.cloth(lambda P:TORSO(9.6)(P)&~((P[:,2]>.45)&(np.abs(P[:,0])<.58)),cl,lambda P:np.where(arms(P),.15,.25),3,1,wrinkle=.05)
    f.skirt(10.1,3.4,cl,flare=.9,arc=(1.25,2*np.pi-1.25),folds=5,deep=.16,back=1.2,nu=36,nv=8,torn=.05);n=f.at('neck');f.tube([[-.55,14.62,.85],[0,14.40,1.40],[.55,14.62,.85]],.20,shirt,8,(.8,0,0),'chest')
def peak(f,c,mat=.35):
    """black hair combed back, with a point on the forehead"""
    h=f.at('head');k=lambda P:(P[:,1]>h[1]+1.02+.20*np.abs(P[:,0])-1.45*smooth(.55,-.7,P[:,2]-h[2]))&(np.abs(P[:,0])<1.2)&(P[:,1]>h[1]-.55)&~((np.abs(P[:,0])>.80)&(P[:,1]<h[1]+.80)&(P[:,2]>h[2]-.35));f.skin(k,lambda P:np.asarray(c)*(.6+.9*(np.sin(P[:,0]*18)>0)*.5+.3*fbm(P,2,3,3))[:,None],(mat,0,0),1,.09,2)
GAUNT={'head/head-fat-decr':.6,'cheek/l-cheek-volume-decr':.7,'cheek/r-cheek-volume-decr':.7,'nose/nose-scale-vert-incr':.3,'chin/chin-prominent-incr':.5,'head/head-scale-vert-incr':.3}
def vamp():
    """one of the family: evening dress, a cape with a red lining, long nails"""
    f=Fig(*person('male',.35,weight='min',extra=GAUNT),out=.40);bl=np.array([.020,.019,.024]);cl=lambda P,*a:bl*(.7+.9*fbm(P,.9,3,2))[:,None];red=np.array([.30,.012,.016]);f.skin(HEAD(f),flesh(f,(.50,.46,.45),.25,.75));f.skin(HANDS(f),flesh(f,(.50,.46,.45),0,0),(.5,0,0),0);eyes(f,(1,.16,.06),1.,r=.165);boots(f,(.018,.015,.016),2.0,False);suit(f,cl);peak(f,(.030,.028,.034));nails(f,(.10,.09,.09))
    wine=np.array([.060,.010,.016]);f.cape(14.95,11.6,lambda P,v:wine*(.6+.9*fbm(P,.9,3,2))[:,None]*(1.25-.6*v[:,None]),r0=1.10,arc=(.95,2*np.pi-.95),folds=8,deep=.22,torn=.10,arms=.35,lift=.42,nu=48,nv=14,lining=red);collar(f,bl,red,1.9);f.orb([0,14.05,1.62],.17,(.55,.02,.03),(.15,.2,.25),'chest',10,7);return f,8800
def vesper():
    """Count Vesper: the head of the family"""
    f=Fig(*person('male',.62,weight='min',muscle='average',extra={**GAUNT,'nose/nose-hump-incr':.5,'head/head-scale-vert-incr':.5}),out=.44);bl=np.array([.017,.016,.022]);cl=lambda P,*a:bl*(.7+.9*fbm(P,.9,3,2))[:,None];red=np.array([.36,.010,.018]);gold=(.70,.48,.16);f.skin(HEAD(f),flesh(f,(.54,.49,.47),.30,.8));f.skin(HANDS(f),flesh(f,(.54,.49,.47),0,0),(.5,0,0),0);eyes(f,(1,.12,.05),1.,r=.17);boots(f,(.018,.015,.016),5.2,True);suit(f,cl,(.16,.010,.016));peak(f,(.055,.053,.060));nails(f,(.10,.09,.09),.42)
    h=f.at('head')
    for s in(1,-1):t=np.linspace(0,1,14);f.strips(np.stack([s*(.72+.10*t),h[1]+1.35-.9*t,h[2]+.35-.9*t],1),np.stack([0*t+s*.15,-.1+0*t,-1+0*t],1),.9,.10,(.40,.39,.38),'head',droop=.15,mat=(.4,0,0))
    wine=np.array([.075,.008,.016]);f.cape(15.0,13.2,lambda P,v:wine*(.6+.9*fbm(P,.9,3,2))[:,None]*(1.25-.6*v[:,None]),r0=1.15,arc=(.80,2*np.pi-.80),folds=9,deep=.26,torn=.06,arms=.35,lift=.46,nu=64,nv=16,lining=red);collar(f,bl,red,2.7,1.32,.55);t=np.linspace(0,1,14);x=-1.15+2.0*t;y=14.4-4.3*t;K=np.interp(y,[9.5,10.5,13,14,14.9],[1.62,1.52,1.78,1.55,.95])-.35*np.abs(x)**2*.35;G=np.stack([np.stack([x+w*.22,y+w*.24,K+.12],1) for w in(-1,0,1)],1);i=np.arange(42).reshape(14,3);f.add(G.reshape(-1,3),np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4),red*1.3,(.5,0,0),bone='chest',two=True)
    s8=[[np.sin(a)*(.42 if i%2 else .19),np.cos(a)*(.42 if i%2 else .19)] for i,a in enumerate(np.linspace(0,2*np.pi,16,endpoint=False))];c=np.array([.72,12.9,1.78]);P=np.array([[*c]]+[[c[0]+a,c[1]+b,c[2]-.05] for a,b in s8]);f.add(P,np.array([[0,1+(i+1)%16,1+i] for i in range(16)]),gold,(.25,.95,.05),bone='chest',sm=False,two=True);f.orb(c+[0,0,.04],.13,(.6,.02,.03),(.15,.2,.35),'chest',10,7)
    for i in range(4):f.orb([.0,12.7-.62*i,1.72-.05*i],.075,gold,(.25,.95,0),'chest',8,6)
    f.tube(np.stack([-.95+1.9*t,12.9-.55*np.sin(t*np.pi)-.2,np.interp(np.abs(-.95+1.9*t),[0,1],[1.78,1.62])],1),.045,gold,5,(.3,.95,0),'chest');return f,14500
def veil(f,c,L=8.5,r=1.35,arc=.95,torn=.2,front=False,bone='cape',seed=2,nu=40):
    c0=f.crown();a=np.linspace(arc,2*np.pi-arc,nu+1);t=np.linspace(0,1,11);R=np.random.default_rng(seed);low=L*(1+torn*(fbm(np.stack([np.sin(a)*4,np.cos(a)*4,a*0],1),1.5,3,seed)-.5)*2);G=np.stack([np.stack([np.sin(a)*(r*np.sin(min(v*9,1)*1.5708)+1.35*v**.8+.14*v**.5*np.sin(a*11)),c0[1]+1.02-.62*(1-np.cos(min(v*9,1)*1.5708))-low*v,c0[2]-.05+np.cos(a)*(r*1.1*np.sin(min(v*9,1)*1.5708)+1.55*v**.8+.14*v**.5*np.sin(a*11))-.4*v],1) for v in t]);i=np.arange(11*(nu+1)).reshape(11,nu+1);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)[:,::-1];P=G.reshape(-1,3);v=np.repeat(t,nu+1);W=np.zeros((len(P),len(NAMES)));k=smooth(.10,.75,v);W[:,ID['hat']]=1-k;W[:,ID[bone]]=k;f.add(P,q,np.asarray(c)*(.65+.6*fbm(P,1.2,3,5))[:,None]*(1-.35*v[:,None]),(.95,0,0),W,two=True)
def bride():
    """a widow in her wedding dress: torn lace, a veil, dead roses"""
    f=Fig(*person('female',.12,weight='min',extra={'cheek/l-cheek-volume-decr':.6,'cheek/r-cheek-volume-decr':.6}),out=.36);R=np.random.default_rng(3);wh=np.array([.40,.41,.40]);cl=lambda P,*a:wh*(.40+.85*fbm(P,.9,3,2))[:,None]*(1-.45*smooth(9,1,P[:,1])*smooth(.35,.7,fbm(P,.8,3,14)))[:,None];sk=(.37,.42,.43);f.skin(HEAD(f),flesh(f,sk,.2,.9));f.skin(lambda P:(np.abs(P[:,0])>1.35)&(P[:,1]<15)&(P[:,1]>5),flesh(f,sk,0,0),(.55,0,0),0,-.02);eyes(f,(.55,.85,1.),1.,r=.165)
    f.cloth(lambda P:TORSO(9.6)(P)&~((P[:,1]>14.1)&(P[:,2]>.2)&(np.abs(P[:,0])<1.))&~((np.abs(P[:,0])>1.9)&(P[:,1]<11.0+1.2*noise(P*[1,0,1],2,3))),cl,lambda P:np.where(arms(P),.10,.12),3,1,wrinkle=.05);f.skirt(10.6,.25,cl,flare=2.7,folds=12,deep=.26,off=.18,torn=.35,nu=60,nv=11,back=.0);f.skirt(10.7,5.4,lambda P,v:wh*.8*(.5+.8*fbm(P,1.4,3,8))[:,None],flare=1.55,folds=9,deep=.2,off=.30,torn=1.6,nu=44,nv=6)
    h=f.at('head');dk=(.045,.036,.032);scalp(f,dk,.50,.40,.11);t=np.concatenate([R.uniform(.55,1.5,46),R.uniform(4.78,5.73,46)]);hair(f,dk,np.stack([np.sin(t)*.82,h[1]+.85+R.uniform(-.2,.3,92),h[2]+.05+np.cos(t)*.90],1),np.stack([np.sin(t)*.35,-1+0*t,np.cos(t)*.25],1),3.3,.10,.2);veil(f,wh*.9,9.0);c0=f.crown();t=np.linspace(-1.5,1.5,9)
    for i,a in enumerate(t):p=c0+[np.sin(a)*1.12,.42,np.cos(a)*1.22];f.orb(p,.24+.05*(i%2),(.12+.05*(i%3),.012,.022),(.8,0,0),'hat',8,6)
    t=R.uniform(-1.6,1.6,20);f.strips(c0+np.stack([np.sin(t)*1.1,.35+0*t,np.cos(t)*1.2],1),np.stack([np.sin(t),R.uniform(-.8,.6,20),np.cos(t)],1),.5,.12,(.05,.06,.03),'hat',droop=.3,n=2);nails(f,(.16,.15,.15),.26);return f,8800
def mourne():
    """Lady Mourne: black silk, a high collar, a crown of thorns of jet"""
    f=Fig(*person('female',.4,weight='min',extra={'cheek/l-cheek-volume-decr':.7,'cheek/r-cheek-volume-decr':.7,'head/head-scale-vert-incr':.3,'nose/nose-scale-vert-incr':.3}),out=.42);R=np.random.default_rng(3);bk=np.array([.024,.018,.032]);cl=lambda P,*a:bk*(.55+1.1*fbm(P,.9,3,2))[:,None];pu=np.array([.16,.030,.24]);sk=(.47,.45,.49);f.skin(HEAD(f),flesh(f,sk,.3,.85));eyes(f,(.80,.35,1.),1.,r=.17);gloves(f,(.02,.016,.025),.05)
    f.cloth(lambda P:TORSO(9.8)(P)|(arms(P)&(P[:,1]>f.at('handL')[1]-.02)&(P[:,1]<10.4)),cl,lambda P:np.where(arms(P),.12+.45*smooth(12.8,14.3,P[:,1]),.12),3,1,(.42,0,0),wrinkle=.05);f.cloth(lambda P:(P[:,2]>.1)&(np.abs(P[:,0])<.55)&(P[:,1]>10.3)&(P[:,1]<14.2),lambda P:pu*(.6+.8*fbm(P,1.5,3,3))[:,None],.17,2,1,(.45,0,0),.0);f.skirt(10.6,.15,cl,flare=3.4,folds=13,deep=.30,off=.20,mat=(.40,0,0),nu=72,nv=12);f.skirt(10.75,3.6,lambda P,v:pu*.55*(.5+.9*fbm(P,1.2,3,8))[:,None],flare=2.7,folds=11,deep=.26,off=.34,arc=(.6,2*np.pi-.6),torn=.35,mat=(.42,0,0),nu=60,nv=8);collar(f,bk*1.3,pu,2.4,1.12,.75);h=f.at('head')
    scalp(f,(.03,.026,.034),.52,.42,.14);f.orb(h+[0,1.35,-1.15],.85,(.03,.026,.034),(.4,0,0),'head',14,9);veil(f,bk*1.4,10.5,1.5,1.25,.15);c0=f.crown();t=np.linspace(-1.75,1.75,9)
    for i,a in enumerate(t):p=c0+[np.sin(a)*1.10,.35,np.cos(a)*1.22];f.lathe(p,nz([np.sin(a)*.35,1,np.cos(a)*.35]),[[.15,-.1],[.13,.2],[.05,.75+.55*(i%2==0)],[0,1.0+.6*(i%2==0)]],(.05,.03,.07),7,(.2,.4,0),'hat');f.orb(p+[0,.08,.05],.12,(.75,.3,1.),(.15,0,.55),'hat',8,6)
    f.tube(np.stack([np.sin(t)*1.10,c0[1]+.30+0*t,c0[2]+np.cos(t)*1.22],1),.11,(.05,.03,.07),7,(.25,.5,0),'hat');f.orb([0,13.7,1.45],.20,(.7,.25,1.),(.12,.1,.6),'chest',10,7);return f,14000

def wolfhead(f,h,sc=1.,fur=(.105,.092,.080),glow=(1,.62,.12),b='head',bj='jaw',hat=False):
    """a wolf's head on the neck of a man"""
    A=lambda *v:h+np.asarray(v,float)*sc;fu=np.asarray(fur);R=np.random.default_rng(5);sn=lambda P:np.exp(-((P[:,2]-A(0,0,2.55)[2])/.35/sc)**2)
    top=lambda P:smin(smin(smin(egg(P,A(0,1.02,.05),np.array([.98,.92,1.12])*sc),bone(P,A(0,.88,.85),A(0,.62,2.35),.52*sc,.33*sc),.35*sc),bone(P,A(-.42,1.42,.82),A(.42,1.42,.82),.20*sc),.22*sc),bone(P,A(0,.4,-.35),A(0,-.9,-.5),.78*sc,1.0*sc),.6*sc)
    def col(P):
        q=(P-h)/sc;C=fu*(.55+.9*fbm(P,1.4,3,3))[:,None]*(.75+.35*np.sin(q[:,2]*13+3*q[:,0])*.5+.2)[:,None];m=smooth(.72,.45,q[:,1])*smooth(.7,1.4,q[:,2]);C=C*(1-m[:,None]*.5)+np.array([.20,.17,.14])*m[:,None]*.5
        for s in(1,-1):e=np.exp(-((np.abs(q[:,0]-s*.44))/.24)**2-((q[:,1]-1.12)/.18)**2)*smooth(.55,.9,q[:,2]);C*=(1-.85*e)[:,None]
        return np.where((q[:,2]>2.45)[:,None],.012,C)
    f.sculpt(top,A(-1.7,-2.1,-1.8),A(1.7,2.6,3.1),.10*sc,col,(.75,0,0),b);jw=lambda P:smin(bone(P,A(0,.12,.75),A(0,.18,2.12),.36*sc,.22*sc),bone(P,A(0,.12,.2),A(0,.12,.9),.42*sc,.36*sc),.2*sc);f.sculpt(jw,A(-.8,-.6,-.5),A(.8,.8,2.6),.09*sc,lambda P:fu*.8*(.6+.8*fbm(P,1.5,3,8))[:,None],(.75,0,0),bj);f.box(A(0,.40,1.35),np.array([.20,.03,.72])*sc,(.22,.035,.035),(.35,0,0),bj)
    for s in(1,-1):
        d=nz([s*.32,1,-.15]);f.lathe(A(s*.60,1.55,-.12),d,np.array([[.44,-.15],[.40,.25],[.22,.85],[0,1.30]])*sc,fu*.8,8,(.85,0,0),b);f.lathe(A(s*.60,1.55,.06),d,np.array([[.28,-.1],[.25,.25],[.13,.75],[0,1.05]])*sc,(.17,.085,.075),6,(.8,0,0),b);f.orb(A(s*.42,1.12,.98),.155*sc,glow,(.2,0,1.),b,10,8)
        for i in range(4):f.lathe(A(s*(.30-.02*i),.42,2.42-.36*i),nz([s*.05,-1,.05]),np.array([[.075,-.05],[.055,.12],[0,(.42 if i==1 else .26)]])*sc,(.62,.58,.46),6,(.3,0,0),b);f.lathe(A(s*(.22-.01*i),.30,2.05-.34*i),[0,1,0],np.array([[.065,-.05],[.045,.10],[0,(.36 if i==0 else .22)]])*sc,(.62,.58,.46),6,(.3,0,0),bj)
    f.orb(A(0,.78,2.62),.17*sc,(.012,.010,.012),(.18,0,0),b,10,7);n=130;t=R.uniform(.55,2*np.pi-.55,n);y=R.uniform(-1.4,1.1,n);f.strips(A(0,0,0)+np.stack([np.sin(t)*(.92-.05*y),y,-.12+np.cos(t)*1.0],1)*sc,np.stack([np.sin(t)*.7,-.35+0*t,np.cos(t)*.45-.45],1),1.0*sc,.13*sc,fu*R.uniform(.5,1.6,(n,1)),b,droop=.35)
def fur(f,sel,n,L,w,c,seed=3,flow=(0,-1,0),out=.45,droop=.2):
    """tufts that grow from the skin where sel(P) is true"""
    R=np.random.default_rng(seed);i=np.where(sel(f.P[:13380]))[0];i=i[R.integers(0,len(i),n)];P=f.P[i];N=f.N[i];f.strips(P,N*out+np.asarray(flow,float)+R.normal(0,.12,(n,3)),L,w,np.asarray(c)*R.uniform(.5,1.6,(n,1)),None,f.W[i],droop,seed)
WERE=dict(muscle='max',weight='average',extra={'torso/torso-vshape-incr':.8,'torso/torso-muscle-pectoral-incr':.5,**{f'armslegs/{s}-hand-scale-incr':.9 for s in'lr'},**{f'armslegs/{s}-lowerarm-scale-vert-incr':.8 for s in'lr'},**{f'armslegs/{s}-upperarm-shoulder-muscle-incr':.7 for s in'lr'}})
def pelt(c):
    c=np.asarray(c);return lambda P:c*(.5+1.*fbm(P*[2.2,.7,2.2],1.2,3,3))[:,None]*(1+.55*smooth(.4,1.2,P[:,2])*smooth(15.5,13,P[:,1])*smooth(1.6,.6,np.abs(P[:,0])))[:,None]
def were():
    """a werewolf in what is left of his trousers"""
    f=Fig(*person('male',.3,**WERE),out=.46,fwd=.20,bend=.18);fu=(.100,.086,.074);f.skin(lambda P:(P[:,1]<15.4),pelt(fu),(.8,0,0),0);f.cloth(lambda P:(P[:,1]<10.1)&(P[:,1]>3.6+2.2*noise(P*[1,0,1],1.6,6)),lambda P:np.array([.070,.045,.030])*(.55+.9*fbm(P,1,3,14))[:,None],.24,2,1,wrinkle=.14);belt(f,9.8,(.05,.03,.02),None,.32,.18);wolfhead(f,f.at('head')+[0,-.1,.10],1.12,fu)
    fur(f,lambda P:(P[:,1]>12.4)&(P[:,1]<15.5)&((P[:,2]<.2)|(np.abs(P[:,0])>1.5)),190,1.15,.14,fu,3,(0,-.8,-.2));fur(f,lambda P:(np.abs(P[:,0])>2.0)&(P[:,1]<11.5)&(P[:,1]>7.6),110,.75,.10,fu,4,(0,-1,-.2));fur(f,lambda P:(P[:,1]<4.4)&(P[:,1]>1.2),80,.70,.10,fu,5,(0,-1,-.3));fur(f,lambda P:(P[:,2]>.7)&(np.abs(P[:,0])<1.0)&(P[:,1]>11.2)&(P[:,1]<14.4),60,.6,.09,np.array(fu)*1.6,6,(0,-1,.2));nails(f,(.05,.045,.04),.62,.12)
    for s in'LR':
        c=f.at('foot'+s)
        for i in range(4):f.lathe([c[0]+(-.36+.24*i),.18,c[2]+1.62-.10*abs(i-1.5)],nz([0,-.25,1]),[[.10,0],[.07,.22],[0,.42]],(.05,.045,.04),6,(.3,0,0),'foot'+s)
    return f,9000
def fang():
    """Uncle Fang: he dressed for dinner"""
    f=Fig(*person('male',.45,**WERE),out=.48,fwd=.20,bend=.18);fu=(.082,.070,.064);gr=np.array([.055,.050,.062]);f.skin(lambda P:P[:,1]<15.4,pelt(fu),(.8,0,0),0);f.cloth(lambda P:(P[:,1]<10.1)&(P[:,1]>2.6+1.4*noise(P*[1,0,1],1.6,6)),lambda P:gr*(.6+.8*fbm(P,1,3,14))[:,None]*np.where(np.sin(np.arctan2(P[:,0]-np.sign(P[:,0])*1.2,P[:,2])*9)>.55,.5,1)[:,None],.22,2,1,wrinkle=.10);f.cloth(lambda P:TORSO(9.6,14.7)(P)&(P[:,2]>.0)&(np.abs(P[:,0])<1.5),lambda P:np.array([.20,.030,.028])*(.6+.8*fbm(P,1.2,3,4))[:,None],.17,2,1,(.6,0,0),wrinkle=.03)
    cl=lambda P,*a:gr*.62*(.6+.9*fbm(P,.9,3,2))[:,None];f.cloth(lambda P:TORSO(9.6,15.2)(P)&~((P[:,2]>.5)&(np.abs(P[:,0])<.95))&~((np.abs(P[:,0])>2.3)&(P[:,1]<10.9+1.2*noise(P*[1,0,1],2,5))),cl,lambda P:np.where(arms(P),.22,.32),3,1,wrinkle=.10);f.skirt(10.0,3.0,cl,flare=1.0,arc=(1.15,2*np.pi-1.15),folds=5,deep=.18,back=1.2,torn=.9,nu=40,nv=8);belt(f,9.9,(.04,.025,.018),None,.40,.18);h=f.at('head')+[0,-.1,.10];wolfhead(f,h,1.16,fu)
    for i in range(4):f.orb([0,13.4-.85*i,np.interp(13.4-.85*i,[9.5,10.5,13,14],[1.95,1.80,2.15,1.95])],.12,(.65,.46,.16),(.3,.9,0),'chest',8,6)
    fur(f,lambda P:(P[:,1]>13.6)&(P[:,1]<15.6)&(np.abs(P[:,0])<1.9),130,1.25,.14,fu,3,(0,-.6,.1),.7);fur(f,lambda P:(np.abs(P[:,0])>2.0)&(P[:,1]<10.8)&(P[:,1]>7.6),110,.8,.10,fu,4,(0,-1,-.2));nails(f,(.05,.045,.04),.70,.13);f.box([0,14.55,1.75],[.24,.24,.12],(.38,.03,.03),(.5,0,0),'chest')
    for s in(1,-1):f.lathe([s*.22,14.55,1.75],[s,0,0],[[.12,0],[.42,.55],[.36,.62],[0,.58]],(.38,.03,.03),8,(.5,0,0),'chest')
    ht=np.array([.022,.020,.026]);f.hat([[.95,-.02],[1.55,.0],[1.62,.08],[1.52,.14],[.98,.12],[.94,.3],[.98,1.7],[1.05,2.2],[1.0,2.28],[0,2.26]],lambda P,v,r:np.where(((v>.42)&(v<.60)&(r<1.05))[:,None],np.array([.22,.02,.02]),ht*(.8+.7*fbm(P,1,3,4))[:,None]),at=h+[.05,2.0,-.10],n=28,brim=lambda a,r:smooth(1.0,1.6,r)*.26*np.abs(np.sin(a))**2,tilt=(-.10,0,-.16),mat=(.35,0,0));return f,14500
def mummy():
    """The Unwrapped: linen, dust, and something golden underneath"""
    f=Fig(*person('male',.85,weight='min',muscle='average',extra={'head/head-fat-decr':.9,'armslegs/l-hand-scale-incr':.5,'armslegs/r-hand-scale-incr':.5}),out=.44);R=np.random.default_rng(6);li=np.array([.40,.33,.22])
    def band(P):
        ax=np.abs(P[:,0])>1.65;u=np.where(ax,P[:,1]*1.55+P[:,2]*.5,P[:,1]*1.45+P[:,0]*.55+.8*np.sin(np.arctan2(P[:,0],P[:,2]+.1)*1.)*1.);return u
    def col(P):
        u=band(P);k=np.floor(u);t=u-k;C=li*(.62+.5*h1(k.astype(int)+60,k.astype(int)*0+3,k.astype(int)*0,2))[:,None]*(.55+.8*fbm(P,1.4,3,5))[:,None];return C*(1-.75*np.exp(-(t/.10)**2)-.45*np.exp(-((1-t)/.08)**2))[:,None]
    f.skin(lambda P:(P[:,1]<20)&~((P[:,1]>12.0)&(P[:,1]<13.4)&(P[:,2]>.6)&(P[:,0]>.15)&(P[:,0]<1.0)),col,(.95,0,0),1,lambda P:.10+.07*np.sin(((band(P)%1)*np.pi)));f.skin(lambda P:(P[:,1]>11.6)&(P[:,1]<13.8)&(P[:,2]>.2)&(np.abs(P[:,0])<1.4),lambda P:np.array([.65,.40,.10])*(.4+.6*(np.sin(P[:,1]*9)>0))[:,None],(.4,.3,.35),0,-.05);eyes(f,(1,.60,.14),1.,r=.18)
    i=np.where((f.P[:13380,1]>3)&(f.P[:13380,1]<16.5))[0];i=i[R.integers(0,len(i),70)];f.strips(f.P[i]+f.N[i]*.12,f.N[i]*.5+[0,-.9,-.15],2.0,.21,li*R.uniform(.5,1.1,(70,1)),None,f.W[i],.35,7,(.95,0,0),n=4)
    for s in'LR':
        w=f.at('hand'+s);t=np.linspace(0,1,10);p=np.stack([w[0]+.2*np.sin(t*5),w[1]-.3-4.2*t,w[2]+.25*np.sin(t*4+1)],1);G=np.stack([p-[.0,0,.20],p+[0,0,.20]],1);i=np.arange(20).reshape(10,2);W=np.zeros((20,len(NAMES)));k=np.repeat(smooth(0,.5,t),2);W[:,ID['hand'+s]]=1-k;W[:,ID['prop'+s]]=k;f.add(G.reshape(-1,3),np.stack([i[:-1,0],i[1:,0],i[1:,1],i[:-1,1]],-1),li*.8,(.95,0,0),W,two=True)
    n=f.at('neck');gold=np.array([.62,.42,.12])
    for k in range(5):a=np.linspace(-1.9,1.9,26);r=1.15+.30*k;p=np.stack([np.sin(a)*r*1.06,n[1]-.10-.30*k-.12*np.cos(a)*k*.4,n[2]+.05+np.cos(a)*(r*.95)],1);d,j=f.tree.query(p);p=np.where((d<.35)[:,None]|True,p,p);pp=f.P[j]+f.N[j]*.32;p=p*.35+pp*.65;f.tube(p,.13,gold if k%2==0 else [.05,.13,.20],6,(.3,.9 if k%2==0 else .2,0),W=f.near(p))
    h=f.at('head');f.hat([[1.05,-.35],[1.12,-.30],[1.12,.0],[1.05,.05]],lambda P,v,r:np.tile(gold,(len(P),1)),n=30,mat=(.3,.9,0));c=f.crown();t=np.linspace(0,1,9);f.tube(np.stack([0*t,c[1]-.1+1.15*t-.2*np.sin(t*3),c[2]+1.22+.35*np.sin(t*4.5)],1),.12*(1.15-.4*t),gold,7,(.3,.9,0),'hat');f.orb([0,c[1]+1.02,c[2]+1.10],.15,(1,.5,.1),(.2,0,.8),'hat',8,6);return f,12500
def ghost():
    """nobody inside: a nightgown, a face and two hands"""
    f=Fig(*person('female',.3,weight='min',muscle='min',extra={'cheek/l-cheek-volume-decr':.8,'cheek/r-cheek-volume-decr':.8,'head/head-fat-decr':.6}),out=.45);R=np.random.default_rng(3);wh=np.array([.55,.66,.80]);cl=lambda P,*a:wh*(.6+.6*fbm(P,.9,3,2))[:,None];f.skin(HEAD(f),flesh(f,(.62,.74,.88),.0,.95),(.6,0,.1));f.skin(HANDS(f,1.),(.62,.74,.88),(.6,0,.1),0);eyes(f,(.02,.03,.05),0.,(.0,.0,.0),r=.20);f.cloth(TORSO(9.8),cl,lambda P:np.where(arms(P),.22+.5*smooth(12.5,8.5,P[:,1]),.24),4,1,wrinkle=.08);f.skirt(10.4,-1.6,cl,flare=1.5,folds=8,deep=.3,off=.25,torn=2.2,nu=48,nv=14);h=f.at('head');t=R.uniform(.7,2*np.pi-.7,90);hair(f,(.50,.62,.78),np.stack([np.sin(t)*.82,h[1]+.6+R.uniform(-.3,.9,90),h[2]+np.cos(t)*.9],1),np.stack([np.sin(t)*.8,.15+0*t,np.cos(t)*.6-.5],1),3.0,.12,.55);return f,5200

# ------------------------------------------------------------------ creatures with bones of their own
def wolf():
    B=[('body',None,(0,7.0,-3.9),(0,7.2,-.6),1.2),('chest','body',(0,7.3,-.4),(0,7.3,2.9),1.45),('neck','chest',(0,8.0,3.5),(0,9.6,5.5),.9),('head','neck',(0,9.8,5.7),(0,9.6,8.4),.8),('jaw','head',(0,9.35,6.1),(0,9.0,8.0),.3),('tail','body',(0,7.5,-5.0),(0,6.4,-7.2),.5),('tail2','tail',(0,6.4,-7.2),(0,5.2,-9.6),.45)]
    for s,x in(('L',1),('R',-1)):
        B+=[('fa'+s,'chest',(x*1.05,7.0,3.0),(x*1.15,4.7,2.35),.6),('fb'+s,'fa'+s,(x*1.15,4.7,2.35),(x*1.1,1.6,2.9),.35),('fc'+s,'fb'+s,(x*1.1,1.5,2.9),(x*1.1,.3,3.6),.3),('ha'+s,'body',(x*.95,7.0,-4.1),(x*1.25,4.7,-3.1),.75),('hb'+s,'ha'+s,(x*1.25,4.6,-3.1),(x*1.15,2.5,-5.0),.38),('hc'+s,'hb'+s,(x*1.15,2.4,-5.0),(x*1.1,.3,-4.3),.28)]
    f=Beast(B,.30);R=np.random.default_rng(4);g=np.array([.125,.122,.125])
    def body(P):
        x=np.abs(P[...,0]);Q=np.stack([x,P[...,1],P[...,2]],-1);d=smin(egg(P,(0,7.15,1.7),(1.35,1.85,2.6)),egg(P,(0,7.05,-2.6),(1.05,1.35,2.6)),1.2);d=smin(d,bone(P,(0,7.9,3.1),(0,9.6,5.7),1.35,.85),.9);d=smin(d,egg(P,(0,9.85,6.2),(.85,.80,1.05)),.35);d=smin(d,bone(P,(0,9.65,6.9),(0,9.40,8.5),.46,.28),.30);d=smin(d,bone(P,(0,7.5,-4.6),(0,6.4,-7.2),.45,.62),.35);d=smin(d,bone(P,(0,6.4,-7.2),(0,5.1,-9.8),.62,.10),.3)
        L=smin(bone(Q,(.95,7.1,2.9),(1.15,4.7,2.35),.85,.46),bone(Q,(1.15,4.7,2.35),(1.1,1.5,2.9),.42,.24),.25);L=smin(L,bone(Q,(1.1,1.5,2.9),(1.1,.36,3.35),.25,.34),.2);L=smin(L,bone(Q,(1.1,.30,3.2),(1.1,.26,3.8),.30,.22),.12);H=smin(bone(Q,(.85,6.9,-4.0),(1.25,4.7,-3.1),1.05,.52),bone(Q,(1.25,4.6,-3.1),(1.15,2.5,-4.95),.46,.22),.25);H=smin(H,bone(Q,(1.15,2.5,-4.95),(1.1,.36,-4.45),.23,.32),.18);H=smin(H,bone(Q,(1.1,.30,-4.6),(1.1,.26,-4.0),.28,.20),.12);return smax(smin(smin(d,L,.45),H,.45),-P[...,1]+.02,.05)
    def col(P):
        k=(.40+.95*fbm(P*[1.6,1.6,.8],1.3,3,3))*(.80+.35*np.sin(P[:,2]*7+4*noise(P,1.2,5)));up=smooth(6.2,8.6,P[:,1]);C=g*(k*(1.35-.70*up))[:,None]
        for s in(1,-1):e=np.exp(-((P[:,0]-s*.40)/.20)**2-((P[:,1]-10.1)/.17)**2)*smooth(6.5,6.9,P[:,2]);C*=(1-.8*e)[:,None]
        return np.where((P[:,2]>8.62)[:,None],.012,C)
    f.sculpt(body,(-2.6,-.2,-10.4),(2.6,11.4,9.4),.13,col,(.82,0,0));P,T,N=f.parts[-1][:3];W=f.parts[-1][5];jw=lambda P:bone(P,(0,9.18,6.5),(0,9.05,8.25),.30,.17);f.sculpt(jw,(-.6,8.5,5.9),(.6,9.7,8.7),.09,g*.8,(.8,0,0),'jaw')
    for s in(1,-1):
        d=nz([s*.30,1,-.10]);f.lathe([s*.52,10.35,5.95],d,[[.36,-.1],[.33,.2],[.18,.72],[0,1.10]],g*.7,8,(.85,0,0),'head');f.lathe([s*.52,10.38,6.10],d,[[.22,-.1],[.20,.2],[.10,.6],[0,.85]],(.15,.08,.07),6,(.8,0,0),'head');f.orb([s*.37,10.12,6.98],.125,(1,.78,.20),(.2,0,1.),'head',9,7)
        for i in range(3):f.lathe([s*(.25-.02*i),9.30,8.42-.32*i],nz([0,-1,.05]),[[.06,-.05],[.045,.10],[0,.34 if i==1 else .20]],(.62,.58,.46),5,(.3,0,0),'head')
        for z0,b in((3.86,'fc'),(-3.94,'hc')):
            for i in range(3):f.lathe([s*(.90+.20*i),.16,z0],nz([0,-.35,1]),[[.06,-.05],[.045,.10],[0,.24]],(.03,.03,.03),5,(.3,0,0),b+('L' if s>0 else 'R'))
    n=520;k=np.where((P[:,1]>5.6)&((N[:,1]>-.25))&(P[:,2]<6.6)&~((P[:,2]>5.7)&(P[:,1]>9.6)))[0];w=np.where((P[k,2]>1.2)|(P[k,2]<-5.),2.2,1.)*np.where(P[k,1]>7.2,1.6,1.);k=k[R.choice(len(k),n,p=w/w.sum())];L=np.where((P[k,2]>1.0)&(P[k,2]<5.8),1.35,np.where(P[k,2]<-5,1.25,.85));f.strips(P[k],N[k]*.24+np.array([0,-.10,-1.]),L*.78,.15,g*(R.uniform(.45,1.75,(n,1)))*(1.35-.6*smooth(6.5,8.8,P[k,1]))[:,None],None,W[k],.12,3,(.9,0,0),n=2);return f,5600
def bat():
    B=[('body',None,(0,0,-.3),(0,0,.4),.9),('head','body',(0,.35,.75),(0,.5,1.5),.55)]
    for s,x in(('L',1),('R',-1)):B+=[('wa'+s,'body',(x*.55,.35,.25),(x*2.7,.55,.2),.2),('wb'+s,'wa'+s,(x*2.7,.55,.2),(x*4.9,.5,.8),.2),('wc'+s,'wb'+s,(x*4.9,.5,.8),(x*8.0,.3,-.8),.2)]
    f=Beast(B,.4);R=np.random.default_rng(4);g=np.array([.075,.050,.042]);sk=np.array([.105,.040,.038]);d=lambda P:smin(smin(egg(P,(0,0,-.2),(.78,.80,1.15)),egg(P,(0,.52,1.05),(.56,.54,.60)),.35),bone(P,(0,.42,1.45),(0,.36,1.85),.30,.20),.18);f.sculpt(d,(-1.2,-1.1,-1.7),(1.2,1.5,2.4),.09,lambda P:g*(.5+1.*fbm(P,2,3,3))[:,None],(.85,0,0));P,T,N=f.parts[-1][:3];W=f.parts[-1][5]
    for s in(1,-1):
        dr=nz([s*.42,1,-.05]);f.lathe([s*.36,.85,.95],dr,[[.30,-.1],[.36,.25],[.24,.75],[0,1.15]],g*.8,7,(.8,0,0),'head');f.lathe([s*.36,.88,1.08],dr,[[.18,-.05],[.22,.25],[.14,.6],[0,.9]],(.20,.075,.07),6,(.7,0,0),'head');f.orb([s*.27,.66,1.52],.115,(1,.22,.08),(.2,0,1.),'head',8,6);f.lathe([s*.11,.30,1.86],[0,-1,.1],[[.045,-.05],[.03,.1],[0,.28]],(.7,.66,.55),5,(.3,0,0),'head')
        S=np.array([.5,.35,.35]);E=np.array([2.7,.62,.10]);H=np.array([4.9,.55,.95]);tips=[np.array([8.3,.25,-.2]),np.array([7.3,.05,-2.5]),np.array([5.0,-.05,-3.5]),np.array([2.7,-.05,-3.1])];A=np.array([.35,-.15,-1.5]);m=np.array([s,1,1])
        for a,b,r0,r1 in((S,E,.17,.12),(E,H,.12,.09)):f.tube(np.array([a,(a+b)/2+[0,.05,0],b])*m,[r0,(r0+r1)/2,r1],sk,6,(.7,0,0))
        for t in tips:u=np.linspace(0,1,5)[:,None];c=H*(1-u)+t*u+np.array([0,.28,0])*np.sin(u*np.pi);f.tube(c*m,.085*(1-.75*u[:,0]),sk,5,(.7,0,0))
        f.lathe(H*m,nz(np.array([s*.2,.2,1])),[[.08,0],[.05,.2],[0,.5]],(.03,.03,.03),5,(.3,0,0),'wb'+('L' if s>0 else 'R'))
        ring=[H]+tips+[A];rows=[];nn=7
        for i in range(5):
            a,b=ring[i],ring[i+1]
            if i==0:continue
            for j in range(nn+1):
                if i>1 and j==0:continue
                t=j/nn;rows.append((a*(1-t)+b*t)*(1-.0)+(H if i<4 else (H+S)/2)*0-((a+b)/2-(H if i<4 else E))*(.30*np.sin(t*np.pi)))
        rim=np.array(rows);m0=len(rim);w=np.linspace(0,1,m0);top=np.stack([np.interp(w,[0,.62,1],[H[k],E[k],S[k]]) for k in range(3)],1);top[:int(m0*.55)]=H;G=np.stack([top*(1-v)+rim*v+np.array([0,.22,0])*np.sin(v*np.pi) for v in(0,.35,.7,1)]);i=np.arange(4*m0).reshape(4,m0);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
        if s<0:q=q[:,::-1]
        Q=G.reshape(-1,3)*m;v=np.repeat([0,.35,.7,1],m0);f.add(Q,q,sk*(.55+.7*fbm(Q,1.1,3,4))[:,None]*(1.15-.5*v)[:,None],(.6,0,0),two=True)
    k=R.integers(0,len(P),110);f.strips(P[k],N[k]*.6+[0,-.1,-.8],.55,.10,g*R.uniform(.5,1.8,(110,1)),None,W[k],.1,3,(.9,0,0),n=2);return f,1500
def crow():
    B=[('body',None,(0,0,-.4),(0,.1,.7),.8),('head','body',(0,.45,1.0),(0,.75,1.8),.5),('tail','body',(0,.0,-1.2),(0,-.1,-3.0),.3)]
    for s,x in(('L',1),('R',-1)):B+=[('wa'+s,'body',(x*.5,.4,.5),(x*2.6,.55,.4),.2),('wb'+s,'wa'+s,(x*2.6,.55,.4),(x*5.6,.45,-.4),.2)]
    f=Beast(B,.4);R=np.random.default_rng(4);g=np.array([.022,.024,.036]);d=lambda P:smin(smin(egg(P,(0,0,-.1),(.70,.72,1.45)),egg(P,(0,.62,1.25),(.50,.50,.58)),.45),bone(P,(0,.60,1.6),(0,.45,2.45),.20,.03),.10);f.sculpt(d,(-1.1,-1.,-1.9),(1.1,1.5,2.8),.09,lambda P:np.where((P[:,2:3]>1.85),np.array([.012,.012,.012]),g*(.6+.9*fbm(P,2,3,3))[:,None]),(.38,0,0));P,T,N=f.parts[-1][:3];W=f.parts[-1][5]
    for s in(1,-1):
        sd='L' if s>0 else 'R';f.orb([s*.36,.80,1.52],.10,(1,.72,.25),(.2,0,1.),'head',8,6);m=np.array([s,1,1]);f.tube(np.array([[.45,.42,.55],[1.6,.62,.75],[2.7,.58,.45]])*m,[.22,.18,.13],g,6,(.4,0,0),'wa'+sd);f.tube(np.array([[2.7,.58,.45],[3.8,.60,.55],[4.6,.52,.35]])*m,[.13,.10,.05],g,6,(.4,0,0),'wb'+sd)
        t=np.linspace(0,1,9);f.strips(np.stack([.5+2.2*t,.50+.08*t,.45+0*t],1)*m,np.stack([.10+.25*t,-.06+0*t,-1+0*t],1)*m,2.3+.3*t,.30,g*R.uniform(.7,1.5,(9,1)),'wa'+sd,droop=.0,mat=(.36,0,0));t=np.linspace(0,1,10);f.strips(np.stack([2.7+1.9*t,.56-.04*t,.40-.05*t],1)*m,np.stack([.40+1.3*t,-.04+0*t,-1+.72*t],1)*m,2.7+.9*t,.27,g*R.uniform(.7,1.5,(10,1)),'wb'+sd,droop=.0,mat=(.36,0,0));t=np.linspace(0,1,12);f.strips(np.stack([.4+3.9*t,.66-.05*t,.70-.2*t],1)*m,np.stack([.15+.5*t,.03+0*t,-1+0*t],1)*m,1.2,.30,g*R.uniform(.9,1.9,(12,1)),None,droop=.0,mat=(.36,0,0))
    t=np.linspace(-1,1,7);f.strips(np.stack([.22*t,.05-.04*np.abs(t),-1.2+0*t],1),np.stack([.42*t,-.03+0*t,-1+0*t],1),2.2,.24,g*R.uniform(.7,1.5,(7,1)),'tail',droop=.0,mat=(.36,0,0));k=R.integers(0,len(P),90);k=k[P[k,2]<1.4];f.strips(P[k],N[k]*.35+[0,-.05,-1.],.6,.14,g*R.uniform(.6,1.9,(len(k),1)),None,W[k],.0,3,(.38,0,0),n=2);return f,1300
def hand(right=False):
    """a hand that walks on its fingers, with a lace cuff and a ring"""
    V,T,F=person('male',.75,muscle='max',weight='min',extra={'armslegs/l-hand-fingers-length-incr':.8});r=pose.Rig(V);w=r.head['wrist.L'];q=geo.quads([f for f,_ in F['body']]);S=4.0;h0=nz(r.tail['metacarpal2.L']-w);sd=r.tail['metacarpal1.L']-r.tail['metacarpal4.L'];pn=nz(np.cross(h0,sd));bk=-pn;R0=np.stack([np.cross(bk,h0),bk,h0]);R0[0]/=np.linalg.norm(R0[0]);R0[1]=np.cross(R0[2],R0[0]);to=lambda v:((np.asarray(v)-w)@R0.T)*S
    J={};nm=['palm'];par=[-1];rest=[np.zeros(3)];own={}
    for n in r.names:
        if n.endswith('.L') and(n.startswith('metacarpal') or n=='wrist.L'):own[n]=0
    for k in range(1,6):
        for j in range(1,4):b=f'finger{k}-{j}.L';own[b]=len(nm);par.append(0 if j==1 else len(nm)-1);nm.append(f'f{k}{j}');rest.append(to(r.head[b]))
    tips=[to(r.tail[f'finger{k}-3.L']) for k in range(1,6)];rest=np.array(rest);W=np.zeros((13380,len(nm)));
    for n,i in own.items():W[:,i]+=r.M[:13380,r.id[n]]
    fore=1-W.sum(1);P=to(V[:13380]);keep=(W.sum(1)>.02)&(P[:,2]>-1.4)|((np.linalg.norm(P*[1,1,0],axis=1)<3)&(P[:,2]>-2.6)&(P[:,2]<.6));W[:,0]+=np.maximum(fore,0);W/=W.sum(1,keepdims=True)
    # a spider's stance: up from the palm, then down to the ground
    A=[None]*len(nm);A[0]=np.eye(3);pos=[np.zeros(3)]+[None]*15
    for k in range(5):
        i=1+3*k;d=(rest[i+1]-rest[i])*[1,0,1];d=nz(d);yaw=[-.35,.26,.06,-.12,-.34][k] if k else -.55;d=pose.rot([0,1,0],yaw)@d;ax=np.cross([0,1,0],d)
        up,mid,end=((-.10,.62,.42) if k==0 else(-.52,1.12,.62));Ry=pose.rot([0,1,0],yaw);A[i]=pose.rot(ax,up)@Ry;A[i+1]=pose.rot(ax,mid)@A[i];A[i+2]=pose.rot(ax,end)@A[i+1];pos[i]=rest[i];pos[i+1]=pos[i]+A[i]@(rest[i+1]-rest[i]);pos[i+2]=pos[i+1]+A[i+1]@(rest[i+2]-rest[i+1]);tips[k]=pos[i+2]+A[i+2]@(tips[k]-rest[i+2])
    Q=np.zeros_like(P)
    for i in range(16):Q+=W[:,i:i+1]*((P-rest[i])@A[i].T+pos[i])
    low=np.percentile([t[1] for t in tips[1:]],50)-.12;Q[:,1]-=low;pos=[p-[0,low,0] for p in pos];tips=[t-[0,low,0] for t in tips]
    for t in tips:pass
    f=Beast([(n,None if p<0 else nm[p],pos[i],(tips[(i-1)//3] if i%3==0 and i else pos[i+1] if i else [0,pos[0][1],2.5]),.3) for i,(n,p) in enumerate(zip(nm,par))]);kq=q[(q<13380).all(1)];kq=kq[keep[kq].all(1)];kq,ix=geo.compact(kq);X=Q[ix];Wx=W[ix];kq2,Am=geo.subdiv(kq,len(X));X=Am@X;Wx=np.asarray(Am@Wx);sk=np.array([.36,.33,.30])
    def col(P):
        C=sk*(.55+.65*fbm(P,.9,3,3))[:,None]*(1-.35*smooth(.55,.7,fbm(P,.7,3,8)))[:,None]
        for k in range(5):
            t=tips[k];i=3+3*k;d=nz(t-pos[i]);u=nz(np.cross(np.cross(d,[0,1,0]),d));q=P-(t-d*.55+u*.26);C[np.linalg.norm(q-np.outer(q@d,d)*.45,axis=1)<.30]=[.035,.028,.026]
            for j in(1,2):p=pos[1+3*k+j];C*=(1-.30*np.exp(-(np.linalg.norm(P-p-[0,.3,0],axis=1)/.32)**2))[:,None]
        return C
    X=X if not right else X;f.add(X,kq2,col(X),(.55,0,0),Wx,lod=1)
    c=np.array([0,pos[0][1]+.05,-1.5]);bl=(.022,.020,.026);a=np.linspace(0,2*np.pi,30,endpoint=False);L=1.15+.45*np.sin(a*3+1)+.30*np.sin(a*7);G=np.stack([np.stack([np.sin(a)*q,c[1]+np.cos(a)*q*.92,c[2]+.12-L*z],1) for q,z in((1.22,-.12),(1.34,0),(1.42,.35),(1.50,.7),(1.52,1.))]);i=np.arange(150).reshape(5,30);j=np.roll(i,-1,1);f.add(G.reshape(-1,3),np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4),np.array(bl)*(.7+.9*fbm(G.reshape(-1,3),1.4,3,4))[:,None],(.92,0,0),bone='palm',two=(.05,.012,.014));f.lathe(c-[0,0,.35],[0,0,-1],[[0,0],[1.2,.02]],(.010,.006,.006),16,(.9,0,0),'palm');a=np.linspace(0,2*np.pi,48,endpoint=False);G=np.stack([np.stack([np.sin(a)*(1.25+.55*v+.16*v*np.sin(a*9)),c[1]+np.cos(a)*(1.12+.5*v+.16*v*np.sin(a*9)),c[2]+.0+1.0*v+.10*np.sin(a*9+1)*v],1) for v in(0,.5,1)]);i=np.arange(144).reshape(3,48);j=np.roll(i,-1,1);f.add(G.reshape(-1,3),np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4),np.array([.52,.50,.45])*np.repeat([.7,.9,1.],48)[:,None],(.9,0,0),bone='palm',two=True)
    for i in range(3):f.orb(c+[1.46*np.sin(.9+.3*i),1.36*np.cos(.9+.3*i),-.32],.12,(.62,.43,.15),(.3,.9,0),'palm',8,6)
    p=(pos[10]*.45+pos[11]*.55);d=nz(pos[11]-pos[10]);f.lathe(p-d*.12,d,[[.44,0],[.52,.04],[.52,.24],[.44,.28]],(.70,.48,.16),16,(.25,.95,0),'f41');u=nz(np.cross(np.cross(d,[0,1,0]),d));f.orb(p+u*.52,.24,(.75,.03,.05),(.12,.2,.45),'f41',10,7);f.dirs=[(pos[2+3*k]-pos[1+3*k]) for k in range(5)];return f,3000
ALL=dict(straw=scarecrow,dead=dead,sailor=sailor,vamp=vamp,bride=bride,were=were,ghost=ghost,wolf=wolf,bat=bat,crow=crow,hand=hand,fang=fang,captain=captain,mummy=mummy,mourne=mourne,vesper=vesper)
