"""Style pictures: the town story seen through YOUR eyes, in the look of The Eyes That Should Not Exist. look.py <1|2|3|4> <out.exr>"""
import sys,os,math,random;sys.path.insert(0,'shared');import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
import town as W;from mathutils import Vector as V
k=int(sys.argv[1]);S=bpy.context.scene;D=bpy.data;RED=(1,.075,.03);COLD=(.38,.55,1);pi=math.pi;R=random.Random(4)
t=W.Town('../BRAINQUAKE_BLIND_SPOT/film52/src/fonts/space-grotesk-700.ttf','POV/assets/poster.png')
def em(name,c,e):b=W.nodes(D.materials[name])[2];b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
t.set(1,7);t.lamp.data.color=RED;t.lamp.data.energy=3600;em('street bulb',RED,60);em('far bulb',RED,14);em('ink',RED,2.2);em('sign',RED,1.6);em('window lit',(1,.05,.02),.5);em('bulb warm',(1,.1,.03),1.5)
for o in D.objects:
    if o.type=='LIGHT' and o is not t.lamp and o.data.type in('SPOT','POINT'):o.data.color=RED;o.data.energy*=.12 if o.data.type=='POINT' else .5
for o in D.objects:
    if o.type=='LIGHT' and o.data.type=='AREA' and o.data.energy>1000:o.data.specular_factor=.03
cd=D.cameras.new('c');cam=D.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cd.sensor_fit='HORIZONTAL';cd.clip_start=.02;t.spoon.location=t.bag.location=(0,0,-5)
def shoot(loc,to,lens,focus,f,roll=0):
    cam.location=loc;q=(V(to)-V(loc)).to_track_quat('-Z','Y');cam.rotation_mode='QUATERNION';from mathutils import Quaternion as Q;cam.rotation_quaternion=q@Q((0,0,1),roll);cd.lens=lens;cd.dof.use_dof=True;cd.dof.focus_distance=(V(focus)-V(loc)).length;cd.dof.aperture_fstop=f
if k==1:                                             # the street: a black shape under the red light
    import people as P;a=set(D.objects);m=P.missing();m.stand(0);m.look(0,0);m.place(3.0,1.25,0,180);blk=W.mat('black',(.004,.004,.005),.55)
    for o in set(D.objects)-a:
        if o.type=='MESH':
            for s in o.material_slots:s.link='OBJECT';s.material=blk
    shoot((1.75,-3.4,1.15),(2.75,1.5,2.05),29,(3.0,1.2,1.5),4);W.light('AREA',(3.6,3.6,3.2),(3.0,1.2,1.3),RED,60,.4)
if k in(2,3):
    for o in D.objects:
        if o.type=='LIGHT' and o.data.type=='POINT':o.data.energy=0
if k==2:
    for o in D.objects:
        if o.type=='MESH' and any(x.material and x.material.name in('cup','coffee') for x in o.material_slots):o.hide_render=True
if k==2:                                             # 3:17: the coffee stops in the air
    T=V((-7.35,8.3,.885));cup=W.mat('black cup',(.012,.012,.014),.12,spec=.8);cof=W.mat('drops',(.03,.006,.004),.03,spec=1)
    c=W.turn([(0,0),(.030,0),(.036,.012),(.044,.085),(.0415,.086),(.034,.014),(0,.008)],0,0,0,cup,64);c.location=T+V((.00,.02,.20));c.rotation_euler=(math.radians(-62),math.radians(28),.3)
    hd=W.tube([(0,.040+.028*math.sin(i/10*pi),.018+.055*i/10) for i in range(11)],.0052,cup,n=12);hd.parent=c
    mb=D.metaballs.new('m');mb.resolution=.0035;mb.render_resolution=.0025;mb.threshold=.35;mb.materials.append(cof);mo=D.objects.new('m',mb);S.collection.objects.link(mo);p0=c.matrix_basis@V((0,0,.07));d=(c.matrix_basis.to_3x3()@V((0,0,1))).normalized()
    for i in range(90):
        u=R.random();s=.017*(1-u)+.004+.006*R.random()*(1-u);q=p0+d*(u*.24)+V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)))*(.006+.045*u*u)+V((0,0,.09*u*(1-u)*2-.03*u));e=mb.elements.new();e.co=q;e.radius=s*1.5
    sp=t.spoon;sp.location=T+V((-.12,-.11,.17));sp.rotation_euler=(1.1,.7,.4);sp.scale=(1.6,.6,1)
    cl=W.mat('trail',RED,.5,em=RED,es=5)
    for j in range(9):
        u=j/8;q=c.location+V((-.02*u,.02*u,-.02-.165*u*u));o=W.tube([q+V((.0075*math.cos(a/16*2*pi),.0075*math.sin(a/16*2*pi),0)) for a in range(17)],.0007,cl,n=4)
    W.tube([c.location+V((-.02*u/20,.02*u/20,-.02-.165*(u/20)**2)) for u in range(21)],.0006,cl,n=4)
    W.light('AREA',(-6.5,7.7,1.7),T+V((0,0,.15)),RED,16,.35);W.light('AREA',(-8.5,8.9,1.9),T+V((0,0,.15)),COLD,12,.5);W.light('AREA',(-6.4,9.4,2.2),T+V((0,0,.15)),(1,.88,.82),14,.25);shoot((-7.80,8.60,1.20),T+V((-.005,.03,.165)),44,c.location,2.8,.08)
if k==3:                                             # the clock
    C=V((W.BACK+.14,8.6,2.15));W.light('AREA',(-10.3,7.6,2.9),C,RED,22,.3);W.light('AREA',(-10.2,9.8,1.6),C,COLD,5,.4);shoot((-10.18,8.36,2.02),C+V((0,.015,-.01)),50,C,1.8,.05)
if k==4:                                             # your own eyes on the poster
    q=V((W.POLE[0],W.POLE[1]+.16,1.62));W.light('AREA',(-3.7,4.4,2.3),q,RED,16,.25);W.light('AREA',(-5.4,4.6,2.1),q,COLD,7,.3);W.light('AREA',(-4.3,4.5,1.5),q,(1,.9,.85),2.2,.5);shoot((q.x+.12,q.y+.78,1.60),q+V((0,0,-.01)),40,q,3,-.05)
S.render.engine='CYCLES';c_=S.cycles;c_.samples=int(os.environ.get('SPP',96));c_.use_denoising=True;c_.max_bounces=6;c_.caustics_reflective=c_.caustics_refractive=False;c_.sample_clamp_indirect=4;S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('TH',4));S.render.resolution_x,S.render.resolution_y=map(int,os.environ.get('RES','720x1280').split('x'))
[setattr(o,'visible_camera',False) for o in D.objects if o.name.startswith(('pane','doorglass'))]
vl=S.view_layers[0];vl.use_pass_mist=True;ms=S.world.mist_settings;ms.start=0;ms.depth=90;ms.falloff='LINEAR';I=S.render.image_settings;I.media_type='MULTI_LAYER_IMAGE';I.file_format='OPEN_EXR_MULTILAYER';I.color_depth='16';S.render.filepath=os.path.abspath(sys.argv[2]);bpy.context.view_layer.update() if os.environ.get("CAMONLY") else bpy.ops.render.render(write_still=True)
import numpy as np,json;M=np.array(cam.matrix_world.to_3x3());json.dump(dict(cam=[*[[float(y) for y in x] for x in (cam.location,M[:,0],M[:,1],-M[:,2])],18/cd.lens],fog=[(list(map(float,q[0])),q[2],q[3]) for q in t.fog]),open(sys.argv[2]+'.json','w'))
