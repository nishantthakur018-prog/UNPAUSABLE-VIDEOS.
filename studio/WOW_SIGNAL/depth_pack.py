import sys,json,glob,numpy as np
from PIL import Image
d=sys.argv[1]
for f in glob.glob(d+'/*_z.png'):
    n=f[:-6]; near=json.load(open(n+'.json'))['near']; a=np.asarray(Image.open(f)).astype(np.float64); a=a[...,0] if a.ndim==3 else a
    from PIL import Image as I
    inv=np.maximum(a/(65535. if a.max()>255 else 255.),1e-4)
    inv=np.asarray(I.fromarray(inv.astype(np.float32),mode='F').resize((280,158),I.BILINEAR)); z=np.minimum(near/np.maximum(inv,1e-4),5000); z.astype('<f4').tofile(n+'_z.f32'); print(n.split('/')[-1],a.max(),z.min(),np.median(z),z.max())
