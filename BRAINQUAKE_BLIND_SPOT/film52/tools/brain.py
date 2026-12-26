"""Real average human brain surface (fsaverage5, from the nilearn package) -> data/brain.npz. brain.py <fsaverage5 folder>"""
import sys,gzip,base64,zlib,re,numpy as np
def gii(p):
    o=[];s=gzip.open(p).read().decode()
    for m in re.finditer(r'<DataArray(.*?)>(.*?)</DataArray>',s,re.S):
        d=re.search(r'<Data>(.*?)</Data>',m[2],re.S)[1];t='<i4' if 'INT32' in m[1] else '<f4';o.append(np.frombuffer(zlib.decompress(base64.b64decode(d)),t))
    return o
V=[];F=[];S=[];n=0
for h in('left','right'):
    v,f=gii(f'{sys.argv[1]}/pial_{h}.gii.gz');s=gii(f'{sys.argv[1]}/sulc_{h}.gii.gz')[0];v=v.reshape(-1,3);V.append(v);F.append(f.reshape(-1,3)+n);S.append(s);n+=len(v)
np.savez_compressed('data/brain.npz',v=np.concatenate(V),f=np.concatenate(F),s=np.concatenate(S));print(n,np.concatenate(V).min(0),np.concatenate(V).max(0))
