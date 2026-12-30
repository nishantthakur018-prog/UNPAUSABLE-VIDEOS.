"""Sound made from scratch (no music file, nothing downloaded) + the voice. Writes audio/mix.wav (24 s)"""
import json,numpy as np,soundfile as sf,pyloudnorm as pl
from scipy.signal import resample_poly,butter,sosfilt
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000;LEN=24;N=SR*LEN;fx=np.zeros((N,2));rng=np.random.default_rng(11)
def put(a,t,v=1,pan=0):
    i=int(t*SR)
    if i>=N:return
    a=a[:N-i];fx[i:i+len(a),0]+=a*v*min(1,1-pan);fx[i:i+len(a),1]+=a*v*min(1,1+pan)
T=lambda d:np.arange(int(d*SR))/SR
def hit(f=52,d=.7):t=T(d);return np.sin(2*np.pi*(f*t+f*1.6*(1-np.exp(-t*26))/26))*np.exp(-t*6.5)*np.minimum(1,t*900)
def flt(x,lo,hi):return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def whoosh(d,up=True):t=T(d);e=np.sin(np.pi*t/d)**2;n=rng.standard_normal(len(t));a,b=flt(n,250,900),flt(n,1200,5000);k=t/d if up else 1-t/d;return (a*(1-k)+b*k)*e
def bell(f,d=1.1):t=T(d);return (np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*5))*np.exp(-t*4.5)*np.minimum(1,t*500)
def tick(f=1800):t=T(.06);return np.sin(2*np.pi*f*t)*np.exp(-t*90)
def rise(f0,f1,d):t=T(d);f=f0+(f1-f0)*t/d;return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**2
put(hit(),0,.5);put(bell(660,.6),0,.06)
put(whoosh(.6),3.1,.22);put(tick(),3.95,.25,-.3);put(tick(),4.05,.25,.3);put(bell(784,1.2),3.4,.10)
put(whoosh(.55,False),6.0,.2);put(hit(46,.6),6.5,.4)
put(hit(40,1.1),8.9,.7);put(bell(523,.9),8.95,.06)
put(whoosh(1.6),10.2,.16)
put(rise(220,330,1.0),12.3,.05,-.4);put(hit(50,.5),12.45,.3,-.3)
put(rise(196,392,1.0),14.7,.05,.4);put(hit(50,.5),14.75,.3,.3)
put(hit(36,1.3),17.15,.6);put(rise(300,520,1.2),17.6,.05,.3)
put(bell(587,1.2),19.9,.07);put(whoosh(.5),22.05,.15);put(bell(660,.8),22.1,.06);put(whoosh(.45,False),23.4,.12)
t=np.arange(N)/SR
env=np.interp(t,[0,.2,8.8,9.0,10.2,17,17.2,24],[.8,1,1,.3,1,1,.6,.8])
bed=sum(np.sin(2*np.pi*f*t+p)*(1+.25*np.sin(2*np.pi*t*r/LEN)) for f,p,r in((55,0,2),(82.4,1,3),(110,2,5),(164.8,.5,4)))*.010*env
fx+=bed[:,None]
vo=np.zeros(N)
for i,l in enumerate(json.load(open('audio/vo.json'))):
    a,sr=sf.read(f'audio/vo/{i}.wav');a=resample_poly(a,2,1);k=int(l['t']*SR);a=a[:N-k];vo[k:k+len(a)]+=a*(.11/np.sqrt(np.mean(a[abs(a)>.01]**2)))
vo=sosfilt(butter(2,85,'high',fs=SR,output='sos'),vo)
duck=1-.35*np.convolve(np.abs(vo)>.01,np.ones(4800)/4800,'same');m=fx*.55*duck[:,None]+vo[:,None]
m=m*10**((-14.5-pl.Meter(SR).integrated_loudness(m))/20)
L=10**(-1.8/20);pk=np.abs(m).max(1);w=240;g=np.minimum(1,L/np.maximum(pk,1e-9))
g=uniform_filter1d(minimum_filter1d(g,2*w+1),w);m*=g[:,None];m[-240:]*=np.linspace(1,0,240)[:,None];m[:240]*=np.linspace(0,1,240)[:,None]
sf.write('audio/mix.wav',m,SR,subtype='PCM_24');print('LUFS',round(pl.Meter(SR).integrated_loudness(m),1),'peak dB',round(20*np.log10(abs(m).max()),2))
