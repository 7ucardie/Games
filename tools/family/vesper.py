"""Count Vesper: the very same man who sits behind the chess board, painted. Needs the parts that KEEP=1 tools/count/make.sh leaves behind."""
from family import *
import json
D=os.environ.get('COUNT','../count/parts')
def part(n):
    J={p['name']:p for p in json.load(open(D+'/parts.json'))['parts']}[n];g=lambda k,t,c:np.fromfile(f'{D}/{n}.{k}',t).reshape(-1,c);o=dict(P=g('pos',np.float32,3).astype(float),F=g('idx',np.uint32,3))
    if J.get('uv'):o['uv']=g('uv',np.float32,2)
    if J.get('col'):o['col']=g('col',np.uint8,J['col'])/255.
    for m in J.get('morphs',[]):o[m]=g(m,np.float32,3).astype(float)
    return o
def hairs(q,n,per,R,wd=1.,jit=.012):
    """the flat locks of the game become real hairs: `per` of them side by side in every lock"""
    P=q['P'].reshape(-1,n,2,3);m=len(P);a,b=P[:,:,0],P[:,:,1];k=np.repeat(np.arange(m),per);u=R.uniform(-.5,.5,(m*per,1,1))*wd;j=R.normal(0,jit,(m*per,1,3))*np.linspace(.3,1,n)[None,:,None];return ((a+b)/2)[k]+(b-a)[k]*u+j,k
def mend(q,far=1.):
    """a point that flew off comes back between its neighbours"""
    P,F=q['P'],q['F'];e=np.linalg.norm(P[F]-P[np.roll(F,-1,1)],axis=-1)>far;c=np.bincount(F[e|np.roll(e,1,1)],minlength=len(P));bad=np.where(c>2)[0]
    for v in bad:n=np.setdiff1d(F[(F==v).any(1)],bad);P[v]=P[n].mean(0)
    return q
def cut(P,F,d):
    """the part of a mesh where d > 0, cut clean along the line d = 0"""
    P=list(map(np.array,P));d=list(d);o=[];seen={}
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in seen:t=d[a]/(d[a]-d[b]);P.append(P[a]*(1-t)+P[b]*t);d.append(0.);seen[k]=len(P)-1
        return seen[k]
    for f in F:
        q=[]
        for a,b in zip(f,np.roll(f,-1)):
            if d[a]>=0:q.append(int(a))
            if (d[a]>=0)!=(d[b]>=0):q.append(mid(int(a),int(b)))
        o+=[[q[0],q[i],q[i+1]] for i in range(1,len(q)-1)]
    return np.array(P),np.array(o)
def paint(quick=False):
    import json,shape,skin,hair
    p=Portrait(quick,4.7);S,R=p.S,p.R;J=json.load(open(D+'/parts.json'));U=1/1.6;A=rotY(.38)@rotX(.07);at=np.array([0,4.25,-7.4]);to=lambda q:((np.asarray(q,float)-at)*U)@A.T
    E=to([e[:3] for e in J['extra']['eyes']]);p.sit=type('o',(),dict(E=E,ER=J['extra']['eyes'][0][3]*U))()
    # his face, painted again at a higher resolution
    h=mend(part('head'));V,T,F=shape.count();L=[(f,t) for f,t in F['body'] if all(V[i,1]>6.25 and abs(V[i,0])<1.35 for i in f)];q=geo.quads([f for f,_ in L]);qt=geo.quads([t for _,t in L]);q,ids=geo.compact(q);qt,it=geo.compact(qt);q2,M=geo.subdiv(q,len(ids));t2,Mt=geo.subdiv(qt,len(it),False);uv=skin.warp(np.asarray(Mt@T[it]));Hr=np.asarray(M@V[ids]);Hn=geo.normals(Hr,geo.tris(q2));sv,si,sj=geo.seams(q2,t2)
    at_,m=skin.raster(uv[sj],geo.tris(sv),np.concatenate([Hr,Hn],1)[si],p.tex);at_=skin.spread(at_,m);H,C,Ro=skin.face(at_[...,:3],at_[...,3:]/np.linalg.norm(at_[...,3:],axis=-1,keepdims=True))
    C=(C*.72+.28*C.mean(-1,keepdims=True))*[1.05,1.08,1.10];sk=S.mat('skin',sub=.30,radius=(.045,.016,.010),tex=S.image(C,'c',True),rtex=S.image(Ro,'r',True),bump=S.image(H,'h',True),dist=1.,strength=.9,spec=.45);p.face=S.mesh('head',to(h['P']),h['F'],sk,uv=h['uv']);p.eyes((.72,.66,.60));say('head')
    def close():
        from studio import B;me=p.face.data;me.vertices.foreach_set('co',B(to(h['P']+h['blink'])).astype(np.float32).ravel());me.update()
    p.close=close
    # hair: black, grey at the temples
    g=part('locks');G,k=hairs(g,10,5 if quick else 18,R,1.25);c=g['col'].reshape(-1,10,2,4)[:,0,0];grey=c[:,2][k][:,None];G=wave(to(G),R,.006,5);ti=np.array([.010,.009,.011])*(1-grey)+np.array([.34,.33,.34])*grey;ti=ti*np.exp(R.normal(0,.25,(len(G),1)));hm=S.hairmat('hair',(.01,.01,.01),.22,.3,.35,attr='tint');S.hair('hair',G,.0032*(1-.5*np.linspace(0,1,10)**3),hm,np.clip(ti,.003,.6))
    g=part('brows');G,k=hairs(g,5,3 if quick else 5,R,2.2,.010);c=g['col'].reshape(-1,5,2,4)[:,0,0];S.hair('brow',to(G),.0026*(1-.8*np.linspace(0,1,5)**2),hm,np.clip(np.array([.010,.009,.010])*np.exp(R.normal(0,.3,(len(G),1)))+.10*c[:,2:3][k],.003,.5));g=part('cap');P_,F_=cut(g['P'],g['F'],(g['col'][:,1]-.5)*.5-.07);S.mesh('cap',to(P_),F_,S.mat('cap',(.006,.006,.007),.7))
    for n,mt in dict(coat=S.mat('coat',(.010,.008,.010),.75,sheen=.6,sheenc=(.45,.35,.40),bump=weave(70,.008)),cape=S.mat('cape',(.009,.007,.010),.8,sheen=.7,sheenc=(.45,.40,.5),bump=weave(70,.007))).items():g=part(n);S.mesh(n,to(g['P']),g['F'],mt)
    mats=dict(silk=S.mat('silk',(.30,.010,.014),.38,spec=.5,sheen=.5,sheenc=(1,.3,.3),bump=weave(240,.0010)),cape=S.mats.get('x') or S.mat('cape2',(.009,.007,.010),.8,sheen=.7,sheenc=(.45,.40,.5)),gold=S.mat('gold',(.82,.54,.20),.24,1.),linen=S.mat('linen',(.66,.62,.55),.75,sub=.1,sheen=.2,bump=weave(110,.005)),lace=S.mat('lace',(.66,.61,.52),.8,sub=.1,alpha=S.image(lacework(1024,128),'lace',True)),ruby=S.mat('ruby',(.45,.004,.012),.05,spec=.9,trans=.4),satin=S.mat('satin',(.022,.008,.012),.35,sheen=.3,bump=weave(240,.0010)),brocade=S.mat('brocade',(.10,.014,.018),.5,sheen=.4,bump=weave(24,.02)),velvet=S.mat('velvet',(.030,.006,.012),.9,sheen=1.,sheenc=(.9,.2,.3)))
    for n,mt in mats.items():
        g=part('x-'+n);uv=g.get('uv')
        if n=='lace':uv=np.c_[uv[:,0]*9,uv[:,1]]
        Q=to(g['P']);k=(np.abs(Q[:,0])<1.15)|(Q[:,1]>-1.0);S.mesh(n,Q,g['F'][k[g['F']].all(1)],mt,uv=uv)
    say('clothes');p.hang((.02,-.36,0),key=950,fill=60,rim=560,side=1,low=5.2);return p
from mourne import weave,lacework
if __name__=='__main__':
    for n in sys.argv[1:]:p=part(n);print(n,{k:v.shape for k,v in p.items()},p['P'].min(0).round(2),p['P'].max(0).round(2))
