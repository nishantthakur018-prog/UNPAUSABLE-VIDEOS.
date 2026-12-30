"""All sound for episode 1, made from scratch (no downloads). Also saves the siren that every episode reuses: shared/audio/siren_317.wav"""
import json,os,numpy as np,soundfile as sf,pyloudnorm as pl
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000;DUR=40;N=SR*DUR;R=np.random.default_rng(317);t=np.arange(N)/SR;T=lambda d:np.arange(int(d*SR))/SR;os.makedirs('shared/audio',exist_ok=True)
F=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x);LP=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=SR,output='sos'),x);new=lambda:np.zeros((N,2));no=lambda d:R.standard_normal(int(d*SR))
def put(b,a,s,v=1,pan=0):
    i=int(s*SR);j=max(0,-i);i=max(i,0);a=a[j:][:N-i]
    if len(a):b[i:i+len(a),0]+=a*v*min(1,1-pan);b[i:i+len(a),1]+=a*v*min(1,1+pan)
def room(d,k,seed,lo=150,hi=6000):r=np.random.default_rng(seed);x=r.standard_normal((int(d*SR),2))*np.exp(-T(d)*k)[:,None];x=np.stack([F(x[:,i],lo,hi) for i in(0,1)],1);return x/np.sqrt((x**2).sum(0))
def wet(x,ir,k,dry=1):return dry*x+k*np.stack([fftconvolve(x[:,i],ir[:,i])[:len(x)] for i in(0,1)],1)
STREET,DINER=room(2.4,2.6,1,200,3200),room(.45,14,2)
# THE SIREN: old hand-made town siren, far away. Four pushes and a rest, the rhythm of an alarm clock (explained in episode 6)
q=T(12.);rise=1-np.exp(-q*2.1);beat=q%2.0;push=np.zeros_like(q)
for i in range(4):push+=np.exp(-((beat-.22-i*.40)/.125)**2)
f=(262+170*rise)*(1+.035*(push-.5))+1.5*np.sin(2*np.pi*4.7*q);ph=2*np.pi*np.cumsum(f)/SR;s=sum(np.sin(ph*h+h)*a for h,a in((1,1),(2,.55),(3,.42),(4,.16),(5,.12),(7,.05)))+.5*sum(np.sin(ph*1.189*h)*a for h,a in((1,1),(2,.4),(3,.25)))
s=np.tanh(s*.9)*(.42+.58*np.minimum(push,1))*np.minimum(1,q/.5)*(.93+.07*np.sin(2*np.pi*.7*q));s=F(s,230,2100);sir=np.stack([s,np.roll(s,int(.011*SR))],1);sir=wet(sir,STREET,.75,.55);sir/=abs(sir).max()/.8;sf.write('shared/audio/siren_317.wav',sir,SR)
fx,at,mu,vo=new(),new(),new(),new();G1,G2=3.5,22.6;SS=17.55                # SS = second the siren starts; both disappearances happen SS->G2 = 5.05 s into it
def siren(a,b,off,v,lp=None):                                               # plays the same recording; cut dead at b
    x=sir[int(off*SR):int((off+b-a)*SR)].copy();n=int(.012*SR);x[-n:]*=np.linspace(1,0,n)[:,None]
    if off>.1:x[:200]*=np.linspace(0,1,200)[:,None]
    if lp is not None:x=np.stack([LP(x[:,i],lp) for i in(0,1)],1)
    i=int(a*SR);fx[i:i+len(x)]+=x*v
OFF=G2-SS-G1;siren(0,G1+.02,OFF,.42);siren(SS,20.3,0,.26,900);siren(20.3,G2+.02,20.3-SS,.30,1100);siren(39.0,40,OFF-1.0,.42)
def steps(a,b,p,v,wetf=1,pan=0):
    x=a
    while x<b:
        d=.16;h=F(no(d),90,700)*np.exp(-T(d)*38)+wetf*.35*F(no(d),1400,5200)*np.exp(-T(d)*26)*np.minimum(1,T(d)*60);put(fx,h,x+R.uniform(-.012,.012),v*R.uniform(.8,1.1),pan);x+=p
def hit(f=46,d=1.4,k=3.5):z=T(d);return np.sin(2*np.pi*(f*z+f*.8*(1-np.exp(-z*22))/22))*np.exp(-z*k)*np.minimum(1,z*500)
def ring(fs,d,k,v=1):z=T(d);return sum(np.sin(2*np.pi*f*z+i)*np.exp(-z*k*(1+i*.5))*a for i,(f,a) in enumerate(fs))*np.minimum(1,z*2500)*v
buzz=lambda d:np.tanh(4*np.sin(2*np.pi*60*T(d)))*.3+F(no(d),2500,7000)*.5
def zap(t0,v):                                                              # tired lamp
    for a,b in((-1.30,-1.24),(-1.02,-.97),(-.92,-.88),(-.55,-.42),(-.36,-.30),(-.07,.0),(.20,.24),(.24,.31)):put(fx,F(buzz(b-a+.02),300,6000)*np.hanning(int((b-a+.02)*SR))**.4,t0+a,v);put(fx,ring([(2300,1),(3900,.5)],.05,90),t0+a,v*.5)
zap(G1,.10);zap(G2,.045);zap(38.95,.09)
put(fx,hit(41,2.2,2.0),G1+.02,.55);put(fx,hit(41,2.0,2.2),G2+.02,.6)
steps(4.15,6.45,.55,.24);steps(8.95,9.35,.5,.10,.2)
put(fx,ring([(2093,1),(2637,.7),(4186,.4)],1.1,4.5),6.5,.045,.3);put(fx,F(no(.7),120,420)*np.hanning(int(.7*SR))*(1+.8*np.sin(2*np.pi*23*T(.7))),6.45,.10)      # bell and door
for i in range(9):put(fx,ring([(1500 if i%2 else 1900,1),(3300,.5)],.03,150),9+i,.022,.2)                                            # clock
for i in range(4):put(fx,ring([(1500 if i%2 else 1900,1),(3300,.5)],.03,150),13.0+i,.03+.012*i,.1)
put(fx,F(no(.10),400,3800)*np.exp(-T(.1)*45),16.86,.5);put(fx,F(no(.08),700,5000)*np.exp(-T(.08)*60),16.97,.75);put(fx,hit(52,1.2,4),16.97,.55)
SP=18.95;L=[(1720,1),(3480,.8),(5230,.55),(7410,.3)];tf=(2*(.885-.15)/9.8)**.5
for d,v,r in((tf,.20,1),(tf+.2755,.12,1.02),(tf+.40,.07,.98),(tf+.47,.045,1.04),(tf+.52,.03,1)):put(fx,ring([(f*r,a) for f,a in L],.9,7),SP+d,v,.15)
put(fx,F(no(.6),120,500)*np.hanning(int(.6*SR)),23.42,.16);put(fx,ring([(2093,1),(2637,.7),(4186,.4)],1.4,3.5),23.5,.07,-.3);steps(23.55,25.6,.345,.34);steps(31.1,32.7,.62,.18)
for a,v in((34.0,.05),(35.4,.09)):put(fx,F(no(.5),900,6000)*np.hanning(int(.5*SR))**2,a,v)                                              # paper
for i in range(5):put(fx,hit(48,.25,16),37.1+i*.42*(1-.03*i),.42);put(fx,hit(42,.25,16),37.25+i*.42*(1-.03*i),.28)                       # heart
put(fx,hit(36,2.4,1.7),35.62,.65)
out=lambda pts:np.interp(t,*zip(*pts))
rain=np.stack([F(R.standard_normal(N),900,7000)+.8*F(R.standard_normal(N),200,900) for _ in(0,1)],1);wind=np.stack([F(R.standard_normal(N),70,300) for _ in(0,1)],1)*(1+.5*np.sin(2*np.pi*t/8))[:,None]
o=out([(0,1),(8.93,1),(8.97,.13),(23.38,.13),(23.44,1),(40,1)]);at+=(rain*.012+wind*.055)*o[:,None];hum=sum(np.sin(2*np.pi*f*t)*a for f,a in((60,1),(120,.7),(180,.25)))*.006;at+=(hum*(1-o))[:,None]
cof=F(R.standard_normal(N),300,1600)*(1+.6*np.sin(2*np.pi*3.1*t)*np.sin(2*np.pi*.9*t));at+=(cof*.010*out([(0,0),(8.95,0),(9,1),(16.9,1),(17.0,0),(40,0)]))[:,None]          # coffee machine stops when the clock turns
def drone(a,b,fs,v,ai=1.2,ao=.8):
    z=T(b-a);e=np.minimum(1,z/ai)*np.minimum(1,(b-a-z)/ao)
    for i,f0 in enumerate(fs):
        for c,p in((-5,-.6),(5,.6)):put(mu,sum(np.sin(2*np.pi*f0*2**(c/1200)*h*z+i+h)*h**-1.6 for h in range(1,7))*e*(1+.25*np.sin(2*np.pi*.11*z+i)),a,v/len(fs),p)
drone(4.2,8.95,[55,82.4,130.8],.07);drone(8.9,16.95,[49,73.4],.06,1.5,.05);drone(17.4,22.6,[46.2,69.3,98,103.8],.10,4.5,.02);drone(24.2,31,[55,58.3,110],.07,1.5);drone(31,35.6,[49,73.4,116.5],.09,1,.03);drone(35.62,39,[41.2,61.7,87.3,92.5,123.5],.15,.25,.02)
dead=out([(0,1),(3.5,1),(3.53,.12),(3.95,.12),(4.15,1),(22.6,1),(22.63,.15),(23.35,.15),(23.42,1),(40,1)]);at*=dead[:,None];lp=out([(0,1),(40,1)])
for l in json.load(open('EP01/audio/lines.json')):
    a,sr=sf.read(f"EP01/audio/voice/{l['id']}.wav");a=resample_poly(a,2,1);a*=.12/np.sqrt(np.mean(a[abs(a)>.01]**2));b=np.zeros((len(a)+int(1.2*SR),2));b[:len(a)]=a[:,None]
    if l['who']=='S':b=np.stack([F(b[:,i],110,7000,1)*1.15 for i in(0,1)],1)
    if l['who']!='N':b=wet(b,DINER if 8.9<l['t']<20 else STREET,.42 if 8.9<l['t']<20 else .16)
    if l['id']=='d3':b*=1.0
    i=int(l['t']*SR);e=min(N,i+len(b));vo[i:e]+=b[:e-i]
vo=sosfilt(butter(2,75,'high',fs=SR,output='sos'),vo,axis=0);env=np.convolve(np.abs(vo[:,0])>.012,np.ones(9600)/9600,'same');duck=1-.50*env
fx2=wet(fx,STREET,.10);n=int(.02*SR)
parts=dict(voice=vo,music=mu*duck[:,None],effects=fx2*.62*(1-.45*env)[:,None],atmosphere=at*(1-.25*env)[:,None]);m=sum(parts.values());G=10**((-14.5-pl.Meter(SR).integrated_loudness(m))/20);m*=G
w=240;g=uniform_filter1d(minimum_filter1d(np.minimum(1,.80/np.maximum(np.abs(m).max(1),1e-9)),2*w+1),w);m*=g[:,None];sf.write('EP01/audio/mix.wav',m,SR,subtype='PCM_16')
for k,p in parts.items():sf.write(f'EP01/audio/{k}.flac',np.clip(p*G,-1,1),SR)
print('LUFS',round(pl.Meter(SR).integrated_loudness(m),1),'peak',round(20*np.log10(abs(m).max()),2),{k:round(pl.Meter(SR).integrated_loudness(p*G+1e-9),1) for k,p in parts.items()},'loudest join jump',round(float(abs(m[0]-m[-1]).max()),3))
