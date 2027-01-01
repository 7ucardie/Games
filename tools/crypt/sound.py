"""python sound.py outdir [name …] : every knock, crack and rumble of The Crypt, worked out from how things ring: a blow, the tones that the thing itself gives, loose bits that follow, and the echo of the vault.
Nothing is recorded. Needs numpy, scipy and ffmpeg."""
import sys,os,subprocess,numpy as np
from scipy import signal as ss
SR=44100;R=np.random.default_rng(3);N=lambda s:int(s*SR)
def band(y,lo=None,hi=None,o=2):
    if lo:y=ss.sosfilt(ss.butter(o,lo,'highpass',fs=SR,output='sos'),y)
    if hi:y=ss.sosfilt(ss.butter(o,min(hi,SR*.45),'lowpass',fs=SR,output='sos'),y)
    return y
noise=lambda s:R.standard_normal(N(s))
def add(o,y,at=0.,g=1.):
    i=N(at);j=min(len(o),i+len(y))
    if j>i:o[i:j]+=g*y[:j-i]
    return o
def ring(fs,ds,gs,s,hit=.001,wob=.0):
    """tones that die away; hit = how long the blow touches (soft and long takes the high tones away)"""
    t=np.arange(N(s))/SR;y=np.zeros(len(t))
    for f,d,g in zip(fs,ds,gs):y+=g*np.exp(-t*6.9/d)*np.sin(2*np.pi*f*t*(1+wob*np.exp(-t*30))+R.uniform(0,6.28))
    n=max(2,N(hit));p=np.sin(np.linspace(0,np.pi,n))**2;return ss.fftconvolve(y,p/p.sum())[:len(t)]
def burst(s,lo,hi,d,a=.0008):t=np.arange(N(s))/SR;return band(noise(s),lo,hi)*np.exp(-t*6.9/d)*np.clip(t/a,0,1)
def grains(s,n,lo,hi,when,size=(.002,.010),loud=1.):
    """a shower of small hits; when(u) = moments between 0 and 1"""
    o=np.zeros(N(s)+N(.1))
    for _ in range(n):t=when(R.random())*s;d=R.uniform(*size);f=np.exp(R.uniform(np.log(lo),np.log(hi)));y=burst(d*3,f*.7,f*1.45,d)*R.random()**2;o=add(o,y,t,loud)
    return o
def vault(sec=1.9,dark=3200,pre=.012,seed=9):
    """how the crypt answers: first a few walls, then everything at once; low tones stay longest"""
    q=np.random.default_rng(seed);n=N(sec*1.15);t=np.arange(n)/SR;o=np.zeros(n)
    for lo,hi,k in((40,260,1.15),(260,900,1.),(900,2600,.68),(2600,7000,.36)):o+=band(q.standard_normal(n),lo,hi)*np.exp(-t*6.9/(sec*k))*{40:.9,260:1.,900:.8,2600:.45}[lo]
    o=band(o,None,dark)*np.clip((t-pre)/.03,0,1);o=band(o,110);o/=np.sqrt((o**2).sum())
    for d in(.0071,.0113,.0167,.0239,.0311,.0437):o[N(d)]+=q.choice([-1,1])*.16*np.exp(-d*22)
    return o
IR=vault()
def room(y,wet=.35,tail=1.3,ir=IR):y=np.r_[y,np.zeros(N(tail))];w=ss.fftconvolve(y,ir)[:len(y)];y=y+wet*w;f=N(min(.5,tail*.6));y[-f:]*=np.linspace(1,0,f)**2;return y
# ---------- the three things that come down ----------
def bone(v,k):
    """dry and hollow, and never just one: it clatters"""
    o=np.zeros(N(.55));o=add(o,ring([92*k,141*k,233*k],[.11,.08,.06],[1.,.7,.4],.3,.004),0,.42*v)
    for i in range(int(5+5*v)):
        t=0 if i==0 else R.uniform(.004,.05+.11*v)*(1+i*.10);f=R.uniform(620,1500)*k;m=np.array([1,1.58,2.31,2.94,3.9,5.1])*R.uniform(.97,1.03,6);o=add(o,ring(f*m,np.array([.060,.042,.032,.024,.018,.012])*R.uniform(.7,1.3),[.9,1.,.6,.5,.3,.2],.12,R.uniform(.0003,.0007)),t,(.9 if i==0 else R.uniform(.12,.5))*.55)
        o=add(o,burst(.02,1500,7000,.007),t,.18 if i else .35)
    return o
def wood(v,k):
    """an empty box: the boards, and the air inside"""
    f=np.array([71,104,149,206,287,391,523,688,905,1230,1710])*k;o=np.zeros(N(.8));o=add(o,ring(f*R.uniform(.98,1.02,11),[.26,.23,.19,.16,.12,.095,.075,.055,.04,.028,.02],[1.,1.1,.9,.75,.62,.5,.42,.3,.22,.15,.1],.5,.0016,.02),0,.8);o=add(o,burst(.05,300,3200,.016),0,.42)
    # the lid comes down once more, and the handles
    for t,g in((.072,.30),(.131,.13)):o=add(o,ring(f[3:]*1.07,[.09,.08,.06,.05,.04,.03,.02,.015],[.8,.8,.6,.5,.4,.3,.2,.1],.2,.0012),t*R.uniform(.9,1.1),g*v)
    for _ in range(int(2+3*v)):o=add(o,ring([2140*R.uniform(.9,1.1),3390*R.uniform(.9,1.1),5230],[.07,.05,.03],[.5,.4,.2],.12,.0004),R.uniform(.02,.20),.055*v)
    return o
def stone(v,k):
    """hardly any tone: weight, a crack, grit that rolls away"""
    t=np.arange(N(.5))/SR;o=np.zeros(N(.95));p=np.sin(2*np.pi*np.cumsum(38*k+46*k*np.exp(-t*34))/SR)*np.exp(-t*13);o=add(o,p,0,1.15);o=add(o,burst(.3,60,700,.10,.0015),0,1.0);o=add(o,burst(.09,700,4200,.018),0,.55);o=add(o,ring(np.array([318,497,742,1130,1620,2480])*k*R.uniform(.96,1.04,6),[.055,.045,.034,.026,.018,.012],[.6,.55,.45,.35,.25,.15],.15,.0009),0,.5)
    o=add(o,burst(.22,180,1500,.09,.01),.035,.28*v);return add(o,grains(.42,int(26*v+8),900,6500,lambda u:u**1.8,(.0015,.006)),.02,.32*v)
def rope(s,f0,f1,g=1.):
    """hemp that creaks: it sticks and slips"""
    o=np.zeros(N(s)+N(.06));t=0.
    while t<s:u=t/s;o=add(o,ring(np.array([610,1290,2150])*R.uniform(.94,1.06),[.012,.009,.006],[1.,.7,.4],.03,.0005),t,np.sin(np.pi*u)**.7*R.uniform(.5,1.));t+=1/(f0+(f1-f0)*u)*R.uniform(.8,1.25)
    return band(o,300,3800)*g
def metal(f,d,s=1.,n=5):return ring(f*np.array([1,1.47,2.09,2.56,3.72])[:n]*R.uniform(.99,1.01,n),d*np.array([1,.8,.6,.45,.3])[:n],[1.,.8,.7,.45,.3][:n],s,.0004)
def chain(s,n,f=2300):o=np.zeros(N(s)+N(.2));[add(o,metal(f*R.uniform(.75,1.45),R.uniform(.03,.09),.15,4),R.random()**1.2*s,R.uniform(.15,.6)) for _ in range(n)];return o
def bell(f,s=4.5,v=1.):
    """a church bell: its own tone, the hum below it and the sad third above"""
    p=[(.5,1.,.55),(1.,.72,.9),(1.19,.50,.75),(1.5,.36,.35),(2.,.34,1.),(2.51,.20,.35),(2.66,.18,.30),(3.01,.15,.40),(4.16,.10,.25),(5.43,.07,.16),(6.8,.05,.10)];o=ring([f*q[0] for q in p]+[f*q[0]*1.0023 for q in p[:5]],[s*q[1] for q in p]*1+[s*q[1] for q in p[:5]],[q[2] for q in p]+[q[2]*.5 for q in p[:5]],s,.0011);return v*add(o,burst(.06,1800,7000,.02),0,.25)
VOW=dict(a=[(700,1.,110),(1120,.6,120),(2550,.22,160),(3300,.14,200)],o=[(430,1.,90),(800,.5,100),(2450,.10,160),(3200,.07,200)],u=[(330,1.,80),(740,.28,90),(2300,.05,160),(3000,.03,200)])
def choir(notes,s,a=('u','a'),swell=.45,fall=.5,n=4,breath=.02):
    """a handful of voices on every note, never quite together"""
    L=N(s);t=np.arange(L)/SR;o=np.zeros(L)
    for f in notes:
        for _ in range(n):
            vib=1+.0045*np.sin(2*np.pi*R.uniform(4.6,5.8)*t+R.uniform(0,6.28))*np.clip(t/.6,0,1)+.0016*np.cumsum(R.standard_normal(L))/np.sqrt(np.arange(L)+SR)*1.;ph=np.cumsum(f*R.uniform(.996,1.004)*vib)/SR;y=2*(ph%1)-1+breath*R.standard_normal(L);y=band(y,None,5200,1);u=np.clip(t/(s*.55),0,1);z=np.zeros(L)
            for(f0,g0,b0),(f1,g1,b1) in zip(VOW[a[0]],VOW[a[1]]):
                # two filters that cross over: the mouth opens
                k=R.uniform(.94,1.07);bw=lambda f,b:ss.sosfilt(ss.butter(1,[max(60,(f-b/2)*k),(f+b/2)*k],'bandpass',fs=SR,output='sos'),y);z+=g0*bw(f0,b0)*(1-u)+g1*bw(f1,b1)*u
            e=np.clip(t/(swell*R.uniform(.8,1.25)),0,1)**1.5*np.clip((s-t)/(fall*s),0,1)**1.4;o+=z*e
    return o/np.abs(o).max()
D=lambda m:440*2**((m-69)/12)
def crumble(n):
    """a row falls to dust: it cracks, pours down, and somebody breathes out"""
    s=.95+.16*n;o=np.zeros(N(s+1.1));add(o,burst(.5,40,240,.34,.02),0,1.1+.25*n);add(o,grains(s,int(130+70*n),500,7500,lambda u:.02+u**1.5*.9,(.0015,.011)),0,.62);add(o,grains(s*.6,int(18+12*n),180,900,lambda u:u**1.3,(.008,.03)),.01,1.0)
    for _ in range(4+3*n):add(o,ring(np.array([1,1.6,2.3])*R.uniform(700,1700),[.05,.035,.02],[1,.8,.5],.1,.0005),R.random()**1.4*s*.55,.20)
    y=np.zeros(len(o));t=np.arange(N(s))/SR;y[:len(t)]=band(noise(s),900,5200)*np.sin(np.pi*np.clip(t/s,0,1))**2;o+=.10*y
    ch=[[62,69],[62,69,74],[62,69,74,77],[62,69,74,77,81]][n-1];c=choir([D(m) for m in ch],s+.9,('u','a'),.30,.65,3,.05);return add(o,c,.10,.20+.045*n)
def slab(s):
    """stone that slides over stone"""
    L=N(s);t=np.arange(L)/SR;sl=np.abs(band(R.standard_normal(L),None,22));sl/=sl.max();e=np.sin(np.pi*np.clip(t/s,0,1))**.5;return (band(noise(s),70,420)*1.3+band(noise(s),500,2400)*.45*sl)*e*(.5+.8*sl)
def moan(s,f0,f1,v=1.):
    L=N(s);t=np.arange(L)/SR;u=t/s;f=f0+(f1-f0)*np.sin(np.pi*u)**1.2;f=f*(1+.03*np.sin(2*np.pi*5.1*t)+.012*band(R.standard_normal(L),None,8)*12);ph=np.cumsum(f)/SR;y=(2*(ph%1)-1)*.7+.3*np.sin(2*np.pi*ph*2)+.35*R.standard_normal(L);o=np.zeros(L)
    for fc,g,b in((380,1.,90),(860,.7,130),(2300,.25,260)):k=ss.butter(1,[fc-b/2,fc+b/2],'bandpass',fs=SR,output='sos');o+=g*ss.sosfilt(k,y)
    o=o*np.sin(np.pi*u)**.6;return v*o/np.abs(o).max()
def mixed(sec,*l):
    """l = (sound, when, how loud), …"""
    o=np.zeros(N(sec))
    for y,t,g in l:add(o,y,t,g)
    return o
def inside(k,i):
    """somebody knocks, from the wrong side of the lid"""
    t=np.cumsum([0,.13,.11,.16][:3+i%2])+R.uniform(0,.02,3+i%2);return mixed(1.05,*[(ring(np.array([83,127,181,262,377,560])*k,[.16,.14,.11,.08,.05,.03],[1,1,.8,.6,.35,.2],.35,.005),a,g) for a,g in zip(t,(1.,.7,.9,.5))],(chain(.5,14+4*i),.02,.16))
def whip():t=np.arange(N(.20))/SR;return mixed(.3,(band(noise(.20),250,2600)[:len(t)]*np.sin(np.pi*t/.20)**1.6,0,.8),(rope(.05,300,500),0,.5))
S={}
for i,k in enumerate((1.,1.09,.92)):
    S[f'bone{i}']=lambda k=k:(room(bone(.9,k),.20,.8),.74);S[f'wood{i}']=lambda k=k:(room(wood(.9,k),.22,1.0),.84);S[f'stone{i}']=lambda k=k:(room(stone(1.,k),.20,1.1),.92);S[f'rattle{i}']=lambda k=k,i=i:(room(inside(k,i),.35,.8),.62)
S['move']=lambda:(room(mixed(.14,(rope(.035,150,230),0,.5),(burst(.10,350,1500,.03,.003),0,.25)),.18,.25),.20)
S['turn']=lambda:(room(rope(.10,120,260),.22,.35),.26)
S['stuck']=lambda:(room(ring([190,290,430],[.06,.05,.03],[1,.7,.5],.12,.002),.2,.3),.22)
S['come']=lambda:(room(mixed(.34,(rope(.20,60,34),0,1.),(metal(1870,.06,.12,3),.05,.10)),.35,.7),.16)
S['whip']=lambda:(room(whip(),.2,.3),.26)
S['keep']=lambda:(room(mixed(.45,(slab(.22),0,.5),(ring([150,230,340,520],[.08,.07,.05,.03],[1,.8,.6,.3],.2,.0015),.15,1.)),.3,.6),.42)
for n in(1,2,3,4):S[f'bury{n}']=lambda n=n:(room(crumble(n),.40,.9),.62+.07*n)
S['rise']=lambda:(room(mixed(1.15,(slab(1.0),0,1.),(burst(.9,30,160,.7,.05),0,1.2),(grains(.9,90,600,5000,lambda u:u,(.002,.010)),0,.5)),.4,1.1),.85)
S['wake']=lambda:(room(mixed(2.6,*[(metal(f,.5,.8,5),0,.34) for f in(820,1210,1730)],(chain(.5,26,1700),0,.5),(wood(1.2,.8),.06,1.0),(moan(2.0,150,330),.25,.55),(burst(.6,35,120,.5,.01),0,1.3)),.5,1.4),.95)
S['level']=lambda:(room(bell(174.6,4.2),.42,1.2),.55)
S['whole']=lambda:(room(mixed(5.4,(bell(146.8,5.0),0,1.1),(bell(220.,4.2),.55,.7),(choir([D(m) for m in(50,62,66,69,74,78)],5.0,('o','a'),.5,.45,3),.15,.75)),.55,1.6),.72)
S['over']=lambda:(room(mixed(3.2,(slab(1.5),0,1.),(stone(1.3,.62),1.5,1.9),(burst(1.2,28,110,1.1,.004),1.5,2.2)),.55,2.0),.95)
if __name__=='__main__':
    out=sys.argv[1];names=sys.argv[2:] or list(S);os.makedirs(out,exist_ok=True);big=0
    for k in names:
        y,v=S[k]();y=band(y,28);y=y/np.abs(y).max()*v;e=np.abs(y)>.0015;i=np.flatnonzero(e);y=y[:min(len(y),i[-1]+400)];y[-400:]*=np.linspace(1,0,400);p=subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','72k' if len(y)>N(1.2) else '80k',f'{out}/{k}.mp3'],input=y.astype(np.float32).tobytes());b=os.path.getsize(f'{out}/{k}.mp3');big+=b;print(k,'%.2f s'%(len(y)/SR),b//1024,'kB',flush=True)
    print('together',big//1024,'kB')
