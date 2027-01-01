"""Everything that is lowered into The Crypt, in clay: bones set in dark mortar, coffins, old stone, and what is left when they break."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from clay import *
FONT='/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf'
def letters(t,X,Y,cx,cy,h,font=FONT,gap=0.,turn=0.):
    """1 inside the letters of t, 0 outside; h = height of a capital, in squares"""
    k=260;f=ImageFont.truetype(font,k);b=f.getbbox('H');cap=b[3]-b[1];w=[f.getlength(c)+gap*cap for c in t];im=Image.new('L',(int(sum(w))+80,int(k*1.7)));d=ImageDraw.Draw(im);x=40
    for c,l in zip(t,w):d.text((x,0),c,fill=255,font=f);x+=l
    a=np.asarray(im,np.float32)/255;s=cap/h;c,q=np.cos(turn),np.sin(turn);u=(X-cx)*c+(Y-cy)*q;v=-(X-cx)*q+(Y-cy)*c;return nd.map_coordinates(a,[(b[1]+b[3])/2-v*s,a.shape[1]/2+u*s],order=1)
def cells(c,i=.022,r=.055):
    """the outline of squares that hang together, a bit smaller and with round corners"""
    def f(X,Y):
        m=np.zeros(X.shape,bool)
        for x,y in c:m|=(np.abs(X-x)<=.5)&(np.abs(Y-y)<=.5)
        e=X[1,0]-X[0,0];d=nd.distance_transform_edt(m)*e;q=d>i+r;return nd.distance_transform_edt(~q)*e<r
    return f
def slab(s,c,seed,z0=-.47,z1=-.15,chips=9):
    """a tile of old mortar with the outline of squares c; here and there a corner is missing"""
    s.on('slab').plate(cells(c),z0,z1,.05);q=np.random.default_rng(seed)
    for _ in range(chips):
        x,y=c[q.integers(len(c))];a=q.integers(4);t=q.uniform(-.5,.5);dx,dy=[(.5,t),(-.5,t),(t,.5),(t,-.5)][a]
        if (round(x+np.sign(dx)*(abs(dx)==.5)),round(y+np.sign(dy)*(abs(dy)==.5))) in [tuple(v) for v in c]:continue
        r=q.uniform(.05,.11);s.egg((x+dx*1.02,y+dy*1.02,z1+q.uniform(-.02,.05)),(r*q.uniform(.8,1.7),r*q.uniform(.8,1.7),r),.015,cut=True)
    return s
# ---------- bones ----------
def skull_(s,o=(0,0,0),k=1.,jaw=True,mat='bone'):
    """a skull that looks at you; k = how large"""
    o=V(*o);P=lambda *a:o+V(*a)*k;E=lambda c,r,q=.05,**w:s.egg(P(*c),V(*(r if np.ndim(r) else (r,)*3))*k,q*k,**w);W=lambda p,r,q=.03,**w:s.rod([P(*v) for v in p],np.asarray(r)*k,q*k,.02*k,**w);B=lambda c,h,r,q,t=None:s.box(P(*c),V(*h)*k,r*k,q*k,t);s.on(mat)
    E((0,.135,-.06),(.405,.345,.405),0);E((0,.20,.10),(.33,.24,.26),.10);E((0,-.10,.10),(.255,.26,.27),.10)
    for i in(-1,1):E((i*.455,-.01,.10),(.075,.16,.20),.08,cut=True)
    for i in(-1,1):W([(i*.10,-.10,.345),(i*.225,-.085,.29),(i*.325,-.055,.12),(i*.345,-.02,-.06)],[.035,.056,.042,.030],.045);W([(i*.02,.075,.375),(i*.13,.118,.365),(i*.255,.060,.27)],[.030,.042,.030],.05)
    E((0,-.245,.235),(.155,.095,.135),.05);W([(0,.06,.36),(0,-.02,.405)],[.034,.026],.035)
    for i in(-1,1):E((i*.145,-.004,.35),(.104,.098,.185),.028,turn=rot(i*-.20,0,i*.16),cut=True);E((i*.027,-.148,.385),(.029,.064,.10),.012,turn=rot(i*-.22),cut=True)
    if jaw:
        for i in(-1,1):W([(i*.285,-.12,-.03),(i*.265,-.30,.02),(i*.185,-.405,.16),(0,-.440,.285)],[.036,.046,.052,.058])
    for i in range(8):
        a=(i-3.5)*.285;c,n=np.cos(a),np.sin(a);B((n*.142,-.322,.215+c*.125),(.0165,.036,.014),.010,.008,rot(0,0,-a))
        if jaw and i!=2:B((n*.150,-.388+(.012 if i==5 else 0),.190+c*.125),(.0155,.030,.013),.009,.008,rot(0,0,-a))
    return s
def knobs(s,c,d,r=.165,w=.115,k=.07):
    """the double head of a long bone at c; d = which way the bone goes on from there"""
    d=V(*d)/np.linalg.norm(d);n=V(-d[1],d[0],0)
    for o in(-1,1):s.egg(V(*c)+n*o*w,(r,r*.93,r*1.02),k)
def fingers(s,p,d,l,r,n=4,fan=.13,curl=.10,wide=.088,z=.0):
    """bones of a hand or a foot: they start at p, go along d and spread"""
    d=V(*d)/np.linalg.norm(d);u=V(-d[1],d[0],0);p=V(*p)
    for i in range(n):
        o=i-(n-1)/2;L=l*(1-.05*abs(o-.3));e=d+u*o*fan;e/=np.linalg.norm(e);a=p+u*o*wide;b=a+e*L*.44;c=b+e*L*.27+V(0,0,-curl*.25);f=c+e*L*.20+V(0,0,-curl*.6);g=f+e*L*.13+V(0,0,-curl*.6)
        for q,t,x,y in((a,b,1.02,1.12),(b,c,1.08,.96),(c,f,.98,.88),(f,g,.88,.55)):m=(q+t)/2;s.rod([q,m,t],[r*x,r*.70*(x+y)/2,r*y],.010,.018)
def skull():
    s=Clay(1,1,.0135);slab(s,[(0,0)],3,chips=5);skull_(s,(0,.02,.01),1.0);return s.rough(.0022,.2,5)
def bone():
    s=Clay(2,1);slab(s,[(0,0),(1,0)],4);s.on('bone').rod([(-.20,.01,.08),(.2,-.02,.10),(.55,-.03,.10),(.9,-.01,.09),(1.18,.02,.08)],[.150,.118,.110,.120,.158],0);knobs(s,(-.255,0,.09),(1,0,0),.195,.150,.09);knobs(s,(1.265,0,.09),(1,0,0),.190,.158,.10);s.egg((1.455,0,.16),(.07,.045,.20),.05,cut=True);s.egg((-.455,0,.12),(.05,.06,.20),.05,cut=True);s.rod([(.28,.015,.20),(.60,-.03,.205),(.95,.0,.20)],[.006,.012,.006],.03)
    # what else lay there: a tooth, a knuckle, a splinter
    s.egg((.42,.33,-.12),(.07,.05,.06),.02);s.rod([(.62,-.34,-.13),(.86,-.37,-.12)],[.045,.035],.02);s.egg((.18,-.36,-.13),(.05,.06,.05),.02);s.rod([(.66,.36,-.13),(.84,.33,-.12)],[.028,.036],.02);return s.rough(.0032,.25,7)
def arm():
    s=Clay(2,2);slab(s,[(0,0),(1,0),(0,1)],5);s.on('bone').rod([(.01,1.20,.08),(.02,.85,.10),(.0,.45,.10),(-.02,.16,.09)],[.135,.108,.102,.140],0);s.egg((.05,1.285,.10),(.185,.170,.18),.06);s.egg((-.16,1.20,.08),(.10,.15,.13),.05);knobs(s,(-.02,.07,.09),(0,1,0),.155,.140,.07);s.egg((-.02,.16,.20),(.07,.06,.07),.05,cut=True)
    s.rod([(-.05,-.135,.12),(.28,-.185,.12),(.58,-.165,.11),(.80,-.115,.09)],[.098,.064,.056,.072],.03);s.egg((-.14,-.10,.06),(.13,.13,.13),.05);s.rod([(.10,.085,.10),(.35,.095,.11),(.60,.075,.11),(.80,.040,.09)],[.080,.056,.054,.076],.03)
    for x,y,r in((.875,-.13,.062),(.885,-.03,.066),(.875,.07,.058),(.955,-.10,.052),(.965,.0,.058),(.955,.09,.05)):s.egg((x,y,.09),(r,r,r),.018)
    fingers(s,(1.01,-.005,.09),(1,.0,0),.455,.040,4,.155,.10,.082);s.rod([(.90,-.18,.11),(1.02,-.30,.14),(1.12,-.375,.13),(1.20,-.415,.08)],[.044,.033,.036,.022],.015);return s.rough(.0028,.22,9)
def vertebra(s,c,a,k=1.,r=.125,z=True):
    """one bone of a back: a drum with a hollow waist, a thorn and two wings; a = angle of the back there"""
    T=rot(a);c=V(*c);d=T@V(0,1,0);e=T@V(1,0,0);s.rod([c-d*.060*k,c-d*.020*k,c+d*.020*k,c+d*.060*k],[r*k*1.04,r*k*.86,r*k*.86,r*k*1.04],.006,.012)
    for o in(-1,1):s.rod([c+e*o*.10*k,c+e*o*.215*k+d*.018*k+V(0,0,-.015),c+e*o*.262*k+d*.030*k+V(0,0,-.02)],[.050*k,.034*k,.046*k],.02)
def spine(pts=None):
    s=Clay(2,3,.0175);slab(s,[(0,0),(0,1),(1,1),(1,2)],6);s.on('bone');t=np.linspace(0,1,200);p=np.stack([.5+.5*np.tanh((t-.5)*6.6)/np.tanh(3.3),-.20+2.58*t],-1);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=13
    for i in range(n):q=(i+.5)/n*L[-1];a=[np.interp(q+e,L,p[:,j]) for e in(-.06,.06) for j in(0,1)];vertebra(s,(np.interp(q,L,p[:,0]),np.interp(q,L,p[:,1]),.045),-np.arctan2(a[2]-a[0],a[3]-a[1]),1.50-.36*i/n)
    # gristle between them, and the sacrum with its holes at the lower end
    s.on('gristle').rod(np.c_[p[::8],np.full(len(p[::8]),.02)],np.linspace(.145,.115,len(p[::8])),.01);s.on('bone').egg((0,-.27,.02),(.27,.17,.13),.03);s.egg((0,-.37,.02),(.13,.10,.10),.05)
    for o in(-1,1):
        for y in(-.20,-.30):s.egg((o*.105,y,.15),(.026,.022,.08),.012,cut=True)
    return s.rough(.0024,.2,11)
def ribs():
    s=Clay(2,2);slab(s,[(0,0),(1,0),(0,1),(1,1)],7);s.on('bone')
    for i in range(10):vertebra(s,(.5,-.36+i*.192,-.10),0,1.02)
    ys=[1.235,1.085,.935,.785,.640,.520,.440,.395];yj=[1.20,1.015,.825,.635,.445,.265,.095,-.06];xj=[.215,.265,.305,.345,.385,.435,.50,.585];w=[.50,.665,.765,.835,.872,.880,.862,.815];yd=[1.275,1.165,1.005,.835,.655,.470,.290,.110]
    for o in(-1,1):
        for i in range(8):
            X=lambda v:.5+o*v;side=(X(w[i]),yd[i],.02);f=(X(w[i]*.80),yd[i]*.58+yj[i]*.42-.01,.235);j=(X(xj[i]),yj[i],.325-.008*i);s.on('bone').rod([(X(w[i]*.90),yd[i]+.06,-.17),side,((side[0]+f[0])/2+o*.035,(side[1]+f[1])/2+.006,.15),f,((f[0]+j[0])/2,(f[1]+j[1])/2-.006,.295),j],[.056,.056,.055,.054,.052,.058],.012,.03)
            # the back of the ribs, half sunk in the mortar, slants the other way
            s.rod([(X(.16),yd[i]+.03,-.12),(X(w[i]*.55),yd[i]+.055,-.135),(X(w[i]*.9),yd[i]-.02,-.16)],[.045,.048,.040],.012,.03);s.on('gristle').rod([j,(X(xj[i]*.55+.03),(yj[i]+ys[i])/2+(-.012 if i<5 else -.02),.345),(X(.055),ys[i],.35)],[.042,.036,.040],.012,.02)
        s.on('bone').rod([(.5+o*.055,1.325,.30),(.5+o*.30,1.405,.25),(.5+o*.60,1.385,.12),(.5+o*.83,1.365,.0)],[.056,.043,.046,.060],.02)
    s.on('bone').rod([(.5,1.315,.30),(.5,1.20,.335)],[.115,.100],.03);s.rod([(.5,1.16,.34),(.5,.80,.355),(.5,.46,.35)],[.074,.082,.066],.03,flat=.8);s.rod([(.5,.45,.35),(.5,.31,.32)],[.040,.022],.03);return s.rough(.0022,.2,13)
def leg():
    s=Clay(2,3,.0175);slab(s,[(0,0),(0,1),(0,2),(1,0)],8);s.on('bone').rod([(-.10,2.20,.08),(-.11,2.02,.09),(-.06,1.7,.11),(-.02,1.40,.11),(-.01,1.20,.09)],[.125,.135,.108,.112,.150],0);s.rod([(-.08,2.22,.09),(.10,2.31,.10)],[.10,.095],.05);s.egg((.205,2.325,.10),.150,.03);s.egg((-.19,2.27,.07),(.13,.17,.13),.05);knobs(s,(-.01,1.115,.09),(0,1,0),.175,.145,.08)
    s.egg((.0,1.045,.255),(.115,.130,.065),.012);s.egg((-.01,.895,.09),(.275,.110,.185),.045);s.rod([(.02,.86,.10),(.045,.55,.12),(.04,.25,.10),(.03,.055,.08)],[.145,.092,.084,.118],.05);s.rod([(-.215,.84,.05),(-.195,.5,.06),(-.165,.08,.06)],[.064,.046,.066],.025)
    # the foot, seen from above: heel, the small bones of the arch, the long ones and the toes
    s.egg((-.215,-.245,.05),(.185,.155,.14),.03);s.egg((.02,-.115,.10),(.185,.135,.16),.04)
    for x,y,r in((.235,-.055,.088),(.245,-.215,.082),(.375,-.02,.066),(.39,-.13,.066),(.385,-.245,.070)):s.egg((x,y,.08),(r,r,r*.95),.02)
    fingers(s,(.475,-.135,.07),(1,-.06,0),.90,.052,5,.085,.10,.088);return s.rough(.0030,.24,17)
# ---------- wood ----------
def lid_(s,w,hd,sh,ft,x0,z):
    """the outline of a coffin: hd, sh, ft = half its height at the head, the shoulders and the feet; x0 = where the shoulders are"""
    return lambda X,Y,i=0.:(lambda h:(np.abs(Y)<=h-i)&(X>=-.475+i)&(X<=w-.525-i))(np.where(X<x0,hd+(sh-hd)*(X+.475)/(x0+.475),sh+(ft-sh)*(X-x0)/(w-.525-x0)))
def coffin_(s,o,w,x0,wood='wood',metal='iron'):
    s.on(wood).plate(lambda X,Y:o(X,Y,.025),-.47,.20,.03);s.plate(o,.205,.325,.045);s.plate(lambda X,Y:o(X,Y,.095),.28,.375,.03,.01)
def coffin(chain=False):
    w=3;x0=.44;s=Clay(w,1,.0145);o=lid_(s,w,.375,.476,.315,x0,0);coffin_(s,o,w,x0)
    for x in(-.24,1.66):s.on('iron').plate(lambda X,Y,x=x:o(X,Y,-.008)&(np.abs(X-x)<.052),-.46,.392,.018)
    for x in(-.24,1.66):
        for y in(-.26,0,.26):s.egg((x,y*(1. if x<0 else .9),.392),(.026,.026,.020),0)
    s.on('brass').box((.73,0,.375),(.66,.052,.030),.014);s.box((.44,0,.375),(.052,.27,.030),.014)
    s.on('brass').box((2.06,0,.382),(.20,.115,.014),.010)
    for x in(1.90,2.22):s.egg((x,0,.398),(.015,.015,.012),0)
    for x,y in((.02,.405),(.02,-.405),(.95,.415),(.95,-.415),(1.30,.385),(1.30,-.385),(2.02,.325),(2.02,-.325),(2.36,.25),(2.36,-.25)):s.on('iron').egg((x,y*.97,.326),(.027,.027,.022),0)
    if chain:
        s.on('iron')
        for a,b in(((.02,-.445),(1.88,.445)),((.02,.445),(1.88,-.445))):
            a,b=V(*a),V(*b);L=np.linalg.norm(b-a);d=(b-a)/L;u=V(-d[1],d[0]);n=int(L/.088)
            for i in range(n+1):
                c=a+d*L*i/n;t=np.linspace(0,2*np.pi,15);z=.425
                if i%2:s.rod(np.stack([c[0]+d[0]*np.cos(t)*.070+u[0]*np.sin(t)*.040,c[1]+d[1]*np.cos(t)*.070+u[1]*np.sin(t)*.040,np.full(15,z)],-1),.0165,.0,.004)
                else:s.rod([(c[0]-d[0]*.062,c[1]-d[1]*.062,z),(c[0]+d[0]*.062,c[1]+d[1]*.062,z)],.020,.0);s.rod([(c[0]-d[0]*.050,c[1]-d[1]*.050,z+.03),(c[0]+d[0]*.050,c[1]+d[1]*.050,z+.03)],.016,.0)
        s.on('brass').box((.95,-.045,.462),(.120,.105,.032),.022);s.on('iron').rod([(.875,.045,.465),(.880,.135,.465),(.95,.175,.465),(1.02,.135,.465),(1.025,.045,.465)],.021,.0,.01);s.egg((.95,-.045,.494),(.030,.030,.010),0);s.on('brass').egg((.95,-.040,.505),(.011,.011,.03),0,cut=True);s.box((.95,-.070,.50),(.006,.030,.03),.003,cut=True)
    return s.rough(.0016,.3,19)
def opened():
    """a coffin without its lid, and without whoever lay in it"""
    w=3;x0=.44;s=Clay(w,1,.0145);o=lid_(s,w,.375,.476,.315,x0,0);s.on('wood').plate(lambda X,Y:o(X,Y,.025),-.47,.20,.022).plate(lambda X,Y:o(X,Y,.095),-.38,.40,.02,0,True)
    for x in(-.24,1.66):s.on('iron').plate(lambda X,Y,x=x:o(X,Y,-.005)&~o(X,Y,.075)&(np.abs(X-x)<.052),-.46,.218,.014)
    s.on('velvet').plate(lambda X,Y:o(X,Y,.088),-.42,-.33,.03);s.egg((-.14,0,-.25),(.17,.27,.11),.02)
    q=np.random.default_rng(4)
    for i in range(9):x=.25+i*.25;h=.29-.03*i/3;s.rod([(x+q.uniform(-.05,.05),-h,-.33),(x+q.uniform(-.1,.1),0,-.335),(x+q.uniform(-.05,.05),h,-.33)],[.020,.030,.020],.05,.03)
    return s.rough(.0016,.3,19)
def count():
    w=4;x0=.55;s=Clay(w,1,.0155);o=lid_(s,w,.385,.474,.325,x0,0);s.on('lacquer').plate(lambda X,Y:o(X,Y,.025),-.47,.20,.03);s.plate(o,.205,.335,.05)
    # a field of quilted velvet in a golden frame
    s.on('velvet').plate(lambda X,Y:o(X,Y,.145),.30,.365,.04)
    c=lambda i:np.array([(-.475+i,-(.385-i*.92)),(x0,-(.474-i)),(w-.525-i,-(.325-i*.95)),(w-.525-i,.325-i*.95),(x0,.474-i),(-.475+i,.385-i*.92),(-.475+i,-(.385-i*.92))]);s.on('gold').rod(np.c_[c(.128),np.full(7,.348)],.032,.0);s.rod(np.c_[c(.040),np.full(7,.325)],.020,.0)
    for x,y in c(.128)[:6]:s.egg((x,y,.365),(.052,.052,.042),0)
    # his arms: a shield with a V between the wings of a bat
    cx=1.52;X=lambda u,v,o:(cx+o*u,v)
    for o in(-1,1):
        tip=[(.10,.10),(.30,.235),(.52,.275),(.80,.20),(.95,.10)];s.on('gold').rod([(*X(u,v,o),.386) for u,v in tip],[.034,.030,.026,.022,.012],.0,.01)
        for u,v in((.93,-.02),(.70,-.145),(.46,-.20),(.24,-.185)):s.rod([(*X(.34,.22,o),.386),(*X((.34+u)/2+.03,(.22+v)/2+.025,o),.388),(*X(u,v,o),.376)],[.020,.016,.009],.0,.01)
        s.on('lacquer').plate(lambda A,B,o=o:(lambda u:(u>.06)&(u<.95)&(B<np.interp(u,[.06,.30,.52,.80,.95],[.085,.235,.275,.20,.10]))&(B>np.interp(u,[.06,.24,.46,.70,.93],[-.17,-.185,-.20,-.145,-.02])+.085*np.sin(np.clip(np.interp(u,[.06,.24,.46,.70,.93],[0,1,2,3,4])%1,0,1)*np.pi)))(o*(A-cx)),.33,.382,.010)
    s.plate(lambda A,B:(np.abs(A-cx)<.135*np.sqrt(np.clip((B+.285)/.30,0,1)))&(B<.215)&(B>-.285),.335,.405,.022);s.on('lacquer').plate(lambda A,B:(np.abs(A-cx)<.108*np.sqrt(np.clip((B+.245)/.27,0,1)))&(B<.187)&(B>-.245),.39,.413,.008);s.on('gold').rod([(cx-.062,.125,.415),(cx,-.13,.415)],[.026,.020],.0);s.rod([(cx+.062,.125,.415),(cx,-.13,.415)],[.016,.018],.0)
    for o in(-1,1):s.rod([(cx+o*.062-.030,.128,.413),(cx+o*.062+.030,.128,.413)],.012,0)
    for x,y in((.10,.155),(.10,-.155),(-.12,0),(.32,0),(2.72,.155),(2.72,-.155),(2.94,0),(3.16,.125),(3.16,-.125),(2.50,0)):s.on('gold').egg((x,y,.358),(.024,.024,.020),0);s.on('velvet').egg((x,y,.372),(.075,.075,.030),.03,cut=True);s.on('gold').egg((x,y,.350),(.024,.024,.018),0)
    for a in(-.475,3.475):
        h=.385 if a<0 else .325
        for o in(-1,1):s.on('gold').box((a+(.075 if a<0 else -.075),o*(h-.045),-.05),(.085,.060,.385),.02)
    return s.rough(.0012,.3,23)
def plank(s,c,h,r,t=0,tx=0,ty=0):
    k='wood#%d'%len(s.grain);s.grain[k]=t;s.on(k).box(c,h,r,turn=rot(t,tx,ty))
def planks(seed):
    """what is left of wood in one square"""
    s=Clay(1,1,.0145);q=np.random.default_rng(seed);s.grain={};A=[(.0,-.33),(.06,-.08),(-.05,.17),(.02,.37)] if seed%3==0 else [(-.30,.0),(-.04,.03),(.20,-.02),(.38,.0)] if seed%3==1 else [(0,0)]*4
    if seed%3<2:
        base=0 if seed%3==0 else np.pi/2
        for i,(x,y) in enumerate(A):t=base+q.uniform(-.13,.13);l=q.uniform(.37,.45);plank(s,(x,y,-.24+.05*(i%2)),(l,.108,.15),.018,t)
        for t,x,y,z in((base+1.15+q.uniform(-.2,.2),.05,-.02,.02),(base-.75+q.uniform(-.2,.2),-.06,.05,.19)):plank(s,(x,y,z),(.46,.092,.07),.016,t,q.uniform(-.12,.12),q.uniform(-.10,.10))
    else:
        plank(s,(0,-.30,-.18),(.46,.15,.28),.02);plank(s,(-.02,.03,-.25),(.45,.16,.2),.02,.06);plank(s,(.03,.345,-.25),(.42,.115,.2),.02,-.07)
        for i in range(3):plank(s,(-.27+.27*i,.02+.05*(i%2),.10+.05*(i%2)),(.46-.06*(i%2),.088,.06),.016,np.pi/2+.12*(1-i)+q.uniform(-.1,.1))
    # splintered ends
    for _ in range(26):
        a=q.integers(4);t=q.uniform(-.46,.46);x,y=[(.49,t),(-.49,t),(t,.49),(t,-.49)][a];l=q.uniform(.07,.20);d=V(-np.sign(x)*(a<2),-np.sign(y)*(a>1),0)+V(*q.normal(size=2)*.22,0);s.rod([V(x,y,q.uniform(-.3,.25)),V(x,y,q.uniform(-.3,.25))+d*l],[q.uniform(.02,.05),.006],.0,cut='all')
    if seed%3==0:s.on('iron').box((-.16,.06,.265),(.055,.34,.016),.008,turn=rot(.35));[s.egg((-.16+.10*i*-1,.06+.26*i,.285),(.024,.024,.018),0) for i in(-1,0,1)]
    elif seed%3==1:s.on('brass').box((.06,.10,.262),(.19,.11,.014),.01,turn=rot(-.5));s.on('iron').egg((-.30,-.28,.05),(.027,.027,.024),0)
    else:s.on('iron').rod([(-.20,.30,.20),(-.13,.16,.24),(.02,.11,.25),(.16,.18,.24),(.22,.32,.20)],.024,0);s.egg((-.20,.31,.18),(.04,.04,.03),0);s.egg((.22,.33,.18),(.04,.04,.03),0)
    return s.rough(.0026,.14,seed+5)
# ---------- stone ----------
def worn(s,n,seed,boxes,r=(.03,.075),mat='stone'):
    """corners that got knocked off: boxes = (x0, y0, x1, y1, z) whose edges may suffer"""
    q=np.random.default_rng(seed);s.on(mat)
    for _ in range(n):x0,y0,x1,y1,z=boxes[q.integers(len(boxes))];a=q.integers(4);t=q.random();x,y=[(x0,y0+(y1-y0)*t),(x1,y0+(y1-y0)*t),(x0+(x1-x0)*t,y0),(x0+(x1-x0)*t,y1)][a];k=q.uniform(*r);s.egg((x,y,z+q.uniform(-.01,.03)),(k*q.uniform(.7,1.7),k*q.uniform(.7,1.7),k*q.uniform(.7,1.2)),.012,cut=True)
def stone():
    s=Clay(3,2,.0165);s.on('stone').box((1,-.24,-.01),(1.478,.237,.462),.028);s.box((1,.18,-.02),(1.36,.19,.40),.03,.02);s.box((1,.405,-.03),(1.24,.075,.34),.03,.02);arch=lambda i:(lambda X,Y:(np.abs(X-1)<.452-i)&(Y>.25+i*3.6)&((Y<1.03)|(np.hypot((X-1)/(.452-i),(Y-1.03)/(.447-i))<1)))
    s.plate(arch(0),-.30,.215,.035,.02);s.plate(arch(.085),.165,.34,.02,.0,True);s.plate(arch(.085),.10,.172,.02)
    # death's head: a skull between two wings
    for o in(-1,1):
        for i in range(4):a=.95-.42*i;l=.29-.03*i;s.rod([(1+o*.10,1.0-.05*i,.17),(1+o*(.10+np.cos(a)*l*.6),1.0-.05*i+np.sin(a)*l*.6+.015,.195),(1+o*(.10+np.cos(a)*l),1.0-.05*i+np.sin(a)*l,.165)],[.040,.046,.026],.008,.01)
    skull_(s,(1,.985,.075),.68,True,'stone');[s.egg((1+o*.099,.982,.30),(.062,.060,.16),.012,cut=True) for o in(-1,1)];s.egg((1,.885,.33),(.030,.036,.07),.008,cut=True);worn(s,26,31,[(-.478,-.477,2.478,0,.45),(-.36,0,2.36,.37,.37),(.548,.45,1.452,1.2,.2)]);return s.rough(.0046,.16,29)
def trough():
    c=[(0,0),(1,0),(2,0),(0,1),(2,1)];s=Clay(3,2,.0165);s.on('stone').plate(cells(c,.022,.035),-.46,.345,.035);s.plate(cells(c,.105,.02),.285,.45,.012,.0,True);s.plate(cells(c,.095,.02),.20,.292,.02)
    # the tracery: a four-leaved window in the middle, pointed ones at the sides
    def ring(x,y,r,t=.030,n=4,a0=0.):
        for i in range(n):a=a0+i*2*np.pi/n;q=np.linspace(-2.05,2.05,13)+a;s.rod(np.c_[x+np.cos(a)*r*.52+np.cos(q)*r*.47,y+np.sin(a)*r*.52+np.sin(q)*r*.47,np.full(13,.315)],t,.01,.01)
        q=np.linspace(0,2*np.pi,25);s.rod(np.c_[x+np.cos(q)*r*1.06,y+np.sin(q)*r*1.06,np.full(25,.318)],t*.95,.01,.01)
    ring(1,-.005,.315);ring(0,-.07,.27);ring(2,-.07,.27)
    for x in(0,2):
        for o in(-1,1):
            u=x+o*.158;q=np.linspace(0,1.02,9);R_=.27;l=np.c_[u-.135+R_*(1-np.cos(q)),.93+R_*np.sin(q)];r=np.c_[2*u-l[:,0],l[:,1]];s.rod(np.r_[[(u-.135,.42,.318)],np.c_[l,np.full(9,.318)]],.026,.01,.01);s.rod(np.r_[[(u+.135,.42,.318)],np.c_[r,np.full(9,.318)]],.026,.01,.01)
        s.rod([(x-.31,.415,.318),(x+.31,.415,.318)],.026,.01);s.egg((x,1.235,.30),(.055,.055,.04),.01)
    for x in(0,2):s.on('stone').box((x,1.415,-.03),(.476,.058,.425),.022,.01)
    worn(s,30,37,[(-.478,-.478,2.478,.478,.40),(-.478,.4,.478,1.472,.40),(1.522,.4,2.478,1.472,.40)]);return s.rough(.0042,.16,41)
def cross():
    s=Clay(3,3,.018);f=lambda X,Y:(lambda u,v:(np.maximum(u,v)<1.478)&(np.minimum(u,v)<.325+.150*sm(.45,1.40,np.maximum(u,v))))(np.abs(X-1),np.abs(Y-1));g=lambda i:(lambda X,Y:(lambda u,v:(np.maximum(u,v)<1.478-i)&(np.minimum(u,v)<.325-i+.150*sm(.45,1.40,np.maximum(u,v))))(np.abs(X-1),np.abs(Y-1)));ring=lambda X,Y:(lambda r:(r<.700)&(r>.545))(np.hypot(X-1,Y-1))
    s.on('marble').plate(ring,-.33,.175,.03);s.plate(f,-.44,.275,.035,.0);s.plate(g(.075),.215,.42,.012,.0,True);s.plate(g(.068),.13,.222,.02)
    # bands that go over and under each other, on every arm
    for k in range(4):
        T=rot(k*np.pi/2);P=lambda u,v,z:V(1,1,0)+T@V(v,u,z)
        for o in(-1,1):
            u=np.linspace(.46,1.35,46);a=(.125+.055*sm(.6,1.35,u));t=(u-.46)/.89*np.pi*3;v=o*a*np.sin(t);z=.232+.030*o*np.cos(t)*np.where(np.floor((t+np.pi/2)/np.pi)%2==0,1,-1)*1.0;s.rod([P(*q) for q in zip(u,v,z)],.050,.004,.006)
        s.rod([P(1.352,x,.232) for x in(-.20,0,.20)],.030,.006)
    for r,t,z in((.305,.036,.285),(.19,.028,.295)):q=np.linspace(0,2*np.pi,33);s.rod(np.c_[1+np.cos(q)*r,1+np.sin(q)*r,np.full(33,z)],t,.006,.01)
    s.egg((1,1,.23),(.275,.275,.07),.01);s.egg((1,1,.26),(.125,.125,.13),.01)
    worn(s,26,43,[(-.478,.55,2.478,1.45,.30),(.55,-.478,1.45,2.478,.30)],(.025,.065),'marble');return s.rough(.0038,.16,47)
def blocks(seed):
    """what is left of stone in one square"""
    s=Clay(1,1,.0145);q=np.random.default_rng(seed);s.on('stone');L=[[(-.17,-.20,.31,.28,-.05),(.28,.13,.21,.34,-.02),(-.20,.30,.28,.18,.02),(.30,-.34,.18,.14,.06)],[(.06,.13,.42,.33,-.03),(-.27,-.33,.20,.15,.05),(.18,-.34,.26,.14,.0)],[(-.25,-.02,.23,.46,-.02),(.20,-.22,.24,.25,.02),(.24,.25,.23,.22,-.06)]][seed%3]
    for x,y,w,h,z in L:
        t=rot(q.uniform(-.16,.16),q.uniform(-.10,.10),q.uniform(-.10,.10));a=Clay(1,1,.0145);a.on('stone').box((x,y,z-.06),(w,h,.34),.022,turn=t)
        for _ in range(11):
            d=q.normal(size=3);d[2]=abs(d[2])*.8;d/=np.linalg.norm(d);R_=rot(np.arctan2(d[1],d[0]))@np.array([[d[2],0,np.hypot(d[0],d[1])],[0,1,0],[-np.hypot(d[0],d[1]),0,d[2]]]);far=abs(R_[:,2]@V(w,h,.34)*1.)+0;far=np.abs(R_[:,2]*V(w,h,.34)).sum();p=V(x,y,z-.06)+R_[:,2]*(far*q.uniform(.74,.97)+.5);a.box(p,(1,1,.5),.01,turn=R_,cut=True)
        s.f['stone']=np.minimum(s.f['stone'],a.f['stone'])
    for _ in range(9):x,y=q.uniform(-.43,.43,2);r=q.uniform(.03,.07);s.egg((x,y,q.uniform(-.1,.25)),(r,r*.8,r),.01,turn=rot(q.uniform(0,3)))
    s.box((0,0,-.40),(.45,.45,.07),.03);return s.rough(.0052,.12,seed+9)
def shard(seed):
    """what is left of bones in one square, still in a lump of mortar"""
    s=Clay(1,1,.0135);q=np.random.default_rng(60+seed);R_=q.uniform(.90,1.,9);ang=np.linspace(0,2*np.pi,10);mask=lambda X,Y:(lambda r,a:r<np.interp(a%(2*np.pi),ang,np.r_[R_,R_[0]])*.475/np.maximum(np.abs(np.cos(a)),np.abs(np.sin(a)))**.72)(np.hypot(X,Y),np.arctan2(Y,X));s.on('slab').plate(mask,-.47,-.12,.05);s.on('bone')
    if seed==0:
        s.rod([(-.20,-.22,.05),(.02,-.03,.08),(.22,.15,.05)],[.155,.128,.135],0);knobs(s,(-.25,-.26,.06),(1,1,0),.155,.125,.06)
        for a in(-.35,-.1,.18,.42):s.egg((.33+a*.25,.28-a*.25,.06),(.055,.17,.20),.01,turn=rot(.78+a*1.3),cut=True)
        s.rod([(.04,-.36,.0),(.26,-.31,.02),(.42,-.20,.0)],[.055,.048,.064],0);s.rod([(-.39,.10,.0),(-.25,.29,.02),(-.06,.40,.0)],[.064,.046,.055],0);s.egg((.34,-.03,-.06),(.09,.06,.07),0);s.egg((-.06,.20,-.07),(.07,.07,.06),0)
    elif seed==1:
        s.egg((-.04,-.08,.02),(.37,.31,.30),0);s.egg((.05,.17,.25),(.22,.18,.24),.02,cut=True);s.egg((-.19,-.10,.29),(.105,.095,.16),.02,cut=True);s.egg((-.02,-.25,.28),(.032,.06,.10),.01,cut=True)
        for a,b in(((.05,.0,.31),(.16,-.18,.28)),((.16,-.18,.28),(.12,-.30,.24)),((.16,-.18,.28),(.30,-.22,.20))):s.rod([a,b],.007,0,cut=True)
        s.rod([(-.40,.22,.0),(-.12,.37,.04),(.28,.37,.0)],[.062,.050,.070],0);s.rod([(.36,-.38,.04),(.43,-.08,.02)],[.056,.050],0);s.rod([(-.42,-.36,.03),(-.14,-.42,.05),(.10,-.41,.03)],[.046,.052,.040],0)
        for x,y in((.36,.14),(.42,.20),(.33,.24)):s.box((x,y,-.06),(.022,.034,.04),.012)
    else:
        vertebra(s,(.22,.26,.05),.5,1.35);vertebra(s,(-.25,-.25,.06),-.45,1.35)
        for a,b,r in(((-.40,.36,.0),(.02,.10,.03),.052),((-.44,.12,-.02),(-.10,.40,.04),.046),((.40,-.40,.0),(.10,-.12,.05),.058),((.44,-.10,-.02),(.14,-.42,.03),.044)):a,b=V(*a),V(*b);s.rod([a,(a+b)/2+V(0,0,.02),b],[r*1.25,r*.9,r*1.25],0)
        s.egg((.02,-.02,.03),(.12,.10,.11),0);s.egg((-.10,-.42,-.04),(.06,.05,.06),0);s.egg((.42,.02,-.05),(.05,.07,.06),0)
    return s.rough(.0034,.16,20+seed)
def head():
    """one that lies loose, on a ledge or in the dust"""
    s=Clay(1,1,.0135);skull_(s,(0,.02,-.02),1.);return s.rough(.0022,.2,5)
ALL=dict(head=head,skull=skull,bone=bone,arm=arm,ribs=ribs,leg=leg,spine=spine,coffin=coffin,count=count,stone=stone,trough=trough,cross=cross,wild=lambda:coffin(True),open=opened,**{'bone%d'%i:(lambda i=i:shard(i)) for i in range(3)},**{'wood%d'%i:(lambda i=i:planks(i)) for i in range(3)},**{'stone%d'%i:(lambda i=i:blocks(i)) for i in range(3)})
