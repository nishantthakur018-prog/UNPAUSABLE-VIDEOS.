import sys,json,re,glob,soundfile as sf,sherpa_onnx,difflib
from scipy.signal import resample_poly
S,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); d=glob.glob(S+'/asr/sherpa*')[0]
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'/base.en-encoder.int8.onnx',decoder=d+'/base.en-decoder.int8.onnx',tokens=d+'/base.en-tokens.txt',num_threads=1)
N=lambda s:re.sub(r'[^a-z ]','',s.lower().replace('-',' ')).split()
for c in json.load(open('film/cues.json'))['cues'][k::n]:
    a,sr=sf.read(c['wav']); a=resample_poly(a,2,3).astype('float32'); s=r.create_stream(); s.accept_waveform(16000,a); r.decode_stream(s)
    q=difflib.SequenceMatcher(None,N(c['text']),N(s.result.text)).ratio()
    if q<.93: print(f"{q:.2f} {c['id']}: {c['text'][:110]}\n      > {s.result.text[:120]}")
