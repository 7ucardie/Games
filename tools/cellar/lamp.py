"""python lamp.py outdir : your own right hand around the handle of the lantern, with its sleeve, and the lantern that hangs under it. The hand comes from tools/hand.
Everything is made as a left hand in decimetres, with the middle of the handle at 0,0,0, and mirrored at the end."""
import os,sys,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('HOLD','lamp');sys.path[:0]=[HERE,os.path.join(HERE,'..','hand')]
import hand as H
from pose import norm,rot
from scipy.optimize import minimize
from scipy.spatial import cKDTree
un=H.un;r=H.r;J=H.J0
BAR=.115;RF=[.098,.090,.094,.090,.078];RM=[.088,.080,.083,.080,.070];RD=[.082,.070,.072,.070,.062]   # how thick the handle is, and every finger in its three parts
pt=lambda k,j:H.at(r,f'finger{k}-{min(j,3)}.L',J[k-1,j-1] if j<4 else J[k-1,3])
def knuckles(off=0):
    """the line of the knuckles, lying flat: along it the handle runs"""
    d=pt(2,1)-pt(5,1);d=d*[1,0,1];return un(d)
def away(p,c,b):
    """distance of points from the handle through c along b"""
    q=np.atleast_2d(p)-c;q=q-np.outer(q@b,b);return norm(q,axis=1)
def grasp():
    """four fingers closed around the handle: every part of a finger lies against it, none goes through"""
    x0=[74,80,46,77,82,46,80,84,44,84,84,42,.0,.0]
    def setup(x):
        H.solve(np.array(x[:12]).reshape(4,3),[0,0,0,10,10],(2,0,-2,-5));b=knuckles();m=np.mean([pt(k,1) for k in range(2,6)],0);u=un(un(H.FD)-b*(un(H.FD)@b));n=un(np.cross(b,u));n=n*np.sign(n@H.PN);return b,m+u*(.17+x[12])+n*(.21+x[13]),u,n
    def cost(x):
        b,c,u,n=setup(x);e=0
        for k in range(2,6):
            a,p,d,t=[pt(k,j) for j in(1,2,3,4)];s=np.linspace(.35,1,6)[:,None];e+=(away(a+(p-a)*s,c,b).min()-BAR-RF[k-1])**2+1.2*(away(p+(d-p)*.5,c,b)[0]-BAR-RM[k-1])**2+1.0*(away(d+(t-d)*.55,c,b)[0]-BAR-RD[k-1])**2
        q=np.array(x[:12]).reshape(4,3);return 40*e+2e-5*((q-[78,83,45])**2).sum()+4e-4*(np.maximum(0,q[:,2]-62)**2).sum()+2e-4*((q[1:]-q[:-1])**2).sum()
    o=minimize(cost,x0,method='Powell',options=dict(maxiter=9000,xtol=1e-3,ftol=1e-6));b,c,u,n=setup(o.x);print('fingers fit, rest %.3f'%o.fun,o.x.round(1));return o.x,b,c,u,n
def thumb(x,b,c,u,n):
    """the thumb closes the ring: its tip lies on the index finger (bends below zero close it)"""
    bend=np.array(x[:12]).reshape(4,3)
    def cost(t):
        H.solve(bend,t,(2,0,-2,-5));p,d,e=pt(2,2),pt(2,3),pt(2,4);m=d*.75+e*.25;o=un((m-c)-b*((m-c)@b));top=m+o*(RD[1]+RD[0]+.004)+b*.06;tip=pt(1,4);a=pt(1,3);root=pt(1,2);go=un(np.cross(b,o));go=go*np.sign(go@(tip-a) or 1);nail=r.R['finger1-3.L']@H.TN
        s=np.linspace(0,1,5)[:,None];near=min(away(a+(tip-a)*s,c,b).min()-BAR-RD[0],away(root+(a-root)*s,c,b).min()-BAR-RF[0]);idx=np.concatenate([pt(2,1)+(p-pt(2,1))*s,p+(d-p)*s]);th=np.concatenate([root+(a-root)*s,a+(tip-a)*s]);gap=min(norm(th-i,axis=1).min() for i in idx)-RF[0]-RM[1]+.012
        return 22*norm(tip-top)**2+.25*(1-un(tip-a)@go)+60*min(0,near)**2+60*min(0,gap)**2+.25*max(0,.35-nail@o)**2+.42*(t[:3]@t[:3])+3e-3*(max(0,t[3]+3)**2+max(0,-t[3]-50)**2+max(0,t[4]+5)**2+max(0,-t[4]-60)**2)+1e-4*((t[3]+20)**2+(t[4]+28)**2)
    best=None
    for s in([0,0,0,-20,-20],[.4,0,0,-20,-30],[0,.5,0,-20,-30],[0,0,.5,-20,-20],[-.4,.3,0,-30,-30],[.3,-.4,.3,-20,-30],[.3,.3,-.4,-20,-40]):
        o=minimize(cost,s,method='Powell',options=dict(maxiter=5000,xtol=1e-3,ftol=1e-6))
        if best is None or o.fun<best.fun:best=o
    print('thumb fits, rest %.3f'%best.fun,best.x.round(2));H.solve(bend,best.x,(2,0,-2,-5));return best.x
def hold():
    f=HERE+'/lamp-pose.json'
    if os.path.exists(f):q=json.load(open(f));H.solve(np.array(q['bend']),q['thumb'],(2,0,-2,-5));return np.array(q['off']),np.array(q['bar'])
    x,b,c,u,n=grasp();t=thumb(x,b,c,u,n);mid=np.mean([pt(k,2) for k in range(2,6)],0);c=c+b*((mid-c)@b);json.dump(dict(bend=np.array(x[:12]).reshape(4,3).round(2).tolist(),thumb=t.round(3).tolist(),off=(-c).round(4).tolist(),bar=b.round(4).tolist()),open(f,'w'));return -c,b
# ---------- the lantern, in metres, hanging from 0,0,0; x runs along the handle ----------
FLAME=[(-.0165,-.171,0),(.0165,-.171,0)]
def lantern():
    from kit import lathe,rod,block,put,merge,rodhead
    U=(.64,.64);o={};B=o.setdefault('brass',[]);I=o.setdefault('wire',[]);a=np.linspace(0,2*np.pi,37)[:-1];ring=lambda R,y,r,n=8:rod(np.c_[np.cos(a)*R,np.full(36,y),np.sin(a)*R],r,n,closed=True);turn=lambda p,n=40,**k:lathe(p,n,U,**k)
    o['grip']=[put(lathe([(.0,-.0485),(.0078,-.0485),(.0098,-.0465),(.0102,-.043),(.0098,-.040),(.0108,-.036),(.0116,-.015),(.0117,.0),(.0116,.015),(.0108,.036),(.0098,.040),(.0102,.043),(.0098,.0465),(.0078,.0485),(.0,.0485)],20,(2.4,1.2),.0,.3),rz=-1.5708)]
    for m in(-1,1):
        t=np.linspace(0,1,14);x=np.interp(t,[0,.10,.25,.45,1],[.044,.0535,.0580,.0592,.0578]);y=np.interp(t,[0,.10,.25,.45,1],[0,-.0025,-.0150,-.040,-.1185]);I.append(rod(np.c_[m*x,y,0*x],.0019,8));B.append(put(block(.008,.017,.011,.0025,(1,1,1),.0003,.3,0,.64),m*.0572,-.1165,0));B.append(put(rodhead(.0038),m*.0612,-.1165,0,m*1.5708))
    # cap, chimney, roof
    B.append(turn([(.0118,-.0725),(.0215,-.0700),(.0236,-.0675),(.0232,-.0645),(.0195,-.0585),(.0120,-.0540),(.0045,-.0522),(.0040,-.0500),(.0052,-.0480),(.0040,-.0462),(0,-.0458)],36));B.append(turn([(.0150,-.0960),(.0215,-.0915),(.0228,-.0892),(.0215,-.0868),(.0128,-.0845),(.0122,-.0725)],36))
    B.append(turn([(.0480,-.1265),(.0482,-.1215),(.0535,-.1222),(.0580,-.1214),(.0594,-.1194),(.0585,-.1172),(.0560,-.1158),(.0500,-.1138),(.0410,-.1096),(.0300,-.1032),(.0215,-.0968),(.0170,-.0915)],48))
    for k in range(8):q=k*np.pi/4+.39;B.append(put(put(rodhead(.0019),0,0,0,0,-1.25),np.cos(q)*.0520,-.1144,np.sin(q)*.0520,np.pi/2-q))
    for k in range(10):q=k*np.pi/5;I.append(put(block(.0028,.0078,.0012,.0004,(1,1,1),0,0,-.9,.64),np.cos(q)*.0121,-.0788,np.sin(q)*.0121,np.pi/2-q))
    # the cage around the glass
    for k in range(4):q=k*np.pi/2+np.pi/4;c,s=np.cos(q)*.0512,np.sin(q)*.0512;I.append(rod([[c,-.1205,s],[c,-.150,s],[c,-.180,s],[c,-.2085,s]],.0018,7))
    for y in(-.1485,-.1790):I.append(ring(.0512,y,.0014,6))
    # foot: a rim, the oil, a cap to fill it, a little wheel for the wicks
    B.append(turn([(0,-.2535),(.0560,-.2535),(.0602,-.2522),(.0608,-.2498),(.0590,-.2476),(.0552,-.2462),(.0562,-.2425),(.0564,-.2290),(.0556,-.2215),(.0540,-.2180),(.0570,-.2160),(.0592,-.2132),(.0590,-.2105),(.0560,-.2085),(.0490,-.2070),(.0480,-.2025)],48));B.append(turn([(.0470,-.2045),(.0120,-.2035),(0,-.2030)],36,tone=-.3))
    B.append(put(turn([(.0070,-.0035),(.0074,.0),(.0074,.0045),(.0055,.0062),(0,.0066)],16),0,-.2325,.0560,0,1.5708));B.append(put(turn([(.0016,-.006),(.0016,.006)],8),.0560*.7071,-.2325,.0560*.7071,.7854,1.5708));B.append(put(turn([(.0,-.0016),(.0068,-.0016),(.0074,.0),(.0068,.0016),(0,.0016)],14),.0615*.7071,-.2325,.0615*.7071,.7854,1.5708))
    for m in(-1,1):B.append(put(turn([(.0068,-.2035),(.0060,-.2005),(.0042,-.1990),(.0040,-.1925),(.0046,-.1915),(.0046,-.1900),(.0030,-.1900),(.0028,-.1930)],16),m*.0165,0,0));I.append(rod([[m*.0165,-.1925,0],[m*.0165,-.1880,0]],[.0022,.0017],7,tone=-.95))
    return {k:merge(v) for k,v in o.items()}
def bake(L,lights,out,wide,extra):
    """how open every point is, and how well it sees the lights; then everything goes to outdir/parts"""
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    sc=rs.EmbreeScene();keep=[TriangleMesh(sc,(q['P'][q['T']]*10).astype(np.float32)) for q in L];J=[];n=96;i=np.arange(n)+.5;z=np.sqrt(1-i/n);f=i*2.399963;D=np.stack([np.sqrt(i/n)*np.cos(f),np.sqrt(i/n)*np.sin(f),z],1);rnd=np.random.default_rng(3)
    for q in L:
        P,N=q['P']*10,q['N'];a=un_(np.cross(N,np.where(np.abs(N[:,:1])<.8,[[1.,0,0]],[[0,1.,0]])));e=np.cross(N,a);ray=np.einsum('rk,nkj->nrj',D,np.stack([a,e,N],1)).reshape(-1,3);o_=np.repeat(P+N*.012,n,0);d=sc.run(o_.astype(np.float32),ray.astype(np.float32),query='DISTANCE');ao=np.sqrt(np.clip(d/1.1,0,1)).reshape(-1,n).mean(1);see=np.zeros(len(P))
        for _ in range(24):w=(np.array(lights[_%2])+rnd.normal(size=3)*wide)*10-P;r_=norm(w,axis=1);see+=sc.run((P+N*.012).astype(np.float32),(w/r_[:,None]).astype(np.float32),np.maximum(r_-.05,0).astype(np.float32),query='OCCLUDED')<0
        by=lambda v:np.uint8(np.clip(v,0,1)*255+.5);C=np.c_[by(ao),by(see/24),by(q['W']*.5+.5),np.full(len(P),255,np.uint8)];g=out+'/parts/'+q['name'];q['P'].astype(np.float32).tofile(g+'.pos');q['N'].astype(np.float32).tofile(g+'.nor');(q['uv']-np.floor(q['uv'].min(0))).astype(np.float32).tofile(g+'.uv');q['T'].astype(np.uint32).tofile(g+'.idx');C.tofile(g+'.col');J.append(dict(name=q['name'],mat=q['name'],uv=1,col=4,**({'tris':5200,'err':.01} if q['name']=='skin' else {'tris':2600,'err':.02} if q['name']=='coat' else {})));print(q['name'].ljust(8),len(P),'points',len(q['T']),'triangles, open %.2f, sees the light %.2f'%(ao.mean(),(see/24).mean()))
    json.dump(dict(bones=[],axes=[],extra=extra,parts=J),open(out+'/parts/parts.json','w'))
def main(out):
    os.makedirs(out+'/parts',exist_ok=True);off,b=hold();A=H.arm(off,out);t=np.arctan2(b[2],b[0]);c,s=np.cos(t),np.sin(t);R=np.array([[c,0,s],[0,1,0],[-s,0,c]])*[[-.1],[.1],[.1]];L=[]
    for p in A:L.append(dict(name=p['name'],P=p['P']@R.T,N=un_(p['N']@(R*10).T),uv=p['uv'],W=np.zeros(len(p['P'])),T=p['T'][:,::-1]))
    for k,(P,N,UV,W,T) in lantern().items():L.append(dict(name=k,P=P,N=un_(N),uv=UV,W=W,T=T))
    bake(L,FLAME,out,(.004,.010,.004),dict(flames=FLAME))
un_=lambda v:v/np.maximum(norm(v,axis=1),1e-9)[:,None]
if __name__=='__main__':main(sys.argv[1])
