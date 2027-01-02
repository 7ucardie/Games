"""python sound.py outdir [name …] : what you hear in the hall behind The Organ: wind, candles that go out, a bed that creaks, footsteps, the bellows. The pipes themselves are made live in the-organ/sounds.js, and who snores there comes from tools/voice.py organ.
Nothing is recorded. Uses what tools/ride/sound.py and tools/crypt/sound.py can do. Needs numpy, scipy and ffmpeg."""
import sys,os,subprocess,importlib.util,numpy as np
q=importlib.util.spec_from_file_location('ride_',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ride','sound.py'));Q=importlib.util.module_from_spec(q);q.loader.exec_module(Q);K=Q.K
SR,N,add,band,noise,ring,burst,mixed,room,wood=(getattr(K,k) for k in 'SR N add band noise ring burst mixed room wood'.split());T,bow=Q.T,Q.bow
R=np.random.default_rng(33);slow=lambda s,f:(lambda y:y/np.abs(y).max())(band(R.standard_normal(N(s)),None,f))
def creak(s,f0,f1,n=1.):
    """wood against wood: it sticks, lets go, and sticks again, faster and faster"""
    t=T(s);f=f0+(f1-f0)*(t/s)**1.4+6*slow(s,7);ph=np.cumsum(f)/SR;p=(np.diff(np.floor(ph),prepend=0)>0).astype(float);o=np.zeros(len(t))
    for a,d,g in((310,.012,1.),(690,.009,.8),(1240,.006,.5),(2350,.004,.3)):k=T(.06);o+=g*np.convolve(p*R.uniform(.6,1.,len(p)),np.sin(2*np.pi*a*n*k)*np.exp(-k/d))[:len(t)]
    return o*np.sin(np.pi*np.clip(t/s,0,1))**.5
cloth=lambda s:band(noise(s),500,5200)*np.clip(slow(s,16)+.2,0,1)*bow(s,.1,.3)
def gust():
    """a draught through the whole hall: every flame lies down"""
    s=1.5;t=T(s);e=np.exp(-((t-.48)/.26)**2);o=(band(noise(s),140,620)*1.2+band(noise(s),620,2600)*.5)*e;o+=band(noise(s),90,340)*np.clip(np.sin(2*np.pi*23*t)*1.5,0,1)*e*1.4;return o
def puffs(l):
    o=np.zeros(N(2.2))
    for a,g in l:t=T(.22);add(o,(band(noise(.22),260,2400)+band(noise(.22),2400,7000)*.25)*np.clip(t/.008,0,1)*np.exp(-t*24),a,g);add(o,band(noise(.3),2500,8000)*np.exp(-T(.3)*14)*np.clip(T(.3)/.05,0,1),a+.05,.10*g)
    return o
def bellows():
    """air is pumped into the chest, twice, and the leather stretches"""
    o=np.zeros(N(2.6))
    for a,g in((0,.8),(1.05,1.)):add(o,(band(noise(.95),170,900)+band(noise(.95),900,3000)*.25)*np.sin(np.pi*T(.95)/.95)**.8,a,g);add(o,creak(.5,26,60,.8),a+.18,.10);add(o,wood(.5,.5),a+.92,.30)
    return o
S={}
S['gust']=lambda:(room(gust(),.45,1.6),.62)
S['candles']=lambda:(room(puffs([(.0,.25),(.14,.32),(.30,.40),(.44,.50),(.60,.62),(.75,.74),(.90,.86),(1.06,1.),(1.10,.9)]),.5,1.8),.7)
S['bed']=lambda:(room(mixed(1.5,(creak(.95,17,48),0,.8),(cloth(1.1),.10,.5),(creak(.35,40,26,1.15),.95,.5),(wood(.45,.8),.55,.25)),.4,1.5),.6)
S['step-soft']=lambda:(room(mixed(.5,(burst(.10,50,300,.030,.004),0,1.),(burst(.06,300,1500,.014,.002),.004,.25)),.35,1.5),.5)
S['step-hard']=lambda:(room(mixed(.6,(burst(.07,60,420,.022,.002),0,1.),(ring([188,431,797,1310],[.05,.035,.022,.012],[1.,.7,.4,.2],.2,.0006),0,.45),(burst(.05,900,3800,.008,.001),.0,.35),(burst(.06,70,420,.02,.002),.085,.5)),.4,1.6),.55)
S['stop']=lambda:(room(mixed(.6,(burst(.14,500,2600,.05,.02),0,.35),(wood(.3,1.1),.10,.9),(ring([121,243,402],[.07,.05,.03],[1.,.6,.3],.2,.001),.10,.8)),.28,.8),.55)
S['bellows']=lambda:(room(bellows(),.35,1.4),.5)
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True)
    for k in sys.argv[2:] or list(S):
        y,v=S[k]();y=band(band(y,28),None,14000);y=y/np.abs(y).max()*v;e=np.flatnonzero(np.abs(y)>.0015);y=y[:min(len(y),e[-1]+400)];y[-400:]*=np.linspace(1,0,400)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','72k',f'{out}/{k}.mp3'],input=y.astype(np.float32).tobytes());print(k,'%.2f s'%(len(y)/SR),os.path.getsize(f'{out}/{k}.mp3')//1024,'kB, loud %.3f'%np.sqrt((y**2).mean()),flush=True)
