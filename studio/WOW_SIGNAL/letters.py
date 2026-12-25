# re-voices the six spelled characters as one phrase, then cuts it so each one lands on its own cue
import sys,json,glob,re,numpy as np,soundfile as sf,sherpa_onnx
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly
S=sys.argv[1]; k=Kokoro(S+"/kok/kokoro-v1.0.onnx",S+"/kok/voices-v1.0.bin"); d=glob.glob(S+'/asr/sherpa*')[0]
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'/base.en-encoder.int8.onnx',decoder=d+'/base.en-decoder.int8.onnx',tokens=d+'/base.en-tokens.txt')
def asr(a):
    s=r.create_stream(); s.accept_waveform(16000,resample_poly(a,2,3).astype('float32')); r.decode_stream(s); return s.result.text
cues=json.load(open('film/cues.json'))['cues']; ids=['c6','cE','cQ','cU','cJ','c5']; cu=[next(c for c in cues if c['id']==i) for i in ids]
out=np.zeros(24000*7)
for c in cu: a,sr=sf.read(c['wav']); q=int((c['t']-cu[0]['t'])*sr); out[q:q+len(a)]+=a[:len(out)-q]
print('as recorded:',asr(out))
def trim(a,sr): w=np.where(np.abs(a)>.006)[0]; a=a[max(0,w[0]-480):w[-1]+2400].copy(); a[-1200:]*=np.linspace(1,0,1200); return a
def cut(a,sr,frac):  # keep only the last word of a phrase: cut at the deepest dip inside a window
    w=trim(a,sr); e=np.convolve(np.abs(w),np.ones(480)/480,'same'); lo,hi=int(len(w)*frac[0]),int(len(w)*frac[1]); j=lo+int(np.argmin(e[lo:hi])); w=w[j:]; w[:240]*=np.linspace(0,1,240); return w
best={}
V={'cE':[("ˈiː.",1,0),("ˈiː",1,0),("lˈɛɾɚ ˈiː.",1,(.35,.65))],'cU':[("jˈuː.",1,0),("jˈuː",1,0)]}
cur={c['id']:sf.read(c['wav'])[0] for c in cu}
def place(m):
    out=np.zeros(24000*7)
    for c in cu: a=m[c['id']]; q=int((c['t']-cu[0]['t'])*24000); out[q:q+len(a)]+=a[:len(out)-q]
    return out
for e,_,f in V['cE']:
    for sp in (.7,.8,.9):
        a,sr=k.create(e,voice='am_michael',speed=sp,is_phonemes=True); a=cut(a,sr,f) if f else trim(a,sr)
        for u,_,_ in V['cU']:
            b,sr=k.create(u,voice='am_michael',speed=sp,is_phonemes=True); b=trim(b,sr); m={**cur,'cE':a,'cU':b}; t=asr(place(m)); print(e,u,sp,t,round(len(a)/sr,2))
            if re.sub('[^A-Z0-9]','',t.upper())=='6EQUJ5' or re.sub('[^A-Z0-9]','',t.upper())=='SIXEQUJFIVE':
                for i in('cE','cU'): sf.write(next(c['wav'] for c in cu if c['id']==i),m[i],24000)
                sf.write(S+'/letters.wav',place(m),24000); print('OK'); sys.exit()
