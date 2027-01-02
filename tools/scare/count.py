"""Count Vesper, woken too early. The very same man as in the portrait (vesper.py) and behind the chess board, but this time he shows his teeth. Needs COUNT=the folder that KEEP=1 tools/count/make.sh leaves behind."""
import sys,os;sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),d) for d in('.','../family')]
import family,vesper,skin
from family import *
from mourne import weave
from wolf import shine
_part=vesper.part;_face=skin.face;_tex={};MOOD={}
def part(n):
    o=_part(n)
    for m,w in MOOD.items():
        if m in o:o['P']=o['P']+w*o[m]
    if n in('x-linen','x-lace'):
        # his cuffs lie on the chess board, and that is not here
        q=((o['P']-np.array([0,4.25,-7.4]))/1.6)@(rotY(.38)@rotX(.07)).T;o['F']=o['F'][(np.abs(q[:,0])<1.)[o['F']].all(1)]
    return o
def face(*a):
    if 'f' not in _tex:_tex['f']=_face(*a)
    return _tex['f']
vesper.part=part;skin.face=face
def build(S,R,o,K=1.):
    """o: open (the mouth), rage (everything else in his face)"""
    op,ra=o.get('open',0),o.get('rage',1);MOOD.clear();MOOD.update(blink=o.get('shut',0),open=op,snarl=.75*ra*min(1,op*1.5),sneer=.95*ra,frown=1.15*ra,slit=-.55*ra,lift=.35*ra);was=family.Studio;family.Studio=lambda *a:S
    try:p=vesper.paint(K<1)
    finally:family.Studio=was
    for x in list(S.sc.objects):
        if x.type in('LIGHT','CAMERA') or x.name.startswith('eye'):family.__dict__.get('bpy',__import__('bpy')).data.objects.remove(x)
    U=1/1.6;A=rotY(.38)@rotX(.07);at=np.array([0,4.25,-7.4]);to=lambda q:((np.asarray(q,float)-at)*U)@A.T;E=p.sit.E;ER=p.sit.ER;right=nz(E[0]-E[1]);right=right*np.sign(right[0]);up=nz(np.array([0,1.,0])-right*right[1]);fw=np.cross(right,up);fw=fw*np.sign(fw[2]);c=E.mean(0)
    # eyes: blood, with a pupil like a slit
    ball=shine(S.mat('eye2',(.7,.1,.1),.07,spec=.8,attr='col',coat=1.,sub=.0),.55)
    for e in E:
        P,F=orb([0,0,0],1,80);g=nz(c+fw*o.get('near',9.)-e);x=nz(np.cross([0,1,0],g));y=np.cross(g,x);a=np.degrees(np.arccos(np.clip(P@g,-1,1)));v=np.exp(-(np.abs(fbm(P,5,3,52)-.5)/.03)**2)*smooth(22,40,a);w_=np.array([.62,.54,.48])*(1-v[:,None])+np.array([.45,.03,.03])*v[:,None];ir=np.array([.80,.035,.012])*(.35+.9*smooth(4,20,a))[:,None]*(.7+.6*noise(np.c_[np.arctan2(P@x,P@y)*7,a*.1,0*a],1.,4))[:,None];k=smooth(25,22,a)[:,None];C=w_*(1-k)+ir*k;C=C*(1-.8*np.exp(-((a-24)/2.4)**2)[:,None]);sl=np.sqrt(((P@x)/.055)**2+((P@y)/.20)**2)<1;C[sl&(P@g>0)]=.003;S.mesh('eye2',P*ER*.995+e,F,ball,col=C)
    iv=S.mat('teeth',(.66,.58,.42),.16,sub=.25,radius=(.03,.02,.01),spec=.7,coat=.5);tg=S.mat('tongue',(.30,.045,.055),.22,sub=.4,spec=.6,coat=.6,bump=weave(40,.02))
    for n,m in(('teeth',iv),('tongue',tg)):q=part(n);S.mesh(n,to(q['P']),q['F'],m)
    # the lower teeth one by one, where the plain row of the game is
    q=part('jaw')['P'];i=np.argsort(-q[:,2])[:40];y=np.percentile(q[i,1],96);z=q[:,2].max();a=np.linspace(-1,1,15);w_=np.abs(q[:,0]).max()*.76;g=np.stack([np.sin(a*1.25)/np.sin(1.25)*w_,np.full(15,y-.10),z-.05-.62*np.abs(a)**2.0],1);W=.86*np.array([.064,.058,.061,.058,.053,.052,.050,.050,.052,.053,.058,.061,.058,.064]);x=np.cumsum(W)-W/2;x=(x-x.mean())/(W.sum()/2);C=np.stack([np.interp(x,a,g[:,k]) for k in range(3)],1);TT=nz(np.gradient(C,axis=0));ou=np.stack([-TT[:,2],0*TT[:,0],TT[:,0]],1);ou*=np.sign(ou[7,2]);th=np.linspace(0,2*np.pi,18,endpoint=False)
    for i in range(14):
        rows=[]
        for v in np.linspace(-.5,1,10):f=1-max(0,v)**4*.5;rows.append(C[i]+[0,(.13+.03*(i in(4,9)))*v,0]+TT[i]*(np.sign(np.cos(th))*np.abs(np.cos(th))**.75*W[i]*1.0*f)[:,None]+ou[i]*(np.sin(th)*.048*f)[:,None])
        e=rows[-1].mean(0);rows+=[rows[-1]*.5+e*.5+[0,.006,0],np.repeat(e[None]+[0,.008,0],18,0)];P,F,_=grid(np.array(rows),True);S.mesh('low',to(P),F,iv)
    P,F,_=grid(__import__('dress').tube((g*[.94,1,1])[2:-2]-[0,.055,.035],.072,14),True);S.mesh('gum',to(P),F,S.mat('gum',(.20,.045,.05),.25,sub=.4,spec=.5,coat=.5));P,F=orb([0,0,0],1,24);S.mesh('throat',to(P*[.50,.50,.12]+[0,y-.05+.25*op,z-.95]),F,S.mat('throat',(.004,.001,.001),1.,spec=0))
    return dict(c=c,fw=fw,right=right,up=up)
if __name__=='__main__':
    from PIL import Image;q=float(os.environ.get('Q','.3'));S=Studio(*(360,540,28) if q<1 else (720,1080,64));R=np.random.default_rng(7);f=build(S,R,dict(open=float(sys.argv[2]) if len(sys.argv)>2 else 1.1,rage=1.),q);say('built');c,fw,rt,up=f['c'],f['fw'],f['right'],f['up'];w=lambda x,y,z:c+rt*x+up*y+fw*z
    S.camera(w(.3,-.9,6.5),w(0,-.40,0),3.4,6.5);S.area(w(-4.5,-4.2,6.),c,330,2.2,(1,.86,.68));S.area(w(4.5,4.,-4.),c,420,2.5,(.60,.78,1));S.area(w(-4.,3.,-4.),c,200,2.,(.7,.85,1));S.area(w(2.5,1.5,8),c,50,4,(.75,.85,1));S.sky((.3,.35,.45),.05)
    x=S.shoot();c=np.clip(x[...,:3],0,None);c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14)+(1-x[...,3:])*.02;Image.fromarray(np.uint8(np.clip(c,0,1)**(1/2.2)*255)).save(sys.argv[1]);say('shot')
