"""Records the lines with the free Kokoro voices. usage: voice.py <folder with kokoro models> -> audio/voice/*.wav + audio/lines.json"""
import sys,json,os,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro(sys.argv[1]+'/kokoro-v1.0.onnx',sys.argv[1]+'/voices-v1.0.bin');os.makedirs('EP01/audio/voice',exist_ok=True)
N,S,D='am_fenrir','am_onyx','am_puck'
# id, who, voice, speed, start second, words
L=[('n1','N',N,.98,.30,'Every night at three seventeen, this town loses someone.'),('n2','N',N,.95,4.35,"Daniel can't remember how he got here."),
('s1','S',S,.86,6.95,"You shouldn't be here tonight."),('d1','D',D,.92,9.3,'What happens tonight?'),('s2','S',S,.82,10.95,'The siren sounds. Then someone is gone.'),
('n3','N',N,.95,14.15,'He thought it was a joke.'),('n4','N',N,.92,15.95,'Then the clock changed.'),
('d2','D',D,1.0,25.0,'Where did he go?'),('s3','S',S,.8,26.45,'Who?'),('d3','D',D,1.05,27.3,'The man under the light!'),('s4','S',S,.8,29.0,'There was nobody there.'),
('n5','N',N,.95,31.3,'Then Daniel saw the poster.'),('n6','N',N,.92,34.1,'He goes missing.'),('n7','N',N,.84,35.6,'Tomorrow.')]
out=[]
for i,who,v,sp,t,w in L:
    a,sr=k.create(w,voice=v,speed=sp,lang='en-us');e=np.where(abs(a)>.012)[0];a=a[max(0,e[0]-300):e[-1]+1800];sf.write(f'EP01/audio/voice/{i}.wav',a,sr);d=len(a)/sr
    env=[float(np.sqrt((a[int(j*sr/30):int((j+1)*sr/30)]**2).mean())) for j in range(int(d*30))];m=max(env);out.append(dict(id=i,who=who,t=t,d=round(d,2),text=w,env=[round(x/m,2) for x in env]));print(i,t,'->',round(t+d,2))
json.dump(out,open('EP01/audio/lines.json','w'))
