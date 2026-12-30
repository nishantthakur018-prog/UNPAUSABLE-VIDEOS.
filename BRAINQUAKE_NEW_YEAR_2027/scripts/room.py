"""Scenes 1, 2 and 6 share one room: a pool of light, the stranger, the empty chair.  usage: room.py s1|s2|s6 [--frames a:b] [--save]"""
import sys; SC=sys.argv.pop(1)
from bqlib import *
N={'s1':165,'s2':330,'s6':465}[SC]           # story length + 15 f handle for the cross-dissolves
s=setup(SC,N,8); world((0,0,0),0); R=(0,N)
# ---- set
fl=mat('polished concrete',(.046,.051,.064),.34,bump=.10,bscale=3.2,var=.13,detail=3); box('floor',(40,40,.1),(0,0,-.05),fl,0)
LZ=3.75; black=mat('lamp metal',(.012,.013,.017),.35,1); inner=emis('lamp glow',(1,.78,.50),4.5)
rod('cord',(0,0,LZ+.3),(0,0,14),.009,black)
lathe('shade',[(.045,.34),(.06,.30),(.075,.24),(.30,.0),(.305,-.02),(.295,-.02),(.07,.21),(0,.21)],black,64,(0,0,LZ))
bulb=ball('bulb',.085,(0,0,LZ+.03),inner); disc=lathe('diffuser',[(0,0),(.285,0)],inner,64,(0,0,LZ-.012),flat=True); disc.visible_shadow=False; bulb.visible_shadow=False
beam=beam_mat('beam',(1,.86,.68),.105,1.5,3.2); bm=lathe('beam',[(1.75,0),(.29,1)],beam,96,(0,0,0),flat=True); bm.scale=(1,1,LZ-.03); bm.visible_shadow=False; bm.visible_glossy=False
bm2=lathe('beam core',[(1.05,0),(.24,1)],beam,96,(0,0,0),flat=True); bm2.scale=(1,1,LZ-.03); bm2.visible_shadow=False; bm2.visible_glossy=False
key=light('SPOT','key',(0,0,LZ-.03),900,(1,.84,.64),.24,(0,0,0),angle=58,blend=.55)
bm['beam']=bm2['beam']=1; rim=light('AREA','cool rim',(-.6,4.6,2.7),130,(.38,.72,1),(3.4,1.4),(0,0,.9)); rim.visible_glossy=False; fill=light('AREA','cool fill',(-3.5,-4.5,2.4),9,(.40,.62,1),3,(0,0,.9))
# ---- cast
if SC!='s1':
    wood=mat('walnut',(.115,.048,.020),.38,bump=.12,bscale=30,var=.08,coat=.2); seat=mat('seat',(.055,.026,.016),.55,bump=.1,bscale=60)
    chair('chair stranger',(.98,0,0),math.radians(-90),wood,seat); chair('chair empty',(-.98,0,0),math.radians(90),wood,seat)
    m=figure_mats(); fig=figure('Stranger',m['cloth'],m['trouser'],m['skin'],m['hair'],m['shoe'],m['face']); fig.location=(.98,0,0); fig.rotation_euler=(0,0,math.radians(-90))
    fc=(.98-.10,0,1.27)                               # seated face
if SC=='s1':
    up=curve({0:0,8:.004,40:.10,75:.35,110:.72,150:1.15,165:1.9})
    bake_input(inner,'E',1,lambda f:16*up(f)+.6*min(1,f/6),R); bake_input(beam,'STR',1,lambda f:.115*up(f),R); bake(key.data,'energy',lambda f:820*up(f),R,step=2); bake(rim.data,'energy',lambda f:40*up(f),R,step=2); bake(fill.data,'energy',lambda f:6*up(f),R,step=2)
    camera([dict(f=0,pos=(0,-15,3.45),look=(0,0,3.72),lens=50,fstop=16,why='black frame; the lamp is one tiny point dead centre'),
            dict(f=60,pos=(0,-12.6,3.1),look=(0,0,3.2),lens=50,fstop=16,why='almost imperceptible creep forward under ANOTHER YEAR'),
            dict(f=150,pos=(0,-6.7,1.65),look=(0,0,1.75),lens=42,fstop=16,why='the pool of light is revealed, still empty')],R)
if SC=='s2':
    ya=curve({0:0,75:0,110:0,150:-7,200:-7,245:0}); hd=curve({0:15,90:15,150:4,330:3})
    for f in range(0,N+1): sit_pose(fig,f,lean=5,head=hd(f)-2,yaw=ya(f),breathe=.010*math.sin(2*math.pi*f/108))
    warm=curve({0:0,285:0,330:1})
    bake(key.data,'energy',lambda f:900+900*warm(f),R,step=3); bake(key.data,'color',lambda f:(1,.84-.22*warm(f),.64-.42*warm(f)),R,step=3); bake_input(beam,'STR',1,lambda f:.105+.35*warm(f),R)
    camera([dict(f=0,pos=(.20,-6.5,1.60),look=(.05,0,1.62),lens=42,fstop=8,focus=(.9,0,1.1),why='wide establishing: one pool of light in a dark room'),
            dict(f=60,pos=(.70,-5.3,1.45),look=(.62,0,1.42),lens=43,fstop=5.6,focus=fc,why='slow dolly: the stranger draws us in'),
            dict(f=135,pos=(.30,-4.9,1.35),look=(.08,0,1.26),lens=43,fstop=4,focus=fc,why='composition shifts left and reveals the empty chair'),
            dict(f=210,pos=(-1.75,-2.75,1.42),look=(.22,0,1.12),lens=40,fstop=3.2,focus=fc,why='move round to the empty side: towards the viewer\'s own seat'),
            dict(f=270,pos=(-2.12,-1.12,1.42),look=(.30,0,1.10),lens=40,fstop=3.2,focus=fc,why='push-in on the stranger, seen past the empty chair'),
            dict(f=330,pos=(-2.06,-1.06,1.42),look=(.31,0,1.10),lens=40,fstop=3.2,focus=fc,why='hold on both chairs: WILL YOU BE PROUD?')],R)
if SC=='s6':
    up=curve({0:0,75:0,150:1,465:1}); g=curve({0:0,75:.05,170:.45,300:.75,465:1.25})
    for f in range(0,N+1): sit_pose(fig,f,lean=5,head=6-5*g(f)/1.25,yaw=0,breathe=.010*math.sin(2*math.pi*f/108),up=up(f))
    bake(key.data,'energy',lambda f:900+330*g(f),R,step=3); bake(key.data,'color',lambda f:(1,.84-.03*g(f),.64-.08*g(f)),R,step=3); bake(fill.data,'energy',lambda f:9+46*g(f),R,step=3); bake(rim.data,'energy',lambda f:130+120*g(f),R,step=3); bake_input(beam,'STR',1,lambda f:.105+.075*g(f),R)
    glow=light('AREA','chair light',(-1.0,0,3.1),0,(1,.80,.52),.5,(-.98,0,.45)); bake(glow.data,'energy',lambda f:75*max(0,g(f)-.6),R,step=3)
    camera([dict(f=0,pos=(.1,-6.5,1.60),look=(0,0,1.62),lens=42,fstop=8,focus=(0,0,1),why='same wide as scene 2: we are back in the room'),
            dict(f=75,pos=(.08,-4.9,1.30),look=(.03,0,1.40),lens=42,fstop=6,focus=(.5,0,1.1),why='slow push as the stranger starts to move'),
            dict(f=150,pos=(-.30,-4.25,.98),look=(.03,0,1.36),lens=41,fstop=5,focus=(.7,0,1.4),why='camera sinks while the stranger stands: they gain stature'),
            dict(f=210,pos=(-.5,-4.05,.93),look=(.03,0,1.36),lens=40,fstop=5,focus=(.7,0,1.4),why='settle for WHO WILL YOU BE?'),
            dict(f=300,pos=(-.75,-3.8,1.0),look=(-.40,0,1.20),lens=40,fstop=5,focus=(-.5,0,1.0),why='attention moves from the stranger to the empty chair'),
            dict(f=465,pos=(-1.42,-2.70,1.08),look=(-1.28,0,1.0),lens=38,fstop=4.5,focus=(-.98,0,.6),why='end on the empty chair, lit and waiting for the viewer')],R)
run(SC)
