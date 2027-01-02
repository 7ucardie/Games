"""Puts many short recordings in one file, with a list of where each one is. In front there is a click, so that the game can find the beginning no matter how a browser unpacks an mp3."""
import json,os;import numpy as np;from air import *
GAP=.07;CLICK=.05
def loud(x):
    """how loud an ear finds the loudest twentieth of a second"""
    y=band(np.asarray(x,float),220,9000,1);return float(np.sqrt(fftconvolve(y**2,np.ones(2205)/2205,'same').max().clip(1e-12)))
def even(l):
    """all versions of a sound equally loud"""
    v=[loud(x) for x in l];m=np.median(v);o=[x*np.clip(m/a,.5,2.) for x,a in zip(l,v)];k=max(1.,*[peak(x)/.98 for x in o]) if len(o)>1 else max(1.,peak(o[0])/.98);return [x/k for x in o]
def write(out,S,rate='72k',name='all'):
    """S = {name: [version, version, …]}, every version one column"""
    o=[np.zeros(int(.16*SR))];o[0][int(CLICK*SR):int(CLICK*SR)+3]=[.9,-.9,.5];at=len(o[0]);J={}
    for k,l in S.items():
        J[k]=[];l=even([np.asarray(x,float) if np.ndim(x)==1 else np.asarray(x,float).mean(1) for x in l])
        for x in l:
            J[k].append([round(at/SR,4),round(len(x)/SR,4)]);o+=[x,np.zeros(int(GAP*SR))];at+=len(x)+int(GAP*SR)
    os.makedirs(out,exist_ok=True);y=np.concatenate(o);save(f'{out}/{name}.mp3',y,rate);json.dump(J,open(f'{out}/{name}.json','w'),separators=(',',':'));print(name,f'{len(y)/SR:.1f} s,',sum(map(len,S.values())),'recordings of',len(S),'sounds,',os.path.getsize(f'{out}/{name}.mp3')//1024,'kB');return y
def ready(x,to,floor=-52,room=None,wetness=.3,a=.002,b=.05,lo=45,hi=None,most=None):
    """cut, in its room, faded and as loud as it has to be"""
    x=np.asarray(x,float)
    if room is not None:y=wet(x,place(room),wetness);x=y.mean(1)*1.1
    elif x.ndim==2:x=x.mean(1)
    x=band(x,lo,hi);e=np.sqrt(fftconvolve(x**2,np.ones(441)/441,'same').clip(0));k=np.where(e>e.max()*db(floor))[0];x=x[:k[-1]+int(b*SR)];x=x[:int(most*SR)] if most else x;return level(fade(x,a,b),to)
def loop(x,period,lead=.1,tail=.15):
    """a piece that goes round without a seam: what rings on at the end is laid over the beginning. The game plays it from `lead` and jumps back after `period` seconds"""
    n=int(round(period*SR));y=np.zeros((n,)+x.shape[1:])
    for i in range(0,len(x),n):q=x[i:i+n];y[:len(q)]+=q
    a=int(lead*SR);b=int(tail*SR);return np.concatenate([y[-a:],y,y[:b]])
