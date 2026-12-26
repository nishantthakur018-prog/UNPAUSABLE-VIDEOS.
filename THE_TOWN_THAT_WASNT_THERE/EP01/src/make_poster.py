"""1) photo of Daniel (same 3D person)  2) poster drawn with real type. usage: make_poster.py photo|poster"""
import sys,os
G='EP01/assets/graphics/';os.makedirs(G,exist_ok=True);FD='../BRAINQUAKE_BLIND_SPOT/film52/src/fonts/'
if sys.argv[1]=='photo':
    import bpy;sys.path.insert(0,'shared');bpy.ops.wm.read_factory_settings(use_empty=True);import people as P;from mathutils import Vector as V
    S=bpy.context.scene;d=P.daniel();d.stand();d.look(3,1);d.both(mouthPress=.1);d.face(browInnerUp=.35);d.place(0,0);z=d.eyez-d.z0
    def L(l,s,c,e):a=bpy.data.lights.new('a','AREA');a.size=s;a.color=c;a.energy=e;o=bpy.data.objects.new('a',a);S.collection.objects.link(o);o.location=l;o.rotation_euler=(V((0,0,z))-V(l)).to_track_quat('-Z','Y').to_euler()
    L((-.7,-1.6,z+.7),.5,(1,.95,.9),34);L((1.4,-.9,z+.1),1,(1,1,1),9);L((0,1.6,z+.6),.8,(1,1,1),14);w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.32,.33,1)
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;c.lens=135;o.location=(0,-1.75,z);o.rotation_euler=(V((0,0,z-.055))-o.location).to_track_quat('-Z','Y').to_euler();c.sensor_fit='HORIZONTAL'
    S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=900,1000;S.view_settings.view_transform='AgX';S.render.filepath=os.path.abspath(G+'daniel_photo.png');bpy.ops.render.render(write_still=True)
else:
    import numpy as np;from PIL import Image,ImageDraw,ImageFont,ImageFilter;r=np.random.default_rng(4);W,H=1080,1500
    f=lambda n,s:ImageFont.truetype(FD+n+'.ttf',s);paper=Image.new('RGB',(W,H),(206,196,172));d=ImageDraw.Draw(paper);ink=(26,23,22);red=(122,24,20)
    def mid(t,y,ft,c,sp=0):
        w=sum(d.textlength(q,ft)+sp for q in t)-sp;x=(W-w)/2
        for q in t:d.text((x,y),q,c,ft);x+=d.textlength(q,ft)+sp
    mid('MISSING',50,f('space-grotesk-700',212),red,6);ph=Image.open(G+'daniel_photo.png').convert('L').crop((60,20,840,900)).resize((720,812));a=np.asarray(ph,float);a=np.clip((a-a.min())/(np.percentile(a,99.5)-a.min()),0,1)**.85*215+18;a+=r.normal(0,11,a.shape);ph=Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGB');ph=Image.blend(ph,Image.new('RGB',ph.size,(190,176,146)),.14);paper.paste(ph,(180,300));d.rectangle((180,300,899,1111),outline=ink,width=4)
    mid('DANIEL',1118,f('space-grotesk-700',132),ink,8);mid('MISSING SINCE:',1276,f('inter-600',50),ink,5);mid('TOMORROW',1326,f('space-grotesk-700',136),red,4)
    p=np.asarray(paper,float);n=np.asarray(Image.fromarray((r.random((150,108))*255).astype('uint8')).resize((W,H),3),float)/255;n2=np.asarray(Image.fromarray((r.random((40,29))*255).astype('uint8')).resize((W,H),3),float)/255;p*=(.80+.16*n+.12*n2)[...,None];yy,xx=np.mgrid[0:H,0:W];e=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy));p*=(.72+.28*np.clip(e/90,0,1))[...,None]
    for x in(361,722):p*=(1-.13*np.exp(-((xx-x-6*np.sin(yy/140))/3)**2))[...,None]
    p*=(1-.15*np.exp(-((yy-752)/3)**2))[...,None];Image.fromarray(np.clip(p+r.normal(0,3,p.shape),0,255).astype('uint8')).save(G+'poster.png')
