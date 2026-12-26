"""Sound made from scratch (no music file, nothing downloaded) + the voice. Writes audio/mix.wav"""
import json,numpy as np,soundfile as sf,pyloudnorm as pl
from scipy.signal import resample_poly,butter,sosfilt
SR=48000;N=SR*20;fx=np.zeros((N,2));rng=np.random.default_rng(4)
def put(a,t,v=1,pan=0):
    i=int(t*SR);a=a[:N-i];fx[i:i+len(a),0]+=a*v*min(1,1-pan);fx[i:i+len(a),1]+=a*v*min(1,1+pan)
T=lambda d:np.arange(int(d*SR))/SR
def hit(f=52,d=.7):t=T(d);return np.sin(2*np.pi*(f*t+f*1.6*(1-np.exp(-t*26))/26))*np.exp(-t*6.5)*np.minimum(1,t*900)
def tick(f=1500):t=T(.05);return np.sin(2*np.pi*f*t)*np.exp(-t*110)*np.minimum(1,t*3000)
def flt(x,lo,hi):return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def whoosh(d,up=True):t=T(d);e=np.sin(np.pi*t/d)**2;n=rng.standard_normal(len(t));a,b=flt(n,250,900),flt(n,1200,5000);k=t/d if up else 1-t/d;return (a*(1-k)+b*k)*e
def bell(f,d=1.1):t=T(d);return (np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*5))*np.exp(-t*4.5)*np.minimum(1,t*500)
put(hit(),0,.75);put(tick(900),0,.35);put(bell(660,.7),.0,.08);put(tick(620),.3,.3)               # start, eye closes
put(bell(880,.5),2.02,.07,-.3)                                                                       # focus on the cross
for i in range(5):put(tick(1250),5.0+i,.10);put(hit(46,.35),5.0+i,.16)                               # calm pulse, stops at 9.5 so it goes quiet
put(hit(40,1.0),10.2,.7)
put(whoosh(.5),11.4,.22);put(bell(523,1.2),11.9,.10,-.2)
put(whoosh(.55),14.05,.16);put(hit(60,.4),14.42,.35)
put(bell(784,1.0),16.0,.08,.3);put(whoosh(.4,False),17.0,.14);put(bell(660,.8),17.4,.07)
put(whoosh(.35),19.62,.07);put(tick(620),19.8,.12)
t=np.arange(N)/SR                                                                                    # soft bed: silent 9.6 to 11.6
env=np.interp(t,[0,.2,9.2,9.6,11.6,12.2,19.7,20],[.6,1,.6,0,0,1,1,.6])
bed=sum(np.sin(2*np.pi*f*t+p)*(1+.25*np.sin(2*np.pi*t*r/20)) for f,p,r in((55,0,2),(82.4,1,3),(110,2,5),(164.8,.5,4)))*.010*env
fx+=bed[:,None]
vo=np.zeros(N)
for i,l in enumerate(json.load(open('audio/vo.json'))):
    a,sr=sf.read(f'audio/vo/{i}.wav');a=resample_poly(a,2,1);k=int(l['t']*SR);a=a[:N-k];vo[k:k+len(a)]+=a*(.11/np.sqrt(np.mean(a[abs(a)>.01]**2)))
vo=sosfilt(butter(2,85,'high',fs=SR,output='sos'),vo)
duck=1-.35*np.convolve(np.abs(vo)>.01,np.ones(4800)/4800,'same');m=fx*.55*duck[:,None]+vo[:,None]
m=m*10**((-14.5-pl.Meter(SR).integrated_loudness(m))/20)
L=10**(-1.8/20);pk=np.abs(m).max(1);w=240;g=np.minimum(1,L/np.maximum(pk,1e-9));from scipy.ndimage import minimum_filter1d,uniform_filter1d
g=uniform_filter1d(minimum_filter1d(g,2*w+1),w);m*=g[:,None];m[-240:]*=np.linspace(1,0,240)[:,None]
sf.write('audio/mix.wav',m,SR,subtype='PCM_24');print('LUFS',round(pl.Meter(SR).integrated_loudness(m),1),'peak dB',round(20*np.log10(abs(m).max()),2))
