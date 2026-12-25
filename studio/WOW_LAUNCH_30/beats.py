# beats.py: song.mp3 -> beats.json (librosa.beat.beat_track)
import librosa,json,numpy as np,os
H=os.path.dirname(os.path.abspath(__file__)); y,sr=librosa.load(H+'/song.mp3',sr=22050); tp,b=librosa.beat.beat_track(y=y,sr=sr,hop_length=256,trim=False,units='time'); b=[round(float(x),3) for x in b]
json.dump(dict(tempo=round(float(np.atleast_1d(tp)[0]),2),count=len(b),beats=b),open(H+'/beats.json','w'),indent=1); d=np.diff(b); print(tp,len(b),b); print('gap min/max',d.min(),d.max()); e=[x-round(x*2)/2 for x in b]; print('offset from 120 grid ms: mean %.0f max %.0f'%(np.mean(e)*1e3,np.max(np.abs(e))*1e3))
