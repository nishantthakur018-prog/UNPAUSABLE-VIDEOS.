"""Paints the iris and the retina (as an eye doctor sees a right eye: optic disc on the right). Writes data/iris.jpg and data/retina.jpg"""
import numpy as np,cv2
rng=np.random.default_rng(3)
def noise(h,w,sy,sx,wrap=False):
    n=rng.standard_normal((h,w)).astype(np.float32);n=np.concatenate([n[:,-200:],n,n[:,:200]],1) if wrap else n
    n=cv2.GaussianBlur(n,(0,0),sigmaX=sx,sigmaY=sy);n=n[:,200:-200] if wrap else n;return n/n.std()
# iris in polar form: x = angle, y = pupil edge -> outer edge
W,H=4096,900;y=np.linspace(0,1,H)[:,None];fib=.55*noise(H,W,90,2.2,1)+.45*noise(H,W,40,5,1)+.3*noise(H,W,200,14,1);col=.30+.022*noise(1,W,1,60,1)
collar=np.exp(-((y-col)/.045)**2);crypt=np.clip(noise(H,W,70,9,1)-1.2,0,1)*(y>col)
b=.42+.17*fib+.35*collar-.45*crypt;b*=np.clip((y+.03)/.10,.12,1)*np.clip((1.02-y)/.13,.05,1)
A=np.array([[.30,.10,.03],[.80,.42,.12],[1.0,.72,.30]]);T=np.array([[.03,.10,.12],[.13,.36,.38],[.50,.70,.62]])  # amber centre, teal outside
def pal(p,b):b=np.clip(b,0,1)[...,None]*2;i=np.clip(b,0,1);j=np.clip(b-1,0,1);return p[0]*(1-i)+p[1]*i+(p[2]-p[1])*j
k=np.clip((y-col-.02+.05*fib)/.22,0,1)[...,None];c=pal(A,b)*(1-k)+pal(T,b)*k
N=2048;yy,xx=np.mgrid[0:N,0:N].astype(np.float32);xx=(xx-N/2)/(N/2);yy=(N/2-yy)/(N/2);r=np.hypot(xx,yy);a=(np.arctan2(yy,xx)/(2*np.pi)%1)*W;v=np.clip((r-.36)/.64,0,1)*(H-1)
im=cv2.remap(c.astype(np.float32),a.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);cv2.imwrite('data/iris.jpg',np.clip(im[...,::-1]*255,0,255),[1,95])
# retina: equal-angle map, centre = fovea, edge = 80 degrees from it
N=3000;yy,xx=np.mgrid[0:N,0:N].astype(np.float32);E=160/N;X=(xx-N/2)*E;Y=(N/2-yy)*E;DX,DY=15.0,1.5
n1,n2,n3=noise(N,N,60,60),noise(N,N,9,9),noise(N,N,2,2);base=np.zeros((N,N,3),np.float32)+np.array([.70,.235,.075]);base*=(1+.045*n1+.05*n2+.035*n3)[...,None]
R=np.hypot(X,Y);base*=(1-.50*np.exp(-(R/4.2)**2)-.15*np.exp(-(R/10)**2))[...,None];V=np.zeros((N,N),np.float32);C=np.zeros((N,N),np.float32)
px=lambda p:(int((p[0]/E+N/2)*8),int((N/2-p[1]/E)*8))
def vessel(p,a,w,steer,l,art,depth=0):
    for i in range(int(l)):
        a+=steer(p,a)+rng.normal(0,.045);q=(p[0]+np.cos(a)*.55,p[1]+np.sin(a)*.55);ww=w*(1-.72*i/l)
        if np.hypot(*q)<3.2+depth:return
        cv2.line(V,px(p),px(q),1.,max(1,int(ww/E)),cv2.LINE_AA,3);cv2.line(C,px(p),px(q),float(art),max(1,int(ww/E)),cv2.LINE_AA,3);p=q
        if depth<3 and i>7 and rng.random()<.075:
            s=rng.choice([-1,1]);vessel(p,a+s*rng.uniform(.5,.95),ww*.62,lambda p,a:rng.normal(0,.03),(l-i)*.62,art,depth+1)
def arc(sign):   # the main vessels bend around the centre of sight
    def f(p,a):
        rr=np.hypot(p[0]+1,p[1]);t=np.arctan2(p[1],p[0]+1)+sign*np.pi/2;t+=sign*np.clip((13.5-rr)*-.045,-.5,.5);d=(t-a+np.pi)%(2*np.pi)-np.pi;return np.clip(d*.13,-.13,.13)
    return f
for s in(1,-1):
    for art,off,w in((0,0,.95),(1,.35,.62)):
        vessel((DX,DY+s*.6),s*(1.75-off*.5),w,arc(s),105,art);vessel((DX,DY+s*.5),s*(.75+off),w*.8,lambda p,a:-s*.004,100,art)
        vessel((DX+.3,DY+s*.2),s*(.25+off*.5),w*.5,lambda p,a:0,80,art)
soft=cv2.GaussianBlur(V,(0,0),1.2)[...,None];sh=cv2.GaussianBlur(V,(0,0),7)[...,None]
vc=np.where(C[...,None]>.5,np.array([.56,.075,.035]),np.array([.26,.022,.022]));base=base*(1-.35*sh);base=base*(1-soft*.92)+vc*soft*.92
rd=np.hypot((X-DX)/2.75,(Y-DY)/3.5)*(1+.02*n1);disc=np.clip((1.04-rd)/.10,0,1)[...,None];cup=np.exp(-(np.hypot(X-DX+.3,Y-DY)/1.25)**2)[...,None]
dc=np.array([.96,.66,.38])*(1-cup)+np.array([1.,.90,.70])*cup;m=disc*(1-.18*soft);halo=np.exp(-((rd-1.1)/.10)**2)[...,None];base=base*(1-.28*halo);base=base*(1-m)+dc*m
cv2.imwrite('data/retina.jpg',np.clip(base[...,::-1],0,1)**(1/1.25)*255,[1,95])
