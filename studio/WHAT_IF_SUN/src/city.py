"""The city, photographed three times with one light each: sun, sky, city lights. city.py <out folder> [spp] [width]. The Sun sits at the end of the avenue (+y)."""
import bpy,sys,math,random,os,numpy as np;from mathutils import Vector as V
OUT=sys.argv[1];SPP=int(sys.argv[2]);RX=int(sys.argv[3]);R=random.Random(21);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;D=bpy.data
def nt(m):m.use_nodes=True;return m.node_tree
def facade(name,base,glass,sx,sz,fx,fz,seed,rough=.12):
    """a wall with windows: real grid in metres, some lit at night"""
    m=D.materials.new(name);t=nt(m);N=t.nodes;L=t.links;b=N['Principled BSDF'];o=N.new('ShaderNodeOutputAOV');g=N.new('ShaderNodeNewGeometry');sp=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],sp.inputs[0]);sn=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['True Normal'],sn.inputs[0])
    def M(op,a,b_=None,c=None):
        n=N.new('ShaderNodeMath');n.operation=op
        for i,q in enumerate((a,b_,c)):
            if q is None:continue
            if isinstance(q,(int,float)):n.inputs[i].default_value=q
            else:L.new(q,n.inputs[i])
        return n.outputs[0]
    ax=M('ABSOLUTE',sn.outputs[0]);u=M('ADD',M('MULTIPLY',sp.outputs[1],M('GREATER_THAN',ax,.5)),M('MULTIPLY',sp.outputs[0],M('LESS_THAN',ax,.5)));U=M('DIVIDE',u,sx);Z=M('DIVIDE',sp.outputs[2],sz);fu,fz_=M('FRACT',U),M('FRACT',Z)
    win=M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',fu,.5)),fx/2),M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',fz_,.5)),fz/2));win=M('MULTIPLY',win,M('LESS_THAN',M('ABSOLUTE',sn.outputs[2]),.5))
    cb=N.new('ShaderNodeCombineXYZ');L.new(M('FLOOR',U),cb.inputs[0]);L.new(M('FLOOR',Z),cb.inputs[1]);oth=M('ADD',M('MULTIPLY',sp.outputs[0],M('GREATER_THAN',ax,.5)),M('MULTIPLY',sp.outputs[1],M('LESS_THAN',ax,.5)));L.new(M('FLOOR',M('ADD',M('MULTIPLY',oth,2.),.25)),cb.inputs[2]);wn=N.new('ShaderNodeTexWhiteNoise');L.new(cb.outputs[0],wn.inputs['Vector'])
    nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.12;nz.inputs['Detail'].default_value=8;L.new(g.outputs['Position'],nz.inputs['Vector']);mx=N.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.65;mx.inputs[1].default_value=(*base,1);L.new(nz.outputs[0],mx.inputs[2])
    m2=N.new('ShaderNodeMixRGB');L.new(win,m2.inputs[0]);L.new(mx.outputs[0],m2.inputs[1]);m2.inputs[2].default_value=(*glass,1);L.new(m2.outputs[0],b.inputs['Base Color']);L.new(M('SUBTRACT',.8,M('MULTIPLY',win,.8-rough)),b.inputs['Roughness']);L.new(M('MULTIPLY',win,.6),b.inputs['Metallic'])
    lit=M('MULTIPLY',win,M('LESS_THAN',wn.outputs['Value'],.30));cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(1,.52,.2,1);cr.color_ramp.elements[1].color=(.85,.92,1,1);cr.color_ramp.elements.new(.75).color=(1,.66,.33,1);L.new(M('MULTIPLY',wn.outputs['Value'],3.3),cr.inputs[0]);L.new(cr.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=0;st=N.new('ShaderNodeValue');st.name='LIT';st.outputs[0].default_value=0;L.new(M('MULTIPLY',lit,st.outputs[0]),b.inputs['Emission Strength'])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.3;L.new(M('SUBTRACT',1.,win),bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
F=[facade('brick',(.30,.13,.08),(.05,.07,.09),2.6,3.4,.46,.56,1),facade('stone',(.52,.45,.36),(.05,.07,.09),2.9,3.6,.50,.60,2),facade('glass',(.10,.12,.14),(.18,.24,.30),1.6,3.8,.90,.80,3,.06),facade('conc',(.36,.36,.37),(.05,.07,.10),3.4,3.5,.72,.50,4),facade('dark',(.09,.08,.08),(.12,.15,.19),2.1,3.7,.80,.72,5,.08),facade('pale',(.62,.58,.52),(.05,.07,.09),2.4,3.3,.45,.60,6)]
def plain(n,c,r=.8,met=0,e=0,ec=(1,1,1),wet=0):
    m=D.materials.new(n);b=nt(m).nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=met;b.inputs['Emission Color'].default_value=(*ec,1);b.inputs['Emission Strength'].default_value=e;return m
road,walk,roof,metal,line=plain('road',(.045,.046,.05),.42),plain('walk',(.27,.26,.25),.75),plain('roof',(.10,.10,.10),.9),plain('metal',(.35,.36,.38),.4,.7),plain('line',(.7,.7,.66),.6);leaf=plain('leaf',(.05,.11,.025),.7);lampm=plain('lampm',(.8,.8,.8),.5,0,0,(1,.62,.27))
ACC={}
def box(x,y,z,a,b,h,m):
    A=ACC.setdefault(m,([],[]));n=len(A[0]);A[0].extend((x+p*a,y+q*b,z+s*h) for p in(-.5,.5) for q in(-.5,.5) for s in(0,1));A[1].extend(tuple(n+k for k in g) for g in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)))
def cyl(x,y,z,r0,r1,h,m,k=14):
    A=ACC.setdefault(m,([],[]));n=len(A[0]);A[0].extend((x+(r0,r1)[s]*math.cos(i/k*6.2832),y+(r0,r1)[s]*math.sin(i/k*6.2832),z+s*h) for s in(0,1) for i in range(k));A[1].extend((n+i,n+(i+1)%k,n+k+(i+1)%k,n+k+i) for i in range(k))
def flush():
    for m,(v,g) in ACC.items():
        me=D.meshes.new('m');me.from_pydata(v,[],g);me.materials.append(m);S.collection.objects.link(D.objects.new('m',me))
wt,yl,trk,cg=plain('wt',(.16,.10,.06)),plain('yl',(.75,.5,.08)),plain('trk',(.06,.045,.03)),plain('cg',(.02,.025,.03),.08,.3)
box(0,900,-1,3000,3000,1,road);BL=74;AV=13.
def building(x,y,a,b,h,m):
    k=R.random()
    if h>70 and k<.7:box(x,y,0,a,b,h*.55,m);box(x,y,h*.55,a*.78,b*.78,h*.3,m);box(x,y,h*.85,a*.5,b*.5,h*.15,m);tp,a2,b2=h,a*.5,b*.5
    else:box(x,y,0,a,b,h,m);tp,a2,b2=h,a,b
    box(x,y,tp,a2*1.02,b2*1.02,.9,roof)
    for _ in range(R.randint(2,5)):box(x+R.uniform(-.35,.35)*a2,y+R.uniform(-.35,.35)*b2,tp+.8,R.uniform(1.5,5),R.uniform(1.5,5),R.uniform(1.5,4.5),R.choice([roof,metal]))
    if h>110:box(x,y,tp,.5,.5,h*.18,metal)
    if h<65 and R.random()<.5:
        cyl(x+a2*.2,y,tp+2.8,2,2,4.2,wt);cyl(x+a2*.2,y,tp+7,2.2,.05,1.6,roof)
for j in range(-1,24):
    y0=j*BL
    for i in range(-7,8):
        if i==0:continue
        sg=1 if i>0 else -1;x0=sg*(AV+(abs(i)-1)*(86)+0);wide=66
        box(x0+sg*(wide/2-.0),y0+BL/2-6,0,wide+8,BL-14,.18,walk)
        near=j<3;n=R.choice([2,3]) ;yy=y0+3
        for q in range(n):
            d=(BL-18)/n-.6
            for c in(0,1):
                far=min(1,max(0,j/14));h=R.choice([22,28,34,42,55,70])*R.uniform(.85,1.15) if near else R.choice([26,38,52,75,100,140])*R.uniform(.8,1.2)*(1-.35*far)
                if abs(i)==1 and c==0 and near:h=min(h,46)
                if j>=9 and abs(i)<=2:h*=.75
                building(x0+sg*(4+wide/4+c*wide/2),yy+d/2,wide/2-1,d,h,R.choice(F))
            yy+=d+.6
# avenue: lines, trees, lamps
for k in range(170):
    for x in(-3.6,3.6):box(x,k*10,.01,.16,3.4,.02,line)
for x in(-.25,.25):box(x,850,.01,.14,1700,.02,yl)
for j in range(0,24):
    for q in range(9):box(-10+q*2.5,j*BL-9.5,.012,1.1,4,.02,line)
tm=[]
for q in range(5):
    vs,fs=[],[]
    for _ in range(620):
        th,ph=R.uniform(0,6.283),math.acos(R.uniform(-1,1));r=R.uniform(.55,1)**.5*1.9*(.8+.35*math.sin(3*th+q));c=V((r*math.sin(ph)*math.cos(th),r*math.sin(ph)*math.sin(th),4.6+r*1.15*math.cos(ph)));a=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()*.27;b=a.cross(V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)))).normalized()*.2;n=len(vs);vs+=[c-a,c+b,c+a,c-b];fs.append((n,n+1,n+2,n+3))
    m=D.meshes.new('tr');m.from_pydata(vs,[],fs);m.materials.append(leaf);tm.append(m)
LP=[]
for k in range(110):
    y=k*13+4
    if (y%BL)>BL-17:continue
    for sg in(-1,1):
        o=D.objects.new('t',R.choice(tm));o.location=(sg*(AV-.6+1.5),y,0);o.rotation_euler=(0,0,R.uniform(0,6));o.scale=(R.uniform(.8,1.2),)*3;S.collection.objects.link(o);box(sg*(AV+.9),y,0,.2,.2,3,trk)
        if k%2==0:
            x=sg*(AV-.8);box(x,y+5,0,.16,.16,8,metal);box(x-sg*1.2,y+5,8,2.6,.14,.12,metal);box(x-sg*2.3,y+5,7.85,.9,.35,.14,lampm);LP.append((x-sg*2.3,y+5,7.6))
for x,y,z in LP[:44]:
    l=D.lights.new('l','SPOT');l.energy=0;l.color=(1,.60,.27);l.spot_size=2.5;l.spot_blend=.8;l.shadow_soft_size=.25;o=D.objects.new('lamp',l);o.location=(x,y,z);S.collection.objects.link(o)
# parked cars
CM=[plain('car%d'%i,c,.25,.4) for i,c in enumerate([(.5,.5,.52),(.03,.03,.035),(.35,.03,.02),(.05,.09,.2),(.7,.7,.68),(.75,.48,.03)])]
for k in range(120):
    y=k*5.8+3
    if (y%BL)>BL-20 or R.random()<.25:continue
    for sg in(-1,1):m=R.choice(CM);x=sg*(AV-2.0);box(x,y,.35,1.8,4.4,.55,m);box(x,y-.2,.88,1.6,2.3,.55,cg)
flush()
# camera
cd=D.cameras.new('c');cam=D.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cam.location=(2.5,-34,62);cd.sensor_fit='HORIZONTAL';cd.lens=30;cam.rotation_euler=(math.radians(90-9.5),0,math.radians(.8));cd.clip_end=5000
TELE=os.environ.get('CAM')=='tele'
if TELE:cam.location=(0,-30,30);cd.lens=1000;cam.rotation_euler=(math.radians(90+2.15),0,math.radians(.35))
SUN=V((-.012,1,math.tan(math.radians(7.0)))).normalized()
sl=D.lights.new('sun','SUN');sl.energy=0;sl.angle=.0093;sl.color=(1,.66,.36);so=D.objects.new('sun',sl);so.rotation_euler=(-SUN).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(so)
w=D.worlds.new('w');S.world=w;t=nt(w);bg=t.nodes['Background'];tc=t.nodes.new('ShaderNodeTexCoord');gr=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],gr.inputs[0]);cr=t.nodes.new('ShaderNodeValToRGB');t.links.new(gr.outputs[2],cr.inputs[0]);e=cr.color_ramp.elements;e[0].color=(.95,.62,.36,1);e[1].position=.6;e[1].color=(.13,.27,.60,1);e.new(.14).color=(.55,.56,.62,1);t.links.new(cr.outputs[0],bg.inputs[0])
S.render.engine='CYCLES';c=S.cycles;c.samples=SPP;c.use_denoising=True;c.max_bounces=4;c.use_light_tree=False;c.sample_clamp_indirect=4;S.render.film_transparent=True;S.render.resolution_x=RX;S.render.resolution_y=RX*16//9;S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('TH',4));S.view_layers[0].use_pass_mist=True;ms=w.mist_settings;ms.start=0;ms.depth=2000;ms.falloff='LINEAR';S.render.use_persistent_data=True;I=S.render.image_settings;I.media_type='MULTI_LAYER_IMAGE';I.file_format='OPEN_EXR_MULTILAYER';I.color_depth='16'
def go(n,sun,sky,lamps):
    sl.energy=sun;bg.inputs[1].default_value=sky
    for m in F:m.node_tree.nodes['LIT'].outputs[0].default_value=2.2*lamps
    lampm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=14*lamps
    for o in D.objects:
        if o.name.startswith('lamp') and o.type=='LIGHT':o.data.energy=900*lamps
    S.render.filepath=f"{OUT}/{'tele_' if TELE else ''}{n}.exr";bpy.ops.render.render(write_still=True);print('made',n,flush=True)
for n,a in dict(sun=(4,0,0),sky=(0,1,0),lights=(0,0,1)).items():
    if not os.environ.get('ONLY') or n in os.environ['ONLY']:go(n,*a)
