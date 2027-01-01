from family import *
from mourne import weave
from dress import tube
from skimage import measure
from scipy.spatial import cKDTree
smin=lambda a,b,k:np.minimum(a,b)-np.maximum(k-np.abs(a-b),0)**2/(4*k)
smax=lambda a,b,k:-smin(-a,-b,k)
def egg(P,c,r):q=(P-np.asarray(c))/np.asarray(r);a=np.linalg.norm(q,axis=-1);b=np.linalg.norm(q/np.asarray(r),axis=-1)+1e-9;return a*(a-1)/b
def bone(P,a,b,r,s,fl=(1,1,1)):
    P=P*fl;a,b=np.asarray(a,float)*fl,np.asarray(b,float)*fl;ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1);return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-r-(s-r)*t
EYE=np.array([.365,.115,.520]);ER=.140;M=.20 # the muzzle is this much longer
def skull(P):
    """a wolf's head; the middle of the skull is 0, it looks along z"""
    q=P.copy();q[...,0]=np.abs(q[...,0]);d=egg(q,(0,.17,-.25),(.70,.66,.86));d=smin(d,bone(q,(0,.02,.30),(0,-.17,1.52+M),.45,.225,(1,1.08,1)),.30);d=smin(d,egg(q,(.44,-.26,.06),(.36,.44,.50)),.25);d=smin(d,bone(q,(.15,.30,.50),(.50,.24,.34),.12,.09),.16);d=smin(d,egg(q,(.115,-.235,1.30+M),(.165,.150,.30)),.12);d=smin(d,egg(q,(0,-.085,1.60+M),(.18,.13,.14)),.06)
    return smax(d,-(np.linalg.norm(q-EYE-[.0,.0,.09],axis=-1)-.150),.08)
def jaw(P):q=P.copy();q[...,0]=np.abs(q[...,0]);d=bone(q,(0,-.50,.10),(0,-.445,1.33+M),.29,.13,(1,1.15,1));return smin(d,bone(q,(.20,-.42,.2),(.06,-.41,1.30+M),.13,.08),.12)
def whole(P):return smin(smin(skull(P),jaw(P),.045),bone(P,(0,-.25,-.50),(0,-2.05,-.80),.70,1.02),.5)
def eyelid(q,k):
    """inside the almond of the eye, k times as large"""
    f=nz(np.array([.40,.02,1.]));x=nz(np.cross([0,1,0],f));d=q-EYE;a=d@x;return (a/(.128*k))**2+((d[:,1]-.2*a)/(.084*k))**2<1
def paint(quick=False):
    p=Portrait(quick,4.7);S,R=p.S,p.R;K=.22 if quick and 'FUR' not in os.environ else 1.;s=Sitter(dict(sex='male',old=.4,muscle='max',weight='average'),body=-.26,turn=0);p.sit=s;s.P=s.drape(s.P0) if False else s.P;say('body')
    c0=s.piv[4]+np.array([0,.62,.22]);A=rotY(.02)@rotX(.10)@rotZ(.06);loc=lambda q:q@A.T+c0;w=lambda q:loc(np.asarray(q,float))@s.Rb.T;wv=lambda v:np.asarray(v)@A.T@s.Rb.T
    d=.05 if quick else .032;lo,hi=np.array([-1.3,-2.3,-1.9]),np.array([1.3,1.2,2.2]);n=np.ceil((hi-lo)/d).astype(int)+1;g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*d for i in range(3)],indexing='ij'),-1);V,T,_,_=measure.marching_cubes(whole(g),0,spacing=(d,d,d));V=V+lo;N=geo.normals(V,T);e=.004;gr=np.stack([whole(V+np.eye(3)[i]*e)-whole(V-np.eye(3)[i]*e) for i in range(3)],-1);N=nz(gr)
    nose=egg(np.c_[np.abs(V[:,0]),V[:,1:]],(0,-.085,1.655+M),(.165,.118,.125))<.014;lip=(np.abs(skull(V)-jaw(V))<.05)&(V[:,2]>.35)&(V[:,1]<-.2);X=np.abs(V[:,0]);rim=np.exp(-((np.linalg.norm(np.c_[X,V[:,1:]]-EYE,axis=1)-.175)/.035)**2)
    sk=np.array([.055,.040,.032]);col=np.where((nose|lip)[:,None],[.010,.009,.010],sk)*(.8+.5*fbm(V,6,3,3))[:,None];col=col*(1-rim[:,None])+np.array([.012,.009,.009])*rim[:,None];S.mesh('skin',w(V),T,S.mat('hide',(.05,.04,.03),.55,spec=.5,attr='col',bump=weave(60,.01)))
    # the nose: wet leather with two nostrils
    f=lambda P:smax(smin(egg(np.c_[np.abs(P.reshape(-1,3)[:,0]),P.reshape(-1,3)[:,1:]],(0,-.070,1.655+M),(.172,.118,.130)),egg(np.c_[np.abs(P.reshape(-1,3)[:,0]),P.reshape(-1,3)[:,1:]],(.085,-.090,1.69+M),(.080,.075,.085)),.04),-egg(np.c_[np.abs(P.reshape(-1,3)[:,0]),P.reshape(-1,3)[:,1:]],(.090,-.098,1.775+M),(.036,.030,.065)),.02);d2=.012;lo2=np.array([-.24,-.25,1.45+M]);n2=np.array([41,33,30]);g=np.stack(np.meshgrid(*[lo2[i]+np.arange(n2[i])*d2 for i in range(3)],indexing='ij'),-1);V2,T2,_,_=measure.marching_cubes(f(g).reshape(n2),0,spacing=(d2,)*3);S.mesh('nose',w(V2+lo2),T2,S.mat('nose',(.010,.009,.010),.30,spec=.7,coat=.35,bump=weave(140,.006)))
    # eyes: amber, with dark rims
    s.E=w(np.array([[sd,1,1]*EYE for sd in(1,-1)]));s.ER=ER;ball=S.mat('eye',(.30,.17,.045),.22,sub=.1,spec=.3);p.balls=[S.mesh('eye',*orb(e,ER*.98,48),ball) for e in s.E];lid=S.mat('lid',(.022,.016,.013),.6);lids=[S.mesh('lid',*orb(e,ER*1.06,40),lid) for e in s.E]
    for l in lids:l.hide_render=True
    def close():
        for l in lids:l.hide_render=False
    p.close=close
    for sd in(1,-1):
        # lids: two rims of dark skin around the ball, drawn out towards the ears
        t=np.linspace(0,2*np.pi,72,endpoint=False);e=np.array([sd,1,1])*EYE;fw=nz(np.array([sd*.40,.02,1.]));x=nz(np.cross([0,1,0],fw));y=np.cross(fw,x);al=np.stack([np.cos(t)*.120,np.sin(t)*np.where(np.sin(t)>0,.074,.070)*np.abs(np.sin(t))**.15+.026*np.cos(t)*sd],1);ou=np.stack([np.cos(t)*.158,np.sin(t)*.118],1);rows=[]
        for k in np.linspace(0,1,10):
            rr=al*(1-k)+ou*k;rad=ER*(1.05+.05*np.sin(k*np.pi)+.02*(k==0));zz=np.sqrt(np.maximum(rad**2-(rr**2).sum(1),0))+.045*smooth(.0,1,k)*(np.sin(t)>0)*np.sin(t)-.02*k;rows.append(e+x*rr[:,:1]+y*rr[:,1:]+fw*zz[:,None])
        P,F,_=grid(np.array(rows),True);F,Mx=geo.subdiv(F,len(P));S.mesh('lids',w(np.asarray(Mx@P)),F,lid);P,F,_=grid(tube(np.r_[rows[0],rows[0][:1]],.0125,10),True);S.mesh('rim',w(P),F,lid)
        # ears: a cupped leaf
        u=np.linspace(0,1,30);v=np.linspace(-1,1,21);base=np.array([sd*.42,.54,-.20]);tip=np.array([sd*.70,1.32,-.24]);ax=tip-base;side=nz(np.array([sd*.80,-.05,.62]));fr=nz(np.cross(side,ax)*sd);fr=fr*np.sign(fr[2]);wd=.285*np.sin(np.clip(u*.92+.10,0,1)*np.pi)**.62*(1-u**5);E_=base+ax*u[:,None,None]+side*(wd[:,None]*v)[...,None]-fr*(.20*wd[:,None]/.285*(1-v**2))[...,None];P,F,_=grid(E_);S.mesh('ear',w(np.concatenate([P,P-fr*.03])),np.concatenate([F,F[:,::-1]+len(P)]),S.mat('earskin',(.040,.028,.024),.7,sub=.2,radius=(.05,.02,.012)))
        m=int(5200*K);a=R.random(m)**.8*.97;b=R.uniform(-1,1,m);W=np.interp(a,u,wd);root=base+ax*a[:,None]+side*(W*b)[:,None]-fr*(.20*W/.285*(1-b*b)+.03)[:,None];nn=nz(-fr+side*(b*.9)[:,None]);t=np.linspace(0,1,9);di=nz(ax+side*(b*.35)[:,None]);G=root[:,None]+(nn[:,None]*(np.sin(t*1.5)*.35)[None,:,None]+di[:,None]*t[None,:,None])*(.13*R.uniform(.7,1.2,(m,1)))[...,None];G=np.where(True,G,G);ears=G
        m2=int(4200*K);a=R.random(m2)*.85;b=R.uniform(-1,1,m2);b=np.sign(b)*np.abs(b)**.6;W=np.interp(a,u,wd);root=base+ax*a[:,None]+side*(W*b)[:,None]-fr*(.20*W/.285*(1-b*b))[:,None];di=nz(fr*.55-side*(b*.75)[:,None]+nz(ax)*.45);G2=root[:,None]+di[:,None]*(t[None,:,None]*(.36*(.42+.58*np.abs(b))*R.uniform(.6,1.1,m2))[:,None,None]);G2=wave(G2,R,.012,4)
        fh=S.mats.setdefault('fur',S.hairmat('fur',(.1,.06,.03),.34,.45,.0,attr='tint'));dk=np.array([.060,.043,.030]);S.hair('ear',w(ears),.0030*(1-.75*t**2)*np.ones((len(ears),1)),fh,dye(R,len(ears),dk,.35,(.17,.12,.08),.15));S.hair('tuft',w(G2),.0026*(1-.75*t**2)*np.ones((m2,1)),fh,dye(R,m2,(.33,.27,.20),.30,(.05,.04,.03),.2))
    # teeth that show a little
    ivory=S.mat('ivory',(.62,.55,.40),.25,sub=.15,spec=.6)
    for sd in(1,-1):
        for z,l,r_,up in((1.40+M,.225,.034,-1),(1.20+M,.07,.024,-1),(1.06+M,.06,.026,-1),(1.475+M,.15,.026,1)):
            x=.155 if up<0 else .105;t=np.linspace(0,1,12);o=np.array([sd*(x+.02*(1.4+M-z)),-.335 if up<0 else -.40,z]);P,F,_=grid(tube(o+np.stack([sd*.02*t,up*l*t,-.05*t*t],1),r_*(1-t**1.6*.96),12),True);S.mesh('tooth',w(P),F,ivory)
    say('head')
    # ---------- fur: short on the muzzle, long on the cheeks and the neck ----------
    c=V[T].mean(1);ar=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1);q=np.c_[np.abs(c[:,0]),c[:,1:]];bad=eyelid(q,1.10)|(egg(q,(0,-.07,1.655+M),(.172,.118,.130))<.03)|(c[:,1]<-2.0);ls=(np.abs(skull(c)-jaw(c))<.028)&(c[:,2]>.35)&(c[:,1]<-.25)
    dens=ar*(1+.9*smooth(.2,.9,c[:,2]))*(~bad)*(1-.85*ls);n=int(105000*K);k=R.choice(len(T),n,p=dens/dens.sum());u=R.random((n,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);m=lambda a:a[T[k,0]]*(1-u[:,:1]-u[:,1:])+a[T[k,1]]*u[:,:1]+a[T[k,2]]*u[:,1:];P=m(V);NN=nz(m(N));X=np.abs(P[:,0]);Y=P[:,1];Z=P[:,2];sg=np.sign(P[:,0])
    mz=smooth(.38,.95,Z);ck=np.exp(-((X-.55)/.35)**2-((Y+.35)/.40)**2)*smooth(.55,.15,Z);nk=smooth(-.45,-1.0,Y)*(1-mz);L=.13+.20*ck*1.6+.42*nk+.10*smooth(.1,-.6,Z);L=L*(1-mz)+(.050+.05*smooth(1.45,.7,Z))*mz;L*=1-.55*np.exp(-((np.linalg.norm(np.c_[X,Y,Z]-EYE,axis=1)-.2)/.10)**2)
    # the way it lies: from the nose back over the head, down over the cheeks and the neck
    fl=np.stack([sg*(.25+.9*ck),-.10-1.15*nk-.75*ck-.25*mz*smooth(.05,.25,X)+.25*np.exp(-((Y-.35)/.3)**2)*mz,-1.+.75*nk+.30*ck],1);fl=fl-NN*(fl*NN).sum(1,keepdims=True);fl=nz(fl+R.normal(0,.10,(n,3)));t=np.linspace(0,1,10);rise=(.55+.35*nk+.25*ck)*(1-.25*mz);G=P[:,None]+(NN[:,None]*((np.sin(t*1.45)*.62)[None]*rise[:,None])[...,None]+fl[:,None]*(t**1.05)[None,:,None]+np.array([0,-1,0])*((t*t)[None]*(.30*nk+.12*ck)[:,None])[...,None])*(L*R.uniform(.65,1.12,n))[:,None,None]
    G,_=clump(G,R,int(5200*max(K,.5)),.42,.15);G=wave(G,R,.010,4)
    top=np.array([.040,.030,.024]);mid=np.array([.150,.085,.046]);pale=np.array([.47,.365,.25]);dark=smooth(.05,.45,Y)*(1-.55*mz)+.75*np.exp(-(X/.10)**2)*smooth(-.1,.1,Y)+.35*nk*smooth(0,-.5,Z);pl=np.clip(smooth(.05,-.22,Y)*mz*1.1+.85*ck*smooth(-.1,-.35,Y)+.9*nk*smooth(-.45,.1,Z)+.8*np.exp(-((np.linalg.norm(np.c_[X-.02,Y,Z]-EYE-[-.05,.19,-.03],axis=1))/.10)**2),0,1);C=mid*(1-dark[:,None].clip(0,1))+top*dark[:,None].clip(0,1);C=C*(1-pl[:,None])+pale*pl[:,None]
    st=np.exp(-((np.abs(X-(.20+.28*smooth(1.1,.45,Z)))/.07))**2)*smooth(.55,.8,Z)*smooth(-.2,.0,Y);C*=(1-.55*st)[:,None];C=C*np.exp(R.normal(0,.34,(n,1)));bl=R.random(n)<.16;C[bl]*=.35;wh=R.random(n)<.07;C[wh]=C[wh]*.4+np.array([.45,.40,.33])*.6;S.hair('fur',w(G),(.0025+.0011*(nk+ck*.5)*(1-mz))[:,None]*(1-.78*t**2.2),fh,np.clip(C,.004,.9))
    m=120;root=np.stack([np.where(R.random(m)<.5,1,-1)*R.uniform(.12,.19,m),R.uniform(-.30,-.16,m),R.uniform(1.15,1.48,m)],1);t=np.linspace(0,1,12);di=nz(np.stack([np.sign(root[:,0])*1.,-.22+0*root[:,0],-.25+0*root[:,0]],1)+R.normal(0,.14,(m,3)));G=root[:,None]+di[:,None]*(t[None,:,None]*R.uniform(.28,.62,(m,1,1)))+np.array([0,-1,0])*((t**2)[None]*R.uniform(.03,.16,(m,1)))[...,None];S.hair('whisker',w(G[:36]),.0030*(1-.8*t),S.hairmat('wh',(.35,.31,.26),.3),None);say('fur')
    # ---------- dressed for dinner ----------
    b=Body(s);ny=s.piv[3][1];vel=S.mat('velvet',(.050,.030,.020),.85,sheen=1.,sheenc=(.75,.50,.32),bump=weave(80,.006));sat=S.mat('satin',(.012,.010,.010),.50,spec=.35,sheen=.5,bump=weave(260,.0010));shirt=S.mat('shirt',(.52,.49,.43),.7,sub=.1,sheen=.2,bump=weave(120,.004));wine=S.mat('wine',(.095,.010,.016),.45,sheen=.5,sheenc=(1,.4,.4),bump=weave(200,.0015));blk=S.mat('bow',(.008,.007,.009),.38,sheen=.5,bump=weave(260,.0010));gold=S.mat('gold',(.80,.52,.20),.25,1.)
    P,F=b.shell(lambda P:(P[:,1]<ny+.4)&(P[:,1]>ny-4.8)&(P[:,2]>-.6)&(np.abs(P[:,0])<1.9),.10,2,None,calm=60);full=BVHTree.FromPolygons([Vector(x) for x in P],[list(map(int,f)) for f in F])
    def on(x,y,off):
        """on the chest; above the shoulder line it goes over the shoulder to the back"""
        for k in range(60):
            h=full.ray_cast(Vector([x,y-.02*k,6.]),Vector([0,0,-1]))
            if h[0] is not None:return np.array([x,y-.013*k,h[0][2]+off*(1-k/90)-.016*k])
        return np.array([x,y,off])
    def patch(f,n,m,off,mat,thick=.05,calm=4,name='patch'):
        """a piece of cloth on the chest: f(u,v) gives x and y, off(u,v) how far it lies from the shirt"""
        g=np.array([[on(*f(a,c),off(a,c)) for a in np.linspace(0,1,n)] for c in np.linspace(0,1,m)])
        for _ in range(calm):g[1:-1,1:-1]=(g[:-2,1:-1]+g[2:,1:-1]+g[1:-1,:-2]+g[1:-1,2:])/4
        P,F,_=grid(np.concatenate([g,g[::-1]-[0,0,thick]]));F,Mx=geo.subdiv(F,len(P));S.mesh(name,s.drape(np.asarray(Mx@P)),F,mat)
    patch(lambda a,c:((a*2-1)*.95,ny+.25-3.6*c),60,50,lambda a,c:.02+.010*np.abs(np.sin(a*46))*(np.abs(a*2-1)<.62),shirt,name='shirt')
    for sd in(1,-1):patch(lambda a,c:(sd*(-.03*(sd>0)+(1.12-1.08*min(1,c*1.55))*(1-a)+1.35*a),ny-.25-3.2*c),22,40,lambda a,c:.075+.01*(sd>0),wine,name='vest')
    P,F=b.shell(lambda P:(P[:,1]<ny+.30)&(P[:,1]>ny-5.2)&((np.abs(P[:,0])>1.05)|(P[:,2]<0)),.28,3,lambda P,N:.07*(fbm(P*[1,.7,1],1.2,3,9)-.5),calm=40);S.mesh('coat',s.drape(P),F,vel)
    for sd in(1,-1):
        patch(lambda a,c:(sd*((.92-.50*min(1,c*1.25))*(1-a)+(.95+.85*smooth(0,.30,c))*a),ny-.05-3.4*c),20,40,lambda a,c:.17+.03*np.sin(c*9+a*4)*.6,vel,name='front')
        patch(lambda a,c:(sd*(.88-.44*a+(.30*(1-a)**4+.70*np.sin(np.clip(a*1.05+.02,0,1)*np.pi)**.8)*c),ny+.50-3.0*a+.20*c*a*(1-a)),30,14,lambda a,c:.235+.085*np.sin(c*np.pi)**.7+.02*(1-c),sat,name='lapel')
    u=np.linspace(.30,2*np.pi-.30,110);bb=b.ring(s.piv[3]+[0,-.02,0],nz(np.array([0,1,-.12])),110,u);rows=[]
    for v,(o,y) in enumerate([(.30,-.18),(.31,.10),(.33,.36),(.345,.50),(.36,.50),(.36,.10),(.35,-.18)]):d_=nz((bb-bb.mean(0))*[1,0,1]);sk_=1-.62*smooth(.62,1.15,np.minimum(u,2*np.pi-u))[:,None];rows.append(bb+d_*o*sk_+np.stack([0*u,y*(.72+.28*smooth(.3,1.3,np.minimum(u,2*np.pi-u))),0*u],1))
    P,F,_=grid(np.array(rows));F,Mx=geo.subdiv(F,len(P));S.mesh('boord',s.drape(np.asarray(Mx@P)),F,shirt)
    for sd in(1,-1):
        # the wings of the collar, and the bow
        a=b.ring(s.piv[3]+[0,-.02,0],nz(np.array([0,1,-.12])),2,[sd*.34,sd*.95]);f0=a[0]+nz((a[0]-bb.mean(0))*[1,0,1])*.36+[0,.35,0];g=np.array([[f0+np.array([sd*(.36*i*(1-j)+.10*j),.02-.36*j+.04*i,.05+.10*j*(1-i)+.05*i*(1-i)]) for i in np.linspace(0,1,8)] for j in np.linspace(0,1,8)]);P,F,_=grid(np.concatenate([g,g[::-1]-[0,0,.02]]));S.mesh('wing',s.drape(P),F,shirt)
        kn=b.ring(s.piv[3]+[0,-.02,0],nz(np.array([0,1,-.12])),1,[0.])[0]+[0,.02,.46];u_=np.linspace(0,1,24);v_=np.linspace(-1,1,13);g=np.array([[kn+np.array([sd*(.05+.72*i),(.10+.26*np.sin(i*2.1)**1.3)*j-.05*i,.05+.14*np.sin(i*3.0)*(1-.5*j*j)+.035*np.sin(j*9+i*4)*np.exp(-i*4)]) for j in v_] for i in u_]);P,F,_=grid(np.concatenate([g,g[::-1]-[0,0,.10]]));F,Mx=geo.subdiv(F,len(P));S.mesh('bow',s.drape(np.asarray(Mx@P)),F,blk)
    P,F=orb([0,0,0],1,30);S.mesh('knot',s.drape(P*[.12,.14,.13]+kn+[0,0,.06]),F,blk)
    for i in range(3):q=on(0,ny-.95-.5*i,.055);P,F=orb([0,0,0],1,20);S.mesh('stud',s.drape(P*[.045,.045,.03]+q),F,gold)
    say('clothes');p.hang((-.05,-.28,0),key=1250,fill=100,rim=640,side=-1,low=5.5);return p
