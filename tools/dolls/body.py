"""Children and babies from the free MakeHuman base, with the faces of old dolls: round cheeks, big glass eyes, a very small mouth."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../cast',HERE+'/../family',HERE+'/../count']
import numpy as np,mh
both=lambda d:{k.replace('*',s):w for k,w in d.items() for s in(('l','r') if '*' in k else ('',))}
def small(baby,extra={},sex='female'):
    """baby 0 = a child of ten, 1 = a baby"""
    V,T,F=mh.load()
    for age,w in(('child',1-baby),('baby',baby)):
        if w>0:mh.apply(V,f'macrodetails/caucasian-{sex}-{age}',w);mh.apply(V,f'macrodetails/universal-{sex}-{age}-averagemuscle-averageweight',w)
    for k,w in both(extra).items():mh.apply(V,k,w)
    return V,T,F
EYES=lambda a,b:{'eyes/*-eye-scale-incr':a,'eyes/*-eye-height2-incr':b,'eyes/*-eye-height1-incr':b*.6,'eyes/*-eye-height3-incr':b*.6}
WHO=dict(
 clara=lambda:small(.4,{**EYES(1.3,1.),'mouth/mouth-scale-horiz-decr':1.,'mouth/mouth-cupidsbow-incr':1.,'mouth/mouth-upperlip-volume-incr':.5,'mouth/mouth-lowerlip-volume-incr':.5,'cheek/*-cheek-volume-incr':.6,'nose/nose-scale-horiz-decr':.5,'nose/nose-scale-depth-decr':.3,'nose/nose-point-up':.5,'head/head-round':.5,'forehead/forehead-scale-vert-incr':.2}),
 baby=lambda:small(1.,{**EYES(1.,.8),'mouth/mouth-scale-horiz-decr':.9,'mouth/mouth-cupidsbow-incr':.7,'head/head-fat-incr':.4}),
 jester=lambda:small(.05,{**EYES(.9,1.),'mouth/mouth-scale-horiz-incr':1.3,'mouth/mouth-angles-up':1.5,'cheek/*-cheek-bones-incr':1.,'chin/chin-triangle':.8,'chin/chin-prominent-incr':.9,'nose/nose-point-up':.8,'nose/nose-scale-depth-incr':.6},'male'))
WHO['twin']=WHO['clara']
