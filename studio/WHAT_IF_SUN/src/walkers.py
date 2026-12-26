"""Small people for the square seen from above. walkers.py <out>: 3 people, 16 steps each: top view (colour) + side view (used as the shadow). Also one person from behind."""
import sys,os,math;sys.path.insert(0,'../../THE_TOWN_THAT_WASNT_THERE/shared');OUT=sys.argv[1]
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True);import people as P;from mathutils import Vector as V
S=bpy.context.scene;D=bpy.data;cd=D.cameras.new('c');cam=D.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cd.type='ORTHO';w=D.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=.9
sl=D.lights.new('s','SUN');sl.energy=2.5;so=D.objects.new('s',sl);so.rotation_euler=(.5,.3,0);S.collection.objects.link(so);S.render.engine='CYCLES';S.cycles.samples=10;S.cycles.use_denoising=True;S.render.film_transparent=True;S.render.threads_mode='FIXED';S.render.threads=2;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
WH=[P.daniel,lambda:P.resident(0),lambda:P.resident(1)]
for i in map(int,sys.argv[2].split(',')):
    p=WH[i]()
    for k in range(12):
        p.walk(k/12);p.place(0,0,0,0)
        for n in('top','side'):
            S.render.resolution_x=S.render.resolution_y=160 if n=='top' else 300;cd.ortho_scale=1.5 if n=='top' else 2.0;cam.location=(0,0,10) if n=='top' else (10,0,.95);cam.rotation_euler=(0,0,0) if n=='top' else (math.pi/2,0,math.pi/2);S.render.filepath=f'{OUT}/{n}{i}_{k:02d}.png';bpy.ops.render.render(write_still=True)
    if i==0:
        p.stand(.2);p.look(0,24);p.place(0,0,0,0);S.render.resolution_x,S.render.resolution_y=700,1400;cd.ortho_scale=1.95;cam.location=(0,10,.95);cam.rotation_euler=(math.pi/2,0,math.pi);S.render.filepath=f'{OUT}/back.png';bpy.ops.render.render(write_still=True)
    p.hide(True)
print('made walkers')
