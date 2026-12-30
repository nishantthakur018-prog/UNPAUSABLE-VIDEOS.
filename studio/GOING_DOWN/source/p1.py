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
text('m',(.172,-.0825,2.212),.045,on)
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
# B: waterline
SEA=D.objects.new('SEA',None);col.objects.link(SEA)
seam=mat('sea',(.004,.022,.032),.06,bump=(1.1,.9,(1,1,1),.35));N=60;obj('sea',mesh([(-60+120*i/N,.06+110*(j/N)**2,0) for j in range(N+1) for i in range(N+1)],[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(N) for i in range(N)]),seam,parent=SEA)
wm=D.materials.new('wsheet');wm.use_nodes=True;t=wm.node_tree;n=t.nodes;L=t.links.new;tc=n.new('ShaderNodeTexCoord');sx=n.new('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],sx.inputs[0]);rp=n.new('ShaderNodeValToRGB');mr3=n.new('ShaderNodeMapRange');mr3.inputs[1].default_value=-2.2;mr3.inputs[2].default_value=0;L(sx.outputs[2],mr3.inputs[0]);L(mr3.outputs[0],rp.inputs[0]);rp.color_ramp.elements[0].color=(.004,.030,.045,1);rp.color_ramp.elements[1].color=(.03,.17,.20,1);em=n.new('ShaderNodeEmission');L(rp.outputs[0],em.inputs[0]);qn=n.new('ShaderNodeTexNoise');qn.inputs['Scale'].default_value=3.2;qn.inputs['Detail'].default_value=7;qm=n.new('ShaderNodeMapping');qm.inputs['Scale'].default_value=(1,1,2.6);L(tc.outputs['Object'],qm.inputs[0]);L(qm.outputs[0],qn.inputs['Vector']);qr=n.new('ShaderNodeMapRange');qr.inputs[1].default_value=.3;qr.inputs[2].default_value=.7;qr.inputs[3].default_value=.35;qr.inputs[4].default_value=1.25;L(qn.outputs[0],qr.inputs[0]);L(qr.outputs[0],em.inputs[1]);L(em.outputs[0],n['Material Output'].inputs[0])
SHE=obj('sheet',mesh([(-1.0+2*i/80,0,z) for z in(0,-3.2) for i in range(81)],[(i,i+1,82+i,81+i) for i in range(80)]),wm,(0,.055,0));men=mat('men',(.6,.8,.85),.05,emit=(.55,.85,.9),es=.7);MEN=tube([(-1+2*i/80,0,0) for i in range(81)],.006,men)
def wave(x,f):return .030*sin(x*5+f*.21)+.018*sin(x*11-f*.33)+.010*sin(x*23+f*.5)
# C: fish
fm=mat('fish',(.42,.52,.58),.28,.75,fog=True)
def fishmesh():
    v=[];f=[];A=14;K=10
    for i in range(A+1):
        u=i/A;h=.5*(sin(pi*min(1,u*1.02))**.75)*.27*(1-.35*u)+.012;w=h*.42
        for j in range(K):v.append((u-.5,w*cos(2*pi*j/K),h*sin(2*pi*j/K)))
    for i in range(A):
        for j in range(K):f.append((i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j))
    b=len(v);v+=[(.46,0,0),(.70,0,.17),(.62,0,0),(.70,0,-.17),(-.08,0,.12),(.22,0,.20),(.24,0,.07),(.0,0,-.11),(.16,0,-.19),(.2,0,-.07)];f+=[(b,b+1,b+2),(b,b+2,b+3),(b+4,b+5,b+6),(b+7,b+9,b+8)];return mesh(v,f)
fme=fishmesh();fme.materials.append(fm);FI=[]
for i in range(150):
    o=D.objects.new('f',fme);col.objects.link(o);a=R()*6.28;q=R()**.6;FI.append((o,Vector((cos(a)*q*2.2,3.3+sin(a)*q*1.8,(R()-.5)*2.4)),R()*6.28,.26+.14*R()))
fme.polygons.foreach_set('use_smooth',[True]*len(fme.polygons))
# bubbles / marine snow / lights in the dark
sn=mat('snow',(.8,.85,.85),.8,fog=True,emit=(.5,.7,.75),es=.03);sme=mesh([(cos(a)*sin(b),sin(a)*sin(b),cos(b)) for b in(.6,1.57,2.5) for a in[2*pi*i/6 for i in range(6)]],[(i+6*j,(i+1)%6+6*j,(i+1)%6+6*j+6,i+6*j+6) for j in range(2) for i in range(6)]+[tuple(range(6))[::-1],tuple(range(12,18))]);sme.materials.append(sn);SN=[]
for i in range(230):
    o=D.objects.new('s',sme);col.objects.link(o);SN.append((o,Vector(((R()-.5)*3.2,.3+R()**1.5*4.5,R()*4.2)),.0016+.0040*R()**3))
bio=mat('bio',(0,0,0),.5,emit=(.08,.55,1),es=14);bme=sme.copy();bme.materials.clear();bme.materials.append(bio);BI=[]
for c in range(9):
    p=Vector(((R()-.5)*3.4,2.5+R()*4,R()*5));
    for k in range(9):
        o=D.objects.new('b',bme);col.objects.link(o);BI.append((o,p+Vector((.05*k*cos(c),.02*k,.06*sin(k*.8+c))),.007+.006*R()))
# E: the wreck
WR=D.objects.new('WR',None);col.objects.link(WR);rust=mat('rust',(.2,.1,.05),.85,.1,fog=True,noise_c=(1.5,(.012,.013,.013),(.13,.042,.016),(1,1,.8)),bump=(2.6,1.0,(1,1,.8),.16));rail=mat('rail',(.07,.035,.022),.9,fog=True,bump=(20,.8))
NS,NZ=90,46;v=[];f=[]
def hull(s,u):# s 0 stem..1 aft, u 0 keel..1 deck
    w=(5.2*(1-(1-s)**2.4))*(.30+.70*u**.55)+.10;x=-(s*26)+(1-u)*.9;return x,w,-15+15*u+1.1*(1-s)**2*u
for side in(-1,1):
    b=len(v)
    for i in range(NS+1):
        for j in range(NZ+1):
            s=(i/NS)**1.5;u=j/NZ;x,w,z=hull(s,u);nv=min(1,s*14)*noise.noise(Vector((x*.45,side*3+w*.3,z*.45)))*.22+min(1,s*14)*noise.noise(Vector((x*1.7,side*9,z*1.3)))*.07;v.append((x,side*(w+nv),z))
    for i in range(NS):
        for j in range(NZ):
            a=b+i*(NZ+1)+j;q=(a,a+NZ+1,a+NZ+2,a+1);f.append(q if side<0 else q[::-1])
b=len(v)
for i in range(NS+1):
    s=(i/NS)**1.5;x,w,z=hull(s,1);v+=[(x,-w,z-.25),(x,w,z-.25)]
f+=[(b+2*i,b+2*i+1,b+2*i+3,b+2*i+2) for i in range(NS)];obj('hull',mesh(v,f),rust,smooth=True,parent=WR)
for side in(-1,1):
    P=[hull((i/40)**1.5*.8,1) for i in range(41)]
    for h in(.18,.62,1.06):tube([(x,side*(w+.02),z+h+.04*sin(i*1.7+h*9)) for i,(x,w,z) in enumerate(P)],.026 if h>1 else .016,rail,parent=WR)
    for i in range(0,41,2):
        x,w,z=P[i];tube([(x,side*(w+.02),z-.1),(x+.03*sin(i*3),side*(w+.02),z+1.08)],.022,rail,parent=WR)
    for i in range(330):# rusticles
        s=R()**1.4*.6;u=.35+.65*R();x,w,z=hull(s,u);l=.25+R()*1.5;cyl((x,side*(w+.06),z-l/2),.004,l,rust,n=6,bev=0,r2=.012+.028*R(),parent=WR,smooth=True)
    x,w,z=hull(.10,.80);tube([(x,side*(w+.05),z+.7),(x,side*(w+.28),z+.3),(x,side*(w+.3),z-1.1)],.11,rust,parent=WR);tube([(x-.75,side*(w+.25),z-.65),(x-.4,side*(w+.33),z-1.12),(x,side*(w+.35),z-1.25),(x+.4,side*(w+.33),z-1.12),(x+.75,side*(w+.2),z-.65)],.10,rust,parent=WR)
tube([(-7,0,.5),(-14,0,3.4),(-24,.4,5.2)],.24,rust,parent=WR);tube([(-1.5,0,.8),(-14,0,3.6)],.03,rail,parent=WR);cyl((-3.4,.9,.5),.35,1.0,rust,parent=WR);cyl((-3.4,-.9,.5),.35,1.0,rust,parent=WR)
# G: the floor of the world
bedm=mat('bed',(.42,.36,.27),.95,fog=True,noise_c=(1.2,(.22,.18,.13),(.52,.45,.34)),bump=(16,.7,(1,1,1),.03));N=170;v=[]
for j in range(N+1):
    for i in range(N+1):
        x=-9+18*i/N;y=.12+17*(j/N)**1.5;z=.24*noise.noise(Vector((x*.35,y*.35,0)))+.07*noise.noise(Vector((x*1.5,y*1.5,3)))+.02*noise.noise(Vector((x*6,y*6,8)))+.05*max(0,y-3)**1.3;v.append((x,y,z))
BED=obj('bed',mesh(v,[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(N) for i in range(N)]),bedm,smooth=True)
nod=mat('nod',(.03,.027,.025),.7,fog=True,bump=(30,.6));
for i in range(70):
    x=(R()-.5)*7;y=.5+R()**1.4*8;r=.015+.075*R()**3;x=x+1.5 if -.9<x<.45 and y<5 else x;q=obj('nod',mesh([(cos(a)*sin(b)*r*(1+.25*R()),sin(a)*sin(b)*r*(1+.25*R()),cos(b)*r*.7) for b in(.3,.9,1.57,2.2,2.9) for a in[2*pi*i/10 for i in range(10)]],[(i+10*j,(i+1)%10+10*j,(i+1)%10+10*j+10,i+10*j+10) for j in range(4) for i in range(10)]+[tuple(range(10))[::-1],tuple(range(40,50))]),nod,(x,y,.24*noise.noise(Vector((x*.35,y*.35,0)))+.05*max(0,y-3)**1.3+r*.2),smooth=True,parent=BED)
# footprints leading to the door, in the silt
fpm=mat('fp',(.035,.028,.02),1,fog=True)
for i in range(9):
    y=.50+i*.46;s=1 if i%2 else -1;x=-.26+s*.085+.04*sin(i)-.03*i;z=.24*noise.noise(Vector((x*.35,y*.35,0)))+.07*noise.noise(Vector((x*1.5,y*1.5,3)))+.05*max(0,y-3)**1.3+.016
    for (dy,a,b) in((-.070,.050,.092),(.092,.038,.050)):obj('fp',mesh([(0,0,0)]+[(a*cos(q),b*sin(q),0) for q in[2*pi*k/20 for k in range(20)]],[(0,1+k,1+(k+1)%20) for k in range(20)]),fpm,(x,y+dy,z),parent=BED)
# ---------- join everything in the car that never moves
keep={o.name for q in SEG for p in q.values() for o in p}|{cov.name,BT[4][1].name}|{c.name for c in cs}|{o.name for o in HP}|{o.name for o in SEA.children}|{SHE.name}|{o.name for o in WR.children}|{o.name for o in BED.children}|{BED.name}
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
merge([o for o in list(D.objects) if o.type in('MESH','FONT') and o.name not in keep and o.data not in(fme,sme,bme)])
merge([o for o in WR.children],WR);merge([o for o in BED.children],BED)
# ---------- camera + render
cd=D.cameras.new('c');cam=D.objects.new('c',cd);col.objects.link(cam);S.camera=cam;cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.clip_start=.01
S.render.engine='CYCLES';C=S.cycles;C.samples=int(os.environ.get('SPP',24));C.use_denoising=True;C.use_adaptive_sampling=True;C.adaptive_threshold=.03;C.max_bounces=3;C.diffuse_bounces=1;C.glossy_bounces=2;C.transparent_max_bounces=6;W.cycles.sampling_method='MANUAL';W.cycles.sample_map_resolution=128;C.light_sampling_threshold=.03;C.adaptive_min_samples=6;C.denoising_prefilter='FAST';C.denoising_quality='BALANCED'
for q in D.materials:q.cycles.emission_sampling='NONE';C.sample_clamp_indirect=3;C.sample_clamp_direct=12;C.caustics_reflective=C.caustics_refractive=False
S.render.resolution_x,S.render.resolution_y=[int(q) for q in os.environ.get('RES','720x1280').split('x')];S.render.use_persistent_data=True;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=96
try:S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
except Exception as e:print('look',e)
CK=[(0,0),(72,0),(132,24),(168,250),(186,332),(204,420),(240,1000),(262,1500),(264,3650),(306,3800),(348,3840),(420,10935),(640,10935)]
def depth(f):
    for (a,u),(b,v) in zip(CK,CK[1:]):
        if f<=b:
            t=(f-a)/(b-a);return u+(v-u)*(t if b!=420 else ss(0,1,t))
    return 10935
def setf(f):
    d=depth(f);show(str(-int(d)) if d>=1 else '0')
    A=f<72;I=f>=552;Bz=72<=f<132 or A;under=not Bz
    # cabin light
    li=1.0
    if 348<=f<420:li=1-.75*(sin(f*2.7)*sin(f*1.3)>.42)
    if 474<=f<480:li=.25 if f%2 else 1
    if 480<=f<496:li=0
    if 496<=f<500:li=.6 if f%2 else .1
    if f>=626:li=0
    if I and f<626:li=.55
    deep=ss(180,262,f);lp=li*lerp(.75,1.0,deep);al.energy=lp*lerp(62,46,deep);lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.02+2.6*lp
    # ocean light
    if Bz:world((.02,.05,.07),(.62,.30,.16),(.035,.075,.17),0,.0001,f);sun.energy=1.0;sun.color=(1,.65,.4)
    else:
        q=exp(-max(0,d-24)/190) if d<3000 else 0;c=lambda a,b,e:tuple(x*q**p for x,p in zip((a,b,e),(1.7,1.1,.8)));world(c(.002,.045,.10),c(.010,.21,.33),c(.10,.62,.72),2.4*q,.085 if d<3000 else .10,f);sun.energy=3.2*q;sun.color=(.45,.85,1)
        if q<.02:world((0,.0004,.001),(.0006,.0050,.0075),(0,.0010,.002),0,.055 if f<396 else .10,f)
    for l,o in SP:l.energy=lerp(0,1,ss(212,262,f))*(11000 if 262<=f<356 else 120 if f<396 else 1500)*(li if f>=348 else 1)*(1 if f<552 else .3)
    for x,(l,o) in zip((-.55,.55),SP):o.rotation_euler=(1.15 if f<380 else .92,0,-x*.35)
    # waterline
    h=lerp(-.25,2.6,ss(76,130,f)) if not A else -1.2;SEA.location=(0,0,h)
    for o in SEA.children:o.hide_render=not Bz
    SHE.hide_render=MEN.hide_render=not(72<=f<132)
    if 72<=f<132:
        for i in range(81):
            z=wave(-1+i/40,f);SHE.data.vertices[i].co.z=z;MEN.data.splines[0].points[i].co=(-1+i/40,0,z,1)
        SHE.data.update();SHE.location.z=h;MEN.location=(0,.05,h)
    # life
    fv=132<=f<222
    for o,p,ph,sz in FI:
        o.hide_render=not fv
        if fv:o.location=(p.x-(f-172)*.030+.12*sin(f*.05+p.z*2),p.y+.25*sin(f*.03+p.x),p.z+1.35+(f-172)*.030+.08*sin(f*.07+ph));o.rotation_euler=(0,.18*sin(f*.05+p.x),.16*sin(f*.55+ph));o.scale=(sz,)*3
    v=0 if Bz or I else (.05 if f<222 else .11 if f<264 else .035 if f<348 else .30*sin(pi*ss(348,424,f))+.012 if f<424 else -.0012)
    st=1+max(0,v-.05)*90
    for o,p,r in SN:
        o.hide_render=Bz or I
        if not o.hide_render:o.location=(p.x+.03*sin(f*.03+p.z),p.y,(p.z+f*v*1.0)%4.2-.6);o.scale=(r,r,r*min(st,24))
    bv=214<=f<264 or 352<=f<412
    for o,p,r in BI:
        o.hide_render=not bv
        if bv:o.location=(p.x,p.y,(p.z+f*v*.6)%5-1);o.scale=(r*(.6+.4*sin(f*.3+p.x*9)),)*3
    w=264<=f<350;WR.location=(-.55,8.4,lerp(-4.0,7.0,((f-264)/86)));WR.rotation_euler=(0,.03,-1.80)
    for o in WR.children:o.hide_render=not w
    bd=f>=396 and not I;BED.location=(0,0,lerp(-4.5,-.10,ss(396,428,f)));BED.hide_render=not bd
    for o in BED.children:o.hide_render=not bd
    for o in HP:o.hide_render=not(f>=494)
    # buttons
    for i,(e,b,t) in enumerate(BT):
        z=0
        if i==4:z=(ss(14,18,f) if f<440 else 1-ss(440,446,f))*6
        e.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=z
    BT[4][1].location.y=PY-.013+.004*ss(13,16,f)*(1-ss(19,24,f))
    mv=ss(562,582,f);cov.location=(PX+.0,PY-.012-.02*ss(558,562,f),1.06-.9*mv**2);cov.rotation_euler=(.6*mv,0,.9*mv)
    for c in cs:c.hide_render=f>=558
    hb[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=6*ss(588,593,f)*(1 if f<626 else .8+.2*sin(f))
    # camera
    sh=.0025+.012*(sin(pi*ss(348,420,f)))+(.02*exp(-(f-424)/5) if f>=424 else 0)+(sum(.012*exp(-(f-k)/3) for k in(506,516,526) if f>=k));sh+=.016 if f>=628 else 0
    j=Vector((sin(f*.13)+.6*sin(f*1.9)*(sh>.004),0,cos(f*.17)+.6*cos(f*2.3)*(sh>.004)))*sh;cd.dof.use_dof=False;lens=18
    if A:p=KF(f,[(0,(.44,-.50,1.33)),(72,(.52,-.34,1.235))]);t=KF(f,[(0,(.625,0,1.30)),(72,(.612,0,1.205))]);lens=26;j*=.35
    elif I:p=KF(f,[(552,(.47,-.46,1.20)),(585,(.50,-.40,1.12)),(640,(.604,-.325,1.066))]);t=KF(f,[(552,(.625,0,1.15)),(585,(.625,0,1.09)),(640,(.628,0,1.06))]);lens=26;j*=.35
    else:
        p=KF(f,[(72,(0,-2.05,1.42)),(132,(.0,-1.9,1.42)),(204,(-.06,-1.65,1.45)),(264,(.05,-1.75,1.42)),(348,(-.05,-1.45,1.42)),(384,(0,-1.62,1.46)),(420,(0,-1.75,1.42)),(480,(.0,-1.45,1.36)),(552,(-.12,-.78,1.36))]);t=KF(f,[(72,(0,0,1.36)),(204,(.02,0,1.42)),(348,(0,0,1.42)),(384,(0,0,1.62)),(420,(0,0,1.28)),(480,(-.03,0,1.24)),(552,(-.17,0,1.36))]);lens=17
    p=Vector(p)+j;t=Vector(t)+j*.6;cam.location=p;q=(t-p).to_track_quat('-Z','Y').to_euler();q.rotate_axis('Z',j.x*.5);cam.rotation_euler=q;cd.lens=lens
    if A or I:cd.dof.use_dof=True;cd.dof.focus_distance=(t-p).length*.90;cd.dof.aperture_fstop=1.6
    C.seed=f
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True)
    fr=[int(x) for x in sys.argv[2].split(',')] if ',' in sys.argv[2] else list(range(*[int(x) for x in sys.argv[2].split(':')]))
    fr=[f for i,f in enumerate(sorted(fr,key=lambda f:(min(k for k in range(5) if f%(16>>k)==0),f)))]
    for f in fr:
        fn=f'{out}/f{f:04d}.jpg'
        if os.path.exists(fn):continue
        t=time.time();setf(f);S.render.filepath=fn;bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t,1),flush=True)
