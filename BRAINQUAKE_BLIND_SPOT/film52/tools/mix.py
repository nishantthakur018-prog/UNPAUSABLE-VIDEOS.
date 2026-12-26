"""All sound is made here from scratch; the voice is the channel voice. Separate tracks + mix in audio/"""
import json,numpy as np,soundfile as sf,pyloudnorm as pl
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000;DUR=52;N=SR*DUR;rng=np.random.default_rng(6);t=np.arange(N)/SR;T=lambda d:np.arange(int(d*SR))/SR
new=lambda:np.zeros((N,2));fx,mu,at,vo=new(),new(),new(),new()
def put(b,a,s,v=1,pan=0):
    i=int(s*SR);a=a[:N-i];b[i:i+len(a),0]+=a*v*min(1,1-pan);b[i:i+len(a),1]+=a*v*min(1,1+pan)
F=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def hit(f=50,d=1.0,k=5):q=T(d);return np.sin(2*np.pi*(f*q+f*1.7*(1-np.exp(-q*24))/24))*np.exp(-q*k)*np.minimum(1,q*700)
def tick(f=1400,k=110):q=T(.06);return np.sin(2*np.pi*f*q)*np.exp(-q*k)*np.minimum(1,q*3000)
def bell(f,d=1.6,k=3.2):q=T(d);return(np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*2.01*q)*np.exp(-q*3)+.15*np.sin(2*np.pi*f*3.9*q)*np.exp(-q*8))*np.exp(-q*k)*np.minimum(1,q*300)
def whoosh(d,peak=.6,lo=180,hi=3800):
    q=T(d);u=q/d;e=np.where(u<peak,(u/peak)**2.2,((1-u)/(1-peak))**1.6);n=rng.standard_normal(len(q));return(F(n,lo,lo*4)*(1-.6*e)+F(n,hi*.3,hi)*e*.8)*e
# effects
put(fx,hit(48,1.0),0,.9);put(fx,tick(1000),0,.4);put(fx,bell(587,.9,5),.0,.10)
for s in(2.95,4.4,5.9,7.7,10.6,12.6):put(fx,tick(720,70),s,.16)
put(fx,tick(500,60),3.35,.14)
for i in range(12):put(fx,tick(1150),7.9+i,.045);put(fx,hit(44,.3,12),7.9+i,.10)            # quiet pulse while people do the test
put(fx,hit(36,2.2,2.2),20.55,.85);put(fx,whoosh(1.5,.62),20.45,.42);put(fx,bell(1174,1.8,2.6),21.35,.09,.3)
put(fx,whoosh(2.6,.72,120,2400),23.9,.40);put(fx,hit(42,1.5,3),26.1,.45)
put(fx,bell(440,1.4),27.3,.08,.2)
for i in range(46):put(fx,tick(900+1500*rng.random(),70),30.1+1.8*(i/46)**.8,.035,rng.uniform(-.7,.7))   # cells rise
put(fx,bell(659,1.6),33.15,.10)
for i in range(20):put(fx,tick(1700+300*(i%3),90),33.2+i*.085,.075,-.4+i*.02)                 # cells answer the light ...
put(fx,hit(40,1.4,3.2),35.6,.55)                                                               # ... then nothing
put(fx,whoosh(1.8,.55,150,3200),38.0,.42)
q=T(3.4);put(fx,F(rng.standard_normal(len(q)),700,2600)*(.5+.5*np.sin(2*np.pi*11*q))**4*np.sin(np.pi*q/3.4),38.9,.13)       # signals running in the nerve
put(fx,whoosh(1.5,.5,90,1600),40.6,.34);put(fx,bell(784,1.8),42.3,.09,.4);put(fx,whoosh(1.0,.5),43.1,.28);put(fx,bell(988,1.6),44.75,.08)
put(fx,hit(46,1.6,3),46.0,.5);put(fx,tick(720,70),48.8,.14);put(fx,whoosh(.45,.8),51.5,.08)
# music: slow chords, nearly silent during the test, silent before the reveal, resolves at 46 s
def chord(a,b,fs,v,ai=1.5,ao=1.5):
    q=T(b-a);e=np.minimum(1,q/ai)*np.minimum(1,(b-a-q)/ao)
    for i,f in enumerate(fs):
        for k,pan in((-.6,-.5),(.6,.5)):
            f2=f*2**(k*4/1200);w=sum(np.sin(2*np.pi*f2*h*q+i)*h**-1.7 for h in range(1,6));put(mu,w*e*(1+.15*np.sin(2*np.pi*.13*q+i)),a,v/len(fs),pan)
chord(0,7.6,[73.4,110,146.8],.10,.4,2);chord(7,19.7,[73.4,110],.028,2,1)
chord(21.2,30.4,[58.3,116.5,174.6,220],.14,1);chord(29.8,35.7,[65.4,98,155.6,196],.13);chord(35.4,38.6,[55,110,164.8],.10,.6,1);chord(38.2,43.6,[73.4,146.8,174.6,220],.15,.8);chord(43.1,46.3,[65.4,130.8,196,246.9],.14);chord(45.9,52,[73.4,110,146.8,185,220],.17,.3,1.2)
at+=np.stack([F(rng.standard_normal(N),90,420),F(rng.standard_normal(N),90,420)],1)*(np.interp(t,[0,20,21.5,26,38,41,46,47],[.006,.006,.02,.034,.034,.026,.02,.006]))[:,None]
ir=rng.standard_normal((int(1.6*SR),2))*np.exp(-T(1.6)*4.2)[:,None];ir/=np.sqrt((ir**2).sum(0));wet=lambda x,k:x+k*np.stack([fftconvolve(x[:,i],ir[:,i])[:N] for i in(0,1)],1)
fx,mu=wet(fx,.22),wet(mu,.30);gate=np.interp(t,[19.6,19.85,20.5,20.55],[1,0,0,1]);mu*=gate[:,None];at*=gate[:,None]
for i,l in enumerate(json.load(open('data/vo.json'))):
    a,sr=sf.read(f'audio/vo/{i:02d}.wav');a=resample_poly(a,2,1);put(vo,a*(.12/np.sqrt(np.mean(a[abs(a)>.01]**2))),l['t'])
hp=butter(2,80,'high',fs=SR,output='sos');vo=sosfilt(hp,vo,axis=0);duck=1-.42*np.convolve(np.abs(vo[:,0])>.008,np.ones(9600)/9600,'same')
parts=dict(voice=vo,music=mu*duck[:,None]*.85,effects=fx*.5*(1-(1-duck)*.5)[:,None],atmosphere=at*duck[:,None]);m=sum(parts.values());G=10**((-14.5-pl.Meter(SR).integrated_loudness(m))/20);m*=G
w=240;g=uniform_filter1d(minimum_filter1d(np.minimum(1,.80/np.maximum(np.abs(m).max(1),1e-9)),2*w+1),w);m*=g[:,None];m[-480:]*=np.linspace(1,0,480)[:,None]
sf.write('audio/mix.wav',m,SR,subtype='PCM_16')
for k,p in parts.items():sf.write(f'audio/{k}.flac',np.clip(p*G,-1,1),SR)
print('LUFS',round(pl.Meter(SR).integrated_loudness(m),1),'peak',round(20*np.log10(abs(m).max()),2),{k:round(pl.Meter(SR).integrated_loudness(p*G+1e-9),1) for k,p in parts.items()})
