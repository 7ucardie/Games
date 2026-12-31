"""The coat, tailored by gravity: it starts on the standing body and the body sits down in it. Blender's cloth does the folds."""
import sys,time,numpy as np,bpy,shape,sitting,pose,geo
def Zu(P):P=np.asarray(P);return np.stack([P[:,0],-P[:,2],P[:,1]],1)
def Yu(P):P=np.asarray(P);return np.stack([P[:,0],P[:,2],-P[:,1]],1)
def obj(name,P,F):
    m=bpy.data.meshes.new(name);m.from_pydata(Zu(P).tolist(),[],[list(f) for f in F]);m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);return o
def keys(o,frames,poses):
    """one shape per pose, faded in one after the other"""
    o.shape_key_add(name='0')
    for i,(f,P) in enumerate(zip(frames,poses)):
        k=o.shape_key_add(name=str(i+1));k.data.foreach_set('co',Zu(P).ravel().astype(np.float32));k.slider_min=0
        for g,v in ((frames[i-1] if i else f-1,0.),(f,1.)):k.value=v;k.keyframe_insert('value',frame=g)
        if i+1<len(frames):k.value=0.;k.keyframe_insert('value',frame=frames[i+1])
    ac=o.data.shape_keys.animation_data.action
    for l in getattr(ac,'layers',[]):
        for st in l.strips:
            for b in st.channelbags:
                for c in b.fcurves:
                    for q in c.keyframe_points:q.interpolation='LINEAR'
def group(o,name,w):
    g=o.vertex_groups.new(name=name)
    for i,v in enumerate(w):
        if v>1e-3:g.add([i],float(min(v,1)),'REPLACE')
def path(V,n):
    """n+1 poses from standing to sitting"""
    r,G,P,h=sitting.seat(V);L={b:pose.log(q) for b,q in r.L.items()};s=sitting.S;base=r.P['neck01'].copy();R0=r.root;out=[]
    def at(t,U):
        r.solve({b:pose.rot(a,w*t) for b,(a,w) in L.items()},R0);P=r.skin(U);return P
    return r,G,at
def simulate(o,f0,f1,quiet=True):
    s=bpy.context.scene;s.frame_start=f0;s.frame_end=f1;t=time.time()
    for m in o.modifiers:
        if m.type=='CLOTH':m.point_cache.frame_start=f0;m.point_cache.frame_end=f1
    for f in range(f0,f1+1):s.frame_set(f)
    d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d).to_mesh();P=np.zeros(len(e.vertices)*3,np.float32);e.vertices.foreach_get('co',P);print(o.name,'done in',round(time.time()-t),'s');return Yu(P.reshape(-1,3))
def cloth(o,mass=.3,tension=15,comp=15,shear=5,bend=1.,air=1.5,q=8,cq=3,dist=.02,selfc=False,shrink=0.):
    m=o.modifiers.new('c','CLOTH');s=m.settings;s.quality=q;s.mass=mass;s.tension_stiffness=tension;s.compression_stiffness=comp;s.shear_stiffness=shear;s.bending_stiffness=bend;s.air_damping=air;s.vertex_group_mass='pin';s.pin_stiffness=1.;s.shrink_min=shrink;c=m.collision_settings;c.collision_quality=cq;c.distance_min=dist;c.use_self_collision=selfc;c.self_distance_min=dist;return m
def collider(o,out=.02):o.modifiers.new('k','COLLISION');o.collision.thickness_outer=out;o.collision.thickness_inner=.12;o.collision.cloth_friction=8
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.gravity=(0,0,-9.8);sc.render.fps=24
    V,T,F=shape.count();N=11;r,G,at=path(V,N);ts=[np.clip(i/N,0,1) for i in range(1,N+1)];ts=[t*t*(3-2*t) for t in ts]
    # the coat follows the 'tights' of the base: torso and arms only
    q=geo.quads([f for f,_ in F['helper-tights'] if all(V[i,1]>1.0 for i in f)]);q,ids=geo.compact(q);q2,A=geo.subdiv(q,len(ids));U=V.copy();n=geo.normals(V[ids],geo.tris(q))
    W=r.M[ids];col=lambda *b:sum(W[:,r.id[x+s]] for x in b for s in('.L','.R'));fore=col('lowerarm01','lowerarm02','wrist');up=col('upperarm01','upperarm02');d=.055+.075*up+.13*fore+.05*np.clip(col('lowerarm02','wrist'),0,1);U[ids]+=n*d[:,None]
    E,Q=geo.edges(q);cnt=np.bincount(Q.ravel());rim=np.zeros(len(ids),bool);rim[E[cnt==1].ravel()]=True;y=V[ids,1];neck=rim&(y>5)&(np.abs(V[ids,0])<2);cuff=rim&(np.abs(V[ids,0])>3);waist=y<1.45
    pin=np.zeros(len(ids));pin[neck]=1;pin[cuff]=1;pin[waist]=1;pin=np.asarray(A@pin);pin[pin<.3]=0
    P0=A@U[ids];o=obj('coat',P0,q2);keys(o,[1+4*(i+1) for i in range(N)],[A@at(t,U)[ids] for t in ts]);group(o,'pin',pin)
    fb=[f for f,_ in F['body'] if all(V[i,1]>.6 for i in f)];fb=geo.quads(fb);fb,ib=geo.compact(fb);b=obj('body',V[ib],fb);keys(b,[1+4*(i+1) for i in range(N)],[at(t,V)[ib] for t in ts]);collider(b)
    cloth(o,mass=.35,tension=22,comp=12,shear=6,bend=.6,q=10,cq=4,dist=.025)
    end=int(sys.argv[1]) if len(sys.argv)>1 else 70;X=simulate(o,1,end);np.savez('coat.npz',P=G(X),F=q2,A=(A@W),ids=ids,plain=G(A@at(1.,U)[ids]));print('coat',X.shape,'low',G(X)[:,1].min(),'nan',np.isnan(X).sum(),'moved',np.abs(G(X)-G(A@at(1.,U)[ids])).max())
if __name__=='__main__':main()
