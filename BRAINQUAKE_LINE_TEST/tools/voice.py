"""voice.py <folder with kokoro files>: writes audio/vo/*.wav and audio/vo.json (start and length of each line)"""
import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
K=sys.argv[1]; k=Kokoro(K+'/kokoro-v1.0.onnx',K+'/voices-v1.0.bin'); V='am_michael'
L=[(0.05,1.15,"Which line is longer? A, or B? Pick one."),
(3.35,1.12,"They're the same length. Exactly."),
(6.4,1.12,"But B still looks longer."),
(8.0,1.12,"Even now that you know. Why?"),
(10.3,1.15,"Your brain knows these shapes."),
(12.45,1.2,"A is the corner of a building. Close to you."),
(14.75,1.2,"B is the corner of a room. Far away."),
(17.15,1.2,"Far things look small, so your brain stretches them."),
(19.95,1.15,"Scientists still argue about it."),
(22.1,1.12,"Did you pick B? Tell me.")]
out=[]
for i,(t,s,x) in enumerate(L):
    a,sr=k.create(x,voice=V,speed=s,lang='en-us'); n=np.where(abs(a)>.008)[0]; a=a[max(0,n[0]-240):n[-1]+1400]; a[-600:]*=np.linspace(1,0,600)
    sf.write(f'audio/vo/{i}.wav',a,sr); d=len(a)/sr; out.append(dict(t=t,d=round(d,2),text=x)); print(f'{t:6.2f} -> {t+d:6.2f}  {x}')
json.dump(out,open('audio/vo.json','w'),indent=1,ensure_ascii=False)
