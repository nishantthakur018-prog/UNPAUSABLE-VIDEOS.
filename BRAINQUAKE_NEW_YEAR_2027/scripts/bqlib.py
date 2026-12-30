"""Shared toolkit: render setup, materials, camera rig, SDF-sculpted figure with a skinned armature."""
import bpy, sys, os, math, time, json, argparse
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
from scipy.interpolate import PchipInterpolator
import addon_utils
addon_utils.enable('cycles')
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
FONT=os.path.join(ROOT,'assets/fonts/SpaceGrotesk-Bold.ttf')
D=bpy.data
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
MIDNIGHT,NAVY,CYAN,VIOLET,AMBER,ICE=[lin(x) for x in('#080B12','#071321','#35D9E8','#8667FF','#FFB547','#EDF4FA')]

# ---------------------------------------------------------------- setup / render
def setup(name,frames,spp=8):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable('cycles')
    s=bpy.context.scene; s.name=name; s.frame_start=0; s.frame_end=frames-1
    r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=100; r.fps=30
    r.use_persistent_data=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.image_settings.compression=30
    r.use_motion_blur=False
    c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; c.adaptive_min_samples=3; c.use_denoising=True
    c.denoiser='OPENIMAGEDENOISE'; c.denoising_quality='BALANCED'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=1; c.diffuse_bounces=0; c.glossy_bounces=1; c.transmission_bounces=0; c.transparent_max_bounces=12
    c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3; c.sample_clamp_direct=20
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    w=D.worlds.new('World'); s.world=w; w.use_nodes=True; w.cycles.sampling_method='NONE'
    return s
def world(col,strength=1):
    n=bpy.context.scene.world.node_tree.nodes['Background']; n.inputs[0].default_value=(*col,1); n.inputs[1].default_value=strength
def run(scene_id):
    a=argparse.ArgumentParser(); a.add_argument('--frames',default=''); a.add_argument('--list',default=''); a.add_argument('--scale',type=int,default=100)
    a.add_argument('--spp',type=int); a.add_argument('--out',default=''); a.add_argument('--beam',action='store_true'); a.add_argument('--save',action='store_true')
    o=a.parse_args(); flush_keys(); s=bpy.context.scene; s.render.resolution_percentage=o.scale
    if o.spp: s.cycles.samples=o.spp
    if o.save:
        for f in D.fonts:
            if f.filepath and f.filepath!='<builtin>' and not f.packed_file: f.pack()
        p=os.path.join(ROOT,'project',scene_id+'.blend'); bpy.ops.wm.save_as_mainfile(filepath=p,compress=True); print('saved',p)
    if o.beam:                                   # light-shaft layer: soft gradients only, so 30% size is lossless in practice
        for q in s.objects:
            if q.type in('MESH','FONT','LIGHT') and not q.get('beam'): q.hide_render=True
            if q.get('beam'): q.hide_render=False
        s.world.node_tree.nodes['Background'].inputs[1].default_value=0; s.render.resolution_percentage=30; s.cycles.samples=12; s.cycles.use_denoising=False; s.render.image_settings.color_depth='16'; scene_id+='_beam'
    else:
        for q in s.objects:
            if q.get('beam'): q.hide_render=True
    fs=[int(x) for x in o.list.split(',')] if o.list else []
    if o.frames: x,y=map(int,o.frames.split(':')); fs=list(range(x,y))
    if not fs: return
    out=o.out or os.path.join('/tmp/bq',scene_id); os.makedirs(out,exist_ok=True)
    for f in fs:
        p=f'{out}/{f:04d}.png'
        if o.frames and os.path.exists(p) and os.path.getsize(p)>1000: continue
        t=time.time(); s.frame_set(f); s.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p)
        print('FRAME',f,round(time.time()-t,1),flush=True)

# ---------------------------------------------------------------- materials
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,emit=None,es=1,bump=0,bscale=40,var=0,coat=0,sheen=0,detail=4):
    m=D.materials.new(name); m.use_nodes=True; t=m.node_tree; n=t.nodes; b=n['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Sheen Weight'].default_value=sheen
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    if bump or var:
        tc=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=bscale; no.inputs['Detail'].default_value=detail
        t.links.new(tc.outputs['Object'],no.inputs['Vector'])
        if bump:
            bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02
            t.links.new(no.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
        if var:
            mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7
            mr.inputs[3].default_value=max(.03,rough-var); mr.inputs[4].default_value=min(1,rough+var)
            t.links.new(no.outputs[0],mr.inputs[0]); t.links.new(mr.outputs[0],b.inputs['Roughness'])
    m.cycles.emission_sampling='NONE'
    return m
def emis(name,col,strength,sample=False):
    m=D.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear()
    e=t.nodes.new('ShaderNodeEmission'); e.name='E'; e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=strength
    o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); m.cycles.emission_sampling='FRONT' if sample else 'NONE'
    return m
def beam_mat(name,col,strength,zpow=1.5,edge=2.2):
    """noise-free fake light shaft: additive emission, fades down the cone and towards its silhouette (object z 0..1)"""
    m=D.materials.new(name); m.use_nodes=True; t=m.node_tree; n=t.nodes; L=t.links; n.clear()
    tc=n.new('ShaderNodeTexCoord'); sep=n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sep.inputs[0])
    pz=n.new('ShaderNodeMath'); pz.operation='POWER'; pz.use_clamp=True; L.new(sep.outputs[2],pz.inputs[0]); pz.inputs[1].default_value=zpow
    geo=n.new('ShaderNodeNewGeometry'); dt=n.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L.new(geo.outputs['Normal'],dt.inputs[0]); L.new(geo.outputs['Incoming'],dt.inputs[1])
    ab=n.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; L.new(dt.outputs['Value'],ab.inputs[0])
    pw=n.new('ShaderNodeMath'); pw.operation='POWER'; L.new(ab.outputs[0],pw.inputs[0]); pw.inputs[1].default_value=edge
    mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(pw.outputs[0],mu.inputs[0]); L.new(pz.outputs[0],mu.inputs[1])
    st=n.new('ShaderNodeMath'); st.operation='MULTIPLY'; st.name='STR'; L.new(mu.outputs[0],st.inputs[0]); st.inputs[1].default_value=strength
    e=n.new('ShaderNodeEmission'); e.name='E'; e.inputs[0].default_value=(*col,1); L.new(st.outputs[0],e.inputs[1])
    tr=n.new('ShaderNodeBsdfTransparent'); ad=n.new('ShaderNodeAddShader'); L.new(e.outputs[0],ad.inputs[0]); L.new(tr.outputs[0],ad.inputs[1])
    o=n.new('ShaderNodeOutputMaterial'); L.new(ad.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'
    return m

# ---------------------------------------------------------------- geometry
def link(o,m=None,parent=None):
    bpy.context.scene.collection.objects.link(o)
    if m: o.data.materials.append(m)
    if parent: o.parent=parent
    return o
def empty(name,loc=(0,0,0),rot=(0,0,0),parent=None):
    o=D.objects.new(name,None); o.location=loc; o.rotation_euler=rot; return link(o,None,parent)
def mesh(name,v,f,m=None,smooth=False,parent=None):
    me=D.meshes.new(name); me.from_pydata([tuple(map(float,x)) for x in v],[],[tuple(map(int,x)) for x in f]); me.update()
    if smooth: me.shade_smooth()
    return link(D.objects.new(name,me),m,parent)
def box(name,size,loc=(0,0,0),m=None,bev=.01,rot=(0,0,0),parent=None,seg=2):
    x,y,z=[q/2 for q in size]; v=[(a,b,c) for a in(-x,x) for b in(-y,y) for c in(-z,z)]
    o=mesh(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False,parent); o.location=loc; o.rotation_euler=rot
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(size)*.45); b.segments=seg; o.data.shade_smooth(); o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def lathe(name,prof,m=None,seg=64,loc=(0,0,0),rot=(0,0,0),parent=None,smooth=True,flat=False):
    v=[];f=[];n=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in prof: v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(seg):
        j=(i+1)%seg
        for k in range(n-1): f.append((i*n+k,j*n+k,j*n+k+1,i*n+k+1))
    o=mesh(name,v,f,m,smooth,parent); o.location=loc; o.rotation_euler=rot
    if smooth and not flat: 
        e=o.modifiers.new('es','EDGE_SPLIT'); e.split_angle=math.radians(40)
    return o
def cyl(name,r,h,loc=(0,0,0),m=None,rot=(0,0,0),parent=None,seg=40,r2=None,bev=.0):
    r2=r if r2 is None else r2; b=min(bev,r*.4,h*.4)
    p=[(0,-h/2),(r-b,-h/2)]+([(r,-h/2+b)] if b else [])+([(r2,h/2-b)] if b else [])+[(r2-b,h/2),(0,h/2)]
    return lathe(name,p,m,seg,loc,rot,parent)
def rod(name,a,b,r,m=None,parent=None,r2=None,seg=20):
    a,b=Vector(a),Vector(b); d=b-a; o=cyl(name,r,d.length,(a+b)/2,m,(0,0,0),parent,seg,r2); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
def ball(name,r,loc=(0,0,0),m=None,parent=None,scale=(1,1,1),seg=32):
    p=[(r*math.sin(math.pi*i/seg*1.0),-r*math.cos(math.pi*i/seg)) for i in range(seg+1)]
    o=lathe(name,p,m,seg*2,loc,(0,0,0),parent,flat=True); o.scale=scale; return o
def torus(name,R,r,loc=(0,0,0),m=None,rot=(0,0,0),parent=None,a=48,b=16):
    return lathe(name,[(R+r*math.cos(2*math.pi*i/b),r*math.sin(2*math.pi*i/b)) for i in range(b+1)],m,a,loc,rot,parent,flat=True)
def text3d(body,size,loc,m,rot=(math.pi/2,0,0),extrude=.02,spacing=1.05,parent=None):
    c=D.curves.new(body,'FONT'); c.body=body; c.size=size; c.font=D.fonts.load(FONT,check_existing=True); c.extrude=extrude; c.bevel_depth=extrude*.15
    c.align_x='CENTER'; c.align_y='CENTER'; c.space_character=spacing; o=D.objects.new(body,c); o.location=loc; o.rotation_euler=rot; return link(o,m,parent)
def light(kind,name,loc,energy,col=(1,1,1),size=.3,target=None,parent=None,**k):
    l=D.lights.new(name,kind); l.energy=energy; l.color=col
    if kind=='AREA': l.shape='RECTANGLE'; l.size=size if not isinstance(size,tuple) else size[0]; l.size_y=size if not isinstance(size,tuple) else size[1]
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    if kind=='SPOT': l.spot_size=math.radians(k.get('angle',50)); l.spot_blend=k.get('blend',.6)
    o=D.objects.new(name,l); o.location=loc
    if target is not None: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera=False
    return link(o,None,parent)
def fbm(x,y,oct=5,seed=0):
    r=np.random.RandomState(seed); out=np.zeros_like(x); a=1.
    for i in range(oct):
        for _ in range(3):
            t=r.rand()*6.283; p=r.rand()*6.283; k=2**i; out+=a/3*np.sin(k*(x*math.cos(t)+y*math.sin(t))+p+.8*np.sin(k*.7*(y*math.cos(t)-x*math.sin(t))+p*2))
        a*=.48
    return out
def grid(name,xs,ys,zf,m,smooth=True):
    X,Y=np.meshgrid(xs,ys); Z=zf(X,Y); v=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1); w=len(xs); h=len(ys)
    i=(np.arange(h-1)[:,None]*w+np.arange(w-1)).ravel(); f=np.stack([i,i+1,i+w+1,i+w],1)
    return mesh(name,v,f,m,smooth)

# ---------------------------------------------------------------- animation
def curve(keys):
    """{frame:value or tuple} -> smooth function (monotone cubic, eased at both ends)"""
    k=sorted(keys); v=np.array([np.atleast_1d(keys[q]) for q in k],float)
    if len(k)==1: return lambda f:(v[0] if v.shape[1]>1 else v[0][0])
    kk=[k[0]-30,*k,k[-1]+30]; vv=np.vstack([v[0],v,v[-1]]); p=PchipInterpolator(kk,vv)
    def g(f):
        r=p(min(max(f,k[0]),k[-1])); return r if v.shape[1]>1 else float(r[0])
    return g
KEYS={}
def put(owner,path,val,f,index=-1):
    k=(owner.id_data.as_pointer(),owner.path_from_id(path)); e=KEYS.setdefault(k,(owner,path,index,[],[])); e[3].append(f); e[4].append(np.atleast_1d(np.array(val,float)))
def flush_keys():
    """bulk-write every buffered key as linear f-curves (keyframe_insert per frame is far too slow)"""
    for (_,dp),(owner,path,index,fs,vs) in KEYS.items():
        V=np.array(vs); fs=np.array(fs,float); owner.keyframe_insert(path,index=index,frame=int(fs[0])); ad=owner.id_data.animation_data; act=ad.action
        bag=act.layers[0].strips[0].channelbag(ad.action_slot); fc={c.array_index:c for c in bag.fcurves if c.data_path==dp}
        for i in range(V.shape[1]):
            c=fc[index if index>=0 else i]; n=len(fs); c.keyframe_points.add(n-len(c.keyframe_points)); co=np.empty(2*n); co[::2]=fs; co[1::2]=V[:,i]; c.keyframe_points.foreach_set('co',co)
            for q in c.keyframe_points: q.interpolation='LINEAR'
            c.update()
    KEYS.clear()
def bake(owner,path,fn,frames,index=-1,step=1):
    for f in list(range(frames[0],frames[1],step))+[frames[1]]:
        put(owner,path,fn(f),f,index)
def bake_input(m,node,idx,fn,frames,step=2):
    s=m.node_tree.nodes[node].inputs[idx]; bake(s,'default_value',fn,frames,step=step)
def camera(spec,frames,name='Cam'):
    """spec: list of dict(f,pos,look,lens,focus(point or None),fstop,why). Writes keyframes + a camera sheet for the project docs."""
    c=D.cameras.new(name); o=link(D.objects.new(name,c)); bpy.context.scene.camera=o; c.sensor_fit='HORIZONTAL'; c.sensor_width=36; c.clip_start=.02; c.clip_end=5000
    P=curve({k['f']:k['pos'] for k in spec}); T=curve({k['f']:k['look'] for k in spec}); Ln=curve({k['f']:k['lens'] for k in spec})
    Fo=curve({k['f']:k.get('focus',k['look']) for k in spec}); Fs=curve({k['f']:k.get('fstop',8.) for k in spec}); c.dof.use_dof=True
    o.rotation_mode='QUATERNION'; q0=None; rows=[]
    for f in range(frames[0],frames[1]+1):
        p,t=Vector(P(f)),Vector(T(f)); q=(t-p).to_track_quat('-Z','Y')
        if q0 and q0.dot(q)<0: q.negate()
        q0=q; fd=(Vector(Fo(f))-p).dot((t-p).normalized())
        put(o,'location',p,f); put(o,'rotation_quaternion',q,f); put(c,'lens',Ln(f),f); put(c.dof,'focus_distance',fd,f); put(c.dof,'aperture_fstop',Fs(f),f)
        for k in spec:
            if k['f']==f: rows.append(dict(frame=f,position=[round(x,3) for x in p],rotation_deg=[round(math.degrees(x),1) for x in q.to_euler()],lens_mm=round(Ln(f),1),focus_m=round(fd,2),fstop=round(Fs(f),2),easing='monotone cubic, eased ends',purpose=k.get('why','')))
    d=os.path.join(ROOT,'qa/camera_sheets'); os.makedirs(d,exist_ok=True); json.dump(rows,open(f'{d}/{bpy.context.scene.name}.json','w'),indent=1)
    return o

# ---------------------------------------------------------------- figure
J=dict(hip=(0,0,.95),chest=(0,.005,1.2),neck=(0,.015,1.475),head=(0,0,1.575),top=(0,0,1.79))
for s,n in((1,'L'),(-1,'R')):
    J.update({'th'+n:(s*.095,0,.93),'kn'+n:(s*.1,-.015,.505),'an'+n:(s*.1,.02,.085),'to'+n:(s*.112,-.16,.03),
              'sh'+n:(s*.175,.01,1.425),'el'+n:(s*.30,.025,1.165),'wr'+n:(s*.40,-.005,.935),'fi'+n:(s*.465,-.03,.77)})
J={k:np.array(v,float) for k,v in J.items()}
BONES=[('hips','hip','chest',None,.15),('chest','chest','neck','hips',.16),('neck','neck','head','chest',.055),('head','head','top','neck',.10)]
for n in'LR': BONES+=[('thigh'+n,'th'+n,'kn'+n,'hips',.085),('shin'+n,'kn'+n,'an'+n,'thigh'+n,.06),('foot'+n,'an'+n,'to'+n,'shin'+n,.05),
                      ('upper'+n,'sh'+n,'el'+n,'chest',.06),('fore'+n,'el'+n,'wr'+n,'upper'+n,.045),('hand'+n,'wr'+n,'fi'+n,'fore'+n,.045)]
def _cone(P,a,b,r1,r2,sq=(1,1,1)):
    sq=np.array(sq); P=P/sq; a=np.array(a)/sq; b=np.array(b)/sq; ab=b-a; t=np.clip(((P-a)@ab)/(ab@ab),0,1)
    return (np.linalg.norm(P-(a+t[...,None]*ab),axis=-1)-(r1+(r2-r1)*t))*sq.min()
def _ell(P,c,r): 
    r=np.array(r); k=np.linalg.norm((P-np.array(c))/r,axis=-1); return (k-1)*r.min()
def _su(k,*d):
    o=d[0]
    for e in d[1:]: h=np.clip(.5+.5*(e-o)/k,0,1); o=e*(1-h)+o*h-k*h*(1-h)
    return o
def _sculpt(name,fn,lo,hi,h,m):
    from skimage.measure import marching_cubes
    ax=[np.arange(lo[i],hi[i]+h,h) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); V=fn(G)
    v,f,_,_=marching_cubes(V,0,spacing=(h,)*3); v+=np.array(lo); o=mesh(name,v,f[:,::-1],m,True); return o,v
def figure(name,cloth,trouser,skin,hair,shoe,face=None):
    A=D.armatures.new(name+'_rig'); rig=link(D.objects.new(name+'_rig',A)); bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='EDIT')
    for b,h,t,p,_ in BONES:
        e=A.edit_bones.new(b); e.head=J[h]; e.tail=J[t]; e.parent=A.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT')
    def jacket(P):
        t=_cone(P,(0,.005,.86),(0,.0,1.30),.172,.178,(1,.70,1)); sh=_cone(P,(-.118,.012,1.402),(.118,.012,1.402),.070,.070); up=_cone(P,(0,.012,1.40),(0,.012,1.47),.115,.07,(1,.8,1))
        d=_su(.07,t,sh,up)
        for n in'LR': d=_su(.045,d,_su(.02,_cone(P,J['sh'+n],J['el'+n],.066,.054),_cone(P,J['el'+n],J['wr'+n]+(J['el'+n]-J['wr'+n])*.02,.055,.043)))
        col=_cone(P,(0,.012,1.462),(0,.004,1.508),.071,.066,(1,.98,1)); inner=_cone(P,(0,.006,1.47),(0,-.004,1.60),.057,.057)
        d=_su(.018,d,col); d=np.maximum(d,-inner); d=np.maximum(d,.825-P[...,2])
        # cloth folds at elbows, waist and hem
        fold=.0022*np.sin(P[...,2]*95+P[...,0]*38+4*np.sin(P[...,1]*22+P[...,2]*9))*np.exp(-((P[...,2]-1.02)/.17)**2)+.0011*np.sin(P[...,2]*120+P[...,1]*60+P[...,0]*45)*(np.abs(P[...,0])>.2)
        return d+fold
    def pants(P):
        d=_cone(P,(-.05,.005,.93),(.05,.005,.93),.118,.118,(1,.88,1))
        for n in'LR': d=_su(.035,d,_su(.02,_cone(P,J['th'+n],J['kn'+n],.092,.068),_cone(P,J['kn'+n],J['an'+n]+[0,0,.02],.068,.056)))
        d=np.maximum(d,.075-P[...,2]); return d+.0014*np.sin(P[...,2]*120+P[...,1]*50+P[...,0]*30)*(np.exp(-((P[...,2]-.5)/.09)**2)+np.exp(-((P[...,2]-.13)/.05)**2))
    def headf(P):
        d=_su(.07,_ell(P,(0,.008,1.678),(.077,.098,.108)),_ell(P,(0,-.036,1.60),(.055,.060,.066)))
        return _su(.03,d,_cone(P,(0,.02,1.44),(0,.008,1.60),.054,.05))          # smooth, deliberately faceless
    def hoodf(P):
        o=_su(.06,_ell(P,(0,.026,1.675),(.104,.136,.138)),_cone(P,(0,.030,1.49),(0,.040,1.60),.105,.098,(1,.95,1))); i=_su(.05,_ell(P,(0,.010,1.672),(.094,.128,.122)),_cone(P,(0,.012,1.45),(0,.012,1.60),.078,.088))
        front=_ell(P,(0,-.145,1.655),(.074,.125,.108)); d=np.maximum(o,-i); d=-_su(.012,-d,front); d=np.maximum(d,1.462-P[...,2]-.25*np.clip(P[...,1],-.1,.1))
        return d+.0022*np.sin(P[...,2]*75+P[...,1]*45+2*np.sin(P[...,0]*30))*np.clip((1.70-P[...,2])/.1,0,1)
    def hands(P):
        o=None
        for n,s in(('L',1),('R',-1)):
            w,e=J['wr'+n],J['fi'+n]; ax=(e-w)/np.linalg.norm(e-w); fr=np.array([0,-1.,0]); fr-=ax*(fr@ax); fr/=np.linalg.norm(fr)
            d=_su(.02,_cone(P,w-ax*.05,w+ax*.02,.028,.028),_cone(P,w+ax*.045-fr*.014,w+ax*.045+fr*.016,.026,.026),_cone(P,w+ax*.075-fr*.022,w+ax*.075+fr*.022,.019,.018))
            for i in range(4):
                b=w+ax*.085+fr*(.026-.0175*i); L=[.066,.074,.07,.056][i]; inw=np.array([-s,0,0])*.022; d=_su(.007,d,_su(.004,_cone(P,b,b+ax*L*.55,.0092,.0085),_cone(P,b+ax*L*.55,b+ax*L+inw,.0085,.007)))
            d=_su(.012,d,_cone(P,w+ax*.03+fr*.026,w+ax*.075+fr*.052+np.array([-s,0,0])*.012,.0125,.0095)); o=d if o is None else np.minimum(o,d)
        return o
    def shoes(P):
        o=None
        for n in'LR':
            a,t=J['an'+n],J['to'+n]; x=t[0]; d=_su(.03,_cone(P,(x,.045,.05),(x,-.12,.04),.044,.040,(1,1,.95)),_cone(P,a+[0,0,.05],a+[0,.0,-.02],.047,.046)); d=np.maximum(d,.012-P[...,2])
            sole=_cone(P,(x,.045,.012),(x,-.125,.012),.050,.047,(1,1,.45)); d=np.minimum(d,np.maximum(sole,-P[...,2])); o=d if o is None else np.minimum(o,d)
        return o
    parts=[]
    for nm,fn,lo,hi,h,m in(('jacket',jacket,(-.5,-.2,.80),(.5,.2,1.55),.0075,cloth),('pants',pants,(-.24,-.17,.05),(.24,.18,1.06),.0075,trouser),('head',headf,(-.11,-.14,1.43),(.11,.14,1.82),.005,face or skin),
                         ('hood',hoodf,(-.13,-.16,1.42),(.13,.19,1.84),.005,cloth),('hands',hands,(-.52,-.13,.7),(.52,.09,1.0),.0045,skin),('shoes',shoes,(-.19,-.2,-.01),(.19,.12,.16),.006,shoe)):
        o,v=_sculpt(f'{name}_{nm}',fn,lo,hi,h,m); o.parent=rig; W=np.zeros((len(v),len(BONES)))
        for i,(b,hh,tt,p,r) in enumerate(BONES):
            a,c=J[hh],J[tt]; ab=c-a; t=np.clip(((v-a)@ab)/(ab@ab),0,1); W[:,i]=(np.maximum(np.linalg.norm(v-(a+t[:,None]*ab),axis=1),.004)/r)**-5.
        idx={b[0]:i for i,b in enumerate(BONES)}
        for i,b in enumerate(BONES):                         # no cross-body leakage
            if b[0][-1]=='L': W[v[:,0]<-.03,i]=0
            if b[0][-1]=='R': W[v[:,0]>.03,i]=0
        only=dict(head=['head','neck','chest'],hood=['head','neck','chest'],hands=['handL','handR','foreL','foreR'],shoes=['footL','footR'],pants=['hips','thighL','thighR','shinL','shinR'],jacket=['hips','chest','upperL','upperR','foreL','foreR'])[nm]
        for b,i in idx.items():
            if b not in only: W[:,i]=0
        if nm in('head','hood'): W[v[:,2]>1.60]=0; W[v[:,2]>1.60,idx['head']]=1
        W/=W.sum(1,keepdims=True)+1e-12
        for b,i in idx.items():
            nz=np.where(W[:,i]>.004)[0]
            if len(nz):
                g=o.vertex_groups.new(name=b)
                q=np.round(W[nz,i],2)
                for val in np.unique(q): g.add([int(x) for x in nz[q==val]],float(val),'REPLACE')
        mo=o.modifiers.new('rig','ARMATURE'); mo.object=rig; mo.use_deform_preserve_volume=True
        sm=o.modifiers.new('relax','CORRECTIVE_SMOOTH') if False else o.modifiers.new('sm','SMOOTH'); sm.iterations=2 if nm in('jacket','pants') else 1; sm.factor=.5
        parts.append(o)
    rig['parts']=[p.name for p in parts]; return rig
def rx(d): return Quaternion((1,0,0),math.radians(d))
def rz(d): return Quaternion((0,0,1),math.radians(d))
def ik(a,t,l1,l2,pole):
    a,t=np.array(a,float),np.array(t,float); d=t-a; L=np.linalg.norm(d); u=d/L; L=min(L,(l1+l2)*.9995); x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-x*x,0)); p=np.array(pole,float); p-=u*(p@u); p/=np.linalg.norm(p)
    return a+u*x+p*h, a+u*L
_len=lambda a,b:float(np.linalg.norm(J[a]-J[b]))
def pose(rig,f,hip,hiprot=0,chest=0,neck=0,head=0,yaw=0,ank=None,foot=(0,0),wrist=None,arm=None,knee_out=.12,hand_dir=None,breathe=0):
    """All in figure space (faces -Y). hip: xyz of hip joint. pitches in degrees, +forward. ank/wrist: {'L':xyz,'R':xyz} IK targets. arm: {'L':(shoulder pitch, elbow bend)}"""
    Q={}; Q['hips']=rx(hiprot); Q['chest']=rx(chest); Q['neck']=rx(neck)@rz(yaw*.35); Q['head']=rx(head)@rz(yaw)
    hp=Vector(hip); H=Vector(J['hip']); jt=lambda k,q,base,b0:Vector(base)+q@(Vector(J[k])-Vector(J[b0]))
    cb=jt('chest',Q['hips'],hp,'hip')
    for i,n in enumerate('LR'):
        s=1 if n=='L' else -1; h=jt('th'+n,Q['hips'],hp,'hip'); k,a=ik(h,ank[n],_len('th'+n,'kn'+n),_len('kn'+n,'an'+n),(s*knee_out,-1,0))
        def rd(b,a0,b0,v): return (Vector(J[b0])-Vector(J[a0])).rotation_difference(Vector(v))
        Q['thigh'+n]=rd(0,'th'+n,'kn'+n,k-np.array(h)); Q['shin'+n]=rd(0,'kn'+n,'an'+n,a-k); Q['foot'+n]=rx(foot[i])
        sh=jt('sh'+n,Q['chest'],cb,'chest')
        if wrist:
            e,w=ik(sh,wrist[n],_len('sh'+n,'el'+n),_len('el'+n,'wr'+n),(s*.55,.8,-.25)); Q['upper'+n]=rd(0,'sh'+n,'el'+n,e-np.array(sh)); Q['fore'+n]=rd(0,'el'+n,'wr'+n,w-e)
            Q['hand'+n]=rd(0,'wr'+n,'fi'+n,hand_dir[n]) if hand_dir else Q['fore'+n]
        else:
            p,b=arm[n]; p,b=math.radians(p),math.radians(b); u=Vector((s*.13,-math.sin(p),-math.cos(p))); w=Vector((s*.03,-math.sin(p+b),-math.cos(p+b))); Q['upper'+n]=rd(0,'sh'+n,'el'+n,u); Q['fore'+n]=rd(0,'el'+n,'wr'+n,w); Q['hand'+n]=rd(0,'wr'+n,'fi'+n,w+Vector((0,0,-.25)))
    for b,_,_,p,_ in BONES:
        pb=rig.pose.bones[b]; R=pb.bone.matrix_local.to_quaternion(); pb.rotation_mode='QUATERNION'; q=R.inverted()@((Q[p].inverted() if p else Quaternion())@Q[b])@R
        old=_LQ.get((rig.name,b))
        if old is not None and old.dot(q)<0: q.negate()
        _LQ[(rig.name,b)]=q; put(pb,'rotation_quaternion',q,f)
        if b=='hips': put(pb,'location',R.inverted()@(hp-H),f)
        if b=='chest': put(pb,'scale',(1+breathe,1,1+breathe*1.6),f)
_LQ={}
def figure_mats(tag=''):
    return dict(cloth=mat('cloth'+tag,(.017,.021,.032),.88,bump=.35,bscale=260,sheen=.12,detail=2),trouser=mat('trouser'+tag,(.014,.017,.026),.8,bump=.3,bscale=300,sheen=.08,detail=2),
                skin=mat('skin'+tag,(.30,.19,.14),.52),face=mat('face in shadow'+tag,(.055,.040,.036),.6),hair=mat('hair'+tag,(.012,.010,.010),.62,bump=.25,bscale=160),shoe=mat('shoe'+tag,(.02,.021,.026),.4))
SEAT=.455
def sit_pose(rig,f,lean=6,head=8,yaw=0,breathe=0,up=0):
    """seated: hands resting on thighs. up 0..1 blends sit -> stand with planted feet"""
    e=up; lean_mid=34*math.sin(math.pi*min(1,e*1.15))**1.3 if e>0 else 0
    z=np.interp(e,[0,.18,.35,.6,.85,1],[SEAT+.10,SEAT+.105,.62,.80,.925,.945]); y=np.interp(e,[0,.18,.35,.6,1],[.10,.05,-.08,-.24,-.32])
    c=lean*(1-e)+lean_mid; sc=lambda a,b:a*(1-e)+b*e
    ank={'L':(.13,-.30,.085),'R':(-.13,-.325,.085)}
    wr={}; hd={}
    for n,s in(('L',1),('R',-1)):
        a=np.array([s*.125,-.21,SEAT+.215]); b=np.array([s*.255,y+.0,z-.03]); u=np.clip((e-.12)/.75,0,1); u=u*u*(3-2*u); wr[n]=a*(1-u)+b*u+np.array([s*.03,-.04,0])*math.sin(math.pi*u); hd[n]=tuple(np.array([-s*.05,-1,-.33])*(1-u)+np.array([s*.05,-.12,-1])*u)
    pose(rig,f,(0,y,z),hiprot=sc(-6,0)+lean_mid*.8,chest=c+breathe*40,neck=sc(8,4)+lean_mid*.4,head=sc(head+9,9)+lean_mid*.15,yaw=yaw*(1-e),ank=ank,wrist=wr,hand_dir=hd,breathe=breathe)
def chair(name,loc,rotz,wood,seatm):
    r=empty(name,loc,(0,0,rotz)); w=.44; d=.43
    for s in(1,-1):
        rod(name+'fl',(s*.215,-.215,0),(s*.19,-.19,SEAT-.02),.013,wood,r,.019); rod(name+'bl',(s*.205,.25,0),(s*.185,.19,SEAT),.013,wood,r,.019); rod(name+'bp',(s*.185,.19,SEAT-.01),(s*.175,.285,.90),.019,wood,r,.013)
        rod(name+'sr',(s*.2,-.19,.2),(s*.193,.215,.22),.009,wood,r)
    rod(name+'cr',(-.195,0,.21),(.195,0,.21),.009,wood,r)
    box(name+'ap',(w-.03,d-.03,.045),(0,0,SEAT-.045),wood,.012,parent=r); box(name+'st',(w+.02,d+.02,.035),(0,0,SEAT-.012),seatm,.017,parent=r,seg=4)
    for z,h in((.86,.075),(.70,.04),(.60,.04)):
        y=.19+(z-SEAT)*.213; v=[];f=[];N=14
        for i in range(N+1):
            x=-.178+.356*i/N; b=.028*(1-(x/.178)**2)
            for dy,dz in((-.008,-h/2),(.008,-h/2),(.008,h/2),(-.008,h/2)): v.append((x,y+b+dy+dz*.21,z+dz))
        for i in range(N):
            for k in range(4): f.append((i*4+k,i*4+(k+1)%4,i*4+4+(k+1)%4,i*4+4+k))
        f+= [(3,2,1,0),(N*4,N*4+1,N*4+2,N*4+3)]; o=mesh(name+'slat',v,f,wood,False,r); b=o.modifiers.new('b','BEVEL'); b.width=.004; b.segments=2; b.limit_method='ANGLE'; o.data.shade_smooth(); o.modifiers.new('w','WEIGHTED_NORMAL')
    return r
