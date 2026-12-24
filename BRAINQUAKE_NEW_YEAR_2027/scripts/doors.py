"""Scene 4: three doors - BODY / MONEY / MIND."""
from bqlib import *
N=480; R=(0,N); s=setup('s4',N,8); DX=1.78; W,H=1.0,2.35
fl=mat('dark stone',(.030,.034,.045),.16,bump=.05,bscale=2.2,var=.08,detail=3); box('floor',(16,18,.1),(0,-4,-.05),fl,0)
wl=mat('plaster',(.040,.049,.070),.85,bump=.12,bscale=5,detail=3); T=.34
for x,w in((-DX/2,DX-W),(DX/2,DX-W),(-DX-W/2-3,6),(DX+W/2+3,6)): box('pier',(w,T,H),(x,T/2,H/2),wl,0)
box('lintel',(2*DX+W+12,T,7),(0,T/2,H+3.5),wl,0)
for i in range(-13,14): box('batten',(.035,.03,6.2),(i*.445,-.012,3.75+3.1),wl,.008)
COL=[(1,.55,.20),(.16,.78,.92),(.42,.26,1)]; X=[-DX,0,DX]; OPEN=[(108,150),(198,240),(288,330)]
steel=mat('gunmetal',(.055,.058,.066),.34,.9,bump=.04,bscale=30,var=.06); dkw=mat('oak dark',(.10,.052,.026),.45,bump=.12,bscale=24,var=.08); violetw=mat('painted violet',(.060,.040,.125),.42,bump=.05,bscale=30); navyp=mat('painted teal',(.018,.075,.095),.4,bump=.05,bscale=30); brass=mat('brass',(.65,.38,.13),.25,1)
black=mat('rubber',(.014,.015,.018),.55); chrome=mat('chrome',(.55,.56,.60),.16,1); white=mat('paper',(.72,.68,.60),.8); trim=mat('trim',(.02,.022,.028),.3,.7)
for i,x in enumerate(X):
    c=COL[i]; e=curve({OPEN[i][0]-6:0,OPEN[i][0]+34:1}); g=curve({0:0,OPEN[i][0]-40:0,OPEN[i][0]:.12,OPEN[i][1]:1,N:1})
    for sx in(-1,1): box('jamb',(.07,T+.08,H),(x+sx*W/2,T/2-.03,H/2),trim,.012)
    box('head',(W+.07,T+.08,.07),(x,T/2-.03,H+.035),trim,.012)
    # door leaf, hinged left, opens inwards
    h=empty('hinge%d'%i,(x-W/2+.04,T-.06,0)); dm=[steel,navyp,violetw][i]; bake(h,'rotation_euler',lambda f,o=OPEN[i],cv=curve({OPEN[i][0]:0,OPEN[i][0]+16:.22,OPEN[i][1]:1}):(0,0,math.radians(98)*cv(f)),R)
    box('leaf',(W-.09,.055,H-.05),(W/2-.045,0,H/2),dm,.006,parent=h)
    if i==0:
        for z in(.35,.95,1.55,2.05): box('rib',(W-.16,.03,.07),(W/2-.045,-.035,z),steel,.008,parent=h)
        rod('bar',(.16,-.085,1.02),(.75,-.085,1.02),.017,chrome,h)
    elif i==1:
        for a in range(2):
            for b in range(4): box('panel',(.33,.02,.44),(.255+a*.40,-.034,.38+b*.53),navyp,.012,parent=h)
        rod('pull',(.84,-.08,.9),(.84,-.08,1.3),.013,brass,h)
    else:
        for a in range(2): box('panel',(.33,.02,1.9),(.255+a*.40,-.034,1.2),violetw,.014,parent=h)
        ball('knob',.034,(.84,-.075,1.05),brass,h)
    # interior shell
    in_=mat('room%d'%i,[(.30,.20,.13),(.13,.22,.27),(.17,.13,.30)][i],.85,bump=.05,bscale=8); rw=DX-.03; y0,y1=T,3.5; cy=(y0+y1)/2; 
    box('rw',(.02,y1-y0,2.8),(x-rw/2,cy,1.4),in_,0); box('rw',(.02,y1-y0,2.8),(x+rw/2,cy,1.4),in_,0); box('rb',(rw,.02,2.8),(x,y1,1.4),in_,0); box('rf',(rw,y1-y0,.02),(x,cy,.005),in_,0); box('rc',(rw,y1-y0,.02),(x,cy,2.8),in_,0)
    L1=light('AREA','spill%d'%i,(x,2.4,2.45),0,c,(1.1,.8),(x,-1.4,0)); L2=light('AREA','inner%d'%i,(x,.75,2.55),0,tuple(.5+.5*q for q in c),(1.0,.5),(x,3.0,.7))
    bake(L1.data,'energy',lambda f,g=g:215*g(f),R,step=2); bake(L2.data,'energy',lambda f,g=g:48*g(f),R,step=2)
    # threshold glow line before the door opens
    em=emis('threshold%d'%i,c,0); box('gap',(W-.12,.02,.012),(x,T-.10,.012),em,0); bake_input(em,'E',1,lambda f,o=OPEN[i]:16*min(1,max(0,(f-20)/50)),R)
    tm=emis('label%d'%i,ICE,0); lab=text3d(['BODY','MONEY','MIND'][i],.36,(x,-.05,2.76),tm,extrude=.018); fo=curve({0:0,OPEN[i][0]-12:0,OPEN[i][0]+16:1}); dim=lambda f,o=OPEN[i],fo=fo:1.25*fo(f)*(1-.55*min(1,max(0,(f-o[1]-40)/30))+.55*min(1,max(0,(f-370)/30)))
    bake_input(tm,'E',1,dim,R); lw=light('AREA','labelwash%d'%i,(x,-.35,2.76),0,ICE,(1.0,.2),(x,0,2.76)); bake(lw.data,'energy',lambda f,d=dim:3.2*d(f),R,step=2)
    bake(lab.data,'space_character',lambda f,o=OPEN[i]:1.25-.2*(1-(1-min(1,max(0,(f-o[0]+12)/55)))**3),R)
# BODY: bag, kettlebells, barbell, bench
x=X[0]; y=2.35
lathe('bag',[(0,.78),(.13,.79),(.17,.84),(.175,1.75),(.16,1.83),(0,1.85)],mat('leather',(.16,.035,.018),.42,bump=.2,bscale=30),48,(x+.36,y+.25,0))
for a in range(3): rod('chain',(x+.36+.13*math.cos(a*2.1),y+.25+.13*math.sin(a*2.1),1.83),(x+.36,y+.25,2.3),.007,chrome)
rod('chain',(x+.36,y+.25,2.3),(x+.36,y+.25,2.8),.011,chrome)
for zz in(.225,): 
    rod('barbell',(x-.84,y+.75,zz),(x+.84,y+.75,zz),.014,chrome)
    for sx in(-1,1):
        for k,(r_,w_) in enumerate(((.225,.045),(.225,.045),(.16,.035))): cyl('plate',r_,w_,(x+sx*(.46+k*.055),y+.75,zz),black,(0,math.pi/2,0),bev=.012,seg=56)
def kettle(px,py,r):
    ball('kb',r,(px,py,r*.95),black); torus('kh',r*.62,r*.16,(px,py,r*2.0),steel,(math.pi/2,0,.4))
kettle(x-.35,1.55,.125); kettle(x-.08,1.35,.10); kettle(x-.55,1.95,.14)
box('bench',(.30,1.0,.09),(x-.42,y+.15,.45),black,.035,seg=4); [box('bl',(.05,.05,.42),(x-.42,y+.15+d,.21),steel) for d in(-.38,.38)]
# MONEY: a place where skills are built - desk, laptop with rising line, sketches, plant, chair
x=X[1]; y=2.75
box('desk',(1.35,.62,.045),(x,y,.74),dkw,.01); [rod('dl',(x+a,y+b,0),(x+a*.96,y+b*.96,.73),.016,steel) for a in(-.6,.6) for b in(-.25,.25)]
sc=D.images.new('chart',512,320); a=np.zeros((320,512,4),np.float32); a[...]=(.012,.035,.055,1)
for gy in range(40,320,56): a[gy:gy+2]=(.03,.09,.12,1)
px=np.arange(30,482); base=55+190*((px-30)/452)**1.7+12*np.sin(px/21)*(1-(px-30)/700)
for q,b in zip(px,base): a[20:int(b),q]=(.02,.13,.17,1); a[int(b)-4:int(b)+5,q]=(.35,1,1,1)
sc.pixels=a.ravel().tolist(); sc.pack(); sm=D.materials.new('screen'); sm.use_nodes=True; t=sm.node_tree; t.nodes.clear(); im=t.nodes.new('ShaderNodeTexImage'); im.image=sc; em=t.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value=2.2; ou=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(im.outputs[0],em.inputs[0]); t.links.new(em.outputs[0],ou.inputs[0]); sm.cycles.emission_sampling='NONE'
box('monitor',(.80,.035,.50),(x,y+.14,1.14),black,.012); box('stand',(.05,.04,.2),(x,y+.16,.85),black); box('foot',(.26,.18,.012),(x,y+.14,.77),black)
q=mesh('screen',[(x-.385,y+.119,.905),(x+.385,y+.119,.905),(x+.385,y+.119,1.375),(x-.385,y+.119,1.375)],[(0,1,2,3)],sm); uv=q.data.uv_layers.new(); [setattr(uv.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]
box('keys',(.42,.14,.015),(x-.05,y-.14,.772),mat('keys',(.3,.32,.35),.5),.005); box('notebook',(.2,.27,.022),(x+.42,y-.1,.775),mat('note',(.75,.33,.08),.6),.004,(0,0,.2)); box('nb2',(.19,.26,.02),(x+.41,y-.09,.796),white,.003,(0,0,.32))
cyl('mug',.042,.1,(x-.46,y-.1,.812),white); 
for k,(a,b,w_,h_) in enumerate(((-.52,1.98,.26,.34),(-.18,2.06,.3,.22),(.2,2.0,.24,.32),(.52,2.08,.28,.24),(-.14,1.74,.24,.18),(.55,1.72,.2,.26))): box('sketch',(w_,.006,h_),(x+a,3.48,b),white,0,(0,(k%3-1)*.035,0))
for k in range(9):
    an=k*2.4; rod('stem',(x+.68,2.15,.42),(x+.68+.17*math.cos(an),2.15+.17*math.sin(an),.85+.05*(k%4)),.006,mat('leafst%d'%k,(.05,.16,.06),.6)); ball('leaf',.085,(x+.68+.19*math.cos(an),2.15+.19*math.sin(an),.90+.05*(k%4)),mat('leaf%d'%k,(.035,.15,.06),.5),scale=(1,.55,1.3),seg=12)
cyl('pot',.13,.4,(x+.68,2.15,.2),white,r2=.16,bev=.01); r=chair('desk chair',(x-.05,2.12,0),math.radians(192),dkw,black)
# MIND: bookshelves, reading chair, open book, lamp
x=X[2]; rd=np.random.RandomState(11); cols=[(.35,.07,.05),(.05,.12,.28),(.42,.27,.08),(.09,.20,.14),(.28,.24,.36),(.55,.50,.40),(.14,.07,.26)]; bk=[mat('book%d'%i,c,.65) for i,c in enumerate(cols)]
for z in np.arange(.08,2.7,.37): box('shelf',(DX-.1,.28,.025),(x,3.33,z),dkw,.003)
for sx in(-1,1): box('side',(.03,.28,2.7),(x+sx*(DX/2-.055),3.33,1.35),dkw,.003)
for z in np.arange(.08,2.4,.37):
    p=x-DX/2+.09
    while p<x+DX/2-.10:
        w_=rd.uniform(.022,.055); hh=rd.uniform(.2,.31)
        if rd.rand()<.06: p+=rd.uniform(.05,.14); continue
        box('bk',(w_*.94,rd.uniform(.17,.23),hh),(p+w_/2,3.30,z+.0125+hh/2),bk[rd.randint(7)],.003,seg=1); p+=w_
box('ped',(.42,.36,.05),(x-.18,2.25,.98),dkw,.01); rod('pedp',(x-.18,2.25,0),(x-.18,2.25,.97),.03,dkw); cyl('pedb',.19,.03,(x-.18,2.25,.015),dkw)
def openbook(px,py,pz,sc=1,tilt=.45,parent=None):
    r=empty('openbook',(px,py,pz),(tilt,0,0),parent); v=[];f=[];n=12
    for k in range(-n,n+1):
        u=k/n; zz=.045*math.sin(math.pi*min(1,abs(u)*1.0))**.7*(1-abs(u)*.5)+.004
        for yy in(-.13,.13): v.append((u*.19*sc,yy*sc,zz*sc))
    f=[(2*k,2*k+2,2*k+3,2*k+1) for k in range(2*n)]; mesh('pages',v,f,white,True,r); box('cover',(.40*sc,.275*sc,.008),(0,0,-.002),bk[0],.002,parent=r)
    for sx in(-1,1):
        for l in range(9): box('line',(.12*sc,.004*sc,.001),(sx*.1*sc,(.095-l*.023)*sc,.0465*sc+.0),black,0,parent=r) if False else None
    return r
openbook(x-.18,2.23,1.03,1.05,.5)
ball('globe',.15,(x+.50,2.55,1.02),mat('globe',(.05,.12,.28),.35,coat=.4)); torus('gring',.175,.008,(x+.50,2.55,1.02),brass,(1.2,.3,0)); rod('gst',(x+.5,2.55,0),(x+.5,2.55,.85),.022,brass); cyl('gb',.15,.03,(x+.5,2.55,.015),brass)
light('AREA','hall key',(0,-4.0,6.2),240,(.42,.58,1),(5,2),(0,0,1.6)); light('AREA','hall front',(0,-7,2.0),34,(.40,.52,.9),(5,2),(0,0,1.2)).visible_glossy=False
S4=[dict(f=0,pos=(0,-6.1,1.45),look=(0,0,1.95),lens=36,fstop=11,why='wide and symmetrical: three equal options'),
    dict(f=60,pos=(0,-5.2,1.45),look=(0,0,1.90),lens=36,fstop=11,why='slow dolly towards the doors'),
    dict(f=132,pos=(X[0]+.10,-2.75,1.45),look=(X[0],1,1.62),lens=35,fstop=5.6,focus=(X[0],1.6,1.2),why='BODY takes the frame'),
    dict(f=172,pos=(X[0]+.05,-2.5,1.45),look=(X[0],1,1.62),lens=35,fstop=5.6,focus=(X[0],2,1.2),why='let the room be read'),
    dict(f=222,pos=(X[1]+.02,-2.6,1.45),look=(X[1],1,1.62),lens=35,fstop=5.6,focus=(X[1],2.2,1.2),why='lateral move: MONEY'),
    dict(f=262,pos=(X[1],-2.42,1.45),look=(X[1],1,1.62),lens=35,fstop=5.6,focus=(X[1],2.4,1.2),why='let the room be read'),
    dict(f=312,pos=(X[2]-.06,-2.6,1.45),look=(X[2],1,1.62),lens=35,fstop=5.6,focus=(X[2],2.2,1.2),why='lateral move: MIND'),
    dict(f=350,pos=(X[2]-.05,-2.42,1.45),look=(X[2],1,1.62),lens=35,fstop=5.6,focus=(X[2],2.2,1.2),why='let the room be read'),
    dict(f=425,pos=(0,-5.35,1.45),look=(0,0,1.85),lens=36,fstop=11,why='back to all three, now open: pick one to start with'),
    dict(f=480,pos=(0,-5.0,1.45),look=(0,0,1.85),lens=36,fstop=11,why='hold')]
camera(S4,R); run('s4')
