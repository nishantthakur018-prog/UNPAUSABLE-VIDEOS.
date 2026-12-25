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
# ================= PART 3 : THE CORE =================
import numpy as np, cv2
hb[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=6   # the red button stays lit
for o in [cov]+cs:D.objects.remove(o)
for o in list(D.objects):
    if o.type=='MESH' and (o.location-Vector((-.750,-1.14,1.62))).length<.002:D.objects.remove(o)
OUT=set()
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
panel(640)   # the hand dent from the end of Part 2 stays in the wall
# heat coming through the glass
gw=D.lights.new('gw','AREA');gw.shape='RECTANGLE';gw.size=.95;gw.size_y=1.9;gw.color=(1,.34,.07);gwo=D.objects.new('gw',gw);col.objects.link(gwo);gwo.location=(0,.05,1.08);gwo.rotation_euler=(-pi/2,0,0);gwo.visible_camera=False;gwo.visible_glossy=False
fl=D.lights.new('fl','AREA');fl.shape='RECTANGLE';fl.size=.9;fl.size_y=.10;fl.color=(.90,.96,1);flo_=D.objects.new('fl',fl);col.objects.link(flo_);flo_.location=(0,.10,2.55);flo_.rotation_euler=(.42,0,0)
# ---------- outside: liquid iron (outer core) and crystal iron (inner core)
TRV=[]
def coremat(name,kind):
    M=D.materials.new(name);M.use_nodes=True;t=M.node_tree;n=t.nodes;L=t.links.new;out=n['Material Output'];b=n['Principled BSDF']
    tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');L(tc.outputs['Object'],mp.inputs[0]);tv=n.new('ShaderNodeValue');TRV.append(tv)
    cm=n.new('ShaderNodeCombineXYZ');L(tv.outputs[0],cm.inputs[2]);L(cm.outputs[0],mp.inputs['Location'])
    if kind=='liq':
        mp.inputs['Scale'].default_value=(.9,.9,.42)
        q=n.new('ShaderNodeTexNoise');q.noise_dimensions='4D';q.inputs['Scale'].default_value=1.6;q.inputs['Detail'].default_value=7;q.inputs['Roughness'].default_value=.62;q.inputs['Distortion'].default_value=1.4;L(mp.outputs[0],q.inputs['Vector'])
        r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e.new(.5);e.new(.7)
        for k,(p,c) in zip(e,[(.36,(.012,.001,0)),(.50,(.35,.035,.002)),(.62,(1,.26,.02)),(.74,(1,.66,.25))]):k.position=p;k.color=(*c,1)
        L(q.outputs[0],r.inputs[0]);em=n.new('ShaderNodeEmission');L(r.outputs[0],em.inputs[0]);em.inputs[1].default_value=1.5;L(em.outputs[0],out.inputs[0]);TRV.append(q.inputs['W'])
    else:
        mp.inputs['Scale'].default_value=(1.5,1.5,.38)
        vo=n.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=2.4;L(mp.outputs[0],vo.inputs['Vector'])
        ed=n.new('ShaderNodeTexVoronoi');ed.feature='DISTANCE_TO_EDGE';ed.inputs['Scale'].default_value=2.4;L(mp.outputs[0],ed.inputs['Vector'])
        sp=n.new('ShaderNodeSeparateColor');L(vo.outputs['Color'],sp.inputs[0])
        r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e.new(.5)
        for k,(p,c) in zip(e,[(0,(.45,.10,.01)),(.5,(.9,.32,.05)),(1,(1,.60,.22))]):k.position=p;k.color=(*c,1)
        L(sp.outputs[0],r.inputs[0])
        r2=n.new('ShaderNodeMapRange');r2.inputs[1].default_value=0;r2.inputs[2].default_value=.05;r2.inputs[3].default_value=.15;r2.inputs[4].default_value=1;L(ed.outputs[0],r2.inputs[0])
        mu=n.new('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';mu.inputs[0].default_value=1;L(r.outputs[0],mu.inputs[6]);L(r2.outputs[0],mu.inputs[7])
        nq=n.new('ShaderNodeTexNoise');nq.inputs['Scale'].default_value=.7;nq.inputs['Detail'].default_value=3;L(mp.outputs[0],nq.inputs['Vector']);nr=n.new('ShaderNodeMapRange');nr.inputs[1].default_value=.3;nr.inputs[2].default_value=.7;nr.inputs[3].default_value=.12;nr.inputs[4].default_value=.75;L(nq.outputs[0],nr.inputs[0])
        em=n.new('ShaderNodeEmission');L(mu.outputs[2],em.inputs[0]);L(nr.outputs[0],em.inputs[1]);L(em.outputs[0],out.inputs[0])
    return M
LIQ=coremat('liq','liq');CRY=coremat('cry','cry')
def plane(name,M,y,w=16,h=30):
    o=obj(name,mesh([(-w/2,y,-h/2+1),(w/2,y,-h/2+1),(w/2,y,h/2+1),(-w/2,y,h/2+1)],[(0,1,2,3)]),M);OUT.add(o.name);return o
BGL=plane('bgl',LIQ,3.2);BGC=plane('bgc',CRY,3.2)
def sphere(r,M,n=14):
    v=[(r*sin(pi*j/n)*cos(2*pi*i/n),r*sin(pi*j/n)*sin(2*pi*i/n),r*cos(pi*j/n)) for j in range(1,n) for i in range(n)]+[(0,0,r),(0,0,-r)];N=len(v)
    f=[((j)*n+i,(j)*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(n-2) for i in range(n)]+[(N-2,(i+1)%n,i) for i in range(n)]+[(N-1,(n-2)*n+i,(n-2)*n+(i+1)%n) for i in range(n)]
    return mesh(v,f,'sph')
def octa(r,M):
    v=[(r,0,0),(-r,0,0),(0,r,0),(0,-r,0),(0,0,r*1.5),(0,0,-r*1.5)];f=[(4,0,2),(4,2,1),(4,1,3),(4,3,0),(5,2,0),(5,1,2),(5,3,1),(5,0,3)];return mesh(v,f,'oct')
dropm=D.materials.new('drop');dropm.use_nodes=True;t=dropm.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=.2;b.inputs['Emission Color'].default_value=(1,.30,.03,1);b.inputs['Emission Strength'].default_value=1.6
crym=D.materials.new('crym');crym.use_nodes=True;t=crym.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.25,.12,.05,1);b.inputs['Metallic'].default_value=1;b.inputs['Roughness'].default_value=.12;b.inputs['Emission Color'].default_value=(1,.60,.30,1);b.inputs['Emission Strength'].default_value=1.2
rg=np.random.default_rng(21);PER=10.;DROPS=[];CRYS=[]
for i in range(70):
    x=rg.uniform(-2.2,2.2);y=rg.uniform(.35,2.9);z=rg.uniform(-3,7);r=.012+.06*rg.random()**2.2
    o=obj('drop',sphere(r,dropm),dropm,(x,y,z),smooth=True);o.scale=(1,1,2.6+1.5*rg.random());OUT.add(o.name);DROPS.append((o,z,1.0+.25*rg.random()))
for i in range(55):
    x=rg.uniform(-2.2,2.2);y=rg.uniform(.35,2.9);z=rg.uniform(-3,7);r=.03+.11*rg.random()**2
    o=obj('cry',octa(r,crym),crym,(x,y,z),tuple(rg.uniform(0,6,3)));OUT.add(o.name);CRYS.append((o,z,1.0))
# ---------- loose things on the floor that float at the centre
FLT=[];goldm=mat('coin',(.78,.60,.30),.25,1)
def fobj(o,h0):
    o.location.z=h0;FLT.append((o,Vector(o.location),Vector(o.rotation_euler),rg.uniform(.25,1.5),rg.uniform(-1,1,3),rg.uniform(.15,1.0)));OUT.add(o.name)
for i in range(5):fobj(cyl((rg.uniform(-.45,.45),rg.uniform(-1.5,-.5),0),.013,.0022,goldm,(0,0,0),n=24,bev=.0004),.0071)
for i in range(6):fobj(cyl((rg.uniform(-.5,.5),rg.uniform(-1.6,-.4),0),.008,.032,steel,(pi/2,0,rg.uniform(0,6)),n=6,bev=.0008),.014)
tor=cyl((.22,-.95,0),.019,.17,dark,(pi/2,0,.6),n=24);fobj(tor,.025)
pp=box((-.20,-1.10,0),(.21,.297,.0006),white,0,rot=(0,0,.4));fobj(pp,.0083)
dustm=mat('dust',(.9,.85,.75),.6,emit=(1,.8,.6),es=.4)
for i in range(70):
    o=obj('dust',sphere(.0018+.002*rg.random(),dustm,6),dustm,(rg.uniform(-.6,.6),rg.uniform(-2.0,-.2),0));fobj(o,.012)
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
NF=690
SPD=[(0,.55),(262,.62),(282,.66),(286,.03),(298,.38),(420,.30),(452,.07),(468,0),(578,0),(612,.10),(650,.38),(690,.62)]
ZS=[0.]
for f in range(1,NF+40):ZS.append(ZS[-1]+KF(f,SPD))
CK=[(0,2890000),(60,3120000),(150,3700000),(230,4500000),(284,5150000),(300,5240000),(380,5900000),(440,6300000),(468,6371000),(578,6371000),(612,6369000),(650,6352000),(690,6290000)]
def depth(f):
    for (a,u),(b,v) in zip(CK,CK[1:]):
        if f<=b:return u+(v-u)*(f-a)/(b-a)
    return CK[-1][1]
B_IN=284   # inner core boundary frame
for o in HP:o.hide_render=True
def floaters(f):
    for o,p0,r0,h,sp,del_ in FLT:
        p=Vector(p0);r=Vector(r0)
        if f<468:
            sh=KF(f,SPD)>.3;p.z+=(.004*abs(sin(f*1.7+h*9)) if sh else 0)+(.02*exp(-(f-286)/2)*h if 286<=f<300 else 0)
        else:
            # weightless: drift up slowly, turning
            t=max(0,f-470-del_*20);up=.0009*h*t+.0000035*t*t*h;p.z+=min(up,.9*h)
            p.x+=.0006*sp[0]*t;p.y+=.0006*sp[1]*t;r=r+Vector(sp)*.012*t
            if f>=590:  # moving away from the centre: gravity is back, and it points at the ceiling
                g=f-590;p.z=min(2.32,p.z+.00055*g*g);r=r+Vector(sp)*.02*g*(p.z<2.32)
        o.location=p;o.rotation_euler=r
def setf(f):
    sp=KF(f,SPD);S.render.use_motion_blur=sp>.05;S.frame_set(f);d=depth(f);show('-'+str(int(d/1000)));UM.hide_render=True;UK.hide_render=False
    inner=f>=B_IN;tr=ZS[f]
    BGL.hide_render=inner;BGC.hide_render=not inner
    for tv in TRV:
        if hasattr(tv,'outputs'):tv.outputs[0].default_value=-tr*.42
        else:tv.default_value=f*.006
    for L_,show_ in((DROPS,not inner),(CRYS,inner)):
        for o,z0,k in L_:
            o.hide_render=not show_
            if show_:o.location.z=(z0+tr*k)%PER-3
    li=1.0
    if 200<=f<284:li=1-.55*(sin(f*2.7)*sin(f*1.3)>.45)
    if 284<=f<296:li=.2 if f%3 else .9
    if 468<=f<476:li=.3 if f%2 else .9
    if 600<=f<690:li=1-.6*(sin(f*2.9)>.6)
    al.energy=li*20;lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.02+2.0*li
    hc=1+.12*sin(f*.21)+.07*sin(f*.53);fl_=(6 if 282<=f<292 else 1)
    gw.energy=(30 if not inner else 38)*hc*fl_;gw.color=(1,.34,.07) if not inner else (1,.62,.30)
    fl.energy=18*li
    for x,(l,o) in zip((-.55,.55),SP):l.energy=60*li;l.shadow_soft_size=.03;o.location=(x,.02,2.62);o.rotation_euler=(.42,0,-x*.55)
    sun.energy=0;world((.02,.004,0),(.05,.012,0),(.02,.004,0),0,.05,f)
    floaters(f)
    # camera
    sh=.0025+.010*min(1,sp/.6)+(.04*exp(-(f-284)/4) if f>=284 else 0)+(.03*exp(-(f-468)/4) if f>=468 else 0)+(.006*ss(600,690,f) if f>=600 else 0)
    j=Vector((.3*sin(f*.13)+.8*sin(f*1.9)*(sh>.005),.3*sin(f*1.1)*(sh>.005),cos(f*.17)+.6*cos(f*2.3)*(sh>.005)))*sh
    p=KF(f,[(0,(0,-1.50,1.42)),(120,(.04,-1.35,1.40)),(200,(0,-1.05,1.40)),(280,(0,-.85,1.38)),(296,(0,-1.70,1.42)),(380,(-.08,-1.45,1.40)),(440,(0,-1.25,1.62)),(468,(0,-.95,1.90)),(492,(0,-.95,1.92)),(520,(.32,-1.95,1.20)),(560,(.30,-1.95,1.05)),(585,(.30,-1.95,1.00)),(612,(.28,-1.95,.70)),(640,(.22,-1.90,.75)),(664,(0,-1.05,1.80)),(690,(0,-.98,1.88))])
    t=KF(f,[(0,(0,0,1.40)),(200,(0,0,1.40)),(280,(0,0,1.40)),(296,(0,0,1.42)),(380,(.04,0,1.40)),(440,(0,0,1.95)),(468,(0,0,2.22)),(492,(0,0,2.22)),(520,(0,-.95,.30)),(560,(0,-.95,.55)),(585,(0,-.95,.70)),(612,(0,-.95,1.6)),(640,(0,-.95,2.1)),(664,(0,0,2.20)),(690,(0,0,2.22))])
    p=Vector(p)+j;t=Vector(t)+j*.6;cam.location=p;q=(t-p).to_track_quat('-Z','Y').to_euler();q.rotate_axis('Z',j.x*.6);cam.rotation_euler=q;cd.lens=17;cd.dof.use_dof=False;C.seed=f
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True)
    fr=[int(x) for x in sys.argv[2].split(',')] if ',' in sys.argv[2] else list(range(*[int(x) for x in sys.argv[2].split(':')]))
    for f in fr:
        fn=f'{out}/f{f:04d}.jpg'
        if os.path.exists(fn):continue
        t=time.time();setf(f);S.render.filepath=fn;bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t,1),flush=True)
