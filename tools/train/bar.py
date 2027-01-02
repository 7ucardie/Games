"""python bar.py outdir : your own two hands around the bar of the wagon, with their sleeves, and the bar. The hand comes from tools/hand, the rest works as in tools/cellar/lamp.py.
Made as a left hand in decimetres, with the middle of the grip at 0, 0, 0; the right one is its mirror image. Both are written in metres, each around its own grip."""
import os,sys,json,shutil,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));os.environ['HOLD']='bar';sys.path[:0]=[HERE+'/../cellar',HERE+'/../hand']
import lamp as L
from lamp import H,pt
L.BAR=.118
#: where the hands are on the bar, and the flame of the lantern
HAND=.195;AT=(1.280,-.934);FLAME=(-.43,.80,-1.085)
def hold():
    f=HERE+'/bar-pose.json'
    if not os.path.exists(f):x,b,c,u,n=L.grasp();t=L.thumb(x,b,c,u,n);mid=np.mean([pt(k,2) for k in range(2,6)],0);c=c+b*((mid-c)@b);json.dump(dict(bend=np.array(x[:12]).reshape(4,3).round(2).tolist(),thumb=t.round(3).tolist(),off=(-c).round(4).tolist(),bar=b.round(4).tolist()),open(f,'w'))
    q=json.load(open(f));H.solve(np.array(q['bend']),q['thumb'],(2,0,-2,-5));return np.array(q['off']),np.array(q['bar'])
def main(out):
    from kit import rod,lathe,put,merge
    os.makedirs(out+'/parts',exist_ok=True);off,b=hold();A=H.arm(off,out);t=np.arctan2(b[2],b[0]);c,s=np.cos(t),np.sin(t);T=np.array([[c,0,s],[0,1,0],[-s,0,c]]);J=[]
    for side,k in(('r',-1),('l',1)):
        # k = -1: mirrored
        R=T*[[k*.1],[.1],[.1]];l=[dict(name=p['name'],P=p['P']@R.T,N=L.un_(p['N']@(R*10).T),uv=p['uv'],W=np.zeros(len(p['P'])),T=p['T'][:,::k]) for p in A];x=-k*HAND
        u=-k;P,N,UV,W,I=merge([rod([[-x,.001,-.001],[u*.02-x+u*.1,.0007,-.0005],[0,0,0],[u*.12,-.001,.002],[u*(.47-HAND),-.002,.004]],.0118,14,tone=.3),put(lathe([(0,-.018),(.019,-.018),(.021,-.012),(.021,.012),(.019,.018),(0,.018)],20,(.64,.64),.3),u*(.44-HAND),-.002,.003,0,0,1.5708),put(lathe([(0,-.014),(.016,-.014),(.019,-.006),(.016,.010),(0,.014)],20,(.64,.64),.3),u*(.475-HAND),-.002,.004,0,0,u*1.5708)]);l.append(dict(name='wire',P=P,N=L.un_(N),uv=UV,W=W,T=I))
        f=np.array(FLAME)-[x,*AT];d=f'{out}/{side}';os.makedirs(d+'/parts',exist_ok=True);L.bake(l,[tuple(f),tuple(f+[0,.03,0])],d,(.05,.06,.05),{});q=json.load(open(d+'/parts/parts.json'))['parts']
        for p in q:
            for e in('pos','nor','uv','idx','col'):shutil.copy(f'{d}/parts/{p["name"]}.{e}',f'{out}/parts/{side}-{p["name"]}.{e}')
            p['name']=f'{side}-{p["name"]}';J.append(p)
    json.dump(dict(bones=[],axes=[],extra=dict(hand=HAND,at=AT),parts=J),open(out+'/parts/parts.json','w'))
if __name__=='__main__':main(sys.argv[1])
