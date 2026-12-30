"""Makes the cloud, sun-surface and relief maps once. maps.py <cache folder>"""
import sys,numpy as np,cv2;from scipy.ndimage import map_coordinates;from scipy.spatial import cKDTree
C=sys.argv[1];W,H=4096,2048;lo,la=np.meshgrid((np.arange(W)+.5)/W*2*np.pi-np.pi,np.pi/2-(np.arange(H)+.5)/H*np.pi);P=np.stack([np.cos(la)*np.sin(lo),np.sin(la),np.cos(la)*np.cos(lo)],-1).astype('f4');G=[np.random.default_rng(i).random((32,32,32)).astype('f4') for i in range(12)]
def noise(p,f,s):return map_coordinates(G[s%12],[(p[...,i]*f+7.3*i+s*3.1).ravel()%32 for i in range(3)],order=1,mode='grid-wrap').reshape(p.shape[:-1])
def fbm(p,f,o,s=0,g=.55):
    a=0;w=1;t=0
    for i in range(o):a=a+w*noise(p,f*2.03**i,s+i);t+=w;w*=g
    return a/t
warp=np.stack([fbm(P,2.2,4,i*3)-.5 for i in range(3)],-1)
q=P+warp*.55;q=q+np.stack([fbm(q,6,4,i*2+1)-.5 for i in range(3)],-1)*.16
band=.10*np.cos(la*6)-.02;c=fbm(q*np.array([1,1.9,1],'f4'),3.1,8,2,.60)+band*.6;c=np.clip((c-.49)/.20,0,1)**1.25;wisp=np.clip((fbm(q*np.array([1,2.6,1],'f4'),9,6,5,.62)-.47)/.25,0,1);c=np.clip(c*(.55+.75*wisp)+.10*wisp,0,1);np.save(C+'/cloud.npy',c.astype('f4'))
print('clouds')
# the sun: small boiling cells, dark lanes, bright active patches
r=np.random.default_rng(5);n=26000;v=r.normal(size=(n,3));v/=np.linalg.norm(v,axis=1)[:,None];T=cKDTree(v.astype('f4'));qq=P+(np.stack([fbm(P,18,4,i*2) for i in range(3)],-1)-.5)*.035;d,_=T.query(qq.reshape(-1,3),k=2,workers=4);cell=np.clip((d[:,1]-d[:,0])/.011,0,1).reshape(H,W)**.7
big=fbm(P+warp*.5,5,6,4);fil=1-np.abs(fbm(P+warp*.9,8,6,7)*2-1)*3.2;s=.30+.34*cell+.55*(big-.35)+.35*np.clip(fil,0,1)**2*big*2;spot=np.clip((fbm(P+warp*.3,4,5,9)-.655)/.05,0,1);s=s*(1-.7*spot);np.save(C+'/sun.npy',np.clip(s,0,1.6).astype('f4'));print('sun')
