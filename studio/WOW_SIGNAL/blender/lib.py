import bpy, math, numpy as np, random
from mathutils import Vector, Matrix
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.04
    c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=2; c.volume_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False
    c.sample_clamp_indirect=4
    s.render.use_persistent_data=True; s.render.fps=30
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.render.film_transparent=False
    return s
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,emit=None,es=1,spec=.5,bump=None,noise=None,sheen=0,trans=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Specular IOR Level'].default_value=spec
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    if noise: # (scale, col2, lo, hi)
        t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=noise[0]; t.inputs['Detail'].default_value=8
        tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],t.inputs['Vector'])
        r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=noise[2]; r.color_ramp.elements[1].position=noise[3]
        r.color_ramp.elements[0].color=(*col,1); r.color_ramp.elements[1].color=(*noise[1],1)
        nt.links.new(t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    if bump:
        t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bump[0]; t.inputs['Detail'].default_value=6
        tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],t.inputs['Vector'])
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump[1]; bp.inputs['Distance'].default_value=.05
        nt.links.new(t.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    m['b']=b.name; return m
def bsdf(m): return m.node_tree.nodes[m['b']]
def imgmat(name,path,rough=.6,emit=0,alpha=False,two=False):
    m=mat(name,rough=rough); nt=m.node_tree; i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(path); b=bsdf(m)
    nt.links.new(i.outputs[0],b.inputs['Base Color'])
    if emit: nt.links.new(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    if alpha: nt.links.new(i.outputs[1],b.inputs['Alpha'])
    return m
def mesh(name,v,f,m=None,uv=None,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(map(int,q)) for q in f]); me.update()
    if uv is not None:
        l=me.uv_layers.new(); idx=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',idx); l.data.foreach_set('uv',np.asarray(uv,dtype=np.float32)[idx].ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
CV=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
CF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(name,c,s,m=None,rot=(0,0,0),bevel=0):
    o=mesh(name,[(x*s[0]/2,y*s[1]/2,z*s[2]/2) for x,y,z in CV],CF,m); o.location=c; o.rotation_euler=rot
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3; o.data.polygons.foreach_set('use_smooth',[True]*6)
        w=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def beams(name,segs,m,r=.1):
    "many square beams (p,q[,r]) in one mesh"
    V=[];F=[]
    for s in segs:
        p,q=Vector(s[0]),Vector(s[1]); w=s[2] if len(s)>2 else r; d=q-p
        if d.length<1e-6: continue
        d.normalize(); a=d.cross(Vector((0,0,1)) if abs(d.z)<.95 else Vector((1,0,0))).normalized(); b=d.cross(a); n=len(V)
        for e in (p,q):
            for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)): V.append(e+a*i*w+b*j*w)
        F+= [(n,n+1,n+5,n+4),(n+1,n+2,n+6,n+5),(n+2,n+3,n+7,n+6),(n+3,n,n+4,n+7),(n+3,n+2,n+1,n),(n+4,n+5,n+6,n+7)]
    return mesh(name,V,F,m)
def cyl(name,c,r,h,m=None,n=32,rot=(0,0,0),r2=None):
    r2=r if r2 is None else r2
    V=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),-h/2) for i in range(n)]+[(r2*math.cos(2*math.pi*i/n),r2*math.sin(2*math.pi*i/n),h/2) for i in range(n)]
    F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    o=mesh(name,V,F,m); o.location=c; o.rotation_euler=rot
    o.data.polygons.foreach_set('use_smooth',[True]*n+[False]*2); return o
def light(kind,loc,energy,col=(1,1,1),size=1,rot=None,target=None,spot=None,sizey=None):
    l=bpy.data.lights.new(kind,kind); l.energy=energy; l.color=col
    if kind=='AREA':
        l.size=size
        if sizey: l.shape='RECTANGLE'; l.size_y=sizey
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    if spot: l.spot_size=spot; l.spot_blend=.6
    o=bpy.data.objects.new(kind,l); o.location=loc; bpy.context.scene.collection.objects.link(o)
    if target is not None: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    elif rot: o.rotation_euler=rot
    return o
def world(col=(.01,.015,.03),strength=1,sky=None):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(*col,1); bg.inputs[1].default_value=strength
    if sky:
        t=nt.nodes.new('ShaderNodeTexSky'); t.sun_elevation=math.radians(sky[0]); t.sun_rotation=math.radians(sky[1]); t.sun_disc=False
        for a,v in (('dust_density',3),('aerosol_density',3)):
            if hasattr(t,a): setattr(t,a,v)
        nt.links.new(t.outputs[0],bg.inputs[0])
    return w
def fog(density,col=(1,1,1),aniso=.5,box_=None):
    m=bpy.data.materials.new('fog'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); v=nt.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=density; v.inputs['Color'].default_value=(*col,1); v.inputs['Anisotropy'].default_value=aniso
    nt.links.new(v.outputs[0],o.inputs['Volume']); c,s=box_; b=box('fog',c,s,m); return b
def camera(lens=35,fstop=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_end=8000; c.clip_start=.005; o=bpy.data.objects.new('cam',c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop
    return o
def look(o,loc,tgt,focus=None,roll=0):
    o.location=loc; q=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
    if o.data.dof.use_dof: o.data.dof.focus_distance=focus or (Vector(tgt)-Vector(loc)).length
def ease(t): t=max(0,min(1,t)); return t*t*t*(t*(6*t-15)+10)
def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def render(path,w=1280,h=720,spp=24):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.cycles.samples=spp
    s.render.image_settings.file_format='JPEG' if path.endswith('jpg') else 'PNG'; s.render.image_settings.quality=95; s.render.filepath=path
    bpy.ops.render.render(write_still=True)
def depth(path,w,h):
    "metric depth, sqrt-packed into R (hi) and G (lo) by plates.py: 1/z in linear 16-bit"
    s=bpy.context.scene; m=bpy.data.materials.new('dz'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); c=nt.nodes.new('ShaderNodeCameraData'); d=nt.nodes.new('ShaderNodeMath'); d.operation='DIVIDE'; d.inputs[0].default_value=s.get('near',1.0)
    nt.links.new(c.outputs['View Z Depth'],d.inputs[1]); nt.links.new(d.outputs[0],e.inputs['Color']); nt.links.new(e.outputs[0],o.inputs['Surface'])
    vl=s.view_layers[0]; vl.material_override=m; cy=s.cycles; old=(cy.use_denoising,s.view_settings.view_transform,s.view_settings.look,s.world)
    cy.use_denoising=False; s.view_settings.look='None'; s.view_settings.view_transform='Raw'; s.world=None; dof=s.camera.data.dof.use_dof; s.camera.data.dof.use_dof=False
    s.render.resolution_x=w; s.render.resolution_y=h; cy.samples=4; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='16'; s.render.filepath=path; bpy.ops.render.render(write_still=True)
    s.render.image_settings.color_depth='8'; vl.material_override=None; cy.use_denoising=old[0]; s.view_settings.view_transform=old[1]; s.view_settings.look=old[2]; s.world=old[3]; s.camera.data.dof.use_dof=dof
