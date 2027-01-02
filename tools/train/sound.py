"""python sound.py outdir [name …] : everything you hear on The Ghost Train, worked out from how things ring, squeal and breathe. Uses what tools/ride/sound.py and tools/crypt/sound.py can do.
Nothing is recorded. Needs numpy, scipy and ffmpeg."""
import sys,os,subprocess,importlib.util,numpy as np
from scipy import signal as ss
q=importlib.util.spec_from_file_location('ride_',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ride','sound.py'));Q=importlib.util.module_from_spec(q);q.loader.exec_module(Q);K=Q.K
SR,N,add,band,noise,ring,burst,mixed,room,metal,chain,bell,choir,moan,bone,wood,stone,D=(getattr(K,k) for k in 'SR N add band noise ring burst mixed room metal chain bell choir moan bone wood stone D'.split());T,small,loop,bow,leather,squeak=(getattr(Q,k) for k in 'T small loop bow leather squeak'.split())
R=np.random.default_rng(21);slow=lambda s,f:band(R.standard_normal(N(s)),None,f);lump=lambda s,f:(lambda y:y/np.abs(y).max())(slow(s,f))
glide=lambda f:2*np.pi*np.cumsum(f)/SR
# ---------- what goes on and on ----------
def rolling(s):
    """iron on iron, fast: the rumble under your feet, the rails that sing, the wheels that are not quite round"""
    t=T(s);y=band(noise(s),28,130)*1.9+band(noise(s),130,520)*.75;sing=sum(g*np.sin(2*np.pi*f*t+1.1*np.sin(2*np.pi*2*t+f)) for f,g in((233,.30),(349,.22),(587,.15),(932,.09),(1480,.05)));beat=.72+.28*np.sin(2*np.pi*6*t)*np.sin(2*np.pi*5*t);grit=band(noise(s),1700,6200)*(.30+.7*np.clip(slow(s,24)*7,0,2))*.20;return y*beat+.30*sing*(.7+.3*np.sin(2*np.pi*3*t))+grit
wind=lambda s:band(noise(s),180,760)*(1+.5*lump(s,3))+band(noise(s),760,3600)*.42*(1+.7*lump(s,5))+band(noise(s),3600,9000)*.13
def scraping(s):
    """the flange of a wheel against the rail: it sticks and slips so fast that it screams"""
    t=T(s);o=np.zeros(len(t))
    for f,g in((1870,1.),(2810,.7),(3740,.45),(4690,.35),(6120,.2)):o+=g*np.sin(glide(f*(1+.008*lump(s,9)+.003*lump(s,40))))
    return o*np.clip(.35+.9*np.abs(lump(s,26)),0,1.3)*.5+band(noise(s),2000,8000)*.55*np.clip(.3+lump(s,40),0,1.2)+band(noise(s),90,400)*.35
def braking(s):
    t=T(s);o=sum(g*np.sin(glide(f*(1+.006*lump(s,7)))) for f,g in((742,1.),(1113,.8),(1790,.55),(2640,.35)));return o*(.55+.45*np.clip(np.sin(2*np.pi*13*t)*2.4,-1,1))*.5+band(noise(s),600,5200)*.55
splash=lambda s:band(noise(s),300,2600)*(.35+.8*np.clip(slow(s,30)*9,0,1.6))+band(noise(s),2600,9000)*.35*np.clip(.2+slow(s,46)*9,0,1.6)+band(noise(s),60,240)*.6
def chuffing(s,beat=.25):
    """four strokes of a large engine, and something that hums along"""
    o=np.zeros(N(s)+N(.5));t=T(.24)
    for i in range(int(round(s/beat))):
        g=1.25 if i%4==0 else .85;e=np.clip(t/.016,0,1)*np.exp(-t*17);add(o,(band(noise(.24),90,1100)*1.3+band(noise(.24),1100,4600)*.34)*e,i*beat,g);add(o,np.sin(glide(64-22*np.clip(t/.1,0,1)))*np.exp(-t*19),i*beat,1.1*g);add(o,metal(410+90*(i%2),.10,.2,4),i*beat+.12,.10)
    return o[:N(s)]
# ---------- once ----------
def whistle(s,near):
    """five pipes that should not be together; the steam has to come up first"""
    t=T(s);u=t/s;p=np.clip(t/.16,0,1)**.7*np.clip((s-t)/.45,0,1)**.8;o=np.zeros(len(t))
    for m,g in((62,1.),(65,.9),(68,.85),(73,.7),(77,.35)):
        f=D(m)*(.94+.06*p)*(1-.05*np.clip((u-.72)/.28,0,1))*(1+.0035*lump(s,16));y=np.sin(glide(f))+.42*np.sin(2*glide(f)+1)+.20*np.sin(3*glide(f))+.10*np.sin(4*glide(f));o+=g*y*(1+.12*lump(s,20))
    return (o*.30+band(noise(s),900,7000)*(.34 if near else .16))*p
def clack(k=1.):
    """two wheels over a gap, at speed"""
    o=np.zeros(N(.4))
    for a,g in((0,1.),(.062,.78)):add(o,ring(np.array([78,121,186,402,931,1610,2720])*k,[.10,.085,.07,.055,.04,.028,.018],[1.2,1.,.7,.55,.4,.25,.15],.25,.0008),a,g);add(o,burst(.045,700,5200,.011),a,.30*g)
    return o
def whoosh(s,lo,hi,at=.42):u=T(s)/s;e=np.exp(-((u-at)/.17)**2);return band(noise(s),lo,hi)*e+band(noise(s),hi,min(12000,hi*3))*e**2*.4
def crash():
    o=np.zeros(N(1.3));add(o,wood(1.,.8)*1.1,0);add(o,metal(310,.5,.9),.0,.55);add(o,metal(470,.4,.8),.07,.45);add(o,chain(.7,26,1500),.05,.55);add(o,burst(.6,60,400,.25,.002),0,1.3);add(o,scraping(.55)*np.exp(-T(.55)*6),.10,.35);return o
def hoot():
    """an owl, somewhere behind the graves"""
    o=np.zeros(N(2.2))
    for a,d,f in((0,.26,372),(.42,.20,362),(.66,.60,352)):t=T(d);add(o,(np.sin(glide(f*(1+.03*np.sin(np.pi*t/d)+.006*np.sin(2*np.pi*11*t))))+.12*np.sin(2*glide(f*np.ones(len(t)))))*np.sin(np.pi*t/d)**.6,a,1.)
    return o
S={}
S['roll']=lambda:(loop(rolling,3.),.5);S['wind']=lambda:(loop(wind,3.),.42);S['scrape']=lambda:(loop(scraping,2.),.34);S['brake']=lambda:(loop(braking,2.),.34);S['water']=lambda:(loop(splash,2.),.42)
S['chuff']=lambda:(loop(lambda s:band(room(chuffing(s+1.),.55,.1)[:N(s)],45,3400),2.,.25),.62)
S['clack0']=lambda:(small(clack(),.25,.4),.5);S['clack1']=lambda:(small(clack(1.09),.25,.4),.5)
S['bell']=lambda:(small(mixed(1.5,*[(ring(np.array([1,2.02,2.74,3.9,5.5])*1174,[1.1,.7,.5,.3,.2],[1,.6,.5,.25,.15],1.1,.0006),i*.17,1-.12*i) for i in range(3)]),.35,.9),.34)
S['whistle']=lambda:(room(band(whistle(1.9,0),None,2300),1.5,1.8),.36);S['shriek']=lambda:(room(whistle(1.25,1),.6,1.4),.62)
S['soul']=lambda:(room(mixed(1.1,(ring(np.array([1,2.76,5.4])*1046.5,[.6,.3,.14],[1,.35,.14],.8,.0008),0,.7),(choir([523.25,784.],.75,('u','a'),.06,.6,2,.10),0,.55),(band(noise(.5),1800,7000)*np.sin(np.pi*T(.5)/.5)**2,0,.10)),.45,.9),.34)
S['duck']=lambda:(small(mixed(.6,(whoosh(.42,160,1500),0,1.),(wood(.3,1.3),.12,.12)),.25,.4),.62)
S['lean']=lambda:(small(mixed(.7,(whoosh(.36,260,2200),0,1.),(chain(.35,9,2100),.10,.28)),.25,.4),.5)
S['axe']=lambda:(small(mixed(.9,(whoosh(.40,500,3600),0,1.),(ring(np.array([1,1.51,2.34,3.2])*1730,[.55,.4,.3,.2],[1,.7,.45,.3],.7,.02),.10,.17)),.35,.7),.56)
S['bats']=lambda:(small(mixed(1.2,*[(squeak(4,5600,9000,.035,.03),R.uniform(0,.5),.45) for _ in range(6)],*[(leather(7,.5),R.uniform(0,.4),1.) for _ in range(7)]),.3,.5),.66)
S['wood']=lambda:(small(mixed(.9,(wood(1.,.85)*1.2,0,1.),(ring([57,83,121],[.4,.3,.2],[1.2,1.,.6],.5,.003),0,.8),(burst(.3,900,6000,.05),.01,.4),*[(burst(.05,1200,5200,.012),.05+.3*R.random(),.35*R.random()) for _ in range(12)]),.25,.5),.84)
S['iron']=lambda:(small(mixed(1.1,(ring(np.array([147,221,349,561,873,1290,2110]),[.9,.8,.6,.45,.3,.2,.1],[1.,1.1,1.,.8,.55,.35,.2],.9,.0012),0,.9),(ring([57,83,121],[.4,.3,.2],[1.2,1.,.6],.5,.003),0,.8),(burst(.1,1200,7000,.02),0,.4)),.3,.6),.8)
S['bone']=lambda:(small(mixed(1.1,(bone(1.,.8),0,1.2),(bone(.8,1.),.07,.8),(ring([57,83,121],[.4,.3,.2],[1.2,1.,.6],.5,.003),0,.8)),.25,.5),.82)
S['stone']=lambda:(small(mixed(1.1,(stone(1.,1.),0,1.1),(ring([57,83,121],[.4,.3,.2],[1.2,1.,.6],.5,.003),0,.6)),.25,.5),.84)
S['spill']=lambda:(small(crash(),.3,.7),.88)
S['points']=lambda:(small(mixed(.8,(ring(np.array([93,187,311,620,1240,2310]),[.28,.22,.17,.12,.07,.04],[1.2,1.,.8,.5,.35,.2],.5,.001),0,1.),(ring(np.array([131,262,430,911]),[.2,.15,.1,.06],[1.,.8,.5,.3],.4,.001),.16,.8),(chain(.25,6,1400),.05,.25)),.35,.6),.56)
S['steam']=lambda:(small(band(noise(1.1),1500,9500)*np.clip(T(1.1)/.05,0,1)*np.exp(-T(1.1)*3.4)+band(noise(1.1),300,1500)*.3*np.exp(-T(1.1)*5),.25,.4),.36)
def through():
    """it does not hit you. It goes through you"""
    s=2.5;t=T(s);e=np.exp(-((t-.78)/.42)**2);o=np.zeros(N(s)+N(.4));d=1.09-.20/(1+np.exp(-(t-.80)*16));o[:len(t)]+=(band(noise(s),30,190)*2.4+band(noise(s),190,1900)*.85+band(noise(s),1900,7000)*.22)*e
    for m,g in((50,1.),(56,.8),(61,.7),(65,.5),(68,.4)):o[:len(t)]+=.16*g*(np.sin(glide(D(m)*d))+.5*np.sin(2*glide(D(m)*d))+.25*np.sin(3*glide(D(m)*d)))*e**.7
    add(o,choir([D(62),D(65),D(68)],1.7,('a','o'),.45,.6,3,.1),.10,.55);[add(o,chuffing(.25),.30+i*.115,.55*np.exp(-((.30+i*.115-.78)/.35)**2)) for i in range(9)];return o
S['through']=lambda:(room(through(),.45,1.4),.92)
S['gone']=lambda:(room(mixed(3.,(choir([D(74),D(70),D(65)],2.4,('a','u'),.10,.9,3,.25)*(1-.4*T(2.4)/2.4),0,1.),(band(noise(2.2),700,5200)*np.exp(-T(2.2)*1.6),0,.30),*[(ring([f,f*2.76],[.7,.3],[1,.3],.8,.0006),.1+i*.11,.10) for i,f in enumerate((2093,1865,1568,1397,1175,1047,932,784))]),.8,1.6),.5)
S['out']=lambda:(room(mixed(4.6,(band(noise(2.2),120,700)*np.exp(-T(2.2)*2.2),0,.5),(hoot(),1.1,.30),(band(bell(196.,3.6),None,1400),.25,.34)),.8,1.6),.42)
S['horn']=lambda:(small(mixed(1.5,*[((lambda d,f:(2*((f*T(d))%1)-1)*np.clip(T(d)/.02,0,1)*np.clip((d-T(d))/.06,0,1))(d,D(m)),a,.5) for m,a,d in((62,0,.13),(65,.15,.13),(69,.30,.13),(74,.45,.62),(69,.45,.62),(65,.45,.62))]),.4,.8),.34)
if __name__=='__main__':
    out=sys.argv[1];names=sys.argv[2:] or list(S);os.makedirs(out,exist_ok=True);big=0
    for k in names:
        y,v=S[k]();y=band(y,28);y=band(y,None,3600 if k=='horn' else 15000);y=y/np.abs(y).max()*v;r=k in('roll','wind','scrape','brake','water','chuff')
        if not r:e=np.abs(y)>.0015;i=np.flatnonzero(e);y=y[:min(len(y),i[-1]+400)];y[-400:]*=np.linspace(1,0,400)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','72k' if len(y)>N(1.2) else '80k',f'{out}/{k}.mp3'],input=y.astype(np.float32).tobytes());b=os.path.getsize(f'{out}/{k}.mp3');big+=b;print(k,'%.2f s'%(len(y)/SR),b//1024,'kB, loud %.3f'%np.sqrt((y**2).mean()),flush=True)
    print('together',big//1024,'kB')
