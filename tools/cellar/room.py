"""python room.py wine texdir outdir : the rooms as you see them. Where you can walk is in the-cellar-below/rooms.js; this builds the masonry, the wood and the things around that, and the light."""
import sys,os,json,numpy as np
from kit import *
from rock import *
class Plan(Room):
    """pieces that come back in every room"""
    def vault(s,x0,x1,z0,z1,y,top,ribs=(),seat=True,mat='brick'):
        """a barrel vault along z: from height y at the walls to top in the middle, on ribs of dressed stone"""
        a=(x1-x0)/2;h=top-y;r=(a*a+h*h)/2/h;cx=(x0+x1)/2;cy=top-r;t=np.arcsin(min(1,a/r));n=max(8,int(round(2*t*r/.24)));m=max(2,int(round(abs(z0-z1)/.26)));w=np.linspace(-t,t,n+1);z=np.linspace(z0,z1,m+1);Z,W=np.meshgrid(z,w,indexing='ij');P=np.stack([cx+r*np.sin(W),cy+r*np.cos(W),Z],-1).reshape(-1,3);N=np.stack([-np.sin(W),-np.cos(W),np.zeros_like(W)],-1).reshape(-1,3);P=P-N*(.010+lump(P,1.3,.020,7))[:,None];s.add(mat,(P,N,np.c_[P[:,2]/2.4,(W.ravel()*r)/2.4],-.30-.35*sm(.1,1.4,lump(P,1.6,1.,8)),outward(P,N,grid(n,m))))
        for g in ribs:
            k=int(round(2*t*r/.62))|1;q=r-.20;tt=t+.03
            for i in range(k):
                l=2*tt*q/k-.007;c=-tt+2*tt*(i+.5)/k;b=block(l,.44+R.uniform(-.012,.012),.30,.016,(2,1,1),.004,.4,R.uniform(-.30,.12));s.add('trim',bend(b,lambda p,c=c:np.stack([cx+(q+.15-p[:,2])*np.sin(c+p[:,0]/q),cy+(q+.15-p[:,2])*np.cos(c+p[:,0]/q),g+p[:,1]],-1)))
            if seat:
                for o in(-1,1):
                    x=cx+o*a;s.add('trim',put(block(.58,.17,.44,.018,(2,1,1),.004,.5,R.uniform(-.2,.1)),x-o*.16,y-.10,g,-o*1.5708),put(bend(block(.46,.30,.30,.02,(2,2,1),.004,.5,R.uniform(-.2,.1)),lambda p:np.c_[p[:,0]*(.72+.28*sm(-.15,.15,p[:,1])),p[:,1],p[:,2]-(.15+p[:,2])*.62*sm(.15,-.15,p[:,1])]),x-o*.12,y-.335,g,-o*1.5708))
        for o in(-1,1):s.row((cx+o*a,y+.0,z0),(cx+o*a,y+.0,z1),[-o,0,0],.20,.17,.10,.62)
    def row(s,a,b,n,h,d,out,l=.6,mat='trim',gap=.006,skip=()):
        """a course of dressed stones from a to b against a wall that faces n; out = how far it stands out"""
        a,b,n=[np.array(v,float) for v in(a,b,n)];L=np.linalg.norm(b-a);u=(b-a)/L;k=max(1,round(L/l));e=np.r_[0,np.cumsum(R.uniform(.78,1.22,k))];e=e/e[-1]*L;ry=np.arctan2(n[0],n[2])
        for i in range(k):
            c=a+u*(e[i]+e[i+1])/2+n*(out-d/2)
            if any(all(q[0][j]<=c[j]<=q[1][j] for j in range(3)) for q in skip):continue
            s.add(mat,put(block(e[i+1]-e[i]-gap,h,d,.014,(2,1,1),.004,.45,R.uniform(-.28,.16)),*c,ry))
    def coping(s,a,b,n,y,d=.42,h=.13,out=.045):
        """worn slabs along an edge where the floor stops"""
        s.row([a[0],y-h/2+.020,a[1]],[b[0],y-h/2+.020,b[1]],n,h,d,out,.66)
    def doorway(s,cx,w,h,z0,z1,spring,mat='brick',near=True,far=True):
        """a passage along z through a thick wall: brick overhead, dressed stones around both ends"""
        a=w/2;r=h-spring;n=14;t=np.linspace(0,np.pi,n+1);m=max(2,int(round(abs(z0-z1)/.28)));z=np.linspace(z0,z1,m+1);Z,W=np.meshgrid(z,t,indexing='ij');e=lambda t,o=0.:(lambda nx,ny:(cx-a*np.cos(t)+nx*o,spring+r*np.sin(t)+ny*o))(*(lambda q:(-np.cos(t)/a/q,np.sin(t)/r/q))(np.hypot(np.cos(t)/a,np.sin(t)/r)));x,y=e(W);x2,y2=e(W,1.);P=np.stack([x,y,Z],-1).reshape(-1,3);N=np.stack([x-x2,y-y2,np.zeros_like(x)],-1).reshape(-1,3);arc=np.r_[0,np.cumsum(np.hypot(np.diff(e(t)[0]),np.diff(e(t)[1])))];P=P-N*.006;s.add(mat,(P,N,np.c_[P[:,2]/2.4,np.tile(arc/2.4,m+1)],np.full(len(P),-.35),outward(P,N,grid(n,m))))
        for on,ze,g in((near,z0,1),(far,z1,-1)):
            if not on:continue
            k=int(round(arc[-1]/.235))|1;thick=max(.30,np.hypot(e(t)[0]-cx-a,e(t)[1]-h).min()+.09);ts=np.interp(np.linspace(0,arc[-1],k+1),arc,t)
            for i in range(k):
                c=(ts[i]+ts[i+1])/2;l=arc[-1]/k;hh=thick+(.07 if i==k//2 else 0)+R.uniform(-.012,.012);b=block(l-.006,hh,.26,.013,(2,1,1),.004,.45,R.uniform(-.28,.16));dt=(ts[i+1]-ts[i])/l
                def f(p,c=c,hh=hh,dt=dt):q=e(c+p[:,0]*dt,p[:,1]+hh/2-.03);return np.stack([q[0],q[1],ze+g*(p[:,2]-.13+.045)],-1)
                s.add('trim',bend(b,f))
            for o in(-1,1):
                y=0;i=int(o>0)
                while y<spring-.02:
                    q=min(R.uniform(.25,.37),spring-y);q=spring-y if spring-y-q<.14 else q;l,d=(.46,.25) if i%2 else (.27,.44);l+=R.uniform(-.03,.03);s.add('trim',put(block(l,q-.006,d,.014,(2,1,1),.004,.5,R.uniform(-.28,.16)-.2*(y<.3)),cx+o*(a-.030+l/2),y+q/2,ze-g*(d/2-.040)));y+=q;i+=1
            s.add('floor',put(block(w+.02,.06,.30,.015,(4,1,1),.006,.5,-.2,3.2),cx,-.014,ze-g*.13))
    def window(s,at,n,w,h,bars=4):
        """a deep hole high in the wall, with bars. at = middle of the opening in the wall, n = into the room"""
        x,y,z=at;n=np.array(n,float);ry=np.arctan2(n[0],n[2]);u=np.array([np.cos(ry),0,-np.sin(ry)]);f=lambda b,a,v,o,mat='trim':s.add(mat,put(b,x+u[0]*a+n[0]*o,y+v,z+u[2]*a+n[2]*o,ry))
        for o in(-1,1):
            e=-h/2;i=o>0
            while e<h/2-.02:q=min(R.uniform(.28,.42),h/2-e);q=h/2-e if h/2-e-q<.15 else q;l,d=(.40,.24) if i else (.24,.38);f(block(l,q-.006,d,.014,(1,1,1),.004,.5,R.uniform(-.25,.15)),o*(w/2-.03+l/2),e+q/2,.04-d/2);e+=q;i=not i
        f(block(w+.62,.26,.34,.02,(3,1,1),.005,.5,-.05),0,h/2+.10,-.12);f(bend(block(w+.5,.16,.52,.02,(3,1,2),.005,.5,-.25),lambda p:np.c_[p[:,0],p[:,1]-.10*(p[:,2]+.26),p[:,2]]),0,-h/2-.045,-.13)
        for i in range(bars):a=-w/2+w*(i+.5)/bars;f(rod([[0,-h/2-.05,0],[R.uniform(-.006,.006),0,R.uniform(-.006,.006)],[0,h/2+.05,0]],.0125,7,tone=R.uniform(-.2,.3)),a,0,-.42,'iron')
        for v in(-.24,.22):f(block(w+.06,.045,.012,.003,(4,1,1),.0008,.2,0,.64),0,v*h,-.42,'iron')
        s.extra['windows'].append(dict(at=[round(float(v),3) for v in at],n=[int(v) for v in n],w=w,h=h))
    def timber(s,x0,x1,z0,z1,y,beams,joist=.62,brace=(),w=.34,h=.40):
        """a ceiling of oak above height y: beams along x, joists along z, boards on top"""
        for z in beams:
            b=board(x1-x0+.1,h,w*R.uniform(.94,1.06),.028,.02,24,-.35);s.add('oak',put(b,(x0+x1)/2,y+h/2,z))
            for o,x in((-1,x0),(1,x1)):
                s.add('trim',put(block(.52,.26,.46,.02,(2,1,1),.005,.5,R.uniform(-.25,.1)),x-o*.17,y-.13,z,-o*1.5708))
                if (z,o) not in brace:continue
                l=1.35;s.add('oak',put(board(l,.20,.19,.018,.006,3,-.3),x-o*.50,y-.50,z,0,0,o*-.7854))
        yj=y+h;k=max(2,int(round((x1-x0)/joist)));ed=[z0]+list(beams)+[z1]
        for i in range(k):
            x=x0+(x1-x0)*(i+.5)/k+R.uniform(-.03,.03)
            for a,b in zip(ed,ed[1:]):
                if abs(a-b)>.2:s.add('oak',put(board(abs(a-b)+.1,.15,.115*R.uniform(.9,1.1),.010,.010,max(2,round(abs(a-b)/.7)),-.4),x,yj+.075,(a+b)/2,1.5708))
        z=max(z0,z1);e=min(z0,z1);yb=yj+.15
        while z>e:
            g=R.uniform(.21,.30);x=x0
            while x<x1-.01:l=min(R.uniform(2.2,4.2),x1-x);l=x1-x if x1-x-l<.8 else l;s.add('oak',put(board(l-.004,g-.005,.028,.003,.006,max(2,round(l/.6)),R.uniform(-.55,-.2)),x+l/2,yb+.014,z-g/2,0,-1.5708));x+=l
            z-=g
    # ---------- things ----------
    def casks(s,x,y,z,ry,n,two=False,tap=True):
        c,t=np.cos(ry),np.sin(ry);L=n*1.36
        for i in range(n):
            for j in range(2 if two and i<n-1 else 1):
                q=(i-(n-1)/2+(j*.5))*1.36;X=x+c*q;Z=z-t*q;Y=y+.745+j*1.15;o,k=cask(tone=R.uniform(-.3,.05));a=R.uniform(0,6.28);f=lambda b:put(put(b,ry=a),X,Y,Z,ry,1.5708);s.add('oak',f(o));s.add('iron',f(k));g=lambda b,u,v,w,mat='oak',**r:s.add(mat,put(put(b,u,v,w,**r),X,Y,Z,ry))
                g(lathe([(.030,0),(.030,.03),(.022,.045),(0,.047)],10,(2.4,1.2),.1),0,.02,.715,rx=1.5708)
                if tap and j==0:g(lathe([(.019,0),(.017,.05),(.021,.055),(.021,.085),(.014,.09),(.014,.15),(.017,.155),(.017,.17),(0,.172)],10,(2.4,1.2),.15),0,-.40,.70,rx=1.5708);g(lathe([(.010,-.05),(.012,.02),(.006,.03),(.024,.040),(.024,.052),(0,.054)],8,(2.4,1.2),.1),0,-.40,.80)
                if R.random()<.6:g(block(.17,.11,.004,.001,(1,1,1),0,0,.55,.3),R.uniform(-.1,.1),.20+R.uniform(-.03,.05),.7155,'wax',rz=R.uniform(-.06,.06))
        for w in(-.44,.44):s.add('oak',put(board(L,.15,.17,.014,.006,n*2,-.4),x+t*w,y+.075,z+c*w,ry))
        for i in range(n+1):
            q=(i-n/2)*1.36
            for w in(-.44,.44):s.add('oak',put(bend(block(.36,.17,.15,.012,(2,1,1),.003,.4,-.2,(2.4,1.2)),lambda p:np.c_[p[:,0]*(1-.55*sm(-.085,.085,p[:,1])),p[:,1],p[:,2]]),x+c*q+t*w,y+.235,z-t*q+c*w,ry))
    def rack(s,x,y,z,ry,w=3.,h=1.9):
        c,t=np.cos(ry),np.sin(ry);f=lambda mat,b,u,v,d,**k:s.add(mat,put(put(b,u,v,d,**k),x,y,z,ry));m=4
        for i in range(4):
            u=-w/2+w*i/3
            for d in(-.15,.15):f('oak',board(h,.07,.055,.006,.004,4,R.uniform(-.4,-.1)),u,h/2,d,rz=1.5708)
        for j in range(m+1):
            v=.13+j*.43
            for d in(-.13,0,.13):f('oak',board(w+.06,.10,.024,.004,.004,6,R.uniform(-.4,0)),0,v,d,rx=1.5708)
            if j==m:continue
            for i in range(int(w/.098)-1):
                u=-w/2+.10+i*.098
                if min(abs(u-(-w/2+w*q/3)) for q in range(4))<.07:continue
                for k in range(2 if j%2 else 3):
                    if R.random()<[.90,.72,.45][k]:b,ck=bottle(int(R.integers(1e9)));o=(k%2)*.049;r=dict(rx=1.5708,rz=0);f('glass',put(b,ry=R.uniform(0,6.28)),u+o,v+.052+k*.069,-.155,**r);f('oak',ck,u+o,v+.052+k*.069,-.155,**r)
    def light_(s,x,y,z,h=.16,i=6.):
        w,k,f,wi=candle(h,.024,int(R.integers(1e9)));a=R.uniform(0,6.28);s.add('wax',put(w,x,y,z,a));s.add('iron',put(k,x,y,z,a),put(wi,x,y,z,a));s.extra['flames'].append([round(float(v),4) for v in(x,y+f,z,i)])
    def sconce(s,x,y,z,ry,i=6.):
        """a candle on an iron arm; x,y,z = where it is fixed to the wall"""
        f=lambda b,**k:s.add('iron',put(put(b,**k),x,y,z,ry));f(block(.075,.24,.012,.004,(1,2,1),.001,.3,0,.64),z=.012)
        for v in(-.09,.09):f(rodhead(.011),y=v,z=.018)
        t=np.linspace(0,1,12);f(rod(np.c_[np.zeros(12),-.05-.075*np.sin(t*3.0)+.055*t,.015+.165*t],.0075*np.linspace(1.25,.9,12),8));f(rod([[0,.06,.015],[0,.045,.07],[0,-.01,.11],[0,-.05,.115]],.0055,7));c,t_=np.cos(ry),np.sin(ry);s.light_(x+t_*.18,y-.002,z+c*.18,R.uniform(.09,.17),i)
    def crate(s,x,y,z,ry,k=.6,h=None,lid=True):
        h=h or k;f=lambda b,u,v,d,**r:s.add('oak',put(put(b,u,v,d,**r),x,y,z,ry));t=.02;n=3
        for i in range(n):
            v=h*(i+.5)/n;g=h/n-.014
            for o in(-1,1):f(board(k,g,t,.003,.004,2,R.uniform(-.3,.15)),0,v,o*(k/2-t/2));f(board(k-.04,g,t,.003,.004,2,R.uniform(-.3,.15)),o*(k/2-t/2),v,0,ry=1.5708)
        for a in(-1,1):
            for b in(-1,1):f(board(h-.02,.05,.05,.004,0,2,-.2),a*(k/2-.048),h/2,b*(k/2-.048),rz=1.5708);f(board(h,.07,.018,.003,0,2,R.uniform(-.2,.1)),a*(k/2-.06),h/2,b*(k/2+.009),rz=1.5708)
        for i in range(4):f(board(k+.03,k/4-.008,.02,.003,.005,2,R.uniform(-.3,.2)),0,h+.010 if lid else .012,-k/2+k*(i+.5)/4,rx=-1.5708)
    def debris(s,n,places,size=(.02,.09)):
        """crumbs of wall where the wall meets the floor: places = (x0,z0,x1,z1, y)"""
        for _ in range(n):x0,z0,x1,z1,y=places[int(R.integers(len(places)))];t=R.random();k=size[0]+(size[1]-size[0])*R.random()**2.5;s.add('trim',put(rock(k,R.uniform(.5,.8),1 if k>.03 else 0,R.uniform(-.5,.1)),x0+(x1-x0)*t+R.normal()*.05,y,z0+(z1-z0)*t+R.normal()*.05))
    def ring(s,x,y,z,ry,r=.075):
        f=lambda b,**k:s.add('iron',put(put(b,**k),x,y,z,ry));a=np.linspace(0,6.283185,19)[:-1];f(rod(np.c_[np.sin(a)*r,-np.cos(a)*r-r,np.full(18,.0)],.0085,8,closed=True),z=.035,rx=.12);f(rod([[0,0,-.02],[0,.004,.03],[0,-.012,.046],[0,-.026,.034],[0,-.02,.0]],.0085,7));f(block(.07,.11,.012,.004,(1,1,1),.001,.3,0,.64),y=-.005,z=.006)
    def door(s,x,y,z,w,h):
        n=6;e=np.r_[0,np.cumsum(R.uniform(.85,1.15,n))];e=e/e[-1]*w-w/2;f=lambda mat,b,**k:s.add(mat,put(put(b,**k),x,y,z))
        for i in range(n):f('oak',board(h-.10+R.uniform(-.006,.006),e[i+1]-e[i]-.004,.06,.008,.004,5,R.uniform(-.25,.1)),x=(e[i]+e[i+1])/2,y=h/2+.045,rz=1.5708)
        for v in(.40,1.22,2.02):
            f('iron',block(w-.10,.085,.010,.003,(8,1,1),.0012,.3,0,.64),y=v,z=.036)
            for i in range(n):
                for o in(-.028,.028):f('iron',rodhead(.011),x=(e[i]+e[i+1])/2+o,y=v+o*.5,z=.041)
            f('iron',rod([[w/2-.04,v-.055,.045],[w/2-.04,v+.055,.045]],.016,8))
        f('iron',block(.11,.19,.008,.003,(1,1,1),.001,.3,.2,.64),x=-w*.34,y=1.06,z=.034);a=np.linspace(0,6.283185,23)[:-1];f('iron',rod(np.c_[np.sin(a)*.062,-np.cos(a)*.062-.062,np.zeros(22)],.0075,8,closed=True,tone=.5),x=-w*.34,y=1.10,z=.062,rx=.14);f('iron',rodhead(.022),x=-w*.34,y=1.10,z=.038)
def wine(tex):
    s=Plan('wine',tex);step=lambda i,v:.088 if i!=1 or -.4<v<3.3 else .18 if v>-1 else .34;V1=(3.02,5.02);ext=[]
    for g,c,x0,x1,y0,y1 in((-1,1,-4,4,4.2,5.25),(1,-9.2,-4,4,4.2,5.25),(-1,-10.8,-6,6,7,8.1),(1,-22,-6,6,7,8.1),(1,-37,-5,5,7.4,9.9),(-1,-27.15,-5,5,7.4,9.9)):ext.append((2,g,c,[x0,y0,x1,y1]))
    for g,c,z0,z1,y0,y1 in((1,-6,-22,-10.8,7,8.1),(-1,6,-22,-10.8,7,8.1)):ext.append((0,g,c,[z0,y0,z1,y1]))
    w1,w2=((6.0,4.5,-13.65),(7.05,6.1,-12.15)),((-5.95,4.9,-32.6),(-5.0,6.4,-31.2));s.rock(step,roof=[w1,w2],more=ext,gone=[((7.05,4,-14),(7.2,7,-12)),((-6.1,4,-33),(-5.95,7,-31))])
    # the first vault and the gap
    s.vault(-4,4,1,-9.2,*V1,ribs=(.77,-3.62,-7.38,-8.97));s.coping((-4,-3.9),(4,-3.9),[0,0,-1],0);s.coping((-4,-7.1),(4,-7.1),[0,0,1],0);s.doorway(0,1.6,2.5,-9.2,-10.8,1.92)
    s.casks(3.15,0,-1.9,-1.5708,2);s.rack(0,0,.76,np.pi,3.);s.light_(3.15,1.366,-1.2);s.light_(3.10,1.366,-2.62,.09);s.crate(-3.45,0,.45,.12,.62);s.crate(-3.40,.645,.42,-.2,.46,.3);s.ring(-3.97,1.5,-.35,1.5708)
    # the hall: oak over your head, a gallery that you cannot reach
    s.timber(-6,6,-10.8,-22,7.02,(-11.9,-14.35,-16.35,-18.35,-20.6),brace=((-11.9,-1),(-14.35,-1),(-18.35,-1),(-18.35,1),(-20.6,-1),(-20.6,1),(-16.35,1)))
    s.coping((-3.1,-14),(-3.1,-18.4),[1,0,0],3.5);s.coping((-6,-14),(-3.1,-14),[0,0,1],3.5);s.coping((-6,-18.4),(-3.1,-18.4),[0,0,-1],3.5);s.row((-3.1,3.24,-14),(-3.1,3.24,-18.4),[1,0,0],.14,.16,.07,.55)
    for x,z,o in((-3.1,-14,1),(-3.1,-18.4,-1)):
        y=0;i=0
        while y<3.14:q=min(R.uniform(.27,.38),3.16-y);a,b=(.46,.28) if i%2 else (.28,.46);s.add('trim',put(block(a,q-.006,b,.016,(2,1,1),.004,.5,R.uniform(-.28,.16)),x-a/2+.045,y+q/2,z-o*(b/2-.045)));y+=q;i+=1
    s.casks(4.2,0,-12.4,0,2,True);s.casks(-4.45,0,-12.4,0,2);s.light_(-4.62,1.366,-12.2);s.light_(-5.6,3.5,-14.45);s.light_(-3.55,3.5,-18.05,.1);s.crate(5.3,0,-20.9,.3,.8);s.crate(5.2,.825,-20.9,-.2,.55);s.light_(5.25,1.40,-20.9);s.window((6,5.3,-12.9),[-1,0,0],1.5,1.6);s.doorway(0,2.1,2.8,-22,-23.4,2.02);s.ring(5.97,1.65,-18.6,-1.5708);s.ring(-3.07,1.6,-15.2,1.5708);s.ring(-3.07,1.6,-17.2,1.5708)
    # the well
    for z in(-23.72,-26.98):s.add('oak',put(board(10.1,.38,.36,.028,.02,20,-.35),0,7.21,z))
    z=-23.4
    while z>-27.1:
        g=R.uniform(.24,.31)
        for a,b in((-5,-2.16),(2.16,5)) if -26.95<z-g/2<-24.0 else ((-5,0),(0,5)):s.add('oak',put(board(b-a-.004,g-.005,.034,.003,.006,7,R.uniform(-.55,-.2)),(a+b)/2,7.43,z-g/2,0,-1.5708))
        z-=g
    s.vault(-5,5,-27.15,-37,6.95,9.55,ribs=(-27.42,-32.0,-36.77));s.coping((-5,-27),(5,-27),[0,0,-1],0);s.coping((-5,-32.6),(5,-32.6),[0,0,1],0);s.window((-5,5.65,-31.9),[1,0,0],1.4,1.5);s.doorway(0,1.5,2.4,-37,-38.6,1.80,far=False);s.door(0,0,-38.05,1.5,2.4)
    s.crate(-4.6,0,-23.9,.2,.6);s.light_(-4.62,.625,-23.88);s.light_(-1.2,0,-36.72);s.light_(1.22,0,-36.70,.1);s.light_(4.6,0,-23.9,.12)
    w=[(-3.9,.9,-3.9,-3.8,0),(3.9,.9,3.9,-3.8,0),(-3.9,-9.1,-.9,-9.1,0),(.9,-9.1,3.9,-9.1,0),(-5.9,-10.9,-5.9,-13.9,0),(-3.0,-14,-3.0,-18.4,0),(-5.9,-21.9,-1.3,-21.9,0),(1.3,-21.9,5.9,-21.9,0),(5.9,-11,5.9,-21.8,0),(-5.9,-18.5,-5.9,-21.9,0),(-5.9,-14.2,-5.9,-18.2,3.5),(-4.9,-23.5,-4.9,-26.9,0),(4.9,-23.5,4.9,-26.9,0),(-4.9,-32.8,-4.9,-36.9,0),(4.9,-32.8,4.9,-36.9,0),(-4.9,-36.9,-.9,-36.9,0),(.9,-36.9,4.9,-36.9,0),(-4.9,-27.2,-4.9,-30.4,-6)];s.debris(190,w)
    s.cells=[['a',[-9,-.35,-10.05],[9,20,9]],['b',[-9,-20,-10.05],[9,0,9]],['c',[-9,-20,-22.75],[9,20,-10.05]],['d',[-9,-.35,-50],[9,20,-22.75]],['e',[-9,-20,-50],[9,9,-22.75]]]
    for q in((1.42,1.86,-9.155,0),(1.55,1.88,-10.85,np.pi),(-1.72,1.9,-21.955,0),(1.72,1.9,-21.955,0),(-4.955,1.9,-25.2,1.5708),(3.955,1.9,-7.95,-1.5708)):s.sconce(*q)
    s.light_(-4.72,-6,-27.35,.13)
    s.extra['webs']=[[-3.96,3.02,.96,1.5708,1.1],[4.96,7.0,-23.45,3.1416,1.4],[5.95,7.0,-21.95,-1.5708,1.2],[-5.95,7.0,-10.9,1.5708,1.0]];return s
def moving(s):
    """a gate of iron bars and a plate that gives way under something heavy"""
    o={}
    for g in s.q.get('gates',[])[:1]:
        w=g['b'][0]-g['a'][0];h=g['b'][1]-g['a'][1];l=[];n=8
        for i in range(n):x=-w/2+.06+(w-.12)*i/(n-1);l+=[put(block(.034,h-.10,.034,.005,(1,9,1),.0012,.3,R.uniform(-.2,.2),.64),x,h/2+.06,0),put(bend(block(.034,.13,.034,.003,(1,1,1),0,0,0,.64),lambda p:p*np.c_[np.interp(p[:,1],[-.065,.03,.065],[.12,1.35,1]),np.ones(len(p)),np.interp(p[:,1],[-.065,.03,.065],[.12,1.35,1])]),x,.045,0)]
        for v in(.36,1.02,1.68,2.34):
            l.append(put(block(w-.01,.062,.014,.003,(9,1,1),.001,.3,R.uniform(-.2,.1),.64),0,v,.024));l.append(put(block(w-.01,.062,.014,.003,(9,1,1),.001,.3,R.uniform(-.2,.1),.64),0,v,-.024))
            for i in range(n):x=-w/2+.06+(w-.12)*i/(n-1);l+=[put(rodhead(.014),x,v,.031),put(rodhead(.014),x,v,-.031,3.14159)]
        o['gate-iron']=('iron',merge(l))
    for p in s.q.get('plates',[])[:1]:
        r=p['r'];l=[put(block(2*r,2*r,.07,.012,(8,8,1),.0015,.3,-.55,.64),0,.045,0,0,-1.5708)]
        for i in range(7):
            for a,b in((-1,0),(1,0),(0,-1),(0,1)):u=-r+.09+(2*r-.18)*i/6;l.append(put(rodhead(.017),a*(r-.09) if a else u,.080,b*(r-.09) if b else u,0,-1.5708))
        for a in(0,1.5708):
            for u in(-.24,.24):l.append(put(block(2*r-.3,.05,.012,.003,(6,1,1),.001,.3,-.1,.64),*((0,.082,u) if not a else (u,.082,0)),a,-1.5708))
        o['plate-iron']=('iron',merge(l));l=[]
        for a in range(4):
            l.append(put(put(block(2*r+.24,.11,.05,.008,(8,1,1),.002,.4,-.1,.64),0,.014,r+.062,0,-1.5708),ry=a*1.5708))
            for u in(-.55,0,.55):l.append(put(put(rodhead(.016),u,.04,r+.065,0,-1.5708),ry=a*1.5708))
        o['rim-iron']=('iron',merge(l))
    return o
def out(s,dir):
    """writes what pack.mjs reads: a part per material, and the cask that you carry"""
    os.makedirs(dir+'/parts',exist_ok=True);J=[]
    def part(name,mat,q,E,ao,D,L,tris):
        P,N,UV,W,I=q;b=lambda a:np.uint8(np.clip(a,0,1)*255+.5);C=np.c_[b(np.sqrt(E/64.)),b(ao),b(W*.5+.5)];d=np.c_[b(D*.5+.5),b(L)];f=f'{dir}/parts/{name}';unit(N).astype(np.float32).tofile(f+'.nor');P.astype(np.float32).tofile(f+'.pos');(UV-np.floor(UV.min(0))).astype(np.float32).tofile(f+'.uv');I.astype(np.uint32).tofile(f+'.idx');C.tofile(f+'.col');d.tofile(f+'.dir');J.append(dict(name=name,mat=mat,uv=1,col=4,dir=4,**({'tris':int(tris),'err':.02,'light':.006} if tris else {}),**({} if tris is not None else {'whole':1})))
    print({k:(sum(len(q[4]) for q in v)) for k,v in s.parts.items()},flush=True)
    for k,q,E,ao,D,L in s.light():part(k,k,q,E,ao,D,L,{'wall':80000,'floor':10000,'glass':16000}.get(k,0))
    for t in s.q.get('things',[]):
        o,i=cask(.72,.29,16,(-.88,-.62,.62,.88),8,-.05,77)
        for n,q in(('oak',o),('iron',i)):m=len(q[0]);part(f'{t["k"]}-{n}',n,q,np.zeros((m,2)),np.full(m,.9),q[1],np.zeros(m),None)
    for k,(mat,q) in moving(s).items():m=len(q[0]);part(k,mat,q,np.zeros((m,2)),np.full(m,.9),q[1],np.zeros(m),None)
    json.dump(dict(bones=[],axes=[],extra=s.extra,cells=s.cells,parts=J),open(dir+'/parts/parts.json','w'))
if __name__=='__main__':
    n,tex,dir=sys.argv[1:4];out(globals()[n](tex),dir)
