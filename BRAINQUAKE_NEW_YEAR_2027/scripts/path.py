"""Scene 5: one person, one path, night into sunrise.  Step schedule is shared with the sound script (steps())."""
import sys,json
def steps():
    out=[(100,124),(140,162)]; f=172
    while f<480: out.append((f,f+17)); f+=17
    return out                                  # (lift, land) frames, local to scene 5
if __name__=='__main__':
    from bqlib import *; from hourglass import sky
    N=480; R=(0,N); s=setup('s5',N,8)
    dawn=curve({0:.03,100:.06,180:.16,300:.48,400:.86,480:1.15}); el=lambda f:-3.2+7.2*dawn(f)
    az=math.radians(2.5); sd=lambda f:(math.sin(az)*math.cos(math.radians(el(f))),math.cos(az)*math.cos(math.radians(el(f))),math.sin(math.radians(el(f))))
    sky(sd(0),1.0); nt=s.world.node_tree.nodes; bake(nt['SUNDIR'].inputs[1],'default_value',sd,R,step=3); bake(nt['Background'].inputs[1],'default_value',lambda f:.05+.66*dawn(f),R,step=3)
    sun=light('SUN','sun',(0,0,30),0,(1,.52,.24),math.radians(1.5)); sun.rotation_mode='QUATERNION'
    bake(sun,'rotation_quaternion',lambda f:(-Vector((sd(f)[0],sd(f)[1],max(.05,sd(f)[2])))).to_track_quat('-Z','Y'),R,step=3); bake(sun.data,'energy',lambda f:4.2*max(0,dawn(f)-.12),R,step=3)
    moon=light('AREA','night key',(-5,-4,9),240,(.42,.58,1),5,(0,5,0)); bake(moon.data,'energy',lambda f:620*(1-.65*min(1,dawn(f))),R,step=3)
    earth=mat('dark earth',(.026,.024,.028),.9,bump=.6,bscale=2.5,detail=4); slab=mat('wet stone',(.040,.044,.055),.22,bump=.12,bscale=4,var=.13,detail=3)
    def ground(X,Y):
        d=np.clip((np.abs(X)-1.5)/9,0,1); far=np.clip((Y-30)/70,0,1); return -.05+d*d*(3-2*d)*(.55+.45*fbm(X*.35,Y*.3,4,2))*1.1+far*d*4*np.abs(fbm(X*.04,Y*.04,3,6))+.012*fbm(X*4,Y*4,2,8)
    u=np.linspace(-1,1,200); grid('ground',np.sign(u)*np.abs(u)**2.2*90,np.concatenate([np.linspace(-12,34,230),np.linspace(35,190,60)]),ground,earth)
    rd=np.random.RandomState(3); y=-10
    while y<70:
        L=rd.uniform(.85,1.05); box('slab',(1.72+rd.uniform(-.05,.05),L-.022,.09),(rd.uniform(-.02,.02),y+L/2,-.03+rd.uniform(-.004,.004)),slab,.012,(rd.uniform(-.004,.004),rd.uniform(-.004,.004),0)); y+=L
    for k,(yy,h,c) in enumerate(((80,8,(.030,.032,.055)),(120,15,(.055,.045,.070)),(170,24,(.10,.065,.080)))):      # ridges, lighter with distance
        xs=np.linspace(-120,120,240); z=h*(.35+.5*np.abs(fbm(xs*.045,xs*0+k*9,5,20+k)))*(.45+.55*np.clip(np.abs(xs-4)/45,0,1)); v=[(x,yy,-2) for x in xs]+[(x,yy,q) for x,q in zip(xs,z)]; n=len(xs)
        rm=emis('ridge%d'%k,c,0); bake_input(rm,'E',1,lambda f:.02+.95*dawn(f),R,3); mesh('ridge',v,[(i,i+1,n+i+1,n+i) for i in range(n-1)],rm).visible_shadow=False
    # three things on the way, each woken by its own small light as the walker arrives
    oak=mat('oak',(.17,.085,.036),.42,bump=.1,bscale=26,var=.08); metal=mat('metal',(.03,.032,.038),.35,.9); paper=mat('paper',(.74,.69,.60),.8); stone=mat('plinth',(.065,.068,.080),.7,bump=.15,bscale=9)
    def wake(name,loc,tgt,e,f0,col=(1,.72,.40),size=.12,angle=62):
        l=light('SPOT',name,loc,0,col,size,tgt,angle=angle,blend=.7); c=curve({f0:0,f0+26:1,480:.75}); bake(l.data,'energy',lambda f:e*c(f),R,step=2); return c
    # 1 training shoes on a low stone
    px,py=-1.36,3.7; box('plinth',(.80,.62,.36),(px,py,.17),stone,.02); cw=mat('knit',(.62,.64,.68),.75,bump=.4,bscale=140); sw=mat('sole',(.82,.80,.76),.6); ac=mat('accent',(.95,.42,.08),.5)
    from skimage.measure import marching_cubes
    def sneaker(P):
        a=_c(P,(0,.10,.075),(0,-.02,.070),.043,.043); b=_c(P,(0,-.02,.055),(0,-.115,.043),.043,.036); h=_c(P,(0,.095,.08),(0,.075,.135),.038,.040); d=bl._su(.035,a,b,h); hole=_c(P,(0,.085,.11),(0,.06,.19),.024,.032); return np.maximum(np.maximum(d,-hole),.028-P[...,2])
    import bqlib as bl; _c=bl._cone
    sole=lambda P:np.maximum(np.maximum(_c(P,(0,.10,.02),(0,-.115,.02),.050,.046),P[...,2]-.036),.004-P[...,2])
    def shoe(x,y,rz_,tilt=0):
        e=empty('shoe',(x,y,.352),(tilt,0,rz_)); e.scale=(1.3,1.3,1.3); 
        for nm,fn,mt in(('upper',sneaker,cw),('sole',sole,sw)): o,_=bl._sculpt(nm,fn,(-.07,-.18,-.01),(.07,.17,.20),.0045,mt); o.parent=e; o.modifiers.new('s','SMOOTH').iterations=2
        for k in range(5): rod('lace',(-.024,-.012-.019*k,.112-.010*k),(.024,-.012-.019*k,.112-.010*k),.0032,ac,e)
        box('tab',(.018,.004,.05),(0,.137,.12),ac,.002,parent=e)
    shoe(px-.13,py,math.radians(28)); shoe(px+.14,py-.03,math.radians(8)); wake('shoe light',(px+.35,py-.55,2.0),(px,py,.40),75,158)
    # 2 small desk: open book, laptop, lamp
    px,py=1.62,6.1; e=empty('desk',(px,py,0),(0,0,math.radians(-24))); box('top',(1.15,.60,.04),(0,0,.74),oak,.008,parent=e); [rod('leg',(a,b,0),(a*.95,b*.92,.73),.017,metal,e) for a in(-.5,.5) for b in(-.24,.24)]
    v=[];n=12
    for k in range(-n,n+1):
        q=k/n; zz=.05*math.sin(math.pi*abs(q))**.7*(1-.5*abs(q))+.006
        for yy in(-.14,.14): v.append((-.22+q*.21,-.06+yy,.765+zz))
    mesh('pages',v,[(2*k,2*k+2,2*k+3,2*k+1) for k in range(2*n)],paper,True,e); box('cover',(.44,.30,.01),(-.22,-.06,.765),ac,.002,parent=e)
    scr=emis('screen',(.35,.80,.95),0); bs=curve({205:0,235:1}); bake_input(scr,'E',1,lambda f:1.7*bs(f),R)
    box('base',(.34,.23,.014),(.24,-.02,.768),metal,.004,parent=e); box('lid',(.34,.012,.22),(.24,.13,.875),metal,.004,(-.25,0,0),parent=e); box('scr',(.32,.002,.20),(.24,.120,.876),scr,0,(-.25,0,0),parent=e)
    rod('la',(.50,.2,.76),(.50,.2,1.15),.008,metal,e); rod('lb',(.50,.2,1.15),(.24,.05,1.30),.008,metal,e); cyl('lsh',.075,.09,(.22,.04,1.27),metal,parent=e,r2=.03); wake('desk light',(px-.55,py-.55,2.1),(px,py,.76),85,206,angle=58)
    # 3 a lantern
    px,py=-1.50,8.6; gl=emis('lantern glow',(1,.66,.30),0); cl=curve({252:0,280:1,480:.8}); bake_input(gl,'E',1,lambda f:9*cl(f),R)
    box('lf',(.34,.34,.10),(px,py,.03),stone,.015); rod('lp',(px,py,0),(px,py,1.95),.028,metal); ball('lg',.115,(px,py,2.10),gl).visible_shadow=False; [torus('lr',.125,.008,(px,py,2.10+d),metal) for d in(-.07,.07)]; cyl('lc',.10,.04,(px,py,2.245),metal,r2=.03)
    ll=light('POINT','lantern',(px,py,2.10),0,(1,.66,.32),.115); bake(ll.data,'energy',lambda f:130*cl(f),R,step=2)
    m=figure_mats(); fig=figure('Viewer',m['cloth'],m['trouser'],m['skin'],m['hair'],m['shoe'],m['face']); fig.rotation_euler=(0,0,math.pi)
    # ---- walk: planted feet, hips follow
    ST=steps(); SL=.68; feet={'L':[(0,0.)],'R':[(0,.04)]}; land={}; pos=0.; seq=[]
    for i,(a,b) in enumerate(ST):
        n='LR'[i%2]; tgt=pos+(.42 if i==0 else SL*(.8 if i==1 else 1)); seq.append((a,b,n,tgt)); pos=tgt
    fy={'L':np.zeros(N+60),'R':np.zeros(N+60)+.04}; fz={k:np.zeros(N+60) for k in'LR'}; fp={k:np.zeros(N+60) for k in'LR'}
    for a,b,n,t in seq:
        y0=fy[n][a]; T=b-a
        for f in range(a,min(b,N+59)+1): q=(f-a)/T; e=q*q*(3-2*q); fy[n][f]=y0+(t-y0)*e; fz[n][f]=.085*math.sin(math.pi*q)**1.1+.02*math.sin(math.pi*min(1,q*2)); fp[n][f]=38*(1-q)**2*min(1,q*6)-20*q**3 if q<1 else -20
        fy[n][b:]=t
        for f in range(b,min(b+6,N+60)): fp[n][f]=-20*(1-(f-b)/6)
        for f in range(max(0,a-7),a): fp[n][f]=max(fp[n][f],38*0+22*((f-a+7)/7)**2)
        fp[n][a:a+4]=np.maximum(fp[n][a:a+4],22)
    from scipy.ndimage import gaussian_filter1d as gf
    hy=gf((fy['L']+fy['R'])/2,7,mode='nearest')+.02; sw=gf((fy['L']-fy['R']),3,mode='nearest'); mv=np.clip(gf(np.gradient(hy),6)/.036,0,1); hz=gf(.945-.028*np.abs(sw)/.7*1.1,2); side=gf(np.where(fz['L']>fz['R']+.001,-1.,np.where(fz['R']>fz['L']+.001,1.,0)),5)*.022
    for f in range(N+1):
        A={}; 
        for n,sg in(('L',1),('R',-1)):
            p=fp[n][f]; back=max(0,p)/57.3; A[n]=(sg*.088,-(fy[n][f]-hy[f]),.085+fz[n][f]+.125*math.sin(back)*.9); 
            if back: A[n]=(A[n][0],A[n][1]-.06*(1-math.cos(back))-.02*back,A[n][2])
        k=sw[f]/.7; pose(fig,f,(side[f],0,hz[f]),hiprot=2+3*mv[f],chest=2+2*mv[f],neck=3-6*dawn(f)*.5,head=9-14*dawn(f),ank=A,foot=(fp['L'][f],fp['R'][f]),arm={'L':(0-23*k*mv[f],12+8*mv[f]-9*k*mv[f]),'R':(0+23*k*mv[f],12+8*mv[f]+9*k*mv[f])},breathe=.007*math.sin(f/16),knee_out=.05)
        put(fig,'location',(0,float(hy[f]),.015),f)
    H=lambda f:float(hy[f])
    def cam(f,back,x,z,lx,ahead,lz,lens,fs,why): return dict(f=f,pos=(x,H(f)-back,z),look=(lx,H(f)+ahead,lz),lens=lens,fstop=fs,focus=(0,H(f),1.1),why=why)
    camera([cam(0,3.5,.55,.55,0,1.2,1.42,34,4,'low, close, behind: we stand where they stand'),cam(95,3.3,.5,.55,0,1.2,1.42,34,4,'they have not moved yet'),cam(175,3.7,.35,.60,0,1.8,1.40,33,5.6,'tracking begins with the first real steps'),cam(230,3.9,.2,.70,.05,2,1.36,33,5.6,'tracking: training shoes, then the desk'),
            cam(310,4.2,.1,1.0,0,2.5,1.45,33,8,'tracking: the lantern'),cam(400,6.4,0,3.1,0,5,1.7,32,11,'crane up: the path ahead is long, and open'),cam(480,8.0,0,4.3,0,8,1.9,32,11,'wide, full light')],R)
    run('s5')
