"""Skin for anybody: colour, small bumps and shine, painted on the flat layout that all free MakeHuman heads share.
The places are always looked up on one and the same head (the Count), so a wrinkle beside the eye lands beside everybody's eye."""
import sys,os;sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'..',d) for d in('count','cast')]
import numpy as np,geo,mh,shape,skin
from skin import fbm,noise,cells,line,smooth,EYE,MD
def paint(P,N,s):
    """s: tone, age 0-1, blood, lips (colour, amount), brow (colour, amount, width), stubble (colour, amount), socket (colour, amount), spots, veins, liner"""
    X=np.abs(P[...,0]);Y=P[...,1];Z=P[...,2];Q=np.stack([X,Y,Z],-1);h=np.zeros(X.shape);front=smooth(.1,.6,N[...,2]);n1=fbm(P,2.2,4,3);n2=fbm(P,9,3,8);n3=fbm(P,34,3,21);wob=(fbm(P,3.1,3,40)-.5);crease=np.zeros(X.shape);A=s['age'];fine=.25+.75*A
    def groove(pts,w,dp,ends=(.12,.2),k=(1,1,1),a=None):
        nonlocal h,crease
        dp=dp*(A if a is None else a);ends=(max(ends[0],1e-6),max(ends[1],1e-6));d,t=line(Q,pts,k);e=smooth(0,ends[0],t)*smooth(1,1-ends[1],t);g=np.exp(-(d/w)**2)*e;h=h-dp*g+dp*.42*np.exp(-((d-w*2.1)/(w*1.1))**2)*e;crease=np.maximum(crease,g*min(1,dp/.008))
    for i,(y,dp) in enumerate([(8.36,.0060),(8.47,.0078),(8.585,.0085),(8.70,.0070),(8.82,.0045)]):
        yy=y+.030*np.cos(X*3.4+i)+.045*(fbm(np.stack([P[...,0]*1.2,Y*0+i*3.1,Z*0],-1),1.6,2,60)-.5)-.10*X*X;d=np.abs(Y-yy);f=smooth(.72,.5,X)*smooth(.25,.45,noise(np.stack([P[...,0]*2.3+i*7.7,Y*0,Z*0],-1),1.,70+i)+.35*smooth(.46,.22,X));g=np.exp(-(d/.014)**2)*f*front;dp*=A*A;h=h-dp*g+dp*.4*np.exp(-((d-.03)/.016)**2)*f*front;crease=np.maximum(crease,g*A)
    groove([[.058,8.05,1.5],[.072,8.14,1.5],[.070,8.30,1.52]],.013,.0065,(.35,.5))
    for i,a in enumerate([.62,.30,.02,-.26,-.52]):
        L=.20+.05*np.sin(i*2.3);c=np.array([.452,8.005-.012*i,1.20]);e=c+np.array([L*np.cos(a)*.62,L*np.sin(a)+.02,-L*.62]);groove([c,(c+e)/2+np.array([0,.012*(i-2),.02]),e],.0085,.0072,(.1,.55))
    for r,dp,w in [(.175,.010,.011),(.215,.006,.009),(.265,.0125,.015),(.315,.0045,.009)]:
        a=np.linspace(-2.75,-.35,9);groove(np.stack([EYE[0]+r*1.12*np.cos(a),EYE[1]+.01+r*.86*np.sin(a)-.10*r*np.cos(a),1.36+.02*np.sin(a)],1),w,dp,(.18,.25),(1,1,.35))
    a=np.linspace(2.85,.30,9);groove(np.stack([EYE[0]+.185*np.cos(a),EYE[1]+.028+.118*np.sin(a)+.018*np.cos(a),1.36+0*a],1),.0095,.010,(.1,.15),(1,1,.3),max(.55,A))
    groove([[.170,7.56,1.52],[.262,7.47,1.42],[.345,7.34,1.34],[.392,7.20,1.27],[.402,7.10,1.22]],.018,.016,(.05,.4),(1,1,.6),max(.12,A));groove([[.350,7.215,1.35],[.372,7.10,1.30],[.352,6.96,1.28]],.013,.011,(.1,.4),(1,1,.6));groove([[.56,7.52,1.12],[.545,7.32,1.10],[.50,7.12,1.08]],.016,.008,(.2,.4),(1,1,.6))
    inlip=np.exp(-((Y+MD-7.245)/.080)**2)*smooth(.37,.29,X)*front;li=np.sin(P[...,0]*92+3*n2)*.5+.5;h-=.0034*(.35+.65*A)*inlip*li**2*(.5+n2);pl=smooth(.42,.26,X)*front*np.exp(-((np.abs(Y-7.275)-.115)/.06)**2);h-=.0022*A*pl*np.clip(np.sin(P[...,0]*74+wob*26),0,1)**3
    ne=smooth(6.75,6.55,Y)*smooth(1.35,1.1,Z);h-=.010*A*ne*np.exp(-((((Y*3.6+n1*.5)%1)-.5)/.10)**2)
    ch=np.exp(-((X-.42)/.22)**2-((Y-7.62)/.22)**2)*front;no=np.exp(-(X/.17)**2-((Y-7.55)/.22)**2)*smooth(1.4,1.62,Z);h+=fine*(.0098*(n1-.5)+.0075*(n2-.5))+.0030*(n3-.5)*(.4+.6*A);d1,d2=cells(P+wob[...,None]*.05,41,5);h-=.0007*fine*np.exp(-((d2-d1)/.12)**2);p1,_=cells(P,46,11);h-=.0016*(.35+.65*A)*np.exp(-(p1/.16)**2)*np.clip(no*1.3+ch*.8+.25,0,1)
    # ---- colour, linear light ----
    C=np.ones(P.shape)*np.array(s['tone'])*(.92+.18*n1)[...,None];mix=lambda k,c:C*(1-k[...,None])+np.array(c)*k[...,None];T=np.array(s['tone']);B=s.get('blood',.5)
    C=mix(.30*smooth(.35,.65,fbm(P,1.3,3,31)),T*[1.0,1.06,1.02]);red=np.clip(1.05*no+.55*ch*(.5+n2)+.55*smooth(.80,1.0,X)*smooth(7.4,7.7,Y)*smooth(.6,.3,Z)+.25*np.exp(-((Y-6.98)/.12)**2-(X/.18)**2)*front,0,1);C=mix(np.clip(B*red,0,1),T*[1.04,.56,.50])
    so,sa=s.get('socket',((.2,.1,.1),.2));ex=(X-EYE[0])/.31;ey=(Y-EYE[1]+.035)/.255;er=np.sqrt(ex*ex+ey*ey);soc=smooth(1.18,.35,er)*smooth(.95,1.15,Z);C=mix(sa*soc,so);C=mix(sa*.6*np.exp(-((er-.52)/.12)**2)*(Y<EYE[1])*smooth(.9,1.1,Z),np.array(so)*1.3)
    rl=np.sqrt((X-EYE[0])**2+((Y-EYE[1])*1.35)**2);lid=np.exp(-((rl-.135)/.022)**2)*smooth(1.1,1.25,Z);C=mix(.45*lid,[.22,.075,.070]);lc,la=s.get('liner',((0,0,0),0));C=mix(la*np.exp(-((rl-.147)/.016)**2)*smooth(-.35,.25,(Y-EYE[1])/.12)*smooth(1.1,1.25,Z),lc)
    up=np.interp(X,[0,.045,.10,.22,.345,.40],[7.300,7.314,7.310,7.282,7.216,7.19])-MD;lo=np.interp(X,[0,.10,.22,.345,.40],[7.158,7.162,7.184,7.214,7.20])-MD;lip=smooth(-.012,.014,np.minimum(up-Y,Y-lo))*front*smooth(s.get('mouth',.36),s.get('mouth',.36)-.05,X);C=mix(s['lips'][1]*lip,np.array(s['lips'][0])*.999);C*=(1-.5*lip*np.exp(-((Y-np.interp(X,[0,.2,.36],[7.232,7.232,7.216])+MD)/.012)**2))[...,None]
    bc,ba=s.get('stubble',((0,0,0),0));be=np.clip(smooth(7.72,7.3,Y)*smooth(6.55,6.8,Y)*(1-lip)*smooth(.25,.45,Z)*(1-.85*ch)*smooth(.30,.42,np.hypot(X/.9,(Y-7.55)/.75)+.12),0,1);C=mix(ba*be*(.6+.8*n2),bc)
    ve=np.abs(fbm(P+[0,0,9],2.6,3,51)-.5);C=mix(s.get('veins',.2)*np.exp(-(ve/.013)**2)*smooth(.45,.7,X)*smooth(8.05,8.4,Y),[.17,.20,.27]);va=np.abs(fbm(P*[1,1.3,1],7.5,3,52)-.5);C=mix(s.get('caps',0)*np.exp(-(va/.022)**2)*np.clip(no*1.2+ch*1.1,0,1),[.34,.05,.05])
    sp=cells(P,3.3,63)[0];C=mix(s.get('spots',0)*smooth(.22,.10,sp+.10*(n2-.5))*smooth(.40,.60,noise(P,2.1,64))*smooth(7.3,7.6,Y),T*[.52,.40,.33]);fr=cells(P+wob[...,None]*.1,11,65)[0];C=mix(s.get('freckles',0)*smooth(.30,.12,fr)*smooth(.45,.65,noise(P,6,66))*np.clip(ch*1.6+no,0,1),T*[.62,.42,.30])
    wc,wa,ww=s.get('brow',((0,0,0),0,1));u=np.clip((X-.135)/.5,0,1);by=8.085+s.get('browup',0)+(.125+s.get('browarch',0))*np.sin(u*1.87)+.05*u*u+s.get('browin',0)*(1-u)**2-s.get('browout',0)*u*u;br=np.exp(-((Y-by)/(.034*ww))**2)*smooth(.09,.16,X)*smooth(.66,.5,X)*front;C=mix(wa*br*(.5+.5*noise(np.stack([P[...,0]*40+P[...,1]*40,Y*12,Z*6],-1),1.,82)),wc)
    C*=(1-.40*crease)[...,None];C=mix(.20*crease,T*[.62,.36,.32]);C*=(.95+.10*n3)[...,None]
    R=.50-.10*no-.06*smooth(8.2,8.6,Y)*smooth(.6,.3,X)-.17*lip+.06*be+.06*(n2-.5)-.10*lid;return h,np.clip(C,.004,1),np.clip(R+s.get('dry',0),.22,.9)
_ref=None
def ref():
    global _ref
    if _ref is None:_ref=shape.count()[0]
    return _ref
def head(V,T,F,Pose,n,spec,low=6.35,wide=1.35,cache=None):
    """the skin of head and neck, cut from the whole body. V: standing, Pose: the same points as they sit for the portrait. Returns a fine mesh with pictures of colour, height and shine"""
    V0=ref();L=[(f,t) for f,t in F['body'] if all(V0[i,1]>low and abs(V0[i,0])<wide for i in f)];q=geo.quads([f for f,_ in L]);qt=geo.quads([t for _,t in L]);q,ids=geo.compact(q);qt,it=geo.compact(qt);q2,A=geo.subdiv(q,len(ids));t2,At=geo.subdiv(qt,len(it),False);uv=skin.warp(np.asarray(At@T[it]))
    Hp=np.asarray(A@Pose[ids]);Hr=np.asarray(A@V0[ids]);tr=geo.tris(q2);Hnr=geo.normals(Hr,tr);sv,si,sj=geo.seams(q2,t2);o=dict(P=Hp[si],Q=sv,uv=uv[sj],A=A,ids=ids,si=si,ref=Hr[si],N=geo.normals(Hp,tr)[si])
    if n:
        at,m=skin.raster(uv[sj],geo.tris(sv),np.concatenate([Hr,Hnr],1)[si],n);at=skin.spread(at,m);h,C,R=paint(at[...,:3],at[...,3:]/np.linalg.norm(at[...,3:],axis=-1,keepdims=True),spec);o.update(h=h,C=C,R=R)
    return o
