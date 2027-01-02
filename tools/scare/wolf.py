"""The werewolf comes for you: an open mouth full of teeth, real fur, wet eyes. fang.py (The Family Portraits) is his good side."""
import sys,os;sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),d) for d in('.','../family')]
from fang import *
H=np.array([0,-.24,.02]) # where the jaw turns
def turnx(P,a,o=H):c,s=np.cos(a),np.sin(a);q=np.asarray(P,float)-o;return np.stack([q[...,0],q[...,1]*c-q[...,2]*s,q[...,1]*s+q[...,2]*c],-1)+o
def body(open_,snarl):
    """the head with the mouth open: how far inside a point is. The lower jaw turns down, and both jaws are hollow"""
    def upper(P):
        q=P.copy();q[...,0]=np.abs(q[...,0]);d=skull(q)
        # the lip is pulled up over the teeth, and the nose wrinkles
        z=q[...,2];lift=snarl*np.exp(-((z-1.28)/.34)**2)*smooth(.02,-.34,q[...,1])*smooth(.04,.16,q[...,0]);d=d+.085*lift
        wr=snarl*np.exp(-((z-1.05)/.30)**2)*smooth(.34,.05,np.abs(q[...,0]-.02))*smooth(-.16,.05,q[...,1]);d=d-.020*wr*np.sin(z*26+q[...,0]*7)
        # the roof of the mouth
        return smax(d,-bone(q,(0,-.50,.15),(0,-.455,1.44+M),.285,.165,(1,1.15,1)),.05)
    def lower(P):
        q=turnx(P,-open_);q[...,0]=np.abs(q[...,0]);return smax(jaw(q),-bone(q,(0,-.27,.25),(0,-.30,1.33+M),.215,.105,(1,1.1,1)),.05)
    def all_(P):
        z=P[...,2];k=.05+.30*smooth(.62,.10,z);return smin(smin(upper(P),lower(P),k),bone(P,(0,-.25,-.50),(0,-1.75,-1.35),.74,1.10),.5)
    return upper,lower,all_
def fang(x,y,z,l,r,up,lean=0.,back=.05):
    """one tooth, from the gum down (up = -1) or up (+1), a little curved"""
    from dress import tube;t=np.linspace(0,1,14);return grid(tube(np.array([x,y,z])+np.stack([lean*t,up*l*t,-back*t*t],1),r*(1-t**1.7*.97)*(1+.15*np.exp(-(t/.2)**2)),14),True)[:2]
def molar(x,y,z,w,h,up):
    """a tooth that cuts: three points in a row"""
    u=np.linspace(-1,1,25);top=h*(.16+.84*np.exp(-(u/.40)**2)+.30*np.exp(-((np.abs(u)-.72)/.16)**2));rows=[];a=np.linspace(0,2*np.pi,20,endpoint=False)
    P=[];n=len(u)
    for v in np.linspace(0,1,8):P.append(np.stack([x+0*u,y+up*top*v,z+u*w],1)+np.stack([(1-v**2)*.045*np.ones(n),0*u,0*u],1))
    for v in np.linspace(1,0,8):P.append(np.stack([x+0*u,y+up*top*v,z+u*w],1)-np.stack([(1-v**2)*.045*np.ones(n),0*u,0*u],1))
    return grid(np.array(P))[:2]
def shine(m,k):
    """eyes that give a little light of their own"""
    t=m.node_tree;i=t.nodes['Principled BSDF'].inputs;a=next(n for n in t.nodes if n.type=='ATTRIBUTE');t.links.new(a.outputs['Color'],i['Emission Color']);i['Emission Strength'].default_value=k;return m
def build(S,R,open_=.7,snarl=1.,K=1.,ears=.25,fine=.032,cam=(0,-.5,6)):
    """everything in the space of his own head: the middle of the skull is 0, he looks along z"""
    upper,lower,whole_=body(open_,snarl);w=lambda q:np.asarray(q,float)
    lo,hi=np.array([-1.35,-2.6,-2.1]),np.array([1.35,1.2,2.2]);n=np.ceil((hi-lo)/fine).astype(int)+1;g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*fine for i in range(3)],indexing='ij'),-1);V,T,_,_=measure.marching_cubes(whole_(g),0,spacing=(fine,)*3);V=V+lo;e=.004;N=nz(np.stack([whole_(V+np.eye(3)[i]*e)-whole_(V-np.eye(3)[i]*e) for i in range(3)],-1));T=T[:,::-1] if (np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])*N[T[:,0]]).sum(1).mean()<0 else T
    X=np.abs(V[:,0]);Q=np.c_[X,V[:,1:]];J=turnx(V,-open_);J[:,0]=np.abs(J[:,0])
    # inside the mouth: wet, dark red, black lips around it
    iu=bone(Q,(0,-.50,.15),(0,-.455,1.44+M),.285,.165,(1,1.15,1));il=bone(J,(0,-.27,.25),(0,-.30,1.33+M),.215,.105,(1,1.1,1));inn=np.minimum(iu,il);between=(V[:,2]>.02)&(V[:,1]<-.30)&(J[:,1]>-.42);mouth=smooth(.050,.012,inn)*between;lip=smooth(.11,.05,inn)*(1-mouth)*(V[:,2]>.25)*((V[:,1]<-.18)|(J[:,1]>-.55))
    nose=egg(Q,(0,-.085,1.655+M),(.165,.118,.125))<.014;rim=np.exp(-((np.linalg.norm(Q-EYE,axis=1)-.175)/.035)**2);deep=smooth(1.35,.15,V[:,2])
    col=np.where(nose[:,None],[.010,.009,.010],np.array([.055,.040,.032]))*(.8+.5*fbm(V,6,3,3))[:,None];k=(rim)[:,None];col=col*(1-k)+np.array([.012,.009,.009])*k;k=lip[:,None];col=col*(1-k)+np.array([.014,.010,.011])*k;red=np.array([.36,.085,.080])*(1-.86*deep[:,None])*(.75+.5*fbm(V,8,3,5))[:,None]*(1-.25*np.maximum(0,np.sin(V[:,2:]*38))*(iu<il)[:,None]);k=mouth[:,None];col=col*(1-k)+red*k
    S.mesh('skin',w(V),T,S.mat('hide',(.05,.04,.03),.45,spec=.5,attr='col',bump=weave(60,.01)));wet=mouth[T].mean(1)>.5;q,i=geo.compact(T[wet]);S.mesh('wet',w(V[i]+N[i]*.004),q,S.mat('wet',(.3,.06,.06),.16,sub=.25,radius=(.06,.015,.01),spec=.7,attr='col',coat=.6,bump=weave(26,.02)),col=col[i]*1.15)
    S.sc.objects['skin'].data  # the colour of the hide
    a=S.sc.objects['skin'].data.attributes.new('col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([col,np.ones((len(V),1))],1).astype(np.float32).ravel())
    # the nose: wet leather with two nostrils
    def f(P):
        q=P.reshape(-1,3).copy();q[:,0]=np.abs(q[:,0]);return smax(smin(egg(q,(0,-.070,1.655+M),(.172,.118,.130)),egg(q,(.085,-.090,1.69+M),(.080,.075,.085)),.04),-egg(q,(.090,-.098,1.775+M),(.038,.032,.065)),.02).reshape(P.shape[:-1])
    d2=.012;lo2=np.array([-.24,-.25,1.45+M]);n2=np.array([41,33,30]);g=np.stack(np.meshgrid(*[lo2[i]+np.arange(n2[i])*d2 for i in range(3)],indexing='ij'),-1);a,b,_,_=measure.marching_cubes(f(g),0,spacing=(d2,)*3);S.mesh('nose',w(a+lo2),b[:,::-1],S.mat('leather',(.012,.010,.011),.22,spec=.7,coat=.5,bump=weave(70,.012)))
    # teeth
    ivory=S.mat('ivory',(.70,.60,.42),.18,sub=.25,radius=(.03,.02,.01),spec=.7,coat=.4);add=lambda q,low:S.mesh('tooth',w(turnx(q[0],open_) if low else q[0]),q[1],ivory)
    for sd in(1,-1):
        add(fang(sd*.158,-.345+.03*snarl,1.50+M,.34,.050,-1,sd*.03,.10),0);add(fang(sd*.128,-.345,1.50+M,.30,.044,1,sd*.045,.08),1)
        for i,(x,l) in enumerate([(.030,.085),(.078,.095),(.118,.125)]):add(fang(sd*x,-.325,1.685+M-.05*i*i*.5,l,.024,-1,0,.02),0);add(fang(sd*x*.86,-.375,1.575+M-.03*i*i*.5,l*.8,.020,1,0,.0),1)
        for z,ww,hh in((1.30,.060,.085),(1.14,.075,.115),(.96,.090,.140),(.76,.120,.185),(.54,.105,.11)):
            x=np.interp(z,[.5,1.5],[.285,.175]);add(molar(sd*x,-.335,z+M*.8,ww,hh,-1),0)
        for z,ww,hh in((1.22,.055,.080),(1.06,.070,.110),(.88,.085,.130),(.68,.115,.165),(.47,.095,.10)):
            x=np.interp(z,[.4,1.5],[.235,.135]);add(molar(sd*x,-.335,z+M*.8,ww,hh,1),1)
    # the tongue: lies in the jaw and lifts at the tip
    u=np.linspace(-1,1,25);v=np.linspace(0,1,44);wid=(.155*np.sin(np.clip(v*.93+.07,0,1)**.6*np.pi)**.45)[:,None];z=.30+1.12*v;yy=-.335+.10*np.sin(v*2.6)+.16*smooth(.6,1.,v)*open_+.02*np.sin(v*9);G=np.stack([u*wid,yy[:,None]-.050*(u**2)+.0*u-.035*np.exp(-(u/.12)**2),z[:,None]*np.ones(25)],-1);G2=G[::-1].copy();G2[...,1]-=.075*(1-u**2);P,F,_=grid(np.concatenate([G,G2]));F,Mx=geo.subdiv(F,len(P));P=np.asarray(Mx@P);S.mesh('tongue',w(turnx(P,open_)),F,S.mat('tongue',(.42,.10,.095),.20,sub=.5,radius=(.08,.02,.012),spec=.6,coat=.7,bump=weave(34,.03)))
    # threads of spit between the teeth
    m=9;t=np.linspace(0,1,16);a=np.stack([R.choice([1,-1],m)*R.uniform(.12,.27,m),np.full(m,-.50),R.uniform(.75,1.55,m)+M],1);b=turnx(np.stack([a[:,0]*.85,np.full(m,-.20),a[:,2]-R.uniform(0,.12,m)],1),open_);G=a[:,None]*(1-t[None,:,None])+b[:,None]*t[None,:,None];G[...,1]-=.10*np.sin(t*np.pi)*R.uniform(0,1,(m,1));S.hair('spit',w(G),.0055*(1-.72*np.sin(t*np.pi)),S.mat('spit',(.9,.9,.9),.05,trans=.9,spec=.8))
    # eyes that shine
    ball=shine(S.mat('eye',(.30,.17,.045),.10,sub=.0,spec=.8,attr='col',coat=1.),.9);lid=S.mat('lid',(.022,.016,.013),.5)
    for sd in(1,-1):
        e=EYE*[sd,1,1];P,F=orb([0,0,0],1,72);look=nz(nz(np.asarray(cam,float)-e)*.75+nz(np.array([sd*.40,.02,1.]))*.25);c=np.degrees(np.arccos(np.clip(P@look,-1,1)));pt=np.array([.0035,.003,.003]);ir=np.array([.95,.46,.07])*(.45+.75*smooth(6,24,c))[:,None]*(.75+.5*noise(np.c_[np.arctan2(P[:,0],P[:,1])*6,c*.1,0*c],1.,4))[:,None];ring=smooth(30,35,c)[:,None];cc=np.where((c<7.5)[:,None],pt,ir)*(1-ring)+np.array([.05,.030,.018])*ring;S.mesh('eye',w(P*ER*.98+e),F,ball,col=cc)
        t=np.linspace(0,2*np.pi,72,endpoint=False);fw=nz(np.array([sd*.40,.02,1.]));x=nz(np.cross([0,1,0],fw));y=np.cross(fw,x);an=.030*snarl*np.cos(t)*-1;al=np.stack([np.cos(t)*.120,np.sin(t)*np.where(np.sin(t)>0,.060,.066)*np.abs(np.sin(t))**.15+(.040)*np.cos(t)*sd],1);ou=np.stack([np.cos(t)*.158,np.sin(t)*.118],1);rows=[]
        for k in np.linspace(0,1,10):rr=al*(1-k)+ou*k;rad=ER*(1.05+.05*np.sin(k*np.pi)+.02*(k==0));zz=np.sqrt(np.maximum(rad**2-(rr**2).sum(1),0))+.060*smooth(.0,1,k)*(np.sin(t)>0)*np.sin(t)-.02*k;rows.append(e+x*rr[:,:1]+y*rr[:,1:]+fw*zz[:,None])
        P,F,_=grid(np.array(rows),True);F,Mx=geo.subdiv(F,len(P));S.mesh('lids',w(np.asarray(Mx@P)),F,lid);P,F,_=grid(tube(np.r_[rows[0],rows[0][:1]],.0125,10),True);S.mesh('rim',w(P),F,lid)
    # ears, laid back
    fh=S.hairmat('fur',(.1,.06,.03),.34,.45,.0,attr='tint');er=rotX(-.75*ears);t=np.linspace(0,1,9)
    for sd in(1,-1):
        u=np.linspace(0,1,30);v=np.linspace(-1,1,21);base=np.array([sd*.43,.50,-.16]);tip=np.array([sd*(.72+.12*ears),1.50,-.20]);ax=(tip-base)@er.T;side=nz(np.array([sd*.80,-.05,.62]));fr=nz(np.cross(side,ax)*sd);fr=fr*np.sign(fr[2]+1e-6) if abs(fr[2])>.2 else fr*np.sign(fr[1]);wd=.330*np.sin(np.clip(u*.80+.20,0,1)*np.pi)**.75*(1-u**4);E_=base+ax*u[:,None,None]+side*(wd[:,None]*v)[...,None]-fr*(.20*wd[:,None]/.33*(1-v**2))[...,None];P,F,_=grid(np.concatenate([E_,E_[::-1]-fr*.03]));F,Mx=geo.subdiv(F,len(P));S.mesh('ear',w(np.asarray(Mx@P)),F,S.mat('earskin',(.060,.030,.024),.6,sub=.2))
        m=int(5200*K);a=R.random(m)**.8*.97;b=R.uniform(-1,1,m);W=np.interp(a,u,wd);root=base+ax*a[:,None]+side*(W*b)[:,None]-fr*(.20*W/.33*(1-b*b)+.03)[:,None];nn=nz(-fr+side*(b*.9)[:,None]);di=nz(ax+side*(b*.35)[:,None]);G=root[:,None]+(nn[:,None]*(np.sin(t*1.5)*.35)[None,:,None]+di[:,None]*t[None,:,None])*(.13*R.uniform(.7,1.2,(m,1)))[...,None];dk=np.array([.060,.043,.030]);S.hair('ear',w(G),.0030*(1-.75*t**2)*np.ones((m,1)),fh,dye(R,m,dk,.35,(.17,.12,.08),.15))
        m2=int(4200*K);a=R.random(m2)*.85;b=R.uniform(-1,1,m2);b=np.sign(b)*np.abs(b)**.6;W=np.interp(a,u,wd);root=base+ax*a[:,None]+side*(W*b)[:,None]-fr*(.20*W/.33*(1-b*b))[:,None];di=nz(fr*.55-side*(b*.75)[:,None]+nz(ax)*.45);G=root[:,None]+di[:,None]*(t[None,:,None]*(.36*(.42+.58*np.abs(b))*R.uniform(.6,1.1,m2))[:,None,None]);S.hair('tuft',w(wave(G,R,.012,4)),.0026*(1-.75*t**2)*np.ones((m2,1)),fh,dye(R,m2,(.33,.27,.20),.30,(.05,.04,.03),.2))
    # ---------- fur: short on the muzzle, long on the cheeks and the neck ----------
    c=V[T].mean(1);ar=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1);q=np.c_[np.abs(c[:,0]),c[:,1:]];bad=eyelid(q,1.10)|(egg(q,(0,-.07,1.655+M),(.172,.118,.130))<.03)|(c[:,1]<-2.45)|((mouth+lip)[T].mean(1)>.35)
    dens=ar*(1+.9*smooth(.2,.9,c[:,2]))*(~bad);n=int(120000*K);k=R.choice(len(T),n,p=dens/dens.sum());u=R.random((n,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);m=lambda a:a[T[k,0]]*(1-u[:,:1]-u[:,1:])+a[T[k,1]]*u[:,:1]+a[T[k,2]]*u[:,1:];P=m(V);NN=nz(m(N));inj=m((J[:,1:2]>-.95)*1.*(lower(V)<upper(V))[:,None])[:,0]>.5;PJ=P.copy();PJ[inj]=turnx(P[inj],-open_);X=np.abs(P[:,0]);Y=PJ[:,1];Z=PJ[:,2];sg=np.sign(P[:,0])
    mz=smooth(.38,.95,Z);ck=np.exp(-((X-.55)/.35)**2-((Y+.35)/.40)**2)*smooth(.55,.15,Z);nk=smooth(-.45,-1.0,P[:,1])*(1-mz);nk=np.maximum(nk,smooth(-.55,-1.0,P[:,2]));L=.13+.20*ck*1.6+.50*nk+.10*smooth(.1,-.6,Z);L=L*(1-mz)+(.050+.05*smooth(1.45,.7,Z))*mz;L*=1-.55*np.exp(-((np.linalg.norm(np.c_[X,Y,Z]-EYE,axis=1)-.2)/.10)**2)
    fl=np.stack([sg*(.25+.9*ck),-.10-1.15*nk-.75*ck-.25*mz*smooth(.05,.25,X)+.25*np.exp(-((Y-.35)/.3)**2)*mz,-1.+.75*nk*(P[:,2]>-.6)+.30*ck],1);fl[inj]=turnx(fl[inj],open_,np.zeros(3));fl=fl-NN*(fl*NN).sum(1,keepdims=True);fl=nz(fl+R.normal(0,.12,(n,3)));t=np.linspace(0,1,10);rise=(.60+.45*nk+.35*ck+.25*snarl*np.exp(-(X/.25)**2)*smooth(0,-.5,Z))*(1-.25*mz);G=P[:,None]+(NN[:,None]*((np.sin(t*1.45)*.62)[None]*rise[:,None])[...,None]+fl[:,None]*(t**1.05)[None,:,None]+np.array([0,-1,0])*((t*t)[None]*(.30*nk+.12*ck)[:,None])[...,None])*(L*R.uniform(.72,1.15,n))[:,None,None]
    G,_=clump(G,R,int(5200*max(K,.5)),.50,.15);G=wave(G,R,.010,4)
    top=np.array([.022,.018,.017]);mid=np.array([.070,.046,.031]);pale=np.array([.20,.165,.125]);dark=smooth(.05,.45,Y)*(1-.55*mz)+.75*np.exp(-(X/.10)**2)*smooth(-.1,.1,Y)+.35*nk*smooth(0,-.5,Z);pl=np.clip(smooth(.05,-.22,Y)*mz*1.1+.85*ck*smooth(-.1,-.35,Y)+.7*nk*smooth(-.45,.1,Z)+.8*np.exp(-((np.linalg.norm(np.c_[X-.02,Y,Z]-EYE-[-.05,.19,-.03],axis=1))/.10)**2),0,1);C=mid*(1-dark[:,None].clip(0,1))+top*dark[:,None].clip(0,1);C=C*(1-pl[:,None])+pale*pl[:,None]
    C=C*np.exp(R.normal(0,.36,(n,1)));bl=R.random(n)<.18;C[bl]*=.35;wh=R.random(n)<.06;C[wh]=C[wh]*.5+np.array([.30,.27,.23])*.5;S.hair('fur',w(G),(.0025+.0011*(nk+ck*.5)*(1-mz))[:,None]*(1-.78*t**2.2),fh,np.clip(C,.004,.9))
    m=90;root=np.stack([np.where(R.random(m)<.5,1,-1)*R.uniform(.14,.20,m),R.uniform(-.24,-.12,m),R.uniform(1.15,1.48,m)],1);t=np.linspace(0,1,12);di=nz(np.stack([np.sign(root[:,0])*1.,-.10+0*root[:,0],-.35+0*root[:,0]],1)+R.normal(0,.14,(m,3)));G=root[:,None]+di[:,None]*(t[None,:,None]*R.uniform(.28,.62,(m,1,1)))+np.array([0,-1,0])*((t**2)[None]*R.uniform(.03,.16,(m,1)))[...,None];S.hair('whisker',w(G),.0030*(1-.9*t),S.hairmat('whisk',(.25,.2,.16),.3,.4))
if __name__=='__main__':
    from PIL import Image;q=float(os.environ.get('Q','.25'));S=Studio(*(360,540,28) if q<1 else (720,1080,64));R=np.random.default_rng(7);a=float(sys.argv[2]) if len(sys.argv)>2 else .72
    at=np.array([1.1,.1,5.0]);build(S,R,a,1.,q,cam=at);S.camera(at,[0,-.42,.6],3.3,4.6);S.area([-4.5,-3.2,5.],[0,-.3,.6],330,2.2,(1,.80,.58));S.area([4.5,4.5,-3.],[0,0,0],420,2.5,(.60,.78,1));S.area([-4.,3.,-3.],[0,0,0],200,2.,(.7,.85,1));S.area([2.5,1.5,6],[0,-.2,.6],50,4,(.75,.85,1));S.sky((.3,.35,.45),.05);say('built')
    x=S.shoot();c=np.clip(x[...,:3],0,None);c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14)+(1-x[...,3:])*.02;Image.fromarray(np.uint8(np.clip(c,0,1)**(1/2.2)*255)).save(sys.argv[1]);say('shot')
