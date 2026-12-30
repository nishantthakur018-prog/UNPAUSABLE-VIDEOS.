# Beat analysis for ANY track: python tools/analyze_audio.py song.wav  -> assets/audio/beat_map.json (the whole film re-times itself to it)
# --verify only reports how well detection agrees with the current map.
import sys,json,numpy as np,librosa
f=sys.argv[1];y,sr=librosa.load(f,sr=22050,mono=True);dur=len(y)/sr;oe=librosa.onset.onset_strength(y=y,sr=sr,hop_length=256)
tempo,b=librosa.beat.beat_track(onset_envelope=oe,sr=sr,hop_length=256,start_bpm=120);b=librosa.frames_to_time(b,sr=sr,hop_length=256);tempo=float(np.atleast_1d(tempo)[0])
on=librosa.onset.onset_detect(onset_envelope=oe,sr=sr,hop_length=256,units='time');st=oe[librosa.time_to_frames(on,sr=sr,hop_length=256)];strong=sorted(on[np.argsort(-st)[:24]])
S=np.abs(librosa.stft(y,n_fft=2048,hop_length=512));fr=librosa.fft_frequencies(sr=sr);low=S[fr<120].sum(0);rms=librosa.feature.rms(S=S)[0];tt=librosa.frames_to_time(np.arange(len(rms)),sr=sr,hop_length=512)
sec=np.arange(0,dur-1,1.);en=np.array([rms[(tt>=s)&(tt<s+1)].mean() for s in sec]);en/=en.max();lo=np.array([low[(tt>=s)&(tt<s+1)].mean() for s in sec]);lo/=lo.max()
ph=[lo_ for lo_ in range(4)];db=[np.interp(b[p::4],tt,low).mean() if len(b[p::4]) else 0 for p in ph];p0=int(np.argmax(db));jump=np.array([en[i:i+4].mean()-en[max(0,i-4):i].mean() if i>3 else 0 for i in range(len(en))]);drop=float(sec[int(np.argmax(jump))])
info={'bpm_detected':round(tempo,2),'downbeats':[round(float(x),3) for x in b[p0::4]],'strong_transients':[round(float(x),3) for x in strong],'energy_per_second':[round(float(x),2) for x in en],'builds':[float(s) for s,i in zip(sec,range(len(en))) if i>3 and en[i]>en[i-3]+.18],'breakdowns':[float(s) for s,i in zip(sec,range(len(en))) if i>1 and en[i]<.18],'main_drop':drop,'ending':round(float(tt[np.where(rms>rms.max()*.03)[0][-1]]),2)}
J='assets/audio/beat_map.json';cur=json.load(open(J))
if '--verify' in sys.argv:
    g=np.array(cur['beats']);e=np.array([np.abs(g-x).min() for x in b]);cur['analysis']=info;json.dump(cur,open(J,'w'),indent=1);print('tempo',info['bpm_detected'],'| beats within 40 ms of the grid: %d of %d'%((e<.04).sum(),len(e)),'| drop',drop)
else:
    d=np.median(np.diff(b));b=list(b)
    while b[0]>d*.75:b.insert(0,b[0]-d)
    b[0]=max(0,b[0]);n=int(np.ceil(75/ .5))+6
    while len(b)<n:b.append(b[-1]+d)
    json.dump({'source':f,'bpm':round(60/float(d),2),'beats':[round(float(x),4) for x in b],'analysis':info},open(J,'w'),indent=1);print(info)
