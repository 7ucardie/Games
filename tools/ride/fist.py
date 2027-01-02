"""python fist.py outdir : your own right hand around the grip of a cork pistol, with its sleeve. The hand comes from tools/hand, the rest works as in tools/cellar/lamp.py.
The hand is made as a left hand in decimetres, with the middle of the grip at 0,0,0, and mirrored at the end. The pistol is in metres and points to -z."""
import os,sys,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));os.environ['HOLD']='gun';sys.path[:0]=[HERE+'/../crypt',HERE+'/../cellar',HERE+'/../hand']
import lamp as L
from lamp import H,un,r,pt,away,RF,RM,RD,norm,minimize
from pose import rot
BAR=.205;AX=un([0,.90,-.43])   # how thick the grip is, and how it leans
INDEX=[-16,40,30]   # the long finger: along the side, then over the trigger
def setup(x):
    H.solve(np.array([INDEX,*np.array(x[:9]).reshape(3,3)]),[0,0,0,10,10],(7,0,-2,-5));b=un(pt(2,1)-pt(5,1));m=np.mean([pt(k,1) for k in range(3,6)],0);u=un(un(H.FD)-b*(un(H.FD)@b));n=un(np.cross(b,u));n=n*np.sign(n@H.PN);return b,m+u*(-.17+x[9])+n*.305,u,n
def grasp():
    """three fingers closed around the grip; the index finger stays long, it lies on the trigger"""
    def cost(x):
        b,c,u,n=setup(x);e=0
        for k in range(3,6):
            a,p,d,t=[pt(k,j) for j in(1,2,3,4)];s=np.linspace(.35,1,6)[:,None];e+=(away(a+(p-a)*s,c,b).min()-BAR-RF[k-1])**2+1.2*(away(p+(d-p)*.5,c,b)[0]-BAR-RM[k-1])**2+1.0*(away(d+(t-d)*.55,c,b)[0]-BAR-RD[k-1])**2
        q=np.array(x[:9]).reshape(3,3);return 40*e+2e-5*((q-[66,72,42])**2).sum()+4e-4*(np.maximum(0,q[:,2]-62)**2).sum()+2e-4*((q[1:]-q[:-1])**2).sum()
    o=minimize(cost,[64,70,40,66,72,40,68,72,40,0],method='Powell',options=dict(maxiter=9000,xtol=1e-3,ftol=1e-6));print('fingers fit, rest %.3f'%o.fun,o.x.round(1));return o.x,*setup(o.x)
def thumb(x,b,c,u,n):
    """the thumb lies along the other side and points forward"""
    bend=np.array([INDEX,*np.array(x[:9]).reshape(3,3)]);top=c+np.array([.355,.56,-.40]);go=un([-.06,-.10,-1.])
    def cost(t):
        H.solve(bend,t,(7,0,-2,-5));tip=pt(1,4);a=pt(1,3);root=pt(1,2);s=np.linspace(0,1,5)[:,None];q=np.concatenate([root+(a-root)*s,a+(tip-a)*s])-c;nail=r.R['finger1-3.L']@H.TN
        near=min(away(q+c,c,b).min()-BAR-RD[0],0);side=np.minimum(0,np.where((q[:,2]<.06)&(q[:,1]>.40),q[:,0]-.235-RD[0],0)).min();return 14*norm(tip-top)**2+.9*(1-un(tip-a)@go)+60*near**2+60*side**2+.35*max(0,.45-nail[0])**2+.30*(t[:3]@t[:3])+3e-3*(max(0,t[3]-25)**2+max(0,-t[3]-45)**2+max(0,t[4]-12)**2+max(0,-t[4]-50)**2)+1e-4*((t[3]+8)**2+(t[4]+14)**2)
    best=None
    for s in([0,0,0,-20,-20],[.4,0,0,-10,-20],[0,.5,0,-10,-20],[0,0,.5,-20,-20],[-.4,.3,0,-20,-20],[.3,-.4,.3,-10,-20],[.3,.3,-.4,-20,-30],[-.5,-.4,0,-5,-10],[0,-.6,-.4,-5,-10]):
        o=minimize(cost,s,method='Powell',options=dict(maxiter=5000,xtol=1e-3,ftol=1e-6))
        if best is None or o.fun<best.fun:best=o
    print('thumb fits, rest %.3f'%best.fun,best.x.round(2));return best.x
def hold():
    f=HERE+'/fist-pose.json'
    if not os.path.exists(f):
        x,b,c,u,n=grasp();t=thumb(x,b,c,u,n);H.solve(np.array([INDEX,*np.array(x[:9]).reshape(3,3)]),t,(7,0,-2,-5));mid=np.mean([pt(k,2) for k in range(3,6)],0);c=c+b*((mid-c)@b);json.dump(dict(bend=np.array(x[:9]).reshape(3,3).round(2).tolist(),thumb=t.round(3).tolist(),off=(-c).round(4).tolist(),bar=b.round(4).tolist()),open(f,'w'))
    q=json.load(open(f));H.solve(np.array([INDEX,*q['bend']]),q['thumb'],(7,0,-2,-5));return np.array(q['off']),np.array(q['bar'])
def turned():
    """the hand turns until the grip leans as it should"""
    off,b=hold();a=np.cross(b,AX);l=norm(a);return off,rot(a/l*np.arcsin(np.clip(l,-1,1)),np.arcsin(np.clip(l,-1,1))) if l>1e-6 else np.eye(3)
# ---------- the pistol ----------
def pistol():
    from kit import lathe,rod,block,put,merge,rodhead
    from ride import solid,block_
    o={};a=AX;up=.018;P=lambda t,d=0.:(a*t+np.array([0,-d*a[2],d*a[1]])).tolist();Y=lambda *q:[[x,y+up,z-.012] for x,y,z in q];c=block_((-.045,-.13,-.25),(.045,.14,.10),.0042)
    c.on('oak').rod([P(-.072,.012),P(-.045,.005),P(-.010),P(.022),P(.050),P(.078,-.004)],[.0270,.0220,.0200,.0203,.0215,.0240],0,.012);c.egg(P(-.078,.014),(.0290,.0220,.0315),.012);c.rod([P(.080,-.004),*Y((0,.054,-.060),(0,.052,-.150),(0,.051,-.205))],[.0250,.0215,.0178,.0165],.014)
    o['grip']=[solid(c,uv=.9)];B=o.setdefault('brass',[]);I=o.setdefault('wire',[]);U=(.64,.64);turn=lambda p,n=36,**k:lathe(p,n,U,**k);at=lambda s,x,y,z,*q:put(s,x,y+up,z-.012,*q)
    # barrel: rings, a belly, a wide mouth
    B.append(at(turn([(0,-.030),(.0100,-.030),(.0150,-.026),(.0205,-.020),(.0222,-.014),(.0222,.010),(.0212,.014),(.0195,.018),(.0188,.060),(.0182,.110),(.0205,.113),(.0212,.117),(.0205,.121),(.0176,.124),(.0172,.190),(.0192,.193),(.0196,.197),(.0190,.201),(.0172,.205),(.0182,.225),(.0225,.250),(.0292,.268),(.0322,.273),(.0330,.277),(.0322,.281),(.0285,.281),(.0235,.266),(.0180,.240),(.0150,.215),(0,.215)],44),0,.070,-.012,0,-1.5708))
    # the cap under the grip, a plate on both sides, two bands
    e=P(-.104,.018);B.append(put(turn([(0,-.010),(.0130,-.0085),(.0215,-.003),(.0240,.003),(.0230,.008),(.0205,.011)],28),e[0],e[1],e[2],0,np.arctan2(a[2],a[1])))
    for x in(-1,1):
        B.append(at(block(.0035,.030,.062,.0014,(1,2,3),0,.25,0,.64),x*.0228,.056,-.030))
        for y,z in((.064,-.006),(.047,-.054)):I.append(at(rodhead(.0030),x*.0247,y,z,0,0,-x*1.5708))
    for z in(-.100,-.185):B.append(rod(Y(*[[.0188*np.cos(t)*1.03,.0585+.0295*np.sin(t),z] for t in np.linspace(-np.pi*.97,np.pi*.97,26)]),.0026,6))
    # the guard, the trigger, the cock that you pull back
    B.append(rod(Y([0,.034,-.122],[0,.010,-.116],[0,-.008,-.096],[0,-.010,-.072],[0,.002,-.050],[0,.016,-.036]),[.0030,.0028,.0034,.0034,.0028,.0026],8));I.append(rod(Y([0,.036,-.062],[0,.022,-.068],[0,.010,-.066],[0,.000,-.058]),[.0030,.0028,.0026,.0022],8))
    B.append(at(turn([(0,-.006),(.0105,-.006),(.0115,-.004),(.0115,.004),(.0105,.006),(0,.006)],20),.0285,.062,-.018,0,0,1.5708));B.append(rod(Y([.0300,.062,-.018],[.0300,.084,-.006],[.0285,.100,.010],[.0260,.108,.026]),[.0058,.0050,.0042,.0040],9));B.append(at(rodhead(.0060),.0255,.109,.029,0,-.9));I.append(at(rodhead(.0034),.0348,.062,-.018,0,0,-1.5708))
    return {k:merge(v) for k,v in o.items()}
def main(out):
    off,R=turned();os.makedirs(out+'/parts',exist_ok=True);A=H.arm(off,out);Q=np.diag([-.1,.1,.1])@R;q=[]
    for p in A:q.append(dict(name=p['name'],P=p['P']@Q.T,N=L.un_(p['N']@(Q*10).T),uv=p['uv'],W=np.zeros(len(p['P'])),T=p['T'][:,::-1]))
    tip=(Q@(pt(2,4)+off));print('the index finger ends at',tip.round(3),'elbow',(Q@(r.P['lowerarm01.L']+off)).round(3))
    for k,(P,N,UV,W,T) in pistol().items():q.append(dict(name=k,P=P,N=L.un_(N),uv=UV,W=W,T=T))
    # the lantern on the cart shines from in front
    L.bake(q,[(-.25,-.02,-.75),(-.30,.05,-.75)],out,(.05,.06,.05),dict(muzzle=[0,.088,-.305]))
if __name__=='__main__':main(sys.argv[1])
