# ================= PART 4 : timeline =================
NF=672
# hook flash-forward 0-44 (doors open on the upside-down sea floor), then back in time: inner core 44-140,
# outer core 140-250, mantle 250-380, crust 380-444, sea floor 444-466, stop 466, doors 476-575, drop back 600-672
SPD=[(0,0),(44,.62),(250,.62),(272,.30),(362,.30),(382,.62),(436,.62),(462,.05),(466,0),(600,0),(640,.30),(672,.45)]
ZS=[0.]
for f in range(1,NF+40):ZS.append(ZS[-1]+KF(f,SPD))
CK=[(0,4000),(43,4000),(44,6290000),(140,5150000),(250,2890000),(380,35000),(444,6000),(466,4000),(600,4000),(640,4120),(672,4600)]
def depth(f):
    for (a,u),(b,v) in zip(CK,CK[1:]):
        if f<=b:return u+(v-u)*(f-a)/(b-a)
    return CK[-1][1]
for o in HP:o.hide_render=True
# keyframe the rock walls so they get motion blur
RF={'E3':(E3,250,-1.0),'E1':(E1,380,-1.0)}
for e,f0,z0 in RF.values():
    for f in range(0,NF+1):e.location=(0,0,z0+ZS[f]-ZS[f0]);e.keyframe_insert('location',index=2,frame=f)
# things lying on the ceiling since Part 3 (gravity points at the ceiling on this side)
def floaters(f):
    for o,p0,r0,h,sp,del_ in FLT:
        p=Vector(p0);r=Vector(r0)+Vector(sp)*2.0
        p.x+=.05*sp[0];p.y+=.05*sp[1];p.z=2.333-(p0.z)*.6
        if 462<=f<474:p.z-=.03*h*exp(-(f-462)/3)*abs(sin((f-462)*1.3))   # the stop jolts them
        if f>=604:g=f-604;p.z-=min(1.2,.00025*g*g*h)                    # falling back in: weightless again
        o.location=p;o.rotation_euler=r
def doors(f):
    if f<44:d=lerp(.30,.46,ss(0,40,f))
    elif f<476:d=0
    elif f<578:d=.46*ss(476,520,f)
    else:d=.46*(1-ss(578,598,f))
    for o in DOORS:
        p=DOOR0[o.name];s=1 if p.x>0 else -1;o.location=(p.x+s*d,p.y+.04*min(1,d/.05),p.z)
def setf(f):
    sp=KF(f,SPD);S.render.use_motion_blur=sp>.05;S.frame_set(f);d=depth(f);km=d>=99999
    show('-'+str(int(d/1000) if km else int(d)));UM.hide_render=km;UK.hide_render=not km
    sea=f<44 or f>=444;inner=44<=f<140;outer=140<=f<250;man=250<=f<380;crust=380<=f<444
    tr=ZS[f]
    BGL.hide_render=not outer;BGC.hide_render=not inner
    for tv in TRV:
        if hasattr(tv,'outputs'):tv.outputs[0].default_value=-tr*.42
        else:tv.default_value=f*.006
    for L_,show_ in((DROPS,outer),(CRYS,inner)):
        for o,z0,k in L_:
            o.hide_render=not show_
            if show_:o.location.z=(z0+tr*k)%PER-3
    for e,on in((E3,man),(E1,crust)):
        for o in e.children:o.hide_render=not(on and -7<e.matrix_world.translation.z+o.location.z<6.2)
    # the sea floor: slides in from below as we break through, hangs overhead, then slides away as we fall back in
    bz=BEDZ
    if 444<=f<466:bz=lerp(-3.2,BEDZ,ss(444,466,f)**.7)
    if f>=600:bz=BEDZ+(ZS[f]-ZS[600])
    BED.location=(0,0,bz)
    for o in BED.children:o.hide_render=not sea or bz>9
    for o,p,r in SN:
        o.hide_render=not sea
        if sea:
            vz=.004 if f<444 or 466<=f<600 else sp
            o.location=(p.x+.03*sin(f*.03+p.z),p.y,(p.z+f*.004+(ZS[f] if f>=444 else 0))%4.2-1.6);o.scale=(r,r,r*min(24,1+sp*60))
    for o,p,r,ph in BU:
        o.hide_render=not(sea and f<600)
        if not o.hide_render:o.location=(p.x+.02*sin(f*.25+ph*9),p.y,(p.z-f*(.016+.02*r/.022))%3.2-.4);o.scale=(r*(1+.12*sin(f*.7+ph*6)),)*2+(r*.8,)
    doors(f)
    # heat from outside
    ht=1.0 if f<250 and not sea else (lerp(.5,.08,ss(250,380,f)) if man else (.06 if crust else 0))
    for wd,es in HEAT:wd.outputs[0].default_value=.004+.075*ht**1.5;es.inputs[1].default_value=(0 if ht<.02 else 7.5*ht**1.6)
    # lights
    li=1.0
    for b in(44,140,250,380,444):
        if b<=f<b+8:li=.25 if (f-b)%2 else 1.0
    if 462<=f<470:li=.2 if f%2 else .9
    if 600<=f<612:li=.3 if f%2 else .8
    al.energy=li*20;lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.02+2.0*li
    hc=1+.12*sin(f*.21)+.07*sin(f*.53);fl_=(6 if f in(140,141,142,250,251) else 1)
    if inner or outer:gw.energy=(38 if inner else 30)*hc*fl_;gw.color=(1,.62,.30) if inner else (1,.34,.07)
    elif man:gw.energy=26*ht**2.2*hc*fl_;gw.color=(1,.34,.07)
    else:gw.energy=0
    fl.energy=(18 if not sea else 6)*li
    for x,(l,o) in zip((-.55,.55),SP):
        if sea:l.energy=700*li;l.color=(.70,.88,1);l.shadow_soft_size=.05;o.location=(x,.25,2.0);o.rotation_euler=(2.0,0,-x*.35)
        else:l.color=(.86,.96,1);l.energy=(60 if not(man or crust) else 150)*li;l.shadow_soft_size=.03;o.location=(x,.02,2.62);o.rotation_euler=(.42,0,-x*.55)
    sun.energy=0
    if sea:world((0,.001,.003),(.001,.010,.016),(0,.002,.005),0,.16,f)
    elif inner or outer:world((.02,.004,0),(.05,.012,0),(.02,.004,0),0,.05,f)
    else:world((0,.0003,.0008),(.0004,.003,.0045),(0,.0006,.0012),0,.05,f)
    floaters(f)
    # the button panel: the hidden -6,371 km button is lit until the cover slides back over it (as in Part 1's first frame)
    mv=1-ss(612,640,f);cov.location=(PX,PY-.012-.02*(1-ss(642,648,f)),1.06-.9*mv**2);cov.rotation_euler=(.6*mv,0,.9*mv)
    for c in cs:c.hide_render=f<646
    hb[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=6*(1-ss(630,640,f))
    for i,(e,b,t) in enumerate(BT):e.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
    # camera
    sh=.0025+.010*min(1,sp/.6)+sum(.03*exp(-(f-b)/4) for b in(44,140,250,380) if f>=b)+(.035*exp(-(f-462)/4) if f>=462 else 0)+(.02*exp(-(f-600)/4) if f>=600 else 0)
    j=Vector((.3*sin(f*.13)+.8*sin(f*1.9)*(sh>.005),.3*sin(f*1.1)*(sh>.005),cos(f*.17)+.6*cos(f*2.3)*(sh>.005)))*sh
    lens=17;dof=False
    if f<44:
        p=KF(f,[(0,(0,-1.55,1.02)),(44,(0,-1.32,1.06))]);t=KF(f,[(0,(0,.6,1.72)),(44,(0,.6,1.80))])
    elif f<466:
        p=KF(f,[(44,(0,-1.50,1.42)),(70,(.04,-1.40,1.38)),(100,(0,-1.30,1.40)),(140,(0,-1.70,1.42)),(200,(.06,-1.40,1.40)),(250,(0,-1.75,1.42)),(320,(-.06,-1.20,1.40)),(378,(0,-.95,1.40)),(380,(0,-1.70,1.42)),(440,(0,-1.25,1.40)),(466,(0,-1.55,1.30))])
        t=KF(f,[(44,(0,0,1.62)),(70,(0,0,1.95)),(100,(0,0,1.55)),(140,(0,0,1.40)),(250,(0,0,1.40)),(320,(.04,0,1.40)),(378,(0,0,1.38)),(380,(0,0,1.40)),(440,(0,0,1.40)),(466,(0,0,1.80))])
    elif f<600:
        p=KF(f,[(466,(0,-1.55,1.30)),(520,(0,-1.20,1.22)),(560,(0,-.80,1.25)),(578,(0,-.85,1.25)),(600,(.10,-1.30,1.38))])
        t=KF(f,[(466,(0,0,1.80)),(520,(0,1.0,2.10)),(560,(0,1.5,2.25)),(578,(0,1.5,2.25)),(600,(.30,0,1.45))])
    else:
        p=KF(f,[(600,(.10,-1.30,1.38)),(640,(.40,-.58,1.34)),(672,(.44,-.50,1.33))]);t=KF(f,[(600,(.30,0,1.45)),(640,(.625,0,1.31)),(672,(.625,0,1.30))])
        lens=lerp(17,26,ss(600,640,f));dof=f>=630;j*=lerp(1,.35,ss(600,640,f))
    p=Vector(p)+j;t=Vector(t)+j*.6;cam.location=p;q=(t-p).to_track_quat('-Z','Y').to_euler();q.rotate_axis('Z',j.x*.6);cam.rotation_euler=q;cd.lens=lens
    cd.dof.use_dof=dof
    if dof:cd.dof.focus_distance=(t-p).length*.90;cd.dof.aperture_fstop=lerp(8,1.6,ss(630,650,f))
    C.seed=f
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True)
    fr=[int(x) for x in sys.argv[2].split(',')] if ',' in sys.argv[2] else list(range(*[int(x) for x in sys.argv[2].split(':')]))
    for f in fr:
        fn=f'{out}/f{f:04d}.jpg'
        if os.path.exists(fn):continue
        t=time.time();setf(f);S.render.filepath=fn;bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t,1),flush=True)
