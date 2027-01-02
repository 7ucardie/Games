"""python sound.py outdir [name …] : everything you hear on The Spook Ride, worked out from how things ring, squeal and breathe. Uses what tools/crypt/sound.py can do.
Nothing is recorded. Needs numpy, scipy and ffmpeg."""
import sys,os,subprocess,importlib.util,numpy as np
from scipy import signal as ss
q=importlib.util.spec_from_file_location('knocks',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','crypt','sound.py'));K=importlib.util.module_from_spec(q);q.loader.exec_module(K)
SR,N,add,band,noise,ring,burst,grains,mixed,room,metal,chain,bell,choir,moan,slab,bone,wood,stone,D=(getattr(K,k) for k in 'SR N add band noise ring burst grains mixed room metal chain bell choir moan slab bone wood stone D'.split())
R=np.random.default_rng(11)
T=lambda s:np.arange(N(s))/SR
def small(y,wet=.25,tail=.6):return room(y,wet,tail)
def loop(f,period,over=.5):
    """a sound that goes round: f(length) is laid over itself, so that it can start again after `period` seconds without a seam"""
    n=N(period);y=f(period+over);m=N(over);y=y[:n+m].copy();w=np.sqrt(np.linspace(0,1,m));y[:m]=y[:m]*w+y[n:n+m]*w[::-1];y=y[:n];return np.r_[y[-N(.1):],y,y[:N(.1)]]
def voice(f0,s,shape,breath=.2,rough=.0,vib=(5.,.01),drive=1.5):
    """a throat: f0(u) = pitch along the way, shape = [(where it resonates at the start, at the end, how strong, how wide), …]"""
    t=T(s);u=t/s;f=f0(u)*(1+vib[1]*np.sin(2*np.pi*vib[0]*t+1)+.010*band(R.standard_normal(len(t)),None,12)*9);ph=np.cumsum(f)/SR;y=2*(ph%1)-1
    if rough:y*=1-rough*(.5+.5*np.sin(2*np.pi*ph*.5+.9*np.sin(2*np.pi*ph*.25)))
    y=y+breath*R.standard_normal(len(t));o=np.zeros(len(t));B=12;e=np.linspace(0,len(t),B+1).astype(int);X=min(900,len(t)//(2*B)-1)
    for a,b,g,bw in shape:
        z=np.zeros(len(t))
        for i in range(B):
            # the mouth changes shape: twelve fixed shapes that run into each other
            c=a+(b-a)*(i+.5)/B;k=ss.butter(1,[max(50,c-bw/2),c+bw/2],'bandpass',fs=SR,output='sos');lo,hi=max(0,e[i]-X),min(len(t),e[i+1]+X);w=np.ones(hi-lo)
            if i:w[:2*X]=np.sin(np.linspace(0,np.pi/2,2*X))**2
            if i<B-1:w[-2*X:]=np.cos(np.linspace(0,np.pi/2,2*X))**2
            a0=max(0,lo-3000);z[lo:hi]+=ss.sosfilt(k,y[a0:hi])[lo-a0:]*w
        o+=g*z
    return np.tanh(o/np.abs(o).max()*drive)
bow=lambda s,a=.15,b=.3:np.clip(T(s)/a,0,1)**.8*np.clip((s-T(s))/b,0,1)**1.2
# ---------- the cart ----------
def rolling(s):
    """iron wheels on iron rails: rumble, a hum from the axles, and grit"""
    t=T(s);y=band(noise(s),35,170)*1.5+band(noise(s),170,620)*.55;h=sum(g*np.sin(2*np.pi*f*t+.5*np.sin(2*np.pi*3*t)) for f,g in((84,.5),(126,.3),(210,.16)));g=band(noise(s),1500,5200)*(.35+.65*np.clip(band(noise(s),None,16)*9,0,2))*.16;return y+.35*h*(.8+.2*np.sin(2*np.pi*t*2))+g
def joint():
    """two wheels, one after the other, over the gap between two rails"""
    return mixed(.42,*[(ring(np.array([96,143,388,911,1540,2630])*k,[.10,.08,.07,.05,.035,.02],[1.1,.9,.55,.5,.35,.2],.25,.0008),a,g) for a,g,k in((0,1.,1.),(.105,.8,1.05))],(burst(.05,900,5000,.012),0,.3),(burst(.05,900,5000,.012),.105,.25))
def ratchet(s):
    """the pawl falls into the teeth of the chain"""
    o=np.zeros(N(s)+N(.3))
    for i in range(int(s/.25)+1):t=i*.25;k=1+.03*(i%3-1);add(o,ring(np.array([231,412,777,1290,2110,3480])*k,[.10,.09,.07,.05,.035,.02],[1.,.9,.8,.6,.4,.25],.2,.0006),t,.9);add(o,ring(np.array([520,1460,2900])*k,[.03,.02,.015],[.6,.5,.4],.08,.0004),t+.085,.35);add(o,metal(2600*k,.05,.15,3),t+.03,.12)
    return o[:N(s)]+band(noise(s),60,240)*.5
def squeal(s=1.5):
    t=T(s);u=t/s;f=2350*(1-.16*u)+60*np.sin(2*np.pi*7*t);ph=2*np.pi*np.cumsum(f)/SR;y=(np.sin(ph)+.5*np.sin(ph*1.507)+.35*np.sin(ph*2.02))*np.clip(band(R.standard_normal(len(t)),None,18)*10+.7,0,1.6);return (y*.5+band(noise(s),1800,6000)*.14)*np.sin(np.pi*u**.6)**1.3
# ---------- who you meet ----------
def squeak(n,lo,hi,s=.05,gap=.06):
    o=np.zeros(N(n*(s+gap)+.2));t0=0.
    for i in range(n):
        d=s*R.uniform(.7,1.3);t=T(d);u=t/d;f=R.uniform(lo,hi)*(1-.35*u);ph=2*np.pi*np.cumsum(f)/SR;add(o,(np.sin(ph)+.45*np.sin(2*ph)+.25*R.standard_normal(len(t)))*np.sin(np.pi*u)**.7,t0,R.uniform(.5,1.));t0+=d+gap*R.uniform(.5,1.4)
    return o
def leather(n,s=.5):
    """wings"""
    o=np.zeros(N(s+.2));[add(o,band(noise(.07),180,1400)*np.sin(np.pi*np.linspace(0,1,N(.07)))**2,i*s/n+R.uniform(0,.01),1-.5*i/n) for i in range(n)];return o
def rattle(s,n):
    """teeth and ribs"""
    o=np.zeros(N(s)+N(.2))
    for i in range(n):f=R.uniform(900,1900);add(o,ring(np.array([1,1.58,2.31,3.9])*f,[.030,.022,.016,.01],[1,.8,.5,.3],.06,.0003),s*(i+R.uniform(0,.6))/n,R.uniform(.4,1.))
    return o
def smash(big=1.):
    """a bottle: a knock, and then everything falls apart"""
    o=np.zeros(N(1.));add(o,burst(.06,1800,12000,.02),0,1.);add(o,ring(np.array([2210,3370,4890,6650,8100])*big,[.09,.07,.05,.04,.03],[.8,1.,.8,.6,.4],.2,.0002),0,.9)
    for _ in range(38):t=.01+.55*R.random()**1.7;f=R.uniform(2400,8800);add(o,ring([f,f*1.41,f*2.09],[.05,.035,.02],[1,.6,.3],.12,.0002),t,R.uniform(.05,.34)*(1-t))
    add(o,band(noise(.4),300,2400)*np.exp(-T(.4)*12)*np.clip(band(noise(.4),None,40)*8+.5,0,2),.03,.35);return o
def splat():
    o=np.zeros(N(.7));t=T(.16);add(o,np.sin(2*np.pi*np.cumsum(90+150*np.exp(-t*30))/SR)*np.exp(-t*24),0,1.3);add(o,burst(.3,200,1600,.10,.002),0,1.);[add(o,band(noise(.05),400,2600)*np.exp(-T(.05)*70),.03+.4*R.random()**1.5,R.uniform(.1,.5)) for _ in range(16)];return o
def squish():
    o=np.zeros(N(.6));[add(o,band(noise(.08),300+120*i,1500+400*i)*np.sin(np.pi*np.linspace(0,1,N(.08)))**.6,.015+i*.035,.8-.12*i) for i in range(5)];add(o,splat()*.5,0,.6);return o
def hiss(s=.9):t=T(s);return band(noise(s),2600,9500)*(t/s)**.4*np.clip((s-t)/.2,0,1)*(.55+.45*np.clip(np.sin(2*np.pi*38*t)*3,-1,1))
def caw(k=1.):
    o=np.zeros(N(1.));[add(o,voice(lambda u:(520-120*u)*k,.24,[(1150,950,1.,380),(1900,1700,.8,500),(3100,2900,.3,700)],.35,.55,(30,.03),2.2)*bow(.24,.02,.10),i*.34,1-.2*i) for i in range(2)];return o
howl=lambda:voice(lambda u:235+250*np.sin(np.pi*np.clip(u*1.15,0,1))**.7-60*np.clip(u-.75,0,1),2.7,[(420,640,1.,160),(800,1120,.45,220),(2500,2500,.06,500)],.05,0,(4.6,.012))*bow(2.7,.35,1.1)
roar=lambda:voice(lambda u:78+55*np.sin(np.pi*u)**.6,1.5,[(430,640,1.,260),(1050,1250,.8,380),(2450,2400,.5,700)],.55,.75,(17,.05),3.)*bow(1.5,.05,.7)
def wail(a,b,s):return voice(lambda u:a+(b-a)*np.sin(np.pi*u)**.8,s,[(330,620,1.,130),(720,1060,.5,170),(2450,2700,.08,400)],.12,0,(5.4,.022))*bow(s,s*.3,s*.45)
def scream():
    """many strings that slide up to the wrong notes, and a blow on everything there is"""
    s=2.4;t=T(s);o=np.zeros(N(s+.4))
    for i in range(18):f=R.uniform(520,2100);g=np.clip(t/.05,0,1);ph=np.cumsum(f*(.86+.14*g)*(1+.006*np.sin(2*np.pi*R.uniform(5,7)*t)))/SR;add(o,band(2*(ph%1)-1,500,7000)*np.exp(-t*1.6)*np.clip(t/.012,0,1),0,.16)
    add(o,ring([41,58,87,123,175,262],[2.2,1.8,1.5,1.2,.9,.6],[1.4,1.2,1.,.8,.5,.4],2.2,.002),0,1.5);add(o,burst(1.2,40,300,.9,.002),0,1.6);add(o,burst(1.6,2500,11000,1.2,.001),0,.28);return o
def pipes(notes,s,full=1.):
    """the organ in the hall: every note on four ranks, and it takes a moment to speak"""
    t=T(s);o=np.zeros(len(t))
    for m in notes:
        for x,g,a in((.5,.8,.09),(1.,1.,.05),(2.,.55,.035),(3.,.22,.03),(4.,.30,.025)):f=D(m)*x*R.uniform(.9985,1.0015);ph=2*np.pi*f*t;o+=g*full*(np.sin(ph)+.38*np.sin(2*ph+.4)+.24*np.sin(3*ph+.9)+.10*np.sin(5*ph))*np.clip(t/a,0,1)*np.clip((s-t)/.10,0,1)
    return o+band(noise(s),900,3200)*.05*len(notes)*np.clip(t/.1,0,1)*np.clip((s-t)/.1,0,1)
def thunder(s=5.):
    t=T(s);o=band(noise(s),28,150)*np.clip(t/.05,0,1)*np.exp(-t*.9)*2.;[add(o,band(noise(.8),40,520)*np.exp(-T(.8)*5)*np.clip(T(.8)/.02,0,1),R.uniform(0,2.2)**1.,R.uniform(.5,1.6)) for _ in range(9)];return o
S={}
S['pop']=lambda:(small(mixed(.2,(np.sin(2*np.pi*np.cumsum(330+620*np.exp(-T(.09)*55))/SR)*np.exp(-T(.09)*46),0,1.),(burst(.06,900,6500,.014),0,.75),(ring([1480,2260],[.02,.014],[.6,.4],.06,.0004),.045,.18)),.16,.35),.62)
S['roll']=lambda:(loop(rolling,3.),.5)
S['joint']=lambda:(small(joint(),.22,.5),.55)
S['ratchet']=lambda:(loop(lambda s:ratchet(s),2.,.25),.5)
S['brake']=lambda:(small(squeal(),.35,.8),.34)
S['doors']=lambda:(room(mixed(1.5,(wood(1.,.85)*1.2,0,1.),(ring([212,337,520,1180],[.3,.22,.15,.08],[.7,.5,.4,.2],.4,.001),0,.5),(wood(.7,1.1),.34,.55),(K.rope(.5,90,46),.12,.35),(chain(.5,16,1900),.05,.25)),.30,.9),.86)
for i in(0,1):
    S[f'bat{i}']=lambda i=i:(small(mixed(.55,(squeak(3+i,6200,8800,.035,.03),0,.8),(leather(4,.3),.02,.9)),.2,.4),.5)
    S[f'glass{i}']=lambda i=i:(small(smash(1+.13*i),.2,.5),.72)
    S[f'caw{i}']=lambda i=i:(small(caw(1+.14*i),.3,.8),.42)
    S[f'ghost{i}']=lambda i=i:(room(wail(310+70*i,520+120*i,1.9),.9,1.4),.34)
S['flock']=lambda:(room(mixed(2.9,*[(squeak(4,5200,9200,.04,.05),R.uniform(0,2.2),.5) for _ in range(11)],*[(leather(7,.7),R.uniform(0,2.1),.8) for _ in range(9)]),.4,.9),.72)
S['boo']=lambda:(small(mixed(.9,(rattle(.5,15),.0,1.),(voice(lambda u:150+190*(1-u),.5,[(480,300,1.,160),(900,700,.6,200),(2500,2300,.2,400)],.5,.3)*bow(.5,.02,.3),.03,.8)),.28,.6),.50)
S['bones']=lambda:(small(mixed(1.1,(bone(1.,1.),0,1.),(bone(.8,1.15),.10,.7),(bone(.7,.9),.24,.6),(rattle(.5,11),.3,.35)),.2,.6),.74)
S['splat']=lambda:(small(splat(),.16,.4),.72)
S['gone']=lambda:(room(mixed(1.3,(wail(620,210,1.1),0,1.),(band(noise(.9),900,5200)*np.sin(np.pi*T(.9)/.9)**2,0,.22)),.8,1.2),.42)
S['hiss']=lambda:(small(mixed(1.,(hiss(.8),0,1.),(rattle(.6,18)*.35,.05,1.)),.25,.6),.36)
S['squish']=lambda:(small(mixed(.7,(squish(),0,1.),(hiss(.3),.02,.5)),.2,.5),.62)
S['rat']=lambda:(small(squeak(4,2700,3900,.05,.05),.2,.4),.36)
S['groan']=lambda:(room(moan(1.6,82,118),.5,1.),.5)
S['mummy']=lambda:(room(mixed(2.4,(moan(2.1,58,92),0,1.),(band(noise(1.8),300,1600)*bow(1.8,.5,.9),.1,.12)),.6,1.2),.6)
S['howl']=lambda:(room(howl(),.8,1.6),.42)
S['roar']=lambda:(room(roar(),.4,1.),.82)
S['yelp']=lambda:(small(voice(lambda u:420+500*np.sin(np.pi*np.clip(u*1.4,0,1)),.34,[(700,900,1.,300),(1500,1700,.6,400)],.3,.3,(20,.03))*bow(.34,.02,.16),.3,.6),.46)
S['thud']=lambda:(small(mixed(.3,(ring([118,176,263,402],[.09,.07,.05,.03],[1.,.8,.5,.3],.2,.002),0,1.),(burst(.06,300,2600,.014),0,.5)),.15,.3),.6)
S['tock']=lambda:(small(mixed(.25,(ring([640,1110,1830],[.03,.022,.014],[1.,.6,.3],.1,.0005),0,.8),(burst(.03,800,5000,.006),0,.4)),.3,.5),.28)
S['gold']=lambda:(room(mixed(2.2,*[(ring(np.array([1,2.01,2.76,5.4])*D(m),[1.3,.9,.6,.3],[1,.5,.4,.2],1.8,.0006),i*.075,.5) for i,m in enumerate((74,78,81,86,90))]),.5,1.),.52)
S['count']=lambda:(small(ring(np.array([1,2.76,5.4,8.9])*1318.5,[.42,.26,.13,.07],[1,.45,.22,.1],.6,.0005),.25,.4),.26)
S['bite']=lambda:(small(mixed(.8,(splat(),0,.6),(ring([52,78,117],[.5,.4,.3],[1.3,1.,.7],.6,.003),0,1.1),(burst(.3,800,5200,.09,.002),.0,.5)),.3,.6),.85)
S['drop']=lambda:(room(mixed(3.2,(band(noise(3.),250,1500)*(T(3.)/3.)**1.6*np.clip((3.-T(3.))/.35,0,1),0,1.),(band(noise(3.),1500,6500)*(T(3.)/3.)**2.6*np.clip((3.-T(3.))/.3,0,1),0,.45)),.3,.8),.5)
S['thunder']=lambda:(thunder(),.8)
S['organ']=lambda:(room(mixed(3.4,(pipes((38,50,57,62,65,69),1.1),0,1.),(pipes((37,49,55,58,64,70),2.0),1.15,1.1)),.9,2.2),.80)
S['scream']=lambda:(room(scream(),.5,1.5),.97)
S['flash']=lambda:(small(mixed(.9,(ring([1900,3100,4700],[.03,.02,.015],[1,.7,.5],.08,.0003),0,.7),(burst(.7,300,6500,.35,.004),.02,1.1)),.25,.5),.62)
if __name__=='__main__':
    out=sys.argv[1];names=sys.argv[2:] or list(S);os.makedirs(out,exist_ok=True);big=0
    for k in names:
        y,v=S[k]();y=band(y,28);y=y/np.abs(y).max()*v;r=k in('roll','ratchet')
        if not r:e=np.abs(y)>.0015;i=np.flatnonzero(e);y=y[:min(len(y),i[-1]+400)];y[-400:]*=np.linspace(1,0,400)
        p=subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','72k' if len(y)>N(1.2) else '80k',f'{out}/{k}.mp3'],input=y.astype(np.float32).tobytes());b=os.path.getsize(f'{out}/{k}.mp3');big+=b;print(k,'%.2f s'%(len(y)/SR),b//1024,'kB',flush=True)
    print('together',big//1024,'kB')
