"""What people wear: helpers shared by the heroes and their enemies."""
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
    a=np.linspace(0,2*np.pi,36,endpoint=False);K=f.waist(y,.2);c0=np.array([0,0,K[:,2].mean()]);p=np.array([c0+np.array([np.sin(t),0,np.cos(t)])*(((K-c0)@[np.sin(t),0,np.cos(t)]).max()+r) for t in a]);p[:,1]=y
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
def hair(f,c,roots,dirs,L=1.2,w=.09,droop=.5,seed=1,bone='head'):f.strips(roots,dirs,L,w,np.asarray(c)*np.random.default_rng(seed).uniform(.6,1.4,(len(roots),1)),bone,None,droop,seed)
def scalp(f,c,y=.62,front=.35,push=.10,sub=1):
    """short hair or a bun: the top and back of the head, a little thicker"""
    h=f.at('head');k=lambda P:(P[:,1]>h[1]+y-1.15*smooth(front,-.9,P[:,2]-h[2]))&(np.abs(P[:,0])<1.2)&(P[:,1]>h[1]-.6)&~((np.abs(P[:,0])>.80)&(P[:,1]<h[1]+.95)&(P[:,2]>h[2]-.45));f.skin(k,lambda P:np.asarray(c)*(.6+.8*(np.sin(P[:,0]*16+2*np.sin(P[:,2]*3))>0)*.4+.4*fbm(P,2,3,3))[:,None],(.5,0,0),sub,push,2)
def staff(f,side,y0,y1,c=(.10,.055,.028),r=.13,bend=.10):
    g=f.at('prop'+side);t=np.linspace(0,1,9);p=np.stack([g[0]+bend*np.sin(t*7),y0+(y1-y0)*t,g[2]+bend*np.cos(t*5)],1);f.tube(p,r*(1-.25*t),c,7,(.7,0,0),'prop'+side);return p[-1]
