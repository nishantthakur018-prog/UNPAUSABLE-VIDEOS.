import sys,types,json,math
sys.path.insert(0,'blender')
import bigear as B
from mathutils import Vector
segs=[];tris=[]
B.beams=lambda name,s,m,r=.1:[segs.append((name,[round(float(v),2) for v in (*q[0],*q[1])])) for q in s]
class O:
    def __getattr__(s,k): return O()
    def __call__(s,*a,**k): return O()
    def __setattr__(s,k,v): pass
B.mat=B.wiremat=lambda *a,**k:None
def mesh(name,v,f,m=None,uv=None,smooth=False):
    tris.append(dict(name=name,v=[[round(float(c),2) for c in p] for p in v],f=[list(map(int,q)) for q in f])); return O()
B.mesh=mesh; B.box=lambda name,c,s,m=None,**k:(tris.append(dict(name=name,box=[*map(float,c),*map(float,s)])),O())[1]
B.build(grass=False)
g={}
for n,s in segs: g.setdefault(n,[]).extend(s)
json.dump(dict(lines=g,tris=tris),open('film/bigear.json','w'),separators=(',',':')); print({k:len(v)//6 for k,v in g.items()},[t['name'] for t in tris][:8],len(tris))
