"""python sound.py outdir [name …] : what you hear in the nursery: small feet on old boards, wood and china, the music box, and what the dolls have to say.
Nothing is recorded. Uses what tools/organ/sound.py and tools/crypt/sound.py can do. Needs numpy, scipy and ffmpeg."""
import sys,os,subprocess,importlib.util,numpy as np
from scipy import signal as ss
q=importlib.util.spec_from_file_location('organ_',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','organ','sound.py'));O_=importlib.util.module_from_spec(q);q.loader.exec_module(O_);K=O_.K
SR,N,add,band,noise,ring,burst,mixed=(getattr(K,k) for k in 'SR N add band noise ring burst mixed'.split());T=O_.T;creak=O_.creak;cloth=O_.cloth;slow=O_.slow
R=np.random.default_rng(58);IR=K.vault(.62,5200,.006,4)
def room(y,wet=.22,tail=.5):return K.room(y,wet,tail,IR)
def both(*l):
    """all at the same time, as long as the longest"""
    o=np.zeros(max(len(y) for y in l));[add(o,y) for y in l];return o
# ---------- feet ----------
def boards(k=1.,v=1.):
    """the floor answers: old boards over a hollow"""
    return v*ring(np.array([96,148,233,342,517])*k,[.11,.09,.06,.04,.025],[1.,.8,.55,.35,.2],.26,.004)
def heel(k=1.,hard=1.):return both(ring(np.array([612,1130,1985,3240])*k,[.030,.022,.014,.008],[1.,.7,.45,.25],.10,.0006)*.5*hard,burst(.03,1500,7000,.004,.0005)*.30*hard)
def tap(k=1.,v=1.,hard=1.):return v*mixed(.34,(heel(k,hard),0,1.),(boards(k*.98),.001,.75),(heel(k*1.06,hard),.034,.35))
clink=lambda k=1.,v=1.:v*ring(np.array([2310,3870,5630,7420])*k,[.16,.11,.07,.05],[1.,.6,.4,.2],.3,.0004)
def drag(s,lo=350,hi=2600):t=T(s);return band(noise(s),lo,hi)*np.clip(slow(s,26)+.55,0,1)*np.sin(np.pi*t/s)**.7
def slap(k=1.):return both(burst(.09,220,1500,.018,.002)*.9,burst(.05,1500,5200,.007,.001)*.3)
def jingle(s,n,lo=2400,hi=5200):
    """small round bells"""
    o=np.zeros(N(s)+N(.5))
    for _ in range(n):f=R.uniform(lo,hi);add(o,ring([f,f*1.53,f*2.31],[.22,.14,.08],[1.,.45,.2],.45,.0004),R.random()**1.5*s,R.uniform(.15,.7))
    return o
key=lambda n,gap=.052:mixed(n*gap+.2,*[(both(ring(np.array([1840,2960,4450])*R.uniform(.95,1.05),[.02,.014,.01],[1.,.6,.3],.06,.0004),burst(.02,2000,8000,.003,.0004)*.4),i*gap,R.uniform(.6,1.)) for i in range(n)])
# ---------- voices of dolls: a reed and a mouth ----------
def voice(s,f0,form,gain=(1.,.7,.35,.2),rough=.01,air=.06,tilt=-9.,env=None):
    """f0 and every formant may change along the way: a value, or a list that is spread over the time"""
    t=T(s);u=t/s;cur=lambda v:np.interp(u,np.linspace(0,1,len(v)),v) if np.ndim(v) else np.full(len(t),float(v));f=cur(f0)*(1+rough*slow(s,38));ph=np.cumsum(f)/SR;y=np.zeros(len(t));m=f.mean();F=[cur(v) for v in form]
    for h in range(1,int(min(60,9000/m))+1):
        a=10**(tilt*np.log2(h)/20);amp=sum(g/(1+((h*f-c)/(70+.07*c))**2) for g,c in zip(gain,F));y+=a*amp*np.sin(2*np.pi*h*ph)
    y+=air*sum(g*ss.sosfilt(ss.butter(2,[max(60,np.mean(c)*.85),np.mean(c)*1.18],'bandpass',fs=SR,output='sos'),noise(s)[:len(t)]) for g,c in zip(gain,F));e=np.sin(np.pi*u)**.5 if env is None else np.interp(u,*env);return y*e
def giggle():
    """a child behind you: six small breaths that fall"""
    o=np.zeros(N(1.9));t=.0
    for i in range(7):f=560-26*i+R.uniform(-15,15);d=.078+.004*i;add(o,voice(d,[f*1.10,f,f*.86],([430,520,480],[2500,2350,2150],3300,4300),(1.,.55,.4,.25),.02,.16,-8,([0,.12,.6,1],[0,1,.75,0])),t,1.-.07*i);add(o,band(noise(.06),1800,7000)*np.sin(np.pi*T(.06)/.06),t-.045 if t>.05 else 0,.05);t+=.150+.010*i
    return o
def mama():
    """the voice box of an old doll: a reed that says ma-ma when you tip it"""
    o=np.zeros(N(1.9))
    for a,d,f in((0,.48,410),(.62,.72,388)):add(o,voice(d,[f*.94,f*1.04,f*1.02,f*.90],([280,900,980,760],[1050,1480,1500,1250],[2500,2700,2750,2600],3900),(1.,.8,.5,.3),.03,.05,-5.5,([0,.10,.22,.75,1],[0,.35,1,.75,0])),a)
    return both(o,.03*creak(.9,60,90,1.8))
def growler():
    """a bear with a growler in his belly: you tip him over and the air goes out"""
    return voice(1.5,[92,112,104,82,66],([320,520,600,430,300],[820,1050,1000,850,700],2300,3300),(1.,.8,.3,.15),.05,.10,-5,([0,.10,.35,.8,1],[0,.8,1,.55,0]))*(1+.35*np.sign(np.sin(2*np.pi*27*T(1.5))))
def teeth(n=6):return mixed(1.1,*[(both(ring(np.array([742,1283,2110,3390])*(1.,1.07)[i%2],[.045,.032,.02,.012],[1.,.8,.5,.3],.12,.0005),burst(.03,900,6000,.005,.0004)*.4,boards(1.5,.25)),a,g) for i,(a,g) in enumerate(zip(np.cumsum([0,.13,.11,.10,.09,.16,.30])[:n],(1.,.7,.9,.7,1.,.8)))])
# ---------- the music box ----------
def tine(f,v=1.,s=2.6):
    """a steel tooth that is plucked: one clear tone and a few that are far too high for it"""
    d=np.clip(2.1*(880/f)**.55,.5,2.6);t=T(s);y=np.exp(-t*6.9/d)*np.sin(2*np.pi*f*t)+.30*np.exp(-t*6.9/(d*.55))*np.sin(2*np.pi*2*f*t*1.0007)
    for r,g,k in((6.27,.16,.16),(8.9,.05,.09),(17.55,.035,.05)):
        if f*r<16000:y+=g*np.exp(-t*6.9/(d*k))*np.sin(2*np.pi*f*r*t+1.)
    y*=np.clip(t/.0009,0,1);c=burst(.02,1800,9000,.0035,.0003)*.10;y[:len(c)]+=c;return y*v
P={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())};hz=lambda n:440*2**((P[n[:-1]]+12*(int(n[-1])+1)-69)/12)
BEAT=.4
#: the melody, bar by bar: (note, beats); and the chord under it
A1=[[('B5',2),('E6',1)],[('G6',2),('F#6',1)],[('E6',2),('B5',1)],[('C6',3)],[('C6',2),('E6',1)],[('A6',2),('G6',1)],[('F#6',1),('E6',1),('D#6',1)],[('E6',3)]]
A2=A1[:5]+[[('B6',2),('A6',1)],[('G6',1),('F#6',1),('D#6',1)],[('E6',3)]]
B_=[[('D6',1.5),('E6',.5),('D6',1)],[('B5',2),('G5',1)],[('F#6',1.5),('G6',.5),('F#6',1)],[('D6',3)],[('C6',1.5),('D6',.5),('C6',1)],[('A5',2),('F#6',1)],[('E6',1),('D#6',1),('F#6',1)],[('B5',3)]]
A3=A1[:4]+[[('C6',1),('E6',1),('A6',1)],[('C7',2),('B6',1)],[('F#6',1),('G6',.5),('F#6',.5),('D#6',1)],[('E6',3)]]
CH=dict(Em=('E4','B4','G5'),Am=('A4','E5','C5'),B7=('B4','D#5','A5'),G=('G4','D5','B4'),D=('D5','F#5','A4'),F=('F5','A4','C5'))
CHORD='Em Em Em Am Am Am B7 Em Em Em Em Am Am B7 B7 Em G G D D Am D B7 B7 Em Em Em Am Am Am B7 Em'.split()
def box():
    """32 bars of a waltz that somebody has wound up too often; gives exactly one round, ready to go round and round"""
    n=N(32*3*BEAT);L=n*2+N(4);o=np.zeros(L);rb=np.random.default_rng(7);late=rb.normal(0,.006,400);k=0
    for turn in(0,1):
        for b,(bar,c) in enumerate(zip(A1+A2+B_+A3,CHORD)):
            t0=(turn*96+b*3)*BEAT;x=0
            for note,d in bar:add(o,tine(hz(note),.9+.1*(x==0)),t0+x*BEAT+abs(late[k%400]),1.);k+=1;x+=d
            lo,m,h=CH[c];add(o,tine(hz(lo),.50),t0+abs(late[k%400]));add(o,tine(hz(m),.26),t0+BEAT);add(o,tine(hz(h),.26),t0+2*BEAT);k+=1
            if b in(19,23):add(o,tine(hz('F6' if b==19 else 'C6'),.22),t0+2.5*BEAT)   # a tooth that is bent
    tick=burst(.012,2500,9000,.002,.0003)
    for i in range(int(L/SR/.1)):add(o,tick,i*.1+rb.uniform(0,.004),.018*rb.random())
    o=band(o,180,11000);w=ss.fftconvolve(o,IR)[:L];o=o+.35*w;y=o[n-N(.1):2*n+N(.35)].copy();return y
S={}
S['step-clara']=lambda:(room(mixed(.9,(tap(1.0),0,1.),(tap(1.07,.8),.21,1.))),.62)
S['step-twin']=lambda:(room(mixed(1.1,(tap(.94),0,1.),(drag(.34),.14,.40),(tap(1.02,.6),.45,1.),(clink(.9,.10),.02,1.),(clink(1.1,.07),.47,1.))),.60)
S['step-bear']=lambda:(room(mixed(1.0,(boards(.72),0,1.),(burst(.16,45,260,.05,.006),0,1.2),(cloth(.34),.02,.30),(boards(.78,.8),.34,1.),(burst(.16,45,260,.05,.006),.34,1.),(cloth(.30),.35,.24))),.66)
S['step-baby']=lambda:(room(mixed(1.0,(slap(),0,1.),(boards(1.25,.4),0,1.),(cloth(.3),.05,.22),(slap(1.1),.19,.85),(drag(.20,500,3200),.28,.25),(boards(1.1,.5),.36,1.),(burst(.1,80,420,.03,.004),.36,.7))),.58)
S['step-soldier']=lambda:(room(mixed(1.1,(boards(1.05),0,1.2),(ring([421,733,1190,1830],[.05,.035,.025,.015],[1.,.8,.5,.3],.16,.0006),0,.9),(key(5),.10,.16),(boards(1.0),.42,1.2),(ring([402,711,1150,1790],[.05,.035,.025,.015],[1.,.8,.5,.3],.16,.0006),.42,.9))),.70)
S['step-jester']=lambda:(room(mixed(1.4,(slap(),0,.7),(boards(.95,.6),0,1.),(jingle(.22,8),.0,.24),(slap(1.05),.27,.6),(boards(1.0,.5),.27,1.),(jingle(.30,10),.26,.26))),.55)
S['away']=lambda:(room(mixed(1.5,*[(tap(1.25+.03*i,.9-.09*i),.10+.085*i,1.) for i in range(9)],(band(noise(.5),200,1800)*np.sin(np.pi*T(.5)/.5)**2,0,.35))),.50)
S['take']=lambda:(room(mixed(.35,(drag(.10,500,2600),0,.35),(ring([520,910,1540],[.03,.02,.012],[1.,.6,.3],.09,.0006),.06,.6)),.15,.3),.34)
S['wood']=lambda:(room(mixed(.5,(ring([318,561,942,1480,2270],[.07,.05,.035,.022,.012],[1.,.8,.55,.35,.2],.24,.0009),0,1.),(ring([342,590,975],[.05,.035,.022],[1.,.7,.4],.16,.0009),.055,.35)),.20,.35),.55)
S['metal']=lambda:(room(mixed(.9,(ring([418,1013,1687,2590,3720],[.30,.22,.16,.10,.07],[.8,1.,.7,.4,.25],.6,.0006),0,.7),(ring([318,561,942],[.05,.04,.03],[1.,.8,.5],.16,.0009),0,.7)),.20,.4),.44)
S['china']=lambda:(room(mixed(.7,(ring([1460,2380,3590,5210],[.18,.13,.09,.06],[1.,.7,.45,.25],.4,.0005),0,.55),(ring([330,590,980],[.05,.035,.025],[1.,.7,.4],.14,.0009),0,.8),(clink(1.2,.25),.075,1.),(clink(1.45,.14),.13,1.)),.20,.35),.44)
S['soft']=lambda:(room(mixed(.5,(burst(.14,90,520,.035,.004),0,1.),(cloth(.25),0,.22),(ring([240,410,690],[.05,.035,.02],[1.,.6,.3],.14,.002),.01,.45)),.16,.3),.46)
S['lamp']=lambda:(room(mixed(.9,(ring([2093,4186,6280],[.42,.24,.12],[1.,.25,.1],.8,.0008),.04,.5),(burst(.02,2500,9000,.004,.0004),0,.3)),.25,.5),.20)
S['drag']=lambda:(room(mixed(1.1,(drag(.55,240,1900),0,.8),(creak(.5,38,75,1.3),.03,.5),(ring([318,561,942,1480],[.06,.045,.03,.02],[1.,.8,.5,.3],.2,.0009),.58,.9)),.25,.5),.50)
S['tidy']=lambda:(room(mixed(3.2,*[(tine(hz(n),.8),a,1.) for n,a in(('E5',0),('B5',.10),('E6',.20),('G#6',.30),('B6',.40),('E7',.52),('G#5',.52))]),.35,.8),.56)
S['front']=lambda:(room(mixed(1.9,(creak(.95,24,66,1.25),.0,.75),(drag(.5,200,1400),.30,.25),(ring([212,377,640,1010,1620],[.14,.10,.07,.045,.025],[1.,.9,.6,.4,.2],.4,.0014),1.10,1.2),(ring([1380,2210,3300],[.05,.035,.02],[1.,.6,.3],.12,.0005),1.17,.5)),.30,.7),.66)
def sting():
    """a hand on your shoulder: the box breaks, and everything in it sounds at once"""
    o=np.zeros(N(2.6));add(o,burst(.9,28,130,.38,.004),0,2.6);add(o,burst(.35,300,5200,.07,.001),0,.7)
    for i,f in enumerate((311,329.6,466.2,622.3,659.3,932.3,987.8,1318.5,1396.9)):t=T(2.2);add(o,np.sin(2*np.pi*f*t*(1-.035*t))*np.exp(-t*2.3)*np.clip(t/.006,0,1)*(1+.5*np.sign(np.sin(2*np.pi*(11+i)*t))),R.uniform(0,.03),.16)
    for i in range(16):add(o,tine(R.uniform(600,2600),.5,1.2),.04+R.random()**1.6*.8,.35)
    return o
S['sting']=lambda:(room(sting(),.35,1.),.95)
S['giggle']=lambda:(room(giggle(),.26,.7),.50)
S['growl']=lambda:(room(growler(),.30,.6),.60)
S['coo']=lambda:(room(mama(),.30,.6),.46)
S['teeth']=lambda:(room(teeth(),.28,.5),.66)
S['dim']=lambda:(room(mixed(.7,(band(noise(.45),120,900)*np.sin(np.pi*T(.45)/.45)**2*np.clip(slow(.45,30)+.7,0,1.5),0,1.),(burst(.2,900,4000,.05,.02),.05,.15)),.2,.4),.42)
S['relight']=lambda:(room(mixed(.6,(ring([1380,2210,3300],[.03,.02,.012],[1.,.6,.3],.08,.0005),0,.5),(band(noise(.3),400,3600)*np.exp(-T(.3)*14)*np.clip(T(.3)/.02,0,1),.03,.6)),.2,.4),.30)
S['lid']=lambda:(room(mixed(.3,(ring([2210,3710,5400],[.03,.02,.012],[1.,.6,.4],.07,.0004),0,.6),(ring([1980,3400],[.03,.02],[1.,.6],.07,.0004),.07,.5)),.2,.3),.30)
S['heart']=lambda:(mixed(.7,(burst(.22,28,95,.09,.012),0,1.),(burst(.2,28,80,.08,.012),.24,.75)),.62)
S['box']=lambda:(box(),.55)
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True);big=0
    for k in sys.argv[2:] or list(S):
        y,v=S[k]();y=band(band(y,26),None,15000) if k!='box' else y;y=y/np.abs(y).max()*v
        if k!='box':e=np.flatnonzero(np.abs(y)>.0015);y=y[:min(len(y),e[-1]+400)];y[-400:]*=np.linspace(1,0,400)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','64k' if k=='box' else '72k',f'{out}/{k}.mp3'],input=y.astype(np.float32).tobytes());b=os.path.getsize(f'{out}/{k}.mp3');big+=b;print(k.ljust(13),'%.2f s'%(len(y)/SR),b//1024,'kB, loud %.3f'%np.sqrt((y**2).mean()),flush=True)
    print('together',big//1024,'kB')
