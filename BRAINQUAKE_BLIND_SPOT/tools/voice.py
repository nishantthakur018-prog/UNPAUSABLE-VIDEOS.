"""voice.py <folder with kokoro files>: writes audio/vo/*.wav and audio/vo.json (start and length of each line)"""
import sys,json,os,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
K=sys.argv[1]; k=Kokoro(K+'/kokoro-v1.0.onnx',K+'/voices-v1.0.bin'); V='am_michael'
# start, speed, text
L=[(0.04,1.12,"Close your left eye. Don't blink."),
(1.98,1.12,"Right eye open. Stare only at the cross."),
(4.75,1.10,"Hold it twenty centimetres away. Slowly move closer, or farther. Keep staring."),
(10.25,1.0,"Wait… where did it go?"),
(11.75,1.1,"That's your blind spot."),
(13.0,1.12,"The optic nerve leaves here."),
(14.4,1.12,"No light sensors."),
(15.5,1.12,"So your brain fills the gap."),
(17.25,1.14,"Send this to someone. Can they make it disappear?")]
out=[]
for i,(t,s,x) in enumerate(L):
    a,sr=k.create(x,voice=V,speed=s,lang='en-us'); n=np.where(abs(a)>.008)[0]; a=a[max(0,n[0]-240):n[-1]+1400]; a[-600:]*=np.linspace(1,0,600)
    sf.write(f'audio/vo/{i}.wav',a,sr); d=len(a)/sr; out.append(dict(t=t,d=round(d,2),text=x)); print(f'{t:6.2f} -> {t+d:6.2f}  {x}')
json.dump(out,open('audio/vo.json','w'),indent=1,ensure_ascii=False)
