"""A dead hand, flat against the glass in front of your nose: palm towards you, long black nails, earth in every line."""
import sys,os;sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),d) for d in('.','../family')]
from family import *
from mourne import weave
import pose,people,skin
from pose import rot,frame
un=lambda v:np.asarray(v,float)/np.linalg.norm(v);rad=np.radians
V,T,F=people.person('male',.75,muscle='average',weight='min',extra={'armslegs/l-hand-fingers-length-incr':.8,'armslegs/l-hand-fingers-diameter-decr':.5})
r=pose.Rig(V);wr=r.head['wrist.L'];J0=np.array([[r.head[f'finger{k}-{j}.L'] for j in(1,2,3)]+[r.tail[f'finger{k}-3.L']] for k in range(1,6)])
h0=r.tail['metacarpal2.L']-wr;side_=r.tail['metacarpal1.L']-r.tail['metacarpal4.L'];p0=np.cross(h0,side_)
# which way the nail of the thumb looks: the thin side of the last bone
def _tn():
    tp,tb=J0[0,3],J0[0,2];near=[i for i in range(13380) if np.linalg.norm(V[i]-(tp*.55+tb*.45))<.17];c=V[near].mean(0);td=un(tp-tb);M=V[near]-c;M=M-np.outer(M@td,td);w,e=np.linalg.eigh(M.T@M);n=e[:,1];return n*np.sign(n@-(np.cross(np.cross(td,J0[1,0]-J0[0,0]),td)))
TN=_tn()
def solve(bend,splay=(0,0,0,0),thumb=(0,0,0,10,10),fd=(0,1,0),pn=(0,0,1),el=(.08,-1,-.12)):
    """bend: three angles for each of the four fingers; splay: how far they spread; thumb: a turn at its root, then two bends; fd, pn, el: where the hand, the palm and the elbow point"""
    FD,PN,EL=un(fd),un(pn),un(el);Rh=frame(FD,PN)@frame(h0,p0).T;f0=wr-r.head['lowerarm01.L'];Rf=frame(-EL,Rh@p0)@frame(f0,p0).T;Tw=Rh@Rf.T;q,an=pose.log(Tw);tw=an*(q@-EL);L={'lowerarm01.L':rot(-EL,tw*.25)@Rf,'lowerarm02.L':rot(-EL,tw*.45)};L['wrist.L']=Rh@(rot(-EL,tw*.70)@Rf).T;n=un(Rh@p0)
    for k in range(2,6):
        dr=un(Rh@(J0[k-1,1]-J0[k-1,0]));dr=un(dr-n*(dr@n));ax=np.cross(dr,n)
        for j in(1,2,3):
            q=rot(ax,rad(bend[k-2][j-1]));L[f'finger{k}-{j}.L']=rot(n,rad(splay[k-2]))@q if j==1 else q
    a=np.linalg.norm(thumb[:3]);Q=rot(np.array(thumb[:3],float),a) if a>1e-6 else np.eye(3);L['finger1-1.L']=Q;t0=Q@Rh;ta=t0@un(np.cross(un(J0[0,3]-J0[0,2]),TN));L['finger1-2.L']=rot(ta,rad(thumb[3]));L['finger1-3.L']=rot(ta,rad(thumb[4]));r.solve(L);return r
def build(S,R,o,K=1.):
    """o: bend, splay, thumb and where it points; glass = how hard it is pressed against the glass (0 = not)"""
    solve(o['bend'],o.get('splay',(0,0,0,0)),o.get('thumb',(0,0,0,10,10)),**{k:o[k] for k in('fd','pn','el') if k in o});P=r.skin(V);off=-r.P['wrist.L'];wri=np.zeros(3);elb=r.P['lowerarm01.L']+off;P=P+off;ax=un(elb-wri);along=(P-wri)@ax;hw=sum(r.M[:,r.id[b]] for b in r.names if b.endswith('.L') and (b.startswith('finger') or b.startswith('metacarpal') or b.startswith('wrist') or b.startswith('lowerarm')))
    L=[f for f,_ in F['body'] if all(i<13380 and hw[i]>.5 and along[i]<3.2 for i in f)];q=geo.quads(L);q,ids=geo.compact(q);HP,HV=P[ids],V[ids]
    for _ in range(4 if K>=1 else 3):q,A=geo.subdiv(q,len(HP));HP=np.asarray(A@HP);HV=np.asarray(A@HV)
    tr=geo.tris(q);N=geo.normals(HP,tr);h,C,Ro=skin.hand(HV,geo.normals(HV,tr),J0);f1=fbm(HV,2.1,4,7);f2=fbm(HV,7,3,9);h=h*1.9-.012*smooth(.55,.72,f1)*(f2)  # dried out: every line is deeper
    HP=HP+N*h[:,None]*1.;lum=(C@[.3,.6,.1])[:,None]/.28;tip=np.max([np.exp(-(np.linalg.norm(HV-J0[k,3],axis=1)/.19)**2) for k in range(5)],0);col=np.array([.37,.385,.325])*lum**1.25*(.72+.56*f1)[:,None];mix=lambda k,c:col*(1-np.clip(k,0,1)[:,None])+np.array(c)*np.clip(k,0,1)[:,None]
    col=mix(.60*smooth(.52,.70,f1),[.165,.120,.150]);col=mix(1.15*smooth(-.003,-.016,h)*(.4+f2),[.028,.020,.015]);col=mix(.75*smooth(.50,.68,fbm(HV,3.3,4,31))*smooth(.35,.6,f2),[.060,.042,.028]);col=mix(1.05*tip*(.5+.8*f2),[.040,.030,.032]);v=np.exp(-(np.abs(fbm(HV+.1*f2[:,None],2.4,2,131)-.5)/.022)**2);col=mix(.50*v,[.10,.105,.135]);sore=smooth(.24,.14,cells(HV,1.5,77)[0]+.14*(f2-.5))*smooth(.42,.55,noise(HV,1.2,78));col=mix(.85*sore,[.14,.018,.016])
    press=np.zeros(len(HP));g=o.get('glass',0)
    if g:
        # the glass: whatever wants to go through it becomes flat, and pale
        front=np.sort(HP[HP[:,1]>.1,2])[-max(20,len(HP)//60)];zg=front-.055*g;k=HP[:,2]>zg-.06;z=HP[k,2];HP[k,2]=zg-.06*np.exp(-(z-(zg-.06))/.06);press=smooth(.030,.010,zg-HP[:,2]);col=col*(1-.55*press[:,None])+np.array([.50,.50,.43])*.55*press[:,None]
    S.mesh('hand',HP,q,S.mat('dead',(.4,.4,.4),.42,sub=.22,radius=(.05,.025,.02),spec=.55,attr='col',coat=.25,bump=weave(44,.010)),col=np.clip(col,.003,1))
    # nails: long, split, and almost black
    nm=S.mat('nail',(.10,.085,.060),.24,sub=.1,spec=.6,coat=.5,bump=weave(60,.006));up=-un(p0)
    for k in range(5):
        tp,tb=J0[k,3],J0[k,2];a=un(tp-tb);nr=np.array([i for i in range(13380) if np.linalg.norm(V[i]-(tp*.62+tb*.38))<.13]);M=V[nr]-V[nr].mean(0);M=M-np.outer(M@a,a);w,e=np.linalg.eigh(M.T@M);n=TN if k==0 else e[:,1]*np.sign(e[:,1]@up);n=un(n-a*(n@a));c=np.cross(a,n);near=np.array([i for i in range(13380) if np.linalg.norm(V[i]-tp)<.16]);qn=V[near]-tp;far=(qn@a).max();wide=np.abs(qn@c).max();top=(qn@n).max();ln=(.19,.25,.28,.24,.20)[k]*o.get('nails',1.)
        u=np.linspace(-1,1,17);v=np.linspace(0,1,26);rows=[]
        for t in v:s_=far-.14+(.14+ln)*t;wd=wide*.80*(1-.75*smooth(.45,1.05,t))*(1+.0*t);rows.append(tp+a*s_+c[None]*(u*wd)[:,None]+n*(top*.96-.055*(u*wd/wide)**2*2.2-.10*max(0,t-.4)**2*2.-.0*t)[:,None] if False else tp+a*s_+np.outer(u*wd,c)+np.outer(top*.97-.10*(u**2)*(wd/wide)**2-.16*max(0,t-.35)**2+.004*np.sin(u*9+k),n))
        G=np.array(rows);P2,F2,_=grid(np.concatenate([G,G[::-1]-n*.014]));b=f'finger{k+1}-3.L';S.mesh('nail',np.array([r.at(b,x) for x in P2])+off,F2,nm)
    return P
POSE=dict(slap=dict(bend=[(-6,4,2),(-8,3,2),(-7,4,2),(-4,6,4)],splay=(15,4,-7,-19),thumb=(0,-.10,-.42,6,4),glass=1.),reach=dict(bend=[(14,44,34),(8,40,34),(12,44,36),(20,50,38)],splay=(12,3,-6,-16),thumb=(.2,-.2,-.25,24,30),fd=(0,.86,.50),pn=(0,-.50,.86)),drag=dict(bend=[(-12,26,40),(-14,22,38),(-12,28,42),(-8,34,44)],splay=(13,4,-6,-17),thumb=(0,-.05,-.35,14,26),glass=.6))
if __name__=='__main__':
    from PIL import Image;q=float(os.environ.get('Q','.3'));S=Studio(*(360,540,28) if q<1 else (720,1080,64));R=np.random.default_rng(7);k=sys.argv[2] if len(sys.argv)>2 else 'slap'
    build(S,R,POSE[k],q);say('built');c=np.array([0,.55,0]);S.camera(c+[0,0,9.],c,4.4,9.)
    S.area(c+[-4.5,-4.2,6.],c,330,2.2,(1,.86,.68));S.area(c+[4.5,4.,-4.],c,420,2.5,(.60,.78,1));S.area(c+[-4.,3.,-4.],c,200,2.,(.7,.85,1));S.area(c+[2.5,1.5,8],c,50,4,(.75,.85,1));S.sky((.3,.35,.45),.05)
    x=S.shoot();c=np.clip(x[...,:3],0,None);c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14)+(1-x[...,3:])*.02;Image.fromarray(np.uint8(np.clip(c,0,1)**(1/2.2)*255)).save(sys.argv[1]);say('shot')
