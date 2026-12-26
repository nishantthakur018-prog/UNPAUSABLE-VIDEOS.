# ================= PART 4 : THE OTHER SIDE (world) =================
# rock walls from Part 2 (same helpers), now passed on the way back up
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
E1,E3=[D.objects.new(q,None) for q in('E1','E3')];[col.objects.link(e) for e in(E1,E3)]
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
oli=rockm('oli',(.018,.026,.012),(.055,.074,.028),(.105,.118,.048),2.0,grain=(44,[(0,(.022,.030,.014)),(.35,(.055,.076,.028)),(.75,(.120,.140,.052)),(.90,(.24,.25,.13)),(.95,(.010,.010,.010))],.70),bump=.8,coat=.35)
def copies(L_,par,n):
    for q in range(1,n):
        for s_ in L_:c=D.objects.new('cp',s_.data);col.objects.link(c);c.parent=par;c.location=(0,0,-HT*q);OUT.add(c.name)
def ofn(x,z):
    i,dx,dz,e=cells(x,z,15,16,HT,55);return broken(x,z,41,1.5,1.9,1.15)+.009*(i[...,0]-.5)+.014*(i[...,1]-.5)*dx+.014*(i[...,2]-.5)*dz
OB=slab('oli',oli,ofn,0,HT,E3,0,nx=300,res=.0115);copies([OB],E3,17)
BB=slab('bas',bas,lambda x,z:broken(x,z,11),0,HT,E1,0);copies([BB],E1,10)
# the sea floor of the other side: the car comes out floor first, so it stands on its roof and the floor hangs overhead
BEDZ=2.45
bedm=mat('bed',(.42,.36,.27),.95,fog=True,noise_c=(1.2,(.22,.18,.13),(.52,.45,.34)),bump=(16,.7,(1,1,1),.03));N=150;v=[]
def bh(x,y):return .24*noise.noise(Vector((x*.35,y*.35,0)))+.07*noise.noise(Vector((x*1.5,y*1.5,3)))+.02*noise.noise(Vector((x*6,y*6,8)))+.05*max(0,y-3)**1.3
for j in range(N+1):
    for i in range(N+1):
        x=-9+18*i/N;y=.08+17*(j/N)**1.5;v.append((x,y,-bh(x,y)))
BED=D.objects.new('BED',None);col.objects.link(BED)
obj('bed',mesh(v,[(j*(N+1)+i+1,j*(N+1)+i,(j+1)*(N+1)+i,(j+1)*(N+1)+i+1) for j in range(N) for i in range(N)]),bedm,smooth=True,parent=BED)
nod=mat('nod',(.03,.027,.025),.7,fog=True,bump=(30,.6))
for i in range(60):
    x=(R()-.5)*7;y=.5+R()**1.4*8;r=.015+.075*R()**3;x=x+1.5 if -.9<x<.45 and y<5 else x
    obj('nod',mesh([(cos(a)*sin(b)*r*(1+.25*R()),sin(a)*sin(b)*r*(1+.25*R()),-cos(b)*r*.7) for b in(.3,.9,1.57,2.2,2.9) for a in[2*pi*i/10 for i in range(10)]],[(i+10*j,(i+1)%10+10*j,(i+1)%10+10*j+10,i+10*j+10)[::-1] for j in range(4) for i in range(10)]+[tuple(range(10)),tuple(range(40,50))[::-1]]),nod,(x,y,-bh(x,y)-r*.2),smooth=True,parent=BED)
for o in BED.children:OUT.add(o.name)
# marine snow: it sinks toward the sea floor, which is above us now, so it drifts UP
sn=mat('snow',(.8,.85,.85),.8,fog=True,emit=(.5,.7,.75),es=.05);sme=mesh([(cos(a)*sin(b),sin(a)*sin(b),cos(b)) for b in(.6,1.57,2.5) for a in[2*pi*i/6 for i in range(6)]],[(i+6*j,(i+1)%6+6*j,(i+1)%6+6*j+6,i+6*j+6) for j in range(2) for i in range(6)]+[tuple(range(6))[::-1],tuple(range(12,18))]);sme.materials.append(sn);SN=[]
for i in range(220):
    o=D.objects.new('s',sme);col.objects.link(o);OUT.add(o.name);SN.append((o,Vector(((R()-.5)*3.2,.12+R()**1.5*4.5,R()*4.2)),.0016+.0040*R()**3))
# air bubbles: they rise toward the surface, which is past the FLOOR now, so they sink down the doorway
bub=mat('bub',(.8,.95,1),.05,fog=True,emit=(.55,.85,1),es=.35);bme=sme.copy();bme.materials.clear();bme.materials.append(bub);BU=[]
for i in range(46):
    o=D.objects.new('bu',bme);col.objects.link(o);OUT.add(o.name);BU.append((o,Vector(((R()-.5)*1.6,.15+R()*1.6,R()*3.2)),.006+.016*R()**2,R()))
# stalked sponges and sea pens growing DOWN from the sea floor overhead
stk=mat('stalk',(.55,.50,.40),.7,fog=True,emit=(.35,.30,.22),es=.05);tip=mat('tip',(.85,.80,.70),.6,fog=True,emit=(.5,.45,.35),es=.08)
for i in range(16):
    x=(R()-.5)*3.4;y=.5+R()**1.2*4.5;l=.18+.5*R();z0=-bh(x,y)+.02;bx=(R()-.5)*.12
    tube([(x,y,z0),(x+bx*.5,y,z0-l*.5),(x+bx,y+.03,z0-l)],.005+.004*R(),stk,parent=BED)
    o=obj('tip',sphere(.02+.03*R(),tip,8),tip,(x+bx,y+.03,z0-l),smooth=True,parent=BED);o.scale=(1,1,1.8)
for o in BED.children:OUT.add(o.name)
