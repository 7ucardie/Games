from family import *
from mourne import weave
from dress import tube
FACE={'head/head-fat-decr':.9,'head/head-age-incr':.5,**both('cheek/*-cheek-volume-decr',.8),**both('cheek/*-cheek-bones-incr',.6),'head/head-oval':.3,**both('ears/*-ear-scale-decr',.9),**both('ears/*-ear-wing-decr',.9),**both('eyes/*-eye-scale-incr',.35),**both('eyes/*-eye-push1-in',.3),'neck/neck-scale-horiz-decr':.3}
SKIN=dict(tone=(.135,.078,.045),age=1.,blood=.15,lips=((.10,.05,.035),.6),socket=((.030,.018,.012),.9),veins=.3,dry=.2)
LINEN=np.array([.50,.405,.265])
def paint(quick=False):
    p=Portrait(quick,4.5);S,R=p.S,p.R;s=Sitter(dict(sex='male',old=.8,weight='min'),body=.16,turn=.04,tip=.05,tilt=-.05,face=FACE);p.head(s,SKIN,6.25,1.25);p.eyes((.50,.46,.37));say('head');w=lambda q:s.world(q);b=Body(s,11.)
    # the head without its ears and hollows, as the first layer of linen made it
    q=geo.quads([f for f,_ in s.F['body'] if all(s.P0[i,1]>s.piv[3][1]-.3 and abs(s.P0[i,0])<1.35 for i in f)]);q,i=geo.compact(q);P=s.P0[i].copy();from scipy import sparse;E=np.concatenate([q[:,[a,(a+1)%4]] for a in range(4)]);E=np.concatenate([E,E[:,::-1]]);m=sparse.csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(P),)*2);d=sparse.diags(1/np.maximum(np.asarray(m.sum(1)).ravel(),1))@m
    for _ in range(9):P=.5*P+.5*(d@P)
    hull=BVHTree.FromPolygons([Vector(x) for x in P+geo.normals(P,geo.tris(q))*.035],[list(map(int,f)) for f in q]);C=s.E0.mean(0)+[0,.10,-.85];eye=s.E0.mean(0)
    def cast(t,c,d,far=3.5):h=t.ray_cast(Vector(c+d*far),Vector(-d));return np.array(h[0]) if h[0] is not None else None
    n=150;nw=9;lay=0;threads=[]
    linen=S.mat('linen',tuple(LINEN),.92,sub=.10,radius=(.02,.014,.008),sheen=.25,attr='col',bump=cloth(),dist=1.)
    def wrap(t,c,ax,wd,lay,arc=(0,2*np.pi),base=.03,far=3.5,tint=1.,step=.0042,skip=None):
        """one turn of bandage around the point c, square to the direction ax"""
        nonlocal threads
        ax=nz(np.asarray(ax,float));f=np.array([0,0,1.]);f=nz(f-ax*(f@ax));x=np.cross(ax,f);ph=np.linspace(*arc,n);G=np.zeros((n,nw,3));K=np.ones((n,nw),bool);wob=.05*np.sin(ph*2+R.uniform(0,6))+.03*np.sin(ph*5+R.uniform(0,6))
        for k,a in enumerate(ph):
            dd=f*np.cos(a)+x*np.sin(a)
            for j in range(nw):
                h=cast(t,c+ax*((j/(nw-1)-.5)*wd+wob[k]),dd,far)
                if h is None:K[k,j]=False;h=c+dd*.9
                G[k,j]=h
        for _ in range(2):G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4
        D=nz(G-c-ax*((G-c)@ax)[...,None]);v=np.linspace(-1,1,nw);h=base+lay*step+.010*np.abs(v)**6*(.4+np.sin(ph*9+lay)[:,None]*.6)+.018*(fbm(G*[1.5,4,1.5]+lay*3.1,2.2,3,7)-.5);G=G+D*h[...,None]
        if skip is not None:K&=~skip(G)
        F,A_=None,None;ii=np.arange(n*nw).reshape(n,nw);Q=np.stack([ii[:-1,:-1],ii[1:,:-1],ii[1:,1:],ii[:-1,1:]],-1).reshape(-1,4);Q=Q[K.reshape(-1)[Q].all(1)]
        if not len(Q):return
        st=fbm(G,1.1,4,31);c_=LINEN*tint*(.62+.62*st)[...,None]*(1-.35*smooth(.52,.72,fbm(G,2.6,3,33)))[...,None]*(1-.28*np.abs(v)**8)[None,:,None];PP=np.concatenate([G.reshape(-1,3),(G-D*.016).reshape(-1,3)]);QQ=np.concatenate([Q,Q[:,::-1]+n*nw]);S.mesh('wrap',s.drape(PP),QQ,linen,col=np.concatenate([c_.reshape(-1,3)]*2))
        # threads that came loose along the edges
        for _ in range(5 if quick else 26):
            k=R.integers(3,n-12);j=R.choice([0,nw-1])
            if K[k:k+8,j].all():t_=np.linspace(0,1,8);e=G[k:k+8,j]*(1-.0)+ax*(1 if j else -1)*(R.uniform(.01,.05)*np.sin(t_*3.1))[:,None]+D[k:k+8,j]*(R.uniform(.0,.05)*t_)[:,None];threads.append(e)
    slit=lambda G:(np.abs(G[...,1]-eye[1]+.02-.03*np.sin(G[...,0]*3))<.225)&(G[...,2]>eye[2]-.45)
    for k in range(26 if quick else 46):
        y=R.uniform(-1.15,1.02);ti=R.normal(0,.24);tz=R.normal(0,.22)+(.35 if y>.6 else 0);wrap(hull,C+[0,y,0],[ti,1,tz],R.uniform(.24,.36),lay,tint=R.uniform(.72,1.12),skip=slit,far=3);lay+=1
    # under the eyes and over the brow two turns run straight, so the slit has clean edges
    for dy,wd,tl in((-.425,.32,.06),(.405,.33,-.05)):wrap(hull,np.array([0,eye[1]+dy,C[2]]),[tl,1,.02],wd,lay,tint=1.05,far=3);lay+=2
    wrap(hull,C+[.05,.25,0],[.95,.55,.12],.30,lay,tint=.95,skip=slit,far=3);lay+=1;wrap(hull,C+[0,-.72,.0],[-.25,1,.28],.32,lay,tint=1.08,far=3);lay+=1
    # over the crown, from the brow to the back of the head
    for x,tz in((-.42,.10),(.40,-.12),(-.02,.03)):wrap(hull,C+[x,.1,0],[1,tz,.05],.52,lay,arc=(1.02*np.pi,1.86*np.pi),tint=R.uniform(.85,1.05),skip=slit,far=3);lay+=1
    say('head wrapped');under=S.mat('under',(.16,.12,.075),.95,bump=cloth());P_,F_=b.shell(lambda P:P[:,1]<s.piv[3][1]+.5,.035,1,calm=6);S.mesh('under',s.drape(P_),F_,under);ny=s.piv[3][1];ax=nz(s.piv[4]-s.piv[3])
    for k in range(7):wrap(b.t,s.piv[3]+ax*(.05+.13*k),ax+R.normal(0,.10,3),.28,k,base=.05,tint=R.uniform(.75,1.05),far=2.2)
    for k in range(12 if quick else 20):y=ny-.35-3.9*(k/(12 if quick else 20))+R.normal(0,.05);wrap(b.t,np.array([0,y,s.piv[3][2]-.25]),[R.normal(0,.13)+(.32 if k%3==0 else -.28 if k%3==1 else 0)*(1-k/24),1,R.normal(.0,.08)],R.uniform(.36,.50),k%9,base=.06,tint=R.uniform(.70,1.08),far=6.,step=.008)
    for sd in(1,-1):
        for k in range(3):wrap(b.t,np.array([sd*.95,ny-.55-.1*k,s.piv[3][2]-.15]),[sd*(.9+.1*k),.45,.10*k],.44,9+k,base=.06,tint=R.uniform(.8,1.05),far=5.,step=.008,skip=lambda G:G[...,1]>ny+.05)
    G=np.array(threads);S.hair('threads',s.drape(G),.0042*np.array([1,1,1,1,.9,.8,.6,.3]),S.hairmat('thread',tuple(LINEN*.9),.6,.6),None)
    # a scarab on a cord
    gold=S.mat('gold',(.85,.56,.20),.26,1.);blue=S.mat('blue',(.010,.16,.20),.18,spec=.8,coat=.4);fr=b.cast(np.array([0,ny-1.15,5.]),np.array([0,0,-1.]));c=fr+[0,0,.22];P,F=orb([0,0,0],1,40);S.mesh('body',s.drape(P*[.20,.27,.11]+c),F,blue);S.mesh('head_',s.drape(P*[.115,.085,.075]+c+[0,.30,0]),F,gold);S.mesh('line',s.drape(P*[.012,.25,.118]+c),F,gold)
    for sd in(1,-1):
        for j in range(3):t=np.linspace(0,1,12);a=[.9,0,-.9][j];g=c+np.stack([sd*(.17+.20*t),.02+.17*(1-j)+a*.16*t-.10*t*t,.02-.10*t],1);P_,F_,_=grid(tube(g,.022*(1-.4*t),8),True);S.mesh('leg',s.drape(P_),F_,gold)
    say('chest');p.hang((0,-.24,0),key=1050,fill=105,rim=640,side=1,low=4.6);return p
def cloth():
    """the weave of coarse linen"""
    def go(t):
        c=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=34;n.inputs['Detail'].default_value=6;n.inputs['Roughness'].default_value=.75;t.links.new(c.outputs['Object'],n.inputs['Vector']);o=[]
        for ang in('X','Y'):
            v=t.nodes.new('ShaderNodeTexWave');v.wave_type='BANDS';v.bands_direction='Z' if ang=='X' else 'X';v.inputs['Scale'].default_value=15.;v.inputs['Distortion'].default_value=1.2;v.inputs['Detail'].default_value=2;v.inputs['Detail Scale'].default_value=3;t.links.new(c.outputs['Object'],v.inputs['Vector']);o.append(v.outputs['Fac'])
        a=t.nodes.new('ShaderNodeMath');a.operation='ADD';t.links.new(o[0],a.inputs[0]);t.links.new(o[1],a.inputs[1]);m=t.nodes.new('ShaderNodeMath');m.operation='MULTIPLY';m.inputs[1].default_value=.0035;t.links.new(a.outputs[0],m.inputs[0]);k=t.nodes.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=.030;t.links.new(n.outputs[0],k.inputs[0]);z=t.nodes.new('ShaderNodeMath');z.operation='ADD';t.links.new(m.outputs[0],z.inputs[0]);t.links.new(k.outputs[0],z.inputs[1]);return z.outputs[0]
    return go
