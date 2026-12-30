"""EPISODE 1, one walk through DANIEL'S EYES. film.py still 0,1.5,3 <out> | film.py frames <first> <last> <out>   env RES SPP THREADS STEP"""
import sys,os,math,time,json;import numpy as np,cv2;sys.path.insert(0,'shared');sys.path.insert(0,'POV/src');OUT=sys.argv[-1];os.makedirs(OUT,exist_ok=True)
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
import town as W;W.LAMP=(-3.3,4.1);W.POLE=(-4.55,.9)
import people as P,post,OpenImageIO as oi;from mathutils import Vector as V,Quaternion as Q;from scipy.interpolate import PchipInterpolator as PC
import lids
E=os.environ;S=bpy.context.scene;D=bpy.data;sin,cos,pi=math.sin,math.cos,math.pi;ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))));mix=lambda a,b,k:a+(b-a)*k
T=json.load(open('POV/src/time.json'));LN={l['id']:l for l in T['lines']};G1,G2,CLK,SIR,END=T['gone1'],T['gone2'],T['clock'],T['siren'],T['end']
RED,WARM,COLD=(1,.07,.028),(1,.60,.28),(.42,.58,1)
town=W.Town('../BRAINQUAKE_BLIND_SPOT/film52/src/fonts/space-grotesk-700.ttf','POV/assets/poster.png')
def em(n,c,e):b=W.nodes(D.materials[n])[2];b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
for o in D.objects:
    if o.type=='LIGHT' and o.data.type=='AREA' and o.data.energy>1000:o.data.specular_factor=.03
FAR=[o for o in D.objects if o.type=='LIGHT' and o.data.type=='SPOT' and o is not town.lamp];FARE=[o.data.energy for o in FAR]
# rain drops on the diner window
import random;R=random.Random(8);gm=D.materials.new('drop');gm.use_nodes=True;n=gm.node_tree.nodes;gl=n.new('ShaderNodeBsdfGlass');gl.inputs['IOR'].default_value=1.33;gl.inputs['Roughness'].default_value=0;gm.node_tree.links.new(gl.outputs[0],n['Material Output'].inputs[0]);dv,df=[],[]
for _ in range(520):
    y,z,r=R.uniform(7.4,12.1),R.uniform(.95,2.55),.0028+.0065*R.random()**3;st=1+(R.random()<.12)*R.uniform(1,5);b=len(dv)
    for i in range(5):
        a=i/4*pi/2
        for j in range(10):p=j/10*2*pi;dv.append((-6.296+.45*r*sin(a),y+r*cos(a)*cos(p),z+r*cos(a)*sin(p)*st))
    df+=[(b+i*10+j,b+i*10+(j+1)%10,b+(i+1)*10+(j+1)%10,b+(i+1)*10+j) for i in range(4) for j in range(10)]
drops=W.obj('drops',dv,df,gm,True)
# name tag on Daniel's bag
tg=W.mat('tag',(.80,.76,.66),.6);sm=town.spoon.data.materials[0].copy();town.spoon.data.materials[0]=sm;b_=W.nodes(sm)[2];b_.inputs['Emission Color'].default_value=(1,.8,.55,1);b_.inputs['Emission Strength'].default_value=.22
tag=W.box(-.115,.115,-.052,.052,0,.004,tg,.002,'tag');tx=W.text('DANIEL',0,-.002,.0046,.056,W.mat('tagink',(.02,.02,.025),.6),(0,0,0),'POV/assets/p8.ttf',.0003);tx.parent=tag
WHO={'YOU':P.daniel,'KEEPER':P.keeper,'MISSING':P.missing,'R0':lambda:P.resident(0),'R1':lambda:P.resident(1),'R2':lambda:P.resident(2)};cast={};used=set()
def who(n):
    if n not in cast:cast[n]=WHO[n]()
    used.add(n);cast[n].hide(False);return cast[n]
L=[W.light('AREA',(0,0,9),(0,0,0),(1,1,1),0,.5) for _ in range(4)]
def lit(i,loc,to,c,e,s=.5):o=L[i];o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();o.data.color=c;o.data.energy=e;o.data.size=s
# ---------- the walk: t, head position, what the eyes look at, lens, walking speed 0..1
LP=(-3.3,4.1,1.35);DR=(-5.75,6.12,1.62);CK=(-11.0,8.6,2.14);KP=(-10.48,8.0,1.66);PO=(-4.55,1.06,1.62)
KEYS=[[ # cold open: at the window
(-.6,(-7.55,9.95,1.74),(-3.3,4.1,1.6),46,.5),(1.0,(-7.05,9.42,1.71),(-3.3,4.1,1.5),58,.35),(G1,(-6.68,9.10,1.69),LP,70,.1),(G1+.35,(-6.62,9.06,1.69),(-3.3,4.1,1.3),70,0),(G1+1.4,(-6.58,9.02,1.69),(-3.2,3.9,1.5),66,0)],
[ # arrival
(3.6,(-3.05,14.9,1.62),(-3.5,4.5,2.9),30,1),(4.5,(-3.25,13.5,1.62),(-3.4,4.2,2.2),30,1),(5.05,(-3.42,12.65,1.62),(-3.30,12.02,.62),31,1),(5.95,(-3.65,11.35,1.62),(-3.50,10.66,.62),33,.9),(6.5,(-3.95,10.4,1.64),(-5.6,7.0,1.6),31,.9),(7.4,(-4.45,8.9,1.70),DR,34,.7),(8.3,(-4.60,8.05,1.74),(DR[0],DR[1],1.66),40,.25),(9.5,(-5.02,7.42,1.75),(DR[0],DR[1],1.67),44,.1),(10.3,(-5.1,7.2,1.75),(-6.6,6.0,1.5),40,.4)],
[ # diner, counter
(9.9,(-6.75,6.15,1.78),(-9.5,10.5,1.35),27,.8),(10.7,(-7.6,6.55,1.78),(-8.2,11.6,1.1),27,.8),(11.5,(-8.45,7.25,1.76),(-10.4,8.3,1.6),30,.6),(12.6,(-8.80,7.72,1.73),KP,38,.15),(14.0,(-8.80,7.45,1.72),KP,42,.2),(14.9,(-8.92,7.70,1.72),(KP[0],8.02,1.64),43,0),(15.5,(-8.90,7.98,1.74),CK,44,.1),(16.2,(-8.92,7.96,1.74),(-10.98,8.5,2.1),44,.1),(16.9,(-9.0,8.12,1.72),(KP[0],8.20,1.70),40,.15),(18.2,(-9.10,7.98,1.70),(KP[0],8.17,1.70),42,.15),(19.3,(-9.14,7.66,1.71),(KP[0],8.10,1.70),45,.15),(CLK-.75,(-8.98,8.15,1.76),CK,48,.2),(CLK+.1,(-9.08,8.36,1.83),CK,62,.1),(CLK+.8,(-9.12,8.42,1.84),CK,64,0),
(CLK+1.55,(-9.0,8.75,1.72),(-7.7,10.2,1.15),28,.3),(CLK+2.15,(-8.86,9.05,1.62),(-7.74,8.18,.90),56,.2),(CLK+2.9,(-8.62,9.05,1.42),(-7.93,8.25,.22),58,.15),(CLK+3.5,(-8.35,9.45,1.70),(-5.6,8.2,1.6),32,.7),(CLK+4.2,(-7.40,9.62,1.73),(-3.3,4.1,1.7),38,.6),(G2-.9,(-6.88,9.26,1.70),LP,54,.25),(G2,(-6.68,9.10,1.69),LP,66,.1),(G2+.45,(-6.64,9.04,1.69),(-3.3,4.1,1.3),62,0),
(G2+1.0,(-6.64,8.55,1.70),(-6.3,6.3,1.5),32,1),(G2+1.7,(-6.66,6.75,1.68),(-5.2,5.75,1.5),28,1),(G2+2.2,(-6.05,6.10,1.66),(-3.5,4.4,1.4),28,1),(G2+3.0,(-4.55,5.55,1.62),(-3.2,4.0,1.1),30,1),(G2+3.6,(-3.75,5.15,1.62),(-1.2,-3,1.5),30,.5),(G2+4.25,(-3.55,4.95,1.62),(1.8,6.2,1.7),30,.25),(G2+4.9,(-3.50,4.85,1.62),(-.6,14.,1.6),30,.3),(G2+5.5,(-3.55,4.80,1.62),(-5.3,6.3,1.6),34,.2),(G2+6.2,(-3.62,4.86,1.63),(DR[0]+.35,6.05,1.66),42,.05),(G2+7.95,(-4.18,5.12,1.63),(DR[0]+.35,6.05,1.66),47,0),
(G2+9.0,(-3.75,4.60,1.62),(-3.5,1.2,1.8),32,.3),(G2+9.6,(-3.62,4.0,1.62),(-4.5,1.1,1.65),34,.5),(G2+10.4,(-4.05,2.75,1.64),PO,38,.5),(G2+11.4,(-4.40,1.95,1.65),(PO[0],PO[1],1.665),42,.2),(G2+12.5,(-4.47,1.72,1.62),(PO[0],PO[1],1.65),46,.05),(G2+13.2,(-4.49,1.66,1.57),(PO[0],PO[1],1.475),52,0),(G2+14.1,(-4.52,1.56,1.55),(PO[0],PO[1],1.47),58,0),(G2+16.0,(-4.15,1.85,1.66),(-3.35,3.9,3.7),32,.2),(END+.3,(-4.25,1.95,1.68),(-3.3,4.1,4.3),36,.1)]]
CUTS=[0,3.72,10.08,END]                         # the lids are closed on these
def prep(K):
    t=np.array([k[0] for k in K]);A=[]
    for k in K:
        d=V(k[2])-V(k[1]);y=math.atan2(d.y,d.x);y=y if not A else A[-1][3]+((y-A[-1][3]+pi)%(2*pi)-pi);A.append([*k[1],y,math.atan2(d.z,math.hypot(d.x,d.y)),k[3],k[4],d.length])
    return PC(t,np.array(A)),t
PA=[prep(K) for K in KEYS];TG=np.arange(0,END+1,1/60);PH=[]
for (f,ts) in PA:sp=np.clip(f(np.clip(TG,ts[0],ts[-1]))[:,6],0,1);PH.append(np.cumsum(np.where(sp>.02,1.35+.75*sp,0))/60)
def seg(t):return max(i for i in range(3) if CUTS[i]<=t+1e-6)
def pose(t):
    i=seg(t);f,ts=PA[i];x,y,z,yaw,pit,lens,sp,dist=f(min(max(t,ts[0]),ts[-1]));w=float(np.interp(t,TG,PH[i]))*2*pi;run=1.6 if G2+.7<t<G2+3.4 else 1
    b=sp*run;idle=1-min(1,sp*1.4);z+=.026*b*sin(w)*-1+.006*sin(t*1.5)+.010*idle*sin(t*1.9);side=.020*b*sin(w/2);x+=side*-sin(yaw)+.004*sin(t*.9)+.045*idle*sin(t*1.15+.6)*-sin(yaw);y+=side*cos(yaw)+.045*idle*sin(t*1.15+.6)*cos(yaw);k=38/lens
    yaw+=k*(.006*sin(t*.83)+.004*sin(t*1.9+1)+.007*b*sin(w/2+.5));pit+=k*(.006*sin(t*1.13+2)+.003*sin(t*2.3)+.008*b*sin(w+.6));roll=.010*sin(t*.7)+.012*b*sin(w/2)-.10*float(f.derivative()(min(max(t,ts[0]),ts[-1]))[3])*.22
    return V((x,y,z)),yaw,pit,max(-.14,min(.14,roll)),lens,dist
def quat(yaw,pit,roll):d=V((cos(yaw)*cos(pit),sin(yaw)*cos(pit),sin(pit)));return d.to_track_quat('-Z','Y')@Q((0,0,1),roll)
cd=D.cameras.new('c');cam=D.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cd.sensor_fit='HORIZONTAL';cd.clip_start=.03;cam.rotation_mode='QUATERNION'
def flick(t,g):
    u=t-g
    for a,b,v in((-1.30,-1.24,.35),(-1.02,-.97,.12),(-.92,-.88,.5),(-.55,-.42,.08),(-.36,-.30,.45),(-.07,.13,0),(.20,.24,.6),(.24,.31,.05)):
        if a<=u<b:return v
    return 1.
def talk(i,t):
    l=LN[i];u=(t-l['t'])*30
    if 0<=u<len(l['env'])-1:j=int(u);return mix(l['env'][j],l['env'][j+1],u-j)
    return 0
dirn=lambda a,b:math.degrees(math.atan2(b[0]-a[0],-(b[1]-a[1])))
ARM=dict(up=8,fw=22,tw=-50,sh=-6)
def easy(p,**k):                   # hang the arms naturally
    A={**ARM,**k}
    for q,g in(('.L',1),('.R',-1)):p.rot('clavicle'+q,(0,1,0),g*A['sh']);p.rot('upperarm01'+q,(1,0,0),A['up']);p.rot('lowerarm01'+q,(1,0,0),A['fw']);p.rot('lowerarm02'+q,(0,0,1),g*A['tw'])
def keeper(t,x,y,z,to,ids,pit=0,yaw=0):
    p=who('KEEPER');p.stand(t*.3,-1);easy(p);p.look(yaw,pit-3,0,0);v=max(talk(i,t) for i in ids);p.face(jawOpen=.36*v,mouthFunnel=.2*v,browInnerUp=.7);p.both(mouthLowerDown=.25*v,browDown=.1,eyeBlink=max(0,1-abs((t*.31)%1-.5)/.025));p.place(x,y,z,dirn((x,y),to));return p.eyez-p.z0+z
def missing(t,g):
    if t<g-.02:m=who('MISSING');m.stand(t*.22);easy(m,up=1,fw=7,tw=-35);m.look(0,3);m.place(-3.28,4.06,0,dirn((-3.28,4.06),(-5.5,8.5))+18)
def residents(t):
    for i,(x,y,a) in enumerate(((-7.35,7.55,180),(-7.35,11.65,0),(-8.7,11.25,180))):q=min(t,CLK+.05);r=who('R%d'%i);r.sit(ph=q*.2+i*.3);r.look(3*sin(q*.7+i*2),-12+3*sin(q*.5+i));r.place(x,y,.14,a)
def state(t):
    """lights and people for this moment -> fog settings"""
    red=t<3.72 or t>=CLK+.12;f=flick(t,G1) if t<3.72 else flick(t,G2) if t<END-1.5 else 1.
    if t>END-1.3:f=1 if not(END-1.05<t<END-.98 or END-.72<t<END-.62 or END-.42<t<END-.36 or t>END-.12) else .04
    c=WARM;pov=t<3.72 or CLK+3<t<G2+1.8;town.lamp.data.color=c;town.lamp.data.energy=(1900 if pov else 1250)*f;em('street bulb',(1,.6,.24),58*f+.2);em('far bulb',(1,.6,.24),26);em('ink',RED if t>=CLK+.1 else (1,.8,.5),1.5 if t>=CLK+.1 else .35);em('sign',(1,.6,.25),.6);em('window lit',(1,.55,.22),.8)
    for o,e in zip(FAR,FARE):o.data.color=c;o.data.energy=e*.7
    k=.12 if t<3.72 else 1. if t<CLK+.05 else (.3 if t<CLK+.10 else .05 if t<CLK+.18 else .7 if t<CLK+.24 else .25 if t<CLK+.30 else .75 if t<CLK+3.2 else mix(.75,.22,ss(CLK+3.2,CLK+4.6,t)))
    for o in town.pend:o.data.energy=8.5*k*(1.5 if o.location.y<8 and o.location.x<-9 else 1);o.data.color=WARM
    em('bulb warm',(1,.58,.24),20*k+.5)
    town.digits['62'].hide_render=t>=CLK+.065;town.digits['72'].hide_render=t<CLK+.065;u=(t-CLK)/.13;town.flap.hide_render=not 0<u<1;town.flap.rotation_euler=(0,-pi+pi*min(1,max(0,u)),0)
    for i in range(4):L[i].data.energy=0
    L[3].data.specular_factor=1
    if 9.5<t<12.4:lit(3,(-8.6,9.8,2.95),(-8.4,10.2,0),WARM,60*(1-ss(11.4,12.3,t)),1.6)
    town.door.rotation_euler=(0,0,0);tag.location=town.bag.location=town.spoon.location=(0,0,-5);drops.hide_render=not(t<3.72 or CLK+1.2<t<G2+1.8);sg=seg(t);kw={}
    if sg==0:missing(t,G1);kw=dict(dens=.024,inside=.9,rain=1);lit(0,(-7.6,8.4,2.6),(-6.6,9.4,1.4),COLD,2,.6)
    elif sg==1:
        P_,yaw,*_=pose(t);e=keeper(t,-5.72,6.12,.13,(P_.x,P_.y),['s1'],2,14*sin(t*.5)-26*ss(9.5,9.9,t));town.door.rotation_euler=(0,0,-1.75)
        lit(0,(-6.75,5.95,2.25),(-5.8,6.12,1.5),(1,.55,.22),34,.3);lit(1,(-5.55,4.9,2.0),(-5.72,6.12,e),(1,.60,.30),2.2,.12);lit(2,(-3.2,8.8,3.4),(-5.7,6.2,1.0),COLD,9,.8);kw=dict(dens=.034)
        if t<6.9:
            d=who('YOU');w=float(np.interp(t,TG,PH[1]));d.walk(w/2);d.look(0,-20);h=math.degrees(yaw)+90;h=dirn((-3.05,14.9),(-3.65,11.35));a=math.radians(h-90);fw=V((cos(a),sin(a),0));d.place(P_.x-fw.x*.30,P_.y-fw.y*.30,-.10,h);q=d.hand('.L')
            town.bag.location=(q.x,q.y,q.z-.20);town.bag.rotation_euler=(pi/2,0,math.radians(h));L[3].data.specular_factor=0;lit(3,(P_.x+.5,P_.y-1.2,2.5),(q.x,q.y,q.z),(1,.72,.46),16*ss(4.5,5.0,t)*(1-ss(6.1,6.6,t)),.4)
    else:
        if t<G2+2:residents(t);kw=dict(inside=60,rain=0)
        if t<CLK+1.2:
            e=keeper(t,-10.46,8.0,.14,(-8.9,7.85),['s2'],-5+5*ss(12.4,12.9,t)-6*ss(18.2,18.8,t),-10*ss(13.9,14.5,t)+24*ss(14.8,15.3,t)-14*ss(16.6,17.1,t));lit(0,(-9.75,8.95,2.5),(-10.46,8,e-.1),(1,.58,.27),2.6*k,.10);lit(1,(-10.85,7.2,2.0),(-10.46,8,e),COLD,6,.25);lit(2,(-9.9,8.9,2.95),(-11.0,8.7,2.1),(1,.7,.4),1.6*(k if t<CLK+.4 else .6),.2)
        if red and t<G2+2.2:lit(3,(-6.45,9.6,2.5),(-8.0,8.7,.5),COLD,26,.7);lit(1,(-8.6,8.9,2.6),(-7.7,8.2,.8),(1,.72,.45),34*(1-ss(CLK+3,CLK+4.2,t)),.25)
        if CLK+.9<t<CLK+3.6:                                            # one spoon falls
            u=(t-(CLK+2.2))*.5 if t<CLK+2.98 else .39+(t-CLK-2.98)*.8;x,y,z=-7.71,8.18,.885;s=town.spoon;s.scale=(2.9,.95,1.45)
            if u<0:tp=ss(-.35,0,u);s.location=(x-.10*tp,y,z+.012);s.rotation_euler=(-pi/2-.25*tp,0,pi/2+.4)
            else:
                h=z-.15;tf=(2*h/9.8)**.5;b=u-tf;zz=z-4.9*u*u if b<0 else .15+max(0,1.35*b-4.9*b*b) if b<.2755 else .15+max(0,.6*(b-.2755)-4.9*(b-.2755)**2);w=min(u,tf+.4);s.location=(x-.12-.30*w,y+.1*min(u,.8),zz+.006);s.rotation_euler=(-pi/2-.25-(6.3 if b>.4 else 6.3*w/(tf+.4)),0,pi/2+.4+1.6*w)
        if CLK+2.6<t<G2+1.6:missing(t,G2);kw=dict(dens=.024,inside=max(.5,(-6.2-pose(t)[0].x)*1.35),rain=.9)
        if t>=G2+1.2:town.door.rotation_euler=(0,0,-1.75*ss(G2+1.05,G2+1.5,t));kw=dict(dens=.026,inside=1.0 if t<G2+2.1 else 0,rain=0 if t<G2+2 else 1)
        if G2+4.8<t<G2+8.9:P_=pose(t)[0];e=keeper(t,-5.42,6.0,.13,(P_.x,P_.y),['s3'],0,5*sin(t*.8));lit(0,(-6.7,6.05,2.2),(-5.4,6,1.5),(1,.55,.22),34,.3);lit(1,(-5.1,4.9,2.0),(-5.42,6,e),(1,.60,.30),2.4,.12);lit(2,(-3.2,8.4,3.0),(-5.4,6,1.2),COLD,9,.8)
        if t>G2+8.5:lit(0,(-3.75,2.6,2.7),PO,(1,.62,.32),4.5*f+.5,.3);lit(1,(-5.6,2.3,2.0),PO,COLD,7,.4);lit(2,(-4.3,2.2,1.4),PO,(1,.86,.76),1.6,.4)
    return kw,c,f
S.render.engine='CYCLES';c=S.cycles;c.samples=int(E.get('SPP',12));c.use_denoising=True;c.max_bounces=5;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=3;c.sample_clamp_direct=20;c.transparent_max_bounces=6;
if E.get('FAST'):c.use_light_tree=False;c.max_bounces=3;c.transparent_max_bounces=4;c.denoising_quality='FAST'
S.render.use_persistent_data=True;S.render.threads_mode='FIXED';S.render.threads=int(E.get('THREADS',1));RX,RY=map(int,E.get('RES','360x640').split('x'));S.render.resolution_x,S.render.resolution_y=RX,RY
vl=S.view_layers[0];vl.use_pass_mist=True;ms=S.world.mist_settings;ms.start=0;ms.depth=90;ms.falloff='LINEAR';I=S.render.image_settings;I.media_type='MULTI_LAYER_IMAGE';I.file_format='OPEN_EXR_MULTILAYER';I.color_depth='16'
[setattr(o,'visible_camera',False) for o in D.objects if o.name.startswith(('pane','doorglass'))];TMP=os.path.join(E.get('TMPDIR','/tmp'),'pov_%d.exr'%os.getpid())
FO=lambda t:float(np.interp(t,[0,3.7,3.72,10,10.1,END],[3.2,3.2,4,3.2,3.4,3.4]))
def frame(t,out):
    used.clear();kw,col,f=state(t);[p.hide(True) for n,p in cast.items() if n not in used]
    p,yaw,pit,roll,lens,dist=pose(t);q0=quat(yaw,pit,roll);cam.location=p;cam.rotation_quaternion=q0;cd.lens=lens;cd.clip_start=.17 if 'YOU' in used else .03;cd.dof.use_dof=True;cd.dof.focus_distance=max(.4,dist);cd.dof.aperture_fstop=FO(t)
    S.render.filepath=TMP;c.seed=int(t*30);bpy.ops.render.render(write_still=True);g_=oi.ImageInput.open(TMP);ch,px,s=[],[],0
    while g_.seek_subimage(s,0):sp=g_.spec();ch+=list(sp.channelnames);px.append(np.array(g_.read_image(format='float')).reshape(sp.height,sp.width,-1));s+=1
    g_.close();px=np.concatenate(px,2);g=lambda q:px[:,:,[j for j,x in enumerate(ch) if q in x][0]];rgb=np.stack([g('Combined.'+q) for q in 'RGB'],2);z=g('Mist')*90
    M=np.array(cam.matrix_world.to_3x3());cv=(np.array(cam.location),M[:,0],M[:,1],-M[:,2],18/lens);fc=(1,.55,.22);w={'lamp':(.42 if t<3.72 or CLK+3<t<G2+1.8 else .34)*f,'far':.22,'diner':.06}
    im=post.finish(rgb,z,cv,[(q[0],fc,w[q[3]]) for q in town.fog],t,fogc=(.011,.015,.027),exp=1.15,**kw)
    # movement blur from the turning head
    t2=min(t+1/115,END-1e-3);t1=max(t-1/115,CUTS[seg(t)]+1e-3)
    if seg(t2)==seg(t):
        K=np.array([[lens/36*RX,0,RX/2],[0,lens/36*RX,RY/2],[0,0,1]]);F=np.diag([1,-1,-1]);acc=0;N=7
        for j in range(N):
            qj=quat(*pose(mix(t1,t2,j/(N-1)))[1:4]);Rj=np.array((qj.inverted()@q0).to_matrix());acc=acc+cv2.warpPerspective(im,K@F@Rj@F@np.linalg.inv(K),(RX,RY),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('f4')
        im=acc/N
    im=im/255.;im=im*.5+im*im*(3-2*im)*.5;y=im.mean(2,keepdims=True);im=np.clip(y+(im-y)*1.12,0,1);cv2.imwrite(out,np.clip(lids.close(im,t)[:,:,::-1]*255,0,255).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    if sys.argv[1]=='still':
        for x in sys.argv[2].split(','):a=time.time();frame(float(x),f'{OUT}/{float(x):05.2f}.jpg');print('ok',x,round(time.time()-a,1),flush=True)
    else:
        a0=time.time();n=0
        for i in range(int(sys.argv[2]),int(sys.argv[3])+1,int(E.get('STEP',1))):
            o=f'{OUT}/{i:05d}.jpg'
            if not os.path.exists(o):frame(i/30,o);n+=1;(n%20==0) and print('frame',i,round((time.time()-a0)/n,1),flush=True)
        print('DONE',flush=True)
