"""The voice of the house. Makes the recordings in lobby/voice/.

An open speech model (Kokoro, Apache 2.0) says the line. After that it is taken apart and rebuilt lower and larger,
with a growl, a beast one octave below, a whisper around it and a big hall. Just before the first word the hall breathes in.

  pip install kokoro-onnx soundfile pyworld scipy numpy        (and ffmpeg for the mp3 files)
  Put kokoro-v1.0.onnx and voices-v1.0.bin next to this file:
  https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0

  python voice.py ghost            all lines (the other two voices are beast and count)
  python voice.py ghost who,in     only these lines
  python voice.py chess            what the Count, the butler and the maid say in The Count's Chess
  python voice.py crypt            the man with the ropes in The Crypt
  python voice.py ride             the man with the loudspeaker at The Spook Ride, and who you meet there
  python voice.py train            the lady of the railway on The Ghost Train
  python voice.py organ            the butler, who whispers while you play The Organ, and how everybody there snores, wakes up and comes for you
  python voice.py dolls            the child who whispers in The Doll's House
  python voice.py throat           everything without words: a laugh, a cough, a gasp, a sigh, and whoever coughs in The Cellar Below

A new line: add it to LINES, run this, and play it with Geluid.stem('name') in lobby/js/main.js.
"""
import os, sys, warnings, numpy as np, soundfile as sf, pyworld as pw, scipy.signal as ss; warnings.filterwarnings('ignore')
from kokoro_onnx import Kokoro
K=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin'); SR=44100; rng=np.random.default_rng(5)
def style(mix): return sum(w*K.get_voice_style(v) for v,w in mix.items())
def speak(parts,mix,lang='en-gb'):
    """parts: (text, speed, pause after it in seconds)"""
    out=[]
    for text,speed,pause in parts:
        a,sr=K.create(text,voice=style(mix),speed=speed,lang=lang); a=a.astype(np.float64); e=np.abs(a)>.012; i=np.flatnonzero(e); a=a[max(0,i[0]-600):i[-1]+1400]; n=300; a[:n]*=np.linspace(0,1,n); a[-1200:]*=np.linspace(1,0,1200)
        out+=[a,np.zeros(int(pause*sr))]
    return np.concatenate(out),sr
def wider(a,sr,gap):  # make the real pauses longer, leave the short stops inside words alone
    e=np.convolve(np.abs(a),np.ones(480)/480,'same')<.008; cut=[]; s0=None
    for j,v in enumerate(e):
        if v and s0 is None: s0=j
        if not v and s0 is not None:
            if j-s0>.12*sr and s0>.2*sr: cut.append((s0+j)//2)
            s0=None
    out=[]; p=0
    for c in cut: out+=[a[p:c],np.zeros(int(gap*sr))]; p=c
    return np.concatenate(out+[a[p:]])
def slow(n,hz,fr=200):  # slow random line, one value per frame
    x=rng.standard_normal(n+200); b,a=ss.butter(2,hz/(fr/2)); y=ss.lfilter(b,a,x)[200:]; return y/(y.std()+1e-9)
class Body:
    def __init__(s,a,sr,stretch=1.):
        s.sr=sr; s.stretch=stretch; s.f,t=pw.harvest(a,sr,f0_floor=62,f0_ceil=290,frame_period=5); s.f=pw.stonemask(a,s.f,t,sr); s.sp=pw.cheaptrick(a,s.f,t,sr); s.ap=pw.d4c(a,s.f,t,sr); s.med=np.median(s.f[s.f>0])
    def make(s,hz,formant,span=.5,shake=.02,breath=0,fall=0,whisper=False):
        T=5.*s.stretch
        n=len(s.f); bins=s.sp.shape[1]; q=np.arange(bins)/formant; sp=np.array([np.interp(q,np.arange(bins),r,right=r[-1]*.02) for r in s.sp]); ap=np.array([np.interp(q,np.arange(bins),r) for r in s.ap])
        if whisper: f=np.zeros(n); ap=np.ones_like(ap)
        else:
            v=s.f>0; f=np.where(v,hz*(np.where(v,s.f,s.med)/s.med)**span,0); f*=1+shake*slow(n,9)+shake*.7*slow(n,28); f*=np.linspace(1+fall,1-fall,n); f=np.where(v,np.maximum(f,30),0); ap=np.clip(ap+breath*np.linspace(.2,1,bins)[None],1e-3,1)
        y=pw.synthesize(f,sp.copy(order='C'),ap.copy(order='C'),s.sr,T); s.last=f; y=ss.resample_poly(y,SR//300,s.sr//300); return y
    def growl(s,y,k,sub=2):  # roughness at a fraction of the pitch: false vocal folds
        t=np.arange(len(y))/SR; f=np.interp(t,np.arange(len(s.last))*.005*s.stretch,np.where(s.last>0,s.last,60)); ph=np.cumsum(f/sub)/SR*2*np.pi; return y*(1-k+k*(.5+.5*np.sin(ph+.6*np.sin(ph*.5)))**1.6*1.6)
def band(y,lo=None,hi=None,o=2):
    if lo: y=ss.sosfilt(ss.butter(o,lo,'highpass',fs=SR,output='sos'),y)
    if hi: y=ss.sosfilt(ss.butter(o,hi,'lowpass',fs=SR,output='sos'),y)
    return y
def peak(y,f,db,q=1.):
    A=10**(db/40); w=2*np.pi*f/SR; al=np.sin(w)/(2*q); return ss.lfilter([1+al*A,-2*np.cos(w),1-al*A],[1+al/A,-2*np.cos(w),1-al/A],y)
def hall(sec=2.6,dark=2600,pre=.035):
    n=int(sec*SR*1.25); t=np.arange(n)/SR; r=[]
    for c in(0,1):
        x=rng.standard_normal(n)*10**(-3*t/sec); lo=band(x,120,dark); mid=band(x,400,dark*2.2)*np.exp(-t*3.2); y=lo+.5*mid
        for _ in range(9): y[int((.006+rng.random()*.05)*SR)]+=rng.choice([-1,1])*6*rng.random()
        y=np.concatenate([np.zeros(int(pre*SR)),y]); r.append(y/np.sqrt((y**2).sum()))
    return r
def fit(y,n): return y[:n] if len(y)>=n else np.concatenate([y,np.zeros(n-len(y))])
def shift(y,s): return np.concatenate([np.zeros(int(s*SR)),y])
def rms(y): e=np.abs(y)>np.abs(y).max()*.05; return np.sqrt((y[e]**2).mean())
def horror(a,sr,o):
    global rng; rng=np.random.default_rng(5)  # the same line always sounds the same
    b=Body(a,sr,o.get('stretch',1.15)); P={'hz':72,'formant':.86,'beast':.5,'whisper':.34,'wet':.36,'swell':.55,'growl':.42,'tail':2.2,'lead':.75,**o}
    main=b.growl(b.make(P['hz'],P['formant'],P.get('span',.5),.018,.1,.05),P['growl']); main/=rms(main)
    beast=b.growl(b.make(P['hz']/2,P['formant']*.84,.4,.03,.05,.05),.55,1); beast=band(np.tanh(beast/rms(beast)*1.6),90,1100); beast/=rms(beast)
    wh=[band(b.make(0,P['formant']*k,whisper=True),900,9000) for k in(1.02,1.12)]; wh=[w/rms(w) for w in wh]
    dbl=b.make(P['hz']*1.035,P['formant']*1.04,.5,.02,.15,.05); dbl/=rms(dbl)
    lead=int(P['lead']*SR); n=lead+len(main)+int(P['tail']*SR); put=lambda y,s=0: fit(np.concatenate([np.zeros(lead),shift(y,s)]),n)
    mid=put(main)+P['beast']*put(beast,.004); mid=peak(peak(np.tanh(mid*.85)*1.05,190,2.5,.8),2300,4.5,.9)
    side=[P['whisper']*put(wh[0],.028)+.3*put(dbl,.019),P['whisper']*put(wh[1],.047)+.3*put(dbl,.034)]
    dry=[mid+s for s in side]; ir=hall(o.get('hall',2.6)); wet=[fit(ss.fftconvolve(band(mid+.8*side[c],140),ir[c]),n) for c in(0,1)]
    # the hall breathes in before the first word
    m=int(.8*SR); first=mid[lead:lead+m][::-1]*np.linspace(0,1,m); sw=[]
    for c in(0,1): w=ss.fftconvolve(first+.5*side[c][lead:lead+m][::-1],ir[c])[:m+lead][::-1]; w=band(w,200,5200); g=np.zeros(n); q=w[-lead-int(.03*SR):]; q=q*np.linspace(0,1,len(q))**1.7; g[lead+int(.03*SR)-len(q):lead+int(.03*SR)]=q[:]; sw.append(g/(np.abs(g).max()+1e-9)*np.abs(mid).max())
    y=np.stack([dry[c]*(1-P['wet']*.4)+wet[c]*P['wet']/rms(wet[c])*rms(mid)+P['swell']*.6*sw[c] for c in(0,1)],1)
    f=int(.5*SR); y[-f:]*=np.linspace(1,0,f)[:,None]**2; y=np.tanh(y/np.abs(y).max()*1.35); return y/np.abs(y).max()*.89
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lobby','voice')
# name: (what it says, speed, extra pause at the dots in seconds)
LINES={'who':('Who... is calling... at this hour?',.7,.22),
 'in':('Come in... Mind the stairs.',.7,.4),
 'back1':('You... came back.',.7,.25),
 'back2':('The house... has missed you.',.72,.25),
 'back3':('Still alive? Come in, then.',.72,.3)}
# the Count at his chess board: closer by, so no breath of the hall and less echo
CHESS={'sit':('Sit down... Let us play.',.74,.3),'check':('Check, my friend.',.8,0),'mate':('Checkmate, my friend.',.78,.1),'queen':('Your queen... is mine.',.74,.25),'lady':('My lady!',.78,0),'won':('Impossible.',.7,0),'caught':('You... saw nothing.',.74,.3),'stole':('What? I touched nothing.',.76,.25),'draw':('It is a draw... How very dull.',.8,.25),'king':('Your king... has fallen.',.7,.25),'midnight':('Midnight.',.62,0),
 # when a piece is taken: by him, or by you
 'took1':('One less.',.72,0),'took2':('That one... is mine.',.74,.2),'took3':('How... delicious.',.72,.2),'lost1':('You will pay... for that.',.74,.2),'lost2':('Careful, my friend.',.76,0),'lost3':('I never liked that one.',.78,0)}
BUTLER={'sit':('Good evening. I shall play for his lordship.',.88,.25),'check':('Check... if I may.',.86,.2),'mate':('Checkmate. Will there be anything else?',.86,.3),'queen':('I shall take the queen, thank you.',.88,0),'lady':('Her ladyship... has left the table.',.84,.2),'won':('Well played. I shall not tell the Count.',.88,.3),'caught':('I was merely... dusting.',.84,.25),'stole':('Nothing is missing, I am sure.',.88,0),'draw':('A draw. How very tidy.',.86,.3),'king':('The king is dead. I shall fetch a cloth.',.86,.35),'midnight':('Midnight.',.74,0),
 'took1':('Pardon me.',.88,0),'took2':('I shall clear that away.',.88,0),'took3':('Most kind of you.',.86,0),'lost1':('As you wish.',.84,0),'lost2':('I shall fetch a brush.',.88,0),'lost3':('His lordship will hear of this.',.88,0)}
MAID={'sit':('Oh! You startled me. Shall we play?',.92,.3),'check':('Check. At least... I think it is.',.9,.25),'mate':('Checkmate? Me? Really?',.9,.25),'queen':('I took your queen. Was that allowed?',.9,.3),'lady':('Oh dear. Not my lady!',.9,.25),'won':('Oh, you have won. I was looking out of the window.',.9,.3),'draw':('Nobody wins. How nice.',.88,.3),'king':('Your king is gone. I am so sorry.',.88,.3),'midnight':('Midnight.',.78,0),
 'took1':('Oh! Sorry.',.92,.15),'took2':('Was somebody using that?',.92,0),'took3':('It came off in my hand.',.92,0),'lost1':('Oh no.',.86,0),'lost2':('I had only just dusted that one.',.92,0),'lost3':('Poor little thing.',.88,0)}
# the man who lets everything down into The Crypt on ropes: he stands at the top of the shaft
DIGGER={'start1':('Mind your head, down there.',.94,0),'start2':('Right then. Here comes the first one.',.94,.12),'start3':("Nice and tidy, please. They'll be here a while.",.94,.12),'two1':('Two at once. Very neat.',.92,.15),'two2':('They do like company.',.92,0),'four1':("Four! You've done this before.",.94,.15),'four2':('Now that... is what I call a funeral.',.92,.1),'restless1':('That one is still kicking. Bury it, quick.',.98,.08),'restless2':('Did that coffin... just knock?',.9,.15),'woke1':("Oh dear. He's up.",.88,.2),'woke2':("I told you he wasn't dead.",.94,0),'count1':('Sweet dreams, my lord.',.86,0),'whole1':('That makes one complete set. Rest in peace.',.9,.2),'whole2':('And there he is, all together again.',.92,0),'high1':('It is getting rather full, down there.',.92,0),'high2':("No more room? That's what they all say.",.94,.15),'over1':("That's it. The crypt is full. I'm going home.",.94,.15),'over2':("Well. At least you won't be lonely.",.9,.2)}
# the man with the tin loudspeaker at The Spook Ride, and two of the household whom you run into there
SHOWMAN={'start1':('Keep your arms and legs inside the cart. You will want them back.',1.0,.16),'start2':('Shoot whatever moves! Except the maid. She has had a long day.',1.02,.14),'start3':('No refunds! Not even for your family.',1.0,.18),'cellar':('The wine cellar! Do help yourself. Everybody else does.',1.0,.16),'queen':('That is Beatrice. She only wants a hug.',.96,.2),'glass':('One of these... is you. Probably.',.94,.22),'drop':('Did I mention... the drop?',.96,.2),'crypt':('Please do not wake the residents. Oh. Too late.',.98,.2),'yard':('Ah! Fresh air. Try not to breathe it.',.98,.18),'maid':('Not the maid!',1.0,0),'good':('Magnificent! I shall need new staff.',1.0,.16),'fine':('Not bad at all! Most of them will recover.',1.0,.16),'poor':('Well. At least you were there.',.96,.2)}
HOST={'staff':('So. You have been shooting... at my staff.',.76,.3),'smile':('Smile.',.66,0)}
HIT={'mind1':('Do you mind?',.9,0),'mind2':('Excuse me!',.94,0)}
# the lady of the railway: you hear her from the horns on the wall of the tunnel
STATION={'start1':('The train now approaching behind you... does not stop here. Or anywhere.',.96,.22),'start2':('Passengers are reminded to keep their heads down. And on.',.98,.2),'start3':('This service has one wagon... no seats... and one stop.',.98,.12),'near':('Please stand clear... of the train behind you.',1.0,.1),'beam':('That was a beam.',.94,0),'lean':('Passengers are kindly asked to lean.',.98,0),'last':('Next stop, the yard. Please take all your belongings with you. And all your limbs.',1.0,.16),'caught1':('We regret to announce... you.',.92,.25),'caught2':('Passenger number thirteen... has been delayed. Permanently.',.96,.2),'caught3':('Your journey ends here. Thank you for travelling with us.',.98,.2),'out1':('You have arrived. That is unusual.',.95,.24),'out2':('Welcome to the yard. The dead are on your left. And on your right.',.97,.2),'record':('That is the fastest anybody has ever left this house. We try not to take it personally.',1.0,.18)}
# the butler stands beside The Organ and whispers
HUSH={'start1':('They have only just fallen asleep. Do play gently.',.88,.2),'start2':('The bellows are full. Whenever you are ready.',.88,.2),'start3':('One wrong note may be forgiven. I would not count on two.',.9,.2),'stir1':('Careful.',.86,0),'stir2':('I believe... somebody is sitting up.',.88,.12),'stir3':('Do not... look round.',.84,.12),'caught1':('Oh dear. I shall fetch a bucket.',.88,.2),'caught2':('That was not in the music, I think.',.88,0),'caught3':('Now nobody will get any sleep.',.88,0),'end1':('Beautiful. Not a soul stirred.',.86,.2),'end2':('They slept through most of it.',.88,0),'end3':('They are still in bed. Let us leave it at that.',.88,.2),'best':('In three hundred years... nobody has played it better.',.86,.2)}
# the child in the nursery of The Doll's House
CHILD={'start1':('Will you help me tidy up? Everything... has its own place.',.86,.2),'start2':('The dolls only move... when you are not looking.',.82,.25),'start3':('Do not turn your back on them. Oh. You have to.',.86,.35),'near1':('She is right beside you.',.80,0),'near2':('Do not breathe.',.78,0),'moved1':('I did not do that. Did you?',.84,.35),'dark1':('Who put out the light?',.82,0),'win1':('It looks just like home.',.84,0),'win2':('Now they have a place to live. And so do you.',.84,.35),'win3':('They like it. They want you to stay.',.82,.35),'caught1':('Now you have to stay... with us.',.80,.25),'caught2':('Now sit still. Dolls do not move.',.80,.4),'caught3':('You will like it here. Everybody does. After a while.',.82,.35)}
KINDS={
 'child':({'bf_lily':.55,'bf_emma':.25,'af_nicole':.2},{'hz':312,'formant':1.19,'beast':0,'growl':0,'whisper':.46,'span':1.05,'wet':.24,'hall':1.1}),
 'hush':({'bm_george':.6,'bm_fable':.4},{'hz':92,'formant':.96,'beast':0,'growl':.04,'whisper':.95,'span':.8,'wet':.26,'hall':1.8}),
 'station':({'bf_isabella':.45,'bf_emma':.35,'bf_alice':.2},{'hz':200,'formant':1.0,'beast':0,'growl':0,'whisper':.10,'span':1.0,'wet':.10,'hall':1.0}),
 'showman':({'am_fenrir':.4,'bm_fable':.35,'bm_george':.25},{'hz':128,'formant':1.0,'beast':0,'growl':.06,'whisper':.08,'span':1.35,'wet':.12,'hall':1.2}),
 'digger':({'bm_daniel':.45,'bm_fable':.3,'bm_lewis':.25},{'hz':104,'formant':.96,'beast':.04,'growl':.16,'whisper':.16,'span':1.15,'wet':.52,'hall':2.6}),
 'count':({'bm_lewis':.45,'bm_george':.35,'am_onyx':.2},{'hz':80,'formant':.92,'beast':.26,'growl':.2,'whisper':.3,'wet':.42,'swell':.45,'hall':3.0}),
 'beast':({'bm_lewis':.4,'am_onyx':.6},{'hz':62,'formant':.84,'beast':.42,'growl':.46,'whisper':.55,'wet':.27,'swell':.6,'hall':2.4}),
 'ghost':({'bm_lewis':.6,'am_onyx':.4},{'hz':74,'formant':.9,'beast':.2,'growl':.3,'whisper':1.15,'wet':.62,'swell':.75,'hall':3.6,'tail':2.8}),
 'butler':({'bm_george':.6,'bm_fable':.4},{'hz':98,'formant':.95,'beast':.05,'growl':.08,'whisper':.16,'span':.85}),
 'maid':({'bf_emma':.55,'bf_lily':.45},{'hz':196,'formant':1.0,'beast':0,'growl':0,'whisper':.30,'span':.95})}
# ---------- a throat without words ----------
def tract(ph,mix):
    """the shape of somebody's throat while they say one sound: which tones it lets through"""
    a,sr=K.create(ph,voice=style(mix),speed=1.,lang='en-gb',is_phonemes=True); b=Body(a.astype(np.float64),sr); i=np.argmax(b.sp.sum(1)*(b.f>0)); return np.exp(np.log(b.sp[max(0,i-3):i+4]).mean(0)),sr
def breath(sp,sr,L,f0,q,voiced=.9,burst=.5,att=.006,hold=.10,dec=.10,late=.035,rasp=.5,wide=1.15,end=0):
    """air through that throat. burst = it was shut and bursts open; after `late` seconds the voice joins in, torn by rasp; att, hold, dec = how it swells, stays and dies away"""
    n=int(L/.005); k=np.arange(len(sp)); fr=np.linspace(0,1,n); S=np.array([np.interp(k/(wide+(1-wide)*min(1,x*2.2)),k,sp) for x in fr]); ap=np.clip(.15+.5*np.linspace(0,1,len(sp))[None]*np.ones_like(S),1e-3,1)
    f=f0*(1.10-.38*fr)*(1+.05*q.normal(size=n)); no=pw.synthesize(np.zeros(n),S.copy('C'),np.ones_like(S),sr,5.); vo=pw.synthesize(f,S.copy('C'),ap.copy('C'),sr,5.); m=min(len(no),len(vo)); no=no[:m]/rms(no); vo=vo[:m]/rms(vo); t=np.arange(m)/sr; ph=2*np.pi*np.cumsum(np.interp(t,np.arange(n)*.005,f))/sr; ru=1-rasp*(.5+.5*np.sin(ph/2+.8*np.sin(ph/4)))
    env=np.clip(t/att,0,1)*np.exp(-np.maximum(0,t-hold)/dec); ev=np.clip((t-late)/.03,0,1)*np.exp(-np.maximum(0,t-hold*1.25)/(dec*1.1))
    if end: z=np.clip((t[-1]-t)/end,0,1); env=env*z; ev=ev*z
    return no*(env*(.75+.25*ru)+burst*1.6*np.exp(-t/.014))+voiced*vo*ev*ru*1.3
def bout(mix,ph,at,f0,seed,L=.36,**k):
    """one after the other, at these moments, never quite the same"""
    sp,sr=tract(ph,mix); q=np.random.default_rng(seed); o=np.zeros(int(sr*(at[-1]+max(1.2,L+.1))))
    for i,t in enumerate(at): y=breath(sp,sr,L,f0*q.uniform(.94,1.07),q,**k)*(1-.14*i); s=int(sr*(.03+t)); o[s:s+len(y)]+=y
    return ss.resample_poly(o,SR//300,sr//300)
def room_(y,wet=.3,sec=1.4):
    global rng; rng=np.random.default_rng(7); y=np.concatenate([y/np.abs(y).max(),np.zeros(int(.5*SR))]); w=sum(ss.fftconvolve(y,r)[:len(y)] for r in hall(sec)); y=y+wet*w/rms(w)*rms(y); f=int(.4*SR); y[-f:]*=np.linspace(1,0,f)**2; return y/np.abs(y).max()*.8
def pipe(y):
    """the same throat at the far end of an iron pipe"""
    y=np.concatenate([y/np.abs(y).max(),np.zeros(int(.9*SR))]); d=int(.0115*SR); o=np.zeros(len(y)+d); lp=0.; fb=np.zeros(d)
    for i in range(0,len(y),d): seg=fit(y[i:i+d],d)+.40*fb; fb=ss.lfilter([.55],[1,-.45],seg); o[i:i+d]=seg[:len(o[i:i+d])]
    o=o[:len(y)]; r=sum(g*ss.lfilter(*ss.iirpeak(f,18,fs=SR),y) for f,g in((87,2.2),(174,1.5),(262,1.1),(523,.6),(1180,.3))); return .8*y+.4*o/np.abs(o).max()+.15*r/np.abs(r).max()
def tin(y):
    """the same voice out of a tin horn on a pole, with a click when it is switched on and an echo from the trees"""
    y=y.mean(1) if y.ndim>1 else y; y=band(band(y,430,None,3),None,3300,3); y=peak(peak(y/np.abs(y).max(),980,7,1.6),2050,5,2.2); y=np.tanh(y/np.abs(y).max()*3.2); q=np.random.default_rng(3); n=len(y); t=np.arange(n)/SR; y=y+.012*band(q.standard_normal(n),900,3000)+.010*np.sign(np.sin(2*np.pi*100*t))
    y=np.concatenate([.5*band(q.standard_normal(700),800,4000)*np.exp(-np.arange(700)/90),np.zeros(1500),y]); e=band(y,500,1900); o=y.copy()
    for d,g in((.118,.24),(.263,.12)): o[int(d*SR):]+=g*e[:len(y)-int(d*SR)]
    f=int(.3*SR); o[-f:]*=np.linspace(1,0,f)**2; return o/np.abs(o).max()*.8
def tannoy(y):
    """a voice from three horns on the wall, each a bit further into the tunnel; first two notes of a bell"""
    y=y.mean(1) if y.ndim>1 else y; y=band(band(y,330,None,3),None,4200,3); y=peak(peak(y/np.abs(y).max(),1250,5,1.4),2700,4,2.); y=np.tanh(y/np.abs(y).max()*1.9); t=np.arange(int(.62*SR))/SR; b=sum(g*np.sin(2*np.pi*f*m*t)*np.exp(-t*d) for m,g,d in((1,1,5.),(2.01,.4,8.),(2.9,.2,12.)) for f in(659.3,)); c=sum(g*np.sin(2*np.pi*f*m*t)*np.exp(-t*d) for m,g,d in((1,1,4.),(2.01,.4,7.),(2.9,.2,11.)) for f in(523.3,)); o=np.zeros(int(.62*SR)+len(y)+int(1.1*SR)); o[:len(b)]+=.20*b; k=int(.26*SR); o[k:k+len(c)]+=.20*c; k=int(.60*SR); o[k:k+len(y)]+=y; e=band(o,420,2300); z=o.copy()
    for d,g in((.083,.30),(.171,.22),(.262,.14),(.371,.08)): z[int(d*SR):]+=g*e[:len(o)-int(d*SR)]
    global rng; rng=np.random.default_rng(7); w=sum(ss.fftconvolve(z,r)[:len(z)] for r in hall(1.9,2200)); z=z+.20*w/rms(w)*rms(z); f=int(.5*SR); z[-f:]*=np.linspace(1,0,f)**2; return z/np.abs(z).max()*.8
def throats(game,cellar):
    save=lambda y,f: (sf.write('line.wav',y,SR),os.system(f'ffmpeg -y -loglevel error -i line.wav -c:a libmp3lame -ac 1 -q:a 5 {f}'),os.remove('line.wav'),print(f.split('/')[-1],'%.1f s'%(len(y)/SR)))
    M={k:KINDS[k][0] for k in('butler','maid','count')}; v=game+'/voice/'
    mix,o=KINDS['count']; a,sr=K.create('hˈɑ hˈɑ hˈɑ hˈɑ hˈɑ hɑ.',voice=style(mix),speed=1.8,lang='en-gb',is_phonemes=True); save(horror(a.astype(np.float64),sr,{**o,'lead':.1,'swell':0,'tail':1.2,'hall':2.0,'wet':.34,'stretch':1.08}),v+'laugh.mp3')
    save(room_(bout(M['butler'],'ˈɜː.',(0,.34),128,5,burst=.3,hold=.07,dec=.08,voiced=.9)),v+'butler-cough.mp3'); save(room_(bout(M['butler'],'ˈɑː.',(0,),120,4,L=.9,voiced=0,burst=0,att=.15,hold=.34,dec=.22)),v+'butler-sigh.mp3')
    save(room_(bout(M['maid'],'ˈɑː.',(0,),310,4,L=.35,voiced=.25,burst=0,att=.15,hold=.16,dec=.04,late=.12,rasp=.1,wide=1.05)),v+'maid-gasp.mp3'); save(room_(bout(M['maid'],'ˈɑː.',(0,),310,4,L=.8,voiced=0,burst=0,att=.12,hold=.30,dec=.18)),v+'maid-sigh.mp3')
    for i,(at,f,s) in enumerate((((0,.50),106,13),((0,.41),106,13),((0,.37,1.30),110,3))): save(room_(pipe(bout({'bm_george':.5,'bm_fable':.5},'ˈɜː.',at,f,s,L=.40,burst=.5,hold=.10,dec=.10,voiced=.9)),.3,1.8),f'{cellar}/cough{i+1}.mp3')
def sleepers(out):
    """how the six of them snore, what they say when something wakes them, and what they say when they are there"""
    def save(y,f,v=.8,wet=.42,sec=2.2): y=room_(y,wet,sec)*v/.8; sf.write('line.wav',y,SR); os.system(f'ffmpeg -y -loglevel error -i line.wav -c:a libmp3lame -ac 1 -q:a 5 {out}/{f}.mp3'); os.remove('line.wav'); print(f,'%.1f s'%(len(y)/SR))
    bout_=lambda *a,**k: bout(*a,end=.14,**k)
    M={k:KINDS[k][0] for k in('butler','maid','count','beast')}; M['lady']={'bf_isabella':.6,'bf_alice':.4}; t_=lambda s:np.arange(int(s*SR))/SR
    def line(*l):
        n=max(int(a*SR)+len(y) for y,a,g in l); o=np.zeros(n)
        for y,a,g in l: i=int(a*SR); o[i:i+len(y)]+=g*y/np.abs(y).max()
        return o
    whistle=lambda s,f0,f1: np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*(t_(s)/s)+9*np.sin(2*np.pi*6*t_(s)))/SR)*np.sin(np.pi*t_(s)/s)**1.5
    def snore(mix,f0,L,out_,ph='ˈɔː.',rasp=.85,voiced=.9,wide=1.15,seed=3,puff=.35,extra=()): return line((bout_(mix,ph,(0,),f0,seed,L=L,voiced=voiced,burst=0,att=L*.40,hold=L*.62,dec=.10,rasp=rasp,wide=wide,late=.02),0,1.),(bout_(mix,'ˈuː.',(0,),f0,seed+1,L=out_,voiced=0,burst=0,att=out_*.25,hold=out_*.45,dec=.28,wide=wide),L+.22,puff),*extra)
    save(snore(M['maid'],74,1.05,1.0,wide=1.0,rasp=.6,extra=((whistle(.75,1050,1420),1.34,.10),)),'snore-maid',.5)
    save(snore(M['lady'],1,1.2,1.5,ph='ˈɑː.',voiced=0,wide=1.0,puff=.8),'snore-bride',.45)
    save(line((bout_(M['lady'],'ˈuː.',(0,),330,3,L=2.3,voiced=.5,burst=0,att=.7,hold=1.1,dec=.45,rasp=.05,wide=1.0,late=.3),0,.6),(bout_(M['lady'],'ˈɑː.',(0,),1,4,L=1.5,voiced=0,burst=0,att=.5,hold=.7,dec=.3,wide=1.),.2,.5)),'snore-ghost',.4,.8,3.2)
    save(snore(M['beast'],27,1.7,1.4,ph='ˈʌ.',rasp=.95,voiced=.6,wide=1.1,puff=.5),'snore-mummy',.55)
    save(snore(M['beast'],33,1.6,1.3,rasp=.9,voiced=1.2,wide=1.42,puff=.5),'snore-were',.75)
    save(snore(M['count'],46,1.2,1.0,rasp=.7,voiced=.8,wide=1.12,puff=.5,extra=((bout_(M['count'],'p.',(0,),60,2,L=.2,voiced=0,burst=1.2,hold=.03,dec=.03),1.42,.35),)),'snore-vesper',.55)
    # something wakes them
    save(bout_(M['maid'],'ˈm.',(0,),300,4,L=.5,voiced=1.,burst=0,att=.05,hold=.22,dec=.12,rasp=.05,wide=1.0,late=.0)[::1],'stir-maid',.6)
    save(bout_(M['lady'],'ˈɑː.',(0,),270,4,L=1.2,voiced=.45,burst=0,att=.25,hold=.5,dec=.35,rasp=.05,wide=1.0,late=.15),'stir-bride',.55)
    save(bout_(M['lady'],'ˈuː.',(0,),420,5,L=1.3,voiced=.6,burst=0,att=.3,hold=.55,dec=.35,rasp=.0,wide=1.0,late=.1),'stir-ghost',.5,.9,3.2)
    save(bout_(M['beast'],'ˈɜː.',(0,),58,5,L=1.2,voiced=1.,burst=0,att=.2,hold=.55,dec=.35,rasp=.8,wide=1.2,late=.05),'stir-mummy',.65)
    save(bout_(M['beast'],'ˈɜː.',(0,.42),66,6,L=.55,voiced=1.2,burst=.3,att=.03,hold=.2,dec=.16,rasp=.9,wide=1.4,late=.0),'stir-were',.75)
    save(bout_(M['count'],'ˈm.',(0,),104,4,L=.9,voiced=1.,burst=0,att=.12,hold=.45,dec=.25,rasp=.3,wide=1.1,late=.0),'stir-vesper',.65)
    # and now they are here
    save(line((bout_(M['maid'],'ˈɑː.',(0,),310,4,L=.35,voiced=.25,burst=0,att=.15,hold=.16,dec=.04,late=.12,rasp=.1,wide=1.05),0,.8),(bout_(M['maid'],'ˈiː.',(0,),620,8,L=.9,voiced=1.3,burst=0,att=.05,hold=.55,dec=.2,rasp=.12,wide=.95,late=0),.45,1.)),'come-maid',.8)
    save(bout_(M['lady'],'ˈiː.',(0,),560,7,L=1.5,voiced=1.,burst=0,att=.5,hold=.9,dec=.35,rasp=.15,wide=.98,late=.1),'come-bride',.75,.7,3.)
    save(line((bout_(M['lady'],'ˈiː.',(0,),760,7,L=1.3,voiced=1.,burst=0,att=.3,hold=.8,dec=.35,rasp=.1,wide=.95,late=.05),0,1.),(bout_(M['lady'],'ˈɑː.',(0,),505,9,L=1.4,voiced=1.,burst=0,att=.3,hold=.8,dec=.35,rasp=.15,wide=1.,late=.05),.05,.7)),'come-ghost',.75,.9,3.2)
    save(bout_(M['beast'],'ˈɑː.',(0,),92,8,L=1.5,voiced=1.2,burst=.2,att=.12,hold=.9,dec=.35,rasp=.9,wide=1.18,late=.02),'come-mummy',.85)
    save(line((bout_(M['beast'],'ˈɑː.',(0,),120,8,L=1.5,voiced=1.3,burst=.4,att=.05,hold=.9,dec=.35,rasp=1.,wide=1.45,late=.0),0,1.),(bout_(M['beast'],'ˈɜː.',(0,),63,9,L=1.5,voiced=1.3,burst=0,att=.1,hold=1.,dec=.3,rasp=1.,wide=1.5,late=.0),.02,.8)),'come-were',.9)
    save(line((bout_(M['count'],'ˈs.',(0,),100,8,L=.9,voiced=0,burst=0,att=.35,hold=.5,dec=.12,wide=1.05),0,.6),(bout_(M['count'],'ˈɑː.',(0,),140,8,L=1.2,voiced=1.2,burst=.2,att=.06,hold=.7,dec=.3,rasp=.85,wide=1.2,late=0),.45,1.)),'come-vesper',.85)
if __name__=='__main__':
    def record(k,lines,out,names=None,near=False,pre=''):
        """near: at the table, so no breath of the hall first and less echo"""
        mix,o=KINDS[k]; o={**o,'lead':.1,'swell':0,'tail':1.5,'hall':2.0,'wet':.34,'stretch':1.08 if k=='count' else 1.,**(KINDS[k][1] if k in('digger','showman','station','hush','child') else {})} if near else o; os.makedirs(out,exist_ok=True)
        for n in names or lines:
            if n in lines: t,v,g=lines[n]; a,sr=speak([(t,v,0)],mix); a=wider(a,sr,g); y=horror(a,sr,o); y=tin(y) if k=='showman' else tannoy(y) if k=='station' else y; sf.write('line.wav',y,SR); os.system(f'ffmpeg -y -loglevel error -i line.wav -c:a libmp3lame {"-ac 1 -q:a 5" if near else "-q:a 4"} {out}/{pre}{n}.mp3'); os.remove('line.wav'); print(k,n,'%.1f s'%(len(y)/SR))
    k=sys.argv[1]; names=sys.argv[2].split(',') if len(sys.argv)>2 else None
    root=os.path.join(OUT,'..','..')
    if k=='throat': throats(root+'/the-counts-chess',root+'/the-cellar-below')
    elif k=='crypt': record('digger',DIGGER,root+'/the-crypt/voice',names,True)
    elif k=='ride':
        for w,l in(('showman',SHOWMAN),('count',HOST),('maid',HIT)): record(w,l,root+'/the-spook-ride/voice',names,True,'' if w=='showman' else w+'-')
    elif k=='organ':
        record('hush',HUSH,root+'/the-organ/voice',names,True)
        if not names or 'sleepers' in names: sleepers(root+'/the-organ/sound')
    elif k=='dolls': record('child',CHILD,root+'/the-dolls-house/voice',names,True)
    elif k=='train': record('station',STATION,root+'/the-ghost-train/voice',names,True)
    elif k!='chess': record(k,LINES,OUT,names)
    else:
        for w,l in(('count',CHESS),('butler',BUTLER),('maid',MAID)): record(w,l,os.path.join(OUT,'..','..','the-counts-chess','voice'),names,True,'' if w=='count' else w+'-')
