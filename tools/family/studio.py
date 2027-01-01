"""A portrait studio in Blender (Cycles): meshes, hair, cloth, light and a camera, all from numpy arrays. Lengths in dm, y is up."""
import bpy,numpy as np,tempfile,os
B=lambda P:np.asarray(P,float)[...,[0,2,1]]*[1,-1,1]
class Studio:
    def __init__(s,w=960,h=1280,spp=160):
        bpy.ops.wm.read_factory_settings(use_empty=True);s.sc=sc=bpy.context.scene;s.w=w;s.h=h;sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.012;c.use_denoising=True;c.max_bounces=8;c.transparent_max_bounces=24;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=4
        r=sc.render;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100;r.film_transparent=True;r.image_settings.file_format='OPEN_EXR';r.image_settings.color_mode='RGBA';r.image_settings.color_depth='16';sc.view_settings.view_transform='Raw';sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;s.tmp=tempfile.mkdtemp();s.mats={}
    def put(s,o):s.sc.collection.objects.link(o);return o
    def sky(s,c,k):b=s.sc.world.node_tree.nodes['Background'];b.inputs[0].default_value=(*c,1);b.inputs[1].default_value=k
    def image(s,a,name,data=False):
        """a: rows from the bottom, 0..1"""
        a=np.asarray(a,np.float32);a=a[...,None].repeat(3,-1) if a.ndim==2 else a;h,w=a.shape[:2];i=bpy.data.images.new(name,w,h,float_buffer=True,is_data=data);i.pixels.foreach_set(np.concatenate([a,np.ones((h,w,1),np.float32)],-1).ravel());i.update();return i
    def mesh(s,name,P,F,mat,uv=None,col=None,N=None,shade=True):
        """col: one colour per point, read by a material as 'col'"""
        F=np.asarray(F);P=B(P);me=bpy.data.meshes.new(name);m=len(F)
        if F.shape[1]==4:
            tri=F[:,2]==F[:,3];
            if tri.any():fs=[list(map(int,f[:3])) if t else list(map(int,f)) for f,t in zip(F,tri)];me.from_pydata(P.tolist(),[],fs)
            else:me.vertices.add(len(P));me.vertices.foreach_set('co',P.astype(np.float32).ravel());me.loops.add(m*4);me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel());me.polygons.add(m);me.polygons.foreach_set('loop_start',np.arange(m,dtype=np.int32)*4);me.update(calc_edges=True)
        else:me.vertices.add(len(P));me.vertices.foreach_set('co',P.astype(np.float32).ravel());me.loops.add(m*3);me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel());me.polygons.add(m);me.polygons.foreach_set('loop_start',np.arange(m,dtype=np.int32)*3);me.update(calc_edges=True)
        if shade:me.shade_smooth()
        li=np.zeros(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',li)
        if uv is not None:me.uv_layers.new(name='uv').data.foreach_set('uv',np.asarray(uv,np.float32)[li].ravel())
        if col is not None:a=me.attributes.new('col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([np.asarray(col,np.float32),np.ones((len(P),1),np.float32)],1).ravel())
        o=s.put(bpy.data.objects.new(name,me));me.materials.append(mat);return o
    def hair(s,name,G,R,mat,tint=None):
        """G: hairs x points x 3; R: thickness, same layout or one per point along; tint: one colour per hair"""
        n,k=G.shape[:2];h=bpy.data.hair_curves.new(name);h.add_curves([k]*n);h.attributes['position'].data.foreach_set('vector',B(G).astype(np.float32).ravel());r=np.broadcast_to(R,(n,k)).astype(np.float32).ravel()
        a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',r)
        if tint is not None:a=h.attributes.new('tint','FLOAT_COLOR','CURVE');a.data.foreach_set('color',np.concatenate([np.asarray(tint,np.float32),np.ones((n,1),np.float32)],1).ravel())
        h.materials.append(mat);return s.put(bpy.data.objects.new(name,h))
    # ---------- materials ----------
    def mat(s,name,color=(.5,.5,.5),rough=.6,metal=0,sub=0,radius=(.06,.022,.012),spec=.5,sheen=0,sheenc=(1,1,1),coat=0,tex=None,rtex=None,bump=None,dist=1.,strength=1.,attr=None,alpha=None,emit=None,aniso=0,trans=0):
        m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];i=b.inputs;i['Base Color'].default_value=(*color,1);i['Roughness'].default_value=rough;i['Metallic'].default_value=metal;i['Specular IOR Level'].default_value=spec;i['Coat Weight'].default_value=coat;i['Coat Roughness'].default_value=.15;i['Sheen Weight'].default_value=sheen;i['Sheen Roughness'].default_value=.35;i['Sheen Tint'].default_value=(*sheenc,1);i['Anisotropic'].default_value=aniso;i['Transmission Weight'].default_value=trans
        if sub:i['Subsurface Weight'].default_value=sub;i['Subsurface Radius'].default_value=radius;i['Subsurface Scale'].default_value=1.
        def img(im,out):n=t.nodes.new('ShaderNodeTexImage');n.image=im;n.interpolation='Cubic';return n
        if tex:t.links.new(img(tex,0).outputs[0],i['Base Color'])
        if attr:n=t.nodes.new('ShaderNodeAttribute');n.attribute_name=attr;t.links.new(n.outputs['Color'],i['Base Color'])
        if rtex:t.links.new(img(rtex,0).outputs[0],i['Roughness'])
        if bump is not None:
            n=t.nodes.new('ShaderNodeBump');n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=dist;src=bump(t) if callable(bump) else img(bump,0).outputs[0];t.links.new(src,n.inputs['Height']);t.links.new(n.outputs[0],i['Normal']);
        if alpha:t.links.new(img(alpha,0).outputs[0],i['Alpha'])
        if emit:i['Emission Color'].default_value=(*emit,1);i['Emission Strength'].default_value=1
        return m
    def hairmat(s,name,color=(.1,.05,.03),rough=.3,radial=.35,coat=0.,var=.25,attr=None):
        m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');h=t.nodes.new('ShaderNodeBsdfHairPrincipled');h.parametrization='COLOR';h.inputs['Color'].default_value=(*color,1);h.inputs['Roughness'].default_value=rough;h.inputs['Radial Roughness'].default_value=radial;h.inputs['Coat'].default_value=coat;h.inputs['Random Roughness'].default_value=.2
        if attr:n=t.nodes.new('ShaderNodeAttribute');n.attribute_name=attr;t.links.new(n.outputs['Color'],h.inputs['Color'])
        t.links.new(h.outputs[0],o.inputs[0]);return m
    # ---------- light and camera ----------
    def aim(s,o,at):
        from mathutils import Vector
        o.rotation_euler=(Vector(B(at))-o.location).to_track_quat('-Z','Y').to_euler()
    def area(s,at,to,power,size,color=(1,1,1),h=None):
        l=bpy.data.lights.new('a','AREA');l.energy=power;l.size=size;l.color=color
        if h:l.shape='RECTANGLE';l.size_y=h
        o=s.put(bpy.data.objects.new('a',l));o.location=B(at);s.aim(o,to);o.visible_camera=False;return o
    def camera(s,at,to,height,dist):
        """height: how many dm of the world fit in the picture at distance dist"""
        c=bpy.data.cameras.new('c');c.sensor_fit='VERTICAL';c.sensor_height=24;c.lens=24*dist/height;o=s.put(bpy.data.objects.new('c',c));o.location=B(at);s.aim(o,to);s.sc.camera=o;s.cam=o;return o
    def see(s,P):
        """where points land in the picture: u from the left, v from the bottom"""
        from bpy_extras.object_utils import world_to_camera_view as w;from mathutils import Vector
        bpy.context.view_layer.update();return np.array([list(w(s.sc,s.cam,Vector(p)))[:3] for p in B(np.atleast_2d(P))])
    def shoot(s,border=None,spp=None):
        r=s.sc.render;r.use_border=border is not None;r.use_crop_to_border=False
        if border:r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=border
        if spp:s.sc.cycles.samples=spp
        r.filepath=os.path.join(s.tmp,'x.exr');bpy.ops.render.render(write_still=True);i=bpy.data.images.load(r.filepath,check_existing=False);a=np.zeros(i.size[0]*i.size[1]*4,np.float32);i.pixels.foreach_get(a);a=a.reshape(i.size[1],i.size[0],4)[::-1].copy();bpy.data.images.remove(i);return a
