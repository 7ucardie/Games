"""python dolls.py [name …] : everything you hear in the nursery of The Doll's House. Real boards, real shoes, real children; only the room is worked out."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE]
from lib import *;from pack import write,ready,loop
OUT=os.environ.get('OUT',HERE+'/../../the-dolls-house/sound');R=np.random.default_rng(11);u=R.uniform
def mixed(*l,sec=None):
    """(what, when, how loud) laid over each other"""
    l=[(x if x.ndim==1 else x.mean(1),t,v) for x,t,v in l];o=np.zeros(int((sec or max(t+len(x)/SR for x,t,v in l)+.02)*SR))
    for x,t,v in l:o=put(o,t,x[:max(0,len(o)-int(t*SR))],v/peak(x))
    return o
one=lambda l:l[R.integers(len(l))]
# ---------- what the floor does ----------
WOOD=[f'footstep_wood_00{i}' for i in range(5)];RUG=[f'footstep_carpet_00{i}' for i in range(5)];STAIR=[(.57,.97),(1.70,2.10),(2.26,2.68),(3.30,3.75)];_w=[0]*9
def next_(l,i=0):_w[i]+=1;return l[_w[i]%len(l)]
def shoe(k=1.):return rec(next_(WOOD,0),k=k*u(.97,1.04))
def sock(k=1.):return rec(next_(RUG,1),k=k*u(.96,1.05))
def stair(k=1.):a,b=next_(STAIR,2);return rec('5-51149-A',a,b,k*u(.98,1.03))
def board(k=1.,sec=.5):
    """an old board that gives way"""
    l=[lambda:rec('3-103401-A',.05,.05+sec,k*u(.94,1.06)),lambda:rec('3-103401-A',1.99,1.99+min(sec,.54),k*u(.94,1.06)),lambda:rec('3-103401-A',3.39,3.39+sec,k*u(.9,1.05)),lambda:rec('3-103401-B',u(.3,4.),None,k*u(.92,1.08))[:int(sec*SR)],lambda:rec('creak2',.31,.72,k*.8*u(.95,1.05)),lambda:rec('creak1',.15,.60,k*.8*u(.95,1.05))];return fade(next_(l,3)(),.02,.10)
def rustle(k=1.):return rec(one(['cloth1','cloth2','cloth3','cloth4']),k=k*u(.95,1.08))
def china(k=1.):return rec(one(['Ceramic Bowl 1','Ceramic Bowl 3','Ceramic Bowl 4','Ceramic Bowl 5','sfx100v2_glass_04']),k=k*u(.95,1.08))[:int(.4*SR)]
def coat(k=1.):return rec(one([f'Course Fabric {i}' for i in range(1,6)]),k=k*u(.95,1.1))[:int(.5*SR)]
bell_=lambda k=1.:tape(trim(load(VCSL+'Idiophones/Struck Idiophones/Sleigh Bells/'+one(['Sleighbells_Hit_rr1_Mid.wav','Sleighbells_Hit_rr2_Mid.wav','sleighbell2_hit_2.wav'])),-40),k*u(.96,1.06))
n4=lambda f,n=4:[f() for _ in range(n)]
S={}
# ---------- who comes closer ----------
S['step-clara']=lambda:[ready(mixed((shoe(1.32),0,1.),(rustle(1.1),.02,.30),(shoe(1.30),t:=u(.24,.31),.85),(board(1.15,.45),t+.03,.42),(rustle(1.2),t+.05,.22)),.62,room='nursery') for _ in range(5)]
S['step-twin']=lambda:[ready(mixed((shoe(1.24),0,1.),(china(1.5),.01,.20),(shoe(1.20),t:=u(.38,.48),.7),(china(1.7),t+.02,.16),(board(1.05,.5),t+.02,.45),(rustle(.9),.10,.35)),.60,room='nursery') for _ in range(5)]
S['step-bear']=lambda:[ready(mixed((sock(.62),0,1.),(band(sock(.5),None,300),0,.9),(board(.72,.7),.05,.60),(coat(.75),.04,.30),(sock(.60),t:=u(.44,.54),.9),(band(sock(.5),None,300),t,.8),(board(.78,.6),t+.04,.50)),.72,room='nursery',lo=35) for _ in range(5)]
S['step-baby']=lambda:[ready(mixed((rec(one(['impactGeneric_light_000','impactGeneric_light_002','impactGeneric_light_003']),k=.95*u(.95,1.05)),0,.8),(rustle(.9),.03,.45),(sock(1.05),t:=u(.17,.24),.9),(board(1.3,.3),t,.25),(rec(one(['impactGeneric_light_001','impactGeneric_light_004']),k=u(.9,1.)),t+.22,.7),(sock(1.1),t+.42,.8),(rustle(1.),t+.25,.4)),.58,room='nursery') for _ in range(5)]
S['step-soldier']=lambda:[ready(mixed((shoe(1.02),0,1.),(rec(one([f'impactWood_medium_00{i}' for i in range(5)]),k=1.1*u(.97,1.03)),0,.6),(rec(one(['beltHandle1','beltHandle2','metalClick']),k=1.2),.05,.20),(shoe(1.0),.40,1.),(rec(one([f'impactWood_medium_00{i}' for i in range(5)]),k=1.1*u(.97,1.03)),.40,.6),(board(.95,.35),.43,.28)),.68,room='nursery') for _ in range(5)]
S['step-jester']=lambda:[ready(mixed((sock(1.0),0,.9),(bell_(1.15),.01,.32),(shoe(1.15),t:=u(.21,.28),.55),(bell_(1.25),t+.01,.26),(bell_(1.4),t+.16,.12),(board(1.05,.35),t+.03,.28)),.56,room='nursery') for _ in range(5)]
# ---------- and who goes away again ----------
def away():
    o=[];t=0
    for i in range(8):o.append(((shoe(1.45) if i%2 else sock(1.35)),t,.9*.86**i));t+=u(.085,.125)
    return ready(band(mixed(*o,(rustle(.8),.05,.6),(rustle(.9),.4,.35)),60,6500-0),.46,room='nursery',wetness=.5)
S['away']=lambda:n4(away)
# ---------- their voices ----------
def voice(n,a,b,k=1.,v=.55,lo=120,hi=9000,w=.30):x=rec(n,a,b,k);return ready(fade(band(x,lo,hi),.02,.14),v,room='nursery',wetness=w,lo=lo)
S['giggle']=lambda:[voice('4-164243-A',0.02,1.22),voice('4-164243-A',1.55,2.65,1.03),voice('4-164243-A',2.75,4.25,.97),voice('1-36164-B',0,.56,1.08),voice('1-36164-B',.71,2.0,1.10),voice('3-118487-A',0,.70,1.14),voice('1-36164-A',.05,1.5,1.12)]
S['cackle']=lambda:[voice('4-167571-A',0,2.25,1.16),voice('5-259514-A',2.56,4.1,1.08),voice('5-259514-A',0,.86,1.12),voice('1-73123-A',1.38,2.52,1.22)]
S['breath']=lambda:[ready(fade(band(rec(n,a,b,k),150,7500),.12,.25),.60,room='nursery',wetness=.06,lo=120) for n,a,b,k in(('4-205526-A',1.95,3.50,1.12),('4-205526-A',.82,2.74,1.14),('2-95567-A',.1,1.8,1.05),('2-95567-A',2.3,4.0,1.04),('4-207116-A',1.0,2.9,1.15))]
def growl(n,a,b,k):
    x=rec(n,a,b,k);d=rec('angerdog2',1.3,1.3+(b-a)*.8,.66);y=mixed((band(x,None,2600),0,1.),(band(d,60,2200),.05,.42),(coat(.7),.1,.14));return ready(fade(y,.05,.35),.72,room='nursery',wetness=.28,lo=36,most=2.4)
S['growl']=lambda:[growl('Growl 2',.15,2.1,.72),growl('Growl 1',.2,2.1,.70),growl('Growl',.1,1.9,.74)]
S['coo']=lambda:[voice('4-185575-B',1.33,2.5,1.02,.5),voice('4-185575-B',2.55,3.9,1.04,.5),voice('1-187207-A',.28,1.45,1.,.5),voice('1-211527-B',.1,1.3,1.05,.42),voice('2-151079-A',2.2,3.3,1.05,.45)]
def jaw():
    """two rows of wooden teeth"""
    o=[];t=0.
    for i in range(R.integers(4,7)):o+=[(rec(one([f'impactWood_light_00{i}' for i in range(5)]),k=1.25*u(.96,1.05)),t,1-.08*i),(rec(one(['wood_hit_09','wood_hit_08','wood_hit_07']),k=1.5*u(.95,1.05)),t+.012,.5)];t+=u(.085,.13) if i%2 else u(.13,.2)
    return ready(mixed(*o),.6,room='nursery')
S['teeth']=lambda:n4(jaw)
# ---------- small furniture ----------
S['take']=lambda:[ready(mixed((rec(one(['item_wood_01','item_wood_02','item_wood_03']),k=1.25*u(.95,1.08)),0,.8),(rustle(1.3),.0,.25)),.36) for _ in range(4)]
plank=lambda k=1.:rec(next_([f'impactPlank_medium_00{i}' for i in range(5)],5),k=k*u(.95,1.06))
knock=lambda k=1.:rec(next_(['wood_hit_01','wood_hit_02','wood_hit_03','bfh1_wood_hit_01','bfh1_wood_hit_02','bfh1_wood_hit_03'],6),k=k*u(.95,1.06))
S['wood']=lambda:[ready(mixed((plank(1.32),0,1.),(knock(1.25),.012,.55),(rec(one(['item_wood_01','item_wood_02','item_wood_03']),k=1.3),u(.07,.11),.25)),.52,room='nursery',wetness=.18) for _ in range(5)]
S['metal']=lambda:[ready(mixed((rec(one(['metalPot1','metalPot2','metalPot3']),k=1.35*u(.96,1.05)),0,.8),(rec(one([f'impactMetal_light_00{i}' for i in range(5)]),k=.9*u(.95,1.05)),0,.45),(plank(1.3),0,.5)),.44,room='nursery',wetness=.18) for _ in range(4)]
S['china']=lambda:[ready(mixed((china(1.25),0,.8),(china(1.55),u(.05,.10),.35),(plank(1.35),0,.45)),.44,room='nursery',wetness=.18) for _ in range(4)]
S['soft']=lambda:[ready(mixed((sock(1.1),0,1.),(rustle(1.),.0,.6)),.46,room='nursery',wetness=.15) for _ in range(4)]
S['lamp']=lambda:[ready(rec(n,k=1.1),.22,most=.22) for n in('Click 1','Click 2','Flashlight Clicky 1')]
S['drag']=lambda:[ready(mixed((fade(rec('Muted Rolling 1',k=.72)[:int(.75*SR)],.05,.12),0,.55),(band(rec('Smooth Texture 7',k=.8),150,4200)[:int(.7*SR)],.02,.6),(board(.85,.6),.08,.55),(rec(one([f'impactWood_medium_00{i}' for i in range(5)]),k=.95),.70+u(0,.08),.8)),.55,room='nursery') for _ in range(4)]
# ---------- light and dark, the front of the house ----------
S['dim']=lambda:[ready(mixed((fade(band(rec(n,k=.55),90,2600),.03,.2),0,1.),(board(.8,.4),.06,.25)),.46,room='nursery') for n in('Swish 2','Swish 4','Gentle Swish')]
S['relight']=lambda:[ready(mixed((rec('metalClick',k=1.1),0,.35),(fade(band(rec(n,k=.9),300,7000)[:int(.55*SR)],.02,.3),.05,.8)),.34,room='nursery') for n in('spell_fire_01','spell_fire_03')]
S['lid']=lambda:[ready(rec(n,k=1.25),.30) for n in('metalLatch','bookPlace1','bookPlace2')]
S['front']=lambda:[ready(mixed((board(.7,.9),0,.55),(rec('3-103401-B',.4,1.5,.82),.1,.45),(rec('doorClose_2',k=.92),1.02,1.),(rec('wood_close_01',k=.85),1.03,.55),(rec('metalLatch',k=.95),1.16,.35)),.72,room='nursery')]
def heart(k):
    """two soft blows on a bass drum, pressed until a small speaker can play them too"""
    b,c=[load(VCSL+f'Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_pp{i}.wav') for i in(1,2)];y=mixed((fade(band(b[:int(.26*SR)],38,520),.003,.14),0,1.),(fade(band(c[:int(.24*SR)],38,420),.003,.14),.25*k,.70));y=np.tanh(y/peak(y)*3.);return ready(fade(y,.002,.08),.82,lo=40,hi=900)
S['heart']=lambda:[heart(1.),heart(.97)]
# the rest of the house: far away, behind a wall, and never the same
def far(x,v=.30,hi=900):return ready(band(wet(x,place('hall'),1.4).mean(1),70,hi),v,b=.5,floor=-40,most=2.8)
S['house']=lambda:[far(board(.6,.9)),far(rec('3-103401-B',2.,3.6,.6)),far(mixed((sock(.7),0,1.),(sock(.7),.62,.9),(sock(.68),1.22,.8),(board(.6,.6),1.3,.5)),.34),far(rec('doorClose_4',k=.8),.34,700),far(mixed(*[(rec('wood_hit_04',k=.7),t,v) for t,v in((0,1.),(.31,.7),(.74,.8))]),.26,600),far(rec('5-191497-A',.4,2.6,.7),.26,1100)]
# ---------- somebody lays a hand on your shoulder ----------
def strings(notes,sec,kind='Trem',folder='Violin Section',bend=0.,octave=1):
    I=Inst(VSCO+'Strings/'+folder+'/'+kind,vel=('v1','v2','v3'),octave=octave);o=np.zeros((int(sec*SR),2))
    for i,m in enumerate(notes):y=I.note(m,sec-.2,.9,.2);o[:len(y)]+=y[:len(o)]*(.8+.2*np.sin(i*2.1))
    if bend:n=len(o);t=np.arange(n)/SR;p=np.cumsum(1+bend*np.clip(t/sec,0,1)**2);p=p[p<n-1];i=p.astype(int);f=(p-i)[:,None];o=o[i]*(1-f)+o[i+1]*f
    return o
def sting(v):
    hi=strings([88,89,91,92,95,96,98] if v else [86,87,90,91,93,96,97],1.9,bend=.10);lo=strings([40,41,46],1.9,'trem','Cello Section');boom=load(VCSL+'Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_ff.wav');gl=rec('bfh1_glass_breaking_03' if v else 'bfh1_glass_breaking_01');sl=rec('slam_0'+('4' if v else '2'),k=.62)
    y=mixed((band(boom,26,400),0,1.),(sl,0,.85),(hi*np.exp(-np.arange(len(hi))/SR*1.1)[:,None],.0,.75),(lo*np.exp(-np.arange(len(lo))/SR*1.3)[:,None],0,.6),(band(gl,900,None),.02,.28),(rec('Unpleasant Scraping 2',.3,1.1,1.1),.02,.30),(tape(bell_(1.),.5),.03,.25));y=np.tanh(y/peak(y)*2.2);return ready(fade(y,.0005,.5),.98,room='nursery',wetness=.35,a=.0005,b=.7,lo=28,most=2.5)
S['sting']=lambda:[sting(0),sting(1)]
# ---------- music ----------
BEAT=.4
A1='B5:2 E6 | G6:2 F#6 | E6:2 B5 | C6:3 | C6:2 E6 | A6:2 G6 | F#6 E6 D#6 | E6:3';A2='B5:2 E6 | G6:2 F#6 | E6:2 B5 | C6:3 | C6:2 E6 | B6:2 A6 | G6 F#6 D#6 | E6:3'
B_='D6:1.5 E6:.5 D6 | B5:2 G5 | F#6:1.5 G6:.5 F#6 | D6:3 | C6:1.5 D6:.5 C6 | A5:2 F#6 | E6 D#6 F#6 | B5:3';A3='B5:2 E6 | G6:2 F#6 | E6:2 B5 | C6:3 | C6 E6 A6 | C7:2 B6 | F#6 G6:.5 F#6:.5 D#6 | E6:3'
CH=dict(Em=('E4','B4','G5'),Am=('A4','E5','C5'),B7=('B4','D#5','A5'),G=('G4','D5','B4'),D=('D5','F#5','A4'),F=('F5','A4','C5'));CHORD='Em Em Em Am Am Am B7 Em Em Em Em Am Am B7 B7 Em G G D D Am D B7 B7 Em Em Em Am Am Am B7 Em'.split()
_I={}
def comb(n,v=.7,dur=2.2):
    """one tooth of the steel comb: a thumb piano, played so fast that it becomes small, and the shine of a glockenspiel on top"""
    if not _I:_I['k']=Inst(VCSL+'Idiophones/Plucked Idiophones/Kalimba, Kenya',octave=1);_I['g']=Inst(VCSL+'Idiophones/Struck Idiophones/Glockenspiel',vel=('soft','medium','loud'),struck=True,octave=1)
    m=midi(n);a=_I['k'].note(m,dur,.9,.5,40);g=_I['g'].note(m,dur,.12,.6,40);g=g/peak(g);a=a/peak(a);n_=max(len(a),len(g));o=np.zeros((n_,2));o[:len(a)]+=band(a,300)*.62;o[:len(g)]+=g*.42;return o*v
def box():
    """32 bars of a waltz that somebody has wound up too often"""
    n=96*BEAT;o=np.zeros((int((n+4)*SR),2));q=np.random.default_rng(7);late=lambda:abs(q.normal(0,.008));mel=sheet(' '.join((A1,A2,B_,A3)))
    for b,ns,d in mel:o=put(o,b*BEAT+late(),comb(ns[0],.88+.12*(b%3==0)),1.)
    for i,c in enumerate(CHORD):
        lo,m,h=CH[c];t=i*3*BEAT;o=put(o,t+late(),comb(lo,.55));o=put(o,t+BEAT+late(),comb(m,.27));o=put(o,t+2*BEAT+late(),comb(h,.27))
        if i in(19,23):o=put(o,t+2.5*BEAT,comb('F6' if i==19 else 'C6',.20))
    # the clockwork underneath, and the small wooden box around it
    w=band(rec('4-191327-A',.2,4.8),900,9000);w=w/rms(w);k=np.zeros(len(o))
    for i in range(int(len(o)/SR/4.4)+1):k=put(k,i*4.4,fade(w,.1,.1),1.)[:len(o)]
    o+=k[:,None]*rms(o)*.050;o=band(bell(bell(o,720,2.5,1.2),330,2.,1.),170,12500);return loop(level(wet(o,place('nursery'),.22),.6)[:int((n+3.9)*SR)],n)
def night():
    """the nursery while nothing happens: wind around the house, a clock on the landing, and a fire that is almost out"""
    P=36.;n=int(P*SR);o=np.zeros((n+SR*3,2));q=np.random.default_rng(3)
    wd=load(path('3-117504-A'),stereo=True);w2=load(path('3-117504-B'),stereo=True);w=np.concatenate([fade(wd,.8,.8),np.zeros((1,2))]);at=0.
    for i in range(9):x=fade(band(tape(one([wd,w2]),u(.80,.98)),70,1500),1.6,1.6);o=put(o,at,np.stack([x[:,0],np.roll(x[:,1],900)],1),u(.5,1.)*.5/rms(x)*.06);at+=4.2
    ck=rec('4-198965-A',0.,5.);H=hits(ck,.12,-16);H=[h for h in H if h[1]-h[0]<.3];tk=[fade(ck[int(a*SR):int((a+.16)*SR)],.002,.06) for a,b in H[:6]] or [ck[:3000]]
    for i in range(int(P/.9)):x=wet(band(tk[i%len(tk)],200,4200),place('hall'),.9);o=put(o,i*.9,x*np.array([1.,.45]),.020/peak(x))
    fr=rec('3-158476-A' if '3-158476-A' else '',0,5)
    for i in range(9):x=fade(band(fr,500,7000),.5,.5);o=put(o,i*4.1,np.stack([x*.35,x],1),.010/rms(x)*.5)
    return loop(o,P)*1.
def dread():
    """strings that hold their breath: louder the closer somebody is"""
    P=16.;o=np.zeros((int((P+3)*SR),2));cb=Inst(VSCO+'Strings/Solo Contrabass/Trem',vel=('v1','v2','v3'),octave=1);ce=Inst(VSCO+'Strings/Cello Section/trem',vel=('v1','v2','v3'),octave=1);vn=Inst(VSCO+'Strings/Violin Section/Trem',vel=('v1','v2','v3'),octave=1)
    sw=lambda x,a=1.2,b=1.2:fade(x,a,b)
    for t,I,m,d,v in((0,cb,28,4.6,.9),(4,cb,28,4.6,.9),(8,cb,29,4.6,.9),(12,cb,28,5.,.9),(0,ce,40,4.6,.6),(4,ce,41,4.6,.6),(8,ce,40,4.6,.6),(12,ce,39,5.,.6),(1,vn,88,5.,.22),(5,vn,89,5.,.24),(9,vn,88,4.,.2),(12,vn,87,5.,.24),(3,vn,94,4.,.10),(10,vn,95,4.,.12)):x=I.note(m,d,.35,.4,20);o=put(o,t,sw(x/peak(x)),v)
    return loop(level(wet(o,place('hall'),.35),.62)[:int((P+2.9)*SR)],P)
TUNES=dict(box=(box,'72k',.55),night=(night,'64k',None),dread=(dread,'64k',.6))
def tidy():
    o=np.zeros((int(4.2*SR),2))
    for t,n,v in((0,'E5',.7),(.16,'B5',.75),(.32,'E6',.8),(.48,'G#6',.85),(.66,'B6',.9),(.90,'E7',1.),(.90,'G#5',.6),(.90,'E4',.6)):o=put(o,t,comb(n,v,2.6))
    return ready(o,.62,room='nursery',b=.5)
S['tidy']=lambda:[tidy()]
if __name__=='__main__':
    want=sys.argv[1:]
    if not want or any(k in S for k in want):
        R=np.random.default_rng(11);L={k:f() for k,f in S.items()};write(OUT,L)
        y=place('nursery');save(OUT+'/room.mp3',level(y[:int(.85*SR)],.9),'112k')
    for k,(f,r,v) in TUNES.items():
        if not want or k in want:y=f();y=level(y,v) if v else y;save(f'{OUT}/{k}.mp3',y,r);print(k,f'{len(y)/SR:.1f} s',os.path.getsize(f'{OUT}/{k}.mp3')//1024,'kB, peak',round(peak(y),2),'rms',round(rms(y),3))
    if not want:credits('The Doll\'s House',('Instruments from the Versilian Community Sample Library (kalimba, glockenspiel, bass drum, sleigh bells) and the VSCO 2 Community Edition (violins, cellos, double bass)','The voice of the child: Pocket TTS'));print(len(used),'recordings used')
