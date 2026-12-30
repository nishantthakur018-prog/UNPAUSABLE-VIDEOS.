"""One unbroken camera flight: cornea -> pupil -> retina -> optic disc -> optic nerve -> brain.
SPP=16 RES=432x768 STEP=2 python scene.py <out folder> <first frame> <last frame> [part parts]     (30 fps frame numbers, 612..1320)
Units: 1 = 12 mm = radius of a human eye. The person looks towards -Y; this is their RIGHT eye, so the nose side is +X."""
import bpy,sys,os,math,random,json,numpy as np
from math import sin,cos,pi,tan,atan,radians as rad
from mathutils import Vector as V,Matrix,noise
random.seed(5);R=random.random;HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True);DA=bpy.data;S=bpy.context.scene;col=S.collection
def ss(a,b,x):x=max(0,min(1,(x-a)/(b-a)));return x*x*x*(x*(6*x-15)+10)
mix=lambda a,b,k:a+(b-a)*k
def KF(t,k):
    if t<=k[0][0]:return k[0][1]
    for(a,u),(b,v)in zip(k,k[1:]):
        if t<=b:return mix(u,v,ss(a,b,t))
    return k[-1][1]
# ---------- helpers
def mesh(name,v,f,M,uv=None,smooth=True,attr=None):
    me=DA.meshes.new(name);me.from_pydata([tuple(p) for p in v],[],f);me.materials.append(M)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv is not None:
        L=me.uv_layers.new();q=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',q);L.data.foreach_set('uv',np.asarray(uv,np.float32)[q].ravel())
    for n,a in(attr or{}).items():
        a=np.asarray(a,np.float32)
        if a.ndim==1:me.attributes.new(n,'FLOAT','POINT').data.foreach_set('value',a)
        else:me.attributes.new(n,'FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[a,np.ones(len(a))].astype(np.float32).ravel())
    o=DA.objects.new(name,me);col.objects.link(o);return o
def grid(nu,nv,fn,wrap=False):
    v=[fn(i/(nu if wrap else nu-1),j/(nv-1)) for j in range(nv) for i in range(nu)];f=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu if wrap else nu-1)];return v,f
class Mat:
    def __init__(s,name,c=(.5,.5,.5),r=.5,**k):
        s.M=DA.materials.new(name);s.M.cycles.emission_sampling='NONE';s.M.use_nodes=True;s.n=s.M.node_tree.nodes;s.L=s.M.node_tree.links.new;s.b=s.n['Principled BSDF'];s.o=s.n['Material Output'];s.set('Base Color',(*c,1));s.set('Roughness',r)
        for a,b in k.items():s.set(a.replace('_',' '),b)
    def set(s,a,b):
        if a=='Subsurface Weight' and int(os.environ.get('SPP','16'))<40 and s.M.name not in('skin','sclera'):b=0     # previews skip this slow detail
        s.b.inputs[a].default_value=b
    def N(s,t,**k):
        q=s.n.new('ShaderNode'+t)
        for a,b in k.items():setattr(q,a,b)
        return q
    def math(s,op,a,b=None):
        q=s.N('Math',operation=op)
        for i,x in enumerate((a,b)):
            if x is None:continue
            if isinstance(x,(int,float)):q.inputs[i].default_value=x
            else:s.L(x,q.inputs[i])
        return q.outputs[0]
    def val(s,x=0):q=s.N('Value');q.outputs[0].default_value=x;return q
    def noise(s,scale,det=3,co=None):q=s.N('TexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=det;s.L(co or s.N('TexCoord').outputs['Object'],q.inputs['Vector']);return q.outputs[0]
    def bump(s,h,st=.3,d=.01):q=s.N('Bump');q.inputs['Strength'].default_value=st;q.inputs['Distance'].default_value=d;s.L(h,q.inputs['Height']);s.L(q.outputs[0],s.b.inputs['Normal'])
    def mixc(s,f,a,b):
        q=s.N('Mix',data_type='RGBA');I=[i for i in q.inputs if i.enabled]
        for i,x in zip(I,(f,a,b)):
            if isinstance(x,tuple):i.default_value=(*x,1)
            elif isinstance(x,(int,float)):i.default_value=x
            else:s.L(x,i)
        return[o for o in q.outputs if o.enabled][0]
    def img(s,p):q=s.N('TexImage');q.image=DA.images.load(HERE+'/data/'+p);q.extension='EXTEND';return q.outputs[0]
SPOT=[]   # value nodes that carry the light spot position and strength
def spotmask(m,r0,r1):
    c=m.N('CombineXYZ');vs=[m.val() for _ in range(4)]
    for i in range(3):m.L(vs[i].outputs[0],c.inputs[i])
    SPOT.append(vs);d=m.N('VectorMath',operation='DISTANCE');m.L(m.N('NewGeometry').outputs['Position'],d.inputs[0]);m.L(c.outputs[0],d.inputs[1])
    q=m.N('MapRange',interpolation_type='SMOOTHSTEP');q.inputs[1].default_value=r0;q.inputs[2].default_value=r1;q.inputs[3].default_value=1;q.inputs[4].default_value=0;m.L(d.outputs['Value'],q.inputs[0]);return m.math('MULTIPLY',q.outputs[0],vs[3].outputs[0])
# ---------- outside of the eye
OUT=[]
sc=Mat('sclera',(.83,.79,.75),.32,Subsurface_Weight=.25,Subsurface_Scale=.05,Coat_Weight=.6,Coat_Roughness=.05);tc=sc.N('TexCoord');mp=sc.N('Mapping');mp.inputs['Scale'].default_value=(2.2,2.2,7);sc.L(tc.outputs['Object'],mp.inputs[0])
w=sc.N('TexWave');w.inputs['Scale'].default_value=1.3;w.inputs['Distortion'].default_value=14;w.inputs['Detail'].default_value=4;w.inputs['Detail Scale'].default_value=1.6;sc.L(mp.outputs[0],w.inputs[0])
vein=sc.math('POWER',w.outputs[1],22);sx=sc.N('SeparateXYZ');sc.L(tc.outputs['Object'],sx.inputs[0]);far=sc.math('MULTIPLY',sc.math('ABSOLUTE',sx.outputs[0]),1.1);cc=sc.mixc(sc.math('MULTIPLY',vein,sc.math('MINIMUM',far,.8)),(.83,.79,.75),(.62,.10,.07));edge=sc.N('MapRange');edge.inputs[1].default_value=-.835;edge.inputs[2].default_value=-.862;sc.L(sx.outputs[1],edge.inputs[0]);sc.L(sc.mixc(edge.outputs[0],cc,(.12,.13,.14)),sc.b.inputs['Base Color'])
a0=math.asin(.505);v,f=grid(128,60,lambda u,w:(lambda a,p:(sin(a)*cos(p),-cos(a),sin(a)*sin(p)))(mix(a0,pi*.62,w),u*2*pi),True);OUT.append(mesh('sclera',v,f,sc.M))
ir=Mat('iris',r=.45,Coat_Weight=.3);im=ir.img('iris.jpg');ir.L(im,ir.b.inputs['Base Color']);ir.bump(im,.9,.03)
v,f=grid(160,24,lambda u,w:(lambda r,p:(r*cos(p),-.80-.05*(1-w)-.02*sin(w*pi),r*sin(p)))(mix(.18,.53,w),u*2*pi),True);OUT.append(mesh('iris',v,f,ir.M,uv=[(.5+p[0]/1.0,.5+p[2]/1.0) for p in v]))
rim=Mat('rim',(.02,.008,.004),.4);v,f=grid(96,10,lambda u,w:(lambda r,p:(r*cos(p),-.85+.03*w,r*sin(p)))(.18+.006*sin(w*pi),u*2*pi),True);OUT.append(mesh('pupil edge',v,f,rim.M))
co=Mat('cornea');tr=co.N('BsdfTransparent');gl=co.N('BsdfGlossy');gl.inputs['Roughness'].default_value=.0;fr=co.N('Fresnel');fr.inputs[0].default_value=1.55;mx=co.N('MixShader');co.L(fr.outputs[0],mx.inputs[0]);co.L(tr.outputs[0],mx.inputs[1]);co.L(gl.outputs[0],mx.inputs[2]);co.L(mx.outputs[0],co.o.inputs[0])
CC=V((0,-.445,0));CR=.65;v,f=grid(128,40,lambda u,w:(lambda a,p:(CR*sin(a)*cos(p),CC.y-CR*cos(a),CR*sin(a)*sin(p)))(w*math.asin(.52/CR)+1e-4,u*2*pi),True);cor=mesh('cornea',v,[q[::-1] for q in f],co.M);OUT.append(cor);cor.visible_shadow=False
# eyelids with an almond opening
sk=Mat('skin',(.40,.20,.13),.42,Subsurface_Weight=.35,Subsurface_Scale=.06);sk.set('Subsurface Radius',(1,.35,.2));sk.bump(sk.math('ADD',sk.noise(26,5),sk.math('MULTIPLY',sk.noise(95,2),.5)),.35,.012)
XM=1.02
def lid(x,s):q=max(0,1-(abs(x-.0)/XM)**2.1);return (.50*q**.60-.08*(x/XM)) if s>0 else (-.47*q**.72-.08*(x/XM))
def skin(s):
    def g(u,w):
        x=mix(-1.75,1.75,u);z0=lid(x,s);k=w*w*1.5;z=z0+s*k;r=1.035+.13*ss(0,.10,w)+.16*ss(.25,1,w)-.10*math.exp(-((w-.42)/.05)**2)*(s>0);rr=math.hypot(x,z)
        y=-math.sqrt(max(.02,r*r-min(rr,r*.995)**2)) if rr<1.0 else -math.sqrt(max(.0004,r*r-1))+(rr-1.0)*.25;return(x,y,z)
    return g
for s in(1,-1):
    v,f=grid(180,70,skin(s));o=mesh('lid',v,f,sk.M);o.visible_glossy=False;OUT.append(o)
    wet=Mat('wet',(.62,.30,.25),.12,Coat_Weight=1);vv,ff=grid(140,6,lambda u,w:(lambda x:(x,-math.sqrt(max(.01,(1.0+.05*w)**2-min(x*x+lid(x,s)**2,.98))),lid(x,s)-s*.012*(1-w)))(mix(-1.0,1.0,u)));o=mesh('waterline',vv,ff,wet.M);o.visible_glossy=False;OUT.append(o)
la=Mat('lash',(.012,.008,.006),.35)
for s,n in((1,120),(-1,70)):
    c=DA.curves.new('lash','CURVE');c.dimensions='3D';c.bevel_depth=.0062;c.bevel_resolution=2;c.materials.append(la.M)
    for i in range(n):
        x=mix(-.96,.96,(i+R()*.8)/n);z=lid(x,s);y=-math.sqrt(max(.01,1.045**2-min(x*x+z*z,1.1)));L=(.25 if s>0 else .13)*(.6+.6*R())*(1-.35*abs(x)**3);dx=x*.55+.30*(R()-.5);q=c.splines.new('POLY');q.points.add(7)
        for j in range(8):h=j/7;q.points[j].co=(x+dx*L*h*1.6,y-L*(1.15*h-.45*h*h),z+s*(L*(-.12*h+.95*h*h)),1);q.points[j].radius=(1-h)**.7+.05
    o=DA.objects.new('lash',c);o.visible_glossy=False;col.objects.link(o);OUT.append(o)
# ---------- inside: the retina, painted by the angle seen from the optical centre of the eye
NP=V((0,-.417,0));RI=.93
def ret(ax,ay,r=RI):   # degrees from the centre of sight -> point on the retina
    a=rad(math.hypot(ax,ay));p=math.atan2(ay,ax);d=V((sin(a)*cos(p),cos(a),sin(a)*sin(p)));b=NP.dot(d);return NP+d*(-b+math.sqrt(b*b-NP.dot(NP)+r*r))
rt=Mat('retina',r=.6,Coat_Weight=.05,Coat_Roughness=.3,Subsurface_Weight=.15,Subsurface_Scale=.03);im=rt.img('retina.jpg');rt.L(im,rt.b.inputs['Base Color']);rt.bump(im,.35,.012)
sm=spotmask(rt,.018,.036);rt.b.inputs['Emission Color'].default_value=(.75,.95,1,1);rt.L(rt.math('MULTIPLY',sm,.55),rt.b.inputs['Emission Strength'])
n=260;v,f=grid(n,150,lambda u,w:ret(79.5*w**1.1*cos(u*2*pi)+1e-6,79.5*w**1.1*sin(u*2*pi)),True);uv=[]
for j in range(150):
    for i in range(n):w=79.5*(j/149)**1.1;uv.append((.5+w*cos(i/n*2*pi)/160,.5+w*sin(i/n*2*pi)/160))
IN=[mesh('retina',v,f,rt.M,uv=uv)]
DISC=ret(15,1.5);FOV=ret(0,0);nin=-DISC.normalized()                          # nin points into the eye
e1=V((0,0,1)).cross(nin).normalized();e1=e1 if e1.x>0 else -e1;e2=V((0,0,1))-nin*nin.z;e2.normalize()
# light-sensing cells: everywhere except the disc. Enlarged so they can be seen.
PAL=[((.055,.36,.40),.50),((.10,.52,.55),.18),((.55,.17,.11),.12),((.30,.27,.45),.12),((.28,.42,.24),.08)]
vs,fs,cs=[],[],[];cr=.0062;K=8;prof=[(1.0,0),(1.0,.60),(.93,.80),(.72,.93),(.38,.985),(0.05,1.0)]
rows=int(.74/(cr*1.78))
for j in range(-rows,rows+1):
    for i in range(-rows,rows+1):
        a=(i+.5*(j&1))*cr*2.06+(R()-.5)*.002;b=j*cr*1.80+(R()-.5)*.002;q=math.hypot(a,b)
        if q>.66 or math.hypot(a/.071,b/.088)<1.0+.07*sin(5*math.atan2(b,a)):continue
        p=(DISC+e1*a+e2*b).normalized();ax=-p;t1=ax.cross(V((.3,.1,1))).normalized();t2=ax.cross(t1);h=(.050+.016*R())*(1-.8*ss(.42,.66,q))+.008*noise.noise(V((a*14,b*14,1)));rr=cr*(.86+.2*R());c=PAL[random.choices(range(5),[x[1] for x in PAL])[0]][0];g=.8+.4*R();o=len(vs)
        for m,z in prof:
            for k in range(K):th=2*pi*k/K;vs.append(p*(RI+.004)+ax*(h*z)+(t1*cos(th)+t2*sin(th))*rr*m);cs.append([x*g*(.35+.65*z) for x in c])
        for m in range(len(prof)-1):
            for k in range(K):fs.append((o+m*K+k,o+m*K+(k+1)%K,o+(m+1)*K+(k+1)%K,o+(m+1)*K+k))
ce=Mat('cells',r=.34,Coat_Weight=.4,Coat_Roughness=.15,Subsurface_Weight=.2,Subsurface_Scale=.01);at=ce.N('Attribute',attribute_name='col');ce.L(at.outputs[0],ce.b.inputs['Base Color'])
sm=spotmask(ce,.012,.050);ce.b.inputs['Emission Color'].default_value=(.12,.80,1,1);ce.L(ce.math('MULTIPLY',sm,1.7),ce.b.inputs['Emission Strength']);CELL=mesh('cells',vs,fs,ce.M,attr={'col':cs});IN.append(CELL);print('cells',len(vs)//(K*len(prof)))
def tube(pts,r,M,rad_=None,name='tube'):
    c=DA.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;c.materials.append(M);q=c.splines.new('POLY');q.points.add(len(pts)-1)
    for i,p in enumerate(pts):q.points[i].co=(*p,1);q.points[i].radius=rad_(i/(len(pts)-1)) if rad_ else 1
    q.use_smooth=True;o=DA.objects.new(name,c);col.objects.link(o);return o
# blood vessels that climb out of the disc and run over the cells
VE=[]
for ang,w,art,bend in((1.80,.0056,0,.9),(1.40,.0040,1,.7),(-1.85,.0052,0,-.9),(-1.40,.0040,1,-.7),(.55,.0036,0,.2),(-.6,.0034,1,-.2)):
    m=Mat('vessel',(.30,.018,.015) if not art else (.55,.055,.03),.25,Coat_Weight=.6);pts=[]
    for i in range(40):
        h=i/39;q=.012+h*.46;a=ang+bend*h*h*.9+.05*sin(h*9+ang*3);p=(DISC+e1*(q*cos(a))+e2*(q*sin(a))).normalized();lift=-.02+.092*ss(0,.16,h);pts.append(p*(RI-lift))
    VE.append(tube(pts,w,m.M,lambda h:1-.55*h,'vessel'))
IN+=VE
# the light that comes in from the dot
bm=Mat('beam');em=bm.N('Emission');em.inputs[0].default_value=(.72,.94,1,1);BE=bm.val(0);tr=bm.N('BsdfTransparent');ad=bm.N('AddShader');lw=bm.N('LayerWeight');lw.inputs[0].default_value=.5;fac=bm.math('MULTIPLY',bm.math('POWER',bm.math('SUBTRACT',1,lw.outputs[1]),2.),BE.outputs[0]);bm.L(fac,em.inputs[1]);bm.L(tr.outputs[0],ad.inputs[0]);bm.L(em.outputs[0],ad.inputs[1]);bm.L(ad.outputs[0],bm.o.inputs[0])
v,f=grid(40,2,lambda u,w:((.004+.024*w)*cos(u*2*pi),(.004+.024*w)*sin(u*2*pi),w),True);BEAM=mesh('beam',v,f,bm.M);BEAM.visible_shadow=False;IN.append(BEAM)
# ---------- optic nerve: from the disc to the crossing under the brain. Real positions in mm (MNI space)
mm=lambda x,y,z:V((-(x-32)/12,-(y-62)/12,(z+36)/12))
dirn=DISC.normalized();NERVE=[DISC+dirn*.0,DISC+dirn*.35,DISC+dirn*.9+V((.04,.1,.02)),mm(20,34,-31),mm(10,16,-25),mm(1,5,-22)]
def spl(P,t):   # Catmull-Rom
    n=len(P)-1;t=max(0,min(.99999,t))*n;i=int(t);u=t-i;p=[P[max(0,min(n,i+k))] for k in(-1,0,1,2)];return .5*((2*p[1])+(p[2]-p[0])*u+(2*p[0]-5*p[1]+4*p[2]-p[3])*u*u+(3*p[1]-p[0]-3*p[2]+p[3])*u*u*u)
NV=[];TW=[]
for i in range(230):
    ang=i*2.399963;q=math.sqrt((i+.5)/230);m=.062+.075*q
    if i%2:m=.118+.02*R()
    k=Mat('fibre',random.choice([(.80,.56,.36),(.90,.70,.48),(.70,.46,.32)]),.4);tw=k.val();TW.append(tw)
    g=k.N('SeparateXYZ');k.L(k.N('NewGeometry').outputs['Position'],g.inputs[0]);ph=k.math('ADD',k.math('SUBTRACT',k.math('MULTIPLY',g.outputs[1],7.5),tw.outputs[0]),R()*6.28);k.b.inputs['Emission Color'].default_value=(.10,.80,1,1);k.L(k.math('MULTIPLY',k.math('POWER',k.math('MAXIMUM',k.math('SINE',ph),0),40),1.0 if R()<.4 else .0),k.b.inputs['Emission Strength'])
    pts=[]
    for j in range(46):
        h=j/45;c=spl(NERVE,h);d=(spl(NERVE,min(1,h+.01))-spl(NERVE,max(0,h-.01))).normalized();a=d.cross(V((0,0,1))).normalized();b=a.cross(d);th=ang+.5*h+.12*sin(h*17+i);pts.append(c+(a*cos(th)+b*sin(th))*m*(1+.05*sin(h*23+i*2)))
    NV.append(tube(pts,.0050+.0035*R(),k.M,name='fibre'))
# ---------- brain
z=np.load(HERE+'/data/brain.npz');P=np.c_[-(z['v'][:,0]-32)/12,-(z['v'][:,1]-62)/12,(z['v'][:,2]+36)/12];su=np.clip((z['s']+.6)/1.4,0,1);dv=np.linalg.norm(z['v']-np.array([-13,-99,-2]),axis=1)
br=Mat('brain',r=.33,Coat_Weight=.45,Coat_Roughness=.18,Subsurface_Weight=.25,Subsurface_Scale=.25);br.set('Subsurface Radius',(1,.5,.4));q=br.N('Attribute',attribute_name='sulc').outputs[2];br.L(br.mixc(q,(.44,.36,.38),(.13,.085,.11)),br.b.inputs['Base Color']);br.bump(br.noise(5,4),.12,.05)
g=br.N('Attribute',attribute_name='v1').outputs[2];BV=br.val(0);br.b.inputs['Emission Color'].default_value=(.02,.50,1,1);br.L(br.math('MULTIPLY',br.math('MULTIPLY',g,br.math('ADD',.35,br.noise(1.6,3))),BV.outputs[0]),br.b.inputs['Emission Strength'])
BR=mesh('brain',P,[tuple(map(int,t)) for t in z['f'][:,::-1]],br.M,attr={'sulc':su,'v1':np.exp(-(dv/17)**2)});q=BR.modifiers.new('s','SUBSURF');q.levels=q.render_levels=1
# ---------- light
def area(loc,to,size,c,E,shape='DISK',sy=None):
    l=DA.lights.new('a','AREA');l.shape=shape;l.size=size;l.color=c;l.energy=E
    if sy:l.size_y=sy
    o=DA.objects.new('a',l);col.objects.link(o);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();o['E']=E;return o
CAM0=V((.10,-6.2,.10));HN=V((.40,-.86,.30)).normalized();HP=CC+HN*CR;vw=(CAM0-HP).normalized();ld=2*HN.dot(vw)*HN-vw        # where the round light must stand so its reflection sits upper right of the pupil, like the dot
LO=[area(HP+ld*5,HP,1.05,(1,1,1),1000),area((-4.2,-5.5,4.6),(0,-1,0),2.6,(1,.92,.84),150,'RECTANGLE',2.2),area((4.5,-1.6,-.6),(0,-1,0),2.2,(.10,.75,1),330),area((-3.5,-3,-3.5),(0,-1,0),3,(.45,.32,1),90)]
for o in LO[1:]:o.visible_glossy=False
pl=DA.lights.new('p','POINT');pl.shadow_soft_size=.10;pl.color=(1,.92,.84);LI=DA.objects.new('p',pl);LI.visible_glossy=False;col.objects.link(LI)
p2=DA.lights.new('p2','POINT');p2.shadow_soft_size=.03;p2.color=(.25,.85,1);LC=DA.objects.new('p2',p2);col.objects.link(LC)
BC=V((2.7,6.8,4.3));LB=[area((14,-6,15),BC,7,(.80,.93,1),1900),area((4,22,10),BC,7,(.10,.75,1),4200),area((12,8,-9),BC,8,(.42,.30,1),1500)]
W=DA.worlds.new('w');S.world=W;W.use_nodes=True;bg=W.node_tree.nodes['Background'];bg.inputs[0].default_value=(.010,.022,.045,1);bg.inputs[1].default_value=.35
# ---------- the flight
cam=DA.cameras.new('c');CO=DA.objects.new('c',cam);col.objects.link(CO);S.camera=CO;cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.clip_start=.004;cam.clip_end=200;cam.dof.use_dof=True
near=DISC+nin*.30-e2*.20-e1*.03;n1=spl(NERVE,.10);n2=spl(NERVE,.34);LOOK=DISC+e2*.03
POS=[(20.4,V((.10,-6.2,.10))),(22.2,V((.09,-5.75,.09))),(24.0,V((.05,-4.0,.05))),(25.2,V((.01,-1.75,.01))),(26.4,V((.0,-.42,.0))),(29.6,V((.10,.10,.0))),(32.2,near),(37.7,near+nin*-.035+e2*.015),(38.9,DISC+nin*.03),(39.9,n1),(40.7,n2),(41.6,V((9,-2.5,-3.2))),(42.9,V((23,10.5,4.6))),(44.6,V((20.5,14.5,5.0)))]
TGT=[(20.4,V((.06,-1,.02))),(24.0,V((.0,-1,.0))),(25.2,V((.03,-.6,.0))),(26.4,V((.16,.93,.0))),(29.6,V((.31,.90,.02))),(32.2,LOOK),(37.7,LOOK),(38.9,DISC+dirn*.6),(39.9,spl(NERVE,.42)),(40.7,spl(NERVE,.75)),(41.6,V((2.6,5.6,2.2))),(42.9,V((2.7,6.6,3.6))),(44.6,V((2.9,8.2,3.5)))]
LEN=[(20.4,158),(22.2,157),(24.0,146),(25.2,68),(26.2,32),(29.6,31),(32.2,31),(37.7,32),(39.0,22),(40.7,24),(41.6,30),(42.9,47),(44.6,50)]
def track(t,K,tens=1):     # smooth through the points without stopping dead at each one
    X=[k[0] for k in K]
    if t<=X[0]:return K[0][1]
    if t>=X[-1]:return K[-1][1]
    i=max(j for j in range(len(X)) if X[j]<=t);i=min(i,len(X)-2);h=X[i+1]-X[i];u=(t-X[i])/h;P=[k[1] for k in K]
    def tan_(j):
        if j in(0,len(X)-1):return P[0]*0
        a=(P[j]-P[j-1])/(X[j]-X[j-1]);b=(P[j+1]-P[j])/(X[j+1]-X[j]);f=lambda p,q:0 if p*q<=0 else 2*p*q/(p+q)       # never overshoots
        return V([f(p,q) for p,q in zip(a,b)]) if isinstance(a,V) else f(a,b)
    a,b=tan_(i),tan_(i+1);return P[i]*(2*u**3-3*u*u+1)+a*(h*(u**3-2*u*u+u))+P[i+1]*(3*u*u-2*u**3)+b*(h*(u**3-u*u))
nh=lambda t:track(t,[(38.7,.004),(39.7,.085),(40.6,.24),(41.3,.36)])
def view(t):
    p,q=track(t,POS),track(t,TGT);w=ss(38.85,39.25,t)*(1-ss(40.75,41.25,t))     # inside the nerve the camera stays exactly in the middle
    if w>0:h=nh(t);p=p.lerp(spl(NERVE,h),w);q=q.lerp(spl(NERVE,h+.14),w)
    return p,q,track(t,LEN)
SW=[(32.9,(-.205,-.10)),(34.2,(-.13,-.03)),(35.6,(0,0))]      # the light walks over the cells, then lands on the disc
def setup(fr):
    t=fr/30;p,q,l=view(t);CO.location=p;CO.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler();cam.lens=l
    out=t<26.6;ins=24.2<t<40.2;brn=t>38.8
    for o in OUT:o.hide_render=not(out or(t>40.75 and o.name.split('.')[0] in('sclera','iris','pupil edge','cornea')))
    for o in IN:o.hide_render=not ins
    for o in NV:o.hide_render=t<37.5
    BR.hide_render=not brn
    k=1-ss(25.2,26.0,t)
    for o in LO:o.data.energy=o['E']*k;o.hide_render=k<=0
    LI.location=p+(q-p).normalized()*.02+V((-.10,0,.16))*(1-.45*ss(30,32,t));LI.location.y=max(LI.location.y,-.62);wn=1. if(p-DISC).dot(dirn)>0 and 38.5<t else 0.;LI.location=LI.location.lerp(spl(NERVE,nh(t)+.035),wn);pl.shadow_soft_size=mix(.10,.012,wn);LI.data.energy=13*ss(24.2,25.6,t)*(1-.90*ss(30.0,32.2,t))*(1-wn)+.045*wn*(1-ss(40.8,41.3,t))
    LC.location=DISC+nin*.20+e1*.22+e2*.16;LC.data.energy=.55*ss(30.4,32,t)*(1-ss(38.2,39,t))
    kb=ss(40.4,41.3,t)
    for o in LB:o.data.energy=o['E']*kb;o.hide_render=kb<=0
    CELL.scale=(mix(1.09,1,ss(30.0,31.9,t)),)*3
    for o in VE:o.scale=CELL.scale
    a=KF(t,[(x,y[0]) for x,y in SW]);b=KF(t,[(x,y[1]) for x,y in SW]);sp=(DISC+e1*a+e2*b).normalized()*(RI-.03*(1-ss(35.0,35.6,t)));on=ss(32.6,33.1,t)*(1-ss(37.6,38.1,t))
    for vs_ in SPOT:
        for i in range(3):vs_[i].outputs[0].default_value=sp[i]
        vs_[3].outputs[0].default_value=on
    src=V((0,-.75,0));d=sp-src;BEAM.location=src;BEAM.rotation_euler=d.to_track_quat('Z','Y').to_euler();BEAM.scale=(1,1,d.length);BE.outputs[0].default_value=.11*on
    for w_ in TW:w_.outputs[0].default_value=t*13
    BV.outputs[0].default_value=5*ss(41.7,42.8,t)
    foc=(HP-p).length if t<24.4 else (q-p).length;cam.dof.focus_distance=mix((HP+V((-.2,.2,-.2))-p).length,foc,ss(20.5,22,t)) if t<24.4 else foc;cam.dof.aperture_fstop=KF(t,[(20.4,.55),(22.4,1.0),(23.6,4),(25.4,8),(30,9),(32.2,14),(38,14),(39,30),(41,8),(42.6,3)])
    bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view as wv
    # corneal highlight: solve the mirror point on the cornea
    n_=HN.copy()
    for _ in range(40):h=CC+n_*CR;n_=((p-h).normalized()+(LO[0].location-h).normalized()).normalized()
    pj=lambda x:(lambda c:[round(c.x*1080,1),round((1-c.y)*1920,1),round(c.z,3)])(wv(S,CO,x))
    dd=lambda a,b,r=RI:(DISC+e1*a+e2*b).normalized()*r
    return dict(light=pj(CC+n_*CR),disc=pj(DISC),disctop=pj(dd(0,.088)),fovea=pj(FOV),retina=pj(ret(9,-9)),cell=pj(dd(-.10,-.085,.88)),nerve=pj(spl(NERVE,.55)),v1=pj(mm(-22,-97,-2)),chi=pj(NERVE[-1]),spot=pj(sp),eye=pj(V((0,0,0))),lgn=pj(mm(-23,-25,-6)))
if __name__=='__main__':
    out,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);part,parts=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else(0,1);w_,h_=map(int,os.environ.get('RES','432x768').split('x'));st=int(os.environ.get('STEP','2'))
    os.makedirs(out,exist_ok=True);S.render.engine='CYCLES';c=S.cycles;c.samples=int(os.environ.get('SPP','16'));c.use_denoising=True;c.denoising_prefilter='FAST';c.denoising_quality='FAST' if c.samples<40 else 'HIGH';c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.transparent_max_bounces=24;c.glossy_bounces=3;c.diffuse_bounces=2;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=4
    if os.environ.get('GPU'):
        pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type=os.environ['GPU'];pr.get_devices()
        for d in pr.devices:d.use=True
        c.device='GPU'
    else:S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('THREADS','4'))
    S.render.resolution_x,S.render.resolution_y=w_,h_;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95;S.render.use_persistent_data=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    if os.environ.get('TRACK'):
        json.dump({f:setup(f) for f in range(a,b+1)},open(os.environ['TRACK'],'w'));sys.exit()
    fr=[int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else list(range(a,b+1,st))
    for f_ in fr[part::parts]:
        p_=f'{out}/{f_:04d}.jpg'
        if os.path.exists(p_):continue
        import time;T0=time.time();setup(f_);S.render.filepath=p_;bpy.ops.render.render(write_still=True);print('FRAME',f_,round(time.time()-T0,1),flush=True)
