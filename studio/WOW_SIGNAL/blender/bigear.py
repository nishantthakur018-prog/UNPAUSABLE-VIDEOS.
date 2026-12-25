"""Big Ear (Ohio State University Radio Observatory) - simplified reconstruction in metres.
Flat reflector 340x100 ft (tiltable), paraboloid 360x70 ft (fixed), metal ground plane, two feed horns."""
from lib import *
F=128.; YF=70.; YP=YF-8-F   # horns sit just south of the flat reflector, one focal length from the paraboloid
def wiremat(name,scale=1.6):
    m=mat(name,(.62,.65,.68),.38,.85); nt=m.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'],sx.inputs[0])
    mx=None
    for ax in (0,1):
        mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=scale; nt.links.new(sx.outputs[ax],mu.inputs[0])
        fr=nt.nodes.new('ShaderNodeMath'); fr.operation='FRACT'; nt.links.new(mu.outputs[0],fr.inputs[0])
        gt=nt.nodes.new('ShaderNodeMath'); gt.operation='LESS_THAN'; gt.inputs[1].default_value=.22 if ax==0 else .10; nt.links.new(fr.outputs[0],gt.inputs[0])
        if mx is None: mx=gt
        else:
            a=nt.nodes.new('ShaderNodeMath'); a.operation='MAXIMUM'; nt.links.new(mx.outputs[0],a.inputs[0]); nt.links.new(gt.outputs[0],a.inputs[1]); mx=a
    nt.links.new(mx.outputs[0],bsdf(m).inputs['Alpha']); return m
def build(tilt=11.4,grass=True,seed=1):
    rnd=random.Random(seed)
    steel=mat('steel',(.42,.44,.46),.5,.7,noise=(3,(.24,.17,.12),.45,.8)); wire=wiremat('wire'); conc=mat('conc',(.35,.34,.32),.9,noise=(2,(.2,.2,.19),.3,.8))
    alu=mat('alu',(.55,.57,.6),.34,.75,noise=(.25,(.33,.34,.35),.3,.75),bump=(.6,.35))
    # flat reflector, leaning back
    W,H=104,30.5; t=math.radians(tilt); up=Vector((0,math.sin(t),math.cos(t))); o0=Vector((0,YF,1.2))
    P=lambda x,h,d=0: o0+Vector((x,0,0))+up*h+Vector((0,math.cos(t),-math.sin(t)))*d
    mesh('flat',[P(-W/2,0),P(W/2,0),P(W/2,H),P(-W/2,H)],[(0,1,2,3)],wire,uv=[(0,0),(W,0),(W,H),(0,H)])
    s=[]
    for i in range(27):
        x=-W/2+i*4; s.append((P(x,0,.2),P(x,H,.2),.10)); s.append((P(x,0,1.8),P(x,H,1.8),.07))
        for k in range(8): s.append((P(x,k*H/8,.2 if k%2 else 1.8),P(x,(k+1)*H/8,1.8 if k%2 else .2),.045))
    for k in range(9): s.append((P(-W/2,k*H/8,.2),P(W/2,k*H/8,.2),.09)); s.append((P(-W/2,k*H/8,1.8),P(W/2,k*H/8,1.8),.06))
    for i in range(0,27,4): # back towers + tilt struts
        x=-W/2+i*4; b=Vector((x,YF+17,0)); top=P(x,H*.72,1.8)
        for dx in (-1,1):
            s+= [(Vector((x+dx,YF+15,0)),top,.13),(Vector((x+dx,YF+19,0)),top,.13),(Vector((x+dx,YF+17,0)),P(x,H*.4,1.8),.09)]
        for k in range(1,6):
            a=Vector((x-1,YF+15,0)).lerp(top,k/6); c=Vector((x+1,YF+19,0)).lerp(top,k/6); s.append((a,c,.05))
        box('foot',(x,YF+17,.3),(3.4,6,.6),conc)
    beams('flatframe',s,steel)
    # paraboloid: y = YP + (x^2+z^2)/4F
    W2,H2,nx,nz=110,21.3,56,12; V=[];U=[];Q=[]
    py=lambda x,z: YP+(x*x+z*z)/(4*F)
    for j in range(nz+1):
        for i in range(nx+1):
            x=-W2/2+W2*i/nx; z=1+H2*j/nz; V.append((x,py(x,z),z)); U.append((x+60,z))
    for j in range(nz):
        for i in range(nx): a=j*(nx+1)+i; Q.append((a,a+1,a+nx+2,a+nx+1))
    mesh('parab',V,Q,wire,uv=U,smooth=True); s=[]
    G=lambda i,j,d=0:(-W2/2+W2*i/28,py(-W2/2+W2*i/28,1+H2*j/6)-d,1+H2*j/6)
    for i in range(29):
        for j in range(6):
            s+=[(G(i,j,.2),G(i,j+1,.2),.09),(G(i,j,1.6),G(i,j+1,1.6),.06),(G(i,j,.2 if j%2 else 1.6),G(i,j+1,1.6 if j%2 else .2),.045)]
        for j in range(7):
            if i<28: s+=[(G(i,j,.2),G(i+1,j,.2),.07),(G(i,j,1.6),G(i+1,j,1.6),.05)]
        if i%4==0:
            x,y,z=G(i,5,1.6); s+=[((x-1,y-10,0),(x,y,z),.13),((x+1,y-10,0),(x,y,z),.13),((x,y-5,0),G(i,3,1.6),.09)]; box('foot',(x,y-9,.3),(3,4,.6),conc)
    beams('parabframe',s,steel)
    # ground plane panels
    box('plane',(0,(YF+YP)/2-1,.05),(112,YF-YP-6,.1),alu); s=[]
    for i in range(15): s.append(((-56+8*i,YP+3,.12),(-56+8*i,YF-3,.12),.035))
    for j in range(17): s.append(((-56,YP+3+j*7.8,.12),(56,YP+3+j*7.8,.12),.035))
    beams('seams',s,mat('seam',(.12,.12,.12),.7))
    horns(steel)
    if grass: ground(rnd)
def horns(steel):
    hm=mat('horn',(.72,.70,.64),.42,.3,noise=(1.5,(.5,.46,.4),.45,.8)); dark=mat('dark',(.01,.01,.012),.6); y=YF-8
    for x in (-2.1,2.1):  # mouths open toward the paraboloid (south)
        a,b=(1.5,1.9),(.35,.3); V=[];
        for (w,h),yy in ((a,y-2.6),(b,y+1.4)):
            V+=[(x-w,yy,2.4-h),(x+w,yy,2.4-h),(x+w,yy,2.4+h),(x-w,yy,2.4+h)]
        o=mesh('horn',V,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],hm); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.07
        beams('lip',[(V[i],V[(i+1)%4],.07) for i in range(4)],steel); mesh('throat',[(x-.4,y+1.2,2.1),(x+.4,y+1.2,2.1),(x+.4,y+1.2,2.7),(x-.4,y+1.2,2.7)],[(0,1,2,3)],dark)
        box('rx',(x,y+2.2,2.4),(.9,1.5,.9),mat('rx',(.18,.2,.2),.5,.4),bevel=.05)
    beams('cart',[((-4,y-2,.5),(4,y-2,.5),.12),((-4,y+2,.5),(4,y+2,.5),.12)]+[((x,yy,.1),(x,yy,2),.08) for x in (-3.8,-.4,.4,3.8) for yy in (y-1.6,y+1.8)],steel)
    for yy in (y-2,y+2): beams('rail',[((-22,yy,.2),(22,yy,.2),.06)],steel)
def terrain(x,y): 
    d=np.maximum(0,np.maximum(np.abs(x)-62,np.abs(y+0)-90))
    return (np.sin(x*.021+1)*1.3+np.sin(y*.017+2)*1.6+np.sin((x+y)*.05)*.4)*np.clip(d/70,0,1)-.05
def ground(rnd,blades=True):
    n=160; xs=np.sign(np.linspace(-1,1,n))*np.abs(np.linspace(-1,1,n))**2.2*2600; X,Y=np.meshgrid(xs,xs); Z=terrain(X,Y); V=np.c_[X.ravel(),Y.ravel(),Z.ravel()]
    F_=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]
    mesh('land',V,F_,mat('land',(.045,.07,.018),.95,noise=(.05,(.13,.12,.04),.35,.7),bump=(2,.6)),smooth=True)
    lf=mat('leaf',(.025,.05,.018),.9,noise=(1.2,(.05,.075,.02),.3,.7)); tree=[]
    for k in range(4):   # trees = clouds of small leaf cards around branch clumps
        vs=[];fs=[]; cl=[(Vector((rnd.gauss(0,2.4),rnd.gauss(0,2.4),7.5+rnd.gauss(0,2.4))),rnd.uniform(1.2,2.3)) for _ in range(16)]
        for c,r in cl:
            for _ in range(150):
                d=Vector((rnd.gauss(0,1),rnd.gauss(0,1),rnd.gauss(0,.8))).normalized()*r*rnd.uniform(.6,1.1); p=c+d
                u=Vector((rnd.gauss(0,1),rnd.gauss(0,1),rnd.gauss(0,1))).normalized()*rnd.uniform(.16,.34); w=u.cross(d).normalized()*u.length; n0=len(vs)
                vs+=[p-u,p+w*.7,p+u,p-w*.7]; fs.append((n0,n0+1,n0+2,n0+3))
        for q in range(6):
            t=q*math.pi/3; n0=len(vs); vs+=[Vector((.3*math.cos(t),.3*math.sin(t),0)),Vector((.3*math.cos(t+1.05),.3*math.sin(t+1.05),0)),Vector((.12*math.cos(t+1.05),.12*math.sin(t+1.05),8)),Vector((.12*math.cos(t),.12*math.sin(t),8))]; fs.append((n0,n0+1,n0+2,n0+3))
        o=mesh('tree%d'%k,vs,fs,lf); tree.append(o.data); bpy.data.objects.remove(o)
    for i in range(420):
        a=rnd.uniform(0,2*math.pi); r=rnd.uniform(190,620); x,y=r*math.cos(a),r*math.sin(a)*1.1
        o=bpy.data.objects.new('t',rnd.choice(tree)); s=rnd.uniform(.8,1.9); o.scale=(s*rnd.uniform(1,1.5),s*rnd.uniform(1,1.5),s); o.location=(x,y,float(terrain(np.array(x),np.array(y)))-1); o.rotation_euler.z=rnd.uniform(0,6); bpy.context.scene.collection.objects.link(o)
def grass(cx,cy,w,h,n=26000,hgt=.55,wind=0,seed=3):
    "one patch of real blades near the camera, bent by wind"
    r=np.random.default_rng(seed); x=cx+(r.random(n)-.5)*w; y=cy+(r.random(n)-.5)*h; z=terrain(x,y); H=hgt*(.5+r.random(n)*.9); a=r.random(n)*6.28; bw=.006+.006*r.random(n)
    g=np.sin(x*.8+wind*2.6)*.5+np.sin(y*.5+x*.3+wind*1.7)*.5; lean=(.18+.32*g)*H+ (r.random(n)-.5)*.35*H; ly=(r.random(n)-.5)*.5*H
    ca,sa=np.cos(a)*bw,np.sin(a)*bw; V=np.empty((n*5,3))
    V[0::5]=np.c_[x-ca,y-sa,z]; V[1::5]=np.c_[x+ca,y+sa,z]; V[2::5]=np.c_[x+ca*.7+lean*.35,y+sa*.7+ly*.35,z+H*.6]; V[3::5]=np.c_[x-ca*.7+lean*.35,y-sa*.7+ly*.35,z+H*.6]; V[4::5]=np.c_[x+lean,y+ly,z+H]
    old=bpy.data.objects.get('grass%d'%seed)
    if old: old.data.vertices.foreach_set('co',V.astype(np.float32).ravel()); old.data.update(); return old
    i=np.arange(n)*5; f=[tuple(q) for q in np.c_[i,i+1,i+2,i+3]]+[tuple(q) for q in np.c_[i+3,i+2,i+4]]
    m=mat('blade%d'%seed,(.09,.13,.03),.6,noise=(.6,(.24,.2,.08),.35,.7)); return mesh('grass%d'%seed,V,f,m)
