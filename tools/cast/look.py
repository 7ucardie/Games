"""quick pictures with Cycles: python look.py out.png [views] [size]"""
import sys,numpy as np,bpy,math
from mathutils import Vector
def Z(p):return(p[0],-p[2],p[1])
def scene(size=420,samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=samples;s.cycles.use_denoising=True;s.render.resolution_x=s.render.resolution_y=size;s.view_settings.view_transform='AgX' if 'AgX' in [i.identifier for i in s.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.06,.1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6;return s
def mesh(name,V,F,mat=None,sub=0,uv=None):
    m=bpy.data.meshes.new(name);m.from_pydata([Z(v) for v in V],[],F);m.validate();m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
    for p in m.polygons:p.use_smooth=True
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
    if mat:m.materials.append(mat)
    return o
def skin(c=(.62,.5,.44),r=.45,sss=.25):
    m=bpy.data.materials.new('skin');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.12,.04,.02);return m
def lamp(p,c,e,size=.6):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.color=c;l.size=size;o=bpy.data.objects.new('l',l);o.location=Z(p);o.rotation_euler=(Vector(Z((0,7.2,.8)))-Vector(Z(p))).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o)
def camera(eye,aim,fov=24):
    c=bpy.data.cameras.new('c');c.angle=math.radians(fov);o=bpy.data.objects.new('c',c);o.location=Z(eye);o.rotation_euler=(Vector(Z(aim))-Vector(Z(eye))).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);bpy.context.scene.camera=o
def shot(f):bpy.context.scene.render.filepath=f;bpy.ops.render.render(write_still=True)
def pick(V,F,names,cond=None):
    """vertices and faces of these groups, renumbered"""
    fs=[f[0] for n in names for f in F[n]];
    if cond is not None:fs=[f for f in fs if all(cond[i] for i in f)]
    ids=sorted({i for f in fs for i in f});m={i:k for k,i in enumerate(ids)};return V[ids],[[m[i] for i in f] for f in fs],ids
if __name__=='__main__':
    out=sys.argv[1];views=(sys.argv[2] if len(sys.argv)>2 else 'front,three,side').split(',');size=int(sys.argv[3]) if len(sys.argv)>3 else 420
    V,T,F=shape.count();s=scene(size)
    head=V[:,1]>5.0
    a,b,_=pick(V,F,['body'],head);mesh('head',a,b,skin(),2)
    e=bpy.data.materials.new('eye');e.use_nodes=True;q=e.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.5,.45,.4,1);q.inputs['Roughness'].default_value=.08
    a,b,_=pick(V,F,['helper-l-eye','helper-r-eye']);mesh('eyes',a,b,e,2)
    lamp((-4,8.5,6),(1,.72,.42),260,.8);lamp((4.5,8,5),(1,.72,.42),160,.8);lamp((3,11,-5),(.5,.65,1),300,1)
    from PIL import Image
    P=dict(front=((0,7.3,11),(0,7.25,.5)),three=((6.5,7.4,8.8),(0,7.25,.4)),side=((11,7.3,.6),(0,7.25,.3)),game=((0,9.6,10.5),(0,7.15,.6)),close=((1.2,7.4,6.5),(0,7.2,1)))
    for i,v in enumerate(views):
        camera(*P[v],18 if v!='close' else 17);shot(f'/tmp/_{i}.png')
    c=Image.new('RGB',(size*len(views),size))
    for i in range(len(views)):c.paste(Image.open(f'/tmp/_{i}.png').convert('RGB'),(i*size,0))
    c.save(out);print('ok')
