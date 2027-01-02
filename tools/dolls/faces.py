"""The heads of the dolls: porcelain or painted wood, with glass eyes and, for one of them, a hole. head(f, who) gives a mesh in the same place as the figure f, and its paint."""
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cellar'))
import body,numpy as np,geo,skin,flesh
from skin import fbm,noise,cells,line,smooth,EYE,MD
from scipy import ndimage as nd
#: brow (colour, amount), lips, cheeks (colour, amount), tone; crack = how much the glaze is crazed
LOOK=dict(
 clara=dict(tone=(.74,.60,.52),brow=((.15,.062,.026),.80),lip=(.50,.030,.040),cheek=((.78,.20,.16),.62),crack=.34,hair=(.060,.026,.012)),
 twin=dict(tone=(.66,.58,.53),brow=((.10,.07,.05),.6),lip=(.26,.022,.040),cheek=((.60,.20,.18),.40),crack=.85,hair=(.36,.23,.10)),
 baby=dict(tone=(.78,.61,.52),brow=((.30,.15,.07),.45),lip=(.56,.060,.060),cheek=((.84,.22,.17),.70),crack=.38,hair=(.34,.19,.08)),
 jester=dict(tone=(.80,.72,.62),brow=((.02,.014,.014),.95),lip=(.52,.014,.018),cheek=((.80,.06,.04),.95),crack=.30,hair=(.80,.72,.62),wood=1,wide=1.0))
#: the hole in the face of the twin: its edge, as (direction, distance) around HOLE, on the head that all paint is made for
HOLE=np.array([.335,7.93]);_R=np.array([[-3.0,.30],[-2.45,.46],[-1.9,.36],[-1.35,.55],[-.75,.40],[-.25,.50],[.35,.38],[.85,.56],[1.3,.42],[1.9,.60],[2.5,.34]])
def hole(Q):
    """below 1 = gone"""
    d=Q[...,:2]-HOLE;a=np.arctan2(d[...,1],d[...,0]);t=np.r_[_R[-1,0]-2*np.pi,_R[:,0],_R[0,0]+2*np.pi];r=np.r_[_R[-1,1],_R[:,1],_R[0,1]]
    # straight edges between the corners, the way porcelain breaks
    i=np.clip(np.searchsorted(t,a)-1,0,len(t)-2);p=np.stack([r*np.cos(t),r*np.sin(t)],-1);A,B=p[i],p[i+1];u=np.stack([np.cos(a),np.sin(a)],-1);n=np.stack([(B-A)[...,1],-(B-A)[...,0]],-1);R=(A*n).sum(-1)/np.where(np.abs((u*n).sum(-1))<1e-6,1e-6,(u*n).sum(-1));return np.where(Q[...,2]>.35,np.hypot(d[...,0],d[...,1])/np.maximum(np.abs(R),.05),9.)
def paint(P,N,s):
    """colour and shine of a doll's face for places P on the head that all paint is made for"""
    x=P[...,0];X=np.abs(x);Y=P[...,1];Z=P[...,2];front=smooth(.05,.5,N[...,2]);n1=fbm(P,2.2,4,3);n2=fbm(P,9,3,8);C=np.ones(P.shape)*np.array(s['tone'])*(.96+.08*n1)[...,None];mix=lambda k,c:C*(1-np.clip(k,0,1)[...,None])+np.array(c)*np.clip(k,0,1)[...,None]
    if s.get('wood'):g=np.sin((Y*1.3+.8*fbm(P*[1,.25,1],2.,3,5))*38)*.5+.5;C=C*(1-.10*g[...,None])
    # cheeks: a soft round blush, or for him two hard circles
    cc,ca=s['cheek'];r=np.hypot((X-.485)/1.0,(Y-7.60)/.92);C=mix(ca*(smooth(.165,.150,r) if s.get('wood') else np.exp(-(r/.20)**2)*(.85+.3*n2))*front,cc);C=mix(.16*np.exp(-(X/.10)**2-((Y-7.53)/.10)**2)*front,cc);C=mix(.14*np.exp(-(X/.16)**2-((Y-6.97)/.12)**2)*front,cc)
    # around the eyes
    ex=X-EYE[0];ey=Y-EYE[1];el=np.hypot(ex,ey*1.35);a=np.degrees(np.arctan2(ey*1.35,ex));C=mix(.30*np.exp(-((el-.10)/.11)**2)*smooth(.9,1.15,Z),[.42,.17,.15]);C=mix(.34*np.exp(-((el-.215)/.030)**2)*smooth(20,50,a)*smooth(175,150,a)*smooth(.9,1.15,Z),[.40,.18,.14])
    ink=s['brow'][0];C=mix(.85*np.exp(-((el-.140)/.011)**2)*smooth(1.,1.15,Z)*np.where(ey>-.02,1,.45),ink)
    def lash(a0,a1,n,l,w,k,lean):
        t=(a+lean*(el-.14)*100-a0)/(a1-a0)*n;f=np.abs(t%1-.5);u=(el-.145)/l;return k*smooth(w*1.3,w*.5,f+.42*np.clip(u,0,1)**1.5)*(u>-.1)*(u<1)*(t>0)*(t<n)*smooth(1.,1.15,Z)
    C=mix(lash(12,170,15,.070,.22,.85,.9),ink);C=mix(lash(-168,-14,13,.045,.17,.60,-.9),ink)
    if s.get('wood'):  # a painted tear-shaped spike above and below each eye
        for o in(1,-1):u=(ey*o-.12)/.34;C=mix((np.abs(ex)<.055*(1-u))*(u>0)*(u<1)*.95*front,s['lip'])
    # brows: many thin strokes that lean outwards
    bc,ba=s['brow'];u=np.clip((X-.12)/.46,0,1);by=8.145+.155*np.sin(u*2.0)-.05*u*u;w=.030*(1-.75*u)+.006;d=(Y-by)/w;st=.5+.5*np.sin((X*1.0-Y*.55)*150+4*n2);C=mix(ba*np.exp(-np.abs(d)**2.4)*(.55+.45*st)*smooth(.09,.15,X)*smooth(.60,.50,X)*front,bc)
    # lips: small and very red, with a shine in the middle
    k=s.get('wide',1.5);up=np.interp(X*k,[0,.045,.10,.22,.345,.40],[7.300,7.322,7.318,7.282,7.216,7.19])-MD;lo=np.interp(X*k,[0,.10,.22,.345,.40],[7.150,7.155,7.180,7.214,7.20])-MD;lip=smooth(-.008,.010,np.minimum(up-Y,Y-lo))*front*smooth(.37,.34,X*k);C=mix(.93*lip,s['lip']);C=mix(.35*lip*np.exp(-((Y-lo-.03)/.016)**2-(X/.11)**2),[.95,.42,.38]);C=mix(.80*np.exp(-((Y+MD-7.250+.28*X*X)/.011)**2)*front*smooth(.36,.32,X),[.045,.008,.010])
    if s.get('wood'):  # the jaw hangs on two lines
        C=mix(.95*smooth(.016,.008,np.abs(X-.335))*(Y<7.20)*(Y>6.70)*front,[.02,.012,.01])
    for c,r_,l in(((.085,7.455),.030,.8),((.150,7.985),.020,.55)):C=mix(l*smooth(r_*1.2,r_*.6,np.hypot(X-c[0],(Y-c[1])*1.2))*front,[.34,.05,.045])
    # under the hair
    import hair as H;hi=H.inside(P);C=mix(.95*smooth(-.02,.05,hi+.05*(n2-.5)),s['hair'])
    # age: crazed glaze, and dirt where nobody dusts
    k=s['crack'];q=P+(.10*(fbm(P,3.,3,40)-.5))[...,None];a1,b1=cells(q,2.1,5);m=smooth(.42,.62,noise(P,1.1,64));C=mix(k*.85*np.exp(-((b1-a1)/.016)**2)*m,[.10,.065,.05]);a2,b2=cells(q,6.5,9);C=mix(k*.30*np.exp(-((b2-a2)/.035)**2)*(.4+.6*m),[.22,.15,.12]);dirt=smooth(.52,.80,fbm(P,1.7,4,31))*.16+.30*smooth(.25,-.3,N[...,2])*(Y<7.6)+.45*smooth(6.85,6.5,Y);C=mix(dirt*(.6+.5*k),[.20,.145,.10])
    if s.get('hole'):
        h=hole(P);C=mix(.9*smooth(1.10,1.0,h),[.80,.76,.70])
        for i,(t,r0) in enumerate(_R):
            if i%2:
                g=np.random.default_rng(i);p=[HOLE+r0*np.array([np.cos(t),np.sin(t)])];d=t
                for _ in range(5):d+=g.uniform(-.5,.5);p.append(p[-1]+g.uniform(.10,.20)*np.array([np.cos(d),np.sin(d)]))
                e,u=line(np.stack([x,Y,0*Z],-1),np.c_[np.array(p),np.zeros(6)]);C=mix(.95*np.exp(-(e/(.0085*(1.15-u)))**2)*(Z>.2),[.05,.032,.026])
    return np.clip(C,.004,1)
def clip(h,T,*A):
    """keeps what lies where h is above 0, cut off exactly along h = 0. Gives the arrays with new points, the triangles and the edges of the cut"""
    s=h[T]>0;k=s.sum(1);n=len(h);A=list(A);new=[];mid={};E=[];keep=[T[k==3]]
    def at(i,j):
        q=(min(i,j),max(i,j))
        if q not in mid:mid[q]=n+len(new);new.append((q[0],q[1],h[q[0]]/(h[q[0]]-h[q[1]])))
        return mid[q]
    O=[]
    for t,b in zip(T[(k>0)&(k<3)],s[(k>0)&(k<3)]):
        r=int(np.argmax(b)) if b.sum()==1 else int(np.argmin(b));a,c,d=t[r],t[(r+1)%3],t[(r+2)%3];p,q=at(a,c),at(a,d)
        if b.sum()==1:O.append([a,p,q])
        else:O+=[[p,c,d],[p,d,q]]
        E.append([p,q])
    i,j,w=np.array(new).T;i=i.astype(int);j=j.astype(int);A=[np.concatenate([a,a[i]*(1-w)[:,None]+a[j]*w[:,None]]) for a in A];return(*A,np.concatenate([keep[0],np.array(O)]),np.array(E))
def head(f,who,n=1024,low=6.55,wide=1.35):
    """f = the figure this head belongs to. Gives points, normals, uv, triangles, colour per point (shade, jaw, raw, 0), direction of glass, and the picture"""
    s=dict(LOOK[who]);s['hole']=who=='twin';o=flesh.head(f.V,None if 0 else body.mh.load()[1],f.F,f.P,0,None,low,wide);P,Q,uv,N,R=[o[k] for k in('P','Q','uv','N','ref')];P,N,uv,R,T,_=clip(R[:,1]-low-.08,geo.tris(Q),P,N,uv,R);at,m=skin.raster(uv,T,np.concatenate([R,N],1),n);at=skin.spread(at,m);nn=at[...,3:];I=paint(at[...,:3],nn/np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-9),s)
    col=np.zeros((len(P),4));col[:,0]=1
    if who=='jester':col[:,1]=(R[:,1]<7.205)*(np.abs(R[:,0])<.335)*(R[:,1]>6.70)*(R[:,2]>.85)
    L=[(P,N,uv,T,col,np.zeros((len(P),4)))]
    if s['hole']:
        h=hole(R);s['lost']=P[h<1].mean(0);P,N,uv,R,T,cut_=clip(h-1,T,P,N,uv,R);N/=np.linalg.norm(N,axis=1,keepdims=True);c=np.zeros((len(P),4));c[:,0]=1;L=[(P,N,uv,T,c,np.zeros((len(P),4)))]
        # how thick it is: a strip along the break
        a,b=cut_.T;inner=P-N*.060;V=np.concatenate([P[a],P[b],inner[b],inner[a]]);k=np.arange(len(a));TT=np.r_[np.c_[k,k+len(a),k+2*len(a)],np.c_[k,k+2*len(a),k+3*len(a)]];nr=np.cross(V[TT[:,1]]-V[TT[:,0]],V[TT[:,2]]-V[TT[:,0]]);fl=(nr*(s['lost']-V[TT[:,0]])).sum(1)<0;TT[fl]=TT[fl][:,::-1];c=np.zeros((len(V),4));c[:,0]=1;c[:,2]=1;L.append((V,geo.normals(V,TT),np.zeros((len(V),2)),TT,c,np.zeros((len(V),4))))
    # glass eyes
    eyes=[]
    for g in('helper-l-eye','helper-r-eye'):
        i=sorted({k for q,_ in f.F[g] for k in q});E=f.P[i];c=(E.max(0)+E.min(0))/2;r=(E[:,1].max()-E[:,1].min())/2;eyes.append([*c.tolist(),float(r)]);nu,nv=28,18;th=np.linspace(0,np.pi,nv+1);ph=np.linspace(0,2*np.pi,nu+1);d=np.stack([np.outer(np.sin(th),np.sin(ph)),np.outer(np.cos(th),np.ones(nu+1)),np.outer(np.sin(th),np.cos(ph))],-1).reshape(-1,3);k=np.arange((nu+1)*(nv+1)).reshape(nv+1,nu+1);q=np.stack([k[:-1,:-1],k[1:,:-1],k[1:,1:],k[:-1,1:]],-1).reshape(-1,4);t=geo.tris(q);t=t[(d[t].mean(1)[:,2]>-.2)];cc=np.zeros((len(d),4));cc[:,0]=1;L.append((c+d*r,d,np.zeros((len(d),2)),t,cc,np.c_[d*.5+.5,np.ones(len(d))]))
    if s['hole']:
        import kit as K;a,b=[np.array(e[:3]) for e in eyes];w=[K.rod([a-[0,0,.10],a*.5+b*.5-[0,.02,.20],b-[0,0,.10]],.022,8),K.rod([a*.5+b*.5-[0,.02,.20],a*.5+b*.5-[0,.30,.30],a*.5+b*.5-[0,.46,.24]],.020,8),K.put(K.lathe([(0,-.10),(.085,-.09),(.10,0),(.085,.09),(0,.10)],14),*(a*.5+b*.5-[0,.50,.24]))]
        for q in w:c=np.zeros((len(q[0]),4));c[:,0]=1;c[:,2]=.5;L.append((q[0],q[1],np.zeros((len(q[0]),2)),q[4],c,np.zeros((len(q[0]),4))))
    b=0;T=[]
    for l in L:T.append(l[3]+b);b+=len(l[0])
    return dict(P=np.concatenate([l[0] for l in L]),N=np.concatenate([l[1] for l in L]),uv=np.concatenate([l[2] for l in L]),T=np.concatenate(T),col=np.concatenate([l[4] for l in L]),dir=np.concatenate([l[5] for l in L]),pic=I,eyes=eyes,skin=len(L[0][0]))
