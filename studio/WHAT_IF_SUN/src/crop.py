"""Young crops, close. crop.py <out> [spp] [width]; ONLY=sun,sky,night. night = no Sun, leaves hang and lose their green."""
import bpy,math,random,os,sys;from mathutils import Vector as V
OUT,SPP,RX=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;D=bpy.data
def mat(n,c1,c2,sc,rough,trans=0,uv=False):
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;N,L=t.nodes,t.links;b=N['Principled BSDF'];nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=sc;nz.inputs['Detail'].default_value=9;g=N.new('ShaderNodeNewGeometry');L.new(g.outputs['Position'],nz.inputs['Vector']);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.7;r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1);L.new(nz.outputs[0],r.inputs[0]);col=r.outputs[0]
    if uv:
        u=N.new('ShaderNodeUVMap');sp=N.new('ShaderNodeSeparateXYZ');L.new(u.outputs[0],sp.inputs[0]);w=N.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=5;L.new(u.outputs[0],w.inputs[0]);q=N.new('ShaderNodeMath');q.operation='SUBTRACT';q.inputs[1].default_value=.5;L.new(sp.outputs[0],q.inputs[0]);a=N.new('ShaderNodeMath');a.operation='ABSOLUTE';L.new(q.outputs[0],a.inputs[0]);l=N.new('ShaderNodeMapRange');l.inputs[1].default_value=0;l.inputs[2].default_value=.07;l.inputs[3].default_value=.55;l.inputs[4].default_value=0;L.new(a.outputs[0],l.inputs[0]);mx=N.new('ShaderNodeMixRGB');L.new(l.outputs[0],mx.inputs[0]);L.new(col,mx.inputs[1]);mx.inputs[2].default_value=(c2[0]*2.2,c2[1]*1.6,c2[2]*2.2,1);L.new(mx.outputs[0],b.inputs['Base Color']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.25;bp.inputs['Distance'].default_value=.002;L.new(w.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
        tr=N.new('ShaderNodeBsdfTranslucent');L.new(mx.outputs[0],tr.inputs[0]);ms=N.new('ShaderNodeMixShader');ms.inputs[0].default_value=trans;L.new(b.outputs[0],ms.inputs[1]);L.new(tr.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],N['Material Output'].inputs[0])
    else:
        L.new(col,b.inputs['Base Color']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=1;bp.inputs['Distance'].default_value=.03;L.new(nz.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough;return m
soil=mat('soil',(.018,.011,.007),(.085,.052,.03),14,.95);G1=mat('green',(.035,.12,.012),(.10,.27,.03),9,.42,.45,True);G2=mat('dry',(.07,.075,.02),(.22,.17,.06),12,.7,.25,True)
def plant(k,wilt):
    r=random.Random(k);vs,fs,uv=[],[],[];n=r.randint(7,9)
    for l in range(n):
        a=l*2.6+r.uniform(-.3,.3);z0=.03+.045*l;ln=r.uniform(.30,.44)*(1-.35*abs(l/n-.45));wd=ln*.075;up=r.uniform(1.05,1.35)-.05*(n-l);cur=(1.7+.25*r.random())+(1.9+.5*r.random())*wilt;p=V((0,0,z0));seg=14;b=len(vs);tw=r.uniform(-.5,.5)*(1+wilt)
        for s in range(seg+1):
            q=s/seg;ang=up-cur*q**1.25;w=wd*(math.sin(min(1,q*1.15+.12)*math.pi*.93)**.7 if q<.98 else .02);sd=V((-math.sin(a+tw*q),math.cos(a+tw*q),0));nrm=.35*w;rip=.12*w*math.sin(q*22+l)
            for u in(-1,0,1):vs.append(p+sd*w*u+V((0,0,(nrm if u else 0)+(rip*u))));
            p=p+V((math.cos(a)*math.cos(ang),math.sin(a)*math.cos(ang),math.sin(ang)))*ln/seg
        for s in range(seg):
            for u in(0,1):i=b+s*3+u;fs.append((i,i+1,i+4,i+3));uv+=[(u/2,s/seg),((u+1)/2,s/seg),((u+1)/2,(s+1)/seg),(u/2,(s+1)/seg)]
    m=D.meshes.new('p');m.from_pydata(vs,[],fs);U=m.uv_layers.new();U.data.foreach_set('uv',[c for q in uv for c in q]);m.polygons.foreach_set('use_smooth',[True]*len(fs));m.materials.append(G2 if wilt else G1);return m
PM={w:[plant(i,w) for i in range(7)] for w in(0,1)};R=random.Random(2);obs=[]
for row in range(-14,15):
    y=.62
    while y<22:
        o=D.objects.new('p',PM[0][0]);k=R.randrange(7);o['k']=k;o.location=(row*.42+R.uniform(-.03,.03),y,.03);o.rotation_euler=(0,0,R.uniform(0,6.28));o.scale=(R.uniform(.85,1.15),)*3;S.collection.objects.link(o);obs.append(o);y+=.27*R.uniform(.85,1.15)
import numpy as np;n=420;xs=np.linspace(-8,8,n);ys=np.linspace(-1,24,n);X,Y=np.meshgrid(xs,ys);rr=np.random.default_rng(1);Z=.05*np.cos(X/.42*2*np.pi)+rr.normal(0,.009,X.shape);ix=np.arange(n*n).reshape(n,n);me=D.meshes.new('g');me.from_pydata(np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),[],np.stack([ix[:-1,:-1],ix[:-1,1:],ix[1:,1:],ix[1:,:-1]],-1).reshape(-1,4).tolist());me.materials.append(soil);S.collection.objects.link(D.objects.new('g',me))
cd=D.cameras.new('c');cam=D.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cam.location=(.21,-.42,.62);cam.rotation_euler=(math.radians(76),0,0);cd.sensor_fit='HORIZONTAL';cd.lens=34;cd.clip_start=.02;cd.dof.use_dof=True;cd.dof.focus_distance=1.15;cd.dof.aperture_fstop=3.2
SUN=V((.35,1,.42)).normalized();sl=D.lights.new('s','SUN');sl.angle=.0093;sl.color=(1,.80,.52);so=D.objects.new('s',sl);so.rotation_euler=(-SUN).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(so);w=D.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background']
S.render.engine='CYCLES';c=S.cycles;c.samples=SPP;c.use_denoising=True;c.max_bounces=5;S.render.film_transparent=True;S.render.resolution_x=RX;S.render.resolution_y=RX*16//9;S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('TH',2));S.view_layers[0].use_pass_mist=True;ms=w.mist_settings;ms.start=0;ms.depth=30;ms.falloff='LINEAR';I=S.render.image_settings;I.media_type='MULTI_LAYER_IMAGE';I.file_format='OPEN_EXR_MULTILAYER';I.color_depth='16'
for q in os.environ.get('ONLY','sun,sky,night').split(','):
    for o in obs:o.data=PM[1 if q=='night' else 0][o['k']]
    sl.energy=5 if q=='sun' else 0;bg.inputs[0].default_value=(.45,.62,1,1) if q!='night' else (.35,.55,1,1);bg.inputs[1].default_value={'sun':0,'sky':.8,'night':.06}[q];S.render.filepath=f'{OUT}/{q}.exr';bpy.ops.render.render(write_still=True);print('made',q,flush=True)
