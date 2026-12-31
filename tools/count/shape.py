"""Who the Count is: which shapes of the human base, and how much of each."""
import numpy as np, mh
def both(n,w):return{n.replace('*','l'):w,n.replace('*','r'):w}
OLD=.62
SHAPE={
 'macrodetails/caucasian-male-old':OLD,'macrodetails/caucasian-male-young':1-OLD,
 'macrodetails/universal-male-old-averagemuscle-minweight':OLD*.75,'macrodetails/universal-male-old-averagemuscle-averageweight':OLD*.25,
 'macrodetails/universal-male-young-averagemuscle-minweight':(1-OLD)*.75,'macrodetails/universal-male-young-averagemuscle-averageweight':(1-OLD)*.25,
 # a long, narrow skull with hollow cheeks
 'head/head-scale-vert-incr':.35,'head/head-scale-horiz-decr':.25,'head/head-fat-decr':.55,'head/head-age-incr':.35,'head/head-rectangular':.25,'head/head-oval':.2,
 **both('cheek/*-cheek-bones-incr',.85),**both('cheek/*-cheek-volume-decr',.8),**both('cheek/*-cheek-inner-decr',.3),
 'forehead/forehead-temple-decr':.35,'forehead/forehead-scale-vert-incr':.35,'forehead/forehead-nubian-decr':.2,
 # a hooked nose
 'nose/nose-hump-incr':.55,'nose/nose-greek-incr':.3,'nose/nose-point-down':.55,'nose/nose-scale-vert-incr':.35,'nose/nose-scale-depth-incr':.3,'nose/nose-width1-decr':.35,'nose/nose-width2-decr':.3,'nose/nose-width3-decr':.25,'nose/nose-point-width-decr':.35,'nose/nose-flaring-incr':.25,'nose/nose-septumangle-decr':.3,
 # a hard chin and thin lips
 'chin/chin-prominent-incr':.35,'chin/chin-bones-incr':.4,'chin/chin-height-incr':.2,'chin/chin-width-decr':.15,'chin/chin-cleft-incr':.25,
 'mouth/mouth-trans-down':.225,'nose/nose-trans-up':.10,'mouth/mouth-upperlip-height-decr':.15,'mouth/mouth-lowerlip-height-decr':.3,'mouth/mouth-upperlip-volume-decr':.3,'mouth/mouth-lowerlip-volume-decr':.3,'mouth/mouth-scale-horiz-incr':.25,'mouth/mouth-angles-down':.15,'mouth/mouth-cupidsbow-incr':.35,'mouth/mouth-laugh-lines-in':.45,'mouth/mouth-philtrum-volume-incr':.3,
 # deep eyes under a heavy brow, turned up at the ends
 'eyebrows/eyebrows-angle-up':.55,'eyebrows/eyebrows-trans-forward':.35,'eyebrows/eyebrows-trans-down':.25,
 **both('eyes/*-eye-push1-in',.35),**both('eyes/*-eye-corner2-up',.45),**both('eyes/*-eye-corner1-down',.15),**both('eyes/*-eye-bag-incr',.45),**both('eyes/*-eye-bag-out',.35),**both('eyes/*-eye-eyefold-down',.35),**both('eyes/*-eye-eyefold-angle-up',.3),
 # ears that are not quite right
 **both('ears/*-ear-shape-pointed',.95),**both('ears/*-ear-scale-vert-incr',.35),**both('ears/*-ear-lobe-decr',.4),**both('ears/*-ear-wing-decr',.2),
 # long fingers
 'armslegs/l-hand-fingers-length-incr':.55,'armslegs/r-hand-fingers-length-incr':.55,'armslegs/l-hand-fingers-diameter-decr':.35,'armslegs/r-hand-fingers-diameter-decr':.35,
}
def count(extra={}):
    V,T,F=mh.load()
    for k,w in {**SHAPE,**extra}.items():
        if w:mh.apply(V,k,w)
    return V,T,F
