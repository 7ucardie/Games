"""python band.py : the instruments for music that is played live (shared/tune.js), a few notes of each. The player makes the notes in between by running them a little faster or slower."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE]
from lib import *;from pack import GAP,CLICK
OUT=os.environ.get('OUT',HERE+'/../../shared/band')
def steady(x,a=.006,b=.12):
    """as loud as every other instrument: what counts is how loud it goes on"""
    y=x[int(.12*SR):int(.9*SR)];return fade(x*(.26/rms(y)),a,b)
def struck(x,b=.25,to=.16):y=x[:int(.35*SR)];return fade(x*(to/rms(y)),.001,b)
mono=lambda x:x if x.ndim==1 else x.mean(1)
def wood_(m):
    """a reed that fits this height: bassoon, clarinet, oboe"""
    return 'bassoon' if m<56 else 'clarinet' if m<70 else 'oboe'
SET={'box':[(m,lambda m:struck(mono(comb(m,.8,1.0)),.3,.12)) for m in(64,70,76,81,86,91,97)],
 'organ':[(m,lambda m:steady(mono(inst('organ').note(m,1.95,.8,.05)))) for m in(36,42,48,54,60,66,72,78,84)],
 'flute':[(m,lambda m:steady(mono(inst('flute').note(m,1.3,.7,.1)))) for m in(60,67,74,81,88)],
 'reed':[(m,lambda m:steady(mono(inst(wood_(m)).note(m,1.5,.8,.1)))) for m in(43,49,55,61,67,73,79,85)],
 'bow':[(m,lambda m:steady(mono(inst('cellos' if m<57 else 'violins').note(m,1.95,.5,.1)))) for m in(38,45,52,59,65,71,77,83)],
 'pluck':[(m,lambda m:struck(band(mono(inst('bass' if m<50 else 'pizz-low').note(m,.62,.9,.2)),45),.25,.22)) for m in(29,34,39,44,49,55)],
 'harpsi':[(m,lambda m:struck(mono(inst('harpsi').note(m,.9,.9,.3)),.3,.16)) for m in(48,54,60,66,72,78,84)]}
def drum(f,k=1.,s=.6,hi=None):x=load(VCSL+'Membranophones/Struck Membranophones/'+f);x=trim(tape(x,k),-50,.001);x=band(x,35,hi);return x[:int(s*SR)]
DR={'drum':[struck(drum('Bass Drum 2/bassdrum_hit_mf1.wav',1.25,.55,900),.3,.30),struck(drum('Bass Drum 2/bassdrum_hit_mf2.wav',1.25,.55,900),.3,.30)],'snare':[struck(drum(f'Snare Drum, Modern 1/Snare2_HitSN_v{v}_rr{r}_Mid.wav',1.1,.26),.14,.16) for v,r in((5,1),(5,2),(6,1))]}
if __name__=='__main__':
    o=[np.zeros(int(.16*SR))];o[0][int(CLICK*SR):int(CLICK*SR)+3]=[.9,-.9,.5];at=len(o[0]);J={}
    def put_(k,m,x):
        global at
        x=x/max(1.,peak(x)/.98);J.setdefault(k,[]).append([m,round(at/SR,4),round(len(x)/SR,4)]);o.append(x);o.append(np.zeros(int(GAP*SR)));at+=len(x)+int(GAP*SR)
    for k,l in SET.items():
        for m,f in l:put_(k,m,f(m))
    for k,l in DR.items():
        for x in l:put_(k,60,x)
    os.makedirs(OUT,exist_ok=True);y=np.concatenate(o);save(OUT+'/band.mp3',y,'64k');json.dump(J,open(OUT+'/band.json','w'),separators=(',',':'));print(f'{len(y)/SR:.1f} s',{k:len(v) for k,v in J.items()},os.path.getsize(OUT+'/band.mp3')//1024,'kB, peak',round(peak(y),2))
