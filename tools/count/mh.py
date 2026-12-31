"""The free MakeHuman body (assets: CC0) as numpy arrays: base mesh, shape targets, joints and bone weights."""
import numpy as np, json, os, re
D=os.environ.get('MAKEHUMAN','makehuman')+'/makehuman/data/' # a clone of github.com/makehumancommunity/makehuman
def load():
    V=[];T=[];F={};g=None
    for l in open(D+'3dobjs/base.obj'):
        if l[:2]=='v ':V.append([float(x) for x in l.split()[1:4]])
        elif l[:3]=='vt ':T.append([float(x) for x in l.split()[1:3]])
        elif l[:2]=='g ':g=l.split()[1]
        elif l[:2]=='f ':
            q=[t.split('/') for t in l.split()[1:]];F.setdefault(g,[]).append(([int(t[0])-1 for t in q],[int(t[1])-1 if len(t)>1 and t[1] else -1 for t in q]))
    return np.array(V),np.array(T),F
def target(p):
    """list of (vertex, dx, dy, dz)"""
    f=D+'targets/'+p+'.target';o=[]
    for l in open(f):
        if l[0]=='#' or not l.strip():continue
        a=l.split();o.append((int(a[0]),float(a[1]),float(a[2]),float(a[3])))
    a=np.array(o) if o else np.zeros((0,4));return a[:,0].astype(int),a[:,1:]
def apply(V,p,w=1.):
    i,d=target(p);V[i]+=d*w;return V
def rig():
    r=json.load(open(D+'rigs/default.mhskel'));w=json.load(open(D+'rigs/default_weights.mhw'))['weights'];return r['bones'],r['joints'],w
