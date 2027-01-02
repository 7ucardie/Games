"""Your own hand, holding a candlestick (or a lantern for tools/cellar/lamp.py, a pistol for tools/ride/fist.py, or the bar of a wagon for tools/train/bar.py): a right hand on the free MakeHuman base (CC0), posed, painted and dressed in a sleeve.
Everything is made as a left hand (that is where the skin layout is) and mirrored at the end. Units: decimetres, origin under the middle of the saucer."""
import sys,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(H,'..','count'),os.path.join(H,'..','cast')]
import mh,pose,geo,skin,people
from pose import rot,frame,norm,log,X,Y,Z
from scipy.optimize import minimize
from scipy.spatial import cKDTree
un=lambda v:np.asarray(v,float)/norm(v);d2=np.radians
V,T,F=people.person('male',.28,muscle='average',weight='average',extra={'armslegs/l-hand-fingers-length-incr':.15})
r=pose.Rig(V);wr=r.head['wrist.L'];J0=np.array([[r.head[f'finger{k}-{j}.L'] for j in(1,2,3)]+[r.tail[f'finger{k}-3.L']] for k in range(1,6)])
# the candlestick, mirrored: its ring sticks out to the left (-x)
SAUCER=.86;RING=np.array([-1.09,.13,0.]);RR=.215   # radius of the saucer, middle and radius of the ring
# where the hand points, where the palm faces, where the elbow is
FD,PN,EL=[un(v) for v in dict(candle=([.16,.10,-.98],[.95,-.20,.22],[-.46,-.30,.84]),lamp=([.30,-.10,-.95],[.16,-.98,.14],[-.42,-.46,.78]),gun=([.10,-.20,-.97],[.99,-.02,.10],[-.26,-.36,.90]),bar=([.20,-.22,-.95],[.12,-.97,.20],[-.30,-.20,.93]))[os.environ.get('HOLD','candle')]]
h0=r.tail['metacarpal2.L']-wr;side=r.tail['metacarpal1.L']-r.tail['metacarpal4.L'];p0=np.cross(h0,side);Rh=frame(FD,PN)@frame(h0,p0).T
f0=wr-r.head['lowerarm01.L'];Rf=frame(-EL,Rh@p0)@frame(f0,p0).T;Tw=Rh@Rf.T;q,an=log(Tw);tw=an*(q@-EL)
def solve(bend,thumb,splay=(0,0,0,0)):
    """bend: three angles for each of the four fingers; thumb: a turn at its root (three numbers), then two bends"""
    L={'lowerarm01.L':rot(-EL,tw*.25)@Rf};L['lowerarm02.L']=rot(-EL,tw*.45);L['wrist.L']=Rh@(rot(-EL,tw*.70)@Rf).T
    pn=un(Rh@p0)
    for k in range(2,6):
        dr=un(Rh@(J0[k-1,1]-J0[k-1,0]));dr=un(dr-pn*(dr@pn));ax=np.cross(dr,pn)
        for j in(1,2,3):
            q=rot(ax,d2(bend[k-2][j-1]))
            if j==1:q=rot(pn,d2(splay[k-2]))@q
            L[f'finger{k}-{j}.L']=q
    a=norm(thumb[:3]);Q=rot(thumb[:3],a) if a>1e-6 else np.eye(3);L['finger1-1.L']=Q;t0=Q@Rh
    # the thumb bends around the axis across its nail
    td=un(J0[0,3]-J0[0,2]);ta=t0@un(np.cross(td,TN));L['finger1-2.L']=rot(ta,d2(thumb[3]));L['finger1-3.L']=rot(ta,d2(thumb[4]));r.solve(L);return r
# which way the nail of the thumb looks: the thin side of the last bone
P0=V;tp=J0[0,3];tb=J0[0,2];near=[i for i in range(13380) if norm(V[i]-(tp*.55+tb*.45))<.17];c=V[near].mean(0);td=un(tp-tb);M=V[near]-c;M=M-np.outer(M@td,td);w,e=np.linalg.eigh(M.T@M);TN=e[:,1];TN=TN*np.sign(TN@-(np.cross(np.cross(td,J0[1,0]-J0[0,0]),td)));print('thumb: width/thickness %.2f'%np.sqrt(w[2]/w[1]))
def at(r,b,v):return r.R[b]@(v-r.head[b])+r.P[b]
BEND=[(58,82,46),(66,84,44),(70,86,44),(70,84,40)];SPLAY=(3,0,-2,-5)
def place(r):
    """moves the whole arm so that the ring lies in the crook of the index finger"""
    a=at(r,'finger2-1.L',J0[1,1]);b=at(r,'finger2-2.L',J0[1,2]);t=at(r,'finger2-3.L',J0[1,3]);m=at(r,'finger2-1.L',J0[1,0]);crook=(m*.30+a*.70+b*.0)*.5+(b*.5+t*.5)*.5
    return RING+[-RR*.62,.02,0.]-crook
def thumbfit():
    """the tip of the thumb on top of the ring, pointing forward and in"""
    top=RING+[.09,RR+.115,-.04];want=un([.55,-.12,-.80])
    def cost(x):
        solve(BEND,x,SPLAY);o=place(r);tip=at(r,'finger1-3.L',J0[0,3])+o;b=at(r,'finger1-3.L',J0[0,2])+o;n=r.R['finger1-3.L']@TN
        return 30*norm(tip-top)**2+1.2*(1-un(tip-b)@want)+2.0*max(0,.80-n[1])**2+.05*(x[:3]@x[:3])+3e-4*(max(0,-x[3]-5)**2+max(0,x[3]-55)**2+max(0,-x[4]-12)**2+max(0,x[4]-60)**2)+2e-5*(x[3]**2+x[4]**2)
    best=None
    for s in([0,0,0,15,15],[.5,0,0,15,20],[0,.5,0,10,20],[0,0,.5,20,10],[-.4,.3,0,20,20],[0,-.5,.3,10,25]):
        o=minimize(cost,s,method='Powell',options=dict(maxiter=4000,xtol=1e-3,ftol=1e-5))
        if best is None or o.fun<best.fun:best=o
    print('thumb fits, rest %.3f'%best.fun,best.x.round(2));return best.x
# ---------- skin ----------
smooth=skin.smooth
def nailframes():
    """for every fingertip: where it is, along the bone, across the nail, and out of the nail"""
    o=[];up=-un(p0)
    for k in range(5):
        tp,tb=J0[k,3],J0[k,2];a=un(tp-tb);nr=np.array([i for i in range(13380) if norm(V[i]-(tp*.62+tb*.38))<.13]);M=V[nr]-V[nr].mean(0);M=M-np.outer(M@a,a);w,e=np.linalg.eigh(M.T@M);n=TN if k==0 else e[:,1]*np.sign(e[:,1]@up);n=un(n-a*(n@a))
        near=np.array([i for i in range(13380) if norm(V[i]-tp)<.16]);q=(V[near]-tp);o.append((tp,a,np.cross(a,n),n,(q@a).max(),np.abs(q@np.cross(a,n)).max()))
    return o
def living(P,N):
    """colour (linear), height and shine of a hand that is alive and a bit cold"""
    J=J0;h=np.zeros(P.shape[:-1]);n1=skin.fbm(P,3,4,103);n2=skin.fbm(P,14,3,108);n3=skin.fbm(P,1.1,3,55);kn=np.zeros_like(h);cr=np.zeros_like(h);bk=smooth(-.10,.40,(N*-un(p0)).sum(-1))
    for k in range(5):
        for j in range(3):
            d=np.sqrt(((P-J[k,j])**2).sum(-1));kn=np.maximum(kn,np.exp(-(d/(.125 if j else .17))**2)*(1. if j else .75))
            if j or k==0:
                ax=un(J[k,j+1]-J[k,j]);t=((P-J[k,j])*ax).sum(-1);near=np.exp(-(d/.15)**2)
                for o in(-.060,-.036,-.012,.013,.036):g=np.exp(-((t-o-.012*(n2-.5)*4)/.0066)**2)*near;h-=.0046*g*(.45+.55*bk);cr=np.maximum(cr,g*.8)
    for k in range(1,5):d,s_=skin.line(P,[J[k,0]+(J[k,0]-J[k,1])*.05,(J[k,0]-(J[k,1]-J[k,0])*1.5)*.65+J[k,0]*.35]);h+=.012*np.exp(-(d/.042)**2)*bk*smooth(1,.55,s_)
    q=P+.16*(np.stack([skin.fbm(P,2.6,2,120+i) for i in range(3)],-1)-.5);v=np.exp(-(np.abs(skin.fbm(q,1.9,2,131)-.5)/.022)**2)*bk*(1-kn);h+=.0085*v+.009*(n1-.5)+.0045*(n2-.5);d1,d2_=skin.cells(P,36,140);h-=.0011*np.exp(-((d2_-d1)/.12)**2)
    C=np.ones(P.shape)*np.array([.520,.318,.232])*(.86+.20*n1+.10*(n3-.5))[...,None];mix=lambda k,c:C*(1-k[...,None])+np.array(c)*k[...,None]
    C=mix(.30*(1-bk),[.58,.33,.26]);C=mix(.50*kn*bk,[.50,.232,.165]);C=mix(.22*kn*(1-bk),[.50,.25,.19]);C=mix(.26*v,[.33,.262,.262]);C=mix(.26*smooth(.20,.08,skin.cells(P,5.2,150)[0]+.1*(n2-.5))*smooth(.50,.66,skin.noise(P,2.6,151))*bk,[.27,.135,.075])
    tip=np.zeros_like(h)
    for k in range(5):tip=np.maximum(tip,np.exp(-(np.sqrt(((P-J[k,3])**2).sum(-1))/.15)**2))
    C=mix(.42*tip,[.56,.255,.185]);C*=(1-.42*cr)[...,None];R=.62-.06*kn+.08*(n2-.5)-.05*tip
    # nails: short and clean, a pale moon at the root and a white edge
    for tp,a,c,n,far,wide in NF:
        q=P-tp;t=(q*a).sum(-1);s_=(q*c).sum(-1)/wide;up=(N*n).sum(-1);L=far+.128;t0=far-L+.034*s_*s_/.36;W=.70
        e=np.minimum.reduce([(t-t0)/.012,(W-np.abs(s_))*wide/.010,(up-.30)/.10]);on=smooth(0,1,e);rim=np.exp(-((e+.6)/1.1)**2)*smooth(.1,.5,up)*(t<far)*(np.abs(s_)<W+.25)*smooth(far-L-.05,far-L,t)
        u=np.clip((t-t0)/(far-t0+1e-6),0,1);col=np.array([.62,.375,.300])*(1-smooth(.16,.30,u)[...,None]*0)+np.array([.10,.10,.09])*(1-smooth(.10,.30,u+.10*s_*s_))[...,None];free=smooth(.80,.88,u-.10*s_*s_);col=col*(1-free[...,None])+np.array([.66,.56,.46])*free[...,None]
        C=C*(1-on[...,None])+col*on[...,None];C*=(1-.38*rim*(1-on))[...,None];h=h*(1-on)+(.004+.0009*np.sin(s_*60)*.3)*on-.006*rim*(1-on);R=R*(1-on)+.30*on
    return h,np.clip(C,.004,1),np.clip(R,.25,.9)
# ---------- meshes ----------
def tube(cen,ax,up,rad,ns,nt):
    """a sleeve: rings along a line; rad(s, a) = radius at place s (0 to 1) and angle a"""
    S=np.linspace(0,1,ns);A=np.linspace(0,2*np.pi,nt,endpoint=False);b=np.cross(ax,up);P=[];U=[]
    for s in S:
        for a in A:P.append(cen(s)+(up*np.cos(a)+b*np.sin(a))*rad(s,a));U.append((a/(2*np.pi),s))
    q=[[i*nt+j,i*nt+(j+1)%nt,(i+1)*nt+(j+1)%nt,(i+1)*nt+j] for i in range(ns-1) for j in range(nt)];return np.array(P),np.array(q),np.array(U)
def ao(P,N,scene,far=1.3,n=96):
    from embreex import rtcore_scene as rs
    k=np.arange(n)+.5;z=np.sqrt(1-k/n);t=k*2.399963;D=np.stack([np.sqrt(k/n)*np.cos(t),np.sqrt(k/n)*np.sin(t),z],1);o=np.zeros(len(P))
    for i in range(0,len(P),4000):
        p,m=P[i:i+4000],N[i:i+4000];h=np.where(np.abs(m[:,:1])<.8,[[1.,0,0]],[[0,1.,0]]);a=np.cross(m,h);a/=norm(a,axis=1)[:,None];b=np.cross(m,a);R=(D[None,:,0,None]*a[:,None]+D[None,:,1,None]*b[:,None]+D[None,:,2,None]*m[:,None]).reshape(-1,3);O=np.repeat(p+m*.012,n,0);d=scene.run(O.astype(np.float32),R.astype(np.float32),query='DISTANCE');o[i:i+4000]=np.clip(d/far,0,1).reshape(-1,n).mean(1)
    return o
def noise1(x,y,f,s):return skin.fbm(np.stack([x*f,y*f,np.full_like(x,s*7.7)],-1),1.,3,s)
def pack(parts,sc,to,M=np.ones(3)):
    """all parts in one small file: what is in it (JSON), then the numbers; M mirrors"""
    import json
    J=dict(parts=[]);buf=b''
    def put(a):
        nonlocal buf
        while len(buf)%4:buf+=b'\0'
        o=len(buf);buf+=a.tobytes();return o
    for p in parts:
        sh=np.clip(ao(p.get('Q',p['P']),p.get('QN',p['N']),sc)*1.25,0,1)*p.get('shade',1.);pm=p['P']*M;nm=p['N']*M;t_=p['T'][:,::-1] if M.prod()<0 else p['T'];lo_,hi_=pm.min(0),pm.max(0);k=(hi_-lo_).max()/65535;b=p['uv'];ul=b.min(0);uk=np.maximum((b.max(0)-ul),1e-6)/65535
        J['parts'].append(dict(name=p['name'],n=len(pm),t=len(t_)*3,lo=lo_.round(5).tolist(),k=float(k),ul=ul.round(5).tolist(),uk=uk.tolist(),pos=put(np.round((pm-lo_)/k).astype(np.uint16)),nor=put(np.concatenate([np.round(nm*127),np.zeros((len(nm),1))],1).astype(np.int8)),uv=put(np.round((b-ul)/uk).astype(np.uint16)),ao=put(np.uint8(sh*255+.5)),idx=put(t_.astype(np.uint16))));print(p['name'].ljust(8),len(pm),'points',len(t_),'triangles, shade %.2f'%sh.mean())
    j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(to,'wb').write(np.uint32([len(j)]).tobytes()+j+buf);print(os.path.basename(to),(len(buf)+len(j))//1024,'kB')
def arm(off,out):
    """everything from the fingertips to the elbow, in the pose that the rig has now, moved by off"""
    global NF
    P=r.skin(V)+off;wri=r.P['wrist.L']+off;elb=r.P['lowerarm01.L']+off;ax=un(elb-wri);NF=nailframes();parts=[]
    # the hand: everything up to a little behind the wrist
    along=(P-wri)@ax;hw=sum(r.M[:,r.id[b]] for b in r.names if b.endswith('.L') and (b.startswith('finger') or b.startswith('metacarpal') or b.startswith('wrist') or b.startswith('lowerarm')))
    L=[(f,t) for f,t in F['body'] if all(i<13380 and hw[i]>.5 and along[i]<.62 for i in f)];q=geo.quads([f for f,_ in L]);qt=geo.quads([t for _,t in L]);q,ids=geo.compact(q);qt,it=geo.compact(qt);HP,HV,UV=P[ids],V[ids],T[it]
    q,A=geo.subdiv(q,len(HP));qt,At=geo.subdiv(qt,len(UV),False);HP=np.asarray(A@HP);HV=np.asarray(A@HV);UV=np.asarray(At@UV)
    isl=UV[:,1]<.205;md=np.median(UV[isl,0]);isl&=np.abs(UV[:,0]-md)<.14;lo,hi=UV[isl].min(0),UV[isl].max(0);uv=np.where(isl[:,None],(UV-lo)/(hi-lo)*.96+.02,np.array([[.006,.006]]));tr=geo.tris(q);hn=geo.normals(HP,tr);sv,si,sj=geo.seams(q,qt);parts.append(dict(name='skin',P=HP[si],N=hn[si],T=geo.tris(sv),uv=uv[sj]))
    n=768;at,m=skin.raster(uv[sj],geo.tris(sv),np.concatenate([HV,geo.normals(HV,tr)],1)[si],n);at=skin.spread(at,m);h,C,R=living(at[...,:3],at[...,3:]/norm(at[...,3:],axis=-1,keepdims=True));C[:10,:10]=C[m].mean(0);xx,yy=skin.bumps(h,at[...,:3],m);skin.save(os.path.join(out,'hand'),C,xx,yy,R,(84,84))
    # the arm under the sleeve: how thick it is in every direction
    arm=np.where((hw>.5)&(np.arange(len(P))<13380)&(along>-.25)&(along<3.2))[0];up=un(np.array([0,1,0.])-ax*ax[1]);bb=np.cross(ax,up);rel=P[arm]-wri;t=rel@ax;ra=rel-np.outer(t,ax);an=np.arctan2(ra@bb,ra@up);rr=norm(ra,axis=1);tree=cKDTree(np.stack([t*1.2,np.cos(an)*.5,np.sin(an)*.5],1))
    def thick(s,a):
        d,j=tree.query([s*1.2,np.cos(a)*.5,np.sin(a)*.5],k=10);w=np.exp(-(d/.16)**2)+1e-6;return (rr[j]*w).sum()/w.sum()
    TA=np.linspace(0,2*np.pi,48,endpoint=False);TS=np.linspace(.1,3.0,30);TK=np.array([[thick(s,a) for a in TA] for s in TS]);from scipy.ndimage import gaussian_filter1d as gf;TK=gf(gf(TK,1.6,axis=0),2.2,axis=1,mode='wrap')
    def tk(s,a):
        i=np.clip((s-.1)/2.9*29,0,28.999);k=int(i);j=(a/(2*np.pi)*48)%48;l=int(j);f,g=i-k,j-l;return (TK[k,l]*(1-g)+TK[k,(l+1)%48]*g)*(1-f)+(TK[k+1,l]*(1-g)+TK[k+1,(l+1)%48]*g)*f
    def cloth(name,s0,s1,gap,fold,ns,nt,hang=0.,inside=.10,flare=0.,seed=1):
        """from s0 (at the hand) to s1; it folds back inside at the hand, so that you see an edge"""
        cen=lambda v:wri+ax*S(v);S=lambda v:s0+(s1-s0)*max(0,(v-inside)/(1-inside)) if v>=inside else s0+.30*(1-v/inside)*1.;ed=.026
        def rad(v,a):
            s=S(v);x_=np.array([np.cos(a)*1.1]);y_=np.array([np.sin(a)*1.1]);w=noise1(x_+s*.35,y_-s*.2,1.3,seed)[0]-.5;w2=noise1(x_*1.6+s*2.6+9,y_*1.6+s*1.1,1.6,seed+3)[0]-.5;ring=np.sin(s*13.5+2.2*np.sin(a+seed)+5*w)*.5+.5;k=smooth(0,.35,s-s0);under=max(0.,-np.cos(a))
            r_=tk(s,a)+gap+flare*(1-smooth(0,.5,s-s0))+fold*k*(ring**2*.75+w2*1.1+w*.7)+hang*under*(.35+.65*k)
            if v<inside:r_=tk(s0,a)+gap+flare-ed*(1.-(1-v/inside)*0)-.02
            return r_
        p,q_,u=tube(cen,ax,up,rad,ns,nt);t_=geo.tris(q_)
        if np.einsum('ij,ij->i',geo.normals(p,t_),p-(wri+np.outer((p-wri)@ax,ax)))[nt*(ns//2):].mean()<0:t_=t_[:,::-1]
        parts.append(dict(name=name,P=p,N=geo.normals(p,t_),T=t_,uv=np.stack([u[:,0]*3.,u[:,1]*(s1-s0)],1)))
    cloth('shirt',.09,.80,.045,.012,12,48,.02,.16,.0,5);cloth('coat',.31,4.2,.125,.085,50,64,.10,.05,.03,2)
    # the turned-up cuff of the coat, and three buttons on it
    cloth('cuff',.29,1.21,.165,.020,18,64,.085,.10,.035,2)
    def disc(c,n_,rad,h_):
        a=un(np.cross(n_,ax));b=np.cross(n_,a);prof=[(0,h_*.62),(.45,h_*.60),(.62,h_*.86),(.86,h_),(1.,h_*.62),(1.,0)];g=np.linspace(0,2*np.pi,20,endpoint=False);p=np.array([c+n_*y+(a*np.cos(k)+b*np.sin(k))*rad*x_ for x_,y in prof for k in g]);q_=np.array([[i*20+j,i*20+(j+1)%20,(i+1)*20+(j+1)%20,(i+1)*20+j] for i in range(5) for j in range(20)]);t_=geo.tris(q_);N_=geo.normals(p,t_);return p,(t_ if N_[40:60].mean(0)@n_>0 else t_[:,::-1])
    cu=next(p for p in parts if p['name']=='cuff');BP=[];BT=[];c=0
    for s in(.53,.77,1.01):
        w=wri+ax*s;dr=un(up*.55+bb*(-.84));k=np.argmin(norm(cu['P']-(w+dr*.62),axis=1)+10*(np.arange(len(cu['P']))<64*4));p,t_=disc(cu['P'][k]-cu['N'][k]*.004,cu['N'][k],.058,.030);BP.append(p);BT.append(t_+c);c+=len(p)
    p=np.concatenate(BP);t_=np.concatenate(BT);parts.append(dict(name='button',P=p,N=geo.normals(p,t_),T=t_,uv=np.zeros((len(p),2))))
    return parts
def main(out):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    x=thumbfit();solve(BEND,x,SPLAY);parts=arm(place(r),out);M=np.array([-1,1,1.])
    # soft shade where things are close together; the candlestick counts too
    sc=rs.EmbreeScene()
    for p in parts:TriangleMesh(sc,p['P'][p['T']].astype(np.float32))
    g=np.linspace(0,2*np.pi,48,endpoint=False);sp=np.array([[R_*np.cos(k),y,R_*np.sin(k)] for R_,y in((0,0),(.70,0),(.86,.13)) for k in g]);sq=np.array([[i*48+j,i*48+(j+1)%48,(i+1)*48+(j+1)%48,(i+1)*48+j] for i in range(2) for j in range(48)]);TriangleMesh(sc,sp[geo.tris(sq)].astype(np.float32))
    pack(parts,sc,os.path.join(out,'hand.bin'),M);print('pictures',[os.path.getsize(os.path.join(out,f))//1024 for f in('hand.jpg','hand-n.jpg')],'kB')
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else '.')
