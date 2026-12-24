import bpy,sys,math,random,time,os
from math import sin,cos,pi,exp
from mathutils import Vector,Euler,noise
random.seed(4);R=random.random
D=bpy.data;S=bpy.context.scene
for o in list(D.objects):D.objects.remove(o)
col=S.collection
FONT=D.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else None
def ss(a,b,x):
    x=max(0,min(1,(x-a)/(b-a)));return x*x*(3-2*x)
lerp=lambda a,b,t:a+(b-a)*t
def KF(f,k):
    if f<=k[0][0]:return k[0][1]
    for (a,u),(b,v) in zip(k,k[1:]):
        if f<=b:
            t=ss(a,b,f);return tuple(lerp(p,q,t) for p,q in zip(u,v)) if isinstance(u,tuple) else lerp(u,v,t)
    return k[-1][1]
# ---------- water fog shared by everything outside
FG=D.node_groups.new('Fog','ShaderNodeTree');FG.interface.new_socket('Fac',in_out='OUTPUT',socket_type='NodeSocketFloat');FG.interface.new_socket('Color',in_out='OUTPUT',socket_type='NodeSocketColor')
n=FG.nodes;fo=n.new('NodeGroupOutput');fc=n.new('ShaderNodeCameraData');fk=n.new('ShaderNodeValue');fcol=n.new('ShaderNodeRGB')
m1=n.new('ShaderNodeMath');m1.operation='MULTIPLY';m2=n.new('ShaderNodeMath');m2.operation='EXPONENT';m3=n.new('ShaderNodeMath');m3.operation='SUBTRACT';m3.inputs[0].default_value=1
L=FG.links.new;L(fc.outputs['View Distance'],m1.inputs[0]);L(fk.outputs[0],m1.inputs[1]);L(m1.outputs[0],m2.inputs[0]);L(m2.outputs[0],m3.inputs[1]);L(m3.outputs[0],fo.inputs[0]);L(fcol.outputs[0],fo.inputs[1])
def mat(name,c=(.5,.5,.5),r=.5,m=0,fog=False,bump=None,noise_c=None,coat=0,emit=None,es=0,aniso=0,rn=None):
    M=D.materials.new(name);M.use_nodes=True;t=M.node_tree;n=t.nodes;b=n['Principled BSDF'];out=n['Material Output'];L=t.links.new
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;b.inputs['Coat Weight'].default_value=coat
    if emit:b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=es
    tc=n.new('ShaderNodeTexCoord');
    def nz(scale,stretch=(1,1,1),det=2,ro=.6):
        mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=det;q.inputs['Roughness'].default_value=ro;L(tc.outputs['Object'],mp.inputs[0]);L(mp.outputs[0],q.inputs['Vector']);return q
    def ramp(src,a,b2,ca,cb):
        q=n.new('ShaderNodeValToRGB');q.color_ramp.elements[0].position=a;q.color_ramp.elements[1].position=b2;q.color_ramp.elements[0].color=ca;q.color_ramp.elements[1].color=cb;L(src.outputs[0],q.inputs[0]);return q
    if bump:
        q=nz(bump[0],bump[2] if len(bump)>2 else (1,1,1));bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump[1];bp.inputs['Distance'].default_value=bump[3] if len(bump)>3 else .01;L(q.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
    if noise_c:
        q=nz(noise_c[0],noise_c[3] if len(noise_c)>3 else (1,1,1),4 if fog else 3,.7);rp=ramp(q,.35,.68,(*noise_c[1],1),(*noise_c[2],1));L(rp.outputs[0],b.inputs['Base Color'])
    if rn:
        q=nz(rn[0],(1,1,1),3,.7);rp=ramp(q,.35,.7,(rn[1],)*3+(1,),(rn[2],)*3+(1,));L(rp.outputs[0],b.inputs['Roughness'])
    if fog:
        g=n.new('ShaderNodeGroup');g.node_tree=FG;e=n.new('ShaderNodeEmission');mx=n.new('ShaderNodeMixShader');L(g.outputs[0],mx.inputs[0]);L(g.outputs[1],e.inputs[0]);L(b.outputs[0],mx.inputs[1]);L(e.outputs[0],mx.inputs[2]);L(mx.outputs[0],out.inputs[0])
    return M
def obj(name,me,M,loc=(0,0,0),rot=(0,0,0),smooth=False,parent=None):
    o=D.objects.new(name,me);col.objects.link(o);o.location=loc;o.rotation_euler=rot
    if M:
        me.materials.clear();me.materials.append(M)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if parent:o.parent=parent
    return o
def mesh(v,f,name='m'):
    me=D.meshes.new(name);me.from_pydata(v,[],f);me.update();return me
def box(c,s,M,bev=.004,**k):
    x,y,z=[a/2 for a in s];v=[(i*x,j*y,l*z) for l in(-1,1) for j in(-1,1) for i in(-1,1)];o=obj('box',mesh(v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]),M,c,**k)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    return o
def cyl(c,r,h,M,rot=(0,0,0),n=32,bev=.0015,r2=None,**k):
    r2=r if r2 is None else r2;v=[(r*cos(2*pi*i/n),r*sin(2*pi*i/n),-h/2) for i in range(n)]+[(r2*cos(2*pi*i/n),r2*sin(2*pi*i/n),h/2) for i in range(n)];f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))];o=obj('cyl',mesh(v,f),M,c,rot,**k)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2;b.limit_method='ANGLE'
    return o
def torus(c,r,q,M,rot=(0,0,0),n=48,k=12,**kw):
    v=[((r+q*cos(2*pi*j/k))*cos(2*pi*i/n),(r+q*cos(2*pi*j/k))*sin(2*pi*i/n),q*sin(2*pi*j/k)) for i in range(n) for j in range(k)];f=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)];return obj('tor',mesh(v,f),M,c,rot,smooth=True,**kw)
def text(s,c,size,M,rot=(pi/2,0,0),ext=.0004,al='CENTER',**k):
    t=D.curves.new('t','FONT');t.body=s;t.size=size;t.extrude=ext;t.align_x=al;t.align_y='CENTER'
    if FONT:t.font=FONT
    o=D.objects.new('t',t);col.objects.link(o);o.location=c;o.rotation_euler=rot;t.materials.append(M);return o
def tube(pts,r,M,**k):
    c=D.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    o=D.objects.new('tube',c);col.objects.link(o);c.materials.append(M);
    if k.get('parent'):o.parent=k['parent']
    return o
# ---------- elevator car : x+-.75, y -2.3..0, z 0..2.35
steel=mat('steel',(.68,.69,.70),.3,1,bump=(60,.10,(1,1,.012),.002),rn=(5,.26,.46));dark=mat('dark',(.10,.10,.11),.35,1,bump=(40,.08));rub=mat('rub',(.018,.018,.02),.55,bump=(300,.2,(1,1,1),.0006));flo=mat('flo',(.045,.046,.05),.35,bump=(90,.12),rn=(4,.12,.5));brass=mat('brass',(.75,.55,.28),.22,1);wood=mat('wood',(.10,.04,.02),.32,coat=.4,noise_c=(7,(.05,.018,.008),(.19,.08,.034),(9,9,.5)),bump=(30,.1,(5,5,.3),.002));black=mat('blk',(.006,.006,.007),.25);white=mat('wht',(.75,.75,.73),.5);ink=mat('ink',(.01,.01,.01),.6);lbm=mat('lab',(.8,.8,.78),.5,emit=(.9,.9,.85),es=.10)
box((0,-1.15,-.03),(1.6,2.4,.06),flo,0);box((0,-1.15,2.40),(1.6,2.4,.10),dark,0)
for i in range(11):
    for j in range(17):cyl((-.70+.14*i,-2.24+.138*j,.002),.028,.006,rub,n=18)
box((0,-2.34,1.17),(1.6,.06,2.45),steel,0)
for s in(-1,1):
    box((s*.79,-1.15,1.17),(.06,2.4,2.45),dark,0)
    for k in range(3):
        y=-.40-.74*k;box((s*.750,y,1.62),(.016,.715,1.28),steel,.006);box((s*.750,y,.47),(.016,.715,.80),wood,.006)
        for a in(-1,1):
            for z in(1.03,2.21):cyl((s*.741,y+a*.33,z),.007,.004,dark,(0,pi/2,0),n=14)
    cyl((s*.685,-1.15,.93),.017,2.05,steel,(pi/2,0,0),smooth=True)
    for y in(-.25,-1.15,-2.05):cyl((s*.715,y,.93),.009,.06,steel,(0,pi/2,0))
    box((s*.755,-1.15,.03),(.02,2.3,.07),dark,.003)
    box((s*.635,-.02,1.17),(.27,.07,2.34),steel,.004)
box((0,-.02,2.23),(1.02,.07,.24),steel,.004);box((0,-.02,.012),(1.0,.12,.024),dark,.003)
for x in(-.03,.0,.03):box((x*0,-.045+x,.0255),(1.0,.008,.004),black,0)
# sliding glass doors with frames
gl=D.materials.new('glass');gl.use_nodes=True;t=gl.node_tree;n=t.nodes;L=t.links.new;tr=n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.93,.98,.97,1);gy=n.new('ShaderNodeBsdfGlossy');gy.inputs['Roughness'].default_value=.03;fr=n.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.30;mx=n.new('ShaderNodeMixShader');L(fr.outputs[0],mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(gy.outputs[0],mx.inputs[2]);L(mx.outputs[0],n['Material Output'].inputs[0])
for s in(-1,1):
    box((s*.25,.005,1.08),(.46,.014,2.02),gl,0)
    for x in(.018,.482):box((s*x,.005,1.08),(.036,.034,2.06),dark,.004)
    for z in(.075,2.085):box((s*.25,.005,z),(.46,.034,.05),dark,.004)
    box((s*.0035,-.004,1.08),(.007,.03,2.06),rub,0);cyl((s*.052,-.038,1.1),.009,.42,steel);[cyl((s*.052,-.022,1.1+q),.006,.034,steel,(pi/2,0,0)) for q in(-.17,.17)]
# ceiling light
lm=mat('lamp',(1,1,1),.5,emit=(1,.93,.82),es=6);box((0,-1.15,2.342),(.82,1.5,.02),lm,.004);[box((x,-1.15,2.338),(.02,1.54,.035),steel,.003) for x in(-.42,0,.42)];[box((0,y,2.338),(.86,.02,.035),steel,.003) for y in(-1.92,-1.15,-.38)]
al=D.lights.new('al','AREA');al.shape='RECTANGLE';al.size=.8;al.size_y=1.45;al.color=(1,.90,.76);alo=D.objects.new('al',al);col.objects.link(alo);alo.location=(0,-1.15,2.31);alo.visible_camera=False;alo.visible_glossy=False
# 7-segment display
box((0,-.066,2.23),(.40,.03,.135),black,.005);torus;on=mat('on',(0,0,0),.4,emit=(1,.16,.02),es=9);off=mat('off',(.035,.006,.004),.4);SEG=[]
segs={'a':(0,1,0),'b':(.5,.5,1),'c':(.5,-.5,1),'d':(0,-1,0),'e':(-.5,-.5,1),'f':(-.5,.5,1),'g':(0,0,0)};dig={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg','-':'g',' ':''}
for d in range(6):
    q={}
    for k,(x,z,v) in segs.items():
        c=(-.150+d*.0535+x*.030,-.0825,2.23+z*.0335);s=(.0062,.004,.029) if v else (.025,.004,.0062);q[k]=(box(c,s,on,.0012),box(c,s,off,.0012))
    SEG.append(q)
UM=text('m',(.172,-.0825,2.212),.045,on);UK=text('km',(.176,-.0825,2.212),.030,on)
def show(s):
    s=s.rjust(6)
    for d in range(6):
        for k,(a,b) in SEG[d].items():
            v=k in dig[s[d]];a.hide_render=not v;b.hide_render=v
# control panel, on the right return
PX,PY=.628,-.058;box((PX,PY,1.27),(.185,.012,.66),steel,.004);[cyl((PX+a*.082,PY-.007,1.27+b*.318),.0045,.003,dark,(pi/2,0,0),n=12) for a in(-1,1) for b in(-1,1)]
rows=[('0',1.51),('200',1.43),('1,000',1.35),('3,800',1.27),('10,935',1.19)];BT=[]
def button(z,lab,c,big=False):
    e=mat('ring'+lab,(.02,.02,.02),.4,emit=c,es=0);cyl((PX-.052,PY-.008,z),.0235,.008,dark,(pi/2,0,0));torus((PX-.052,PY-.013,z),.0190,.0022,e,(pi/2,0,0));b=cyl((PX-.052,PY-.013,z),.0165,.010,steel,(pi/2,0,0),n=48);t=text(lab,(PX+.030,PY-.0065,z),.0225 if len(lab)<7 else .0195,lbm);return e,b,t
for l,z in rows:BT.append(button(z,('-' if l!='0' else '')+l+' m',(1,.55,.12)))
text('GOING DOWN',(PX,PY-.0065,1.565),.0155,lbm)
# the hidden button: cover plate slides away
hb=button(1.06,'-6,371 km',(1,.03,.01));cov=box((PX,PY-.012,1.06),(.165,.016,.070),steel,.003);cs=[cyl((PX+a*.070,PY-.021,1.06+b*.024),.004,.004,dark,(pi/2,0,0),n=12,parent=None) for a in(-1,1) for b in(-1,1)]
box((PX,PY-.007,1.125),(.15,.002,.0012),dark,0)
box((-.635,-.057,1.42),(.16,.003,.22),white,.001);text('CAPACITY\n8 PERSONS',(-.635,-.0595,1.475),.021,ink);text('DO NOT OPEN\nBELOW SEA LEVEL',(-.635,-.0595,1.375),.0145,mat('red',(.6,.02,.01),.5))
# handprint on the glass
hm=D.materials.new('hand');hm.use_nodes=True;t=hm.node_tree;n=t.nodes;L=t.links.new;tc=n.new('ShaderNodeTexCoord');qn=n.new('ShaderNodeTexNoise');qn.inputs['Scale'].default_value=55;qn.inputs['Detail'].default_value=8;rp=n.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].position=.36;rp.color_ramp.elements[1].position=.60;df=n.new('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(.75,.80,.76,1);em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(.7,.85,.8,1);em.inputs[1].default_value=.10;ad=n.new('ShaderNodeAddShader');tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');L(tc.outputs['Object'],qn.inputs['Vector']);L(qn.outputs[0],rp.inputs[0]);L(rp.outputs[0],mx.inputs[0]);L(df.outputs[0],ad.inputs[0]);L(em.outputs[0],ad.inputs[1]);L(tr.outputs[0],mx.inputs[1]);L(ad.outputs[0],mx.inputs[2]);L(mx.outputs[0],n['Material Output'].inputs[0])
HP=[]
def blob(x,z,a,b,r,cx,cz,sc):
    n=40;v=[(0,0,0)]+[((a*cos(q)*cos(r)-b*sin(q)*sin(r))*(1+.06*sin(5*q+x*90)),0,(a*cos(q)*sin(r)+b*sin(q)*cos(r))*(1+.06*sin(5*q+x*90))) for q in[2*pi*i/n for i in range(n)]];o=obj('hp',mesh([(p[0]*sc,p[1],p[2]*sc) for p in v],[(0,1+i,1+(i+1)%n) for i in range(n)]),hm,(cx+x*sc,.0145,cz+z*sc));HP.append(o)
def hand(cx,cz,sc,mir,tilt):
    P=[(-.010,-.022,.034,.022,.5),(.012,-.020,.026,.030,-.2),(0,.014,.038,.014,0)]
    for i,(x,z,l,a) in enumerate([(-.033,.040,.030,.20),(-.011,.048,.036,.05),(.012,.046,.034,-.07),(.034,.034,.027,-.22)]):
        for k,(w,h,d) in enumerate([(.0088,.0150,.0),(.0082,.0140,.027),(.0085,.0125,.053)]):
            P.append((x-sin(a)*(d*l/.031),z+cos(a)*(d*l/.031),w,h,a))
    P+=[(-.054,-.004,.0095,.015,.75),(-.074,.018,.0095,.013,.7)]
    for x,z,a,b,r in P:
        x*=mir;r*=mir;X=x*cos(tilt)-z*sin(tilt);Z=x*sin(tilt)+z*cos(tilt);blob(X,Z,a,b,r+tilt,cx,cz,sc)
hand(-.24,1.36,1.18,1,.12)
# ---------- world: water / sky
W=D.worlds.new('w');S.world=W;W.use_nodes=True;t=W.node_tree;n=t.nodes;L=t.links.new;bg=n['Background'];tc=n.new('ShaderNodeTexCoord');sx=n.new('ShaderNodeSeparateXYZ');L(tc.outputs['Generated'],sx.inputs[0]);mr=n.new('ShaderNodeMapRange');mr.inputs[1].default_value=-.55;mr.inputs[2].default_value=.75;L(sx.outputs[2],mr.inputs[0]);wr=n.new('ShaderNodeValToRGB');wr.color_ramp.elements.new(.42);L(mr.outputs[0],wr.inputs[0])
mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,1,.35);L(tc.outputs['Generated'],mp.inputs[0]);nn=n.new('ShaderNodeTexNoise');nn.noise_dimensions='4D';nn.inputs['Scale'].default_value=1.7;nn.inputs['Detail'].default_value=3;L(mp.outputs[0],nn.inputs['Vector']);r2=n.new('ShaderNodeValToRGB');r2.color_ramp.elements[0].position=.46;r2.color_ramp.elements[1].position=.72;L(nn.outputs[0],r2.inputs[0]);mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';L(r2.outputs[0],mu.inputs[0]);L(mr.outputs[0],mu.inputs[1]);ray=n.new('ShaderNodeMath');ray.operation='MULTIPLY_ADD';ray.inputs[2].default_value=1;L(mu.outputs[0],ray.inputs[0]);L(wr.outputs[0],bg.inputs[0]);L(ray.outputs[0],bg.inputs[1])
def world(dn,hz,up,rays,k,f):
    e=wr.color_ramp.elements;e[0].color=(*dn,1);e[1].color=(*hz,1);e[2].color=(*up,1);ray.inputs[1].default_value=rays;nn.inputs['W'].default_value=f*.012;fk.outputs[0].default_value=-k;fcol.outputs[0].default_value=(*hz,1)
sun=D.lights.new('sun','SUN');sun.angle=.08;so=D.objects.new('sun',sun);col.objects.link(so);so.rotation_euler=(.5,.25,0)
SP=[]
for x in(-.55,.55):
    l=D.lights.new('sp','SPOT');l.spot_size=1.35;l.spot_blend=.8;l.color=(.86,.96,1);l.shadow_soft_size=.05;o=D.objects.new('sp',l);col.objects.link(o);o.location=(x,.25,2.75);o.rotation_euler=(1.15,0,-x*.35);SP.append((l,o))
# ================= PART 2 : THE ROCK =================
import numpy as np
hb[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=6   # the red button is lit
for o in [cov]+cs:D.objects.remove(o)
# the wall panel that gets knocked from the inside
for o in list(D.objects):
    if o.type=='MESH' and (o.location-Vector((-.750,-1.14,1.62))).length<.002:D.objects.remove(o)
# ---- numpy noise, periodic in z
def vn(x,z,sc,pz,seed):
    r=np.random.default_rng(seed);P=max(1,round(pz*sc));sz=P/pz;G=r.random((64,P));X=x*sc+20;Zz=z*sz;i=np.floor(X).astype(int);j=np.floor(Zz).astype(int);u=X-i;v=Zz-j;u=u*u*(3-2*u);v=v*v*(3-2*v);g=lambda a,b:G[a%64,b%P]
    return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v-.5
def fbm(x,z,sc,pz,seed,o=4):return sum(vn(x,z,sc*2**k,pz,seed+k)*.5**k for k in range(o))
def cells(x,z,sx,sz,pz,seed):
    r=np.random.default_rng(seed);P=max(1,round(pz*sz));q=P/pz;J=r.random((64,P,2))*.8+.1;K=r.random((64,P,3));X=x*sx+20;Z=z*q;i=np.floor(X).astype(int);j=np.floor(Z).astype(int);d1=np.full(x.shape,9.);d2=d1.copy();id_=np.zeros(x.shape+(3,));ox=np.zeros(x.shape);oz=ox.copy()
    for a in(-1,0,1):
        for b in(-1,0,1):
            p=J[(i+a)%64,(j+b)%P];dx=X-(i+a+p[...,0]);dz=Z-(j+b+p[...,1]);d=np.hypot(dx,dz);n=d<d1;d2=np.where(n,d1,np.minimum(d2,d));d1=np.where(n,d,d1);id_=np.where(n[...,None],K[(i+a)%64,(j+b)%P],id_);ox=np.where(n,dx,ox);oz=np.where(n,dz,oz)
    return id_,ox,oz,d2-d1
HT=6.0
def slab(name,M,fn,z0,z1,par,off,nx=230,res=.0145,y0=.46):
    nz=int((z1-z0)/res);X,Zg=np.meshgrid(np.linspace(-1.7,1.7,nx),np.linspace(z0,z1,nz+1));Y=y0-fn(X,Zg);v=np.stack([X,Y,Zg],-1).reshape(-1,3);k=(np.arange(nz)[:,None]*nx+np.arange(nx-1)).ravel();f=np.stack([k,k+1,k+nx+1,k+nx],-1);me=D.meshes.new(name);me.from_pydata(v.tolist(),[],f.tolist());me.update();o=obj(name,me,M,(0,0,off),smooth=True,parent=par);OUT.add(o.name);return o
OUT=set();E1,E2,E3=[D.objects.new(q,None) for q in('E1','E2','E3')];[col.objects.link(e) for e in(E1,E2,E3)]
def broken(x,z,s,sx=2.6,sz=3.4,am=1):# fractured faces
    i,dx,dz,e=cells(x+.10*fbm(x,z,3,HT,s+9),z,sx,sz,HT,s);i2,ax,az,e2=cells(x,z,sx*3.1,sz*3.1,HT,s+3)
    h=.10*(i[...,0]-.5)+.09*(i[...,1]-.5)*dx+.10*(i[...,2]-.5)*dz-.035*np.exp(-e*16);h+=.030*(i2[...,0]-.5)+.03*(i2[...,1]-.5)*ax+.03*(i2[...,2]-.5)*az-.010*np.exp(-e2*14);return am*(h+.035*fbm(x,z,5,HT,s+20,5))
# ---- rock shader: colours, veins, grains, inner heat
HEAT=[]
def rockm(name,c1,c2,c3,sc=2.2,grain=None,rough=.8,vein=None,strat=0,bump=.5,coat=0):
    M=D.materials.new(name);M.use_nodes=True;t=M.node_tree;n=t.nodes;L=t.links.new;b=n['Principled BSDF'];tc=n.new('ShaderNodeTexCoord');P=tc.outputs['Object']
    def tn(s,de=5,st=(1,1,1),ro=.62):
        m=n.new('ShaderNodeMapping');m.inputs['Scale'].default_value=st;L(P,m.inputs[0]);q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=s;q.inputs['Detail'].default_value=de;q.inputs['Roughness'].default_value=ro;L(m.outputs[0],q.inputs['Vector']);return q
    def rp(src,*st):
        q=n.new('ShaderNodeValToRGB');e=q.color_ramp.elements
        while len(e)<len(st):e.new(.5)
        for k,(p,c) in zip(e,st):k.position=p;k.color=(*c,1)
        L(src,q.inputs[0]);return q.outputs[0]
    def mixc(fac,a,bb,mode='MIX'):
        q=n.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type=mode;S_=q.inputs;L(a,S_[6])
        if isinstance(bb,tuple):S_[7].default_value=(*bb,1)
        else:L(bb,S_[7])
        if isinstance(fac,float):S_[0].default_value=fac
        else:L(fac,S_[0])
        return q.outputs[2]
    a=tn(sc,6,(1,1,1+strat*5));c=rp(a.outputs[0],(.32,c1),(.50,c2),(.68,c3));fine=tn(38,3);c=mixc(.55,c,rp(fine.outputs[0],(.3,(.35,)*3),(.7,(1.35,)*3)),'MULTIPLY');hgt=fine.outputs[0];b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.15
    if grain:
        vo=n.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=grain[0];wm=n.new('ShaderNodeVectorMath');wm.operation='MULTIPLY_ADD';wm.inputs[1].default_value=(.03,)*3;L(tn(14,2).outputs[1],wm.inputs[0]);L(P,wm.inputs[2]);L(wm.outputs[0],vo.inputs['Vector']);sp=n.new('ShaderNodeSeparateColor');L(vo.outputs['Color'],sp.inputs[0]);gc=rp(sp.outputs[0],*grain[1]);c=mixc(grain[2],c,gc);hgt=sp.outputs[1]
        r_=n.new('ShaderNodeMapRange');r_.inputs[3].default_value=.12;r_.inputs[4].default_value=.6;L(sp.outputs[2],r_.inputs[0]);L(r_.outputs[0],b.inputs['Roughness'])
    if vein:
        w=tn(vein[0],4);ma=n.new('ShaderNodeMath');ma.operation='SUBTRACT';ma.inputs[1].default_value=.5;L(w.outputs[0],ma.inputs[0]);ab=n.new('ShaderNodeMath');ab.operation='ABSOLUTE';L(ma.outputs[0],ab.inputs[0]);c=mixc(rp(ab.outputs[0],(0,(1,1,1)),(vein[2],(0,0,0))),c,vein[1])
    L(c,b.inputs['Base Color']);bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.012;L(hgt,bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
    # heat: glowing cracks that spread through the rock
    hv=n.new('ShaderNodeTexVoronoi');hv.feature='DISTANCE_TO_EDGE';hv.inputs['Scale'].default_value=3.3;hw=n.new('ShaderNodeVectorMath');hw.operation='MULTIPLY_ADD';hw.inputs[1].default_value=(.35,)*3;L(tn(3.2,4).outputs[1],hw.inputs[0]);L(P,hw.inputs[2]);L(hw.outputs[0],hv.inputs['Vector']);k=n.new('ShaderNodeMath');k.operation='DIVIDE';wd=n.new('ShaderNodeValue');wd.outputs[0].default_value=.01;L(hv.outputs[0],k.inputs[0]);L(wd.outputs[0],k.inputs[1])
    ex=n.new('ShaderNodeMath');ex.operation='POWER';ex.inputs[0].default_value=.37;L(k.outputs[0],ex.inputs[1]);bl=n.new('ShaderNodeMath');bl.operation='MULTIPLY';L(ex.outputs[0],bl.inputs[0]);L(rp(tn(1.6,3).outputs[0],(.35,(.15,)*3),(.65,(1,1,1))),bl.inputs[1]);L(rp(bl.outputs[0],(0,(.10,.003,0)),(.45,(.9,.10,.008)),(1,(1,.52,.12))),b.inputs['Emission Color']);es=n.new('ShaderNodeMath');es.operation='MULTIPLY';es.inputs[1].default_value=0;L(bl.outputs[0],es.inputs[0]);L(es.outputs[0],b.inputs['Emission Strength']);HEAT.append((wd,es));return M
sed=rockm('sed',(.055,.036,.022),(.17,.115,.065),(.34,.27,.18),1.5,strat=2.2,rough=.95,bump=.6)
bas=rockm('bas',(.018,.019,.022),(.055,.055,.058),(.13,.105,.08),1.9,rough=.72,vein=(1.1,(.17,.16,.145),.007),bump=.55)
kim=rockm('kim',(.012,.018,.024),(.035,.050,.060),(.085,.095,.095),2.3,grain=(26,[(.0,(.008,.012,.016)),(.6,(.05,.07,.08)),(.93,(.14,.03,.02))],.45),bump=.6,coat=.15)
oli=rockm('oli',(.018,.026,.012),(.055,.074,.028),(.105,.118,.048),2.0,grain=(44,[(0,(.022,.030,.014)),(.35,(.055,.076,.028)),(.75,(.120,.140,.052)),(.90,(.24,.25,.13)),(.95,(.010,.010,.010))],.70),bump=.8,coat=.35)
# seabed, then broken basalt with the borehole
slab('sedw',sed,lambda x,z:.05*fbm(x,z,1.2,HT,5,6)+.05*fbm(x*.25,z,7,HT,15,4)+.03*(cells(x,z,3.5,8,HT,9)[0][...,1]-.5)-.10*np.exp(z*9)+.02*(cells(x,z,5,9,HT,4)[0][...,0]>.93),-2.3,0,E1,0)
bdm=mat('bedm',(.30,.25,.19),.95,noise_c=(1.4,(.16,.13,.09),(.40,.34,.25)),bump=(14,.7,(1,1,1),.03));N=70;v=[(-5+10*i/N,.52+7*(j/N)**1.4,.05*noise.noise(Vector((i*.23,j*.2,1)))-.02) for j in range(N+1) for i in range(N+1)];OUT.add(obj('bd',mesh(v,[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(N) for i in range(N)]),bdm,smooth=True,parent=E1).name)
SPD=[(0,.034),(60,.040),(92,.060),(118,.030),(130,.010),(150,.010),(168,.10),(200,.55),(224,.62),(238,.016),(292,.016),(312,.55),(324,.55),(338,.018),(402,.018),(432,.62),(462,.75),(469,0),(700,0)]
ZS=[0.]
for f in range(1,701):ZS.append(ZS[-1]+KF(f,SPD))
BITZ=1.33-(ZS[138]+1.55)      # local height of the drill bit
XH=.235
def groove(x,z,o):
    zz=z+o;m=np.clip((-2.75-zz)/.35,0,1)*(zz>BITZ-.10);r=np.abs(x-XH-.008*np.sin(zz*9));return m*np.sqrt(np.clip(.120**2-r**2,0,None))*1.5
tile=-2.3
for q in range(1,7):
    o=tile-HT*q
    if o+HT>BITZ-.3:slab('basG%d'%q,bas,lambda x,z,o=o:broken(x,z,11)-groove(x,z,o),0,HT,E1,o)
    elif 'B0' not in dir():B0=slab('bas',bas,lambda x,z:broken(x,z,11),0,HT,E1,o)
    else:
        c=D.objects.new('bas',B0.data);col.objects.link(c);c.parent=E1;c.location=(0,0,o);OUT.add(c.name)
pip=mat('pipe',(.30,.25,.21),.38,.9,noise_c=(7,(.10,.045,.022),(.42,.40,.38)),bump=(50,.35));bitm=mat('bitm',(.50,.44,.34),.30,1,noise_c=(11,(.16,.08,.04),(.62,.54,.40)));Yh=.47
def E1o(o):o.parent=E1;OUT.add(o.name);return o
for q in range(8):
    z=BITZ+.27+.8*q
    if z+.4<-2.6:tp=z+1.2>=-2.6;E1o(cyl((XH,Yh+(.15 if tp else 0),z+.4),.046,.84,pip,(-.38 if tp else 0,0,0),n=28,smooth=False));E1o(cyl((XH,Yh,z+.06),.060,.13,pip,n=28))
E1o(cyl((XH,Yh,BITZ+.20),.066,.13,pip,n=28,r2=.060));E1o(cyl((XH,Yh,BITZ+.10),.104,.10,bitm,n=28,r2=.075))
for a in(0,2*pi/3,4*pi/3):
    cx,cy=XH+.045*sin(a),Yh-.045*cos(a);E1o(cyl((cx,cy,BITZ+.015),.030,.10,bitm,(0,0,0),n=20,r2=.058))
    for j in range(4):
        for i in range(10):
            b=2*pi*i/10+j*.3;rr=.030+.028*(j/3);E1o(cyl((cx+rr*sin(b),cy-rr*cos(b),BITZ-.03+.028*j),.0075,.016,steel,(pi/2+.2,0,b),n=8,bev=0,r2=.003))
# diamonds in dark rock
kfn=lambda x,z:broken(x,z,31,2.0,2.5,.9)
KB=slab('kim',kim,kfn,0,HT,E2,0)
dm=D.materials.new('dia');dm.use_nodes=True;t=dm.node_tree;n=t.nodes;L=t.links.new;b=n['Principled BSDF'];b.inputs['Base Color'].default_value=(.90,.97,1,1);b.inputs['Roughness'].default_value=.03;b.inputs['IOR'].default_value=2.4;b.inputs['Metallic'].default_value=.55;ge=n.new('ShaderNodeNewGeometry');lw=n.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;cr=n.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(.75,.93,1,1);cr.color_ramp.elements[1].color=(.05,.14,.24,1);L(lw.outputs[1],cr.inputs[0]);L(cr.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.28
rg=np.random.default_rng(7);dv=[];df_=[]
for i in range(150):
    x=rg.uniform(-1.0,1.0);z=rg.uniform(.1,HT-.1);r=.010+.050*rg.random()**3.2;y=.46-float(kfn(np.array([[x]]),np.array([[z]]))[0,0])-r*.42;E=Euler(rg.uniform(0,6,3)).to_matrix();B=len(dv);pts=[(r,0,0),(0,r,0),(-r,0,0),(0,-r,0)]
    # truncated octahedron tips give extra facets
    for p in pts:dv.append(tuple(E@Vector(p)+Vector((x,y,z))))
    for sg in(1,-1):
        for p in pts:dv.append(tuple(E@Vector((p[0]*.30,p[1]*.30,sg*r*.72))+Vector((x,y,z))))
        dv.append(tuple(E@Vector((0,0,sg*r*.80))+Vector((x,y,z))))
    for k in range(4):
        q=(k+1)%4;df_+=[(B+k,B+q,B+4+q,B+4+k),(B+4+k,B+4+q,B+8),(B+q,B+k,B+9+k,B+9+q),(B+9+q,B+9+k,B+13)]
DI=obj('dia',mesh(dv,df_),dm,(0,0,0),parent=E2);OUT.add(DI.name)
def copies(L_,par,n):
    for q in range(1,n):
        for s in L_:c=D.objects.new('cp',s.data);col.objects.link(c);c.parent=par;c.location=(0,0,-HT*q);OUT.add(c.name)
copies([KB,DI],E2,4)
# green mantle
def ofn(x,z):
    i,dx,dz,e=cells(x,z,15,16,HT,55);return broken(x,z,41,1.5,1.9,1.15)+.009*(i[...,0]-.5)+.014*(i[...,1]-.5)*dx+.014*(i[...,2]-.5)*dz
OB=slab('oli',oli,ofn,0,HT,E3,0,nx=300,res=.0115);copies([OB],E3,int((ZS[469]-ZS[318]+7)/HT)+2)
Z3=min(np.arange(-3.4,2.5,.1),key=lambda z:sum(1 for f in list(range(332,410))+[469]*60 if -.3<((z+ZS[f]-ZS[318]+.3)%HT)-.3<2.4));Z3=float(Z3)
print('Z3',Z3,'seams at',[(f,round((Z3+ZS[f]-ZS[318])%HT,2)) for f in(335,370,405,469)],'kim',[round((-3.4+ZS[f]-ZS[212])%HT,2) for f in(236,265,294)])
RF={'E1':(E1,0,1.55),'E2':(E2,212,-3.4),'E3':(E3,318,Z3)}
for e,f0,z0 in RF.values():
    for f in range(0,700):e.location=(0,0,z0+ZS[f]-ZS[f0]);e.keyframe_insert('location',index=2,frame=f)
# ---- the steel panel
PY0,PY1,PZ0,PZ1=-1.4975,-.7825,.985,2.255;pn=(300,520);Yp,Zp=np.meshgrid(np.linspace(PY0,PY1,pn[0]),np.linspace(PZ0,PZ1,pn[1]));k=(np.arange(pn[1]-1)[:,None]*pn[0]+np.arange(pn[0]-1)).ravel();pf=np.stack([k,k+1,k+pn[0]+1,k+pn[0]],-1)[:,::-1]
me=D.meshes.new('panel');me.from_pydata(np.stack([np.full(Yp.shape,-.742),Yp,Zp],-1).reshape(-1,3).tolist(),[],pf.tolist());me.update();PAN=obj('panel',me,steel,smooth=True);OUT.add(PAN.name)
edge=np.clip(np.minimum(np.minimum(Yp-PY0,PY1-Yp),np.minimum(Zp-PZ0,PZ1-Zp))/.06,0,1)
def cap(ax,az,bx,bz,r0,r1):
    vx,vz=bx-ax,bz-az;t=np.clip(((U-ax)*vx+(V-az)*vz)/(vx*vx+vz*vz),0,1);return np.hypot(U-ax-t*vx,V-az-t*vz)-(r0+(r1-r0)*t)
sc=1.22;U=(Yp+1.13)/sc;V=(Zp-1.56)/sc;c_,s_=cos(-.10),sin(-.10);U,V=U*c_-V*s_,U*s_+V*c_
import cv2
fg=[];tips=[(-.040,.030,.092,.27),(-.014,.042,.112,.08),(.014,.040,.106,-.07),(.040,.026,.084,-.25)]
for x,z,l,a in tips:
    kx,kz=x-sin(a)*l*.5,z+cos(a)*l*.5;fg+=[cap(x,z,kx,kz,.0125,.0112),cap(kx,kz,x-sin(a*1.2)*l,z+cos(a)*l,.0112,.0088)]
fg+=[cap(-.030,-.040,-.070,.004,.021,.0145),cap(-.070,.004,-.098,.042,.0140,.0100)]
palm=np.hypot(U/1.0,(V+.006)/1.08)-.050;fg+=[palm,cap(-.018,-.050,.022,-.050,.026,.024)]
kk=.0045;dh=-kk*np.log(sum(np.exp(-np.clip(g,-.02,.4)/kk) for g in fg));inn=np.clip(-dh/.013,0,1);HAND=.55/(1+np.exp(np.clip(dh/.0035,-50,50)))+.45*np.sqrt(1-(1-inn)**2)
HAND+=.16*np.exp(-((U-.030)**2+(V+.030)**2)/.020**2)+.20*np.exp(-((U+.030)**2+(V+.026)**2)/.020**2)-.05*np.exp(-((U)**2+(V)**2)/.018**2)
HAND=cv2.GaussianBlur(HAND,(0,0),1.9);BROAD=np.exp(-(np.maximum(dh,0)/.050)**1.2)
KN=[(540,-1.36,1.86),(550,-.92,1.80),(560,-1.34,1.27)]
BUMP=[(.026*np.exp(-((np.hypot(Yp-y,(Zp-z)*1.1)/.052)**2))+.014*np.exp(-(np.hypot(Yp-y,Zp-z)/.105)**2)+.0016*np.cos(np.arctan2(Zp-z,Yp-y)*7+i)*np.exp(-((np.hypot(Yp-y,Zp-z)-.085)/.04)**2)) for i,(f,y,z) in enumerate(KN)]
LAST=[None]
def panel(f):
    h=0*Yp
    for (k,y,z),b in zip(KN,BUMP):
        if f>=k:q=f-k;h=h+b*(1+.35*exp(-q*.7)*cos(q*1.9))
    p=ss(574,618,f)
    if p>0:h=h+p*(.036*HAND+.020*BROAD)+.0012*sin(f*1.7)*BROAD*p
    key=round(float(h.max()),6)
    if key==LAST[0]:return
    LAST[0]=key;me=PAN.data;me.vertices.foreach_set('co',np.stack([-.742+h*edge,Yp,Zp],-1).reshape(-1).astype(np.float32));me.update()
# heat coming through the glass
gw=D.lights.new('gw','AREA');gw.shape='RECTANGLE';gw.size=.95;gw.size_y=1.9;gw.color=(1,.30,.06);gwo=D.objects.new('gw',gw);col.objects.link(gwo);gwo.location=(0,.05,1.08);gwo.rotation_euler=(-pi/2,0,0);gwo.visible_camera=False;gwo.visible_glossy=False
fl=D.lights.new('fl','AREA');fl.shape='RECTANGLE';fl.size=.9;fl.size_y=.10;fl.color=(.90,.96,1);flo_=D.objects.new('fl',fl);col.objects.link(flo_);flo_.location=(0,.10,2.55);flo_.rotation_euler=(.42,0,0)
# ---------- join everything in the car that never moves
keep={o.name for q in SEG for p in q.values() for o in p}|{o.name for o in HP}|{UM.name,UK.name}|OUT
dg=bpy.context.evaluated_depsgraph_get();import bmesh;by={}
def merge(L,par=None):
    by={}
    for o in L:by.setdefault(o.data.materials[0].name,[]).append(o)
    for k,q in by.items():
        bm=bmesh.new()
        for o in q:
            m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));m.transform(o.matrix_basis);bm.from_mesh(m)
        me=D.meshes.new('J');bm.to_mesh(me);bm.free();obj('J_'+k,me,D.materials[k],parent=par)
        for o in q:D.objects.remove(o)
merge([o for o in list(D.objects) if o.type in('MESH','FONT') and o.name not in keep])
# ---------- camera + render
cd=D.cameras.new('c');cam=D.objects.new('c',cd);col.objects.link(cam);S.camera=cam;cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.clip_start=.01
S.render.engine='CYCLES';C=S.cycles;C.samples=int(os.environ.get('SPP',24));C.use_denoising=True;C.use_adaptive_sampling=True;C.adaptive_threshold=.03;C.max_bounces=3;C.diffuse_bounces=1;C.glossy_bounces=2;C.transparent_max_bounces=6;W.cycles.sampling_method='MANUAL';W.cycles.sample_map_resolution=128;C.light_sampling_threshold=.03;C.adaptive_min_samples=6;C.denoising_prefilter='FAST';C.denoising_quality='BALANCED'
for q in D.materials:q.cycles.emission_sampling='NONE';C.sample_clamp_indirect=3;C.sample_clamp_direct=12;C.caustics_reflective=C.caustics_refractive=False
S.render.resolution_x,S.render.resolution_y=[int(q) for q in os.environ.get('RES','720x1280').split('x')];S.render.use_persistent_data=True;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=96
try:S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
except Exception as e:print('look',e)
S.render.use_motion_blur=True;S.render.motion_blur_shutter=.5;W.cycles.sampling_method='NONE'
CK=[(0,10936),(60,11420),(92,11830),(118,12225),(138,12262),(150,12270),(168,14000),(200,60000),(224,148000),(238,150000),(292,153000),(312,290000),(324,398000),(338,410000),(402,440000),(432,1300000),(462,2780000),(469,2890000),(700,2890000)]
def depth(f):
    for (a,u),(b,v) in zip(CK,CK[1:]):
        if f<=b:return u+(v-u)*(f-a)/(b-a)
    return CK[-1][1]
def setf(f):
    S.render.use_motion_blur=KF(f,SPD)>.05;S.frame_set(f);d=depth(f);km=d>=99999;show('-'+str(int(d/1000) if km else int(d)));UM.hide_render=km;UK.hide_render=not km
    li=1.0
    if 168<=f<236 or 296<=f<334 or 404<=f<468:li=1-.6*(sin(f*2.7)*sin(f*1.3)>.42)
    if 466<=f<474:li=.15 if f%3 else .8
    if 504<=f<534:li=1-.75*(sin(f*3.1)>.55)
    if f in(540,541,550,560,561):li=.25
    if 606<=f<628:li=1-.6*(sin(f*2.3)>.5)
    if f>=628:li=0
    ht=KF(f,[(150,0),(225,.05),(300,.10),(402,.20),(450,.80),(470,1.0),(640,1.0)]);hc=1+.12*sin(f*.21)+.06*sin(f*.53)
    lp=li*(1 if f<500 else .8);al.energy=lp*lerp(34,24,ht);lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.02+2.4*lp
    if f>=520:al.energy*=.75
    for wd,es in HEAT:wd.outputs[0].default_value=.004+.075*ht**1.5;es.inputs[1].default_value=(0 if ht<.02 else 7.5*ht**1.6)*hc
    gw.energy=(26*ht**2.2)*hc*(1 if f<628 else .25)
    k=lerp(1,.35,ss(420,466,f))*(li if f>=466 else 1)
    fl.energy=30*k
    for x,(l,o) in zip((-.55,.55),SP):l.energy=150*k;l.shadow_soft_size=.03;o.location=(x,.02,2.62);o.rotation_euler=(.42,0,-x*.55)
    sun.energy=0;world((0,.0003,.0008),(.0004,.003,.0045),(0,.0006,.0012),0,.05,f)
    for e,a,b in((E1,0,224),(E2,224,318),(E3,318,900)):
        for o in e.children:o.hide_render=not(a<=f<b and -7<e.matrix_world.translation.z+o.location.z<6.2)
    for o in HP:o.hide_render=f>=404
    panel(f)
    # camera
    sp=KF(f,SPD);sh=.0022+.012*min(1,sp/.6)+(.035*exp(-(f-468)/4) if f>=468 else 0)+sum(.013*exp(-(f-k)/3) for k in(504,512,520) if f>=k)+sum(.020*exp(-(f-k)/3) for k in(540,550,560) if f>=k)+(.006*ss(574,618,f) if f>=574 else 0)
    j=Vector((.3*sin(f*.13)+.8*sin(f*1.9)*(sh>.004),.3*sin(f*1.1)*(sh>.004),cos(f*.17)+.6*cos(f*2.3)*(sh>.004)))*sh
    p=KF(f,[(0,(.0,-1.05,1.46)),(60,(.0,-1.55,1.42)),(110,(.05,-1.50,1.42)),(140,(.10,-1.05,1.38)),(160,(.06,-1.25,1.40)),(224,(0,-1.75,1.42)),(238,(0,-1.45,1.42)),(292,(-.06,-.95,1.40)),(314,(0,-1.65,1.42)),(338,(.03,-1.50,1.42)),(402,(.08,-1.02,1.40)),(440,(0,-1.75,1.42)),(500,(.06,-1.62,1.45)),(536,(.46,-1.20,1.52)),(572,(.40,-1.14,1.53)),(628,(-.09,-1.10,1.55)),(640,(-.12,-1.10,1.55))])
    t=KF(f,[(0,(0,0,1.34)),(60,(0,0,1.40)),(110,(.04,0,1.40)),(140,(.16,0,1.34)),(160,(.02,0,1.40)),(224,(0,0,1.44)),(292,(-.03,0,1.40)),(402,(.02,0,1.40)),(440,(0,0,1.44)),(504,(0,0,1.44)),(520,(-.70,-.30,1.48)),(536,(-.75,-1.10,1.54)),(572,(-.75,-1.14,1.54)),(628,(-.75,-1.13,1.56)),(640,(-.75,-1.13,1.56))])
    p=Vector(p)+j;t=Vector(t)+j*.6;cam.location=p;q=(t-p).to_track_quat('-Z','Y').to_euler();q.rotate_axis('Z',j.x*.6+(.05*sin(pi*ss(504,536,f))));cam.rotation_euler=q;cd.lens=17;cd.dof.use_dof=False;C.seed=f
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True)
    fr=[int(x) for x in sys.argv[2].split(',')] if ',' in sys.argv[2] else list(range(*[int(x) for x in sys.argv[2].split(':')]))
    fr=[f for i,f in enumerate(sorted(fr,key=lambda f:(min(k for k in range(5) if f%(16>>k)==0),f)))]
    for f in fr:
        fn=f'{out}/f{f:04d}.jpg'
        if os.path.exists(fn):continue
        t=time.time();setf(f);S.render.filepath=fn;bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t,1),flush=True)
