import sys; sys.path.insert(0,'.'); from bigear import *; import desk as D
out,which=sys.argv[1],sys.argv[2:]; W,H=2240,1260
A=out+'/tex/'
import json; meta={}
def go(name,cam,loc,tgt,near,spp=40,focus=None):
    look(cam,loc,tgt,focus); s=bpy.context.scene; s['near']=near; render(f'{out}/plates/{name}.jpg',W,H,spp); depth(f'{out}/plates/{name}_z.png',560,315)
    json.dump(dict(loc=loc,tgt=tgt,lens=cam.data.lens,near=near),open(f'{out}/plates/{name}.json','w')); print('DONE',name,flush=True)
if 'field' in which:
    reset(); build(); world(sky=(6,115),strength=.13); light('SUN',(0,0,50),4.2,(1,.66,.36),.01,target=(-60,28,42)); grass(75,-70,34,34,n=42000); c=camera(26)
    go('grass',c,(82,-78,1.5),(4,25,10),2); go('aerial',c,(120,-95,62),(0,5,2),60); go('horns',c,(9,45,3.0),(0,62,3),5)
if 'sun' in which:
    reset(); build(); world(sky=(3.5,90),strength=.16); light('SUN',(0,0,50),5,(1,.55,.25),.012,target=(-100,4,43)); grass(-78,2,30,60,n=42000); c=camera(24)
    go('sunrise',c,(-92,-14,1.7),(0,8,13),2)
if 'desk' in which:
    for ink in ('_wow',''):
        reset(); D.desk(A+f'printout{ink}.jpg'); c=camera(50,2.2); bpy.context.scene.cycles.max_bounces=7
        go('desk_wide'+ink,c,(-.30,-.50,.40),(-.02,.0,.0),.3,64); c.data.lens=58; c.data.dof.aperture_fstop=3.2
        go('desk_close'+ink,c,(-.215,-.175,.165),(-.137,-.004,.012),.12,64)
