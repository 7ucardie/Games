from family import *
FACE={'head/head-oval':.5,'head/head-scale-vert-incr':.15,'head/head-fat-decr':.30,**both('cheek/*-cheek-bones-incr',.45),**both('cheek/*-cheek-volume-decr',.28),'nose/nose-scale-horiz-decr':.35,'nose/nose-point-width-decr':.3,'nose/nose-width2-decr':.3,'nose/nose-scale-vert-incr':.1,'mouth/mouth-cupidsbow-incr':.5,'mouth/mouth-upperlip-volume-incr':.35,'mouth/mouth-lowerlip-volume-incr':.3,'mouth/mouth-scale-horiz-decr':.1,'chin/chin-width-decr':.35,'chin/chin-prominent-incr':.15,**both('eyes/*-eye-scale-incr',.35),**both('eyes/*-eye-corner2-up',.35),**both('eyes/*-eye-eyefold-down',.15),'eyebrows/eyebrows-trans-up':.25,'eyebrows/eyebrows-angle-up':.1,'neck/neck-scale-vert-incr':.3,'neck/neck-scale-horiz-decr':.3}
SKIN=dict(tone=(.63,.485,.42),age=.04,blood=.42,mouth=.325,lips=((.26,.030,.040),.80),brow=((.045,.018,.010),.30,.50),browup=.045,browarch=.03,browin=.030,browout=.060,socket=((.24,.13,.16),.42),liner=((.03,.015,.02),.5),veins=.10)
LINE=[[0,8.60],[8,8.65],[20,8.74],[34,8.78],[46,8.70],[56,8.52],[65,8.28],[72,8.08],[79,7.93],[85,7.98],[90,8.18],[96,8.36],[104,8.40],[113,8.18],[121,7.85],[130,7.55],[142,7.38],[160,7.30],[180,7.28]]
RED=(.066,.0235,.0125)
def paint(quick=False,part=None):
    p=Portrait(quick,4.0);S,R=p.S,p.R;s=Sitter(dict(sex='female',old=.18,weight={'min':.65,'average':.35}),body=-.40,turn=.02,tip=.03,tilt=.035,face=FACE);p.head(s,SKIN,6.25,1.25);p.eyes();say('head')
    G,r=brows(s,R,300,.48,.045,.03,.030,.060,thick=.0022,out=.010,far=.84);hb=S.hairmat('brow',(.05,.02,.012));S.hair('brow',s.world(G),r,hb);G,r=lashes(s,R,190,.105);S.hair('lash',s.world(G),r,S.hairmat('lash',(.006,.004,.004)))
    # ---------- the hair: combed up and back over a pad, into a knot high on the head ----------
    sc=Scalp(s);K=.25 if quick else 1.;f=lambda q:inside(q,LINE);top=nz(np.array([0,1.0,-.62]));t=np.linspace(0,1,22);n=int(30000*K)
    r0,q0,N0=sc.roots(lambda q:(f(q)>.0)*(1+2.2*np.exp(-(f(q)/.10)**2)),n,R);d=sc.dir(r0);a=R.uniform(0,6.3,n);x=nz(np.cross(top,[0,0,1.]));y=np.cross(top,x);e=nz(top+.26*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y)*R.uniform(.3,1,(n,1)));front=smooth(.1,.9,d[:,2]);side=smooth(.5,.95,np.abs(d[:,0]));back=smooth(0,-.6,d[:,2])
    lift=(.24+.30*front*(1-.25*side)+.20*side-.08*back)*(.30+.70*smooth(.0,.16,f(q0)))*R.uniform(.45,1.04,n);D=slerp(d,e,t);H=.004+lift[:,None]*(np.sin(np.pi*np.clip(t*1.06,0,1))**.62)[None]*(1-.15*t);G=sc.C+D*(sc.r(D)+H)[...,None];G+=np.array([0,.55,.25])*(front*.16)[:,None,None]*(np.sin(np.pi*t)**2)[None,:,None];G,j=clump(G,R,int(520),.62,.05);G=wave(G,R,.016,6)
    part_=np.array([0,0,0]);tint=dye(R,n,RED,.30)*(.7+.6*R.random(420)[np.unique(j,return_inverse=True)[1]%420])[:,None];hm=S.hairmat('hair',RED,.24,.3,.25,attr='tint');S.hair('hair',s.world(G),.0034*(1-.55*t**3)*np.ones((n,1)),hm,tint)
    # the knot
    m=int(15000*K);c=sc.at(top)+top*.20;u=R.uniform(0,6.3,m);w=R.uniform(-1,1,m);L=R.uniform(2.2,4.2,m);tt=np.linspace(0,1,26);an=u[:,None]+L[:,None]*tt;el=w[:,None]*.95+.30*np.sin(an*1.0+1.2)+.10*np.sin(an*2+u[:,None]);rr=.60*(1-.10*(el**2))*R.uniform(.90,1.0,(m,1));k=np.sqrt(np.clip(1-(el*.72)**2,0,1));G=c+(x*(np.cos(an)*k*rr)[...,None]+y*(np.sin(an)*k*rr*.95)[...,None]+top*(el*.52*rr+.10)[...,None]);G,_=clump(G,R,120,.35,.0,root=np.c_[np.cos(u)*3,np.sin(u)*3,w*6]);S.hair('knot',s.world(G),.0034,hm,dye(R,m,RED,.3))
    ob=orb(c+top*.08,.50,36);S.mesh('pad',s.world(ob[0]),ob[1],S.mat('pad',(.03,.010,.006),.9))
    # ringlets beside the face, and hairs that got away
    for sd in(1,-1):
        for k,(az,y0,ln,ra) in enumerate([(63,8.12,1.55,.105),(76,8.02,1.25,.095)]):
            i=np.argmin(np.linalg.norm(sc.ref-[sd*np.sin(np.radians(az))*.80,y0+.1,.42+np.cos(np.radians(az))*.80],axis=1));o=sc.P[i]+sc.N[i]*.06;nn=int(420*max(K,.5));tt=np.linspace(0,1,64);ph=R.normal(0,.55,(nn,1));rq=ra*(1-.25*tt)*np.sqrt(R.random((nn,1)))*.55+ra*.55*(1-.2*tt);an=tt*6.3*(4.6+.5*k)*sd+ph+k;G=o+np.stack([sd*(.10*np.sin(tt*2.2))+np.cos(an)*rq*smooth(0,.15,tt),-ln*tt*(1+R.normal(0,.03,(nn,1)))+.10*np.sin(tt*3.1),.10*np.sin(tt*2.5)+np.sin(an)*rq*smooth(0,.15,tt)],-1);S.hair('curl',s.world(G),.0032*(1-.6*tt**4)*np.ones((nn,1)),hm,dye(R,nn,RED,.25))
    n2=int(420*max(K,.4));r1,q1,N1=sc.roots(lambda q:(f(q)>-.02)*np.exp(-(f(q)/.16)**2),n2,R);tt=np.linspace(0,1,14);e=nz(sc.dir(r1)+np.array([0,.9,-.8])*R.uniform(.3,1.1,(n2,1))+R.normal(0,.25,(n2,3)));D=slerp(sc.dir(r1),e,tt);G=sc.C+D*(sc.r(D)+.30*R.random((n2,1))*np.sin(tt*2.6)+.01)[...,None];G=wave(G,R,.05,6);S.hair('stray',s.world(G),.0019*(1-.7*tt)*np.ones((n2,1)),hm,dye(R,n2,np.array(RED)*1.3,.3));say('hair')
    # ---------- black silk, a high collar with lace, a cameo ----------
    b=Body(s);ny=s.piv[3][1];silk=S.mat('silk',(.011,.009,.013),.52,spec=.45,sheen=.55,sheenc=(.45,.40,.55),bump=weave(240,.0012),dist=1.);ax=nz(s.piv[4]-s.piv[3]);chin=ny+.95
    sh=lambda P,N:.020*np.abs(np.sin(P[:,0]*15))*smooth(.95,.80,np.abs(P[:,0]))*smooth(.2,.6,P[:,2])*smooth(ny-.15,ny-.45,P[:,1])+.05*(fbm(P*[1,.6,1],1.3,3,4)-.5)
    P,F=b.shell(lambda P:P[:,1]<ny+.15,.03,1,calm=3);S.mesh('under',s.drape(P),F,silk);P,F=b.shell(lambda P:(P[:,1]<ny+.35)&(P[:,1]>ny-5.2),.10,3,sh,calm=70);S.mesh('bodice',s.drape(P),F,silk)
    ph=np.linspace(0,2*np.pi,96,endpoint=False);rows=[]
    for k,v in enumerate(np.linspace(0,1,12)):
        c=s.piv[3]+[0,.05,0]+ax*(-.15+1.02*v);q=b.ring(c,ax,96);dd=nz(q-c);rows.append(q+dd*(.045+.05*v**2)+np.array([0,1,0])*(.16*np.cos(ph)[:,None]*-v*.55))
    C=np.array(rows);
    for _ in range(3):C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
    for _ in range(4):C=(np.roll(C,1,1)+2*C+np.roll(C,-1,1))/4
    P,F,_=grid(C,True);F,A=geo.subdiv(F,len(P));S.mesh('collar',s.drape(np.asarray(A@P)),F,silk)
    lace=S.mat('lace',(.62,.56,.47),.8,sub=.1,alpha=S.image(lacework(1024,128),'lace',True),bump=None);rim=C[-1];cen=rim.mean(0);o=nz(rim-cen)
    for lay,(wd,nw,am,up) in enumerate([(.24,22,.060,.10),(.19,27,.050,.17)]):
        m=768;q=lambda a:np.stack([np.interp(np.linspace(0,96,m+1)%96,np.arange(97),np.r_[a[:,k],a[:1,k]]) for k in range(3)],-1);e0=q(rim);oo=nz(q(o));an=np.linspace(0,2*np.pi,m+1);g=[]
        for v in np.linspace(0,1,10):wv=np.sin(an*nw+lay*1.7+.6*np.sin(an*3))*am*v**.8;g.append(e0+oo*(.01+wd*.75*v+.02*lay)[...,None] if False else e0+oo*(.012+wd*.55*v+wv*.8)[:,None]+np.array([0,1,0])*(wd*up/.10*.42*v+wv*.5*np.cos(an*nw*1.0))[:,None])
        P,F,uv=grid(np.array(g));S.mesh('ruffle',s.drape(P),F,lace,uv=np.c_[uv[:,0]*9%1 if False else uv[:,0]*9,uv[:,1]])
    # the cameo: a pale profile on a dark stone in gold
    fr=b.cast(s.piv[3]+ax*.22+[0,0,4],np.array([0,0,-1.]));fr=fr+np.array([0,-.02,.15]);gold=S.mat('gold',(.78,.50,.20),.25,1.);n_=nz(np.array([0,.28,1.]));cameo(S,s,fr,n_,gold)
    for sd,e in zip((1,-1),(0,1)):
        i=np.argmin(np.linalg.norm(flesh.ref()[:13380]-[sd*.905,7.66,.18],axis=1));o=s.P0[i]+[sd*.03,-.02,.03];jet=S.mat('jet',(.006,.006,.008),.08,spec=.9);S.mesh('pearl',s.world(orb(o+[0,-.06,0],.030,24)[0]),orb(o,.03,24)[1],gold);P,F=orb([0,0,0],1,32);S.mesh('drop',s.world(P*[.050,.095,.050]*(1-.25*(P[:,1:2]))+o+[0,-.24,0]),F,jet)
    # puffed sleeves
    for sd in(1,-1):
        c=s.piv[[i for i,n in enumerate(__import__('people').NAMES) if n==('armL' if sd>0 else 'armR')][0]]+np.array([sd*.10,-.45,.02]);th=np.linspace(.08,np.pi-.05,70);ph=np.linspace(0,2*np.pi,200,endpoint=False);d=np.stack([np.sin(th)[:,None]*np.cos(ph),np.cos(th)[:,None]*np.ones(200),np.sin(th)[:,None]*np.sin(ph)],-1);fo=1+.060*np.sin(ph*19+1.9*np.sin(ph*4)+.8*np.sin(th[:,None]*5))*smooth(1.9,.15,th)[:,None]+.045*np.sin(ph*7+th[:,None]*3+np.sin(ph*3))+.03*np.sin(th[:,None]*9+ph*4);P=c+[sd*-.06,-.12,0]+d*[.80,1.20,.86]*fo[...,None];P,F,_=grid(P,True);S.mesh('sleeve',s.drape(P),F,silk)
    say('dress');p.hang((.02,-.20,0),key=980,fill=60,rim=520);return p
def weave(f,a):
    def go(t):
        n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=f;n.inputs['Detail'].default_value=3;c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Object'],n.inputs['Vector']);m=t.nodes.new('ShaderNodeMath');m.operation='MULTIPLY';m.inputs[1].default_value=a;t.links.new(n.outputs[0],m.inputs[0]);return m.outputs[0]
    return go
def lacework(w,h):
    """one repeat of lace: a net, flowers and a scalloped edge (1 = thread)"""
    y,x=np.mgrid[0:h,0:w].astype(float);u=x/w*6;v=y/h;cx=(u%1)-.5;a=np.zeros((h,w));net=np.minimum(np.abs(((u*9+v*9)%1)-.5),np.abs(((u*9-v*9)%1)-.5));a=np.maximum(a,net<.13);r=np.hypot(cx*1.0,(v-.52)*.9);th=np.arctan2(v-.52,cx);pet=.16+.085*np.cos(th*5);a=np.maximum(a,np.abs(r-pet)<.028);a=np.maximum(a,r<.05);a=np.maximum(a,(r<pet)&((np.sin(th*40)>.2)|(r>pet*.72)));ed=.90-.10*np.abs(np.sin(np.pi*(u+.5)));a[v>ed]=0;a=np.maximum(a,np.abs(v-ed+.03)<.035);a=np.maximum(a,v<.10);return a.astype(np.float32)
def cameo(S,s,c,n,gold,w=.17,h=.22):
    from dress import tube;x=nz(np.cross([0,1,0],n));y=np.cross(n,x);a=np.linspace(0,2*np.pi,60,endpoint=False);ring=c+np.cos(a)[:,None]*x*w+np.sin(a)[:,None]*y*h;P,F,_=grid(tube(ring,.022,12,True)[:-1] if False else tube(np.r_[ring,ring[:1]],.022,12),True);S.mesh('rim',s.drape(P),F,gold)
    for k in range(40):q=c+np.cos(k/40*6.283)*x*(w+.030)+np.sin(k/40*6.283)*y*(h+.030);P,F=orb(q,.012,12);S.mesh('bead',s.drape(P),F,gold)
    th=np.linspace(0,np.pi/2,10);d=np.stack([np.sin(th)[:,None]*np.cos(a),np.sin(th)[:,None]*np.sin(a),np.cos(th)[:,None]*np.ones(60)],-1);P=c-n*.01+d[...,:1]*x*w+d[...,1:2]*y*h+d[...,2:]*n*.045;P,F,_=grid(P,True);S.mesh('stone',s.drape(P),F,S.mat('stone',(.10,.030,.028),.25,spec=.6))
    # a small profile in ivory: outline of a lady looking to the left, rounded towards the edge
    O=np.array([[-.02,.150],[.03,.158],[.075,.140],[.105,.100],[.112,.055],[.098,.020],[.075,-.005],[.070,-.045],[.090,-.085],[.120,-.120],[.085,-.150],[.03,-.165],[-.03,-.160],[-.075,-.135],[-.040,-.105],[-.020,-.075],[-.030,-.060],[-.058,-.055],[-.066,-.035],[-.060,-.022],[-.072,-.010],[-.064,.002],[-.070,.012],[-.060,.022],[-.088,.030],[-.078,.045],[-.062,.062],[-.060,.085],[-.050,.115]])*[1,1.05];from scipy.interpolate import splprep,splev;tc,_=splprep(np.r_[O,O[:1]].T,s=.00003,per=1);o=np.array(splev(np.linspace(0,1,120,endpoint=False),tc)).T;m=np.array([.015,.03]);rows=[]
    for k in(1.,.94,.84,.68,.45,.2,.02):q=m+(o-m)*k;rows.append(c+n*(.036+.030*np.sqrt(1-k*k*.98)+.004*np.sin(q[:,1:2]*90)*(k<.9)*(q[:,1:2]>.05)*(q[:,:1]>-.02))+x*q[:,:1]*1.05+y*q[:,1:2]*1.05)
    P,F,_=grid(np.array(rows),True);S.mesh('p',s.drape(P),F,S.mat('ivory',(.80,.72,.60),.4,sub=.2))
