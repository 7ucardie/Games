"""python crypt.py [name …] : everything you hear in The Crypt. Real wood, real stones, a real church bell; bones are claves, plates and dry wood together. The game adds the room itself (room.mp3)."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE]
from lib import *;from pack import write,ready,loop,loud
OUT=os.environ.get('OUT',HERE+'/../../the-crypt/sound');R=np.random.default_rng(23);u=R.uniform
_w={}
def turn(*l):
    """the next one of a list each time, so that no two versions begin with the same recording"""
    k=l;_w[k]=_w.get(k,-1)+1;return l[_w[k]%len(l)]
n_=lambda f,n:[f(i) for i in range(n)]
DR=VCSL+'Membranophones/Struck Membranophones/';ID=VCSL+'Idiophones/Struck Idiophones/'
_f={}
def ins(f,k=1.,a=0,b=None,floor=-46):
    """a stroke on an instrument, wherever it is in that folder"""
    if f not in _f:d,n=f.rsplit('/',1);_f[f]=glob.glob(glob.escape(d)+'/**/'+glob.escape(n),recursive=True)[0]
    x=load(_f[f]);x=trim(x,floor,.001);x=x[int(a*SR):int(b*SR) if b else None];return tape(x,k)
swell=lambda x,a,b:fade(x,a,b)
# ---------- what things are made of ----------
def bone(k=1.,v=1.):
    """a dry bone that lands on stone: hollow, short, and never alone"""
    c=ins(ID+'Claves/'+turn('claves_mf.wav','claves_mf_2.wav','claves_mf_3.wav','Claves1_Hit_v2_rr1_Mid.wav'),.60*k*u(.95,1.06),0,.16);w=rec(turn('wood_hit_08','wood_hit_09','wood_hit_07','bfh1_wood_hit_02'),k=1.18*k*u(.95,1.06))[:int(.16*SR)];p=rec(turn('impactPlate_light_000','impactPlate_light_002','impactPlate_light_003'),k=1.25*k*u(.95,1.06))[:int(.10*SR)];return mixed((band(c,300,5200),0,.50),(fade(w,.0005,.05),.0,.80),(band(fade(p,.0005,.06),700,7500),.001,.34))*v
def clatter(n,k=1.,sec=.3,slow=1.):
    """several bones, one after the other"""
    o=[];t=0.
    for i in range(n):o.append((bone(k*u(.86,1.22)),t,(1-.5*i/n)*u(.6,1.)));t+=sec/n*u(.55,1.5)*slow
    return mixed(*o)
pebbles=lambda k=1.:rec(turn('stones_01','sfx100v2_stones_01','stones_02','sfx100v2_stones_02','stones_04','sfx100v2_stones_03'),k=k*u(.94,1.06))
rock=lambda k=1.:rec(turn('bfh1_rock_falling_01','bfh1_rock_falling_03','bfh1_rock_falling_05','bfh1_rock_falling_06','bfh1_rock_falling_09'),k=k*u(.95,1.05))
pick=lambda k=1.:rec(turn('impactMining_000','impactMining_002','impactMining_004','impactMining_001','impactMining_003'),k=k*u(.96,1.05))[:int(.5*SR)]
plank=lambda k=1.:rec(turn('impactPlank_medium_000','impactPlank_medium_003','impactPlank_medium_001','impactPlank_medium_004','impactPlank_medium_002'),k=k*u(.95,1.05))
def deep(k=1.,sec=.45,hard=3.):
    """the weight underneath: a bass drum, pressed until a phone can play it too"""
    x=ins(DR+'Bass Drum 1/'+turn('BDrumNew_hit_v5_rr1_Sum.wav','BDrumNew_hit_v5_rr2_Sum.wav','BDrumNew_hit_v7_rr1_Sum.wav'),k,0,sec);x=band(x,34,620);x=np.tanh(x/peak(x)*hard);return fade(x,.0008,sec*.6)
def rope(k=1.,sec=.4):
    """a rope with something heavy on it"""
    f,a,q=turn(('3-103401-A',3.45,1.),('2-91912-B',1.95,1.),('3-103401-A',1.95,1.3),('3-103401-B',3.45,1.),('3-103401-A',.5,1.3),('2-91912-A',3.45,1.3),('creak3',.0,1.3));x=rec(f,a,a+sec*1.5*max(.4,k),k*q,cut=False);return fade(band(x[:int(sec*SR)],300,5200),.03,.12)
cloth=lambda k=1.:rec(turn('cloth1','cloth3','cloth2','cloth4'),k=k*u(.94,1.08))
S={}
# ---------- what hangs on the ropes ----------
hide=lambda k=1.:rec(turn('Course Fabric 1','Course Fabric 3','Course Fabric 2','Course Fabric 5','Course Fabric 4'),k=k*u(.95,1.08))
S['move']=lambda:n_(lambda i:ready(mixed((fade(band(hide(1.35),220,5200)[:int(.13*SR)],.004,.07),0,.55),(rope(1.15,.15),.0,.45),(band(rec(turn('wood_hit_04','wood_hit_05','wood_hit_06','bfh1_wood_hit_01'),k=.8*u(.95,1.06)),120,2400)[:int(.10*SR)],.004,.50)),.34,most=.19,b=.07),6)
S['turn']=lambda:n_(lambda i:ready(mixed((fade(band(rec(turn('Classic Swish 3','Swish 3','Gentle Swish','Swish 2'),k=1.05*u(.95,1.08)),250,7000),.01,.1),0,.75),(rope(1.15,.26),.02,.42),(cloth(1.2),.0,.25)),.42,most=.34),5)
S['stuck']=lambda:n_(lambda i:ready(mixed((plank(.95)[:int(.16*SR)],0,.7),(rope(.9,.16),.01,.5)),.44,most=.2),3)
def come(i):
    """a pulley up there lets down the next one"""
    r=ins(ID+'Ratchet/'+turn('Ratchet2_Slow_rr1_Mid.wav','Ratchet1_Slow_rr1_Mid.wav'),.72,turn(.0,.3,.6,.9),None)[:int(.34*SR)];return ready(mixed((rope(1.,.46),.0,.55),(band(fade(r,.01,.15),300,4200),.03,.42),(rec(turn('chain_01','chain_02'),k=.9*u(.95,1.05)),.10,.20),(band(hide(.9),200,4000),.0,.55)),.40,most=.58,b=.2)
S['come']=lambda:n_(come,5)
S['whip']=lambda:n_(lambda i:ready(mixed((fade(band(rec(turn('Classic Swish 1','Swish 5','Classic Swish 2','Swish 4'),k=.86*u(.95,1.05)),180,6000),.004,.06),0,1.),(rope(1.9,.12),0,.35)),.50,most=.26),4)
def slab(sec,k=.5,lo=70,hi=2600,seed=0):
    """stone that grinds over stone: sandpaper, slowed down until it weighs a ton, and grit that breaks under it"""
    q=np.random.default_rng(seed+5);a=rec('Smooth Texture 1',.1,2.9,k);b=rec('Smooth Texture 7',.1,2.0,k*.8);o=np.zeros(int(sec*SR));t=0.
    for x,v in((a,1.),(b,.8)):
        t=0.
        while t<sec:y=fade(x,.10,.16);o=put(o,t,y[:max(1,len(o)-int(t*SR))],v/rms(y)*.1);t+=len(y)/SR-.18
    for i in range(int(sec*11)):y=pebbles(.6*q.uniform(.8,1.3));t=q.uniform(0,sec-.1);o=put(o,t,y[:max(1,len(o)-int(t*SR))],.08*q.uniform(.3,1.)/peak(y)*2)
    w=1+.35*np.sin(np.arange(len(o))/SR*2*np.pi*3.1+1)+.25*np.sin(np.arange(len(o))/SR*2*np.pi*7.3);return band(o*w,lo,hi)
S['keep']=lambda:n_(lambda i:ready(mixed((fade(slab(.42,.62,160,3600,i),.03,.12),0,.75),(pick(.62),.36,.9),(pebbles(.9),.38,.35),(deep(1.1,.3),.36,.5)),.60,most=.9,b=.2),3)
# ---------- it lands ----------
S['bone']=lambda:n_(lambda i:ready(mixed((clatter(4,1.,.15),0,1.),(deep(1.35,.22),.0,.36),(pebbles(1.2),.02,.16)),.66,most=.5),6)
S['wood']=lambda:n_(lambda i:ready(mixed((plank(.70),0,1.),(rec(turn('doorClose_1','doorClose_2','doorClose_3','doorClose_4'),k=.72),0,.55),(deep(1.,.4),0,.85),(rec(turn('metalLatch','beltHandle1','beltHandle2'),k=.9),.03,.22),(clatter(3,1.1,.16),.05,.20)),.84,most=.75),5)
S['stone']=lambda:n_(lambda i:ready(mixed((pick(.58),0,.85),(rock(.72),.0,.85),(deep(.82,.5),0,1.),(pebbles(.85),.06,.45),(pebbles(1.15),.16,.18)),.92,most=.95),5)
S['rattle']=lambda:n_(lambda i:ready(mixed(*[(band(plank(u(.95,1.1)),90,3000)[:int(.2*SR)],t,v) for t,v in zip(np.cumsum([0,*[u(.07,.12) for _ in range(3+i%3)]]),(1.,.7,.9,.6,.8,.5))],(rec(turn('metalLatch','beltHandle2'),k=1.05),.05,.28),(rope(.8,.4),.04,.25)),.60,most=.75),5)
# ---------- rows go under ----------
def bury(n,i):
    """earth and stones come down over n rows, and somebody breathes out at last"""
    s=.62+.18*n;o=[(deep(.95-.08*n,.5+.1*n),0,.9),(deep(.8-.06*n,.55),.10,.6),(fade(band(rec(turn('wood_cracking_01','wood_cracking_02','wood_cracking_04'),k=.72),150,6000),.001,.05),0,.5)]
    for q in range(5+4*n):t=s*(q/(5+4*n))**1.15*u(.9,1.1);o.append((rock(u(.62,.98)) if q%2 else pebbles(u(.66,1.1)),t,(1-.62*q/(5+4*n))*u(.55,1.)))
    b,c,d=turn(('4-205526-A',1.95,3.50),('2-95567-A',.1,1.8),('4-205526-A',.82,2.74));a=band(rec(b,c,d,.74),300,4200);o.append((fade(a,.25,.7),.14,.16+.02*n))
    if n>2:o.append((fade(ins(DR+'Bass Drum 2/bassdrum_roll_ff.wav',.9,.2,.2+s+.5),.05,.5),.05,.55))
    return ready(mixed(*o),.80+.04*n,most=s+1.15,b=.45,lo=38)
for n in(1,2,3,4):S[f'bury{n}']=lambda n=n:n_(lambda i:bury(n,i),4 if n==1 else 3 if n==2 else 2)
def souls(n):
    """whoever was in it floats away: wet glasses and a breath, never quite the same chord"""
    g=Inst(VCSL+'Idiophones/Friction Idiophones/Wine Glasses/Sustains',octave=0) if 'g' not in _w else _w['g'];_w['g']=g;ch=[(74,81),(77,82),(74,79),(72,81)][n];o=np.zeros(int(2.4*SR))
    for j,m in enumerate(ch):x=g.note(m,1.7,.7,.6).mean(1);o=put(o,.02+j*.07,fade(x,.35,.9),.7/peak(x))[:int(2.4*SR)]
    b=band(rec('4-205526-A',.82,2.74,.66),700,5200);o=put(o,.1,fade(b,.5,1.1)[:int(2.2*SR)],.34/peak(b))[:int(2.4*SR)];return ready(o,.40,most=2.3,b=.8,lo=200)
S['soul']=lambda:n_(souls,4)
S['rise']=lambda:n_(lambda i:ready(mixed((fade(slab(.62,.46,60,2400,i+20),.02,.2),0,.9),(rock(.6),.02,.7),(rec('bfh1_rock_breaking_0'+str(1+i),k=.7),.0,.8),(deep(.7,.6),.02,1.),(rock(.75),.28,.5),(pebbles(.8),.4,.4)),.92,most=1.3,b=.3,lo=36),2)
def groan(a,k,v=.7):
    x=rec(*a,k);return band(x,80,5200)
def wake(i):
    """the lid flies off, and he was not asleep"""
    g=[('Growl 1',.2,2.1),('Growl 2',.15,2.1)][i];o=[(rec('wood_slam_0'+str(2+i),k=.74),0,1.),(rec(turn('wood_cracking_03','wood_cracking_01'),k=.7),0,.7),(deep(.8,.5),0,.9),(fade(groan(g,.66),.10,.6),.10,.75),(rec('creature_roar_03' if i else 'roar_05',k=.72),.08,.55),(plank(.62),.52,.55),(plank(.72),.74,.35),(rope(.6,.7),.02,.3)];return ready(mixed(*o),.96,most=2.2,b=.6,lo=38)
S['wake']=lambda:n_(wake,2)
# ---------- the end of a level ----------
def toll(i):
    """one stroke of a church bell, out there above the trees"""
    f,a,b,k=[('5-219044-A',1.50,4.95,.80),('2-56926-A',1.03,3.15,.70)][i];x=rec(f,a,b,k,cut=False);x=band(x,90,6500);n=len(x);x=x*np.exp(-np.clip(np.arange(n)/SR-1.2,0,None)*.9);return ready(fade(x,.002,1.2),.86,most=4.2,b=1.2,lo=70,floor=-60)
S['toll']=lambda:n_(toll,2)
def puff(i):
    """a breath that blows out a candle, and the wick that goes on hissing for a moment"""
    b=band(rec(turn('sfx100v2_air_03','breath_02','breath','dropLeather'),k=.95*u(.95,1.08)),250,5200);z=band(rec('sfx100v2_air_02',.1,.6,1.3),3000,9000);return ready(mixed((fade(b[:int(.28*SR)],.006,.16),0,1.),(fade(z,.01,.3),.05,.07)),.44,most=.42,b=.16)
S['out']=lambda:n_(puff,5)
def light(i):
    """a wick that catches"""
    f=band(rec(turn('spell_fire_07','spell_fire_01','spell_fire_05','spell_fire_02'),k=1.15*u(.95,1.08)),220,6500);c=band(rec('3-158476-A',.3+.5*i,1.1+.5*i),900,8000);return ready(mixed((fade(f[:int(.45*SR)],.02,.28),0,1.),(fade(c[:int(.5*SR)],.05,.3),.08,.22)),.46,most=.5,b=.2)
S['light']=lambda:n_(light,5)
def sink():
    """the floor of the grave slides open, and everything goes down with it"""
    L=2.05;o=[(fade(slab(L,.40,55,2300,3),.10,.30),0,1.),(fade(ins(DR+'Bass Drum 2/bassdrum_roll_ff.wav',.80,.3,.3+L*.8),.35,.4),.0,.62)];th=band(rec('3-144891-A',.3,4.6,.9),50,1300);o.append((fade(th[:int(L*SR)],.3,.5),.0,.60))
    for i in range(26):t=.25+1.65*(i/26)**.8;o.append(([rock,pebbles,lambda k:bone(k),plank][i%4](u(.55,.95)),t,u(.25,.6)*(1-.3*t/L)))
    o.append((rope(.45,1.2),.3,.30));return ready(mixed(*o),.94,most=2.5,b=.35,lo=38)
S['sink']=lambda:[sink()]
S['slam']=lambda:n_(lambda i:ready(mixed((rec('slam_0'+('2' if i else '7'),k=.50),0,.8),(pick(.42),0,.9),(deep(.55,1.0,4.),0,1.),(deep(.8,.5),.004,.7),(rock(.55),.01,.7),(pebbles(.7),.10,.35),(pebbles(.9),.24,.20),(fade(band(rec('3-144891-A',1.,3.,.8),45,700),.02,1.2),.02,.5)),.99,most=1.9,b=.7,lo=34),2)
def whole():
    """two hundred bones find each other, and for a moment somebody is complete"""
    o=[];t=0.
    for i in range(15):o.append((bone(.78+.055*i),t,.35+.045*i));t+=.085*(.93**i)
    o.append((clatter(3,1.5,.1),t,.6));h=inst('harp');
    for j,m in enumerate((50,57,62,65,69,74,77,81)):x=h.note(m,2.6,.55,.6).mean(1);o.append((x,t+.06+j*.055,.42+.03*j))
    c=inst('glock');
    for j,m in enumerate((86,89,93)):x=c.note(m,1.8,.3,.6).mean(1);o.append((x,t+.5+j*.11,.15))
    return ready(mixed(*o),.80,most=3.9,b=.9,lo=60)
S['whole']=lambda:[whole()]
def over():
    """the lid goes on. Then an organ, far too low"""
    o=[(rec('wood_slam_04',k=.5),0,.8),(deep(.5,1.2,4.),0,1.),(rec('doorClose_3',k=.5),.0,.7),(fade(slab(.9,.42,60,2200,9),.05,.3),.0,.35)];p=inst('pedal');g=inst('organ');t=.62
    for m,I,v in((38,p,.9),(50,g,.42),(53,g,.34),(57,g,.34),(62,g,.28),(63,g,.16)):x=I.note(m,2.9,.8,1.5).mean(1);o.append((fade(x,.06,1.6),t,v))
    return ready(mixed(*o),.95,most=5.2,b=1.2,lo=34)
S['over']=lambda:[over()]
S['heart']=lambda:[ready(heart(k),.84,lo=40,hi=900) for k in(1.,.97)]
# ---------- somebody is in there with you ----------
def hit(notes,low,sec=1.7,up=.12):
    hi=strings(notes,sec,bend=up);lo=strings(low,sec,'trem','Cello Section');die=lambda x:x*np.exp(-np.arange(len(x))/SR*1.35)[:,None];return[(die(hi),0,.70),(die(lo),0,.62),(deep(.6,.9,4.),0,1.),(ins(ID+'Suspended Cymbal 1/susCymb1_hit_f1.wav',.8,0,1.6),0,.24),(ins(ID+'Gong 1/gong_scrape_mf.wav',1.1,0,1.2),0,.20)]
def press(o,most=2.4,b=.7,to=-9.5):
    """everything at once, driven until it is as loud as it can be: nothing else in the game comes near"""
    y=mixed(*o);y=band(y,45);y=y/peak(y)
    for g in(1.6,2.,2.5,3.1,3.9,4.8,6.,7.5,9.):
        z=np.tanh(y*g)/np.tanh(g);z=level(z,.99)
        if 20*np.log10(loud(z))>to:break
    return ready(fade(z,.0005,.4),.99,a=.0005,b=b,lo=30,most=most)
def slap():
    """a dead hand flat against the glass, right in front of your nose"""
    g=rec('5-233605-A',k=.86)[:int(.5*SR)];return press([*hit([86,87,91,92,95,96],[39,40,45],1.5),(g,0,1.),(rec('slam_06',k=.72),0,.75),(rec('impactPlate_heavy_002',k=.62),.0,.7),(rec('impactGlass_heavy_001',k=.45),.004,.45),(rec('slime_08',k=.9),.0,.35),(clatter(4,.9,.12),.01,.4),(rec('sfx100v2_footstep_wet_03',k=.7),.0,.7)],most=2.)
def roar():
    """a wolf the size of a door: a big dog that means it, somebody who snores, and both at less than half speed"""
    a=rec('2-117271-A',2.65,4.99,.47);b=rec('3-151557-A',1.59,3.05,.47);c=rec('angerdog2',2.53,4.46,.60);d=rec('1-59513-A',.80,1.8,.46);e=rec('roar_04',k=.50);L=int(2.1*SR)
    return press([*[(x,t,v*.45) for x,t,v in hit([85,86,90,91,97],[38,39,44],1.6)],(fade(a[:L],.004,.7),0,1.),(fade(band(b,60,4500)[:L],.02,.7),.0,.65),(fade(c[:L],.01,.7),.02,.70),(fade(e,.005,.4),.0,.8),(fade(d[:L],.01,.7),.05,.55)],most=2.3)
def shriek():
    """she has been waiting for you: a hungry baby and eight violins, all much too slow"""
    a=rec('3-152007-D',.06,2.66,.60);b=rec('1-211527-C',3.5,4.98,.66);c=rec('4-133047-A',0,None,.52);L=int(1.75*SR);return press([*[(x,t,v*.8) for x,t,v in hit([88,89,92,93,96,97,99],[41,42,47],1.7,.2)],(fade(band(a,250,8000)[:L],.006,.7),.0,1.),(fade(band(b,300,8000)[:L],.01,.6),.0,.85),(fade(band(c,200,3000)[:L],.02,.7),.0,.22)],most=2.2)
def hiss():
    """the Count does not like to be woken: teeth, breath, and a cape"""
    a=band(rec('sfx100v2_air_01',0,2.2,.95),1500,11000);a=a*(1+.5*np.sin(np.arange(len(a))/SR*2*np.pi*23));c=rec('4-133047-B',2.32,4.92,.62);m=rec('monster_19',k=.8);return press([*[(x,t,v*.5) for x,t,v in hit([84,85,90,91,95],[37,38,43],1.5)],(fade(a[:int(1.7*SR)],.004,.8),.0,1.),(fade(band(c,90,4000)[:int(1.5*SR)],.01,.5),.0,.75),(m,.0,.6),(rec('Course Fabric 2',k=.7),.05,.5),(rec('wood_slam_02',k=.68),.0,.6)],most=2.1)
S['slap']=lambda:[slap()]
S['roar']=lambda:[roar()]
S['shriek']=lambda:[shriek()]
S['hiss']=lambda:[hiss()]
S['slide']=lambda:[ready(mixed((fade(band(rec('misc_17',k=.55),400,5200)[:int(.9*SR)],.05,.3),.05,.40),(fade(band(rec('Smooth Texture 8',k=.8),200,4000)[:int(.9*SR)],.05,.3),0,1.)),.42,most=.95,b=.3)]
S['breath']=lambda:[ready(fade(band(rec(n,a,b,k),130,6500),.15,.3),.66,lo=110) for n,a,b,k in(('4-205526-A',1.95,3.50,.82),('4-205526-A',.82,2.74,.84),('2-95567-A',2.3,4.0,.80))]
S['growl']=lambda:[ready(mixed((fade(band(rec('Growl 2',.15,2.6,.62),45,3000),.15,.5),0,1.),(fade(band(rec('3-151557-A',1.59,3.05,.5),60,2600),.2,.5),.10,.6)),.74,most=2.2,b=.5,lo=40),ready(mixed((fade(band(rec('angerdog2',2.53,4.46,.62),60,3000),.15,.5),0,1.),(fade(band(rec('Growl 1',.2,2.1,.6),45,2000),.2,.5),.0,.8)),.74,most=2.2,b=.5,lo=40)]
S['lid']=lambda:[ready(mixed((fade(rec('3-103401-B',.3,2.4,.62),.05,.3),0,.9),(fade(slab(1.5,.7,200,3000,30),.1,.3),.1,.22),(rec('metalLatch',k=.8),.02,.3)),.60,most=2.,b=.4)]
# ---------- the crypt itself, when nothing happens ----------
def far(x,v=.30,hi=1100):return ready(band(wet(x,place('vault'),1.7).mean(1),80,hi),v,b=.6,floor=-42,most=3.2)
def drip(i):
    f,a,b=[('1-50623-A',0,5),('3-156907-A',0,5),('4-212604-C',0,5),('5-241846-A',0,5),('4-212604-B',0,5)][i];x=rec(f);H=[h for h in hits(x,.12,-18) if h[1]-h[0]<.5];p,q=H[min(i%3,len(H)-1)];y=band(x[int(p*SR):int(q*SR)],350,7500);return ready(wet(fade(y,.001,.05),place('vault'),.8).mean(1),.30,most=1.6,b=.5,lo=250)
S['drip']=lambda:n_(drip,5)
S['far']=lambda:[far(rope(.55,1.1)),far(mixed(*[(rec(n,k=.62),t,v) for n,t,v in(('chain_01',0,1.),('chain_03',.35,.8),('chain_02',1.1,.6))]),.24,2400),far(mixed((plank(.5),0,1.),(plank(.55),.8,.8),(plank(.5),1.05,.6)),.30,700),far(slab(1.3,.5,70,1400,40),.26,900),far(rec('5-191497-A',.4,2.6,.55),.22),far(rec('Growl 1',.2,2.1,.5),.20,600)]
def air():
    """wind that finds its way in through the grating, a few candles, and water somewhere behind the wall"""
    P=34.;n=int(P*SR);o=np.zeros((n+SR*3,2));q=np.random.default_rng(3);wd=[load(path(k),stereo=True) for k in('3-117504-A','3-117504-B','4-181563-A')];at=0.
    for i in range(9):x=fade(band(tape(wd[i%2],q.uniform(.62,.80)),60,1000),1.8,1.8);x=x[:int(6.2*SR)];x=bell(x,q.uniform(190,330),9,2.2);o=put(o,at,np.stack([x[:,0],np.roll(x[:,1],1100)],1),q.uniform(.5,1.)*.045/rms(x));at+=3.9
    fr=rec('3-158476-A',0,5)
    for i in range(9):x=fade(band(fr,900,8000),.5,.5);o=put(o,i*3.9,np.stack([x,np.roll(x,9000)],1),.0045/rms(x))
    v=place('vault')
    for i in range(13):
        k=int(q.integers(0,5));f=['1-50623-A','3-156907-A','4-212604-C','5-241846-A','4-212604-B'][k];x=rec(f);H=[h for h in hits(x,.12,-18) if h[1]-h[0]<.5];p,r=H[q.integers(len(H))];y=wet(fade(band(x[int(p*SR):int(r*SR)],400,7000),.001,.05),v,1.4);l=q.uniform(.2,1.);o=put(o,q.uniform(0,P-.5),y*np.array([l,1.2-l]),q.uniform(.02,.06)/peak(y))
    return loop(o,P)
TUNES=dict(air=(air,'56k',None))
if __name__=='__main__':
    want=sys.argv[1:]
    if not want or any(k in S for k in want):
        L={k:f() for k,f in S.items() if not want or 'OUT' not in os.environ or k in want};write(OUT,L);save(OUT+'/room.mp3',level(place('vault')[:int(1.7*SR)],.9),'112k')
    for k,(f,r,v) in TUNES.items():
        if not want or k in want:y=f();y=level(y,v) if v else y;save(f'{OUT}/{k}.mp3',y,r);print(k,f'{len(y)/SR:.1f} s',os.path.getsize(f'{OUT}/{k}.mp3')//1024,'kB, peak',round(peak(y),2),'rms',round(rms(y),3))
    if not want:credits('The Crypt',('Instruments from the Versilian Community Sample Library (claves, ratchet, bass drums, gong, cymbal, wine glasses, harp, glockenspiel, pipe organ) and the VSCO 2 Community Edition (violins, cellos)','The voice of the man with the ropes: Pocket TTS'));print(len(used),'recordings used')
