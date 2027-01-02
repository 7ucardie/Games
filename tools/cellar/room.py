"""python room.py wine|coal texdir outdir : the rooms as you see them. Where you can walk is in the-cellar-below/rooms.js; this builds the masonry, the wood and the things around that, and the light."""
import sys,os,json,numpy as np
from contextlib import contextmanager
from kit import *
from rock import *
class Plan(Room):
    """pieces that come back in every room"""
    @contextmanager
    def at(s,x=0,y=0,z=0,ry=0):
        """everything that is made inside this is turned by ry and then moved"""
        n={k:len(v) for k,v in s.parts.items()};f=len(s.extra['flames']);yield
        for k,v in s.parts.items():
            for i in range(n.get(k,0),len(v)):v[i]=put(v[i],x,y,z,ry)
        for q in s.extra['flames'][f:]:q[:3]=[round(float(v),4) for v in turn3(ry)@np.array(q[:3])+[x,y,z]]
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
    def row(s,a,b,n,h,d,out,l=.6,mat='trim',gap=.006,skip=(),tone=(-.28,.16)):
        """a course of dressed stones from a to b against a wall that faces n; out = how far it stands out"""
        a,b,n=[np.array(v,float) for v in(a,b,n)];L=np.linalg.norm(b-a);u=(b-a)/L;k=max(1,round(L/l));e=np.r_[0,np.cumsum(R.uniform(.78,1.22,k))];e=e/e[-1]*L;ry=np.arctan2(n[0],n[2])
        for i in range(k):
            c=a+u*(e[i]+e[i+1])/2+n*(out-d/2)
            if any(all(q[0][j]<=c[j]<=q[1][j] for j in range(3)) for q in skip):continue
            s.add(mat,put(block(e[i+1]-e[i]-gap,h,d,.014,(2,1,1),.004,.45,R.uniform(*tone)),*c,ry))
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
    def timber(s,x0,x1,z0,z1,y,beams,joist=.62,brace=(),w=.34,h=.40,hole=None,far=False):
        """a ceiling of oak above height y: beams along x, joists along z, boards on top. hole = (x, z, x, z) stays open; far = nobody comes close, so boards are only what you see from below"""
        def plank(l,g,tone):
            n=max(1,round(l/1.4));u=np.linspace(-l/2,l/2,n+1);P=np.array([[i,0,j] for j in(-g/2,g/2) for i in u])+np.c_[np.zeros((2*n+2,1)),R.uniform(-.004,.004,(2*n+2,1)),np.zeros((2*n+2,1))];N=np.tile(unit(np.array([0,-1,R.uniform(-.04,.04)])),(2*n+2,1));return P,N,P[:,[0,2]]/[2.4,1.2]+R.random(2),np.full(2*n+2,tone),outward(P,N,grid(n,1))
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
                if hole and min(a,b)<hole[3] and max(a,b)>hole[1] and hole[0]-.09<x<hole[2]+.09:continue
                if abs(a-b)>.2:s.add('oak',put(board(abs(a-b)+.1,.15,.115*R.uniform(.9,1.1),.010,.010,max(2,round(abs(a-b)/.7)),-.4),x,yj+.075,(a+b)/2,1.5708))
        z=max(z0,z1);e=min(z0,z1);yb=yj+.15
        while z>e:
            g=R.uniform(.21,.30)
            if hole:
                for q in(hole[1],hole[3]):g=z-q if z-g<q<z-.01 else g
            for x,x2 in ((x0,hole[0]),(hole[2],x1)) if hole and hole[1]<z-g/2<hole[3] else ((x0,x1),):
                while x<x2-.01:l=min(R.uniform(2.2,4.2),x2-x);l=x2-x if x2-x-l<.8 else l;s.add('oak',put(plank(l-.006,g-.006,R.uniform(-.55,-.2)),x+l/2,yb,z-g/2) if far else put(board(l-.004,g-.005,.028,.003,.006,max(2,round(l/.6)),R.uniform(-.55,-.2)),x+l/2,yb+.014,z-g/2,0,-1.5708));x+=l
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
    def lid(s,x0,x1,z0,z1,y,hole):
        """the earth above a ceiling of boards: no moonlight falls through the cracks"""
        a,b,c,d=hole
        for p,q,r,t in((x0,z1,x1,b),(x0,d,x1,z0),(x0,b,a,d),(c,b,x1,d)):P=np.array([[p,y,q],[r,y,q],[r,y,t],[p,y,t]],float);N=np.tile([0.,-1.,0.],(4,1));s.add('wall',(P,N,P[:,[0,2]]/5.6,np.full(4,-1.),outward(P,N,np.array([[0,1,2],[0,2,3]]))))
    def sconce(s,x,y,z,ry,i=6.,reach=.18):
        """a candle on an iron arm; x,y,z = where it is fixed to the wall"""
        f=lambda b,**k:s.add('iron',put(put(b,**k),x,y,z,ry));f(block(.075,.24,.012,.004,(1,2,1),.001,.3,0,.64),z=.012)
        for v in(-.09,.09):f(rodhead(.011),y=v,z=.018)
        t=np.linspace(0,1,12);f(rod(np.c_[np.zeros(12),-.05-.075*np.sin(t*3.0)+.055*t,.015+(reach-.015)*t],.0075*np.linspace(1.25,.9,12),8));f(rod([[0,.06,.015],[0,.045,.07],[0,-.01,.11],[0,-.05,.115]],.0055,7));c,t_=np.cos(ry),np.sin(ry);s.light_(x+t_*reach,y-.002,z+c*reach,R.uniform(.09,.17),i)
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
    # ---------- the coal room ----------
    def heap(s,q,n):
        """a heap of coal, as high as the rules say, with n loose lumps on it and around its foot"""
        x,y,z=q['at'];x0,z0,x1,z1=q['box'];C=s.tex['coal'];a=max(x0,x-q['rx']*1.02);b=min(x1,x+q['rx']*1.02);c=max(z0,z-q['rz']*1.02);d=min(z1,z+q['rz']*1.02);nx,nz=int(np.ceil((b-a)/.052)),int(np.ceil((d-c)/.052));Z,X=np.meshgrid(np.linspace(c,d,nz+1),np.linspace(a,b,nx+1),indexing='ij');X=X.ravel();Z=Z.ravel()
        def H(X,Z):
            r=np.sqrt(((X-x)/q['rx'])**2+((Z-z)/q['rz'])**2+.006);P=np.c_[X,np.full(len(X),y),Z];return q['h']*(1.03-r)+(lump(P,1.2,.045,int(x*7+z*3)%50+5)+lump(P,.34,.016,int(x*5+z)%50+9))*sm(1.05,.7,r)
        h=H(X,Z);e=.01;N=unit(np.c_[H(X-e,Z)-H(X+e,Z),np.full(len(X),2*e),H(X,Z-e)-H(X,Z+e)]);uv=np.c_[X,-Z]/1.6;k=C.shape;t=nd.map_coordinates(C,[((1-uv[:,1])%1)*k[0]-.5,(uv[:,0]%1)*k[1]-.5],order=1,mode='grid-wrap');P=np.c_[X,y+h-.02,Z]+N*(t*1.25)[:,None];I=grid(nx,nz);I=I[(h[I].max(1)>-.06)];u,i=np.unique(I,return_inverse=True);P,N,uv=P[u],N[u],uv[u];I=i.reshape(-1,3);s.add('coal',(P,N,uv,-.15+.25*lump(P,.9,1.,31),outward(P,N,I)))
        free=lambda u,v,m:not any(p['ax']==1 and abs(p['c']-y)<.3 and p['lo'][0]-m<u<p['hi'][0]+m and p['lo'][1]-m<v<p['hi'][1]+m for p in s.q['panels'])
        for i in range(n):
            for _ in range(40):
                w=R.uniform(0,6.283);r=np.sqrt(R.random())*1.0 if i<n*.72 else 1+.02+R.random()**2*.34;u=x+q['rx']*r*np.cos(w);v=z+q['rz']*r*np.sin(w)
                if x0+.04<u<x1-.02 and z0+.04<v<z1-.02 and free(u,v,.05):break
            else:continue
            k=(.022+.060*R.random()**1.8)*(1.15 if .6<r<1 else .95) if r<1 else .010+.030*R.random()**2;s.add('lump',put(chunk(k),u,y+max(0,float(H(np.array([u]),np.array([v]))[0]))+k*(.30 if r<1 else .55),v))
    def crumbs(s,n,places):
        """small coal that was lost along the way: places = (x0,z0,x1,z1,y)"""
        for _ in range(n):
            x0,z0,x1,z1,y=places[int(R.integers(len(places)))];k=.007+.026*R.random()**2.4;u,v=R.uniform(x0,x1),R.uniform(z0,z1)
            if not any(p['ax']==1 and abs(p['c']-y)<.3 and p['lo'][0]-.2<u<p['hi'][0]+.2 and p['lo'][1]-.2<v<p['hi'][1]+.2 for p in s.q['panels']):s.add('lump',put(chunk(k),u,y+k*.5,v))
    def jambs(s,w,h,lintel='oak',d=.42):
        """dressed stones around a hole in a wall: it is w wide and h high, stands on y=0 and looks along +z"""
        for o in(-1,1):
            y=0;i=int(o>0)
            while y<h-.02:q=min(R.uniform(.26,.38),h-y);q=h-y if h-y-q<.15 else q;l,e=(.48,.26) if i%2 else (.28,d);s.add('trim',put(block(l,q-.006,e,.016,(2,1,1),.004,.5,R.uniform(-.30,.12)),o*(w/2-.03+l/2),y+q/2,.045-e/2));y+=q;i+=1
        if lintel=='oak':s.add('oak',put(board(w+.86,.30,.36,.022,.012,8,-.4),0,h+.14,-.11))
        else:s.add('trim',put(block(w+.80,.30,d,.02,(4,1,1),.005,.5,-.1),0,h+.145,.05-d/2))
        s.row((-w/2-.25,-.085,0),(w/2+.25,-.085,0),[0,0,1],.17,d,.055,.7)
    def steps(s,x0,x1,z0,y,n,run,rise):
        """a stair of whole stones that climbs along +z from (z0, y), and its side wall at x0"""
        for i in range(n):w=(x1-x0)+.05;s.add('trim',put(block(w,rise-.004,run+.05,.022,(3,1,1),.008,.6,R.uniform(-.72,-.30)),(x0+x1)/2-.02,y+(i+.5)*rise,z0+(i+.5)*run+.02))
        for j in range(n-1):s.row((x0,y+(j+.5)*rise,z0+(j+1)*run+.01),(x0,y+(j+.5)*rise,z0+n*run),[-1,0,0],rise-.007,.20,R.uniform(.004,.034),.56,tone=(-.95+.018*j,-.30))
    def hatch(s,x,y,z,w,d):
        """a hole in the ceiling where coal used to come down, with bars. y = where the bars lie"""
        for o in(-1,1):s.add('trim',put(block(w+.5,.20,.26,.02,(3,1,1),.005,.5,-.3),x,y-.05,z+o*(d/2+.10)),put(block(d+.05,.20,.26,.02,(3,1,1),.005,.5,-.3),x+o*(w/2+.10),y-.05,z,1.5708))
        for i in range(5):a=-w/2+w*(i+.5)/5;s.add('iron',rod([[x+a,y,z-d/2-.05],[x+a+R.uniform(-.01,.01),y-R.uniform(0,.02),z],[x+a,y,z+d/2+.05]],.014,7,tone=R.uniform(-.2,.2)))
        for v in(-.25,.25):s.add('iron',put(block(w+.06,.014,.05,.003,(4,1,1),.001,.2,0,.64),x,y+.014,z+v*d))
        s.extra['windows'].append(dict(at=[x,y,z],n=[0,-1,0],w=w,h=d))
    def brazier(s,x,y,z,i=21.):
        """an iron basket on three legs, full of fire"""
        f=lambda b:s.add('iron',put(b,x,y,z));a=np.linspace(0,6.283185,25)[:-1];g=lambda v:.215+.115*sm(.34,.80,v)
        for v,t in((.34,.011),(.55,.008),(.80,.013)):f(rod(np.c_[np.cos(a)*g(v),np.full(24,v),np.sin(a)*g(v)],t,7,closed=True))
        for k in range(14):w=k*.4488;v=np.linspace(.34,.84,6);f(rod(np.c_[np.cos(w)*g(v),v,np.sin(w)*g(v)],.0075,6))
        for k in range(3):w=k*2.0944+.4;f(rod(np.c_[np.cos(w)*np.array([.20,.25,.33,.40]),[.37,.20,.05,.008],np.sin(w)*np.array([.20,.25,.33,.40])],.014,7))
        f(lathe([(0,.345),(.20,.345),(.215,.35)],20,(.64,.64),-.8))
        for k in range(88):
            v=.37+.40*R.random();r=(g(v)-.03)*np.sqrt(R.random());w=R.uniform(0,6.283);t=R.uniform(.030,.062);s.add('ember' if R.random()<.86 or v<.6 else 'lump',put(chunk(t),x+r*np.cos(w),y+v,z+r*np.sin(w)))
        s.extra['flames'].append([round(float(v),4) for v in(x,y+1.10,z,i)]);s.extra.setdefault('fires',[]).append([x,y+.78,z])
    def track(s,x,z0,z1,y,over=0.):
        """rails on sleepers, 60 cm wide. over = how far they stick out past z1, bent by what once went over them"""
        L=abs(z0-z1)+over;g=np.sign(z1-z0);m=z0+g*L/2
        for o in(-.30,.30):
            def sag(p):t=np.maximum(0,g*(p[:,2]-z1));return np.c_[p[:,0]+(.05 if o>0 else -.02)*t,p[:,1]-.30*t**1.6,p[:,2]]
            for w,h,v in((.034,.022,.079),(.010,.050,.045),(.070,.012,.014)):s.add('iron',bend(put(block(L,h,w,.002,(int(L/.25),1,1),.0006,.2,.25 if v>.07 else -.1,.64),x+o,y+.085+v-.012,m,1.5708),sag))
        k=int(abs(z0-z1)/.68)
        for i in range(k):
            z=z0+g*(i+.5)*abs(z0-z1)/k;s.add('oak',put(board(1.12+R.uniform(-.06,.06),.17,.10,.012,.006,3,R.uniform(-.55,-.3)),x+R.uniform(-.02,.02),y+.040,z+R.uniform(-.03,.03),R.uniform(-.03,.03),1.5708))
            for o in(-.30,.30):
                for q in(-.045,.045):s.add('iron',put(rodhead(.011),x+o+q,y+.103,z,0,-1.5708))
    def chain(s,x,y0,y1,z,r=.030):
        """a chain that hangs down, with a hook"""
        n=int((y0-y1)/(r*1.55));a=np.linspace(0,6.283185,11)[:-1]
        for i in range(n):q=rod(np.c_[np.cos(a)*r*.62,np.sin(a)*r,np.zeros(10)],r*.22,5,closed=True);s.add('iron',put(q,x,y0-i*r*1.55,z,(i%2)*1.5708+.3+i*.02))
        t=np.linspace(-1.57,2.9,12);s.add('iron',put(rod(np.c_[np.r_[0,0,np.cos(t)*.075],np.r_[.16,.10,-np.sin(t)*.075-.0]+0,np.zeros(14)],np.r_[.014,.014,np.linspace(.016,.006,12)],8),x,y1-.13,z,.5))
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
def coal(tex):
    s=Plan('coal',tex);F=4.5;X=s.q;step=lambda i,v:(.092 if v<9.5 else .105) if i==0 else .098 if i==2 else .098 if -.3<v<3.1 or 4.3<v<7.4 else .30 if v>-2 else .40;ext=[]
    # oak above the first room and the long room, so the walls go up a little further there
    for g,c,x0,x1,y0,y1 in((-1,2,-5,5,8.6,9.3),(1,-12,-5,5,8.6,9.3),(1,-41,9.4,16.4,12,12.75),(1,-8.75,-2.35,-.85,9.2,11),(-1,-7.15,-2.35,-.85,9.2,11),(1,-34.6,12.1,13.7,12.6,14),(-1,-33,12.1,13.7,12.6,14)):ext.append((2,g,c,[x0,y0,x1,y1]))
    for g,c,z0,z1,y0,y1 in((1,-5,-12,2,8.6,9.3),(-1,5,-12,2,8.6,9.3),(1,9.4,-41,-16,12,12.75),(-1,16.4,-41,-16,12,12.75),(1,-2.35,-8.75,-7.15,9.2,11),(-1,-.85,-8.75,-7.15,9.2,11),(1,12.1,-34.6,-33,12.6,14),(-1,13.7,-34.6,-33,12.6,14)):ext.append((0,g,c,[z0,y0,z1,y1]))
    s.rock(step,roof=[((5.95,3.2,-22.4),(8.4,3.4,-19.8))],more=ext,gone=[((-2.45,9.7,-8.85),(-.75,9.9,-7.05)),((12,12.95,-34.7),(13.8,13.05,-32.9))])
    # where the chute drops you
    s.timber(-5,5,2,-12,8.62,(.5,-1.9,-4.4,-6.9,-9.1,-11.2),brace=((.5,1),(-1.9,-1),(-4.4,-1),(-4.4,1),(-9.1,-1),(-9.1,1)),hole=(-2.35,-8.75,-.85,-7.15));s.hatch(-1.6,9.75,-7.95,1.5,1.6);s.lid(-5,5,2,-12,9.31,(-2.35,-8.75,-.85,-7.15))
    s.coping((-5,-1.2),(3.6,-1.2),[0,0,-1],5.25);s.coping((-5,-9),(5,-9),[0,0,1],F);s.steps(3.6,5,-8.2,0,21,1/3,.25)
    with s.at(0,F,0):s.doorway(0,1.8,2.5,-12,-13.4,1.92)
    with s.at(-3.9,7.0,2.0,np.pi):s.jambs(1.3,1.15,'trim',.34)
    for o in(-.56,.56):s.add('iron',put(block(.014,.26,2.5,.004,(1,1,6),.003,.3,-.1,.64),-3.9+o,7.02,1.55,0,.62))
    s.add('iron',put(block(1.12,.014,2.5,.004,(4,1,8),.006,.2,.25,.64),-3.9,6.90,1.55,0,.62))
    for o in(-.5,.5):s.add('iron',rod([[-3.9+o,6.35,.72],[-3.9+o,7.6,1.96]],.014,7))
    # the bunker
    s.vault(-6,6,-13.4,-26,6.95,9.45,ribs=(-13.66,-17.7,-21.7,-25.75));s.coping((-6,-16.4),(6,-16.4),[0,0,-1],F);s.row((-6,F-.28,-16.4),(6,F-.28,-16.4),[0,0,-1],.16,.16,.02,.6)
    with s.at(6,-1.5,-21.1,-np.pi/2):s.jambs(2.4,4.8)
    with s.at(0,F,0,np.pi/2):s.doorway(14.9,1.7,2.5,9.4,6,1.92)
    # somebody who coughs: a chimney for the boiler, with two gauges
    t=np.linspace(0,1.5708,7);A=lambda f:[list(f(v)) for v in t];y=5.95;z=-26
    s.add('iron',pipe([[0,y,z-.3],[0,y,z+.42]],.50,n=28),pipe([[0,y,z+.42],[0,y,z+.43]],[.50,.565],n=28),put(flange(.50,.08,10),0,y,z+.10,0,1.5708),pipe([[0,y,z+.43],[0,y,z+.62]],[.565,.565],n=28),pipe([[0,y,z+.62],[0,y,z+.621],[0,y,z+.57]],[.565,.49,.48],n=28),pipe([[0,y,z+.57],[0,y,z+.02]],[.48,.46],-1.,28),pipe([[-5.9,8.15,z+.30],[5.9,8.15,z+.30]],.15))
    for x in(-4.6,-2.9,2.9,4.6):s.add('iron',put(flange(.15,.05),x,8.15,z+.30,0,0,1.5708))
    for x in(-1.9,0,1.9):s.add('iron',rod([[x,8.35,z],[x,8.35,z+.30],[x,7.96,z+.42],[x,7.96,z]],.014,7))
    for o in(-.84,.84):
        i,f=gauge(.32);s.add('iron',put(i,o,7.25,z+.36));s.add('wax',put(f,o,7.25,z+.36));s.add('iron',pipe([[o,8.15,z+.30],[o,7.56,z+.30]],.040,n=9),put(block(.11,.11,.11,.015,(1,1,1),.002,.3,0,.64),o,7.62,z+.30),pipe([[o,7.25,z+.28],[o,7.25,z]],.055,n=10))
    s.extra['dials']=[[o,7.25,z+.36+.036,.26] for o in(-.84,.84)]
    for x in(-5.55,-5.15):s.add('iron',pipe([[x,-7,z+.22],[x,7.6,z+.22]],.12))
    for x in(-5.55,-5.15):
        for v in(-3.2,.4,4.0):s.add('iron',put(flange(.12,.05,6),x,v,z+.22))
    s.chain(3.1,9.3,7.3,-18.6)
    # the long room
    for z in(-12.50,-16.06):s.add('oak',put(board(7.1,.38,.36,.028,.02,16,-.35),12.9,11.81,z))
    z=-11.
    while z>-16.2:
        g=R.uniform(.24,.31)
        for a,b in((9.4,11.24),(14.56,16.4)) if -15.9<z-g/2<-12.72 else ((9.4,12.9),(12.9,16.4)):s.add('oak',put(board(b-a-.004,g-.005,.034,.003,.006,6,R.uniform(-.55,-.2)),(a+b)/2,12.03,z-g/2,0,-1.5708))
        z-=g
    s.timber(9.4,16.4,-16.1,-41,12.02,(-18.5,-20.9,-23.3,-25.7,-28.1,-30.5,-32.7,-35.0,-37.3,-39.6),brace=[(v,o) for v in(-18.5,-23.3,-28.1,-37.3) for o in(-1,1)],hole=(12.1,-34.6,13.7,-33),far=True);s.hatch(12.9,12.85,-33.8,1.6,1.6);s.lid(9.4,16.4,-11,-41,12.72,(12.1,-34.6,13.7,-33))
    s.coping((9.4,-18),(16.4,-18),[0,0,-1],F);s.coping((9.4,-29),(16.4,-29),[0,0,1],.5)
    with s.at(12.9,.5,0):s.doorway(0,1.5,2.4,-41,-42.6,1.80,far=False);s.door(0,0,-42.05,1.5,2.4)
    s.add('iron',pipe([[9.62,8.7,-11.05],[9.62,8.7,-40.95]],.17))
    for k in range(10):z=-12.6-k*3.0;s.add('iron',put(flange(.17,.06),9.62,8.7,z,0,1.5708),rod([[9.4,8.95,z-1.2],[9.64,8.95,z-1.2],[9.82,8.7,z-1.2],[9.64,8.49,z-1.2],[9.4,8.49,z-1.2]],.015,7))
    s.track(10.7,-40.9,-29.,.5,.75);i,o,c,l=cart()
    for m,q in(('iron',i),('oak',o),('coal',c),('lump',l)):s.add(m,put(q,10.7,.5+.155,-32.6,.0))
    s.brazier(10.4,.5,-39.15)
    # coal, and who shovels it
    for q,n in zip(X['heaps'],(300,120,190,330,110)):s.heap(q,n)
    for x,y,z,ry,rx in((-4.35,F+1.02,-14.9,.5,-.20),(14.35,.5+.95,-37.1,-.9,-.16)):
        o,i=shovel();s.add('oak',put(o,x,y-.12,z,ry,rx));s.add('iron',put(i,x,y-.12,z,ry,rx))
    o,i=shovel();s.add('oak',put(put(o,0,0,0,0,-.17),2.55,5.26,1.72,np.pi+.2));s.add('iron',put(put(i,0,0,0,0,-.17),2.55,5.26,1.72,np.pi+.2))
    s.crumbs(420,[(-3,-1.2,3.4,1.9,5.25),(-2.4,-8.9,3.5,-1.3,0),(-4.9,-11.9,4.9,-9.1,F),(-4.9,-11.9,-1.2,-11.4,F),(-3.2,-16.2,5.9,-13.5,F),(6,-15.6,9.4,-14.2,F),(9.5,-17.9,16.2,-11.1,F),(9.6,-40.9,16.2,-29.1,.5),(14,-40.9,16.3,-33,.5)])
    w=[(-2.2,1.9,3.5,1.9,5.25),(-4.9,-11.9,-1.1,-11.9,F),(1.1,-11.9,4.9,-11.9,F),(1.2,-13.5,5.9,-13.5,F),(5.9,-16.3,5.9,-15.9,F),(16.3,-14.6,16.3,-17.9,F),(9.5,-16,9.5,-17.9,F),(9.5,-29.1,9.5,-40.9,.5),(16.3,-29.2,16.3,-34,.5),(-2.4,-8.9,4.9,-8.9,0)];s.debris(120,w)
    # light
    for q in((2.75,7.15,1.955,np.pi),(-4.955,7.55,-.55,np.pi/2),(-1.62,F+1.85,-11.955,0),(1.62,F+1.85,-11.955,0),(4.955,3.6,-8.45,-np.pi/2),(-4.955,3.45,-3.4,np.pi/2),(-4.955,3.2,-8.0,np.pi/2),(1.7,F+1.85,-13.445,np.pi),(-1.75,F+1.85,-13.445,np.pi),(-5.955,F+2.35,-14.4,np.pi/2),(-5.955,4.7,-19.3,np.pi/2),(-5.955,4.7,-22.95,np.pi/2),(8.255,1.25,-21.1,-np.pi/2),(9.445,F+1.75,-16.9,np.pi/2),(16.355,F+2.3,-13.2,-np.pi/2),(16.355,F+1.2,-17.3,-np.pi/2),(9.445,3.2,-21.4,np.pi/2),(16.355,3.2,-23.6,-np.pi/2),(9.445,3.2,-27.0,np.pi/2),(16.355,2.6,-31.0,-np.pi/2),(16.355,3.3,-37.2,-np.pi/2),(11.55,2.45,-40.955,0),(14.25,2.45,-40.955,0)):s.sconce(*q)
    for o in(-1.75,1.75):s.sconce(o,6.15,-25.955,0,7.,1.0)
    s.light_(1.35,0,-1.75);s.light_(1.62,0,-1.95,.09);s.light_(.55,0,-8.55,.13);s.light_(-1.15,-3.5,-19.50,.11);s.light_(1.17,-3.5,-19.48,.15);s.light_(2.0,5.25,1.55,.12);s.light_(4.1,F,-13.75,.14);s.light_(11.05,F,-11.35,.13);s.light_(11.6,.5,-29.35,.12)
    s.extra['webs']=[[4.96,8.55,1.95,3.1416,1.3],[-5.95,7.0,-13.45,1.5708,1.3],[16.35,11.9,-11.05,-1.5708,1.4],[9.45,12.0,-40.9,1.5708,1.4]]
    s.cells=[['a',[-9,-20,-12.75],[7,20,9]],['b',[-9,-20,-50],[7.0,20,-12.75]],['c',[7.0,-20,-23.3],[30,20,0]],['d',[7.0,-20,-50],[30,20,-23.3]]];return s
def moving(s):
    """a gate of iron bars and a plate that gives way under something heavy"""
    o={}
    for g in s.q.get('gates',[])[:1]:
        w=max(g['b'][i]-g['a'][i] for i in(0,2));h=g['b'][1]-g['a'][1];l=[];n=8 if w>1.9 else 7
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
        for n,q in(zip(('oak','iron'),cask(.72,.29,16,(-.88,-.62,.62,.88),8,-.05,77)) if t['k']=='cask' else zip(('iron','lump'),tub())):m=len(q[0]);part(f'{t["k"]}-{n}',n,q,np.zeros((m,2)),np.full(m,.9),q[1],np.zeros(m),None)
    for k,(mat,q) in moving(s).items():m=len(q[0]);part(k,mat,q,np.zeros((m,2)),np.full(m,.9),q[1],np.zeros(m),None)
    json.dump(dict(bones=[],axes=[],extra=s.extra,cells=s.cells,parts=J),open(dir+'/parts/parts.json','w'))
if __name__=='__main__':
    n,tex,dir=sys.argv[1:4];out(globals()[n](tex),dir)
