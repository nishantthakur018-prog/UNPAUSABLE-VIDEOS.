import sys,json,os,numpy as np,soundfile as sf,hashlib
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly
S=sys.argv[1]; k=Kokoro(S+"/kok/kokoro-v1.0.onnx",S+"/kok/voices-v1.0.bin"); V=os.environ.get('VOICE','am_michael'); SPD=float(os.environ.get('SPD','.86'))
CH_LEAD={'1':6.0,'2':3.6,'3':3.4,'4':2.6,'5':2.6,'6':2.8,'7':2.6,'8':2.8,'9':3.2}
os.makedirs('audio/vo',exist_ok=True); t=0; cues=[]; buf=[]; ch=None; chap={}
for L in open('narration.txt'):
    L=L.strip()
    if not L or L[0]=='#': continue
    if L[0]=='@': ch=L[1:]; chap[ch]=t; t+=CH_LEAD[ch]; continue
    i,p,x=L.split('|'); h=hashlib.md5(f'{V}{SPD}{x}'.encode()).hexdigest()[:8]; f=f'audio/vo/{i}_{h}.wav'
    if not os.path.exists(f):
        a,sr=k.create(x,voice=V,speed=SPD,lang='en-us'); e=np.abs(a)>.006; w=np.where(e)[0]; a=a[max(0,w[0]-480):w[-1]+2400]; a[-1200:]*=np.linspace(1,0,1200); sf.write(f,a,sr)
    a,sr=sf.read(f); d=len(a)/sr; cues.append(dict(id=i,ch=ch,t=round(t,3),d=round(d,3),text=x,wav=f)); t+=d+float(p)
json.dump(dict(dur=round(t,2),chapters=chap,cues=cues),open('film/cues.json','w'),indent=0)
W=sum(len(c['text'].split()) for c in cues); print('words',W,'dur',t/60); print({k:round(v,1) for k,v in chap.items()})
