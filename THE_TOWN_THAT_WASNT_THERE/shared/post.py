"""Fog, rain, light glow and film finish. Works on the linear picture + distance of every pixel."""
import numpy as np,cv2,math
_g={}
def cloud(h,w,seed,s=6):
    k=(h,w,seed,s)
    if k not in _g:
        r=np.random.default_rng(seed);o=np.zeros((h*2,w*3),np.float32)
        for i in range(5):n=r.random((s*2**i*2+1,s*2**i*2+1)).astype(np.float32);o+=cv2.resize(n,(w*3,h*2),interpolation=cv2.INTER_CUBIC)*.5**i
        o=(o-o.mean())/o.std();_g[k]=o
    return _g[k]
def finish(rgb,z,cam,fog,t,dens=.030,inside=0,rain=1,seed=0,exp=1.0,fogc=(.016,.026,.048)):
    """cam=(pos,right,up,forward,tan half width). fog=list of (pos,colour,power)"""
    h,w=z.shape;P,Rt,U,F,th=cam;xs=(np.arange(w)+.5)/w*2-1;ys=(1-(np.arange(h)+.5)/h*2)*h/w;d=F[None,None]+Rt[None,None]*(xs[None,:,None]*th)+U[None,None]*(ys[:,None,None]*th);ln=np.sqrt((d**2).sum(2));d=d/ln[...,None];dist=np.minimum(z,90)
    if inside:dist=np.maximum(dist-inside,0)
    c=cloud(h,w,1);ox=int((t*w*.035)%w);oy=h//3;cl=np.clip(1+.30*c[oy:oy+h,ox:ox+w],.3,1.9);D_=dens*cl;tr=np.exp(-D_*dist);o=rgb*tr[...,None]+np.array(fogc,np.float32)*(1-tr)[...,None]
    for p,col,I in fog:                       # light scattered by the fog between the camera and the scene
        if I<=0:continue
        L=np.array(p)-P;b=(d*L).sum(2);hh=np.sqrt(np.maximum((L**2).sum()-b*b,.02));a=(np.arctan((dist-b)/hh)-np.arctan((inside-b)/hh))/hh;a=np.maximum(a,0)*np.exp(-dens*.8*np.minimum(np.maximum(b,0),dist));down=1
        o+=(a*I*D_*2.1)[...,None]*np.array(col,np.float32)
    if rain:
        r=np.random.default_rng(int(t*30)+7);n=int(170*rain);im=np.zeros((h,w),np.float32)
        for _ in range(n):x,y=r.random()*w,r.random()*h;L=h*(.02+.05*r.random());cv2.line(im,(int(x),int(y)),(int(x-L*.10),int(y+L)),float(.25+.75*r.random()),1,cv2.LINE_AA)
        lum=cv2.GaussianBlur(o.mean(2),(0,0),w*.03);o+=(cv2.GaussianBlur(im,(0,0),.6)*(lum*.55+.003)*(dist>.5))[...,None]*np.array([1,1.02,1.08],np.float32)
    o=o*exp;br=np.maximum(o-.75,0);br=np.minimum(br,6)                    # glow and warm halo around bright lights
    o+=.10*cv2.GaussianBlur(br,(0,0),w*.012)+.05*cv2.GaussianBlur(br,(0,0),w*.05)*np.array([1.2,.8,.6],np.float32)
    o=np.maximum(o,0)*1.5;o=(o*(2.51*o+.03))/(o*(2.43*o+.59)+.14);o=np.clip(o,0,1)**(1/2.2)
    y=o.mean(2,keepdims=True);o=y+(o-y)*.88;o=o*(1-.0)+np.array([-.004,0,.010])*(1-y)**3
    yy,xx=np.mgrid[0:h,0:w];v=1-.42*np.clip((np.hypot((xx/w-.5)*1.1,(yy/h-.5)*1.0)-.32)/.45,0,1)**1.6;o*=v[...,None]
    r=np.random.default_rng(int(t*30)+99);g=r.normal(0,1,(h,w)).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),.7);o+=(g*.022*(1-.5*y[...,0]))[...,None]
    return np.clip(o*255,0,255).astype(np.uint8)
