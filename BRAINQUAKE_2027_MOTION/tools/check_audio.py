import numpy as np,soundfile as sf,json
x,sr=sf.read('assets/audio/final_mix.wav');db=lambda a,b:round(20*np.log10(np.sqrt((x[int(a*sr):int(b*sr)]**2).mean())+1e-9),1)
print('len',len(x)/sr,'peak',round(20*np.log10(abs(x).max()),1),{n:db(a,b) for n,a,b in [('intro',0,9),('gap',9.46,9.58),('groove',9.6,19),('strip',19.2,22.5),('321',24,25.7),('launch',25.9,26.35),('2027',26.4,31),('type',31.2,36),('gap2',37.2,37.75),('brand',37.8,39),('tail',41,42)]})
h=sr//500;e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)])
for t in(9.6,24,24.6,25.2,26.4,27,37.8):
    i=round(t*500);d=np.diff(e[i-30:i+40]);print(t,'hit at %+d ms'%((np.argmax(d)+1-30)*2),end=' | ')
