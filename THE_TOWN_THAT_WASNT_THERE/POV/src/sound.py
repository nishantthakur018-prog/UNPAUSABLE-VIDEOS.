"""All sound for the through-his-eyes episode, made from scratch (no downloads, no narrator). The siren is the shared one: shared/audio/siren_317.wav"""
import json,os,numpy as np,soundfile as sf,pyloudnorm as pl
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000;DUR=45.4;N=int(SR*DUR);R=np.random.default_rng(317);t=np.arange(N)/SR;T=lambda d:np.arange(int(d*SR))/SR;os.makedirs('shared/audio',exist_ok=True)
F=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x);LP=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=SR,output='sos'),x);new=lambda:np.zeros((N,2));no=lambda d:R.standard_normal(int(d*SR))
def put(b,a,s,v=1,pan=0):
    i=int(s*SR);j=max(0,-i);i=max(i,0);a=a[j:][:N-i]
    if len(a):b[i:i+len(a),0]+=a*v*min(1,1-pan);b[i:i+len(a),1]+=a*v*min(1,1+pan)
def room(d,k,seed,lo=150,hi=6000):r=np.random.default_rng(seed);x=r.standard_normal((int(d*SR),2))*np.exp(-T(d)*k)[:,None];x=np.stack([F(x[:,i],lo,hi) for i in(0,1)],1);return x/np.sqrt((x**2).sum(0))
def wet(x,ir,k,dry=1):return dry*x+k*np.stack([fftconvolve(x[:,i],ir[:,i])[:len(x)] for i in(0,1)],1)
STREET,DINER=room(2.4,2.6,1,200,3200),room(.45,14,2)
sir=sf.read('shared/audio/siren_317.wav')[0]
J=json.load(open('POV/src/time.json'));G1,G2,CLK,SS,END=J['gone1'],J['gone2'],J['clock'],J['siren'],J['end'];IN,OUTD=10.0,G2+1.15   # IN/OUTD: through the diner door
fx,at,mu,vo=new(),new(),new(),new()
def siren(a,b,off,v,lp=None):                                               # plays the same recording; cut dead at b
    x=sir[int(off*SR):int((off+b-a)*SR)].copy();n=int(.012*SR);x[-n:]*=np.linspace(1,0,n)[:,None]
    if off>.1:x[:200]*=np.linspace(0,1,200)[:,None]
    if lp is not None:x=np.stack([LP(x[:,i],lp) for i in(0,1)],1)
    i=int(a*SR);fx[i:i+len(x)]+=x*v
siren(0,G1+.02,1.5,.34,1300);siren(SS,G2-2.4,0,.24,900);siren(G2-2.4,G2+.02,G2-2.4-SS,.36,1500)
def steps(a,b,p,v,wetf=1,pan=0):
    x=a
    while x<b:
        d=.16;h=F(no(d),90,700)*np.exp(-T(d)*38)+wetf*.35*F(no(d),1400,5200)*np.exp(-T(d)*26)*np.minimum(1,T(d)*60);put(fx,h,x+R.uniform(-.012,.012),v*R.uniform(.8,1.1),pan);x+=p
def hit(f=46,d=1.4,k=3.5):z=T(d);return np.sin(2*np.pi*(f*z+f*.8*(1-np.exp(-z*22))/22))*np.exp(-z*k)*np.minimum(1,z*500)
def ring(fs,d,k,v=1):z=T(d);return sum(np.sin(2*np.pi*f*z+i)*np.exp(-z*k*(1+i*.5))*a for i,(f,a) in enumerate(fs))*np.minimum(1,z*2500)*v
buzz=lambda d:np.tanh(4*np.sin(2*np.pi*60*T(d)))*.3+F(no(d),2500,7000)*.5
def zap(t0,v):                                                              # tired lamp
    for a,b in((-1.30,-1.24),(-1.02,-.97),(-.92,-.88),(-.55,-.42),(-.36,-.30),(-.07,.0),(.20,.24),(.24,.31)):put(fx,F(buzz(b-a+.02),300,6000)*np.hanning(int((b-a+.02)*SR))**.4,t0+a,v);put(fx,ring([(2300,1),(3900,.5)],.05,90),t0+a,v*.5)
zap(G1,.10);zap(G2,.05);zap(END-.72,.09)
put(fx,hit(41,2.2,2.0),G1+.02,.5);put(fx,hit(41,2.0,2.2),G2+.02,.6)
steps(3.85,8.1,.47,.26);steps(8.6,9.3,.62,.13);steps(10.2,12.3,.49,.12,.1);steps(18.2,18.9,.6,.05,.1);steps(CLK+3.2,CLK+5.2,.5,.12,.1);steps(G2+1.0,OUTD+.1,.36,.2,.1);steps(OUTD+.2,G2+3.5,.33,.42);steps(G2+4.1,G2+4.9,.55,.16);steps(G2+8.8,G2+11.6,.5,.24)
def bell(x,v,p):put(fx,ring([(2093,1),(2637,.7),(4186,.4)],1.4,3.8),x,v,p);put(fx,F(no(.7),120,420)*np.hanning(int(.7*SR))*(1+.8*np.sin(2*np.pi*23*T(.7))),x-.1,.11)
bell(IN-.05,.05,.2);bell(OUTD,.07,.1);put(fx,hit(70,.3,14),OUTD+.02,.3)
def breath(x,d,v,out):                                                  # his own breath: we are inside his head
    n=int(d*SR);e=np.sin(np.pi*np.linspace(0,1,n)**(.7 if out else 1.4))**1.6;b=F(no(d+.01)[:n],260,1500)+(.35 if out else .7)*F(no(d+.01)[:n],1500,4200);put(fx,b*e,x,v)
def breathe(a,b,p,v):
    x=a
    while x<b:breath(x,p*.42,v*.75,0);breath(x+p*.48,p*.5,v,1);x+=p*R.uniform(.94,1.06)
breathe(4.1,6.9,1.5,.075);breathe(10.4,11.8,1.6,.05);breathe(CLK+.6,SS+1.6,1.3,.06);breathe(CLK+3.4,G2-.7,1.35,.06);breathe(G2+1.3,G2+4.1,.62,.17);breathe(G2+6.85,G2+7.2,.7,.10);breathe(G2+8.2,G2+11.5,1.0,.10);breath(G2+12.6,.5,.15,0);breathe(G2+14.0,END-1.3,.8,.12)
for i in range(11):put(fx,ring([(1500 if i%2 else 1900,1),(3300,.5)],.03,150),IN+.5+i,.02+.0022*i,.2)
put(fx,F(no(.10),400,3800)*np.exp(-T(.1)*45),CLK-.06,.5);put(fx,F(no(.08),700,5000)*np.exp(-T(.08)*60),CLK+.06,.75);put(fx,hit(52,1.2,4),CLK+.06,.55)
SP=CLK+2.2;tf=(2*(.885-.15)/9.8)**.5
for d,v,r in((tf*2,.24,1),(tf*2+.34,.13,1.02),(tf*2+.49,.08,.98),(tf*2+.58,.045,1.04),(tf*2+.64,.03,1)):put(fx,ring([(f*r,a) for f,a in((1720,1),(3480,.8),(5230,.55),(7410,.3))],1.1,6),SP+d,v,.1)
put(fx,F(no(.9),300,2600)*np.linspace(0,1,int(.9*SR))**2.5,SP-.1,.05)
for a,v in((G2+11.0,.05),(G2+12.4,.09)):put(fx,F(no(.5),900,6000)*np.hanning(int(.5*SR))**2,a,v)
x=G2+9.8;p=.95
while x<END-.9:put(fx,hit(48,.25,16),x,.40);put(fx,hit(42,.25,16),x+.17,.27);x+=p;p=max(.52,p*.955)
put(fx,hit(36,2.4,1.7),G2+13.05,.75)
out=lambda pts:np.interp(t,*zip(*pts))
rain=np.stack([F(R.standard_normal(N),900,7000)+.8*F(R.standard_normal(N),200,900) for _ in(0,1)],1);wind=np.stack([F(R.standard_normal(N),70,300) for _ in(0,1)],1)*(1+.5*np.sin(2*np.pi*t/8))[:,None]
o=out([(0,.3),(3.6,.3),(3.8,1),(IN-.03,1),(IN+.06,.13),(OUTD,.13),(OUTD+.08,1),(46,1)]);at+=(rain*.013+wind*.055)*o[:,None];hum=sum(np.sin(2*np.pi*f*t)*a for f,a in((60,1),(120,.7),(180,.25)))*.006;at+=(hum*(1-o))[:,None]
cof=F(R.standard_normal(N),300,1600)*(1+.6*np.sin(2*np.pi*3.1*t)*np.sin(2*np.pi*.9*t));at+=(cof*.010*out([(0,0),(IN,0),(IN+.05,1),(CLK,1),(CLK+.1,0),(46,0)]))[:,None]
def drone(a,b,fs,v,ai=1.2,ao=.8):
    z=T(b-a);e=np.minimum(1,z/ai)*np.minimum(1,(b-a-z)/ao)
    for i,f0 in enumerate(fs):
        for c,p in((-5,-.6),(5,.6)):put(mu,sum(np.sin(2*np.pi*f0*2**(c/1200)*h*z+i+h)*h**-1.6 for h in range(1,7))*e*(1+.25*np.sin(2*np.pi*.11*z+i)),a,v/len(fs),p)
drone(3.9,IN,[55,82.4,130.8],.06);drone(IN,CLK,[49,73.4],.055,1.5,.05);drone(CLK+.6,G2,[46.2,69.3,98,103.8],.10,5,.02);drone(G2+1.5,G2+4.2,[55,58.3,110,116.5],.11,.6);drone(G2+7.6,G2+13,[49,73.4,116.5],.09,2,.03);drone(G2+13.05,END-.05,[41.2,61.7,87.3,92.5,123.5],.15,.25,.02)
dead=out([(0,1),(G1,1),(G1+.03,.10),(3.7,.10),(3.95,1),(G2,1),(G2+.03,.15),(G2+.8,.15),(G2+1.1,1),(G2+7.2,1),(G2+7.35,.35),(G2+8,.35),(G2+8.4,1),(46,1)]);at*=dead[:,None]
for l in J['lines']:
    a,sr=sf.read(f"POV/audio/{l['id']}.wav");a*=.12/np.sqrt(np.mean(a[abs(a)>.01]**2))*(.92 if l['who']=='D' else 1);b=np.zeros((len(a)+int(1.2*SR),2));b[:len(a)]=a[:,None];ins=IN<l['t']<OUTD
    if l['who']=='S':b=wet(b,DINER if ins else STREET,.40 if ins else .16)                       # he stands in front of us
    else:b=wet(np.stack([b[:,i]+.35*LP(b[:,i],320) for i in(0,1)],1),DINER if ins else STREET,.14 if ins else .07)          # our own voice: close, in the chest
    i=int(l['t']*SR);e=min(N,i+len(b));vo[i:e]+=b[:e-i]
cut=out([(0,1),(END-.02,1),(END,0),(46,0)])[:,None];fx*=cut;at*=cut;mu*=cut
vo=sosfilt(butter(2,75,'high',fs=SR,output='sos'),vo,axis=0);env=np.convolve(np.abs(vo[:,0])>.012,np.ones(9600)/9600,'same');duck=1-.50*env
fx2=wet(fx,STREET,.10);n=int(.02*SR)
parts=dict(voice=vo,music=mu*duck[:,None],effects=fx2*.62*(1-.45*env)[:,None],atmosphere=at*(1-.25*env)[:,None]);m=sum(parts.values());G=10**((-14.5-pl.Meter(SR).integrated_loudness(m))/20);m*=G
w=240;g=uniform_filter1d(minimum_filter1d(np.minimum(1,.80/np.maximum(np.abs(m).max(1),1e-9)),2*w+1),w);m*=g[:,None];sf.write('POV/audio/mix.wav',m,SR,subtype='PCM_16')
for k,p in parts.items():sf.write(f'POV/audio/{k}.flac',np.clip(p*G,-1,1),SR)
print('LUFS',round(pl.Meter(SR).integrated_loudness(m),1),'peak',round(20*np.log10(abs(m).max()),2),{k:round(pl.Meter(SR).integrated_loudness(p*G+1e-9),1) for k,p in parts.items()},'loudest join jump',round(float(abs(m[0]-m[-1]).max()),3))
