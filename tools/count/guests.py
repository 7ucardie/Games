"""The other two who sit down at the chess board: python guests.py butler|maid. Writes parts/ for the packer and two pictures of the skin per piece (face, and the hand of the maid)."""
import sys,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.join(H,'../family'),os.path.join(H,'../cast')]
import shape,mh,geo
both=lambda n,w:{n.replace('*','l'):w,n.replace('*','r'):w}
# ---------- who they are: shapes of the human base, and how their skin is painted (see tools/family/flesh.py) ----------
BUTLER={**{k:w for k,w in shape.SHAPE.items() if k.startswith('macrodetails')},'head/head-scale-vert-incr':.45,'head/head-scale-horiz-decr':.15,'head/head-age-incr':.65,'head/head-oval':.35,'head/head-rectangular':.25,'forehead/forehead-scale-vert-incr':.3,**both('cheek/*-cheek-volume-incr',.10),**both('cheek/*-cheek-trans-down',.35),**both('cheek/*-cheek-bones-decr',.15),
 'nose/nose-scale-vert-incr':.55,'nose/nose-scale-depth-incr':.25,'nose/nose-point-down':.35,'nose/nose-volume-incr':.25,'nose/nose-width3-incr':.2,'nose/nose-hump-incr':.15,**both('eyes/*-eye-eyefold-down',.75),**both('eyes/*-eye-eyefold-convex',.35),**both('eyes/*-eye-corner2-down',.55),**both('eyes/*-eye-bag-incr',.8),**both('eyes/*-eye-bag-out',.5),**both('eyes/*-eye-push1-in',.2),'eyebrows/eyebrows-angle-down':.35,'eyebrows/eyebrows-trans-up':.45,
 'mouth/mouth-angles-down':.45,'mouth/mouth-upperlip-height-decr':.25,'mouth/mouth-lowerlip-volume-decr':.25,'mouth/mouth-scale-horiz-decr':.15,'mouth/mouth-trans-down':.15,'mouth/mouth-philtrum-volume-incr':.3,'chin/chin-height-incr':.45,'chin/chin-prominent-decr':.2,'chin/chin-jaw-drop-incr':.25,'neck/neck-double-incr':.35,**both('ears/*-ear-scale-incr',.35),**both('ears/*-ear-wing-incr',.45),**both('ears/*-ear-lobe-incr',.6)}
MAID={'macrodetails/caucasian-female-young':1.,'macrodetails/universal-female-young-averagemuscle-minweight':.45,'macrodetails/universal-female-young-averagemuscle-averageweight':.55,'head/head-round':.30,'head/head-oval':.25,'head/head-scale-vert-decr':.10,**both('cheek/*-cheek-volume-incr',.15),**both('cheek/*-cheek-bones-incr',.15),'nose/nose-scale-horiz-decr':.3,'nose/nose-scale-vert-decr':.15,'nose/nose-point-up':.35,'nose/nose-scale-depth-decr':.15,'nose/nose-point-width-decr':.25,
 **both('eyes/*-eye-scale-incr',.6),**both('eyes/*-eye-height2-incr',.25),**both('eyes/*-eye-trans-out',.1),**both('eyes/*-eye-eyefold-up',.2),'eyebrows/eyebrows-trans-up':.5,'eyebrows/eyebrows-angle-down':.25,'mouth/mouth-scale-horiz-decr':.25,'mouth/mouth-upperlip-volume-incr':.3,'mouth/mouth-lowerlip-volume-incr':.35,'mouth/mouth-cupidsbow-incr':.3,'mouth/mouth-angles-up':.1,'chin/chin-width-decr':.25,'chin/chin-height-decr':.15,'neck/neck-scale-horiz-decr':.25,**both('ears/*-ear-scale-decr',.2)}
SKIN=dict(butler=dict(tone=(.50,.345,.265),age=.85,blood=.50,lips=((.30,.135,.115),.35),socket=((.22,.105,.095),.34),veins=.30,caps=.40,spots=.55,stubble=((.27,.25,.235),.14)),
 maid=dict(tone=(.68,.52,.45),age=.0,blood=.62,mouth=.32,lips=((.40,.085,.085),.72),brow=((.15,.085,.052),.80,1.05),browup=.030,browarch=.02,browin=.075,browout=.085,socket=((.33,.19,.19),.22),liner=((.05,.025,.018),.40),freckles=.45,veins=.05))
def body(who):
    V,T,F=mh.load()
    for k,w in dict(butler=BUTLER,maid=MAID)[who].items():mh.apply(V,k,w)
    return V,T,F
# ---------- clothes ----------
import bones,skin,hair,dress,flesh,sitting,family
from dress import Cloth,Part,tube,ball,lathe,nz,smooth,UP,SX
from scipy.spatial import cKDTree
from figure import Figure
fbm=skin.fbm
class Guest(Figure):
    def __init__(s,who,tex):V,T,F=body(who);Figure.__init__(s,V,T,F,ref=flesh.ref(),tex=tex);s.who=who;s.Q=geo.quads([f for f,_ in F['body']]);s.bare=Cloth(s.P[:13380],s.Q);s.N=geo.normals(s.P[:13380],geo.tris(s.Q));y0=s.r.head['neck02'][1]+.25;s.trunk=Cloth(s.P[:13380],s.Q[(V[s.Q,1]<y0).all(1)])
    @property
    def hands(s):return s.W[:13380][:,[i for n,i in s.B.items() if n[:4]=='hand' or n[0]=='f' and n[1].isdigit()]].sum(1)
    def walk(s,p,d,long,rows,on,off):
        """a strip of cloth that lies on the body: from every point of p in the direction d, `long` far along the skin"""
        g=[];q=np.array(p,float);d=nz1(np.array(d,float));st=np.broadcast_to(long,(len(q),))/(rows-1)
        for k in range(rows):
            a=[(lambda u,v:u if k and np.linalg.norm(u[0]-x)<.14 else v)(on[0].near(x),on[1].near(x)) for x in q];h=np.array([x[0] for x in a]);n=np.array([x[1] for x in a]);n*=np.sign((n*(h-s.mid)).sum(1,keepdims=True));g.append(h+n*(off(k/(rows-1)) if callable(off) else off));d=nz1(d-n*(d*n).sum(1,keepdims=True));d=nz1((np.roll(d,1,0)+2*d+np.roll(d,-1,0)) if k else d);q=h+d*st[:,None]
        return np.array(g)
    def shell(s,name,keep,off,sub=1,calm=0,fold=None,**k):
        """cloth over the skin where keep holds; it moves with the body"""
        f=s.Q[keep[s.Q].all(1)];f,i=geo.compact(f);P=s.P[i]+s.N[i]*np.broadcast_to(off,(13380,))[i][:,None];W=s.W[i]
        if calm:
            from scipy import sparse
            E=np.concatenate([f[:,[a,(a+1)%4]] for a in range(4)]);E2=np.concatenate([E,E[:,::-1]]);m=sparse.csr_matrix((np.ones(len(E2)),(E2[:,0],E2[:,1])),(len(P),)*2);d=sparse.diags(1/np.maximum(np.asarray(m.sum(1)).ravel(),1))@m;u,c=np.unique(np.sort(E,1),axis=0,return_counts=True);rim=np.unique(u[c==1])
            for _ in range(calm):X=.5*P+.5*(d@P);X[rim]=P[rim];P=X
        for _ in range(sub):f,A=geo.subdiv(f,len(P));P=np.asarray(A@P);W=np.asarray(A@W)
        if fold is not None:P=P+geo.normals(P,geo.tris(f))*np.asarray(fold(P))[:,None]
        s.add(name,P,geo.tris(f),None,None,geo.top4(W),**k);return P,f,W
    def bright(s):
        for q in s.parts:
            if q['mat'] in('white','frill','linen','glove'):q['col'][:,0]=.42+.58*q['col'][:,0]
    def piece(s,name,part,fine=False,uv=False,col=None,**k):p,f,u,b=part.done();s.wear(name,p,f,u,np.array(b),fine=fine,follow=True,uv=uv,col=col,**k)
    def cuff(s,part,m,t0,t1,flare=(.10,.13),rows=6,n=40,over=None,bone=None):
        """a band around the lower arm; t = place between elbow and wrist; over: the sleeve it goes around"""
        E,W=s.G(s.r.P['lowerarm01.'+m]),s.G(s.r.P['wrist.'+m]);a=nz(W-E);L=np.linalg.norm(W-E);x=nz(np.cross(UP,a));y=np.cross(a,x);th=np.linspace(0,2*np.pi,n,endpoint=False);D=np.cos(th)[:,None]*x+np.sin(th)[:,None]*y;T=np.linspace(t0,t1,rows);k=s.W[:13380][:,[i for q,i in s.B.items() if q[-1]==m and q[:4] in('fore','hand')]].sum(1)>.6;arm=over or Cloth(s.P[:13380],s.Q[k[s.Q].all(1)]);R=np.array([[(lambda h:np.linalg.norm(h[0]-o) if h else .5)(arm.hit(o+d*2.2,-d,2.15)) for d in D] for o in E+a*L*np.minimum(T,.97)[:,None]]).clip(.30,1.2)
        for _ in range(6):R=(np.roll(R,1,1)+2*R+np.roll(R,-1,1))/4
        R=R.mean(0)*.5+R*.5;f=np.linspace(*flare,rows)[:,None];g=lambda r:(lambda q:np.stack([q[...,0],np.maximum(q[...,1],sitting.BED+.03),q[...,2]],-1))(E+a*(L*T)[:,None,None]+r[...,None]*D[None]);O,I=g(R+f),g(R+f-.05);b=bone or 'fore'+m;part.grid(O,wrap=True,bone=b,flip=True);part.grid(I,wrap=True,bone=b);part.grid(np.stack([I[0],O[0]]),wrap=True,bone=b);part.grid(np.stack([I[-1],O[-1]]),wrap=True,bone=b,flip=True);return O
    def scalp(s):
        """the skull without the ears, and the same points on the head of the Count: hairlines are drawn on that one"""
        e=hair.earset();q=geo.quads([f for f,_ in s.F['body'] if all(s.ref[i,1]>6.6 for i in f) and not all(i in e for i in f)]);q,i=geo.compact(q);q2,A=geo.subdiv(q,len(i));return np.asarray(A@s.V[i]),q2,np.asarray(A@s.ref[i])
    def brows(s,n,L=(.10,.17),thick=.0036,**k):
        """eyebrows, hair by hair, in the form that hair.py makes"""
        up=np.array([0,8.,0]);st=type('o',(),dict(F=s.F,P0=s.V+up));G,w=family.brows(st,np.random.default_rng(5),n,L=L,thick=thick,**k);G=G-up;m=G.shape[1];t=nz1(np.gradient(G,axis=1));p=G[:,0];f=nz1(p-[0,8.1,.2]);b=nz1(np.cross(t,f[:,None]));w=np.asarray(w)[None,:,None];R=np.random.default_rng(6);P=np.stack([G-b*w,G+b*w],2);v=np.linspace(0,.5,m);uv=np.broadcast_to(np.stack([np.stack([v*0,v],1),np.stack([v*0+1,v],1)],1),(len(G),m,2,2));F=np.concatenate([np.stack([a,a+1,a+3,a+2],1) for a in(i*m*2+np.arange(m-1)*2 for i in range(len(G)))]);c=np.stack([R.random(len(G)),(R.random(len(G))<.5)*1.,np.ones(len(G)),np.ones(len(G))],1);return P.reshape(-1,3),F,uv.reshape(-1,2),np.repeat(f,m*2,0),np.repeat(t.reshape(-1,3),2,0),np.repeat(c,m*2,0)
nz1=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
def ruffle(path,out,up,wide,amp,waves,rows=7,lean=0.):
    """a gathered strip along a path: out = the way it points, up = the way it waves"""
    n=len(path);t=np.linspace(0,1,n);v=np.linspace(0,1,rows)[:,None];a=amp*v**.8*np.sin(t*np.pi*2*waves)[None];return path[None]+out[None]*(np.broadcast_to(wide,(n,))[None]*v)[...,None]+up[None]*(a+lean*v*v)[...,None]
def finer(p,n):
    """the same line with n points, evenly spread"""
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];x=np.linspace(0,d[-1],n);return np.stack([np.interp(x,d,p[:,i]) for i in range(3)],1)
def line(a,pts):p=np.array(pts,float);return np.interp(a,p[:,0],p[:,1])
def bow(c,d,w,h,bone,n=(20,11)):
    """two lobes and a knot, flat against d"""
    p=Part('bow');y_=nz(UP-d*(UP@d));at=lambda x,y,z:c+SX*x+y_*y+d*z
    for m in(1,-1):
        g=np.array([[at(m*(.05+w*i),(h*.36+h*.64*np.sin(i*2.1)**1.3)*j-.05*i*w,.04+.20*w*np.sin(i*3.0)*(1-.5*j*j)+.05*w*np.sin(j*9+i*4)*np.exp(-i*4)) for j in np.linspace(-1,1,n[1])] for i in np.linspace(0,1,n[0])]);p.grid(g,bone=bone,flip=m>0);p.grid(g-d*.07,bone=bone,flip=m<0)
    return p.grid(ball(c+d*.13,h*.50,16,11,(1,.8,.8),d),wrap=True,bone=bone,flip=True)
def butler(tex):
    """tails, a white tie and white gloves; he has been in service for two hundred years"""
    s=Guest('butler',tex);s.head('butler-face',lambda P,N:flesh.paint(P,N,SKIN['butler']),low=6.1,wide=.80,q=(84,80));s.teeth();s.hand('',push=.022,mat='glove')
    z=np.load('coat.npz');q2,A=geo.subdiv(z['F'],len(z['P']));cp=A@z['P'];cw=s.wide(np.asarray(A@bones.merge(z['A'],s.mp,s.n)));keep=cp[q2][:,:,1].max(1)>-3.4
    # the sleeves end in a neat hem
    far=np.zeros(len(cp));ho=[i for q,i in s.B.items() if q[:4] in('fore','hand')];lower=cw[:,ho].sum(1)>.5
    for m in'LR':E,w_=s.G(s.r.P['lowerarm01.'+m]),s.G(s.r.P['wrist.'+m]);k=lower&(cp[:,0]*(1 if m=='L' else -1)>0);far[k]=(((cp-E)@(w_-E))/((w_-E)@(w_-E)))[k]
    keep&=far[q2].max(1)<.90;t=geo.tris(q2[keep]);t,i=geo.compact(t);s.add('coat',cp[i],t,geo.normals(cp,geo.tris(q2))[i],None,geo.top4(cw[i]),tris=12000,err=.012,mat='tails');sleeve=Cloth(cp,q2[lower[q2].all(1)&(far[q2].max(1)<.93)]);coat=Cloth(z['P'],z['F']);s.cloth=cKDTree(cp),cw
    a,_,b,_,w,g=dress.front(coat)
    for p in b.P,:a.add(p[0],b.F[0],b.U[0])
    s.piece('lapels',a,True,mat='satin');s.piece('vest',w,True,uv=True,mat='vest');s.piece('buttons',g,mat='gold');l=dress.shirt(coat,s.bare)[0]
    ax=nz([0,-.80,-.42]);nr=nz([0,-.36,.93]);o0=np.array([0,1.45,-7.1]);lay=lambda x,y,off:(lambda h:(h[0] if h else o0+SX*x+ax*y)+nr*off)(coat.hit(o0+SX*x+ax*y+nr*3,-nr))
    # a starched shirt front, two studs, a watch chain
    l.grid(np.array([[lay(u*(.52*(1-min(1,y/1.8))**.85+.015),y,.085+.03*(1-u*u)) for u in np.linspace(-1,1,13)] for y in np.linspace(-.15,1.8,26)]),flip=True)
    hem=Part('coat')
    for m in'LR':s.cuff(l,m,.86,1.10,(.07,.09));s.cuff(hem,m,.66,.97,(.035,.055),8,over=sleeve,bone='chest')
    torso=s.cloth;s.cloth=cKDTree(cp[lower]),cw[lower];s.piece('hem',hem,True,mat='tails');s.cloth=torso
    for y in(.55,1.0):l.grid(ball(lay(0,y,.15),.05,12,8,(1,1,.7),nr),wrap=True,flip=True)
    s.piece('linen',l,True,mat='linen');g=Part('gold')
    x=np.linspace(0,1,26);g.grid(tube(np.array([lay(.09+.62*k,2.05+.25*k+.42*np.sin(k*np.pi),.10) for k in x]),.022+.008*(np.arange(26)%2),7),wrap=True);s.piece('gold',g,mat='gold')
    th=s.bare.hit([0,1.70,-2.],[0,0,-1])[0];s.piece('bow',bow(th+np.array([0,-.10,.34]),nz([0,.30,.95]),.60,.27,'neck'),True,mat='linen')
    # what is left of his hair: a grey wreath, side whiskers and eyebrows
    P,Q,ref=s.scalp();tr=cKDTree(P);a=hair.alpha(ref);lo=line(a,[[0,20],[60,20],[66,8.60],[74,8.30],[84,8.20],[88,8.24],[91,8.32],[95,8.42],[103,8.50],[113,8.36],[120,8.0],[127,7.55],[138,7.28],[160,7.18],[180,7.16]]);hi=line(a,[[0,8.3],[66,8.42],[74,8.62],[84,8.74],[100,8.80],[140,8.80],[180,8.78]]);d=np.minimum(ref[:,1]-lo,hi-ref[:,1])*.75;ins=lambda p:d[tr.query(p)[1]]
    s.hair(None,hair.locks(P,Q,None,820,inside=ins,long=(.30,.62),grey=lambda h,a:.85,thick=.75),s.brows(330,(.15,.27),.0040,wid=1.5,up=.015),'brow');s.say('hair');s.light(('locks','brows'));s.bright();s.done('parts')
# her hairline: angle from the front, height
LINE=[[0,8.62],[8,8.66],[20,8.74],[34,8.76],[46,8.66],[56,8.46],[65,8.22],[72,8.05],[79,7.93],[85,7.98],[90,8.18],[96,8.36],[104,8.40],[113,8.18],[121,7.85],[130,7.55],[142,7.38],[160,7.30],[180,7.28]]
def maid(tex):
    """black dress, white apron, a cap with a frill; she dreams of the sea"""
    s=Guest('maid',tex);
    def face(P,N):
        """under the hair the skin is as dark as the hair"""
        h,C,R=flesh.paint(P,N,SKIN['maid']);k=(smooth(.0,.13,family.inside(P,LINE)+.05*(fbm(P,9,3,4)-.5))*smooth(.95,.85,np.abs(P[...,0]))*smooth(7.70,7.95,P[...,1]))[...,None];return h,C*(1-k)+np.array([.045,.019,.010])*k,R+.25*k[...,0]
    s.head('maid-face',face,low=5.9,q=(84,80),stray=(.955,.06));s.teeth();tone=np.array([.62,.47,.405])
    def young(P,N,J):h,C,R=skin.hand(P,N,J);return h*.35,np.clip((C/C.mean((0,1)))**.40*tone,.004,1),R
    s.hand('maid-hand',young,q=(84,80));n=13380;V,P,W=s.V[:n],s.P[:n],s.W[:n];B=s.B
    # ---------- the dress: puffed at the shoulders ----------
    puff=np.zeros(n);fold=np.zeros(n)
    for m in'LR':
        a,b=s.r.head['upperarm01.'+m],s.r.head['lowerarm01.'+m];ab=b-a;t=((V-a)@ab)/(ab@ab);k=V[:,0]*(1 if m=='L' else -1)>.9;puff+=k*np.sin(np.clip((t+.22)/.74,0,1)*np.pi)**.75*(t>-.22)*(t<.52)
    n0,n1=s.G(s.r.P['neck01']),s.G(s.r.P['head']);A=nz(n1-n0);FW=np.array([0,-A[2],A[1]]);C=n0+A*.20;s.mid=n0-A*1.2;h=(P-C)@A;rad=np.linalg.norm(P-C-h[:,None]*A,axis=1)
    keep=(V[:,1]<5.50)&(s.hands<.30)&(P[:,1]>-3.6)&~((rad<.84)&(h>-.9));D,f,w=s.shell('dress',keep,.065+.34*puff,1,5,lambda P:.05*(fbm(P*[1,.6,1],1.1,3,9)-.5),tris=15000,err=.012,mat='black');s.cloth=cKDTree(D),w;cl=Cloth(D,f);white=Part('white');lace=Part('lace')
    down=lambda x,z,off:(lambda h:(h[0] if h else np.array([x,1.,z]))+UP*off)(cl.hit([x,7,z],-UP));face_=lambda x,y,off:(lambda h:(h[0] if h else np.array([x,y,-8.]))+np.array([0,.25,.97])*off)(cl.hit([x,y,-2.],[0,0,-1]))
    # ---------- the apron: a bib, straps with a frill over the shoulders, a collar and cuffs ----------
    u=np.linspace(-1,1,31);bib=np.array([[face_(x*(.80+.14*v),1.22-2.3*v,.055+.014*np.cos(x*28)) for x in u] for v in np.linspace(0,1,20)]);white.grid(bib,flip=True);hem=finer(bib[0],90);lace.grid(ruffle(hem,np.tile([0,1.,.15],(90,1)),np.tile([0,-.1,1.],(90,1)),.17,.030,11),np.stack(np.meshgrid(np.linspace(0,8,90),np.linspace(0,1,7)),-1))
    for m in(1,-1):
        c0=bib[0,-1 if m>0 else 0]+[0,-.05,0];st=s.walk(c0+SX*np.array([-.13,0,.13])[:,None]*m,np.tile([m*.34,1.,-.1],(3,1)),4.9,46,(cl,cl),.05);white.grid(st,flip=m<0);e=finer(st[:,1]+SX*m*.06,150);nn=np.array([cl.near(x)[1] for x in e]);nn*=np.sign((nn*(e-s.mid)).sum(1,keepdims=True));tt=np.linspace(0,1,150);o=nz1(SX*m*.72+nn*.70);tg=nz1(np.gradient(e,axis=0));lace.grid(ruffle(e,o,nz1(np.cross(tg,o)),.58*np.sin(np.clip(tt*.90+.06,0,1)*np.pi)**.6,.095,12,8),np.stack(np.meshgrid(np.linspace(0,12,150),np.linspace(0,1,8)),-1),flip=m<0)
    ph=np.linspace(.10,2*np.pi-.10,90);D=np.cos(ph)[:,None]*FW+np.sin(ph)[:,None]*SX;p0=np.array([s.bare.hit(C+x*3,-x)[0] for x in D]);near=np.minimum(ph,2*np.pi-ph)
    g=s.walk(p0,D-A*.35,.62+.10*np.cos(ph)-.30*np.exp(-((near-.10)/.20)**2),9,(cl,s.trunk),lambda k:.07+.07*np.sin(k*np.pi)**.6)
    for _ in range(3):g[:,1:-1]=(g[:,:-2]+2*g[:,1:-1]+g[:,2:])/4
    white.grid(g);e=finer(g[-1],160);o=nz1(g[-1]-g[-2]);o=nz1(np.stack([np.interp(np.linspace(0,1,160),np.linspace(0,1,90),o[:,i]) for i in range(3)],1));lace.grid(ruffle(e,o,np.tile(A,(160,1)),.13,.022,17),np.stack(np.meshgrid(np.linspace(0,12,160),np.linspace(0,1,7)),-1))
    for m in'LR':O=s.cuff(white,m,.76,1.02,(.13,.15));e=np.concatenate([O[-1],O[-1][:1]]);a=nz(s.G(s.r.P['wrist.'+m])-s.G(s.r.P['lowerarm01.'+m]));e=finer(e,120);c=O[-1].mean(0);lace.grid(ruffle(e,np.tile(a,(120,1))+.35*nz1(e-c),nz1(e-c),.17,.03,14),np.stack(np.meshgrid(np.linspace(0,10,120),np.linspace(0,1,7)),-1),bone='fore'+m)
    s.piece('apron',white,True,mat='white');s.piece('frill',lace,uv=True,mat='frill')
    # a cameo where the collar closes
    x=(g[4,0]+g[4,-1])/2;nn=cl.near(x)[1];nn=nn*np.sign(nn@(x-s.mid));nn=nz(nn*.5+[0,.2,.9]);x=x+nn*.15;rib=Part('satin');go=Part('gold').grid(lathe(x-nn*.03,nn,[[0,0],[.175,0],[.19,.03],[.17,.06],[.14,.055]],28),wrap=True);ca=Part('cameo').grid(ball(x+nn*.015,.145,24,12,(1,1,.38),nn),wrap=True,flip=True)
    # ---------- hair with a parting, under a cap with a frill ----------
    Ps,Q,ref=s.scalp();tr=cKDTree(Ps);sh=s.E.mean(0)-np.array([0,*skin.EYE[1:]]);F0=np.array([0,9.02,.98])+sh;N0=np.array([0,7.42,-.58])+sh;e2=nz(F0-N0);nb=np.cross(SX,e2);nb=nb*np.sign(nb[1]);c=(F0+N0)/2;sk=Cloth(Ps,Q)
    d=family.inside(ref,LINE);d=np.where((Ps-F0)@nb<.35,d,-1.);ins=lambda p:d[tr.query(p)[1]]
    def flow(p,nn):
        q=p-sh;sg=np.sign(q[...,0]+1e-6);fr=smooth(-.35,.55,q[...,2]-.42);lo=smooth(8.72,8.22,q[...,1])*smooth(.35,.65,np.abs(q[...,0]));w=np.stack([sg*(.95*fr+.05)*(1-lo),-.42*fr*(1-lo)+.52*lo-.05,-.55*fr-.9*(1-fr)-.4*lo],-1);w-=nn*(w*nn).sum(-1,keepdims=True);return w/(np.linalg.norm(w,axis=-1,keepdims=True)+1e-9)
    C0=hair.C0+sh;L=hair.locks(Ps,Q,None,1500,inside=ins,flow=flow,C0=C0,long=(.8,1.5),grey=lambda h,a:.28,thick=1.05,full=lambda c:1+3*np.exp(-(c[:,0]/.10)**2));sn=geo.normals(Ps,geo.tris(Q));s.hair(hair.cap(Ps,Q,sn*np.sign((sn*(Ps-C0)).sum(1).mean()),inside=ins,C0=C0),L,s.brows(300,(.05,.085),.0020,wid=.62,up=.030,arch=.02,inn=.075,outr=.085),'brow');s.say('hair')
    ph=np.linspace(0,2*np.pi,97);di=np.cos(ph)[:,None]*e2+np.sin(ph)[:,None]*SX;loop=np.array([sk.hit(c+x*4,-x)[0]+x*.155 for x in di]);hat=Part('white');G=[]
    for _ in range(4):loop[1:-1]=(loop[:-2]+2*loop[1:-1]+loop[2:])/4;loop[0]=loop[-1]=(loop[1]+loop[-2])/2
    for t in np.linspace(0,1,15):
        th=t*np.pi/2*.995;row=[]
        for j,x in enumerate(di):v=x*np.cos(th)+nb*np.sin(th);h=sk.hit(c+v*4,-v)[0];row.append(loop[j] if t==0 else h+v*(.155+.27*np.sin(min(1,t*1.5)*np.pi/2)**.8+.040*np.cos(ph[j]*26)*np.exp(-t*3.5)))
        G.append(row)
    G=np.array(G);G[-1]=G[-1].mean(0);hat.grid(s.tohead(G.reshape(-1,3)).reshape(G.shape),bone='head');fr=Part('lace');lp=finer(loop,260);x2=nz1(lp-c);tt=np.linspace(0,10,260)
    for k,(wd,am,wv) in enumerate(((.40,.055,23),(.27,.045,19))):o=nz1(x2*(.62+.28*k)-nb*(.78-.25*k));g=ruffle(lp+nb*.02*k,o,nz1(np.cross(np.gradient(lp,axis=0),o)),wd,am,wv,8);fr.grid(s.tohead(g.reshape(-1,3)).reshape(g.shape),np.stack(np.meshgrid(tt*2.2,np.linspace(0,1,8)),-1),bone='head',flip=True)
    g=np.stack([loop+di*(.070+.02*np.sin(k*np.pi))+nb*.17*k for k in np.linspace(0,1,5)]);rib.grid(s.tohead(g.reshape(-1,3)).reshape(g.shape),bone='head');s.piece('cap2',hat,True,mat='white');s.piece('frill2',fr,uv=True,mat='frill');s.piece('ribbon',rib,True,mat='satin');s.piece('gold',go,mat='gold');s.piece('cameo',ca,mat='cameo')
    s.light(('locks','brows','frill','frill2'));s.bright();s.done('parts')
if __name__=='__main__':dict(butler=butler,maid=maid)[sys.argv[1]](0 if 'notex' in sys.argv else 1024)
