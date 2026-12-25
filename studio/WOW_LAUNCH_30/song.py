# song.py: an original 30 s retro sci-fi track, 120 BPM -> song.mp3
import numpy as np,soundfile as sf,subprocess,os
from scipy.signal import butter,sosfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__)); SR=48000; N=30*SR; B=.5; rng=np.random.default_rng(7); D=np.zeros((N,2)); Wt=np.zeros((N,2))
f=lambda m:440*2**((m-69)/12); lp=lambda x,c,o=2:sosfilt(butter(o,c,fs=SR,output='sos'),x,axis=0); hp=lambda x,c:sosfilt(butter(2,c,'hp',fs=SR,output='sos'),x,axis=0)
def put(x,t,g=1,pan=0,wet=0):
    p=int(t*SR); x=x[:max(0,N-p)]; y=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*1.41*g; D[p:p+len(x)]+=y; Wt[p:p+len(x)]+=y*wet
T=lambda d:np.arange(int(d*SR))/SR
saw=lambda ph:2*(ph%1)-1
def kick(): t=T(.35); return np.sin(2*np.pi*(48*t+110*.03*(1-np.exp(-t/.03))))*np.exp(-t/.11)
def snare(): t=T(.25); return hp(rng.normal(size=len(t)),1200)*np.exp(-t/.06)*.35+np.sin(2*np.pi*185*t)*np.exp(-t/.05)*.5
def hat(o=0): t=T(.18); return hp(rng.normal(size=len(t)),7500)*np.exp(-t/(.07 if o else .02))*.3
def tick(h): t=T(.05); return np.sin(2*np.pi*h*t)*np.exp(-t/.006)
def bass(m,d): t=T(d); x=saw(f(m)*t)+.7*saw(f(m)*1.004*t+.3)+.6*np.sin(np.pi*f(m)*t); e=np.exp(-t/.16); a=lp(x,380); b=lp(x,1500); return np.tanh(1.3*(a+b*e*.7))*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.02)*.5
def strg(ms,d): t=T(d); w=np.sin(2*np.pi*5.2*t)*.003; x=sum(saw(f(m)*(1+q)*t+w*f(m)/12+rng.random()) for m in ms for q in(-.004,.004)); return hp(lp(x,2300),220)*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.3)*.07
def ther(notes,t0):   # theremin: one gliding sine voice
    d=sum(n[1] for n in notes)+.4; t=T(d); tgt=np.concatenate([np.full(int(n[1]*SR),n[0],float) for n in notes]+[np.full(len(t),notes[-1][0],float)])[:len(t)]; k=np.exp(-np.arange(SR//4)/(SR*.035)); m=fftconvolve(np.r_[np.full(SR//4,tgt[0]),tgt],k/k.sum())[SR//4:SR//4+len(t)]+.22*np.sin(2*np.pi*5.8*t); ph=np.cumsum(f(m))/SR; x=np.sin(2*np.pi*ph)+.22*np.sin(4*np.pi*ph)+.06*np.sin(6*np.pi*ph); put(x*np.minimum(1,t/.06)*np.minimum(1,(d-t)/.35)*.2,t0,1,.15,.8)
def hit(t,g=1): x=T(2.2); put(np.sin(2*np.pi*(36*x+60*.06*(1-np.exp(-x/.06))))*np.exp(-x/.5),t,.9*g); n=rng.normal(size=len(x)); put(lp(n,3500)*np.exp(-x/.18)*.4,t,g,0,.7); put(strg([50,57,62,65,69,74],1.2)*2*np.exp(-T(1.2)/.4),t,g,0,.5)
def rise(t,d): x=T(d); n=rng.normal(size=len(x)); u=x/d; put((lp(n,900)*(1-u)+hp(n,1500)*u)*u**2.2*.35,t,1,0,.4)
CH=[[50,[62,65,69]],[46,[62,65,70]],[43,[62,67,70]],[45,[61,64,69]]]   # Dm Bb Gm A
QUIET=lambda t:16.5<=t<17 or 20<=t<22
for b in range(60):
    t=b*B; r,c=CH[b//4%4]; full=4<=t<16.5 or 17<=t<20 or 22<=t<27
    if t>=27.5: continue
    if QUIET(t): put(tick(2100 if b%2 else 1700),t,.35,0,.5); continue
    if full:
        put(kick(),t,.95 if b%2==0 else .55)
        if b%2: put(snare(),t,.75,0,.15)
        for q in range(2): put(hat(q),t+q*.25,.6 if q else .4,.25)
    else: put(kick(),t,.7); put(tick(2100),t,.25,0,.3)
    for q,(m,v) in enumerate([(0,1),(12,.7)]): put(bass(r-12+m,.23),t+q*.25,.62*v if t>=2 else .4*v)
    if b%4==0 and t>=4: put(strg(c,2.05 if t not in(16,18) else 1.2),t,1,-.1,.5)
M=[62,65,72,74,69,60]                         # the six readings, as six notes
ther([(m,.5) for m in M],4.5); ther([(m,.25) for m in M]+[(74,.5)],10); ther([(m+12,.33) for m in(62,65,69,74)],14); ther([(74,.7),(69,.4),(62,.4)],15.0)
ther([(62,1),(65,1),(74,1.6)],22); ther([(62,.25),(65,.25),(72,.25),(74,1.6)],27.25)
rise(2.5,1.5); rise(10,2); rise(25,2)
for t,g in((0,.55),(4,1),(12,.9),(22,.5),(27,1.05)): hit(t,g)
ir=rng.normal(size=(int(1.8*SR),2))*np.exp(-np.arange(int(1.8*SR))/SR/.45)[:,None]; ir=hp(lp(ir,4500),250); ir/=np.sqrt((ir**2).sum(0))
X=D+fftconvolve(Wt,ir,axes=0)[:N]*.35; X[int(20*SR):int(22*SR)]*=.6; X=np.tanh(X*.9); X[-int(.6*SR):]*=np.linspace(1,0,int(.6*SR))[:,None]
sf.write(H+'/audio/song.wav',X/np.abs(X).max()*.8,SR); subprocess.run(['ffmpeg','-y','-v','error','-i',H+'/audio/song.wav','-af','loudnorm=I=-15:TP=-1.5','-ar','48000','-b:a','256k',H+'/song.mp3'],check=True)
