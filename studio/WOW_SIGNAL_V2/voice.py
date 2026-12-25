# voice.py <scratch>: narration.txt -> audio/vo/*.wav + film/cues.json, with the time of every word (used by the captions)
import sys,json,os,re,glob,hashlib,difflib,numpy as np,soundfile as sf,sherpa_onnx
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly
S=sys.argv[1]; V,SPD=os.environ.get('VOICE','am_michael'),float(os.environ.get('SPD','.98')); LEAD=.45
k=Kokoro(S+"/kok/kokoro-v1.0.onnx",S+"/kok/voices-v1.0.bin"); d=glob.glob(S+'/ctc/sherpa*')[0]
r=sherpa_onnx.OfflineRecognizer.from_nemo_ctc(model=d+'/model.int8.onnx',tokens=d+'/tokens.txt',num_threads=2)
norm=lambda w:re.sub(r"[^a-z']",'',w.lower())
def words(a,sr,text):   # CTC token times grouped to words, matched to the script; words it misheard are spread between their neighbours
    s=r.create_stream(); s.accept_waveform(16000,resample_poly(a,2,3).astype('float32')); r.decode_stream(s); H=[]
    for t,x in zip(s.result.timestamps,s.result.tokens):
        if x[0] in '▁ ' or not H: H.append([t,x.strip('▁ ')])
        else: H[-1][1]+=x
    W=text.replace('-','- ').split(); T=[None]*len(W)
    for b in difflib.SequenceMatcher(None,[norm(w) for w in W],[norm(h[1]) for h in H],autojunk=False).get_matching_blocks():
        for j in range(b.size): T[b.a+j]=H[b.b+j][0]
    if T[0] is None: T[0]=0
    D=len(a)/sr; i=0
    while i<len(W):
        if T[i] is None:
            j=i
            while j<len(W) and T[j] is None: j+=1
            z=T[j] if j<len(W) else D-.1; L=[len(W[q])+1 for q in range(i-1,j)]; c=np.cumsum(L)/sum(L)
            for q in range(i,j): T[q]=T[i-1]+(z-T[i-1])*c[q-i]
        i+=1
    return [[w,round(float(t),3)] for w,t in zip(W,T)],' '.join(h[1] for h in H)
t=LEAD; cues=[]
for L in open('narration.txt'):
    i,p,x=L.strip().split('|'); f=f'audio/vo/{i}_{hashlib.md5(f"{V}{SPD}{x}".encode()).hexdigest()[:8]}.wav'
    if not os.path.exists(f):
        a,sr=k.create(x,voice=V,speed=SPD,lang='en-us'); w=np.where(np.abs(a)>.006)[0]; a=a[max(0,w[0]-480):w[-1]+2000]; a[-1000:]*=np.linspace(1,0,1000); sf.write(f,a,sr)
    a,sr=sf.read(f); D=len(a)/sr; ws,h=words(a,sr,x); cues.append(dict(id=i,t=round(t,3),d=round(D,3),text=x,wav=f,w=[[w,round(t+u,3)] for w,u in ws])); print(f'{t:6.2f} {D:5.2f} {i:8s}{x}  > {h}'); t+=D+float(p)
json.dump(dict(dur=round(t,2),cues=cues),open('film/cues.json','w')); print('dur',t)
