# voice.py <scratch>: script.txt (id|anchor word index|word|beat it lands on|line) -> voiceover.wav + words.json. Stand-in voice; word times by speech recognition.
import sys,os,json; S=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); src=open(H+'/../WOW_SIGNAL_V2/voice.py').read().split('t=LEAD; cues')[0]; exec(src)
SR=24000; out=np.zeros(30*SR); W=[]; end=0
for L in open(H+'/script.txt'):
    i,n,a_,beat,x=L.strip().split('|'); a,sr=k.create(x,voice=V,speed=1.04,lang='en-us'); w=np.where(np.abs(a)>.006)[0]; a=a[max(0,w[0]-240):w[-1]+1600]; a[-800:]*=np.linspace(1,0,800)
    ws,h=words(a,sr,x); n=int(n); assert ws[n][0]==a_,(ws[n],a_); t=float(beat)-(ws[n][1] if n else .02)
    print(f"{t:6.2f}-{t+len(a)/sr:6.2f} {'OVERLAP' if t<end else ''} {x} > {h}"); end=t+len(a)/sr; p=int(t*sr); out[p:p+len(a)]+=a
    T=[t+u for _,u in ws]+[end]
    W+=[dict(word=w,start=round(T[j],3),end=round(min(T[j+1],end),3),line=i) for j,(w,_) in enumerate(ws)]
sf.write(H+'/voiceover.wav',out/np.abs(out).max()*.8,SR); json.dump(dict(source='NeMo CTC speech recognition (stand-in until WhisperX can run)',words=W),open(H+'/words.json','w'),indent=1)
