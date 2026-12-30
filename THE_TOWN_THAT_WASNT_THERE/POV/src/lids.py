"""Daniel's eyelids. open(t) 1 = open. The cuts are hidden while they are closed."""
import json,numpy as np,cv2
T=json.load(open('POV/src/time.json'))
B=[(3.72,.30,.42),(10.08,.16,.22),(T['gone2']+5.35,.06,.10),(13.75,.06,.09),(6.75,.06,.09)]
def openness(t):
    o=1.
    for c,a,b in B:
        if c-a<t<c+b:x=(c-t)/a if t<c else (t-c)/b;x=min(1,max(0,(x-.12)/.88));o=min(o,x*x*(3-2*x))
    return o
def close(im,t):
    o=openness(t)
    if o>=.999:return im
    h,w=im.shape[:2];x=(np.arange(w)/w-.5)[None];y=(np.arange(h)/h)[:,None];e=o*.75;up=.50-e*(1-1.1*x*x);dn=.54+e*.85*(1-1.1*x*x);s=.012+.05*o;m=np.clip((y-up)/s,0,1)*np.clip((dn-y)/s,0,1);k=(1-o)*w*.012
    if k>.5:im=cv2.GaussianBlur(im,(0,0),k)
    return im*(m*(.35+.65*o))[...,None]
