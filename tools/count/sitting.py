"""The pose at the table, in the numbers of the game: one square is one unit, the table top is at -.62."""
import numpy as np,shape,pose
S=1.6;AT=np.array([0,2.0,-8.45]);BED=-.62
def seat(V,wrist=(4.1,.1,-8.35),yaw=20,press=.1,lean=40,curl=((-20,14,10),(-20,16,10),(-18,16,10),(-12,14,8)),spreads=(-3,-1,2,6),thumb=(0,0,0),low=.02,**k):
    """wrist in game units. The first joint of every finger is worked out so that its tip lies on the table"""
    w=(np.array(wrist)-AT)/S;c=[list(x) for x in curl];th=list(thumb)
    G=lambda p:(np.asarray(p)-base)*S+AT
    for i in range(9):
        r,base=pose.seated(V,wrist=tuple(w),yaw=yaw,press=press,lean=lean,bend=c,spreads=spreads,thumb=th,**k);P=G(r.skin(V))
        for q in range(1,6):
            t=np.where(r.M[:13380,r.id[f'finger{q}-3.L']]>.5)[0];d=P[t][:,1].min()-(BED+low);j=G(r.P[f'finger{q}-1.L']);L=np.hypot(*(P[t].mean(0)-j)[[0,2]]);a=np.degrees(np.arctan2(d,L))*.9
            if q>1:c[q-2][0]+=a
            else:th[0]+=a
    hand=sum(r.M[:,r.id[n]] for n in r.names if n.endswith('.L') and ('finger' in n or 'metacarpal' in n or 'wrist' in n));r.curl=c;return r,G,P,hand
