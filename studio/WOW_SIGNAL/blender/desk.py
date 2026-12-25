from lib import *
def desk(tex):
    wood=mat('wood',(.17,.085,.042),.38,noise=(1,(.075,.035,.018),.3,.7),bump=(30,.12)); nt=wood.node_tree
    for n in nt.nodes:
        if n.type=='TEX_NOISE' and n.inputs['Scale'].default_value<5: # stretch into grain
            mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3,46,46); tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector'])
    box('top',(0,0,-.02),(1.7,.95,.04),wood,bevel=.004)
    def sheet(name,m,x,y,rot,z,curl=.03,seed=0):
        nx,ny=60,45; w,h=.381,.286; V=[];U=[];Q=[]
        for j in range(ny+1):
            for i in range(nx+1):
                u,v=i/nx,j/ny; X=(u-.5)*w; Y=(v-.5)*h
                zz=z+curl*max(0,(u-.72)/.28)**2.2*(.5+.5*v)+curl*.5*max(0,(.10-v)/.10)**2+.0018*math.sin(u*9+v*4+seed)+.0012*math.sin(v*13-seed)
                c,s=math.cos(rot),math.sin(rot); V.append((x+X*c-Y*s,y+X*s+Y*c,zz)); U.append((u,v))
        for j in range(ny):
            for i in range(nx): a=j*(nx+1)+i; Q.append((a,a+1,a+nx+2,a+nx+1))
        return mesh(name,V,Q,m,uv=U,smooth=True)
    pm=imgmat('paper',tex,.62); o=sheet('main',pm,0,0,.10,.012)
    plain=mat('plain',(.78,.74,.64),.7)
    for k in range(5): sheet('under%d'%k,plain,.004*k-.01,-.004*k,.10+.012*(k-2),.0095-.0016*k,.012,k)
    sheet('old',imgmat('paper2',tex.replace('_wow',''),.65),.47,.20,-.34,.004,.02,3)
    red=mat('red',(.42,.012,.018),.22); blk=mat('blk',(.02,.02,.022),.35); chrome=mat('chrome',(.8,.8,.8),.18,1)
    def pen(x,y,z,a):
        d=Vector((math.cos(a),math.sin(a),0)); r=(0,math.pi/2,a)
        cyl('p1',(x,y,z),.0048,.105,red,24,r); cyl('p2',Vector((x,y,z))+d*.066,.0050,.032,blk,24,r); cyl('p3',Vector((x,y,z))-d*.060,.0048,.016,chrome,24,r,r2=.0012)
    pen(-.045,-.075,.0195,.62)
    mug=mat('mug',(.55,.52,.46),.3); m=cyl('mug',(-.34,.20,.048),.041,.095,mug,48); cyl('cof',(-.34,.20,.0965),.036,.001,mat('cof',(.03,.012,.005),.08),48)
    V=[];Q=[]
    for i in range(17):
        a=math.pi*i/16-math.pi/2; c=Vector((-.38-.03*math.cos(a),.20,.05+.028*math.sin(a)))
        for j in range(10):
            b=2*math.pi*j/10; rr=.0055; n_=Vector((-math.cos(a),0,math.sin(a))); V.append(c+n_*rr*math.cos(b)+Vector((0,1,0))*rr*1.3*math.sin(b))
    for i in range(16):
        for j in range(10): Q.append((i*10+j,i*10+(j+1)%10,(i+1)*10+(j+1)%10,(i+1)*10+j))
    mesh('handle',V,Q,mug,smooth=True)
    # magnifier-free, period desk clutter: folder, pencil, lamp foot
    box('folder',(.52,-.18,.006),(.31,.235,.008),mat('fold',(.45,.33,.16),.75),rot=(0,0,.22),bevel=.002)
    cyl('lampfoot',(-.55,.33,.012),.085,.024,mat('lamp',(.035,.07,.05),.25,.3),48); cyl('lamppole',(-.55,.33,.2),.008,.4,chrome,24)
    # window: sun through slatted blind
    sl=mat('slat',(.5,.48,.42),.6)
    D=Vector((-.62,-.42,-.40)).normalized()   # light travel direction
    c0=Vector((0,0,0))-D*1.6
    for k in range(-16,17): box('sl',c0+Vector((0,0,.052*k)),(1.9,.004,.034),sl,rot=(.35,0,-.98))
    for x in (-.32,.42): 
        q=c0+Vector((math.cos(-.98)*x,math.sin(-.98)*x,0)); box('mull',q-D*.05,(.05,.03,2),sl,rot=(0,0,-.98))
    light('SUN',(0,0,3),9.5,(1,.70,.40),.009,target=Vector((0,0,3))+D)
    light('AREA',(-1.2,-.8,1.6),5,(.45,.6,1),1.4,target=(0,0,0)); world((.03,.045,.08),.55)
