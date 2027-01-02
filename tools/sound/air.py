"""Real rooms for every sound in the house: how a room answers, worked out from its walls, and the small tools to cut, colour and mix recordings.
Everything is a numpy array of floats at SR; two columns when it is stereo."""
import numpy as np,subprocess
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt,resample_poly
from fractions import Fraction
SR=44100
def load(f,sr=SR,stereo=False,a=None,b=None):
    """any recording, from second a to second b"""
    c=['ffmpeg','-v','error','-i',str(f),'-f','f32le','-ac','2' if stereo else '1','-ar',str(sr),'-'];x=np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).astype(float)
    if stereo:x=x.reshape(-1,2)
    return x[int((a or 0)*sr):int(b*sr) if b else None].copy()
def save(f,x,rate='64k',sr=SR):
    x=np.clip(x,-1,1).astype(np.float32);subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2' if x.ndim==2 else '1','-ar',str(sr),'-i','-','-b:a',rate,*(['-ar','44100'] if sr!=44100 else []),str(f)],input=x.tobytes(),check=True)
rms=lambda x:float(np.sqrt(np.mean(np.square(x)))+1e-12)
peak=lambda x:float(np.abs(x).max()+1e-12)
db=lambda v:10**(v/20)
def level(x,to=.5):return x*(to/peak(x))
def band(x,lo=None,hi=None,order=2):
    if lo and hi:s=butter(order,[lo,hi],'band',fs=SR,output='sos')
    elif lo:s=butter(order,lo,'high',fs=SR,output='sos')
    else:s=butter(order,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x,axis=0)
def shelf(x,f,gain,high=True):
    """louder or softer above (or below) f, in dB"""
    y=band(x,f,None,1) if high else band(x,None,f,1);return x+y*(db(gain)-1)
def bell(x,f,gain,q=1.):
    w=2*np.pi*f/SR;A=10**(gain/40);al=np.sin(w)/(2*q);b=np.array([1+al*A,-2*np.cos(w),1-al*A]);a=np.array([1+al/A,-2*np.cos(w),1-al/A]);return sosfilt(np.r_[b/a[0],a/a[0]][None],x,axis=0)
def tape(x,k):
    """runs k times as fast: shorter and higher, or longer and lower"""
    f=Fraction(1/k).limit_denominator(400);return resample_poly(x,f.numerator,f.denominator,axis=0)
def fade(x,a=.004,b=.02):
    n,m=int(a*SR),int(b*SR);x=np.array(x,float);w=np.ones(len(x));n=min(n,len(x)//2);m=min(m,len(x)//2)
    if n:w[:n]=np.sin(np.linspace(0,np.pi/2,n))**2
    if m:w[-m:]*=np.cos(np.linspace(0,np.pi/2,m))**2
    return x*(w[:,None] if x.ndim==2 else w)
def trim(x,floor=-46,pre=.004,post=.06):
    """without the silence before and after"""
    e=np.abs(x if x.ndim==1 else x.max(1));e=np.sqrt(fftconvolve(e**2,np.ones(220)/220,'same').clip(0));i=np.where(e>e.max()*db(floor))[0]
    return x[max(0,i[0]-int(pre*SR)):i[-1]+int(post*SR)] if len(i) else x
def hits(x,gap=.09,floor=-26,least=.05):
    """the separate blows in a recording: where each begins and ends, in seconds"""
    e=np.sqrt(fftconvolve(np.asarray(x)**2,np.ones(660)/660,'same').clip(0));on=e>e.max()*db(floor);o=[];i=0;n=len(x);g=int(gap*SR)
    while i<n:
        if on[i]:
            j=i;last=i
            while j<n and j-last<g:
                if on[j]:last=j
                j+=1
            if last-i>least*SR*.2:o.append((max(0,i/SR-.006),min(n,last+int(.05*SR))/SR))
            i=j
        else:i+=1
    return o
def put(x,at,y,v=1.,pan=0.):
    """mixes y into x at second `at`. pan from -1 to 1 for stereo"""
    i=int(at*SR);n=i+len(y)
    if n>len(x):x=np.concatenate([x,np.zeros((n-len(x),)+x.shape[1:])])
    if x.ndim==2 and y.ndim==1:a=(pan+1)*np.pi/4;y=np.stack([y*np.cos(a),y*np.sin(a)],1)*1.2
    x[i:n]+=y*v;return x
# ---------- rooms ----------
def room(size=(4.2,5.2,2.7),src=(1.3,3.4,1.1),mic=(2.2,1.6,1.5),absorb=(.22,.30,.52),seconds=1.2,scatter=.35,seed=1,ears=.17,direct=True):
    """the answer of a room of width, depth and height in metres, as two ears hear it: every wall is a mirror that swallows a part of the sound, high tones more than low ones.
    absorb = how much the walls swallow of low, middle and high"""
    R=np.random.default_rng(seed);n=int(seconds*SR);c=343.;N=[int(np.ceil(seconds*c/(2*s)))+1 for s in size];N=[min(k,11) for k in N];out=np.zeros((n,2));S=np.array(size);s0=np.array(src)
    g=np.stack(np.meshgrid(*[np.arange(-k,k+1) for k in N],indexing='ij'),-1).reshape(-1,3)
    bands=[(None,500),(500,3000),(3000,None)];acc=[np.zeros((n,2)) for _ in bands]
    for p in np.stack(np.meshgrid([0,1],[0,1],[0,1],indexing='ij'),-1).reshape(-1,3):
        pos=(1-2*p)*s0+2*g*S;bounce=(np.abs(g-p)+np.abs(g)).sum(1);pos=pos+R.normal(0,scatter*.5,pos.shape)*(bounce[:,None]>0)*np.minimum(bounce[:,None]/3,1)
        for e,x in enumerate((-ears/2,ears/2)):
            m=np.array(mic)+[x,0,0];d=np.linalg.norm(pos-m,axis=1);t=d/c*SR;k=(t<n-2)&(bounce>0 if not direct else True);i=t[k].astype(int);f=t[k]-i
            side=((pos[k]-m)[:,0]/np.maximum(d[k],.1))*(1 if e else -1);sg=np.where(R.random(k.sum())<.12,-1,1)
            for b,(a,A) in enumerate(zip(absorb,acc)):
                w=(1-a)**(bounce[k]/2.)/np.maximum(d[k],.35)*(1+(.10,.25,.45)[b]*side)*sg;np.add.at(A[:,e],i,w*(1-f));np.add.at(A[:,e],i+1,w*f)
    for (lo,hi),A in zip(bands,acc):out+=band(A,lo,hi,1)
    # behind the mirrors comes a haze that dies out just as fast
    V=np.prod(S);F=2*(S[0]*S[1]+S[0]*S[2]+S[1]*S[2]);t=np.arange(n)/SR;mix_=np.sqrt(V)*.0022
    for (lo,hi),a in zip(bands,absorb):
        rt=max(.12,.161*V/(F*-np.log(1-a)));z=band(R.normal(0,1,(n,2)),lo,hi,1)*np.exp(-6.9*t/rt)[:,None]*np.clip((t-mix_*.5)/mix_,0,1)[:,None];out+=z*.030*(1-a)
    return out/np.sqrt((out**2).sum(0).mean())
def wet(x,ir,mix=.25,pre=0.,tail=True):
    """a sound in that room. mix = how much of the room you hear beside the sound itself"""
    d=x if x.ndim==2 else np.stack([x,x],1);y=np.stack([fftconvolve(d[:,k],ir[:,k]) for k in(0,1)],1);p=int(pre*SR);o=np.zeros((len(y)+p,2));o[:len(d)]+=d;o[p:p+len(y)]+=y*mix*rms(d)/max(rms(y[:len(d)]),1e-9);return o if tail else o[:len(d)]
ROOMS={'nursery':dict(size=(4.4,5.4,2.7),absorb=(.20,.26,.50),seconds=.9),'hall':dict(size=(11,16,6.5),src=(5,11,1.6),mic=(5.6,5,1.7),absorb=(.10,.13,.34),seconds=2.6),'crypt':dict(size=(5,7,4.2),src=(2.4,5,1.5),mic=(2.7,2,1.6),absorb=(.05,.07,.20),seconds=2.6),'cellar':dict(size=(6,9,2.6),src=(3,7,1.2),mic=(3.2,2.5,1.6),absorb=(.07,.10,.28),seconds=1.8),'room':dict(size=(5,6,3),absorb=(.24,.32,.56),seconds=.8),'outside':dict(size=(40,60,30),src=(20,35,1.5),mic=(21,25,1.7),absorb=(.55,.62,.85),seconds=1.2)}
def vault(size,absorb,seconds=2.4,seed=1,**o):
    """a big room of stone. The mirrors only reach so far; after that the tail goes on as loud as they left it, and every height dies out in its own time"""
    n=int(seconds*SR);y=room(size,absorb=absorb,seconds=min(seconds,.9),seed=seed,**o);y=np.concatenate([y,np.zeros((max(0,n-len(y)),2))])[:n];V=np.prod(size);F=2*(size[0]*size[1]+size[0]*size[2]+size[1]*size[2]);t1=min(.30,.75*22*min(size)/343);i1=int(t1*SR);t=np.arange(n)/SR;R=np.random.default_rng(seed+5);out=np.zeros((n,2));turn_=np.clip((t-t1*.7)/(t1*.3),0,1)[:,None]
    for (lo,hi),a in zip([(None,500),(500,3000),(3000,None)],absorb):
        x=band(y,lo,hi,1);z=band(R.normal(0,1,(n,2)),lo,hi,1);z/=rms(z);rt=max(.2,.161*V/(F*-np.log(1-a)+.008*V*(lo or 300)/1000));g=rms(x[int(i1*.72):i1]);z*=np.exp(-6.9*(t-t1*.86)/rt)[:,None]*g;out+=x*np.sqrt(1-turn_)+z*np.sqrt(turn_)
    return out/np.sqrt((out**2).sum(0).mean())
VAULTS={'vault':dict(size=(6.2,10,5.2),absorb=(.095,.095,.20),seconds=2.0,src=(2.6,7.5,1.3),mic=(3.3,2.6,1.7))}
_R={}
def place(name):
    if name not in _R:_R[name]=vault(**VAULTS[name]) if name in VAULTS else room(**ROOMS[name])
    return _R[name]
