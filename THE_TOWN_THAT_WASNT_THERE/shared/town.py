"""The town. One street along y. Diner on the left (x<0), THE streetlight on the right at LAMP. Metres."""
import bpy,math,random
from math import sin,cos,pi
from mathutils import Vector as V
D=bpy.data;random.seed(3);R=random.random
LAMP=(3.55,1.0);POLE=(-4.55,3.0);FRONT=-6.2;BACK=-11.2;Y0,Y1=5.0,13.0;WY=(7.3,12.2);DOOR=(5.6,6.6)
def mat(name,c=(.5,.5,.5),r=.7,met=0,em=None,es=0,spec=.4):
    m=D.materials.get(name)
    if m:return m
    m=D.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=met;b.inputs['Specular IOR Level'].default_value=spec
    if em:b.inputs['Emission Color'].default_value=(*em,1);b.inputs['Emission Strength'].default_value=es
    return m
def nodes(m):return m.node_tree.nodes,m.node_tree.links.new,m.node_tree.nodes['Principled BSDF']
def dirt(m,c2,scale=2,bump=.3,dist=.01,rr=None):      # uneven old surface
    n,l,b=nodes(m);t=n.new('ShaderNodeTexCoord');q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=8;l(t.outputs['Object'],q.inputs['Vector']);x=n.new('ShaderNodeMix');x.data_type='RGBA';I=[i for i in x.inputs if i.enabled];mr=n.new('ShaderNodeMapRange');mr.inputs[1].default_value=.35;mr.inputs[2].default_value=.7;l(q.outputs[0],mr.inputs[0]);l(mr.outputs[0],I[0]);I[1].default_value=b.inputs['Base Color'].default_value;I[2].default_value=(*c2,1);l([o for o in x.outputs if o.enabled][0],b.inputs['Base Color']);u=n.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=dist;l(q.outputs[0],u.inputs['Height']);l(u.outputs[0],b.inputs['Normal'])
    if rr:k=n.new('ShaderNodeMapRange');k.inputs[1].default_value=.35;k.inputs[2].default_value=.65;k.inputs[3].default_value,k.inputs[4].default_value=rr;l(q.outputs[0],k.inputs[0]);l(k.outputs[0],b.inputs['Roughness'])
    return m
def brick(name,a,c):
    m=mat(name,a,.75);n,l,b=nodes(m);t=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeSeparateXYZ');j=n.new('ShaderNodeCombineXYZ');ad=n.new('ShaderNodeMath');l(t.outputs['Object'],s.inputs[0]);l(s.outputs[0],ad.inputs[0]);l(s.outputs[1],ad.inputs[1]);l(ad.outputs[0],j.inputs[0]);l(s.outputs[2],j.inputs[1]);k=n.new('ShaderNodeTexBrick');k.inputs['Scale'].default_value=4.4;k.inputs['Color1'].default_value=(*a,1);k.inputs['Color2'].default_value=(*c,1);k.inputs['Mortar'].default_value=(.09,.085,.08,1);k.inputs['Mortar Size'].default_value=.018;l(j.outputs[0],k.inputs['Vector']);l(k.outputs[0],b.inputs['Base Color']);u=n.new('ShaderNodeBump');u.inputs['Strength'].default_value=.6;u.inputs['Distance'].default_value=.01;u.invert=True;l(k.outputs[1],u.inputs['Height']);l(u.outputs[0],b.inputs['Normal']);return m
def obj(name,v,f,m,smooth=False,bev=0):
    me=D.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(m);o=D.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(f))
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    return o
def box(x0,x1,y0,y1,z0,z1,m,bev=0,name='box'):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];return obj(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,bev=bev)
def tube(p,r,m,name='tube',n=12):
    c=D.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=n//4;c.use_fill_caps=True;c.materials.append(m);s=c.splines.new('POLY');s.points.add(len(p)-1)
    for i,q in enumerate(p):s.points[i].co=(*q,1)
    o=D.objects.new(name,c);bpy.context.scene.collection.objects.link(o);return o
def turn(prof,x,y,z,m,n=32,name='turn'):
    v=[(x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n),z+h) for r,h in prof for i in range(n)];f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)];return obj(name,v,f,m,True)
def light(kind,loc,to,c,e,size=.1,spot=None,sy=None,blend=.6):
    l=D.lights.new('l',kind);l.color=c;l.energy=e
    if kind=='AREA':
        l.size=size
        if sy:l.shape='RECTANGLE';l.size_y=sy
    else:l.shadow_soft_size=size
    if spot:l.spot_size=math.radians(spot);l.spot_blend=blend
    o=D.objects.new('l',l);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
def text(s,x,y,z,size,m,rot,font=None,ex=.004,al='CENTER'):
    c=D.curves.new('t','FONT');c.body=s;c.size=size;c.extrude=ex;c.align_x=al;c.align_y='CENTER';c.materials.append(m)
    if font:c.font=D.fonts.load(font,check_existing=True)
    o=D.objects.new('t',c);bpy.context.scene.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=rot;return o
WARM=(1,.62,.27);BLUE=(.35,.52,1)
class Town:
    def __init__(s,font=None,poster=None):
        s.fog=[];wet=dirt(mat('asphalt',(.018,.02,.024),.2,spec=.6),(.032,.034,.038),.9,.25,.012,(.04,.42));side=dirt(mat('paving',(.07,.07,.072),.4),(.035,.036,.04),1.3,.4,.01,(.12,.6));dark=mat('dark metal',(.02,.022,.024),.45,.6);wood=dirt(mat('old wood',(.10,.055,.03),.55),(.045,.025,.014),6,.4,.004);glass=s.glass=D.materials.new('glass');glass.use_nodes=True;n=glass.node_tree.nodes;l=glass.node_tree.links.new;n.remove(n['Principled BSDF']);a=n.new('ShaderNodeBsdfTransparent');a.inputs[0].default_value=(.93,.95,.95,1);g=n.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.02;x=n.new('ShaderNodeMixShader');fr=n.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.3;l(fr.outputs[0],x.inputs[0]);l(a.outputs[0],x.inputs[1]);l(g.outputs[0],x.inputs[2]);l(x.outputs[0],n['Material Output'].inputs[0])
        s.dark=dark
        obj('road',[(-4,-40,0),(4,-40,0),(4,120,0),(-4,120,0)],[(0,1,2,3)],wet)
        for q in(-1,1):box(min(q*4,q*6.3),max(q*4,q*6.3),-40,120,-.1,.13,side,.02)
        for y in range(-30,110,9):box(-.07,.07,y,y+3,0,.004,mat('paint',(.32,.29,.2),.5))
        B=[brick('b1',(.16,.062,.042),(.10,.04,.03)),brick('b2',(.12,.085,.06),(.08,.055,.042)),brick('b3',(.075,.07,.07),(.05,.048,.05)),dirt(mat('plaster',(.17,.16,.14),.8),(.09,.085,.075),2,.3)]
        win=mat('window dark',(.006,.008,.012),.06,spec=.9);lit=mat('window lit',(.02,.015,.01),.5,em=(1,.55,.22),es=1.1);frame=mat('frame',(.10,.09,.08),.6)
        def house(q,y0,y1,h,m,shop=True,lits=()):       # q -1 left, 1 right
            X=q*6.3;x0,x1=sorted((X,X+q*8));box(x0,x1,y0,y1,0,h,m);box(*sorted((X-q*.22,X+q*.3)),y0-.03,y1+.03,h-.35,h+.12,frame,.03);k=0
            nw=max(2,int((y1-y0)/1.9));z=3.7
            def w(yc,z,ww,hh,mm):box(*sorted((X-q*.05,X+q*.1)),yc-ww/2-.08,yc+ww/2+.08,z-.08,z+hh+.08,frame,.01);box(*sorted((X-q*.056,X+q*.1)),yc-ww/2,yc+ww/2,z,z+hh,mm);box(*sorted((X-q*.075,X)),yc-.02,yc+.02,z,z+hh,frame);box(*sorted((X-q*.075,X)),yc-ww/2,yc+ww/2,z+hh*.5-.02,z+hh*.5+.02,frame);box(*sorted((X-q*.16,X)),yc-ww/2-.12,yc+ww/2+.12,z-.14,z-.07,frame)
            while z+1.6<h:
                for i in range(nw):w(y0+(i+.5)*(y1-y0)/nw,z,.95,1.5,lit if k in lits else win);k+=1
                z+=2.9
            if shop:
                yy=(y0+y1)/2;L_=(y1-y0)
                box(*sorted((X-q*.056,X+q*.1)),y0+.5,y1-1.9,.7,2.5,win);box(*sorted((X-q*.1,X)),y0+.35,y1-1.75,.55,.7,frame);box(*sorted((X-q*.07,X)),y1-1.5,y1-.5,.13,2.4,wood);box(*sorted((X-q*.14,X)),y0+.2,y1-.2,2.72,3.25,wood,.02)
        house(-1,13,20,7.2,B[1],lits=(2,));house(-1,20.2,28,10,B[0]);house(-1,28.3,37,6.8,B[2],lits=(1,));house(-1,-6,4.9,6.9,B[0]);house(-1,-18,-6.2,9.8,B[3])
        house(1,-3.5,5.4,7.1,B[2]);house(1,5.6,13,10,B[0],lits=(5,));house(1,13.3,21,6.8,B[3]);house(1,21.2,30,9.8,B[1],lits=(3,));house(1,-16,-3.7,9.7,B[1])
        for q in(-1,1):
            for i in range(5):house(q,37.5+i*10+(q>0)*2,47+i*10+(q>0)*2,6.8+3*((i+(q>0))%2),B[i%4],lits=(i,))
        # ---- diner
        dw=dirt(mat('diner wall',(.27,.19,.11),.7),(.17,.115,.065),1.2,.2);pan=mat('diner panel',(.075,.10,.085),.5);fl=mat('diner floor',(.10,.075,.055),.25);n,l,b=nodes(fl);c=n.new('ShaderNodeTexChecker');c.inputs['Scale'].default_value=2.6;c.inputs[1].default_value=(.16,.13,.10,1);c.inputs[2].default_value=(.045,.03,.025,1);t=n.new('ShaderNodeTexCoord');l(t.outputs['Object'],c.inputs[0]);l(c.outputs[0],b.inputs['Base Color'])
        box(BACK,FRONT,Y0,Y1,0,.14,fl);box(BACK-.2,FRONT,Y0,Y1,3.15,3.3,dw);box(BACK-.2,BACK,Y0,Y1,0,3.2,dw);box(BACK,FRONT,Y0-.1,Y0,0,3.2,dw);box(BACK,FRONT,Y1-.05,Y1+.05,0,3.2,dw);box(BACK,BACK+.03,Y0,Y1,.14,1.15,pan)
        f=B[1];T_=.18;F0,F1=FRONT-T_,FRONT
        for y0,y1,z0,z1 in((Y0,DOOR[0],0,3.3),(DOOR[1],WY[0],0,3.3),(WY[1],Y1,0,3.3),(WY[0],WY[1],0,.85),(WY[0],WY[1],2.6,3.3),(DOOR[0],DOOR[1],2.35,3.3)):box(F0,F1,y0,y1,z0,z1,f)
        box(F0-.2,F1,Y0,Y1,3.3,6.9,B[1]);[box(FRONT,FRONT+.06,Y0+.7+i*2.1,Y0+1.7+i*2.1,4,5.5,win) for i in range(4)];box(FRONT-.1,FRONT+.2,Y0,Y1,6.6,7,frame,.03)
        box(F0+.07,F0+.085,WY[0],WY[1],.85,2.6,glass,name='pane')
        for y in(WY[0],WY[0]+1.63,WY[0]+3.27,WY[1]):box(F0,F1+.03,y-.035,y+.035,.85,2.6,dark)
        for z in(.85,2.6):box(F0,F1+.05,WY[0],WY[1],z-.04,z+.04,dark)
        sg=box(FRONT,FRONT+.22,Y0+.6,Y1-.6,2.78,3.32,wood,.02);text('DINER',FRONT+.235,(Y0+Y1)/2,3.05,.42,mat('sign',(.5,.4,.25),.5,em=(1,.6,.25),es=.55),(pi/2,0,pi/2),font)
        s.door=box(0,.05,0,DOOR[1]-DOOR[0]-.04,.14,2.33,wood,.01,'door');s.dg=box(-.004,.054,.16,.80,1.1,2.1,glass,name='doorglass');s.dg.parent=s.door;s.door.location=(FRONT-.1,DOOR[0]+.02,0)
        box(BACK+1.15,BACK+1.75,6.4,12.4,.14,1.16,pan,.02);box(BACK+1.08,BACK+1.85,6.3,12.5,1.16,1.22,wood,.015)
        # shelf, bottles, coffee machine, cups
        for z in(1.55,1.95):box(BACK,BACK+.28,10.2,12.6,z,z+.03,wood)
        for i in range(17):turn([(0,0),(.035,0),(.036,.13),(.013,.17),(.013,.22),(0,.22)],BACK+.14,10.35+i*.135,1.58+.40*(i%2),mat('bottle%d'%(i%4),[(.10,.03,.01),(.02,.06,.03),(.14,.12,.09),(.05,.02,.02)][i%4],.15),14)
        cm=mat('steel',(.5,.5,.5),.25,1);box(BACK+.1,BACK+.55,6.7,7.4,1.0,1.65,cm,.03);box(BACK,BACK+.7,5.4,8,.14,1.0,pan,.01)
        cup=mat('cup',(.55,.5,.42),.3);s.cups=[]
        def table(x,y):
            turn([(0,0),(.25,0),(.25,.03),(.03,.05),(.03,.70),(0,.7)],x,y,.14,dark);turn([(0,.70),(.42,.70),(.425,.735),(.42,.745),(0,.745)],x,y,.14,wood,48)
            for dy in(-.75,.75):
                box(x-.2,x+.2,y+dy-.2,y+dy+.2,.58,.62,wood,.01);g=1 if dy>0 else -1;box(x-.2,x+.2,y+dy+g*.17,y+dy+g*.2,.62,1.12,wood,.01)
                for a in(-.17,.17):
                    for b_ in(-.17,.17):box(x+a-.015,x+a+.015,y+dy+b_-.015,y+dy+b_+.015,.14,.58,wood)
            turn([(0,0),(.028,0),(.04,.075),(.036,.075),(.026,.006),(0,.006)],x+.12,y-.1,.885,cup,24);turn([(0,.055),(.036,.055)],x+.12,y-.1,.885,mat('coffee',(.02,.008,.004),.05),24)
        s.tables=[(-7.35,8.3),(-7.35,10.9),(-8.7,12.0)]
        for t_ in s.tables:table(*t_)
        turn([(0,0),(.028,0),(.04,.075),(.036,.075),(.026,.006),(0,.006)],BACK+1.5,8.0,1.22,cup,24)
        s.pend=[]
        for x,y in((-7.6,8.3),(-7.6,10.9),(-9.9,7.6),(-9.9,9.4),(-9.9,11.2)):
            tube([(x,y,3.15),(x,y,2.42)],.006,dark);turn([(.02,.17),(.05,.15),(.14,0),(.135,0),(.045,.14)],x,y,2.27,mat('shade',(.12,.05,.02),.4),32);turn([(0,-.03),(.03,-.02),(.035,.02),(0,.06)],x,y,2.32,mat('bulb warm',(1,.7,.4),.5,em=(1,.58,.24),es=26),16);s.pend.append(light('POINT',(x,y,2.22),(x,y,0),(1,.60,.28),24,.05))
        # flip clock on the back wall
        ck=mat('clock case',(.09,.075,.06),.35);cy=s.clock=(BACK+.16,8.6,2.15);box(BACK,BACK+.13,cy[1]-.36,cy[1]+.36,1.95,2.35,ck,.03);fl_=mat('flap',(.012,.012,.012),.5);ink=mat('ink',(.75,.68,.52),.6,em=(1,.8,.5),es=.12);s.digits={}
        for i,(y,opts) in enumerate(((cy[1]-.235,'3'),(cy[1]+.02,'1'),(cy[1]+.225,'67'))):   # seen from the room, left is -y
            box(BACK+.13,BACK+.137,y-.098,y+.098,2.0,2.30,fl_,.006)
            for ch in opts:s.digits[ch+str(i)]=text(ch,BACK+.139,y,2.15,.30,ink,(pi/2,0,pi/2),font,.0005)
        for z in(2.10,2.2):turn([(0,0),(.012,0),(.012,.003)],BACK+.135,cy[1]-.105,z,ink,12).rotation_euler=(0,0,0)
        s.flap=box(0,.003,-.098,.098,-.15,0,fl_,name='flip');s.flap.location=(BACK+.145,cy[1]+.225,2.15);box(BACK+.138,BACK+.141,cy[1]-.34,cy[1]+.34,2.148,2.152,mat('gap',(0,0,0),1))
        # ---- THE streetlight, telephone poles, wires, car
        x,y=LAMP;g_=1 if x>0 else -1;tube([(x+g_*q,y,z) for q,z in((.75,.1),(.75,4.3),(.7,4.62),(.5,4.8),(.2,4.83),(0,4.78))],.05,dark);turn([(0,0),(.16,0),(.15,.12),(.09,.2),(.075,.9),(.05,1)],x+g_*.75,y,.13,dark,20);turn([(.05,.2),(.09,.17),(.26,.02),(.27,0),(.25,0),(.07,.15)],x,y,4.55,mat('lamp shade',(.03,.04,.035),.4,.5),36);s.bulbm=mat('street bulb',(1,.7,.4),.5,em=(1,.60,.24),es=70);turn([(0,-.05),(.06,-.03),(.075,.03),(.05,.1),(0,.12)],x,y,4.56,s.bulbm,20)
        s.lamp=light('SPOT',(x,y,4.5),(x,y,0),WARM,2400,.06,132,blend=.75);s.fog.append([(x,y,4.5),(1,.55,.22),1.0,'lamp'])
        for px,py in((POLE[0],POLE[1]),(-4.6,27),(-4.6,50),(4.8,38)):
            tube([(px,py,0),(px+.02,py,7.6)],.13,wood,n=16);box(px-.9,px+.9,py-.05,py+.05,6.9,7.02,wood)
        for dx in(-.8,-.3,.3,.8):
            for a,b in(((POLE[0],-30),POLE),(POLE,(-4.6,27)),((-4.6,27),(-4.6,50))):tube([(a[0]+dx,a[1]+(b[1]-a[1])*i/10,7.05-1.1*(1-(i/5-1)**2)) for i in range(11)],.012,dark,n=4)
        for x,y in((-3.7,24),(3.7,33),(-3.7,48),(3.7,62)):
            q=1 if x>0 else -1;tube([(x+q*.9,y,0),(x+q*.9,y,4.6),(x,y,4.8)],.05,dark,n=8);turn([(0,-.05),(.09,0),(0,.1)],x,y,4.6,mat('far bulb',(1,.7,.4),.5,em=(1,.6,.24),es=40),12);light('SPOT',(x,y,4.5),(x,y,0),WARM,420,.1,130);s.fog.append([(x,y,4.5),(1,.55,.22),.55,'far'])
        s.car();s.fog.append([(FRONT+.3,9.7,1.9),(1,.55,.24),.32,'diner'])
        for m_ in(light('AREA',(-FRONT-14,60,26),(0,0,0),BLUE,5200,16),light('AREA',(10,-34,20),(0,4,0),BLUE,2100,12)):m_.data.specular_factor=.12      # cold night light from both ends
        # the poster on the telephone pole (picture made separately: assets/graphics/poster.png)
        px,py=POLE;n_=9;r_=.24;v=[(px+r_*sin(a)*1.0,py-.09+r_*cos(a),1.62+dz) for dz in(-.265,.265) for a in[(i/(n_-1)-.5)*1.62 for i in range(n_)]];pm=mat('poster',(.8,.8,.8),.75);s.poster=obj('poster',v,[(i,i+1,n_+i+1,n_+i) for i in range(n_-1)],pm,True);u=s.poster.data.uv_layers.new()
        for li,lp in enumerate(s.poster.data.loops):q_=lp.vertex_index;u.data[li].uv=(1-(q_%n_)/(n_-1),q_//n_)
        import os
        if poster and os.path.exists(poster):N_,L_2,B_=nodes(pm);ti=N_.new('ShaderNodeTexImage');ti.image=D.images.load(poster);L_2(ti.outputs[0],B_.inputs['Base Color'])
        s.poster.rotation_euler=(0,0,0)
        s.spoon=turn([(0,0),(.004,.002),(.0035,.11),(.006,.118),(.014,.135),(.016,.15),(.010,.165),(0,.17)],0,0,0,cm,14);s.spoon.scale=(1.9,.6,1.25)
        s.bag=turn([(0,-.24),(.09,-.235),(.125,-.2),(.13,0),(.125,.2),(.09,.235),(0,.24)],0,0,0,mat('bag',(.014,.014,.017),.7),24);s.bag.rotation_euler=(pi/2,0,0)
        w=D.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;q=w.node_tree.nodes['Background'];q.inputs[0].default_value=(.16,.25,.5,1);q.inputs[1].default_value=.035
    def car(s,x=3.0,y=13.5):
        p=mat('car paint',(.035,.045,.06),.18,.4,spec=.8);g=mat('window dark');k=mat('rubber',(.012,.012,.012),.7);P=[(-2.2,.35),(-2.25,.75),(-1.45,.92),(-.75,1.40),(.65,1.42),(1.35,.98),(2.15,.88),(2.2,.38)];n=len(P);v=[(x+sx*(.86 if z<1 else .66),y+a,z) for sx in(-1,1) for a,z in P];f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)];obj('car',v,f,p,bev=.07)
        for sx in(-1,1):obj('cw',[(x+sx*.80,y-1.15,.97),(x+sx*.70,y-.68,1.33),(x+sx*.70,y+.58,1.35),(x+sx*.80,y+1.05,1.0)],[(0,1,2,3)],g)
        obj('cb',[(x-.68,y-1.42,.97),(x+.68,y-1.42,.97),(x+.56,y-.80,1.38),(x-.56,y-.80,1.38)],[(0,1,2,3)],g)
        for sx in(-.78,.78):
            for a in(-1.4,1.4):o=turn([(0,-.1),(.32,-.1),(.34,0),(.32,.1),(0,.1)],0,0,0,k,28);o.rotation_euler=(0,pi/2,0);o.location=(x+sx,y+a,.33)
    def set(s,lamp=1,minute=6,flip=0):       # lamp 0..1, minute 6 or 7, flip 0..1 = the paper flap falling
        s.lamp.data.energy=2400*lamp;nodes(s.bulbm)[2].inputs['Emission Strength'].default_value=70*lamp+.3
        for f in s.fog:
            if f[3]=='lamp':f[2]=lamp
        s.digits['62'].hide_render=minute!=6;s.digits['72'].hide_render=minute!=7;s.flap.hide_render=not 0<flip<1;s.flap.rotation_euler=(0,-pi+pi*flip,0)
