"""A lake in a forest valley. valley.py <out> [spp] [width] ; ONLY=sun,sky,night,snow. sun/sky = the living valley, night = the same without the Sun, snow = the same after a long time."""
import bpy,math,random,os,sys,numpy as np;from mathutils import Vector as V
OUT,SPP,RX=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);R=random.Random(4);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;D=bpy.data;rng=np.random.default_rng(8);G=[rng.random((64,64)) for _ in range(9)]
def n2(x,y,k):
    g=G[k%9];xi,yi=np.floor(x).astype(int),np.floor(y).astype(int);u,v=x-xi,y-yi;u,v=u*u*(3-2*u),v*v*(3-2*v);q=lambda a,b:g[(xi+a)%64,(yi+b)%64];return (q(0,0)*(1-u)+q(1,0)*u)*(1-v)+(q(0,1)*(1-u)+q(1,1)*u)*v
def h(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);r=0;a=1
    for i in range(8):r=r+a*(1-abs(2*n2(x*.0021*2**i+9*i,y*.0021*2**i,i)-1))**1.6;a*=.47
    lake=np.hypot((x+10+18*np.sin(y*.012))/(75+.05*np.maximum(y,0)),(y-190)/230);side=np.clip(lake-.92,0,3);far=np.clip((y-420)/900,0,1)
    return -3+np.clip(side,0,.25)*22+side*34*(.5+.5*n2(x*.01,y*.01,3))+far**1.25*560*(r/2.1)**1.55*1.9+(n2(x*.05,y*.05,5)-.5)*3*np.clip(side*4,0,1)
W=560;xs=np.sign(np.linspace(-1,1,W))*np.abs(np.linspace(-1,1,W))**1.5*1500;ys=-30+np.linspace(0,1,W)**2*2300;X,Y=np.meshgrid(xs,ys);Z=h(X,Y);me=D.meshes.new('t');idx=np.arange(W*W).reshape(W,W);fc=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4);me.from_pydata(np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),[],fc.tolist());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));T=D.objects.new('t',me);S.collection.objects.link(T);SN=[]
def mat(n,c1,c2,sc,rough=.9,rock=None,snowmin=.35,bump=.5):
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;N,L=t.nodes,t.links;b=N['Principled BSDF'];g=N.new('ShaderNodeNewGeometry');nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=sc;nz.inputs['Detail'].default_value=10;L.new(g.outputs['Position'],nz.inputs['Vector']);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.65;r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1);L.new(nz.outputs[0],r.inputs[0]);col=r.outputs[0];sp=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Normal'],sp.inputs[0])
    if rock:
        mp=N.new('ShaderNodeMapRange');mp.inputs[1].default_value=.72;mp.inputs[2].default_value=.86;L.new(sp.outputs[2],mp.inputs[0]);mx=N.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(*rock,1);L.new(mp.outputs[0],mx.inputs[0]);L.new(col,mx.inputs[2]);col=mx.outputs[0]
    ad=N.new('ShaderNodeMath');ad.operation='ADD';L.new(sp.outputs[2],ad.inputs[0]);nn=N.new('ShaderNodeMath');nn.operation='MULTIPLY';nn.inputs[1].default_value=.5;L.new(nz.outputs[0],nn.inputs[0]);L.new(nn.outputs[0],ad.inputs[1]);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=snowmin+.2;mr.inputs[2].default_value=snowmin+.45;L.new(ad.outputs[0],mr.inputs[0]);f=N.new('ShaderNodeMath');f.operation='MULTIPLY';f.inputs[1].default_value=0;L.new(mr.outputs[0],f.inputs[0]);SN.append(f);mx=N.new('ShaderNodeMixRGB');L.new(f.outputs[0],mx.inputs[0]);L.new(col,mx.inputs[1]);mx.inputs[2].default_value=(.86,.89,.95,1);L.new(mx.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=1/sc*.3;L.new(nz.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
me.materials.append(mat('land',(.045,.075,.018),(.12,.12,.035),.35,rock=(.17,.155,.14)))
pine=[mat('pine%d'%i,c,tuple(q*1.7 for q in c),3.,snowmin=.45,bump=0) for i,c in enumerate([(.012,.035,.012),(.02,.045,.014),(.03,.05,.012)])];bark=mat('bark',(.05,.035,.025),(.09,.065,.045),4,snowmin=.7)
def tree(k,hi):
    vs,fs,mi=[],[],[];H=1.;r0=random.Random(k)
    for i in range(6):a=i/6*6.2832;vs+=[(.014*math.cos(a),.014*math.sin(a),0),(.003*math.cos(a),.003*math.sin(a),.98)]
    for i in range(6):fs.append((i*2,(i*2+2)%12,(i*2+3)%12,i*2+1));mi.append(1)
    L=26 if hi else 11
    for l in range(L):
        z=.10+.88*l/L;rad=.21*(1-z)**.8*(1+r0.uniform(-.15,.15))+.012;n=(13 if hi else 8)
        for q in range(n):
            a=q/n*6.2832+l*1.3+r0.uniform(-.2,.2);r=rad*r0.uniform(.7,1.12);dx,dy=math.cos(a),math.sin(a);dz=-.33*r-.01;w=r*(.20 if hi else .36);seg=4 if hi else 1
            for s_ in range(seg):
                p0,p1=s_/seg,(s_+1)/seg;w0,w1=w*(1-p0*.75)*(1.1 if s_ else .5),w*(1-p1*.85)*(.65 if hi else .1);b=len(vs)
                for p,ww in((p0,w0),(p1,w1)):
                    for g in(-1,1):vs.append((dx*r*p-dy*ww*g,dy*r*p+dx*ww*g,z+dz*p**1.4-abs(ww)*.35))
                    vs.append((dx*r*p,dy*r*p,z+dz*p**1.4))
                fs+=[(b,b+2,b+5,b+3),(b+2,b+1,b+4,b+5)];mi+=[0,0]
    m=D.meshes.new('p');m.from_pydata(vs,[],fs);m.materials.append(pine[k%3]);m.materials.append(bark);m.polygons.foreach_set('material_index',mi);return m
HI=[tree(i,True) for i in range(5)];LO=[tree(i+10,False) for i in range(5)];n=0
for _ in range(60000):
    y=-10+1500*R.random()**1.7;x=R.uniform(-1,1)*(60+y*.75);z=float(h(x,y))
    if z<.9 or z>150+R.random()*70 or R.random()>.35+.65*float(n2(np.array(x*.02),np.array(y*.02),6))*1.3:continue
    if abs(x)<9 and y<16:continue
    if y<22 and abs(x)<13 and R.random()<.8:continue
    d=math.hypot(x,y+14);o=D.objects.new('p',R.choice(HI if d<150 else LO));s=R.uniform(9,21)*(1-.35*(z/200));o.location=(x,y,z-.3);o.scale=(s*R.uniform(.85,1.2),)*2+(s,);o.rotation_euler=(R.uniform(-.03,.03),R.uniform(-.03,.03),R.uniform(0,6.28));S.collection.objects.link(o);n+=1
    if n>9000:break
print('trees',n)
wm=D.materials.new('water');wm.use_nodes=True;t=wm.node_tree;N,L=t.nodes,t.links;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(.006,.018,.022,1);b.inputs['Roughness'].default_value=.04;g=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,.5,1);L.new(g.outputs['Position'],mp.inputs[0]);nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.7;nz.inputs['Detail'].default_value=5;L.new(mp.outputs[0],nz.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.10;bp.inputs['Distance'].default_value=.12;L.new(nz.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
im=D.materials.new('ice');im.use_nodes=True;t=im.node_tree;N,L=t.nodes,t.links;b2=N['Principled BSDF'];g=N.new('ShaderNodeNewGeometry');vo=N.new('ShaderNodeTexVoronoi');vo.feature='DISTANCE_TO_EDGE';vo.inputs['Scale'].default_value=.11;ns=N.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=.3;ns.inputs['Detail'].default_value=6;L.new(g.outputs['Position'],ns.inputs['Vector']);mxv=N.new('ShaderNodeMixRGB');mxv.inputs[0].default_value=.985;mxv.blend_type='ADD';mxv.inputs[0].default_value=1;L.new(g.outputs['Position'],mxv.inputs[1]);ml=N.new('ShaderNodeVectorMath');ml.operation='SCALE';ml.inputs['Scale'].default_value=5.;L.new(ns.outputs['Color'],ml.inputs[0]);L.new(ml.outputs[0],mxv.inputs[2]);L.new(mxv.outputs[0],vo.inputs['Vector']);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.inputs[2].default_value=.018;L.new(vo.outputs[0],mr.inputs[0]);cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.38;cr.color_ramp.elements[1].position=.66;cr.color_ramp.elements[0].color=(.05,.12,.17,1);cr.color_ramp.elements[1].color=(.72,.80,.88,1);L.new(ns.outputs[0],cr.inputs[0]);mx=N.new('ShaderNodeMixRGB');L.new(mr.outputs[0],mx.inputs[0]);mx.inputs[1].default_value=(.75,.85,.92,1);L.new(cr.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],b2.inputs['Base Color']);b2.inputs['Roughness'].default_value=.22
bpy.ops.mesh.primitive_plane_add(size=4000,location=(0,1500,0));PL=bpy.context.object;PL.data.materials.append(wm)
cd=D.cameras.new('c');cam=D.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cam.location=(1,-14,max(5.2,float(h(1,-14))+2.6));cam.rotation_euler=(math.radians(90.5),0,math.radians(3));cd.sensor_fit='HORIZONTAL';cd.lens=27;cd.clip_end=6000;print('cam z',cam.location.z)
SUN=V((-.75,.35,.42)).normalized();sl=D.lights.new('sun','SUN');sl.angle=.0093;sl.color=(1,.84,.62);so=D.objects.new('sun',sl);so.rotation_euler=(-SUN).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(so)
w=D.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background'];tc=t.nodes.new('ShaderNodeTexCoord');gr=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],gr.inputs[0]);cr=t.nodes.new('ShaderNodeValToRGB');t.links.new(gr.outputs[2],cr.inputs[0]);e=cr.color_ramp.elements;t.links.new(cr.outputs[0],bg.inputs[0]);e.new(.2)
S.render.engine='CYCLES';c=S.cycles;c.samples=SPP;c.use_denoising=True;c.max_bounces=3;c.use_light_tree=False;S.render.film_transparent=True;S.render.resolution_x=RX;S.render.resolution_y=RX*16//9;S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('TH',2));S.view_layers[0].use_pass_mist=True;ms=w.mist_settings;ms.start=0;ms.depth=3000;ms.falloff='LINEAR';I=S.render.image_settings;I.media_type='MULTI_LAYER_IMAGE';I.file_format='OPEN_EXR_MULTILAYER';I.color_depth='16'
for n in os.environ.get('ONLY','sun,sky,night,snow').split(','):
    day=n in('sun','sky');sl.energy=4 if n=='sun' else 0;bg.inputs[1].default_value={'sun':0,'sky':1,'night':1,'snow':1}[n]
    for i,k in enumerate(((.62,.72,.85),(.22,.42,.78),(.08,.2,.5)) if day else ((.012,.022,.040),(.020,.034,.060),(.030,.048,.085))):e[i].color=(*k,1)
    for f in SN:f.inputs[1].default_value=1 if n=='snow' else 0
    PL.data.materials[0]=im if n=='snow' else wm;S.render.filepath=f'{OUT}/{n}.exr';bpy.ops.render.render(write_still=True);print('made',n,flush=True)
