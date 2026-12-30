"""EPISODE 1: every shot, light and movement. One clock (seconds) for everything.
film.py still 0,1,3 <out>   |   film.py frames <first> <last> <out>  (30 per second; skips frames that exist)
env: MH, FU (people data), RES=360x640 SPP=10 STEP=1"""
import sys,os,json,math,time;import numpy as np,cv2;sys.path.insert(0,'shared');os.makedirs(sys.argv[-1],exist_ok=True)
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
import people as P,town as W,post,OpenImageIO as oi;from mathutils import Vector as V
E=os.environ;RX,RY=map(int,E.get('RES','360x640').split('x'));SPP=int(E.get('SPP',10));sin,cos,pi=math.sin,math.cos,math.pi;S=bpy.context.scene
LINES={l['id']:l for l in json.load(open('EP01/audio/lines.json'))}
END=40.;GONE1,GONE2=3.5,22.6                    # the same second of the same night: first seen from the street, later through the window
CUT=[0,4.1,6.5,8.95,10.7,13.95,15.6,17.65,20.3,23.4,25.95,28.45,31.05,33.6,37.05,39.0,40]          # start of every shot
NAME='A street|B seven minutes earlier|C shopkeeper|D diner|E siren sounds|F joke|G clock|H freeze|I window|J runs out|K empty light|L nobody|M pole|N poster|O eyes|P loop'.split('|')
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))));mix=lambda a,b,k:a+(b-a)*k;vm=lambda a,b,k:tuple(mix(x,y,k) for x,y in zip(a,b))
dirn=lambda a,b:math.degrees(math.atan2(b[0]-a[0],-(b[1]-a[1])))
def talk(who,t):
    for l in LINES.values():
        if l['who']==who and l['t']<=t<l['t']+l['d']:
            i=(t-l['t'])*30;j=int(i);e=l['env'];return .5*(e[min(j,len(e)-1)]+e[min(j+1,len(e)-1)])
    return 0
def flicker(t,g):                                # g = second he is gone; in the dark frames he is simply taken away
    u=t-g
    if u<-1.35 or u>.62:return 1.
    for a,b,v in((-1.30,-1.24,.35),(-1.02,-.97,.12),(-.92,-.88,.5),(-.55,-.42,.08),(-.36,-.30,.45),(-.07,.13,0),(.20,.24,.6),(.24,.31,.05)):
        if a<=u<b:return v
    return 1. if u<.13 else .92
town=W.Town('../BRAINQUAKE_BLIND_SPOT/film52/src/fonts/space-grotesk-700.ttf','EP01/assets/graphics/poster.png')
WHO={'DANIEL':P.daniel,'KEEPER':P.keeper,'MISSING':P.missing,'R0':lambda:P.resident(0),'R1':lambda:P.resident(1),'R2':lambda:P.resident(2)};cast={}
def who(n):
    if n not in cast:cast[n]=WHO[n]()
    used.add(n);return cast[n]
used=set();cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cd.sensor_fit='HORIZONTAL';cd.clip_start=.05
KEY,RIM=[W.light('AREA',(0,0,9),(0,0,0),(1,1,1),0,.6) for _ in range(2)]
def lamp(o,loc,to,c,e,s=.6):o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();o.data.color=c;o.data.energy=e;o.data.size=s
def shoot(loc,to,lens,t,focus=None,f=2.8):
    j=.0045*lens/35;loc=V(loc)+V((sin(t*1.1)*.006,sin(t*.8+1)*.006,sin(t*1.3+2)*.004));q=(V(to)-loc).to_track_quat('-Z','Y');cam.location=loc;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=q;cd.lens=lens*1.0
    cd.dof.use_dof=bool(focus);
    if focus:cd.dof.focus_distance=(V(focus)-loc).length;cd.dof.aperture_fstop=f
WARM,COLD=(1,.60,.28),(.45,.62,1);WIN=(-6.78,8.45)           # where Daniel stands at the window
def missing(t,g):
    m=who('MISSING');m.stand(t*.22);m.look(12,2);m.place(3.30,.92,0,-62);m.hide(t>=g-.02 and True)
def atwindow(t):
    d=who('DANIEL');d.stand(t*.25);d.look(10,2);d.place(*WIN,.14,dirn(WIN,W.LAMP))
def residents(t,freeze=99,watch=99,hide=()):
    for i,(x,y,a) in enumerate(((-7.35,7.55,180),(-7.35,11.65,0),(-8.7,11.25,180))):
        r=who('R%d'%i);q=min(t,freeze);r.sit(ph=q*.2+i*.3);k=ss(watch,watch+.5,t);side=(1 if a==180 else -1);r.look((2+3*sin(q*.7+i*2))*(1-k)-side*62*k*-1*(1 if a==180 else 1)*(1),(-14+3*sin(q*.5+i))*(1-k));r.both(eyeWide=.5*k,browDown=0);r.place(x,y,.14,a);r.hide(i in hide)
def face(p,n,t):
    v=talk(n,t);p.face(jawOpen=.42*v,mouthFunnel=.25*v,mouthClose=0);p.both(mouthLowerDown=.3*v)
    b=max(0,1-abs((t*.37+len(p.name)*.21)%1-.5)/.022);p.both(eyeBlink=b)
fogkw={}
def A(t):                                        # street, cold open and loop
    u=t if t<20 else t-END;missing(u,GONE1);atwindow(u);k=(u+1)/5.1
    shoot(vm((4.6,-3.0,1.25),(4.3,-2.35,1.30),k),vm((1.05,3.2,1.95),(1.05,3.2,1.9),k),29,t);lamp(KEY,(1.2,-1.6,2.6),(3.3,.9,1.5),(1,.72,.45),28*flicker(u,GONE1));lamp(RIM,(-9.4,9.6,2.2),(-6.8,9.4,1.6),WARM,260,1.4)
    town.set(flicker(u,GONE1),7);return dict(dens=.021)
def B(t):
    k=(t-4.1)/2.4;d=who('DANIEL');y=19.6-1.25*(t-4.1);d.walk(t*.9);d.look(8*sin(t*1.7),-3);d.both(browInnerUp=.4);d.face(browInnerUp=.5);d.place(-.9,y,0,3)
    h=d.hand('.R');town.bag.location=(h.x-.02,h.y,h.z-.20);shoot((-.35,13.2,1.25),(-.72,y,1.18),40,t,(-.9,y,1.5),4);lamp(KEY,(1.6,14.5,3.2),(-.9,y,1.5),(1,.72,.48),62);lamp(RIM,(-3.4,23,3.6),(-.9,y,1.4),COLD,260,1);town.set(1,6);return dict(dens=.040)
DO=(-6.1,6.12)
def C(t):
    k=(t-6.5)/2.45;p=who('KEEPER');p.stand(t*.3,3);p.look(-4,-2,0,0);face(p,'S',t);p.face(browInnerUp=.7);p.both(browDown=.1);p.place(*DO,.14,72);d=who('DANIEL');d.stand(t*.3);d.place(-4.55,6.12,.13,-92)
    e=p.eyez-p.z0+.14;shoot(vm((-3.72,6.86,1.60),(-3.90,6.80,1.60),k),(-5.95,6.27,e-.07),58,t,(*DO,e),3.2);lamp(KEY,(-5.1,7.5,2.3),(*DO,e),(1,.66,.36),24,.3);lamp(RIM,(-7.9,5.4,1.9),(*DO,e-.3),WARM,12);town.set(1,6);town.door.rotation_euler=(0,0,-1.75);return dict(dens=.018,rain=.7)
CK=(W.BACK+.72,8.0)
def D(t):
    k=(t-8.95)/1.75;residents(t);p=who('KEEPER');p.stand(t*.3,4);p.look(0,-10+6*ss(9.9,10.5,t));p.place(*CK,.14,90);d=who('DANIEL');d.stand(t*.3);d.look(0,2);d.place(W.BACK+2.35,8.0,.14,-90);face(d,'D',t)
    shoot(vm((-6.55,5.45,1.72),(-6.75,5.72,1.70),k),(-9.55,9.35,1.28),24,t);lamp(KEY,(-8.6,8.6,3.0),(-9.2,8.4,1),WARM,38,1.2);lamp(RIM,(-6.6,12.3,2.6),(-8.5,9,1.2),COLD,18,1);town.set(1,6);return dict(inside=60,rain=0)
def Es(t):
    k=(t-10.7)/3.25;p=who('KEEPER');p.stand(t*.3,5);p.look(-6+4*sin(t*.8),-1,3*sin(t*2.1),0);face(p,'S',t);p.face(browInnerUp=.75);p.both(eyeWide=.25*ss(12,12.6,t));p.place(*CK,.14,80);e=p.eyez-p.z0+.14
    shoot(vm((-9.0,7.35,e-.02),(-9.28,7.45,e-.02),ss(-.2,1.2,k)),(CK[0]+.03,8.0,e-.06),66,t,(CK[0]+.1,8,e),2.8);lamp(KEY,(-9.5,8.95,2.55),(*CK,e),(1,.63,.32),17,.35);lamp(RIM,(-10.9,7.0,2.3),(*CK,e),COLD,9,.4);town.set(1,6);return dict(inside=60,rain=0)
def F(t):
    k=(t-13.95)/1.65;d=who('DANIEL');d.stand(t*.3);d.look(-14+16*ss(14.7,15.5,t),1+4*ss(14.7,15.5,t),6*ss(14.6,15,t));d.both(mouthPress=.1);d.face(browInnerUp=.25);b=max(0,1-abs(t-14.62)/.07);d.both(eyeBlink=b);d.place(W.BACK+2.35,8.0,.14,-90);e=d.eyez-d.z0+.14;x=W.BACK+2.35
    shoot(vm((x-1.15,8.95,e),(x-1.06,8.88,e),k),(x+.02,7.98,e-.05),64,t,(x-.08,8,e),2.8);lamp(KEY,(x-.9,7.0,2.45),(x,8,e),(1,.62,.32),15,.35);lamp(RIM,(x+.9,8.9,2.3),(x,8,e),COLD,14,.4);town.set(1,6);return dict(inside=60,rain=0)
FL=16.86
def G(t):
    k=(t-15.6)/2.05;shoot(vm((-9.15,8.62,2.05),(-9.75,8.61,2.11),ss(-.1,1.15,k)),(-11.1,8.6,2.14),50,t,(-11.06,8.6,2.15),4);lamp(KEY,(-9.9,7.5,2.95),(-11,8.6,2.15),(1,.7,.42),11,.3);lamp(RIM,(-9.6,10,1.4),(-11,8.6,2.1),COLD,4);u=min(1,max(0,(t-FL)/.13));town.set(1,7 if t>=FL+.065 else 6,u);return dict(inside=60,rain=0)
SP=18.95
def H(t):                                        # nobody moves; one spoon falls
    residents(t,17.65,17.2,hide=(1,2));k=(t-17.65)/2.65;tb=(-7.35,8.3);u=t-SP;x,y,z=tb[0]-.36,tb[1]-.12,.885;s=town.spoon
    if u<0:s.location=(x+.0,y,z+.012);s.rotation_euler=(-pi/2,0,pi/2+.4);tip=ss(-.35,0,u);s.location.x-=.10*tip;s.rotation_euler[0]=-pi/2-.25*tip
    else:
        h=z-.15;tf=math.sqrt(2*h/9.8);b=u-tf;zz=z-4.9*u*u if b<0 else .15+max(0,1.35*b-4.9*b*b) if b<.2755 else .15+max(0,.6*(b-.2755)-4.9*(b-.2755)**2);w=min(u,tf+.40);s.location=(x-.12-.35*min(u,tf+.4),y+.1*min(u,.8),zz+.006);s.rotation_euler=(-pi/2-.25-(6.3 if b>.4 else 6.3*w/(tf+.4)),0,pi/2+.4+1.6*w)
    shoot(vm((-8.80,8.72,.60),(-8.62,8.58,.36),ss(17.8,19.4,t)),vm((-7.68,8.02,.98),(-8.02,8.22,.26),ss(SP-.04,SP+.40,t)),38,t);lamp(RIM,(-8.3,7.3,.9),(-8.05,8.2,.15),(1,.8,.6),7*ss(SP,SP+.2,t),.3);lamp(KEY,(-8.7,7.4,2.6),(-7.4,8,.8),WARM,24,.5);lamp(RIM,(-5.9,9.5,2.3),(-7.4,8,1),COLD,40,1);town.set(1,7);return dict(inside=60,rain=0)
def I(t):                                        # what the street camera saw at the start, now from inside
    k=(t-20.3)/3.1;missing(t,GONE2);atwindow(t);fl=flicker(t,GONE2);shoot(vm((-8.34,10.16,1.72),(-8.20,10.04,1.72),k),(-.7,3.35,1.62),52,t);lamp(KEY,(1.2,-1.6,2.6),(3.3,.9,1.5),(1,.72,.45),28*fl);lamp(RIM,(-7.9,7.2,2.7),(-6.8,8.4,1.5),WARM,11,.4);town.set(fl,7);return dict(dens=.019,inside=2.35)
def J(t):
    u=t-23.4;d=who('DANIEL');k=ss(0,1.5,u);p0,p1,p2=(-6.9,6.12),(-4.9,5.5),(-1.6,2.9);p=vm(p0,p1,min(1,u/.75)) if u<.75 else vm(p1,p2,ss(-.55,1.0,(u-.75)/1.75)*1.0-.0 if 0 else min(1,(u-.75)/1.5));a=dirn(p0,p1) if u<.6 else mix(dirn(p0,p1),dirn(p1,p2),ss(.6,.95,u));d.run(u*1.45) if u<2.2 else d.walk(u*1.0,.5);d.look(0,0);d.both(eyeWide=.5,browInnerUp=0);d.face(browInnerUp=.8);d.place(*p,.13 if p[0]<-4 else .13*max(0,1-(p[0]+4)/.25),a)
    shoot(vm((.35,.9,1.15),(.55,.6,1.25),ss(0,1,u/2.55)),(p[0]*.86-.35,p[1]*.9+.45,1.2),50,t);lamp(KEY,(1.6,1.0,3.4),(-3,4,1.2),(1,.68,.38),190);lamp(RIM,(-6.9,7.3,2.5),(-5,5.8,1.2),WARM,70);town.set(.92,7);town.door.rotation_euler=(0,0,-1.75*ss(0,.22,u+.05));return dict(dens=.024)
def K(t):                                        # wide: him, the light, nobody
    k=(t-25.95)/2.5;d=who('DANIEL');d.stand(t*.7,3);d.look(18*sin((t-25.9)*1.9),0);d.place(.55,1.75,0,dirn((.55,1.75),(3.5,.9)));face(d,'D',t);shoot(vm((-1.75,3.35,1.62),(-1.5,3.2,1.62),k),vm((2.3,.55,1.9),(2.3,.55,1.95),k),28,t);lamp(KEY,(2.6,2.9,3.6),(.6,1.7,1.4),(1,.68,.38),50);lamp(RIM,(-2.5,-1.5,2.8),(.5,1.7,1.5),COLD,42);town.set(.92+.05*sin(t*31)*(t%1.3<.2),7);return dict(dens=.024)
def Ls(t):
    k=(t-28.45)/2.6;p=who('KEEPER');p.stand(t*.3,2);p.look(4,0);face(p,'S',t);p.face(browInnerUp=.7);p.place(*DO,.14,62);e=p.eyez-p.z0+.14;shoot(vm((-3.75,4.75,1.58),(-4.2,5.02,1.60),ss(-.1,1.1,k)),(-6.02,6.09,e-.07),62,t,(*DO,e),3.5);lamp(KEY,(-4.6,5.0,2.5),(*DO,e),(1,.7,.42),20,.3);lamp(RIM,(-7.6,6.9,1.8),(*DO,e-.3),WARM,14);town.set(1,7);town.door.rotation_euler=(0,0,-1.75);return dict(dens=.018,rain=.7)
PO=(W.POLE[0],W.POLE[1]+.16,1.62)
def M(t):
    k=(t-31.05)/2.55;d=who('DANIEL');u=ss(31.0,32.9,t);p=(mix(-3.55,-4.02,u),mix(4.75,4.12,u));d.walk(.35+.95*u,.55*(1-ss(32.4,33,t)));d.look(4*sin(t),2);a=dirn(p,PO);d.place(p[0]-.10,p[1]+.12,.13,a+4);shoot(vm((-4.62,5.95,1.66),(-4.60,5.45,1.66),k),vm((-4.35,3.3,1.60),(-4.42,3.2,1.62),k),46,t,PO,4);lamp(KEY,(-4.9,4.6,2.9),PO,(1,.72,.45),26,.4);lamp(RIM,(-2.2,3.2,2.6),(*p,1.5),COLD,22);town.set(1,7);return dict(dens=.020)
def Ns(t):
    k=ss(33.4,36.9,t);z=mix(1.655,1.50,ss(34.7,35.7,t));dd=mix(1.02,.60,k);shoot((PO[0]+.05,PO[1]+dd,z+.01),(PO[0],PO[1],z),42,t);lamp(KEY,(-3.5,4.6,2.35),PO,(1,.74,.48),9*(1-.65*(35.35<t<35.43)-.5*(35.5<t<35.54)),.25);lamp(RIM,(-5.5,4.4,1.9),PO,COLD,3);town.set(1,7);return dict(dens=.02,rain=.35)
def O(t):
    k=(t-37.05)/1.95;d=who('DANIEL');d.stand(t*.7,2);d.look(0,0,3*sin(t*9)*(t<37.8),0);d.both(eyeWide=.55+.25*k);d.face(browInnerUp=.9,jawOpen=.10);p=(-4.02,4.0);d.place(*p,.13,dirn(p,PO));e=d.eyez-d.z0+.13;f=flicker(t,38.95);n=V((PO[0]-p[0],PO[1]-p[1],0)).normalized();hd=V((*p,e))+n*.09;c=hd+n*mix(.62,.50,k)+V((.09,0,.0));shoot(c,hd+V((0,0,-.004)),mix(88,100,k),t,hd,7);lamp(KEY,hd+n*.7+V((.75,0,.55)),hd,(1,.70,.42),7*f,.3);lamp(RIM,hd-n*.3+V((-.8,0,.4)),hd,COLD,9,.3);town.set(f,7);return dict(dens=.02,rain=.4)
SH=[A,B,C,D,Es,F,G,H,I,J,K,Ls,M,Ns,O,A]
S.render.engine='CYCLES';c=S.cycles;c.samples=SPP;c.use_denoising=True;c.max_bounces=5;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=3;c.sample_clamp_direct=20;S.render.use_persistent_data=True;S.render.threads_mode='FIXED';S.render.threads=int(E.get('THREADS',2));S.render.resolution_x,S.render.resolution_y=RX,RY
vl=S.view_layers[0];vl.use_pass_mist=True;ms=S.world.mist_settings;ms.start=0;ms.depth=90;ms.falloff='LINEAR';S.render.image_settings.media_type='MULTI_LAYER_IMAGE';S.render.image_settings.file_format='OPEN_EXR_MULTILAYER';S.render.image_settings.color_depth='16'
[setattr(o,'visible_camera',False) for o in bpy.data.objects if o.name.startswith(('pane','doorglass'))];TMP=os.path.join(E.get('TMPDIR','/tmp'),'ep1_%d.exr'%os.getpid())
def frame(t,out):
    i=max(j for j in range(16) if CUT[j]<=t+1e-6);used.clear();town.door.rotation_euler=(0,0,0);town.bag.location=town.spoon.location=(0,0,-5);KEY.data.energy=RIM.data.energy=0;kw=SH[i](t)
    for n,p in cast.items():
        if n not in used:p.hide(True)
        elif n not in('MISSING',) and not n.startswith('R'):p.hide(False)
    S.render.filepath=TMP;S.cycles.seed=int(t*30);bpy.ops.render.render(write_still=True);f=oi.ImageInput.open(TMP);ch,px,s=[],[],0
    while f.seek_subimage(s,0):sp=f.spec();ch+=list(sp.channelnames);px.append(np.array(f.read_image(format='float')).reshape(sp.height,sp.width,-1));s+=1
    f.close();px=np.concatenate(px,2);g=lambda q:px[:,:,[j for j,x in enumerate(ch) if q in x][0]];rgb=np.stack([g('Combined.'+q) for q in 'RGB'],2);M_=np.array(cam.matrix_world.to_3x3());cv=(np.array(cam.location),M_[:,0],M_[:,1],-M_[:,2],18/cd.lens)
    im=post.finish(rgb,g('Mist')*90,cv,[(q[0],q[1],q[2]) for q in town.fog],t if t<39 else t-END+40,**kw);cv2.imwrite(out,im[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,96])
m=sys.argv[1]
if m=='still':
    for x in sys.argv[2].split(','):a=time.time();frame(float(x),f'{sys.argv[3]}/{float(x):05.2f}.jpg');print('ok',x,round(time.time()-a,1),flush=True)
else:
    a0=time.time();n=0
    for i in range(int(sys.argv[2]),int(sys.argv[3])+1,int(E.get('STEP',1))):
        o=f'{sys.argv[4]}/{i:05d}.jpg'
        if not os.path.exists(o):frame(i/30,o);n+=1;(n%20==0) and print('frame',i,round((time.time()-a0)/n,1),'s each',flush=True)
    print('DONE',flush=True)
