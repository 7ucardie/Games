"""Bodies for The Garden Nights: anybody from the free MakeHuman base, standing with the arms beside the body."""
import sys,os,numpy as np;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','count'))
import mh,pose,geo
from pose import rot,frame,log,norm,X,Y,Z
def person(sex='male',old=.3,eth='caucasian',muscle='average',weight='average',extra={},mix=None):
    """old 0 = young, 1 = old; mix = {eth: part} for mixed families"""
    V,T,F=mh.load();child=0
    for e,p in (mix or {eth:1}).items():
        for age,w in(('young',1-old),('old',old)):
            if w*p>0:mh.apply(V,f'macrodetails/{e}-{sex}-{age}',w*p)
    for age,w in(('young',1-old),('old',old)):
        ms=muscle if isinstance(muscle,dict) else {muscle:1};ws=weight if isinstance(weight,dict) else {weight:1}
        for a,x in ms.items():
            for b,y in ws.items():
                if w*x*y>0:mh.apply(V,f'macrodetails/universal-{sex}-{age}-{a}muscle-{b}weight',w*x*y)
    for k,w in extra.items():mh.apply(V,k,w)
    return V,T,F
BONES=[('hips',None,'root'),('spine','hips','spine04'),('chest','spine','spine02'),('neck','chest','neck01'),('head','neck','head')]
for s in'LR':BONES+=[('arm'+s,'chest','upperarm01.'+s),('fore'+s,'arm'+s,'lowerarm01.'+s),('hand'+s,'fore'+s,'wrist.'+s),('leg'+s,'hips','upperleg01.'+s),('shin'+s,'leg'+s,'lowerleg01.'+s),('foot'+s,'shin'+s,'foot.'+s)]
EXTRA=[('tailL','hips'),('tailR','hips'),('back','hips'),('front','hips'),('cape','chest'),('hat','head'),('jaw','head'),('propL','handL'),('propR','handR')] # cloth, hat and jaw: moved by the game
NAMES=[b[0] for b in BONES]+[e[0] for e in EXTRA];ID={n:i for i,n in enumerate(NAMES)};PARENT=[-1 if b[1] is None else ID[b[1]] for b in BONES]+[ID[e[1]] for e in EXTRA]
def stand(V,out=.36,fwd=.10,bend=.10,root=np.zeros(3),legs=5.):
    """arms down, a little away from the body; everything in dm, feet on the floor at y=0"""
    d=np.radians;r=pose.Rig(V);L={}
    for sd,m in(('L',-1),('R',1)):L['upperleg01.'+sd]=rot(Z,m*d(legs));L['foot.'+sd]=rot(Z,-m*d(legs))
    r.solve(L)
    for sd in'LR':
        m=np.array([1 if sd=='L' else -1,1,1.]);cl,u1,u2,f1,f2,wr=[n+'.'+sd for n in['clavicle','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist']];S=r.P[u1];a=norm(r.head[f1]-r.head[u1]);b=norm(r.head[wr]-r.head[f1])
        E=S+a*np.array([out*m[0],-np.sqrt(1-out**2-.02),-.05]);W=E+b*np.array([.10*m[0],-np.sqrt(1-.01-(fwd+bend)**2),fwd+bend]);u0=r.head[f1]-r.head[u1];f0=r.head[wr]-r.head[f1];n0=np.cross(u0,f0);n1=np.cross(E-S,W-E);Ru=frame(E-S,n1)@frame(u0,n0).T;Rf=frame(W-E,n1)@frame(f0,n0).T
        h0=r.tail['metacarpal2.'+sd]-r.head[wr];side=r.tail['metacarpal1.'+sd]-r.tail['metacarpal4.'+sd];p0=np.cross(h0,side)*(1 if sd=='L' else -1);fd=np.array([.03*m[0],-1,.18]);Rh=frame(fd,np.array([-1*m[0],-.1,-.25]))@frame(h0,p0).T;Tw=Rh@Rf.T;ax=(W-E)/norm(W-E);q,an=log(Tw);tw=an*(q@ax);Rp=r.R['shoulder01.'+sd]
        L[u1]=Ru@Rp.T;L[u2]=np.eye(3);L[f1]=rot(ax,tw*.3)@Rf@Ru.T;L[f2]=rot(ax,tw*.45);L[wr]=Rh@(rot(ax,tw*.75)@Rf).T;r.solve(L)
        k=np.array([-1*m[0],-.1,-.25]);k/=norm(k)
        for q in range(2,6):
            for j,an in((1,16),(2,26),(3,18)):L[f'finger{q}-{j}.{sd}']=rot(np.cross(fd/norm(fd),k),d(an))
        r.solve(L)
    P=r.skin(V);low=P[:13380,1].min();P[:,1]-=low
    piv=np.array([r.P[b[2]] for b in BONES]);piv[:,1]-=low;W=np.zeros((len(V),len(NAMES)),np.float32);src={b[2]:i for i,b in enumerate(BONES)}
    def find(n):
        while n is not None:
            if n in src:return src[n]
            if n.startswith('breast') or n in('spine01','clavicle.L','clavicle.R','shoulder01.L','shoulder01.R'):return ID['chest']
            if n in('neck02','neck03'):return ID['neck']
            n=r.B[n]['parent']
        return 0
    for i,n in enumerate(r.names):W[:,find(n)]+=r.M[:,i]
    ex={'tailL':(.9,0,0),'tailR':(-.9,0,0),'back':(0,0,-.6),'front':(0,0,.7)};h=piv[0]
    pv=[piv[0]+np.array([.8,.5,0]),piv[0]+np.array([-.8,.5,0]),piv[0]+np.array([0,.6,-.9]),piv[0]+np.array([0,.6,.9]),np.array([0,piv[ID['neck'],1]-.1,piv[ID['neck'],2]-.6]),piv[ID['head']]+np.array([0,1.6,0]),piv[ID['head']]+np.array([0,-.35,.35]),piv[ID['handL']]+np.array([0,-.95,.18]),piv[ID['handR']]+np.array([0,-.95,.18])]
    return r,P,W,np.concatenate([piv,np.array(pv)])
if __name__=='__main__':
    import look;from PIL import Image
    V,T,F=person('male',.35,extra={'head/head-fat-decr':.4});r,P,W,piv=stand(V);s=look.scene(520,10);a,b,_=look.pick(P,F,['body']);look.mesh('b',a,b,look.skin(),1);print({n:piv[i].round(2).tolist() for n,i in ID.items()});print('height',P[:13380,1].max().round(2))
    for p,q,e in(((-12,20,16),(1,.8,.6),4500),((10,12,16),(1,.8,.6),2500),((4,22,-12),(.5,.65,1),4000)):look.lamp(p,q,e,2)
    for i,(e,t,f) in enumerate([((0,9,44),(0,8.4,0),24),((40,10,8),(0,8.4,0),24),((0,38,34),(0,8,0),24)]):look.camera(e,t,f);look.shot(f'/tmp/_{i}.png')
    c=Image.new('RGB',(1560,520))
    for i in range(3):c.paste(Image.open(f'/tmp/_{i}.png').convert('RGB'),(i*520,0))
    c.save('/home/claude/count/w.png')
