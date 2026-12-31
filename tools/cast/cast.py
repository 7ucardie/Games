"""Everybody in The Garden Nights. python cast.py [names] -> parts/; then node pack.mjs parts ../../the-garden-nights/cast"""
import sys,heroes,foes
from tailor import *
ALL={**heroes.ALL,**foes.ALL}
if __name__=='__main__':
    names=[a for a in sys.argv[1:] if a in ALL] or list(ALL);o=geo.Out('parts');o.J['names']=NAMES;o.J['parent']=PARENT
    for n in names:
        f,t=ALL[n]();f.done(o,n,t,extra={'names':f.nm,'parent':f.par} if hasattr(f,'nm') else {})
    o.done()
