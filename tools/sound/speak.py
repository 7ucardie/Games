"""Voices that do not sound like a machine. A reference of a few seconds gives the throat, Pocket TTS (Kyutai, CC BY 4.0) speaks with it, and the room does the rest.
No vocoder and no pitch tricks on the result: whoever should sound smaller or larger already does so in the reference.
Needs sherpa-onnx with sherpa-onnx-pocket-tts-2026-01-26 (TTS=folder), kokoro-onnx (KOKORO=folder) for the references, and optionally a speech recogniser (ASR=folder) that checks every take word for word."""
import os,re,sys;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE]
import numpy as np;from air import *
TTS=os.environ.get('TTS','/home/claude/tts/sherpa-onnx-pocket-tts-2026-01-26');KOKORO=os.environ.get('KOKORO','/home/claude/voice');ASR=os.environ.get('ASR','/home/claude/voice/asr');S24=24000
TEXT={'girl':"Hello. Do you want to play with me? I have so many dolls, and they all have names. But you must be very quiet. They do not like it when you make a noise. Come and sit down. I will show you my house.",
 'man':"Good evening, and do come in. We have been expecting you for quite some time. Nobody ever leaves without saying goodbye, and hardly anybody ever says it. Mind the third stair. It remembers every foot.",
 'digger':"Evening. Mind your step, it is a long way down. I have been digging holes since I was a boy, and not one of them has ever complained. Not to me, anyway. Right. Shall we get on with it?",
 'slow':"Listen. Do you hear that? Somebody is walking upstairs. But nobody has lived up there, not for a hundred years. Do not turn around. Just keep walking, slowly, and do not run."}
_K=_T=_A=None
def kokoro(text,mix,speed=1.):
    global _K
    if _K is None:
        from kokoro_onnx import Kokoro;_K=Kokoro(KOKORO+'/kokoro-v1.0.onnx',KOKORO+'/voices-v1.0.bin')
    m={mix:1.} if isinstance(mix,str) else mix;v=sum(_K.get_voice_style(n)*w for n,w in m.items());x,_=_K.create(text,voice=v,speed=speed,lang='en-gb' if next(iter(m))[0]=='b' else 'en-us');return np.asarray(x,float)
def throat(mix,k,text='man',speed=1.):
    """k = how much smaller the person is than the voice we start from: 1.3 is a child, .9 a large man"""
    return level(tape(kokoro(TEXT.get(text,text),mix,speed/k),k),.8)
def pocket(text,ref,seed=1,steps=6,temperature=None):
    global _T;import sherpa_onnx as so
    if _T is None:
        D=TTS+'/';_T=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(pocket=so.OfflineTtsPocketModelConfig(lm_flow=D+'lm_flow.onnx',lm_main=D+'lm_main.onnx',encoder=D+'encoder.onnx',decoder=D+'decoder.onnx',text_conditioner=D+'text_conditioner.onnx',vocab_json=D+'vocab.json',token_scores_json=D+'token_scores.json'),num_threads=2,provider='cpu')))
    g=so.GenerationConfig();g.reference_audio=np.asarray(ref,np.float32);g.reference_sample_rate=S24;g.num_steps=steps;g.extra={'seed':str(seed),**({'temperature':str(temperature)} if temperature else {})};r=_T.generate(text,g);return np.asarray(r.samples,float)
def words(x,sr=S24):
    """what a listener would write down"""
    global _A;import sherpa_onnx as so,glob
    if _A is None:
        d=sorted(glob.glob(ASR+'/*/'))[0];f=lambda p:sorted(glob.glob(d+p))[0]
        _A=so.OfflineRecognizer.from_transducer(encoder=f('encoder*int8.onnx'),decoder=f('decoder*.onnx'),joiner=f('joiner*int8.onnx'),tokens=d+'tokens.txt',num_threads=2,model_type='nemo_transducer') if glob.glob(d+'joiner*') else so.OfflineRecognizer.from_whisper(encoder=f('*encoder*int8.onnx'),decoder=f('*decoder*int8.onnx'),tokens=f('*tokens.txt'),num_threads=2)
    s=_A.create_stream();s.accept_waveform(sr,np.r_[np.zeros(sr//4),x,np.zeros(sr//4)].astype(np.float32));_A.decode_stream(s);return s.result.text
plain=lambda t:re.sub(r"[^a-z' ]",' ',t.lower().replace('’',"'")).split()
def miss(want,got):
    a,b=plain(want),plain(got);D=np.arange(len(b)+1)
    for i,p in enumerate(a,1):
        E=[i]
        for j,q in enumerate(b,1):E.append(min(D[j]+1,E[-1]+1,D[j-1]+(p!=q)))
        D=np.array(E)
    return D[-1]/max(1,len(a))
def lively(x):
    """how far the voice goes up and down, in semitones"""
    import pyworld as pw;f,_=pw.harvest(np.asarray(x,float),S24,f0_floor=60,f0_ceil=520);f=f[f>0];return 0 if len(f)<20 else float(np.ptp(np.percentile(12*np.log2(f),[8,92])))
def take(text,ref,n=5,seed=1,span=(5,14),spoken=None,log=True):
    """says it n times and keeps the take that is understood best and is neither flat nor wild. spoken = other spelling to get the right emphasis"""
    best=None
    for i in range(n):
        x=pocket(spoken or text,ref,seed*100+i);e=miss(text,words(x));v=lively(x);bad=e*3+max(0,span[0]-v)*.12+max(0,v-span[1])*.05+(.5 if rms(x[-int(.03*S24):])>.25*rms(x) else 0);best=(bad,x,e,v) if best is None or bad<best[0] else best
        if e==0 and span[0]<=v<=span[1] and i>=n//2:break
    if log:print(f'{best[2]*100:3.0f}% wrong, moves {best[3]:4.1f}  {text[:60]}',flush=True)
    return best[1]
def finish(x,ir=None,mix=.16,pre=.0,warm=1.5,air_=1.5,to=-12.):
    """from the booth into the room: a little body, a little air, evened out, and the walls around it. Every line becomes equally loud: `to` in dB"""
    x=resample_poly(x,147,80);x=band(trim(x,-44,.03,.12),75);x=bell(x,210,warm,.8);x=shelf(x,5200,air_);e=np.sqrt(band(x**2,None,9,1).clip(1e-9));g=(e/np.median(e[e>.1*e.max()]))**-.28;x=x*np.clip(g,.55,1.8);x=fade(x,.01,.05);y=wet(x,place(ir) if isinstance(ir,str) else ir,mix,pre) if ir is not None else np.stack([x,x],1);from pack import loud;y=y*db(to)/loud(y.mean(1));y=np.where(np.abs(y)>.7,np.sign(y)*(.7+.25*np.tanh((np.abs(y)-.7)/.25)),y);e=np.abs(y).max(1);k=np.where(e>.9*db(-52))[0][-1];return fade(y[:k+1],.004,.12)
