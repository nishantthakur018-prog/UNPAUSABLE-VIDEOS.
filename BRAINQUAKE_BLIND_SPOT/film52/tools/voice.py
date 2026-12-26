"""Channel voice (same one as episodes 1-4): am_fenrir. voice.py <kokoro folder>"""
import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
K=sys.argv[1];k=Kokoro(K+'/kokoro-v1.0.onnx',K+'/voices-v1.0.bin')
# start, speed, words; *word* = amber in the caption
L=[(.05,1.1,"Can you make this dot *disappear?*"),(3.0,1.08,"Close your *left* eye."),(4.4,1.08,"Keep your right eye open."),(5.9,1.08,"Stare *only* at the cross."),
(7.75,1.0,"Hold your phone about *twenty centimetres* away."),(10.7,1.0,"Keep staring at the *cross.*"),(12.7,1.0,"Move it *slowly* closer or farther."),(16.0,1.0,"The dot should *disappear.*"),
(20.0,.95,"Wait… where did it *go?*"),
(23.9,1.0,"Your eye has a tiny *blind spot.*"),(26.4,1.0,"It's where the *optic nerve* leaves the retina."),
(30.0,1.0,"At that point, there are no *light-detecting cells.*"),(33.1,1.0,"No *photoreceptors.*"),(35.0,1.0,"So that tiny area *cannot* detect the image."),
(38.1,1.05,"But you don't see a *hole* in the world."),(40.5,1.08,"Your brain uses the *surrounding* visual information to *fill in* what is missing."),
(46.0,1.0,"Your eyes miss a piece of reality…"),(48.6,1.0,"and your *brain* makes it feel *complete.*")]
out=[]
for i,(t,s,x) in enumerate(L):
    a,sr=k.create(x.replace('*',''),voice='am_fenrir',speed=s,lang='en-us');n=np.where(abs(a)>.008)[0];a=a[max(0,n[0]-240):n[-1]+1400];a[-600:]*=np.linspace(1,0,600)
    sf.write(f'audio/vo/{i:02d}.wav',a,sr);d=len(a)/sr;nx=L[i+1][0] if i+1<len(L) else 52
    out.append(dict(t=t,d=round(d,2),text=x));print(f'{t:6.2f} -> {t+d:6.2f} gap {nx-t-d:5.2f}  {x}')
json.dump(out,open('data/vo.json','w'),indent=1,ensure_ascii=False)
