# measures the real mix: level per section, and how far every main hit is from its picture cue
import numpy as np,soundfile as sf
x,sr=sf.read('assets/audio/final_mix.wav');db=lambda a,b:round(float(20*np.log10(np.sqrt((x[int(a*sr):int(b*sr)]**2).mean())+1e-9)),1)
print('len',len(x)/sr,'peak',round(float(20*np.log10(abs(x).max())),1),'clipped',int((abs(x)>.999).sum()));print({n:db(a,b) for n,a,b in [('chat',0,4.4),('words',4.8,5.6),('cant',5.8,7),('chances',7.2,14.2),('year',14.4,17.9),('gone',18.6,19.1),('ask',19.2,21),('night',21.6,26.4),('FREEZE',27.3,28.1),('today',28.8,30),('2027',31.2,35.9),('turn',36,42.5),('gather',43.2,44.3),('brand',44.4,45.4),('tail',47.2,48)]})
h=sr//500;e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]);o=[]
for t in(4.8,7.2,9.6,12,14.4,18,21.6,28.8,31.2,33.6,36,44.4):i=round(t*500);d=np.diff(e[i-30:i+40]);o.append(f'{t}:{(int(np.argmax(d))+1-30)*2:+d}ms')
print('hit offsets',' '.join(o))
