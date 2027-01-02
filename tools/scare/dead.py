"""The dead woman: long wet hair, eyes without colour, and a mouth that opens much too far."""
import sys,os;sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),d) for d in('.','../family')]
from family import *
from mourne import weave
from wolf import shine
FACE={'head/head-oval':.6,'head/head-fat-decr':.9,**both('cheek/*-cheek-bones-incr',.7),**both('cheek/*-cheek-volume-decr',.9),**both('cheek/*-cheek-inner-decr',.6),'nose/nose-scale-horiz-decr':.3,'nose/nose-width2-decr':.3,'mouth/mouth-upperlip-volume-decr':.4,'mouth/mouth-lowerlip-volume-decr':.4,'chin/chin-width-decr':.4,**both('eyes/*-eye-scale-incr',.55),**both('eyes/*-eye-bag-incr',.6),'neck/neck-scale-vert-incr':.35,'neck/neck-scale-horiz-decr':.5}
SKIN=dict(tone=(.47,.485,.455),age=.34,blood=.0,mouth=.34,lips=((.075,.045,.060),.92),brow=((.03,.025,.025),.25,.6),socket=((.050,.030,.045),.94),liner=((.02,.01,.015),.85),veins=1.,caps=.35,spots=.45,dry=-.10)
LINE=[[0,8.72],[8,8.74],[20,8.78],[34,8.76],[46,8.66],[56,8.48],[65,8.28],[72,8.08],[79,7.93],[85,7.98],[90,8.18],[96,8.36],[104,8.40],[113,8.18],[121,7.85],[130,7.55],[142,7.30],[160,7.15],[180,7.10]]
_tex={};_apply=mh.apply
def drop(V,n,w):
    """the jaw turns much further than it can: everything that the free 'mouth open' moves, turned around a point below the ears"""
    if n!='drop':return _apply(V,n,w)
    k=_w(V);a=w*k;o=np.array([0,7.52,.30]);q=V-o;c,s_=np.cos(a),np.sin(a);V[:,1]=q[:,1]*c-q[:,2]*s_+o[1];V[:,2]=q[:,1]*s_+q[:,2]*c+o[2]
def _w(V):
    """how much every point belongs to the lower jaw, without sudden steps"""
    if 'w' not in _tex:
        from scipy import sparse;i,e=mh.target(U+'mouth-open');k=np.zeros(len(V));k[i]=-e[:,1];k=np.clip(k/np.percentile(k[i],96),0,1);f=geo.quads([f for f,_ in _tex['F']['body']]);E=np.concatenate([f[:,[a,(a+1)%4]] for a in range(4)]);E=np.concatenate([E,E[:,::-1]]);m=sparse.csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(V),)*2);n=np.asarray(m.sum(1)).ravel();d=sparse.diags(1/np.maximum(n,1))@m;g=k.copy();low=k>.93
        for _ in range(14):g=np.where(n>0,.45*g+.55*(d@g),g);g[low]=np.maximum(g[low],.90)
        for _ in range(3):g=np.where(n>0,.5*g+.5*(d@g),g)
        for n_ in('helper-lower-teeth','helper-tongue'):g[np.unique([j for f,_ in _tex['F'][n_] for j in f])]=1.
        _tex['w']=g
    return _tex['w']
mh.apply=drop
def gums(s):
    """where the upper and the lower row of teeth stand: 15 places from left to right, on the standing head. They follow the lips, because that is where they have to show"""
    o=[];V0=flesh.ref();L=(np.abs(V0[:13380,0])<.06)&(V0[:13380,2]>1.15)
    for g,y,dy in(('helper-upper-teeth',7.255,-.020),('helper-lower-teeth',7.205,.015)):
        p=s.P0[np.unique([j for f,_ in s.F[g] for j in f])];i=np.where(L)[0];lip=s.P0[i[np.argsort(np.abs(V0[i,1]-y)+.25*np.abs(V0[i,2]-1.38))[:6]]].mean(0);w=.27;a=np.linspace(-1,1,15);x=np.sin(a*1.25)/np.sin(1.25)*w;z=min(p[:,2].max(),lip[2]-.07)-.42*np.abs(a)**2.2;o.append(np.stack([x,np.full(15,lip[1]+dy),z],1))
    return o
def teeth(S,s,mat,fang=0.,gone=()):
    """fourteen above and fourteen below, each a little different. fang = how much longer the eye teeth are"""
    R=np.random.default_rng(3);W=np.array([.040,.036,.038,.036,.033,.036,.043,.043,.036,.033,.036,.038,.036,.040]);L=np.array([.07,.08,.09,.10,.125,.10,.115,.115,.10,.125,.10,.09,.08,.07]);gum=S.mat('gum',(.16,.055,.065),.25,sub=.4,spec=.5,coat=.4)
    for k,(g,up) in enumerate(zip(gums(s),(-1,1))):
        t=np.linspace(0,1,15);a=(np.cumsum(W)-W/2);a=(a-a.mean())/(W.sum()/2);P=np.stack([np.interp(a,np.linspace(-1,1,15),g[:,i]) for i in range(3)],1);T=np.gradient(P,axis=0);T=nz(T*[1,0,1]);out=np.stack([-T[:,2],0*T[:,0],T[:,0]],1);out*=np.sign(out[7,2])
        for i in range(14):
            if (k,i) in gone:continue
            l=L[i]*(1 if k==0 else .86)*R.uniform(.9,1.06);eye=i in(4,9);l+=fang*(1 if k==0 else .45)*eye;th=np.linspace(0,2*np.pi,20,endpoint=False);v=np.linspace(-.35,1,12);rows=[];le=R.normal(0,.05)
            for q in v:f=(1-max(0,q)**(5 if not (eye and fang) else 1.6)*(.45 if not (eye and fang) else .97));wd=W[i]*1.06*f*(1-.10*(q<0));dp=.034*f*(1-.45*max(0,q));c=np.sign(np.cos(th))*np.abs(np.cos(th))**.75;s_=np.sign(np.sin(th))*np.abs(np.sin(th))**.75;rows.append(P[i]+np.array([0,up*l*q,0])+T[i]*(c*wd)[:,None]+out[i]*(s_*dp-.02*q*q+le*.1*q)[:,None])
            G=np.array(rows);e=G[-1].mean(0)+[0,up*.004,0];G=np.concatenate([G,(G[-1:]*.5+e*.5),np.repeat(e[None,None],20,1)]);A,F,_=grid(G,True);S.mesh('tooth',s.world(A),F,mat)
        # the gum above them
        u=np.linspace(-1,1,40);c=np.stack([np.interp(u,np.linspace(-1,1,15),g[:,i]) for i in range(3)],1);from dress import tube;A,F,_=grid(tube(c-np.array([0,up*.050,.012]),.052,14),True);S.mesh('gum',s.world(A),F,gum)
def build(S,R,o,K=1.,tex=1024):
    """o: open (the mouth, 1 = as far as people can), tip, tilt, turn of the head, wide (the eyes), part (how much hair hangs in front of the face), fling (hair that stays behind), look (where the eyes look)"""
    op=o.get('open',0);X={U+'mouth-open':min(1.,op*1.6),'drop':.62*max(0,op-.35),U+'eye-left-opened-up':o.get('wide',1),U+'eye-right-opened-up':o.get('wide',1),U+'eyebrows-left-inner-up':.5*o.get('open',0),U+'eyebrows-right-inner-up':.5*o.get('open',0),U+'nose-left-elevation':.5*o.get('open',0),U+'nose-right-elevation':.5*o.get('open',0),U+'mouth-upward-retraction':.75*min(1,op),U+'neck-platysma':.8*min(1,o.get('open',0))}
    if 'F' not in _tex:from people import person as _p;_tex['F']=_p(sex='female',old=.20,weight={'min':1.})[2]
    s=Sitter(dict(sex='female',old=.20,weight={'min':1.}),body=o.get('body',0.),turn=o.get('turn',0),tip=o.get('tip',0),tilt=o.get('tilt',0),face={**FACE,**X});p=Portrait.__new__(Portrait);p.q=False;p.S=S;p.R=R;p.h=4
    # the skin: painted once, on a face that is at rest
    if 'h' not in _tex:_tex['h']=flesh.head(s.V,s.T,s.F,s.P,tex,SKIN,5.4,2.4)
    h0=_tex['h'];h=flesh.head(s.V,s.T,s.F,s.P,0,SKIN,5.4,2.4);sk=S.mat('skin',sub=.30,radius=(.030,.020,.022),tex=S.image(h0['C'],'c',True),rtex=S.image(h0['R'],'r',True),bump=S.image(h0['h'],'h',True),dist=1.,strength=1.1,spec=.55,coat=.15);S.mesh('head',h['P'],h['Q'],sk,uv=h['uv'])
    # eyes: milk, with a pupil like a pinhole
    ball=shine(S.mat('eye',(.7,.7,.7),.07,spec=.8,attr='col',coat=1.,sub=.05),.10);to=np.asarray(o.get('look',[0,8.,30.]),float)
    for e in s.E:
        P,F=orb([0,0,0],1,80);g=nz(to-e);c=np.degrees(np.arccos(np.clip(P@g,-1,1)));v=np.exp(-(np.abs(fbm(P,5,3,52)-.5)/.025)**2)*smooth(24,46,c);w_=np.array([.60,.60,.55])*(1-.8*v[:,None])+np.array([.32,.05,.05])*.8*v[:,None];ir=np.array([.42,.47,.48])*(.6+.6*noise(np.c_[np.arctan2(P[:,0],P[:,1])*7,c*.1,0*c],1.,4))[:,None];k=smooth(26,22,c)[:,None];ring=np.exp(-((c-24)/2.6)**2)[:,None];C=w_*(1-k)+ir*k;C=C*(1-.75*ring);C=np.where((c<4.2)[:,None],.004,C);S.mesh('eye',P*s.ER*.995+e,F,ball,col=C)
    # teeth, tongue, and nothing behind them
    bad=S.mat('teeth',(.42,.36,.22),.22,sub=.2,spec=.6,coat=.3,bump=weave(40,.01));tg=S.mat('tongue',(.10,.035,.045),.25,sub=.3,spec=.6,coat=.5,bump=weave(40,.02))
    teeth(S,s,bad);q=geo.quads([f for f,_ in s.F['helper-tongue']]);q,i=geo.compact(q);q2,A=geo.subdiv(q,len(i));S.mesh('tongue',s.world(np.asarray(A@s.P0[i])),q2,tg);n0=gums(s)[0];P,F=orb([0,0,0],1,32);S.mesh('throat',s.world(P*[.30,.30,.10]+n0[[0,-1]].mean(0)+[0,-.10-.10*op,-.22]),F,S.mat('throat',(.003,.0015,.0015),1.,spec=0))
    G,r=lashes(s,R,120,.08);S.hair('lash',s.world(G),r,S.hairmat('lash',(.004,.003,.003)));G,r=brows(s,R,160,.6,0,0,thick=.0022,far=.8);S.hair('brow',s.world(G),r,S.hairmat('brow',(.03,.02,.018)))
    # ---------- the hair: wet, black, and it hangs where it likes ----------
    sc=Scalp(s);n=int(34000*K);f=lambda q:inside(q,LINE);r0,q0,N0=sc.roots(lambda q:(f(q)>0)*(1+1.2*np.exp(-(f(q)/.12)**2)),n,R);loc=lambda p:((p@s.Rb)-s.pivot)@s.Rh+s.pivot;up=s.world(r0+N0)-s.world(r0);front=smooth(.35,.95,q0[:,2]);sd=np.sign(q0[:,0]+R.normal(0,.05,n))
    m=44;ln=R.uniform(3.3,6.8,n)*(1-.20*front);st=ln/m;p_=s.world(r0);cover=(R.random(n)<o.get('part',.3))&(front>.2);fwd=s.M@np.array([0,0,1.]);right=s.M@np.array([1.,0,0]);side=(right*sd[:,None]*np.where(cover,.16,.95)[:,None]+fwd*np.where(cover,.9,.25*front)[:,None]);side0=side;d=nz(up*.16+side0);P=[p_];g=np.array([0,-1.,0])+np.asarray(o.get('fling',[0,0,0]),float);g=g/np.linalg.norm(g);ny=s.piv[3][1];cu=R.normal(0,1,(n,3))
    hgt=.012+.075*R.random(n)**1.6
    for k in range(m-1):
        t=k/m;d=nz(d*(.80)+side*(.22*np.exp(-t*7))[...,None]+g*(.10+.34*smooth(0,.25,t))+cu*.018*np.sin(k*.5+cu[:,:1]*3));q=p_+d*st[:,None];l=loc(q);v=l-sc.C;rr=np.linalg.norm(v,axis=1);near=rr<2.2;need=np.zeros(n);need[near]=sc.r(v[near])+hgt[near]*np.minimum(1,.3+k/5);k_=near&(rr<need)&(l[:,1]>ny+.75);l[k_]=sc.C+v[k_]*(need[k_]/rr[k_])[:,None];
        # neck and shoulders
        a=l-np.array([0,ny-1.75,-.10]);e=np.linalg.norm(a/[1.95,1.75,1.02],axis=1);b=(e<1.03)&(l[:,1]<ny+.6);l[b]=np.array([0,ny-1.75,-.10])+a[b]*(1.03/e[b])[:,None];a=l[:,[0,2]]-[0,-.12];e=np.linalg.norm(a,axis=1);b=(e<.60)&(l[:,1]<ny+1.0)&(l[:,1]>ny-.3);l[b,0]=a[b,0]*(.60/e[b]);l[b,2]=-.12+a[b,1]*(.60/e[b]);q2=s.world(l);d=nz(q2-p_);p_=q2;P.append(p_)
    G=np.stack(P,1);G,j=clump(G,R,int(o.get('locks',300)),.90,.02);G=wave(G,R,.030,5);tt=np.linspace(0,1,m);S.hair('hair',G,.0036*(1-.55*tt**3)*np.ones((n,1)),S.hairmat('hair',(.010,.009,.010),.16,.25,.6,attr='tint'),dye(R,n,(.011,.010,.012),.3))
    # ---------- what is left of a nightgown ----------
    b=Body(s,8.5);cl=S.mat('gown',(.30,.29,.245),.8,sub=.15,sheen=.2,bump=weave(70,.012));sh=lambda P,N:.030*np.sin(P[:,0]*12+2*fbm(P,1.4,2,5)*3)*smooth(ny-.1,ny-1.2,P[:,1])+.09*(fbm(P*[1,.5,1],1.6,3,4)-.5);P,F=b.shell(lambda P:P[:,1]<ny-.10,.09,3,sh,calm=50);S.mesh('gown',s.drape(P),F,cl);return s
if __name__=='__main__':
    from PIL import Image;q=float(os.environ.get('Q','.3'));S=Studio(*(360,540,28) if q<1 else (720,1080,64));R=np.random.default_rng(7);k=sys.argv[2] if len(sys.argv)>2 else 'scream'
    o=dict(still=dict(open=.0,tip=.06,tilt=.36,turn=.10,part=.34,wide=.9,locks=150),scream=dict(open=1.3,tip=-.14,tilt=.10,part=.10,wide=1.3,fling=[0,.25,-.55]))[k];s=build(S,R,o,q,640 if q<1 else 1536);say('built');c=s.E.mean(0);at=c+[.5,-1.2,6.5] if k=='scream' else c+[0,-.6,12];S.camera(at,c+[0,-.55 if k=='scream' else -.9,0],3.4 if k=='scream' else 5.,6.5 if k=='scream' else 12)
    S.area(c+[-4.5,-4.2,6.],c,330,2.2,(1,.86,.68));S.area(c+[4.5,4.,-4.],c,420,2.5,(.60,.78,1));S.area(c+[-4.,3.,-4.],c,200,2.,(.7,.85,1));S.area(c+[2.5,1.5,8],c,50,4,(.75,.85,1));S.sky((.3,.35,.45),.05)
    x=S.shoot();c=np.clip(x[...,:3],0,None);c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14)+(1-x[...,3:])*.02;Image.fromarray(np.uint8(np.clip(c,0,1)**(1/2.2)*255)).save(sys.argv[1]);say('shot')
