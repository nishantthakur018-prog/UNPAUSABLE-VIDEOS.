"""The opening, one frame. space.py <cache> <out.png> <t seconds> [width]. The Sun goes out at t=1.0; Earth stays sunlit. (Sizes and distance are not to scale.)"""
import sys,numpy as np,cv2;from numpy import cos,sin,exp
TX='../WOW_SIGNAL/assets/tex/'
class Space:
    def __init__(s,cache,W=1080):
        s.W=W;s.H=W*16//9;s.k=W/1080;R=lambda f:cv2.cvtColor(cv2.imread(TX+f),cv2.COLOR_BGR2RGB).astype('f4')/255
        s.day=R('earth-blue-marble.jpg')**2.2;s.night=R('earth-night.jpg')**2.2;tp=R('earth-topology.png')[...,0];s.bump=cv2.resize(tp,(4096,2048),interpolation=cv2.INTER_CUBIC);s.cloud=np.load(cache+'/cloud.npy');s.sun=np.load(cache+'/sun.npy')
        s.X,s.Y=np.meshgrid(np.arange(s.W,dtype='f4')+.5,np.arange(s.H,dtype='f4')+.5);r=np.random.default_rng(3);st=np.zeros((s.H,s.W,3),'f4')
        for _ in range(2600):
            x,y=r.integers(2,s.W-2),r.integers(2,s.H-2);b=r.random()**14*2.0+.03;c=np.array([1,.86+.14*r.random(),.8+.5*r.random()]);st[y,x]+=b*c
        s.stars=st*1.3+cv2.GaussianBlur(st,(0,0),1.1*s.k)*4+cv2.GaussianBlur(np.maximum(st-1.2,0),(0,0),4*s.k)*9
    def look(s,m,u,v):return cv2.remap(m,(u%1*m.shape[1]).astype('f4'),np.clip(v*m.shape[0],0,m.shape[0]-1).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    def ball(s,cx,cy,R,lon,lat,roll=0):
        x=(s.X-cx*s.k)/(R*s.k);y=-(s.Y-cy*s.k)/(R*s.k);d=np.sqrt(x*x+y*y);z=np.sqrt(np.clip(1-d*d,1e-5,1));cov=np.clip((1-d)*R*s.k+.5,0,1);n=np.stack([x,y,z],-1);c,q=cos(roll),sin(roll);x1,y1=c*x+q*y,-q*x+c*y;c,q=cos(lat),sin(lat);y2=c*y1+q*z;z2=-q*y1+c*z
        return d,cov,n,(np.arctan2(x1,z2)+lon)/(2*np.pi)+.5,.5-np.arcsin(np.clip(y2,-1,1))/np.pi
    def earth(s,cx,cy,R,lon,lat,L,sunlit=1,roll=.0,cl=0):
        L=np.array(L,'f4');L/=np.linalg.norm(L);d,cov,n,u,v=s.ball(cx,cy,R,lon,lat,roll);day=s.look(s.day,u,v);h=lambda du,dv:s.look(s.bump,u+du,v+dv);e=1/2600;gx=(h(e,0)-h(-e,0));gy=(h(0,e)-h(0,-e));ndl=(n@L);nb=ndl-(gx*1.3*L[0]-gy*1.3*L[1])*1.1
        sea=np.clip((day[...,2]-day[...,0]*1.25)*22,0,1)*(day.mean(-1)<.14);H_=L+np.array([0,0,1.]);H_/=np.linalg.norm(H_);spec=np.clip(n@H_,0,1)**60*sea*.9
        cu=u+cl;c=np.clip(s.look(s.cloud,cu,v)*1.5,0,1);sh=s.look(s.cloud,cu-L[0]*.0035,v+L[1]*.0035);lit=np.clip(nb*1.15+.02,0,1);tw=np.clip(ndl*5+.55,0,1);warm=np.stack([np.ones_like(tw),.45+.55*tw,.22+.78*tw],-1)
        land=day*np.array([1.25,1.12,1.0])+sea[...,None]*np.array([.002,.012,.030]);col=land*(lit*(1-.62*sh))[...,None]*3.1*warm+(spec*np.clip(ndl*4,0,1))[...,None]*warm*1.2
        cd=(.35+.65*np.clip(.6+(c-s.look(s.cloud,cu+L[0]*.002,v-L[1]*.002))*3.2,0,1.5));cc=(np.clip(ndl*1.1+.05,0,1)*cd)[...,None]*warm*2.3;a=np.clip(c*1.15,0,.97)[...,None];col=(col*(1-a)+cc*a)*sunlit
        ng=s.look(s.night,u,v);ng=np.clip(ng[...,0]*1.0-.02,0,1)[...,None]**.9*np.array([1.6,.92,.38]);col+=ng*13*(1-np.clip(ndl*6+.8,0,1)*sunlit)[...,None]*(1-.75*c)[...,None]+np.array([.0010,.0022,.0055])
        z=n[...,2];fr=(1-z)**3.2;hz=np.clip(ndl*1.4+.22,0,1)*sunlit;blue=np.array([.16,.42,1.25]);col=col*(1-.55*(fr*np.clip(hz,0,1)))[...,None]+(fr*hz*1.7)[...,None]*blue*warm**.6+(.10*hz*(1-fr))[...,None]*blue
        out=np.clip((d-1),0,None);x=(s.X-cx*s.k)/(R*s.k);y=-(s.Y-cy*s.k)/(R*s.k);nd=(x*L[0]+y*L[1])/np.maximum(d,1e-3);g=exp(-out*46)*np.clip(nd*.9+.30,0,1)*sunlit*(d>=.985);halo=g[...,None]*blue*1.5+(exp(-out*11)*np.clip(nd*.9+.2,0,1)*sunlit*.10*(d>1))[...,None]*blue
        return col,cov[...,None],halo
    def star(s,cx,cy,R,lon,hole=0.):
        d,cov,n,u,v=s.ball(cx,cy,R,lon,.25);f=s.look(s.sun,u*1.0,v);f2=s.look(s.sun,u*2+.3,v*.98+.01);z=n[...,2];t=f*.7+f2*.3;t=np.clip((t-.30)*1.45,.02,1.5);mu=.30+.70*z**.6;t=t*mu;t=t*(.75+.5*s.look(cv2.GaussianBlur(s.sun,(0,0),60),u*3,v)) if hole==0 else t
        col=np.stack([t*2.9+.10,(t**1.8)*1.55,(t**3.4)*.55],-1);col+=((1-z)**4)[...,None]*np.array([1.7,.55,.12])
        th=np.arctan2(s.Y-cy*s.k,s.X-cx*s.k);o=np.clip(d-1,0,None);w=s.look(s.sun,th/(2*np.pi)*1.0+.13*o,.40+.35*o);w2=s.look(s.sun,th/(2*np.pi)*3+.1*o,.6+.6*o);fl=np.clip(w*.9+w2*.5-.25,0,1.4)
        cor=exp(-o*20)*.34*(.3+1.1*fl)+exp(-o*70)*(.6+1.6*fl**2)+exp(-o*6)*.045;halo=(cor*(d>=.995))[...,None]*np.array([1.7,.56,.13]);return col,cov[...,None],halo
    def finish(s,im,seed=0):
        k=s.k;b=np.maximum(im-.75,0);b=np.minimum(b,6);sm=lambda x,q:cv2.resize(cv2.GaussianBlur(cv2.resize(x.astype('f4'),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),q*k/4),(s.W,s.H),interpolation=cv2.INTER_CUBIC)
        im=im+sm(b,12)*.16+sm(b,50)*.08+sm(b,170)*.05;im=im*np.array([1.02,1,.99]);x=im*.82;im=np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)
        r=np.hypot((s.X/s.W-.5)*1.1,(s.Y/s.H-.5));im*=(1-.35*np.clip(r-.35,0,1)**1.5*2)[...,None];g=np.random.default_rng(seed).normal(0,1,(s.H,s.W,1)).astype('f4');im=im+cv2.GaussianBlur(g,(0,0),.7)[...,None]*.012;return np.clip(im,0,1)
    def hole(s,t):                       # seen from Earth: the last light ends in the middle first. Edge light travels one solar radius (2.3 light-seconds) more.
        c,a,h=s.star(540,900,430,1.1+t*.01,1);x=(s.X-540*s.k)/(430*s.k);y=(s.Y-900*s.k)/(430*s.k);d=np.sqrt(x*x+y*y);dep=1-np.sqrt(np.clip(1-d*d,0,1));q=np.clip(t/2.32,0,1.02);w=.012;gone=1-np.clip((dep-q)/w+.5,0,1);edge=np.exp(-((dep-q)/.05)**2)*(dep>q-.01);l=(1-gone)[...,None]
        im=s.stars*.5*(1-a*0);im=im*(1-a)+(c*1.5*l+edge[...,None]*l*np.array([2.6,1.1,.3]))*a+h*2.0*(1-.6*q);return im
    def opening(s,t):
        on=1. if t<1. else 0.;im=s.stars*(.12 if on else 1.);p=t*10
        if on:c,a,h=s.star(640+p,-640-p*1.2,1500,.3+t*.02);im=im*(1-a)+c*a+h
        c,a,h=s.earth(520,1300-p*.8,372+p*1.4,.20+t*.03,.62,(.22,1.,.34),1,.18,.004*t);im=im*(1-a)+c*a+h;return im
if __name__=='__main__':
    s=Space(sys.argv[1],int(sys.argv[4]) if len(sys.argv)>4 else 1080);t=float(sys.argv[3]);cv2.imwrite(sys.argv[2],(s.finish(s.opening(t) if t<50 else s.hole(t-50))[...,::-1]*255).astype('u1'))
