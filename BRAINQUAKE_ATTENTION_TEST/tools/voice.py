"""voice.py <folder with kokoro files>: writes audio/vo/*.wav and audio/vo.json (start and length of each line)"""
import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
K=sys.argv[1]; k=Kokoro(K+'/kokoro-v1.0.onnx',K+'/voices-v1.0.bin'); V='am_michael'
L=[(0.05,1.15,"Count every time a cyan ball hits the floor."),
(2.75,1.12,"Ignore the purple ones."),
(4.25,1.12,"Now you keep counting."),
(14.05,1.05,"Stop. How many?"),
(15.35,1.0,"Fifteen."),
(16.15,1.08,"But did you see the penguin?"),
(17.75,1.15,"In a famous study, half the people missed a gorilla."),
(20.65,1.12,"It was purple, like the balls you ignored."),
(23.1,1.15,"Did you see it? Tell me.")]
out=[]
for i,(t,s,x) in enumerate(L):
    a,sr=k.create(x,voice=V,speed=s,lang='en-us'); n=np.where(abs(a)>.008)[0]; a=a[max(0,n[0]-240):n[-1]+1400]; a[-600:]*=np.linspace(1,0,600)
    sf.write(f'audio/vo/{i}.wav',a,sr); d=len(a)/sr; out.append(dict(t=t,d=round(d,2),text=x)); print(f'{t:6.2f} -> {t+d:6.2f}  {x}')
json.dump(out,open('audio/vo.json','w'),indent=1,ensure_ascii=False)
