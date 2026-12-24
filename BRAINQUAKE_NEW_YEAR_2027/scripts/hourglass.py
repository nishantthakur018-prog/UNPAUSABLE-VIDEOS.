"""Scene 3: giant hourglass at sunset, one small person at its foot."""
from bqlib import *
AZ=math.radians(-7); EL=math.radians(7.5); SUN=Vector((math.sin(AZ)*math.cos(EL),math.cos(AZ)*math.cos(EL),math.sin(EL)))
def sky(sundir,glow=1.0,name='sky'):
    w=bpy.context.scene.world; t=w.node_tree; n=t.nodes; L=t.links; bg=n['Background']; g=n.new('ShaderNodeNewGeometry'); tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sp.inputs[0])
    cr=n.new('ShaderNodeValToRGB'); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.08; mr.inputs[2].default_value=.9; L.new(sp.outputs[2],mr.inputs[0]); L.new(mr.outputs[0],cr.inputs[0])
    st=[(0,(.10,.045,.035)),(.08,(.95,.36,.10)),(.13,(.80,.26,.13)),(.23,(.30,.11,.17)),(.40,(.065,.050,.13)),(.70,(.010,.022,.055)),(1,(.004,.009,.022))]
    e=cr.color_ramp.elements; e[0].position=0; e[0].color=(*st[0][1],1); e[1].position=1; e[1].color=(*st[-1][1],1)
    for p,c in st[1:-1]: q=e.new(p); q.color=(*c,1)
    d=n.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; d.name='SUNDIR'; L.new(tc.outputs['Generated'],d.inputs[0]); d.inputs[1].default_value=sundir
    def pw(k,m,cl):
        c=n.new('ShaderNodeMath'); c.operation='MAXIMUM'; L.new(d.outputs['Value'],c.inputs[0]); c.inputs[1].default_value=0
        p=n.new('ShaderNodeMath'); p.operation='POWER'; L.new(c.outputs[0],p.inputs[0]); p.inputs[1].default_value=k; x=n.new('ShaderNodeVectorMath'); x.operation='SCALE'; x.inputs[0].default_value=[q*m for q in cl]; L.new(p.outputs[0],x.inputs['Scale']); return x
    a=pw(28,.85*glow,(1,.40,.11)); b=pw(1400,5,(1,.62,.28)); m1=n.new('ShaderNodeVectorMath'); m2=n.new('ShaderNodeVectorMath'); L.new(a.outputs[0],m1.inputs[0]); L.new(b.outputs[0],m1.inputs[1]); L.new(cr.outputs[0],m2.inputs[0]); L.new(m1.outputs[0],m2.inputs[1]); L.new(m2.outputs[0],bg.inputs[0])
    bg.inputs[1].default_value=.75; w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=128
if __name__=='__main__':
    N=330; R=(0,N); s=setup('s3',N,8); s.cycles.transparent_max_bounces=10; sky(SUN)
    sun=light('SUN','sun',(0,0,30),5.5,(1,.50,.20),math.radians(1.2)); sun.rotation_euler=(-SUN).to_track_quat('-Z','Y').to_euler()
    light('AREA','front fill',(9,-16,12),900,(.45,.55,1),9,(0,0,5))
    sand=mat('dune sand',(.30,.135,.055),.95,bump=.25,bscale=3,detail=3)
    def dune(X,Y):
        w=np.clip((np.hypot(X,Y+2)-7)/16,0,1); w=w*w*(3-2*w); r=fbm(X*.035+3,Y*.05,3,4); q=1-np.abs(np.sin(X*.045+Y*.085+1.3*r)); return w*(3.0*q**1.6+1.2*r)-.05+.03*np.sin(Y*5+2*np.sin(X*.6))*(1-.5*w)
    xs=np.sign(u:=np.linspace(-1,1,260))*np.abs(u)**1.8*170; grid('dunes',xs,np.concatenate([np.linspace(-40,30,220),np.linspace(31,230,150)]),dune,sand)
    bronze=mat('bronze',(.12,.065,.032),.32,.9,bump=.06,bscale=6,var=.08); hs=mat('hourglass sand',(.86,.46,.15),.9,bump=.35,bscale=22,detail=3,emit=(1,.42,.10),es=.10)
    def Rz(z):
        a=abs((z-6)/5.5); q=np.clip(a/.56,0,1); q=q*q*(3-2*q); e=np.clip((a-.6)/.4,0,1); e=e*e*(3-2*e); return .17+2.45*q*(1-.2*e)
    gl=D.materials.new('glass'); gl.use_nodes=True; t=gl.node_tree; n=t.nodes; n.clear(); tr=n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.93,.96,.99,1); gs=n.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value=.04; lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.22
    mx=n.new('ShaderNodeMixShader'); o=n.new('ShaderNodeOutputMaterial'); t.links.new(lw.outputs['Fresnel'],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(gs.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
    g=lathe('glass',[(Rz(z),z) for z in np.linspace(.62,11.38,90)],gl,112,flat=True); g.visible_shadow=False
    for z,a in((0,1),(12,-1)):
        lathe('plate',[(0,z),(3.35,z),(3.45,z+a*.08),(3.45,z+a*.30),(3.3,z+a*.38),(3.0,z+a*.42),(2.95,z+a*.62),(0,z+a*.62)][::a],bronze,96)
    for i in range(4):
        a=math.pi/4+i*math.pi/2; x,y=2.98*math.cos(a),2.98*math.sin(a)
        lathe('post',[(.17,.4),(.17,.9),(.24,1.0),(.13,1.2),(.10,3),(.12,5.6),(.21,5.85),(.21,6.15),(.12,6.4),(.10,9),(.13,10.8),(.24,11),(.17,11.1),(.17,11.6)],bronze,28,(x,y,0))
    def two(name,p0,p1):
        o=lathe(name,p0,hs,112,flat=True); v0=len(p0); o.shape_key_add(name='Basis'); k=o.shape_key_add(name='run'); k.value=0; co=np.array([(r*math.cos(2*math.pi*i/112),r*math.sin(2*math.pi*i/112),z) for i in range(112) for r,z in p1]); k.data.foreach_set('co',co.ravel()); bake(k,'value',lambda f:f/N,(0,N),step=N); return o
    def top(lv,dip): return [(max(.02,Rz(z)-.05),z) for z in np.linspace(5.95,lv,50)]+[((Rz(lv)-.05)*q,lv-dip*(1-q)**1.4) for q in np.linspace(.97,0,30)]
    def pile(e,pk): return [(0,.63),(Rz(.65)-.06,.63)]+[(Rz(z)-.06,z) for z in np.linspace(.66,e,24)]+[((Rz(e)-.06)*q,e+(pk-e)*(1-q**1.25*.96)-.035*(pk-e)) for q in np.linspace(.98,0,44)]
    two('sand top',top(9.1,1.0),top(8.75,1.25)); two('sand pile',pile(1.35,2.72),pile(1.5,2.95)); PK=lambda f:2.66+.23*f/N
    st=mat('sand stream',(.86,.46,.15),.9,bump=1,bscale=70,detail=2,emit=(1,.42,.10),es=.12); lathe('stream',[(.10,6.05),(.050,5.4),(.036,3.4),(.050,2.6)],st,20,flat=True)
    rnd=np.random.RandomState(5); gm=hs.copy(); gm.name='grains'; proto=ball('grain',.0095,(0,0,-50),gm,seg=8)
    for i in range(700):                                          # falling grains round the stream, then a small bounce off the pile
        o=D.objects.new('grain',proto.data); link(o); P=int(rnd.randint(20,30)); ph=rnd.randint(P); a=rnd.rand()*6.283; r0=abs(rnd.normal(0,.022))+.015; sp=.01+rnd.rand()*.06; b=rnd.rand()*.26+.05; vr=rnd.rand()*.9+.25; sc=rnd.rand()*.7+.5
        def loc(f):
            u=((f+ph)%P)/P; T=.68
            if u<T: q=u/T; r=r0+sp*q; z=6-(6-PK(f))*(.25*q+.75*q*q)
            else: q=(u-T)/(1-T); r=r0+sp+vr*q*.55; z=PK(f)-.42*r+b*4*q*(1-q)
            return (r*math.cos(a),r*math.sin(a),z)
        o.scale=(sc,sc,sc*1.7); bake(o,'location',loc,(0,N))
    m=figure_mats(); fig=figure('Viewer',m['cloth'],m['trouser'],m['skin'],m['hair'],m['shoe'],m['face']); fig.location=(-4.7,-4.2,-.04); fig.rotation_euler=(0,0,math.radians(158))
    for f in range(0,N+1,3): pose(fig,f,(0,0,.945),chest=-3,neck=-10,head=-24,ank={'L':(.11,.02,.085),'R':(-.11,.0,.085)},arm={'L':(2,10),'R':(0,12)},breathe=.008*math.sin(f/17))
    camera([dict(f=0,pos=(1.0,-4.3,3.30),look=(0,0,3.05),lens=80,fstop=1.6,focus=(0,0,3.0),why='extreme close-up: sand landing'),
            dict(f=55,pos=(1.5,-5.6,3.45),look=(0,0,3.25),lens=70,fstop=2,focus=(0,0,3.1),why='hold on the grain, then begin to pull back'),
            dict(f=120,pos=(6.6,-11.5,3.2),look=(0,0,6.6),lens=38,fstop=5.6,focus=(0,0,5),why='orbit shows the scale of the object'),
            dict(f=195,pos=(1.6,-16.4,.95),look=(-.5,0,6.7),lens=33,fstop=8,focus=(0,0,5),why='wide: sunset and one small person'),
            dict(f=255,pos=(.2,-15.0,1.05),look=(-.5,0,6.4),lens=33,fstop=8,focus=(0,0,5),why='push towards the glass begins'),
            dict(f=330,pos=(-.2,-12.0,1.9),look=(0,0,6.0),lens=33,fstop=8,focus=(0,0,5),why='push-in: time keeps running')],R)
    run('s3')
