"""The skeleton for the game: 42 bones instead of 163."""
import numpy as np
SIDE=[('clav','clavicle.{s}','chest'),('up','upperarm01.{s}','clav{s}'),('fore','lowerarm01.{s}','up{s}'),('hand','wrist.{s}','fore{s}')]
def table(r):
    """names, parents, pivots (in the seated pose) and which of ours each old bone becomes"""
    B=[('spine',None,'spine05'),('chest','spine','spine02'),('neck','chest','neck01'),('head','neck','head')]
    for s in 'LR':
        for n,o,p in SIDE:B.append((n+s,p.format(s=s),o.format(s=s)))
        for k in range(1,6):
            for j in range(1,4):B.append((f'f{k}{j}{s}',f'hand{s}' if j==1 else f'f{k}{j-1}{s}',f'finger{k}-{j}.{s}'))
    names=[b[0] for b in B];src={b[2]:i for i,b in enumerate(B)};src['spine02']=1
    def find(n):
        while n is not None:
            if n in src:return src[n]
            if n in('neck03',):return names.index('neck')
            n=r.B[n]['parent']
        return 0
    m=np.array([find(n) for n in r.names]);piv=np.array([r.P[b[2]] for b in B]);par=[names.index(b[1]) if b[1] else -1 for b in B];return names,par,piv,m
def merge(M,m,n):
    o=np.zeros((len(M),n),np.float32)
    for i,k in enumerate(m):o[:,k]+=M[:,i]
    return o
