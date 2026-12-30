"""Sound made from scratch (no music file, nothing downloaded) + the voice. Writes audio/mix.wav (25 s)"""
import json,numpy as np,soundfile as sf,pyloudnorm as pl
from scipy.signal import resample_poly,butter,sosfilt
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000;LEN=25;N=SR*LEN;fx=np.zeros((N,2));rng=np.random.default_rng(7)
def put(a,t,v=1,pan=0):
    i=int(t*SR)
    if i>=N:return
    a=a[:N-i];fx[i:i+len(a),0]+=a*v*min(1,1-pan);fx[i:i+len(a),1]+=a*v*min(1,1+pan)
T=lambda d:np.arange(int(d*SR))/SR
def hit(f=52,d=.7):t=T(d);return np.sin(2*np.pi*(f*t+f*1.6*(1-np.exp(-t*26))/26))*np.exp(-t*6.5)*np.minimum(1,t*900)
def thud(f,d=.22):t=T(d);n=rng.standard_normal(len(t));return (np.sin(2*np.pi*(f*t+f*.8*(1-np.exp(-t*40))/40))+.15*sosfilt(butter(2,[300,1400],'band',fs=SR,output='sos'),n))*np.exp(-t*22)*np.minimum(1,t*2000)
def flt(x,lo,hi):return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def whoosh(d,up=True):t=T(d);e=np.sin(np.pi*t/d)**2;n=rng.standard_normal(len(t));a,b=flt(n,250,900),flt(n,1200,5000);k=t/d if up else 1-t/d;return (a*(1-k)+b*k)*e
def bell(f,d=1.1):t=T(d);return (np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*5))*np.exp(-t*4.5)*np.minimum(1,t*500)
X=[.35,-.3,.05,-.45,.5,-.05,.2]                      # pan follows each ball's side roughly
for b in json.load(open('audio/bounces.json')):
    f=150+18*b['i'];put(thud(f*(.8 if b.get('slow') else 1)),b['t'],.55,X[b['i']]*.6)
put(hit(),0,.5);put(bell(660,.6),0,.06)
put(hit(44,1.0),14.0,.75);put(bell(784,1.2),15.35,.10)
put(whoosh(.5,False),15.75,.2);put(hit(38,1.2),16.15,.45)
put(bell(523,1.4),20.6,.09,-.2);put(hit(48,.6),20.62,.35)
put(whoosh(.45),22.75,.18);put(bell(660,.8),23.1,.06);put(whoosh(.4),24.35,.1)
t=np.arange(N)/SR                                      # low bed, a slow pulse while you count, quiet at the stop
env=np.interp(t,[0,.2,13.8,14.0,15.3,16.2,20.5,21,25],[.8,1,1,0,0,.7,.7,1,.8])
bed=sum(np.sin(2*np.pi*f*t+p)*(1+.25*np.sin(2*np.pi*t*r/LEN)) for f,p,r in((55,0,2),(82.4,1,3),(110,2,5),(164.8,.5,4)))*.010*env
tick=np.zeros(N);[tick.__setitem__(slice(int(k*SR),int(k*SR)+2400),np.sin(2*np.pi*1200*T(.05))*np.exp(-T(.05)*120)*.02) for k in np.arange(6.0,14.0,.5)]
fx+=bed[:,None]+tick[:,None]
vo=np.zeros(N)
for i,l in enumerate(json.load(open('audio/vo.json'))):
    a,sr=sf.read(f'audio/vo/{i}.wav');a=resample_poly(a,2,1);k=int(l['t']*SR);a=a[:N-k];vo[k:k+len(a)]+=a*(.11/np.sqrt(np.mean(a[abs(a)>.01]**2)))
vo=sosfilt(butter(2,85,'high',fs=SR,output='sos'),vo)
duck=1-.35*np.convolve(np.abs(vo)>.01,np.ones(4800)/4800,'same');m=fx*.55*duck[:,None]+vo[:,None]
m=m*10**((-14.5-pl.Meter(SR).integrated_loudness(m))/20)
L=10**(-1.8/20);pk=np.abs(m).max(1);w=240;g=np.minimum(1,L/np.maximum(pk,1e-9))
g=uniform_filter1d(minimum_filter1d(g,2*w+1),w);m*=g[:,None];m[-240:]*=np.linspace(1,0,240)[:,None];m[:240]*=np.linspace(0,1,240)[:,None]
sf.write('audio/mix.wav',m,SR,subtype='PCM_24');print('LUFS',round(pl.Meter(SR).integrated_loudness(m),1),'peak dB',round(20*np.log10(abs(m).max()),2))
