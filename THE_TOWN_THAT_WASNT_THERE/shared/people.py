"""Builds the cast from MakeHuman data. Same recipe = same person, in every shot and every episode.
MH = folder .../makehuman/data (Ubuntu package makehuman-data 1.1.1), FU = folder with the CC0 face units (PyPI package anny)."""
import bpy,os,json,glob,math,numpy as np
from mathutils import Vector as V,Matrix,Quaternion
MH=os.environ['MH'];FU=os.environ['FU'];D=bpy.data
Z=np.load(MH+'/targets.npz',allow_pickle=True);B=np.load(MH+'/3dobjs/base.npz')
W=json.load(open(MH+'/rigs/default_weights.mhw'))['weights'];SK=json.load(open(MH+'/rigs/default.mhskel'))
NB=len(B['coord']);INV=1e-3
def tgt(co,n,k):
    i=Z['targets/'+n+'.index'];co[i.astype(int)]+=Z['targets/'+n+'.vector'].astype(np.float32)*INV*k
def units(u):
    o=np.zeros((NB,3),np.float32)
    for l in open(f'{FU}/{u}.target'):
        p=l.split()
        if p and p[0].isdigit() and int(p[0])<NB:o[int(p[0])]=[float(x) for x in p[1:4]]
    return o
bl=lambda c:np.stack([c[:,0],-c[:,2],c[:,1]],1)*.1       # decimetres, y up -> metres, z up, face to -y
class Cloth:
    def __init__(s,path):
        s.dir=os.path.dirname(path);s.obj=np.load(glob.glob(s.dir+'/*.npz')[0]);s.sc=[None]*3;s.dele=[];mode=''
        r,w,o=[],[],[]
        for l in open(path):
            p=l.split()
            if not p or p[0]=='#':continue
            if p[0] in('x_scale','y_scale','z_scale'):s.sc['xyz'.index(p[0][0])]=(int(p[1]),int(p[2]),float(p[3]))
            elif p[0]=='z_depth':s.z=int(p[1])
            elif p[0]=='verts':mode='v'
            elif p[0]=='delete_verts':mode='d'
            elif mode=='v' and p[0].lstrip('-').isdigit():
                if len(p)==1:r.append([int(p[0])]*3);w.append([1,0,0]);o.append([0]*3)
                else:r.append([int(x) for x in p[:3]]);w.append([float(x) for x in p[3:6]]);o.append([float(x) for x in p[6:9]] if len(p)>8 else [0]*3)
            elif mode=='d' and (p[0].isdigit()):
                i=0
                while i<len(p):
                    if i+2<len(p) and p[i+1]=='-':s.dele+=range(int(p[i]),int(p[i+2])+1);i+=3
                    else:s.dele.append(int(p[i]));i+=1
            elif mode=='d':mode=''
        s.r,s.w,s.o=np.array(r),np.array(w,np.float32),np.array(o,np.float32)
    def fit(s,co):
        k=np.array([abs(co[a,i]-co[b,i])/d if q else 1 for i,q in enumerate(s.sc) for a,b,d in [q or (0,0,1)]],np.float32);return (co[s.r]*s.w[:,:,None]).sum(1)+s.o*k
def mk(name,co,F,uv,fuv,mat,keep=None):
    F=np.asarray(F,int);fuv=np.asarray(fuv,int)
    if keep is not None:F,fuv=F[keep],fuv[keep]
    used=np.unique(F);m=np.full(len(co),-1);m[used]=range(len(used));tri=F[:,3]==F[:,0];faces=[[m[v] for v in (f[:3] if t else f)] for f,t in zip(F,tri)]
    me=D.meshes.new(name);me.from_pydata(bl(co[used]).tolist(),[],faces);me.polygons.foreach_set('use_smooth',[True]*len(faces))
    L=me.uv_layers.new();L.data.foreach_set('uv',np.concatenate([uv[q[:3] if t else q] for q,t in zip(fuv,tri)]).astype(np.float32).ravel());me.materials.append(mat);o=D.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o,used
def bake(n):return n
def material(name,img=None,tint=None,rough=.7,alpha=False,normal=None,sss=0,spec=.3,sat=1,val=1,bump=0,coat=0,beard=0):
    m=D.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links.new;b=n['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec;c=None
    if img:
        t=n.new('ShaderNodeTexImage');t.image=D.images.load(img,check_existing=True);h=n.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;l(t.outputs[0],h.inputs['Color']);c=h.outputs[0]
        if tint:x=n.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';I=[i for i in x.inputs if i.enabled];I[0].default_value=1;l(c,I[1]);I[2].default_value=(*tint,1);c=[o for o in x.outputs if o.enabled][0]
        l(c,b.inputs['Base Color'])
        if alpha:l(t.outputs[1],b.inputs['Alpha'])
        if bump:q=n.new('ShaderNodeBump');q.inputs['Strength'].default_value=bump;q.inputs['Distance'].default_value=.002;l(t.outputs[0],q.inputs['Height']);l(q.outputs[0],b.inputs['Normal'])
    elif tint:b.inputs['Base Color'].default_value=(*tint,1)
    if normal and os.path.exists(normal):
        t=n.new('ShaderNodeTexImage');t.image=D.images.load(normal,check_existing=True);t.image.colorspace_settings.name='Non-Color';q=n.new('ShaderNodeNormalMap');l(t.outputs[0],q.inputs['Color']);l(q.outputs[0],b.inputs['Normal'])
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Scale'].default_value=.006;b.inputs['Subsurface Radius'].default_value=(1,.35,.2)
    if coat:b.inputs['Coat Weight'].default_value=coat
    if beard:      # stubble and tired eyes, painted from the shape of the face
        for nm,col,am in(('beard',(.16,.11,.085),beard),('tired',(.42,.22,.24),.45)):
            A_=n.new('ShaderNodeAttribute');A_.attribute_name=nm;N_=n.new('ShaderNodeTexNoise');N_.inputs['Scale'].default_value=900 if nm=='beard' else 3;tc=n.new('ShaderNodeTexCoord');l(tc.outputs['Object'],N_.inputs['Vector']);mr=n.new('ShaderNodeMapRange');mr.inputs[1].default_value=.38;mr.inputs[2].default_value=.62;mr.inputs[3].default_value=.25;l(N_.outputs[0],mr.inputs[0])
            mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';l(A_.outputs[2],mu.inputs[0]);l(mr.outputs[0],mu.inputs[1]);m2=n.new('ShaderNodeMath');m2.operation='MULTIPLY';l(mu.outputs[0],m2.inputs[0]);m2.inputs[1].default_value=am
            x=n.new('ShaderNodeMix');x.data_type='RGBA';I=[i for i in x.inputs if i.enabled];l(m2.outputs[0],I[0]);l(c,I[1]);I[2].default_value=(*col,1);c=[o for o in x.outputs if o.enabled][0]
        l(c,b.inputs['Base Color'])
    return m
EXPR=['browDownLeft','browDownRight','browInnerUp','eyeBlinkLeft','eyeBlinkRight','eyeSquintLeft','eyeSquintRight','eyeWideLeft','eyeWideRight','jawOpen','mouthFunnel','mouthPucker','mouthFrownLeft','mouthFrownRight','mouthStretchLeft','mouthStretchRight','mouthClose','mouthPressLeft','mouthPressRight','mouthUpperUpLeft','mouthUpperUpRight','mouthLowerDownLeft','mouthLowerDownRight','mouthRollLower']
_U={}
class Person:
    def __init__(s,name,targets,skin,hair,suit,eyes='brown',brow='eyebrow010',shoes='shoes03',skinval=.8,skinsat=.72,suitk={},hairk={},subdiv=1,lash='eyelashes01',skink={}):
        co=B['coord'].copy()
        for t,k in targets.items():tgt(co,t,k)
        g=[''.join(x.decode() for x in B['fgstr'])[a:b] for a,b in zip(B['fgidx'],list(B['fgidx'][1:])+[len(B['fgstr'])])];s.g=g;body=np.array([x=='body' for x in g])[B['group']]
        s.name=name;s.co=co;s.parts={};s.obs=[];S=bpy.context.scene
        # skeleton
        jp={k:bl(co[v]).mean(0) for k,v in SK['joints'].items()};zf=bl(co).min(0)[2] if 0 else bl(co[np.unique(B['fvert'][body])]).min(0)[2];s.z0=zf
        a=D.armatures.new(name);s.rig=D.objects.new(name,a);S.collection.objects.link(s.rig);bpy.context.view_layer.objects.active=s.rig;bpy.ops.object.mode_set(mode='EDIT')
        for b,x in SK['bones'].items():e=a.edit_bones.new(b);e.head=jp[x['head']];e.tail=jp[x['tail']]
        for b,x in SK['bones'].items():
            if x['parent']:a.edit_bones[b].parent=a.edit_bones[x['parent']]
        bpy.ops.object.mode_set(mode='OBJECT');s.rest={b.name:b.matrix_local.to_3x3() for b in a.bones}
        for p in s.rig.pose.bones:p.rotation_mode='QUATERNION'
        BW=np.zeros((NB,len(W)),np.float32);s.bn=list(W)
        for i,b in enumerate(s.bn):
            for v,k in W[b]:
                if v<NB:BW[int(v),i]=k
        s.BW=BW/np.maximum(BW.sum(1,keepdims=True),1e-6);c=Cloth(f'{MH}/clothes/{suit}/{suit}.mhclo');sh=Cloth(f'{MH}/clothes/{shoes}/{shoes}.mhclo');dele=np.zeros(NB,bool);dele[[x for x in c.dele+sh.dele if x<NB]]=1
        keep=body&~dele[B['fvert'].astype(int)].any(1)
        U={u:_U.setdefault(u,units(u)) for u in EXPR}
        def add(tag,o,used,wt,delta=None,sub=subdiv):
            for i,b in enumerate(s.bn):
                w=wt[used,i];ix=np.where(w>.004)[0]
                if len(ix):
                    vg=o.vertex_groups.new(name=b)
                    for j in ix:vg.add([int(j)],float(w[j]),'REPLACE')
            if delta:
                o.shape_key_add(name='Basis');b0=np.empty(len(used)*3,np.float32);o.data.vertices.foreach_get('co',b0)
                for u,d in delta.items():
                    dd=bl(d[used])
                    if abs(dd).max()>1e-5:k=o.shape_key_add(name=u);k.data.foreach_set('co',(b0.reshape(-1,3)+dd).ravel());k.value=0
            m=o.modifiers.new('a','ARMATURE');m.object=s.rig
            if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
            o.parent=s.rig;s.parts[tag]=o;s.obs.append(o)
        o,u=mk(name+' body',co,B['fvert'],B['texco'],B['fuvs'],material(name+' skin',f'{MH}/skins/textures/{skin}.png',rough=.48,sss=.12,spec=.35,sat=skinsat,val=skinval,bump=.25,**skink),keep)
        j=lambda b,e='head':np.array(jp[SK['bones'][b][e]]);X=bl(co[u]);mo=(j('oris05','tail')+j('oris01','tail'))/2;ey=[j('eye.L'),j('eye.R')];s.eyez=ey[0][2];s.mouth=mo
        r=X-mo;d=np.sqrt((r[:,0]/.062)**2+((r[:,2]+.028)/.052)**2);be=np.clip(1.25-d,0,.45)/.45*(X[:,1]<mo[1]+.085);lip=np.sqrt((r[:,0]/.027)**2+(r[:,2]/.011)**2);be*=np.clip((lip-.95)*4,0,1)
        ti=np.zeros(len(X))
        for e in ey:q=X-e;ti=np.maximum(ti,np.clip(1-np.sqrt((q[:,0]/.021)**2+((q[:,2]+.016)/.009)**2),0,1)*(X[:,1]<e[1]))
        for nm,a_ in(('beard',be),('tired',ti)):o.data.attributes.new(nm,'FLOAT','POINT').data.foreach_set('value',a_.astype(np.float32))
        add('body',o,u,s.BW,U)
        def wear(tag,path,mat,expr=False,sub=0):
            c=Cloth(path);f=c.fit(co);w=(s.BW[c.r]*c.w[:,:,None]).sum(1);w=np.maximum(w,0);w/=np.maximum(w.sum(1,keepdims=True),1e-6);o,u=mk(name+' '+tag,f,c.obj['fvert'],c.obj['texco'],c.obj['fuvs'],mat);add(tag,o,u,w,{k:c.fit(co+d)-f for k,d in U.items()} if expr else None,sub);return o
        T=f'{MH}/clothes/{suit}/{suit}';wear('suit',T+'.mhclo',material(name+' cloth',([T+'_diffuse.png'] if os.path.exists(T+'_diffuse.png') else sorted(q for q in glob.glob(os.path.dirname(T)+'/*.png') if not any(z in q for z in('norm','_ao','bump','spec'))))[0],normal=T+'_normal.png',**{'rough':.85,**suitk}),sub=1)
        T=f'{MH}/clothes/{shoes}/{shoes}';wear('shoes',T+'.mhclo',material(name+' shoes',T+'_diffuse.png',rough=.45,val=.5))
        if hair:T=f'{MH}/{"clothes" if "fedora" in hair else "hair"}/{hair}/{hair}';wear('hair',T+'.mhclo',material(name+' hair',([T+'_diffuse.png'] if os.path.exists(T+'_diffuse.png') else sorted(q for q in glob.glob(os.path.dirname(T)+'/*.png') if 'norm' not in q))[0],alpha=True,**{'rough':.5,**hairk}))
        wear('eyes',f'{MH}/eyes/high-poly/high-poly.mhclo',material(name+' eye',f'{MH}/eyes/materials/{eyes}_eye.png',alpha=True,rough=.05,spec=.6,coat=1,val=1.15,sat=.7))
        E=f'{MH}/eyebrows/{brow}';wear('brows',E+f'/{brow}.mhclo',material(name+' brow',glob.glob(E+'/*.png')[0],alpha=True,rough=.7,**{'val':hairk.get('val',1)}),True)
        E=f'{MH}/eyelashes/{lash}';wear('lash',E+f'/{lash}.mhclo',material(name+' lash',glob.glob(E+'/*.png')[0],alpha=True,rough=.7),True)
        E=f'{MH}/teeth/teeth_base';wear('teeth',E+'/teeth_base.mhclo',material(name+' teeth',(glob.glob(E+'/*.png')+glob.glob(MH+'/teeth/materials/*.png'))[0],rough=.3,val=.7),True)
        s.bone=s.rig.pose.bones;s.reset()
    def reset(s):
        for p in s.bone:p.rotation_quaternion=(1,0,0,0);p.location=(0,0,0)
        for k in EXPR:s.face(**{k:0})
    def rot(s,b,ax,deg):       # turn a bone around a fixed direction of the resting body: x = left side, y = back, z = up
        R=s.rest[b];q=Quaternion(R.inverted()@V(ax),math.radians(deg));s.bone[b].rotation_quaternion=q@s.bone[b].rotation_quaternion
    def face(s,**k):
        for o in s.obs:
            kb=o.data.shape_keys
            if kb:
                for a,v in k.items():
                    if a in kb.key_blocks:kb.key_blocks[a].value=v
    def both(s,**k):s.face(**{a+q:v for a,v in k.items() for q in('Left','Right')})
    def stand(s,ph=0,lean=0):       # relaxed, arms down, breathing
        s.reset();s.lift=0;b=math.sin(ph*2*math.pi)
        for q,g in(('.L',1),('.R',-1)):
            s.rot('shoulder01'+q,(0,1,0),g*9);s.rot('upperarm01'+q,(0,1,0),g*30);s.rot('lowerarm01'+q,(1,0,0),16);s.rot('clavicle'+q,(0,1,0),g*(3+b*.6));s.rot('upperleg01'+q,(0,1,0),g*3.5)
            for f in range(2,6):s.rot(f'finger{f}-1'+q,(0,1,0),g*18);s.rot(f'finger{f}-2'+q,(0,1,0),g*22)
        s.rot('spine03',(1,0,0),lean+b*.5)
    def walk(s,ph,amp=1):           # ph 0..1 = two steps
        s.stand(0,2.5);w=2*math.pi*ph
        for q,o in(('.L',0),('.R',math.pi)):
            a=math.sin(w+o);k=max(0,math.sin(w+o+1.9));s.rot('upperleg01'+q,(1,0,0),amp*(-24*a-4-10*k*k));s.rot('lowerleg01'+q,(1,0,0),amp*(6+46*k*k));s.rot('foot'+q,(1,0,0),amp*(-6*a-8*k));s.rot('upperarm01'+q,(1,0,0),amp*17*a);s.rot('lowerarm01'+q,(1,0,0),-amp*(4-10*a))
        s.rot('root',(0,0,1),amp*3*math.sin(w));s.rot('spine03',(0,0,1),-amp*5*math.sin(w));s.lift=-.022*amp*(1-math.cos(2*w))/2
    def sit(s,seat=.62,ph=0,arms=1):
        s.stand(ph,6)
        for q in('.L','.R'):s.rot('upperleg01'+q,(1,0,0),-86);s.rot('lowerleg01'+q,(1,0,0),84);s.rot('upperarm01'+q,(1,0,0),-22*arms);s.rot('lowerarm01'+q,(1,0,0),-58*arms)
        s.lift=seat-.14+.085-(s.rig.data.bones['upperleg01.L'].head_local.z-s.z0)
    def run(s,ph):
        s.walk(ph,1.55);s.rot('spine03',(1,0,0),7)
        for q in('.L','.R'):s.rot('lowerarm01'+q,(1,0,0),-55)
    def hand(s,q='.L'):bpy.context.view_layer.update();return s.rig.matrix_world@s.bone['wrist'+q].tail
    def look(s,yaw=0,pitch=0,eyaw=0,epitch=0):
        for b,k in(('neck01',.3),('neck03',.2),('head',.5)):s.rot(b,(0,0,1),yaw*k);s.rot(b,(1,0,0),-pitch*k)
        for q in('.L','.R'):s.rot('eye'+q,(0,0,1),eyaw);s.rot('eye'+q,(1,0,0),-epitch)
    lift=0
    def place(s,x,y,z=0,deg=0):s.rig.location=(x,y,z-s.z0+s.lift);s.rig.rotation_euler=(0,0,math.radians(deg))
    def hide(s,h):
        for o in s.obs:o.hide_render=h
def _m(r='caucasian',age={'young':1},mus='averagemuscle',wt='averageweight'):
    t={}
    for a,k in age.items():t[f'macrodetails/{r}-male-{a}']=k;t[f'macrodetails/universal-male-{a}-{mus}-{wt}']=k
    return t
def daniel(**k):return Person('DANIEL',{**_m(age={'young':.88,'old':.12},wt='minweight'),'cheek/l-cheek-bones-incr':.5,'cheek/r-cheek-bones-incr':.5,'head/head-oval':.35,'chin/chin-width-decr':.2,**k.pop('extra',{})},'young_lightskinned_male_diffuse2','short01','male_casualsuit05',eyes='brown',brow='eyebrow010',suitk=dict(sat=.12,val=.38),hairk=dict(sat=1,val=1.6,tint=(1,.72,.5)),skink=dict(beard=.6),**k)
def keeper(**k):return Person('KEEPER',{**_m(age={'old':1},wt='minweight'),**k.pop('extra',{})},'old_lightskinned_male_diffuse2','short04','male_casualsuit01',eyes='grey',brow='eyebrow009',skinsat=.5,skinval=.72,suitk=dict(sat=.25,val=1.0,tint=(.95,.66,.44)),hairk=dict(sat=0,val=2.6),**k)
def missing(**k):return Person('MISSING',{**_m(age={'young':.45,'old':.55}),**k.pop('extra',{})},'middleage_lightskinned_male_diffuse','short02','male_elegantsuit01',eyes='brownlight',brow='eyebrow006',suitk=dict(val=.8),hairk=dict(sat=.5,val=.3),**k)
def _f(age,wt='averageweight'):
    d={}
    for a,k in age.items():d[f'macrodetails/caucasian-female-{a}']=k;d[f'macrodetails/universal-female-{a}-averagemuscle-{wt}']=k
    return d
def resident(i):
    if i==0:return Person('RES0',_f({'young':.4,'old':.6}),'middleage_lightskinned_female_diffuse','bob01','female_elegantsuit01',eyes='brown',brow='eyebrow001',skinsat=.55,suitk=dict(sat=.35,val=.5),hairk=dict(sat=.3,val=.6),subdiv=0)
    if i==1:return Person('RES1',{**_m(age={'old':1}),'head/head-square':.6},'old_lightskinned_male_diffuse','short04','male_casualsuit03',eyes='brown',brow='eyebrow009',skinsat=.5,hairk=dict(sat=0,val=4),suitk=dict(sat=.4,val=.5),subdiv=0)
    return Person('RES2',{**_m(age={'young':.7,'old':.3},wt='maxweight'),'head/head-round':.6},'middleage_lightskinned_male_diffuse2','short04','male_worksuit01',eyes='brown',brow='eyebrow006',skinsat=.55,suitk=dict(sat=.3,val=.45),subdiv=0)
