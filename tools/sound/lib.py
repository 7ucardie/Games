"""The recordings themselves: where they are, how to find them by name, and real instruments to play music on.
LIB = folder with the collections, all of them free to use without conditions (CC0):
  cc0-public-domain-sounds   github.com/lavenderdotpet/cc0-public-domain-sounds (packs by rubberduck, Kenney, Ben Burnes, MissLav and others)
  esc-50                     github.com/karolpiczak/esc-50, and of that only the clips that are marked CC0 in its LICENSE
  vcsl, vsco-2-ce            github.com/sgossner: the Versilian Community Sample Library and the VSCO 2 Community Edition"""
import os,re,sys,glob,json;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE]
import numpy as np;from air import *
LIB=os.environ.get('LIB','/home/claude');PD=LIB+'/lavenderdotpet/cc0-public-domain-sounds/';ESC=LIB+'/karolpiczak/esc-50/';VCSL=LIB+'/sgossner/vcsl/';VSCO=LIB+'/sgossner/vsco-2-ce/'
_ix=None;_cc0=None;used={}
def _index():
    global _ix,_cc0
    _ix={}
    for f in glob.glob(PD+'**/*',recursive=True):
        if f.rsplit('.',1)[-1].lower() in('wav','ogg','mp3','flac'):b=os.path.basename(f).rsplit('.',1)[0];p=os.path.relpath(f,PD).split('/')[0];_ix.setdefault(b,[]).append(f);_ix.setdefault(p+'/'+b,[]).append(f)
    _cc0={}
    for l in open(ESC+'LICENSE',encoding='utf8'):
        m=re.match(r'^- \[(.*?)\.ogg\]: clip derived from (.*?) \((http.*?)\) by (.*?) \[(.*)\]',l)
        if m:_cc0[m[1]]=(m[5],m[2],m[4],m[3])
def path(n):
    """'wood_hit_03', 'kenney_rpgaudio/creak1' or, with two dashes, a clip of ESC-50 such as '4-164243-A'"""
    if _ix is None:_index()
    if re.fullmatch(r'\d-\d+-[A-Z]',n):
        c=_cc0[n];assert c[0]=='CC0',(n,c);used[n]=f'{c[1]} by {c[2]} ({c[3]})';return glob.glob(f'{ESC}audio/{n}-*.wav')[0]
    f=_ix[n][0];p=os.path.relpath(f,PD);used[n]=p;return f
_mem={}
def rec(n,a=None,b=None,k=1.,stereo=False,cut=True):
    """recording n from second a to b, k times as fast"""
    q=(n,stereo)
    if q not in _mem:_mem[q]=load(path(n),stereo=stereo)
    x=_mem[q];x=x[int((a or 0)*SR):int(b*SR) if b else None];x=trim(x) if cut and a is None else x;x=tape(x,k) if k!=1 else x.copy();return fade(x,.002,.012)
# ---------- instruments ----------
N_={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())};N_.update({'Db':1,'Eb':3,'Gb':6,'Ab':8,'Bb':10})
def midi(n):
    """C4 is 60"""
    return n if isinstance(n,(int,float)) else N_[n[:-1]]+12*(int(n[-1])+1)
hz=lambda m:440*2**((midi(m)-69)/12)
def tone(x,near=None,struck=False):
    """which note is this? near = the name on the file; the answer may be octaves away from it"""
    x=x if x.ndim==1 else x.mean(1);i=int(np.argmax(np.abs(x)));y=x[i+int(.05*SR):i+int(.75*SR)];y=y*np.hanning(len(y));n=1<<17;F=np.abs(np.fft.rfft(y,n));f=np.fft.rfftfreq(n,1/SR);lo=np.searchsorted(f,24)
    if struck:k=lo+np.argmax(F[lo:]*np.minimum(1,f[lo:]/90));p=f[k]
    else:
        c=np.fft.irfft(F**1.2,n);a,b=int(SR/2100),int(SR/26);k=a+np.argmax(c[a:b]*(1-.12*np.log2(np.arange(a,b)/a)/6));k0,k1,k2=c[k-1],c[k],c[k+1];p=SR/max(1.,k+.5*(k0-k2)/(k0-2*k1+k2+1e-12))
    m=69+12*np.log2(p/440)
    if near is not None:m=m-12*np.round((m-near)/12) if not struck else m
    return float(m)
class Inst:
    """a folder of single notes, played at any pitch. vel = the words in the file names from soft to loud"""
    def __init__(s,folder,pat='',vel=(),struck=False,octave=0,skip=None,tune=True):
        s.n=[];s.cache={};s.tune=tune
        for f in sorted(glob.glob(glob.escape(folder)+'/**/*.wav',recursive=True)):
            b=os.path.basename(f)[:-4];q=b if not pat else (re.search(pat,b) or [None])[0]
            if q is None or (skip and re.search(skip,b)):continue
            m=re.search(r'(?<![A-Za-z])([A-G](?:#|b)?)(-?\d)(?!\d)',q)
            if not m:continue
            v=next((i for i,w in enumerate(vel) if w in b),0);s.n.append([N_[m[1]]+12*(int(m[2])+1+octave),v,f])
        assert s.n,(folder,'has no notes');s.struck=struck;s.nv=max(1,len(vel));s.rr={}
    def sample(s,i):
        if i not in s.cache:
            m,v,f=s.n[i];x=load(f,stereo=True);x=x[max(0,np.argmax(np.abs(x).max(1)>peak(x)*.02)-60):];d=0.
            if s.tune:d=tone(x,None if s.struck else m,s.struck)-m;d=(d+6)%12-6 if s.struck else d;d=d if abs(d)<.8 else 0.
            s.cache[i]=(x/peak(x),m+d)
        return s.cache[i]
    def note(s,m,dur=1.,vel=.7,rel=.25,far=14):
        """one note of that length; loudness follows vel, and so does the layer"""
        m=midi(m);w=vel*(s.nv-1);c=sorted(range(len(s.n)),key=lambda i:abs(s.n[i][0]-m)+2.5*abs(s.n[i][1]-w)+(0 if s.n[i][0]<=m else .4));b=s.n[c[0]];c=[i for i in c[:8] if s.n[i][0]==b[0] and s.n[i][1]==b[1]];k=(b[0],b[1]);s.rr[k]=s.rr.get(k,-1)+1;x,p=s.sample(c[s.rr[k]%len(c)]);y=tape(x[:int((dur+rel+.1)*SR*2**((m-p)/12))+400],2**((m-p)/12));n=int((dur+rel)*SR);y=y[:n].copy();r=min(len(y),int(rel*SR))
        if r:y[-r:]*=(np.cos(np.linspace(0,np.pi/2,r))**1.5)[:,None]
        return y*(.25+.75*vel)
_I={}
def inst(k):
    """the instruments that are used more than once"""
    if k not in _I:
        W=VSCO+'Woodwinds/';S_=VSCO+'Strings/';_I[k]={'thumb':lambda:Inst(VCSL+'Idiophones/Plucked Idiophones/Kalimba, Kenya',octave=1),'glock':lambda:Inst(VCSL+'Idiophones/Struck Idiophones/Glockenspiel',vel=('soft','medium','loud'),struck=True,octave=1),
         'organ':lambda:Inst(VCSL+'Aerophones/Edge-blown Aerophones/Pipe Organ/Loud',octave=ORG),'organ-soft':lambda:Inst(VCSL+'Aerophones/Edge-blown Aerophones/Pipe Organ/Quiet',octave=ORG),'pedal':lambda:Inst(VCSL+'Aerophones/Edge-blown Aerophones/Pipe Organ/Loud Pedal',octave=ORG),
         'flute':lambda:Inst(W+'Flute/susvib',octave=1),'oboe':lambda:Inst(W+'Oboe/Vib',octave=1),'clarinet':lambda:Inst(W+'Clarinet/susLong',octave=1),'bassoon':lambda:Inst(W+'Bassoon/vib',octave=1),
         'violins':lambda:Inst(S_+'Violin Section/susVib',vel=('v1','v2'),octave=1),'violas':lambda:Inst(S_+'Viola Section/susvib',vel=('v1','v2'),octave=1),'cellos':lambda:Inst(S_+'Cello Section/susvib',vel=('v1','v3'),octave=1),'violin':lambda:Inst(S_+'Solo Violin/Arco Vib',vel=('_p','_f')),
         'pizz-high':lambda:Inst(S_+'Violin Section/Pizz',vel=('v1','v2'),octave=1),'pizz-mid':lambda:Inst(S_+'Viola Section/pizz',vel=('v1','v2'),octave=1),'pizz-low':lambda:Inst(S_+'Cello Section/pizzT',vel=('v1','v2','v3'),octave=1),'bass':lambda:Inst(S_+'Solo Contrabass/Pizz',vel=('v1','v3'),octave=1),
         'harp':lambda:Inst(VCSL+'Chordophones/Composite Chordophones/Concert Harp',vel=('_p','_mf','_f')),'harpsi':lambda:Inst(VCSL+'Chordophones/Zithers/Harpsichord, Flemish/Sustains/Low',octave=1)}[k]()
    return _I[k]
ORG=1
def comb(n,v=.7,dur=2.2):
    """one tooth of a steel comb in a music box: a thumb piano, played so fast that it becomes small, and the shine of a glockenspiel on top"""
    m=midi(n);a=inst('thumb').note(m,dur,.9,.5,40);g=inst('glock').note(m,dur,.12,.6,40);g=g/peak(g);a=a/peak(a);o=np.zeros((max(len(a),len(g)),2));o[:len(a)]+=band(a,300)*.62;o[:len(g)]+=g*.42;return o*v
def mixed(*l,sec=None):
    """(what, when, how loud) laid over each other"""
    l=[(x if x.ndim==1 else x.mean(1),t,v) for x,t,v in l];o=np.zeros(int((sec or max(t+len(x)/SR for x,t,v in l)+.02)*SR))
    for x,t,v in l:o=put(o,t,x[:max(0,len(o)-int(t*SR))],v/peak(x))
    return o
def heart(k):
    """two soft blows on a bass drum, pressed until a small speaker can play them too"""
    b,c=[load(VCSL+f'Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_pp{i}.wav') for i in(1,2)];y=mixed((fade(band(b[:int(.26*SR)],38,520),.003,.14),0,1.),(fade(band(c[:int(.24*SR)],38,420),.003,.14),.25*k,.70));y=np.tanh(y/peak(y)*3.);return fade(y,.002,.08)
def strings(notes,sec,kind='Trem',folder='Violin Section',bend=0.,octave=1):
    I=Inst(VSCO+'Strings/'+folder+'/'+kind,vel=('v1','v2','v3'),octave=octave);o=np.zeros((int(sec*SR),2))
    for i,m in enumerate(notes):y=I.note(m,sec-.2,.9,.2);o[:len(y)]+=y[:len(o)]*(.8+.2*np.sin(i*2.1))
    if bend:n=len(o);t=np.arange(n)/SR;p=np.cumsum(1+bend*np.clip(t/sec,0,1)**2);p=p[p<n-1];i=p.astype(int);f=(p-i)[:,None];o=o[i]*(1-f)+o[i+1]*f
    return o
def sheet(text):
    """'B5:2 E6 .:1 [E4 B4]:3' -> [(beat, [notes], beats)]. A dot is a rest"""
    o=[];t=0.
    for q in re.findall(r'\[[^\]]*\](?::[\d.]+)?|\S+',text):
        if q=='|':continue
        n,_,d=q.partition(':') if q[0]!='[' else (q[:q.index(']')+1],0,q[q.index(']')+2:]);d=float(d or 1)
        if n!='.':o.append((t,n.strip('[]').split(),d))
        t+=d
    return o
def credits(game,also=()):
    """writes down in docs/sounds.md which recordings a game uses"""
    f=HERE+'/../../docs/sounds.md';s=open(f).read();esc=sorted({f'- {v}' for k,v in used.items() if re.fullmatch(r'\d-\d+-[A-Z]',k)});pk={}
    for k,v in used.items():
        if not re.fullmatch(r'\d-\d+-[A-Z]',k):pk.setdefault(v.split('/')[0],set()).add(os.path.basename(v).rsplit('.',1)[0])
    t='\n'.join([f'### {game}','',*[f'- {a}' for a in also],*[f"- {p}: {', '.join(sorted(v))}" for p,v in sorted(pk.items())],*esc,''])
    k=re.compile(r'### '+re.escape(game)+r'\n.*?(?=\n### |\Z)',re.S);s=k.sub(lambda m:t.rstrip()+'\n',s) if k.search(s) else s.rstrip()+'\n\n'+t;open(f,'w').write(s)
