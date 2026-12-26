"""The film. film.py <cache> <plates> <walk> <out> <width> stills t1,t2,.. | seq a b step(frames)"""
import sys,os,numpy as np,cv2;from numpy import cos,sin,exp,pi;from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import space;from space import Space
cv2.setNumThreads(1);CA,PL,WK,OUT,W=sys.argv[1:5]+[int(sys.argv[5])];FPS=30;END=63.0
s=Space(CA,W);H=s.H;k=s.k;F=lambda n,z:ImageFont.truetype(f'assets/fonts/{n}.ttf',max(6,int(z*k)))
CY,WHT,AMB,VIO=(53,217,232),(237,244,250),(255,181,71),(134,103,255);lin=lambda c:(np.array(c,'f4')/255)**2.2
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,q:a+(b-a)*q
VAN=2.5;ARR=16.6;GONE0,GONE1=20.2,22.52
# ---- photographed places
def rd(f):
    import OpenImageIO as oi
    g=oi.ImageInput.open(f);ch,px,i=[],[],0
    while g.seek_subimage(i,0):sp=g.spec();ch+=list(sp.channelnames);px.append(np.array(g.read_image(format='float')).reshape(sp.height,sp.width,-1));i+=1
    px=np.concatenate(px,2);q=lambda n:px[...,[j for j,c in enumerate(ch) if n in c][0]];return np.stack([q('Combined.'+c) for c in 'RGBA'],2),q('Mist')
PC={}
def plate(n):
    if n not in PC:
        a,m=rd(f'{PL}/{n}.exr');z=(int(W*1.1),int(H*1.1));PC[n]=(cv2.resize(a,z,interpolation=cv2.INTER_AREA).astype('f4'),cv2.resize(m,z,interpolation=cv2.INTER_AREA).astype('f4'))
    return PC[n]
def warp(a,z=1.,dx=0,dy=0,cx=.5,cy=.5,dep=None,push=0):
    """camera: zoom z, shift, and a real push where near things grow more (dep 0 near .. 1 far)"""
    h,w=a.shape[:2];X,Y=(s.X/W-.5)/1.1,(s.Y/H-.5)/1.1;ax,ay=(cx-.5)/1.1,(cy-.5)/1.1;U=(X-ax)/z+ax+dx;V=(Y-ay)/z+ay+dy
    if dep is not None and push:
        d=cv2.remap(cv2.GaussianBlur(dep,(0,0),3*k),((U+.5)*w).astype('f4'),((V+.5)*h).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);q=1/(1+push*np.exp(-d*9));U=(U-ax)*q+ax;V=(V-ay)*q+ay
    return cv2.remap(a,((U+.5)*w).astype('f4'),((V+.5)*h).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def clouds(hy,t,sc=1.,seed=0.):
    y=np.clip((hy*H-s.Y)/H,.012,1);u=(s.X/W-.5)*.055/y*sc+seed;v=.30+.035/y*sc;return np.clip(s.look(s.cloud,u*.5+t*.0006,np.clip(v,0,.75))*1.7-.35,0,1)*np.clip(y*9,0,1)
def night(q,hy):
    """stars fade in as the eye gets used to the dark"""
    y=np.clip((hy*H-s.Y)/H,0,1);band=np.exp(-((s.X/W-.5)*.8+(s.Y/H-.28)*1.0)**2/.035);n=s.look(s.cloud,s.X/W*.3+.2,s.Y/H*.35+.2);mw=(band*(.25+.9*n))[...,None]*np.array([.020,.022,.034],'f4');return (s.stars*1.25+mw)*(np.clip(y*5,.15,1)[...,None])*q+np.array([.0016,.0026,.0055],'f4')
def disc(im,cx,cy,R,hole,g=1.,col=(9,5.6,2.3)):
    """the Sun in our sky; hole 0..1: its last light ends in the middle first"""
    d=np.hypot(s.X-cx*W,s.Y-cy*H)/(R*k);cov=np.clip((1-d)*R*k+.5,0,1);dep=1-np.sqrt(np.clip(1-d*d,0,1));w=max(.02,3/(R*k));on=np.clip((dep-hole*1.02)/w+.5,0,1) if hole>0 else 1.;left=1-hole**1.0;limb=(.55+.45*np.sqrt(np.clip(1-d*d,0,1)));sol=(cov*on*limb)[...,None]*np.array(col,'f4')
    gl=(exp(-np.clip(d-1,0,None)*.9)*.9*(d>=1)+.0)*left+exp(-d*.16)*.42*left;return im*(1-(cov*on)[...,None])+sol+(gl*g)[...,None]*np.array([1.5,.80,.32],'f4')
PF=None
def cars(im,t,day,p):
    """traffic on the avenue: camera of city.py, same lens"""
    a=np.radians(-9.5);f=30/36*W/1.0*1.;z,dx,dy,cx,cy=p;lay=np.zeros((H,W,3),'f4');dk=np.zeros((H,W),'f4')
    for i in range(46):
        out=i%2;sp=(9 if out else -10)*(1+.12*sin(i*7.));x=(2.0 if i%4<2 else 5.6)*(1 if out else -1);y=(i*37.7+sp*t)%860+14
        for sx in(-.62,.62):
            X,Yw,Z=x+sx-2.5,y+34,.75-62;yy=Yw*cos(a)+Z*sin(a);zz=-Yw*sin(a)+Z*cos(a);yy=Yw*cos(-a)-Z*sin(-a);px=X/yy*f;py=-(Yw*sin(-a)+Z*cos(-a))/yy*f
            px=(px/1.0/W);py=(py/H);px=(px-(cx-.5))*z+(cx-.5)-dx*1.1*z+.5-.012;py=(py-(cy-.5))*z+(cy-.5)-dy*1.1*z+.5
            if not(0<px<1 and 0<py<1):continue
            r=f/yy;c=(np.array([1.8,.10,.05]) if out else np.array([2.2,1.9,1.4]));P=(int(px*W*16),int(py*H*16))
            if sx<0:q=int(r*.95),int(r*.55);u,v=int(px*W+.62*r),int(py*H);cv2.rectangle(dk,(u-q[0],v-int(q[1]*2.1)),(u+q[0],v+q[1]),1.,-1)
            cv2.circle(lay,P,int(max(.55*k,r*.16)*16),tuple(map(float,c)),-1,cv2.LINE_AA,4)
    dk=cv2.GaussianBlur(dk,(0,0),max(.4,.8*k))*.72;im=im*(1-dk[...,None]);g=mix(1.,.35,day);return im+(lay*2.0+cv2.GaussianBlur(lay,(0,0),6*k)*1.6)*g
SKYH=.4345
def avenue(t,li,z=1.,dx=0,dy=0,push=0,adapt=0,sun=(.500,.348)):
    """li = how much of the Sun's light is left. Sun, sky and city lights were photographed apart, so the dark is a real loss of light."""
    p=(z,dx,dy,.5,SKYH);w=lambda n:warp(plate('city/'+n)[0],z,dx,dy,.5,SKYH,plate('city/sun')[1],push);A=w('sun');B=w('sky');L=w('lights');al=np.clip(A[...,3:],0,1);m=warp(plate('city/sun')[1],z,dx,dy,.5,SKYH,plate('city/sun')[1],push)
    hy=.5+((SKYH-.5)-dy*1.1)*1.0;y=np.clip((hy*H-s.Y)/H,0,1);sx=.5+(sun[0]-.5)*z-dx*1.1*z;sy=SKYH+(sun[1]-SKYH)*z-dy*1.1*z
    g=ss(0,.42,y)[...,None];sky=mix(np.array([1.05,.60,.27],'f4'),np.array([.16,.30,.58],'f4'),g**.75);c=clouds(hy,t,1.3)[...,None];near=exp(-np.hypot(s.X/W-sx,(s.Y/H-sy)*1.78)*2.2)[...,None];sky=sky*(1-.65*c)+c*.8*mix(np.array([.55,.42,.42],'f4'),np.array([1.7,.95,.45],'f4'),near)
    im=sky*li
    if li>0:im=disc(im,sx,sy,30*z,1-li if li<1 else 0,1.)
    im=im+night(adapt,hy)*(1-li)+(exp(-y*13)*(1-li)*.030)[...,None]*np.array([1,.62,.30],'f4')*(.4+.6*adapt)
    gnd=A[...,:3]*.62*li+B[...,:3]*np.array([.95,.90,.95],'f4')*.80*li+L[...,:3]*mix(.05,.95+.35*adapt,(1-li)**1.4)+B[...,:3]*.010*(1-li)
    gnd=cars(gnd,t,li,p);fog=(1-exp(-np.clip(m,0,1)*3.0))[...,None]*.80;hz=(np.array([1.0,.60,.30],'f4')*.9*near+np.array([.42,.36,.38],'f4')*.6)*li+np.array([.010,.0085,.0085],'f4')*(1-li);gnd=gnd*(1-fog)+hz*fog;im=im*(1-al)+gnd*al
    return im
def tele(t,li):
    w=lambda n:warp(plate('city/tele_'+n)[0],1.+.02*(t-GONE0)*.3,0,0,.5,.45);A,B,L=w('sun'),w('sky'),w('lights');al=np.clip(A[...,3:],0,1);y=np.clip(1-s.Y/H,0,1);c=clouds(.98,t,.35,.13)[...,None];d=np.hypot(s.X/W-.5,(s.Y/H-.40)*1.78)
    sky=mix(np.array([.80,.27,.06],'f4'),np.array([.20,.085,.055],'f4'),ss(.12,1.0,d)[...,None]);c2=clouds(.86,t,.30,.13)[...,None];sky=sky*(1-.45*c2)+c2*np.array([.42,.12,.03],'f4')*exp(-d*1.6)[...,None];im=disc(sky*li*.80,.5,.40,235,1-li,.30,(4.2,1.75,.42));im=im+night(0,.9)*(1-li);q=(1-exp(-2.2*np.clip(plate('city/tele_sun')[1].mean(),0,1)))
    mm=warp(plate('city/tele_sun')[1],1.,0,0,.5,.45);fg=(1-exp(-np.clip(mm,0,1)*1.6))[...,None];gnd=(A[...,:3]*.10+B[...,:3]*.10)*li+L[...,:3]*mix(.12,.8,1-li);gnd=gnd*(1-fg*.6)+np.array([.42,.14,.04],'f4')*fg*.62*li;return im*(1-al)+gnd*al
def valley(t,mode,snow=0.,z=1.,dx=0,push=0,man=0):
    """mode day | dark. dark = starlight only, lifted like a long exposure"""
    P=lambda n:warp(plate('valley/'+n)[0],z,dx,0,.5,.5,plate('valley/sun')[1],push);hy=.505;A=P('sun') if mode=='day' else P('night');al=np.clip(A[...,3:],0,1);m=warp(plate('valley/sun')[1],z,dx,0,.5,.5,plate('valley/sun')[1],push);y=np.clip((hy*H-s.Y)/H,0,1)
    if mode=='day':
        sky=mix(np.array([.75,.80,.88],'f4'),np.array([.13,.30,.66],'f4'),ss(0,.4,y)[...,None]);c=clouds(hy,t,1.6,.31)[...,None];im=sky*(1-c)+c*np.array([1.5,1.42,1.32],'f4');gnd=A[...,:3]*1.0+P('sky')[...,:3]*.75;fog=(1-exp(-np.clip(m,0,1)*1.5))[...,None]*.55;gnd=gnd*(1-fog)+np.array([.50,.60,.74],'f4')*fog
    else:
        im=night(1.5,hy)+(exp(-y*7)*.012)[...,None]*np.array([.4,.7,1.],'f4');gnd=A[...,:3]*4.6
        if snow>0:
            sn=P('snow')[...,:3]*2.9;n=s.look(s.cloud,s.X/W*.22+.1,s.Y/H*.30+.1);lake=ss(.505,.52,s.Y/H);q=np.clip((snow*1.5-n*(1+.9*lake)-.42*lake)/.30,0,1)[...,None] if snow<1 else 1.;gnd=gnd*(1-q)+sn*q
        fog=(1-exp(-np.clip(m,0,1)*2))[...,None]*.35;gnd=gnd*(1-fog)+np.array([.012,.022,.040],'f4')*fog
    im=im*(1-al)+gnd*al
    if mode!='day' and snow>0:                                   # slow snowfall
        lay=np.zeros((H,W),'f4');r=np.random.default_rng(5)
        for i in range(260):
            a,b,q=r.random(3);sz=.5+2.2*q**3;x=(a+.02*sin(t*.8+i)+t*.012*sz)%1;yy=(b+t*(.03+.05*sz))%1;cv2.circle(lay,(int(x*W*16),int(yy*H*16)),int(sz*1.3*k*16)+4,.12+.2*q,-1,cv2.LINE_AA,4)
        im=im+cv2.GaussianBlur(lay,(0,0),1.1*k)[...,None]*np.array([.55,.7,.95],'f4')*snow*.8
    return im
def crop(t,day,z=1.,push=0):
    P=lambda n:warp(plate('crop/'+n)[0],z,0,0,.5,.55,plate('crop/sun')[1],push);hy=.365;y=np.clip((hy*H-s.Y)/H,0,1);A=P('sun');al=np.clip(A[...,3:],0,1);sky=mix(np.array([1.2,.92,.58],'f4'),np.array([.22,.42,.74],'f4'),ss(0,.33,y)[...,None])
    d=np.hypot(s.X/W-.72,(s.Y/H-.10)*1.78);sky=sky+(exp(-d*4)*1.6)[...,None]*np.array([1.4,1.,.55],'f4');D=(A[...,:3]*.85+P('sky')[...,:3]*.55);im=(sky*(1-al)+D*al)
    if day<1:
        B=P('night');bl=np.clip(B[...,3:],0,1);N=night(1.2*(1-day)**6,hy)*(1-bl)+B[...,:3]*np.array([10,12,15],'f4')*bl;im=im*day+N*(1-day)
    return im
WI={}
def wk(n):
    if n not in WI:WI[n]=cv2.imread(f'{WK}/{n}.png',-1).astype('f4')/255
    return WI[n]
def square(t):
    """ordinary people on a sunny square, from above, with long shadows"""
    M=1080/13*k;cxm=.35*(t-7.6);X=(s.X-W/2)/M+cxm;Y=(s.Y-H/2)/M-.25*(t-7.6);n=s.look(s.cloud,X*.013+.3,Y*.013+.4);n2=s.look(s.cloud,X*.11,Y*.09+.3);gx,gy=X/1.2,Y/1.2;cell=np.sin(np.floor(gx)*127.1+np.floor(gy)*311.7)*43758.5453;cell=cell-np.floor(cell);e=np.minimum(np.minimum(gx%1,1-gx%1),np.minimum(gy%1,1-gy%1))*1.2;j=np.clip(e/.012,0,1)
    base=(.40+.10*cell+.16*(n-.4)+.10*(n2-.4))*(.45+.55*j);ring=np.hypot(X+1.5,Y-1);band=np.clip(1-np.abs(ring%6-3)/.35,0,1)>.0;base=np.where(band,base*.62,base);im=base[...,None]*np.array([1.0,.90,.78],'f4');sh=np.zeros((H,W),'f4');top=[]
    r=np.random.default_rng(12);D=np.array([.80,.60]);
    for i in range(17):
        a=r.uniform(0,2*pi) if i%3 else r.choice([0,pi])+r.normal(0,.12);v=r.uniform(1.15,1.5);p0=np.array([r.uniform(-7,7),r.uniform(-12,12)]);d=np.array([cos(a),sin(a)]);p=p0+d*v*(t-7.6);f=(t*v/1.42+r.random())%1*12;fi=int(f)%12;w=i%3;P=(p-[cxm,-.25*(t-7.6)])*M+np.array([W/2,H/2])
        # shadow: the side view laid on the ground, away from the Sun
        si=wk(f'side{w}_{fi:02d}')[...,3];h_=300;m=2.0/h_*M;across=np.array([-D[1],D[0]]);sg=np.dot(d,across);cc=across*(sg if abs(sg)>.35 else .35*np.sign(sg or 1));A=np.array([[cc[0]*m,-D[0]*m*1.55,0],[cc[1]*m,-D[1]*m*1.55,0]]);foot=np.array([150,293.]);A[:,2]=P-A[:,:2]@foot;sh=np.maximum(sh,cv2.warpAffine(si,A,(W,H),flags=cv2.INTER_AREA if m<1 else cv2.INTER_LINEAR));top.append((w,fi,P,a))
    im=im*(np.array([1.9,1.62,1.25],'f4')*(1-cv2.GaussianBlur(sh,(0,0),1.2*k)*.97)[...,None]+np.array([.30,.40,.62],'f4'))
    tint=[(1.,1,1),(3.4,1.2,.8),(1.2,2.0,3.6),(2.8,2.5,2.0),(1.6,1.5,1.4),(3.8,2.8,.9)]
    for i,(w,fi,P,a) in enumerate(top):
        q=wk(f'top{w}_{fi:02d}');m=1.5/160*M;an=a+pi/2;A=np.array([[cos(an)*m,-sin(an)*m,0],[sin(an)*m,cos(an)*m,0]]);A[:,2]=P-A[:,:2]@np.array([80,80.]);q=cv2.warpAffine(q,A,(W,H),flags=cv2.INTER_LINEAR);c=q[...,2::-1]**2.2;im=im*(1-q[...,3:])+c*np.array(tint[i%6],'f4')*2.6*q[...,3:]
    return im
def over(im,b):c,a,h=b;return im*(1-a)+c*a+h
def text(im,items):
    """items: (string, font, size, colour, x, y, anchor, alpha)"""
    g=Image.new('RGBA',(W,H),(0,0,0,0));sh=Image.new('L',(W,H),0);ds=ImageDraw.Draw(sh)
    for st,f,z,c,x,y,an,al in items:
        if al<=0:continue
        l=Image.new('RGBA',(W,H),(*c,0));d=ImageDraw.Draw(l);d.text((x*k,y*k),st,font=F(f,z),fill=(*c,int(255*al)),anchor=an,spacing=int(z*.14*k),align='center' if an[0]=='m' else 'left');g=Image.alpha_composite(g,l);ds.text((x*k,y*k),st,font=F(f,z),fill=int(210*al),anchor=an,spacing=int(z*.14*k),align='center' if an[0]=='m' else 'left')
    a=np.asarray(g).astype('f4')/255;q=np.asarray(sh).astype('f4')/255;q=np.clip(cv2.GaussianBlur(q,(0,0),14*k)*1.5+cv2.GaussianBlur(q,(0,0),3*k)*.7,0,.80);im=im*(1-q[...,None]);return im*(1-a[...,3:])+a[...,:3]*a[...,3:]
class Draw:
    """glowing thin lines in light"""
    def __init__(s_):s_.l=np.zeros((H,W,3),'f4')
    def line(s_,P,c,w=2.,a=1.,dash=0):
        P=np.asarray(P,'f4')*k
        if dash:
            seg=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=int(seg[-1]/(dash*k));
            for i in range(0,n,2):
                q=np.linspace(i*dash*k,(i+1)*dash*k,4);u=np.stack([np.interp(q,seg,P[:,0]),np.interp(q,seg,P[:,1])],1);cv2.polylines(s_.l,[(u*16).astype('i4')],False,tuple(float(v*a) for v in lin(c)*1.6),max(1,round(w*k)),cv2.LINE_AA,4)
        elif len(P)>1:cv2.polylines(s_.l,[(P*16).astype('i4')],False,tuple(float(v*a) for v in lin(c)*1.6),max(1,round(w*k)),cv2.LINE_AA,4)
    def arrow(s_,p,d,c,z=22,a=1.):p,d=np.array(p,float),np.array(d,float);d/=np.hypot(*d);n=np.array([-d[1],d[0]]);cv2.fillPoly(s_.l,[(np.array([p+d*z,p-d*z*.5+n*z*.6,p-d*z*.5-n*z*.6])*k*16).astype('i4')],tuple(float(v*a) for v in lin(c)*1.6),cv2.LINE_AA,4)
    def on(s_,im,g=1.):return im+s_.l+cv2.GaussianBlur(s_.l,(0,0),7*k)*1.1*g
circ=lambda x,y,r,a=0,b=2*pi,n=160:np.stack([x+r*cos(np.linspace(a,b,n)),y+r*sin(np.linspace(a,b,n))],1)
# ---- the shots
def s1(t):
    q=mix(0,1,ss(0,3.2,t));R=545+110*q;on=t<VAN;im=s.stars*(.10 if on else 1.15*ss(VAN-.02,VAN+1.3,t)+.10)
    if on:im=over(im,s.star(560-15*q,575-10*q,R,.3+t*.03))
    return over(im,s.earth(790+14*q,1585+16*q,118+14*q,.35+t*.05,.4,(-.42,1.,.18),1,.3,.004*t))
def earthlit(t,t0,R,lon=.15):
    q=t-t0;return over(s.stars*.35,s.earth(540,960,R+16*q,lon+.05*q,.42,(-.75,.38,.55),1,.35,.006*q))
def s3(t):
    """true distance, one line. Sizes are not to scale (it says so)"""
    T0=10.5;f=np.clip((t-T0)/(ARR-T0),0,1);f=f*.88+.12*f*f if f<1 else 1.;q=ss(12.6,15.6,t);z=mix(3.6,1.,q);cy=mix(max(.02,f)*.9+.02,.5,q);sc=940*z;Yp=lambda v:mix(860,800,q)+(v-cy)*sc;im=s.stars*.38;D=Draw();ys,ye=Yp(0),Yp(1);yf=Yp(f)
    y=(s.Y/k-ys);x=s.X/k-540;r=np.hypot(x,y);rf=f*sc;ahead=np.clip((r-rf)/6,0,1);cone=exp(-(x/(18+.10*np.clip(y,0,None)))**2)*(y>0)*(y<(ye-ys))*np.clip(r/(60*z),0,1);im=im+(cone*ahead*.10)[...,None]*np.array([1.,.78,.42],'f4')       # sunlight still on its way
    im=im+(exp(-((r-rf)/(3.2*z**.5))**2)*1.15+exp(-np.clip(rf-r,0,None)/(38*z**.5))*(r<rf)*.22)[...,None]*(exp(-(x/(.40*rf+30))**2)*(y>-20)*(f<1)*ss(T0,T0+.3,t))[...,None]*lin(CY)*2.2
    D.line([(540,ys),(540,ye)],WHT,1.6,.16)
    for i in range(1,9):
        yy=Yp(i/8.333);D.line([(526,yy),(554,yy)],CY if f>=i/8.333 else WHT,2.2,.9 if f>=i/8.333 else .35)
    D.line(circ(540,ys,46*z**.7),AMB,2.4,.75,12);im=D.on(im)
    im=over(im,s.earth(540,ye,mix(110,64,q),.3+t*.05,.42,(0,1.,.42),1,.3))
    if f>=1:im=im+(exp(-np.hypot(x,s.Y/k-ye)/75)*exp(-(t-ARR)*5)*1.1)[...,None]*lin(CY)
    m=int(f*500);a=ss(T0-.1,T0+.3,t);I=[(f'{m//60}:{m%60:02d}','mono',150,WHT,80,250,'ls',a),('LIGHT TRAVEL TIME','mono',36,CY,84,120,'ls',a),('MINUTES : SECONDS','mono',30,WHT,86,300,'ls',a*.75),('SUN WAS HERE','mono',36,AMB,540+58*z**.7+12,ys,'lm',a*(ys>300)),('EARTH','mono',36,WHT,632,ye,'lm',a*(ye<1300 or q>.9)*ss(.8,1,q)),('LAST SUNLIGHT','mono',36,CY,572,yf+46,'lm',a*ss(.03,.06,f)*ss(110,190,ye-yf)),('150 MILLION KM','mono',36,WHT,500,Yp(.5),'rm',ss(.85,1,q)),('sizes not to scale','inter',26,WHT,1000,1290,'rs',a*.6)];return text2(im,I)
TXT=[]
def text2(im,I):TXT.extend(I);return im
def s5(t):
    """seen from above. The news travels out from the empty centre at the speed of light."""
    G0,HIT=27.2,30.2;q=ss(29.8,34.5,t);z=mix(1.,.62,q);om=.115;th0=-1.9-om*(HIT-26);thH=th0+om*(HIT-26);C=np.array([mix(540,470,q),mix(800,880,q)]);R=400.;pt=lambda p:C+(np.asarray(p,float))*z;im=s.stars*.38;D=Draw();u=np.array([R*cos(thH),R*sin(thH)]);tg=np.array([-sin(thH),cos(thH)])
    if t<HIT:th=th0+om*(t-26);p=np.array([R*cos(th),R*sin(th)]);dv=np.array([-sin(th),cos(th)])
    else:p=u+tg*R*om*(t-HIT)*2.2;dv=tg
    D.line([pt(v) for v in circ(0,0,R)],CY,2.2,.42 if t<HIT else .26,0 if t<HIT else 14)
    if t<HIT:D.line([pt(v) for v in circ(0,0,R,th0-.0,th)],CY,4,1.)
    else:
        D.line([pt(v) for v in circ(0,0,R,th0,thH)],CY,4,.8);far=u+tg*mix(0,1050,ss(HIT,HIT+2.6,t));D.line([pt(u),pt(far)],WHT,3.4,1.);D.arrow(pt(far),tg,WHT,20,1.)
        gh=thH+om*(t-HIT)*2.2;g=pt((R*cos(gh),R*sin(gh)));D.line(circ(*g,34*z),CY,2,.7,8)
    D.line(circ(*C,40*z),AMB,2.2,.7,10);f=np.clip((t-G0)/(HIT-G0),0,1.)
    if t>G0 and t<HIT+.5:
        a=1. if f<1 else 1-ss(HIT,HIT+.5,t);r=f*R*z
        for j in range(4):D.line(circ(*C,max(1,r-j*13)),VIO,3-j*.5,a*(1-.24*j)*.9)
    im=D.on(im);P=pt(p);im=over(im,s.earth(P[0],P[1],66*mix(1,.85,q),.3+t*.05,.42,(C[0]-P[0],-(C[1]-P[1]),130.),float(1-ss(HIT-.02,HIT+.25,t)),.3));e=np.hypot(s.X/k-P[0],s.Y/k-P[1])/(66*mix(1,.85,q));im=im+(exp(-((e-1.0)/.10)**2)*.22+(e<1)*.05*(t>=HIT))[...,None]*np.array([.3,.6,1.],'f4')
    if t>=HIT:im=im+(exp(-np.hypot(s.X/k-pt(u)[0],s.Y/k-pt(u)[1])/60)*exp(-(t-HIT)*5))[...,None]*lin(VIO)*1.5
    b=1-ss(HIT-.1,HIT+.15,t);n=ss(HIT+.1,HIT+.5,t);text2(im,[('BEFORE','mono',38,CY,80,170,'ls',b),('ORBITING THE SUN','head',72,WHT,77,250,'ls',b),('AFTER','mono',38,CY,80,170,'ls',n),('STRAIGHT-LINE MOTION','head',72,WHT,77,250,'ls',n),('CHANGE IN GRAVITY','mono',34,VIO,C[0],C[1]+max(80,f*R*z+44),'mm',ss(G0,G0+.4,t)*b),('SUN WAS HERE','mono',34,AMB,C[0],C[1]+(36+62*z),'mm',max(ss(26,26.3,t)*(t<G0),n)),('30 KM EVERY SECOND','mono',36,WHT,P[0]-20,P[1]-105,'mm',ss(33,33.5,t)),('seen from above, sizes not to scale','inter',26,WHT,1000,1290,'rs',.5)]);return im
def dark(t,t0,R0,R1,T,cx=540,cy=900,lon=-1.35):
    """Earth with no Sun: only city lights, stars, and a faint edge"""
    q=np.clip((t-t0)/T,0,1);R=R0*(R1/R0)**q;im=over(s.stars*.85,s.earth(cx,cy,R,lon+.035*(t-t0),.50,(-.6,.5,.4),0,.25,.004*t));d=np.hypot(s.X/k-cx,s.Y/k-cy)/R;x,y=(s.X/k-cx)/R,(cy-s.Y/k)/R;z=np.sqrt(np.clip(1-d*d,0,1));c=s.look(s.cloud,*(lambda b:(b[3]+.004*t,b[4]))(s.ball(cx,cy,R,lon+.035*(t-t0),.50,.25)))
    return im+((d<1)*(.006+.022*c)*(.4+.6*z))[...,None]*np.array([.35,.6,1.],'f4')+(np.where(d<1,exp(-(1-d)*16),exp(-(d-1)*42))*.085)[...,None]*np.array([.25,.55,1.],'f4')
def manshot(t):
    im=valley(t,'dark',1.,1.10+.02*(t-55.3),0,.05);q=wk('back');h=mix(560,585,(t-55.3)/2)*k;m=h/1400;A=np.array([[m,0,W*.5-350*m],[0,m,H*.695-1400*m]]);a=cv2.warpAffine(q[...,3],A,(W,H),flags=cv2.INTER_AREA);ed=np.clip(a-cv2.GaussianBlur(a,(0,0),5*k),0,1);b=cv2.warpAffine(q[...,2::-1],A,(W,H),flags=cv2.INTER_AREA)**2.2;X=(s.X-W*.5)/(150*k);Y=(s.Y-H*.697)/(20*k);im=im*(1-.75*exp(-(X*X+Y*Y)*1.6))[...,None];return im*(1-a[...,None])+(b*.035+ed[...,None]*np.array([.03,.055,.09],'f4'))*a[...,None]
lit=lambda t:1. if t<GONE0 else float(np.clip(1-(t-GONE0)/(GONE1-GONE0),0,1))
CUT=[(0,s1),(5,lambda t:earthlit(t,5,430)),(6.7,lambda t:avenue(t,1.,1.10-.05*(t-6.7),0,.03-.022*(t-6.7),.05*(t-6.7))),(7.9,square),(9.2,lambda t:earthlit(t,9.2,470,.35)),(10,s3),(17.35,lambda t:avenue(t,1.,1.+.018*(t-17.35),0,0,.05*(t-17.35))),(20.0,lambda t:tele(t,lit(t))),(21.45,lambda t:avenue(t,lit(t),1.05,0,0,.12,adapt=float(ss(22.4,25.2,t)))),(26,s5),(36.4,lambda t:dark(t,36.4,430,520,2.2)),
 (38.5,lambda t:valley(t,'dark',float(.46*ss(38.7,40.6,t)),1.+.02*(t-38.5),0,.04*(t-38.5))),(40.75,lambda t:crop(t,float(1-ss(41.0,41.9,t)),1.+.02*(t-40.75),.03*(t-40.75))),(43.3,lambda t:valley(t,'dark',1.,1.14,.022*(t-43.3)-.035,.06)),(46.9,lambda t:dark(t,46.9,330,620,4.5,lon=-2.2)),
 (51.3,lambda t:valley(t,'day',0,1.+.03*(t-51.3),0,.05*(t-51.3))),(52.35,lambda t:over(s.stars*.3,s.earth(540,1500,1150,-2.6+.03*(t-52),.15,(-.4,.75,.45),1,.1,.01*t))),(53.3,lambda t:crop(t,1.,1.03+.03*(t-53.3),.05*(t-53.3))),(54.3,lambda t:avenue(t,1.,1.12-.03*(t-54.3),0,.01)),(55.3,manshot),(57.4,lambda t:dark(t,57.4,430,70,5.4,lon=-1.5))]
CAP=[(0,2.5,'What if the Sun\ndisappeared…'),(2.5,4.6,'right now?'),(5.1,8.2,'You wouldn’t notice a thing.'),(10.1,12.6,'For 8 minutes and 20 seconds,'),(12.6,15.6,'Earth would continue\nas normal.'),(16.6,19.8,'Then the last sunlight\nwould reach us.'),(21.0,24.2,'And the sky would go dark.'),(26.1,30.4,'At that same moment, the change\nin gravity would reach Earth.'),(30.6,33.5,'Our planet would stop\nfollowing its orbit…'),(33.6,36.3,'and continue\nin a straight line.'),(37.0,40.6,'Without sunlight, the surface\nwould begin cooling.'),(40.8,43.2,'Photosynthesis would stop.'),(43.4,46.8,'And our entire food chain\nwould face a crisis.'),(47.2,50.8,'But here’s the\nterrifying part…'),(51.4,54.4,'The Sun isn’t just\nwhat makes Earth bright.'),(54.5,57.2,'It’s what makes\nlife here possible.')]
LAB=[(39.3,40.7,'ABOUT 1 WEEK','BELOW 0 °C'),(43.5,46.8,'ABOUT 1 YEAR','−73 °C')]
CLEAN=os.environ.get('CLEAN')                # folder with frames already made without captions (diagram labels are in them)
def frame(t):
    TXT.clear();c=cv2.imread(f'{CLEAN}/{round(t*FPS):05d}.jpg') if CLEAN else None
    if c is not None:im=c[...,::-1].astype('f4')/255;I=[]
    else:i=max(j for j,(a,_) in enumerate(CUT) if t>=a-1e-6);im=s.finish(CUT[i][1](t).astype('f4'),int(t*FPS));I=list(TXT)
    for a,b,w in CAP:
        if a<=t<b:I.append((w,'head',74 if a<5 else 60,WHT,540,1300 if a<5 else (600 if a==12.6 else 1430),'mm',float(ss(a-.02 if a==0 else a,a+.18,t) if a>0 else 1)*float(1-ss(b-.15,b,t))))
    for a,b,u,v in (LAB if c is None else []):
        if a<=t<b:q=float(ss(a,a+.3,t)*(1-ss(b-.15,b,t)));I+=[(u,'mono',40,CY,80,170,'ls',q),(v,'head',110,WHT,76,285,'ls',q),('average surface temperature','inter',34,WHT,82,338,'ls',q*.75)]
    if t>=58.6:q=float(ss(58.6,59.1,t));o=float(ss(61.0,61.4,t));e_=float(ss(60.6,60.95,t));I+=[('HOW LONG COULD\nWE SURVIVE?','head',88,WHT,540,1330,'mm',q*(1-e_)),('BRAINQUAKE','head',92,WHT,540,1310,'mm',o),('QUESTION WHAT YOU THINK YOU KNOW.','mono',32,CY,540,1392,'mm',o)]
    return (np.clip(text(im,I),0,1)*255+.5).astype('u1')[...,::-1]
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    if sys.argv[6]=='stills':
        for t in sys.argv[7].split(','):cv2.imwrite(f'{OUT}/s_{float(t):05.2f}.png',frame(float(t)))
    else:
        for f in range(int(sys.argv[7]),int(sys.argv[8]),int(sys.argv[9])):
            p=f'{OUT}/{f:05d}.jpg'
            if not os.path.exists(p):cv2.imwrite(p+'.t.jpg',frame(f/FPS),[1,95]);os.replace(p+'.t.jpg',p)
