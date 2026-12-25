# Builds a smooth right-hand mesh with bones and weights (numpy signed distance field + marching cubes) -> src/hand_data.json
import numpy as np,json,base64,sys
from skimage.measure import marching_cubes
from skimage.filters import gaussian
F={'index':((-.0290,.002,-.090),(-.10,0,-1),(.043,.026,.021),.0092),'middle':((-.0085,.004,-.096),(-.025,0,-1),(.047,.030,.022),.0095),
   'ring':((.0115,.003,-.091),(.06,0,-1),(.043,.028,.022),.0090),'pinky':((.0300,-.001,-.080),(.17,0,-1),(.034,.020,.019),.0080),
   'thumb':((-.0230,-.008,-.022),(-.68,-.12,-.72),(.044,.034,.027),.0118)}
bones=[('root',-1,(0,0,.02),(0,0,-.05),.02)];caps=[]
for n,(p,d,L,r) in F.items():
    p=np.array(p);d=np.array(d,float);d/=np.linalg.norm(d);par=0
    for i,l in enumerate(L):
        q=p+d*l;bones.append((n+str(i),par,tuple(p),tuple(q),r));par=len(bones)-1;k=[1,.94,.87,.76];caps.append((p,q,r*k[i],r*k[i+1]));p=q
def cap(P,a,b,r0,r1):
    a,b=np.array(a,float),np.array(b,float);ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1);return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(r0+(r1-r0)*t),t
h=.0014;ax=[np.arange(-.120,.080,h),np.arange(-.050,.040,h),np.arange(-.225,.125,h)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
def smin(a,b,k):
    x=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-x)+a*x-k*x*(1-x)
S=G*np.array([1,1.25,1]) # flatter palm and wrist
palm=None
for m,(x,y,z) in {'i':(-.029,.002,-.090),'m':(-.0085,.004,-.096),'r':(.0115,.003,-.091),'p':(.030,-.001,-.080)}.items():
    d=cap(S,(x*.55,0,-.005),(x,y,z),.0165,.0125)[0];palm=d if palm is None else smin(palm,d,.014)
palm=smin(palm,cap(S,(-.012,-.006,-.004),(-.030,-.010,-.040),.018,.013)[0],.014)   # thumb side
palm=smin(palm,cap(S,(.018,-.006,-.004),(.028,-.006,-.050),.017,.012)[0],.012)
arm=cap(G*np.array([.82,1.12,1]),(0,.001,-.004),(0,.004,.16),.0225,.029)[0];d=smin(palm,arm,.018)
fing=None
for i,(a,b,r0,r1) in enumerate(caps):
    c=cap(G,a,b,r0,r1)[0]
    if i%3==2: # softer pad under the tip
        a2=np.array(b)-(np.array(b)-np.array(a))*.15+np.array([0,-.0016,0]);c=smin(c,np.linalg.norm(G-a2,axis=-1)-r1*.98,.004)
    if i%3>0:c=smin(c,np.linalg.norm((G-np.array(a)-[0,.0010,0]),axis=-1)-r0*1.03,.003)
    fi=c if i%3==0 else smin(cur,c,.0025);cur=fi
    if i%3==2:d=smin(d,cur,.0085)
V,T,N,_=marching_cubes(gaussian(d,1.0),0,spacing=(h,)*3);V+=np.array([a[0] for a in ax]);V=V
W=[]
for b in bones:
    dd,_=cap(V,b[2],b[3],b[4],b[4]);W.append(dd if b[0]!='root' else None)
# palm region: distance to the palm shape
rootd=np.minimum.reduce([cap(V,(x*.55,0,.10),(x,0,z-.0),.013,.013)[0] for x,z in((-.029,-.088),(-.0085,-.094),(.0115,-.089),(.030,-.078))]+[cap(V,(-.012,-.004,.1),(-.018,-.006,-.012),.016,.014)[0]]);W[0]=rootd
W=np.stack(W,-1);w=np.exp(-(W-W.min(-1,keepdims=True))/.0032);ix=np.argsort(-w,-1)[:,:4];ww=np.take_along_axis(w,ix,-1);ww/=ww.sum(-1,keepdims=True)
b64=lambda a:base64.b64encode(a.tobytes()).decode()
json.dump({'n':len(V),'pos':b64(V.astype('<f4')),'idx':b64(T.astype('<u4').ravel()),'si':b64(ix.astype('u1')),'sw':b64(ww.astype('<f4')),'bones':[{'name':b[0],'parent':b[1],'a':[float(x) for x in b[2]],'b':[float(x) for x in b[3]],'r':b[4]} for b in bones]},open(sys.argv[1],'w'))
print(len(V),len(T),V.min(0),V.max(0))
