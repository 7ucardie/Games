from family import *
from mourne import weave
from dress import tube
FACE={'head/head-square':.25,'head/head-fat-incr':.30,'head/head-age-incr':.55,'nose/nose-volume-incr':.55,'nose/nose-width3-incr':.45,'nose/nose-point-width-incr':.6,'nose/nose-hump-incr':.35,'nose/nose-scale-depth-incr':.25,**both('cheek/*-cheek-volume-incr',.25),**both('cheek/*-cheek-bones-incr',.4),**both('eyes/*-eye-bag-incr',.7),**both('eyes/*-eye-bag-out',.4),**both('eyes/*-eye-eyefold-down',.45),**both('eyes/*-eye-scale-decr',.10),**both('eyes/*-eye-corner2-down',.25),'eyebrows/eyebrows-trans-down':.15,'eyebrows/eyebrows-trans-forward':.5,'neck/neck-scale-horiz-incr':.3,**both('ears/*-ear-scale-incr',.35),'forehead/forehead-nubian-decr':.2}
SKIN=dict(tone=(.57,.37,.27),age=1.,blood=.78,caps=.42,spots=.55,lips=((.30,.12,.095),.6),brow=((.42,.39,.35),.25,1.1),browin=.03,browout=.03,socket=((.20,.095,.08),.45),veins=.25,dry=.04)
LINE=[[0,8.9],[40,8.9],[60,8.7],[72,8.35],[78,8.1],[82,7.9],[88,8.1],[94,8.35],[104,8.4],[114,8.1],[122,7.8],[132,7.45],[150,7.2],[180,7.15]]
GREY=(.55,.52,.47)
def paint(quick=False):
    p=Portrait(quick,5.7);S,R=p.S,p.R;s=Sitter(dict(sex='male',old=.72,weight={'average':.6,'max':.4}),body=.50,turn=-.06,tip=.02,tilt=-.03,face=FACE);p.head(s,SKIN,6.25,1.25);p.eyes((.70,.62,.54));say('head');K=.25 if quick else 1.;V0=flesh.ref();sc=Scalp(s);w=lambda q:s.world(q)
    hm=S.hairmat('white',GREY,.30,.35,.1,attr='tint')
    G,r=brows(s,R,420,1.5,-.01,-.02,.03,.03,L=(.13,.27),thick=.0034,out=.075);G=wave(G,R,.012,4);S.hair('brow',w(G),r,hm,dye(R,len(G),GREY,.18,(.20,.17,.14),.2));G,r=lashes(s,R,90,.07,.5,.0018);S.hair('lash',w(G),r,S.hairmat('lash',(.10,.08,.07)))
    # ---------- hair at the sides, beard, moustache ----------
    b=Body(s,13.);skin=BVHTree.FromPolygons([Vector(x) for x in b.P],[list(map(int,f)) for f in b.Q]);hq=geo.quads([f for f,_ in s.F['body'] if all(V0[i,1]>6.55 and abs(V0[i,0])<1.1 for i in f)]);tt=geo.tris(hq);c=V0[tt].mean(1);ar=np.linalg.norm(np.cross(s.P0[tt[:,1]]-s.P0[tt[:,0]],s.P0[tt[:,2]]-s.P0[tt[:,0]]),axis=1);NN=geo.normals(s.P0,tt)
    def grow(mask,n):
        q=ar*np.maximum(mask(c),0);k=R.choice(len(tt),n,p=q/q.sum());u=R.random((n,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);m=lambda A:A[tt[k,0]]*(1-u[:,:1]-u[:,1:])+A[tt[k,1]]*u[:,:1]+A[tt[k,2]]*u[:,1:];return m(s.P0),m(V0),nz(m(NN))
    X=lambda q:np.abs(q[:,0]);edge=lambda q:np.interp(X(q),[0,.20,.36,.50,.68,.80,.95],[7.06,7.06,7.30,7.50,7.66,7.95,8.15])
    beard=lambda q:smooth(0,.07,edge(q)-q[:,1])*smooth(6.55,6.75,q[:,1])*smooth(-.15,.15,q[:,2]-np.where(q[:,1]>7.35,.18,-.1))*(1+1.2*(q[:,1]<7.1))
    n=int(26000*K);r0,q0,N0=grow(beard,n);chin=np.exp(-(X(q0)/.42)**2)*smooth(7.5,7.0,q0[:,1]);L=(.42+.95*chin+.25*smooth(7.5,7.1,q0[:,1]))*R.uniform(.65,1.08,n);t=np.linspace(0,1,20);sg=np.sign(q0[:,0]);dn=np.stack([sg*(.30-.16*chin)*np.clip(X(q0)*2,0,1),-np.ones(n),.26+.30*chin],1);o=N0*(.55-.1*chin)[:,None]
    G=r0[:,None]+(o[:,None]*(np.sin(t*1.9)*.34)[None,:,None]+nz(dn)[:,None]*(t**1.12)[None,:,None])*L[:,None,None];G[...,0]*=(1-.22*(t**2)[None]*chin[:,None]);G,j=clump(G,R,int(430),.72,.10);G=wave(G,R,.035,7);G=wave(G,R,.012,15)
    lock=R.uniform(.72,1.15,len(G))[:,None];dk=(.30,.24,.19);tint=dye(R,n,GREY,.16,dk,.10);tint*=(1-.35*smooth(.25,.6,X(q0))*smooth(7.3,7.7,q0[:,1]))[:,None]*.3+.7;S.hair('beard',w(G),.0036*(1-.72*t**3)*np.ones((n,1)),hm,tint)
    mo=lambda q:smooth(.0,.03,q[:,1]-(7.285+.05*X(q)))*smooth(7.50,7.40,q[:,1]+.35*np.maximum(X(q)-.1,0))*smooth(.52,.40,X(q))*smooth(1.1,1.25,q[:,2]);n=int(6500*K);r0,q0,N0=grow(mo,n);sg=np.sign(q0[:,0]);L=(.40+.38*smooth(.35,.02,X(q0)))*R.uniform(.7,1.1,n);dn=nz(np.stack([sg*(.95+0*X(q0)),-.55-.3*X(q0),.10+0*L],1));G=r0[:,None]+(N0[:,None]*(np.sin(t*2.2)*.24)[None,:,None]+dn[:,None]*t[None,:,None]+np.array([0,-1,-.25])[None,None]*(.50*t**2)[None,:,None])*L[:,None,None];G,_=clump(G,R,110,.6,.15);G=wave(G,R,.018,6);S.hair('tache',w(G),.0036*(1-.7*t**3)*np.ones((n,1)),hm,dye(R,n,GREY,.16,(.38,.30,.22),.16))
    f=lambda q:inside(q,LINE);n=int(7000*K);r0,q0,N0=sc.roots(lambda q:(f(q)>0)*(q[:,1]<8.75),n,R);t=np.linspace(0,1,14);dn=nz(np.stack([.12*np.sign(r0[:,0]),-.75*np.ones(n),-.75*np.ones(n)],1));G=r0[:,None]+(N0[:,None]*(np.sin(t*1.7)*.30)[None,:,None]+dn[:,None]*t[None,:,None]*.9)*(.48*R.uniform(.5,1.1,n))[:,None,None];G,_=clump(G,R,160,.5,.1);G=wave(G,R,.02,6);S.hair('side',w(G),.0032*(1-.6*t**3)*np.ones((n,1)),hm,dye(R,n,GREY,.2,(.25,.21,.18),.2));say('beard')
    # ---------- the cap ----------
    navy=(.012,.018,.034);wool=S.mat('wool',navy,.85,sheen=.5,sheenc=(.35,.42,.60),bump=weave(90,.006));band=S.mat('band',(.006,.007,.010),.8,sheen=.4,sheenc=(.3,.3,.4),bump=weave(120,.004));pat=S.mat('patent',(.006,.006,.007),.10,spec=.8,coat=.6);gold=S.mat('gold',(.80,.52,.20),.28,1.)
    ph=np.linspace(0,2*np.pi,120,endpoint=False);tip=rotX(-.16)@rotZ(.05)
    def ring(y,ex):
        """around the skull at height y above the eyes, ex outside the hair"""
        d=np.stack([np.sin(ph),np.zeros(120),np.cos(ph)],-1);c0=sc.C*1.;o=[]
        for a in d:
            h=sc.t.ray_cast(Vector(np.array([0,s.E0[0,1]+y,sc.C[2]])+a*4),Vector(-a));q=np.array(h[0]) if h[0] is not None else np.array([0,s.E0[0,1]+y,sc.C[2]])+a*.9;o.append(q+a*ex)
        o=np.array(o)
        for _ in range(6):o=(np.roll(o,1,0)+2*o+np.roll(o,-1,0))/4
        return o
    base=ring(.66,.10);cc=base.mean(0);rel=base-cc;put=lambda q:(q-cc)@tip.T+cc
    H=.46;rows=[cc+rel*k+[0,y,0] for k,y in((.99,-.02),(1.005,.0),(1.01,.02),(1.0,.10),(.995,.24),(.995,.38),(1.,H),(1.0,H+.02))];P,F,_=grid(np.array(rows),True);F,A=geo.subdiv(F,len(P));S.mesh('band',w(put(np.asarray(A@P))),F,band)
    prof=[(1.0,H-.01),(1.03,H+.03),(1.12,H+.12),(1.235,H+.25),(1.285,H+.36),(1.275,H+.44),(1.20,H+.50),(1.02,H+.53),(.75,H+.545),(.45,H+.55),(.15,H+.555),(.0,H+.556)];rows=[]
    for k,y in prof:fo=.018*np.sin(ph*9+k*4)*smooth(1.0,1.2,k)+.012*np.sin(ph*17+k*9)*smooth(1.0,1.2,k);rows.append(cc+rel*(k+fo)[:,None]*[1,1,1.02]+np.stack([0*ph,y+.20*np.cos(ph)*smooth(1.0,1.25,k)*.55+.03*np.sin(ph*3+1)*smooth(.2,1,k),0*ph],-1))
    P,F,_=grid(np.array(rows),True);F,A=geo.subdiv(F,len(P));P=np.asarray(A@P);S.mesh('crown',w(put(P)),F,wool)
    a=np.linspace(-1.02,1.02,60);e=np.stack([np.interp(a%(2*np.pi),np.r_[ph,2*np.pi],np.r_[base[:,k],base[:1,k]]) for k in range(3)],-1);rows=[]
    for v in np.linspace(0,1,14):wd=.66*np.cos(a*.97)**.55*v;rows.append(e+np.stack([np.sin(a)*wd*.45,-.02-.42*wd*np.cos(a)**.5-.10*(1-np.cos(a))*v-.10*v*v,np.cos(a)*wd],-1)+[0,.01,-.01])
    up=np.array(rows);P,F,_=grid(np.concatenate([up,up[::-1]-[0,.022,0]]),False);S.mesh('visor',w(put(P)),F,pat);P,F,_=grid(tube(up[-1]-[0,.011,0],.017,10),True);S.mesh('edge',w(put(P)),F,pat)
    x=np.linspace(-1.08,1.08,160);e=np.stack([np.interp(x%(2*np.pi),np.r_[ph,2*np.pi],np.r_[(cc+rel*1.03)[:,k],(cc+rel*1.03)[:1,k]]) for k in range(3)],-1)+[0,.065,0]
    for q in(0,2.1,4.2):P,F,_=grid(tube(e+np.stack([0*x,.017*np.sin(x*62+q),.017*np.cos(x*62+q)],-1),.0165,8),True);S.mesh('cord',w(put(P)),F,gold)
    for j in(0,-1):P,F=orb(e[j],.055,20);S.mesh('knob',w(put(P)),F,gold)
    fr=cc+rel[0]*1.015+[0,.27,.02]
    def rod(pts,r):P,F,_=grid(tube(np.array(pts,float)*[1,1,1]+fr,r,10),True);S.mesh('anchor',w(put(P)),F,gold)
    rod([[0,.13,.02],[0,-.12,.02]],.016);rod([[-.06,.085,.02],[.06,.085,.02]],.012);t_=np.linspace(-1.25,1.25,16);rod(np.stack([np.sin(t_)*.105,-.02-.10*np.cos(t_),.02+0*t_],1),.015);t_=np.linspace(0,2*np.pi,20);rod(np.stack([np.cos(t_)*.026,.155+.026*np.sin(t_),.02+0*t_],1),.009)
    for sd in(1,-1):
        rod([[sd*.10,-.05,.02],[sd*.125,-.015,.02]],.02)
        for i in range(7):u=i/6;q=np.array([sd*(.15+.05*np.sin(u*3)),-.13+.25*u,.0]);P,F=orb([0,0,0],1,14);S.mesh('leaf',w(put(P*[.020,.040,.014]@rotZ(-sd*(.9-.9*u)).T+q+fr)),F,gold)
    say('cap')
    # ---------- jersey and coat ----------
    B_=Body(s);ny=s.piv[3][1];knit=S.mat('knit',(.34,.29,.215),.9,sheen=.4,sheenc=(.9,.85,.7),bump=weave(150,.008));ax=nz(s.piv[4]-s.piv[3]);rows=[];pn=np.linspace(0,2*np.pi,240,endpoint=False)
    for v,k in((-.55,.16),(-.3,.16),(-.1,.15),(.1,.15),(.28,.155),(.40,.19),(.42,.24),(.36,.28),(.2,.29),(.0,.28),(-.08,.25)):q=B_.ring(s.piv[3]+ax*(v if v>-.2 else -.2),ax,240)+(0 if v>-.2 else ax*(v+.2));d=nz(q-q.mean(0));rows.append(q+d*(k+.018*np.sin(pn*46))[:,None])
    C=np.array(rows);
    for _ in range(3):C=(np.roll(C,2,1)+2*C+np.roll(C,-2,1))/4 if False else C
    P,F,_=grid(C,True);S.mesh('roll',s.drape(P),F,knit);P,F=B_.shell(lambda P:(P[:,1]<ny+.25)&(P[:,1]>ny-4.8)&(P[:,2]>-.5)&(np.abs(P[:,0])<.98),.10,2,lambda P,N:.016*np.sin(P[:,0]*44),calm=30);S.mesh('jersey',s.drape(P),F,knit)
    cut=lambda P:(np.abs(P[:,0])>.10+.62*smooth(ny-2.3,ny-.2,P[:,1]))|(P[:,2]<.0);coat=lambda P,N:.07*(fbm(P*[1,.7,1],1.2,3,9)-.5)+.02*(fbm(P,4,2,10)-.5)
    P,F=B_.shell(lambda P:(P[:,1]<ny+.15)&(P[:,1]>ny-5.2)&cut(P),.27,3,coat,calm=36);S.mesh('coat',s.drape(P),F,wool);ct=BVHTree.FromPolygons([Vector(x) for x in P],[list(map(int,f)) for f in F])
    def on(x,y,off):
        h=ct.ray_cast(Vector([x,y,6.]),Vector([0,0,-1]));return np.array([x,y,(h[0][2] if h[0] is not None else 1.)+off])
    for sd in(1,-1):
        # the lapel: folded back from the opening
        u=np.linspace(0,1,26);rows=[]
        for v in np.linspace(0,1,12):
            g=[]
            for k in u:y=ny-.05-2.35*k;x0=.74-.58*k;wd=(.18+.95*np.sin(np.clip(k*1.18,0,1)*np.pi)**.8*(1-.15*k));x=sd*(x0+wd*v);g.append(on(x,y+.22*v*(1-k),.06+.10*np.sin(v*np.pi)**.7+.035*(1-v)))
            rows.append(g)
        g=np.array(rows)
        for _ in range(5):g[1:-1,1:-1]=(g[:-2,1:-1]+g[2:,1:-1]+g[1:-1,:-2]+g[1:-1,2:])/4
        back=g[::-1]-[0,0,.05];P,F,_=grid(np.concatenate([g,back]),False);F,A=geo.subdiv(F,len(P));S.mesh('lapel',s.drape(np.asarray(A@P)),F,wool)
        for i in range(4):
            y=ny-1.75-.80*i;c=on(sd*(1.02-.06*i),y,.06);n=np.array([0,0,1.]);P,F=orb([0,0,0],1,26);S.mesh('button',s.drape(P*[.135,.135,.06]+c),F,gold);P,F,_=grid(tube(c+np.stack([np.cos(ph)*.125,np.sin(ph)*.125,0*ph+.01],1),.018,8,True),True);S.mesh('brim',s.drape(P),F,gold)
    # the collar: stands up behind and lies down in front
    u=np.linspace(.62,2*np.pi-.62,90);rows=[];bb=B_.ring(s.piv[3]+[0,-.10,0],nz(np.array([0,1,-.15])),90,u)
    for v,(o,y) in enumerate([(.24,-.10),(.25,.20),(.27,.46),(.33,.60),(.41,.60),(.47,.44),(.53,.18),(.60,-.10),(.66,-.30)]):d=nz((bb-bb.mean(0))*[1,0,1]);bk=.50+.50*smooth(.5,1.7,np.minimum(u,2*np.pi-u));rows.append(bb+d*(o*(.85+.15*bk)+.012*np.sin(u*7+v))[:,None]+np.stack([0*u,y*bk-.02,0*u],1))
    g=np.array(rows);P,F,_=grid(g);F,A=geo.subdiv(F,len(P));S.mesh('kraag',s.drape(np.asarray(A@P)),F,wool);say('coat')
    p.hang((-.10,-.22,0),key=1000,fill=120,rim=480,side=1,low=4.2);return p
