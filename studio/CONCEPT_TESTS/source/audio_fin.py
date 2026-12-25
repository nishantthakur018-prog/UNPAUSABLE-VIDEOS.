import numpy as np,wave
SR=48000; rg=np.random.default_rng(3)
def T(d): return np.arange(int(d*SR))/SR
def filt(x,lo,hi):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);m=1/(1+(lo/np.maximum(f,1))**6)*1/(1+(f/hi)**6);return np.fft.irfft(X*np.sqrt(m),len(x))
def noise(d,lo,hi): 
    y=filt(rg.standard_normal(int(d*SR)),lo,hi);return y/np.max(np.abs(y))
def env(n,a,r):
    e=np.ones(n);a=int(a*SR);r=int(r*SR);e[:a]=np.linspace(0,1,a);e[-r:]*=np.linspace(1,0,r)**1.6;return e
class M:
    def __init__(s,d): s.b=np.zeros((int(d*SR),2));s.d=d
    def add(s,x,t,g=1,p=0):
        i=int(t*SR);n=min(len(x),len(s.b)-i)
        if n<=0:return
        s.b[i:i+n,0]+=x[:n]*g*np.sqrt((1-p)/2)*1.4;s.b[i:i+n,1]+=x[:n]*g*np.sqrt((1+p)/2)*1.4
    def save(s,fn,wet=.25):
        y=s.b;n=int(2.2*SR);ir=rg.standard_normal((n,2))*np.exp(-np.arange(n)/SR*2.6)[:,None];L=len(y)+n
        for c in(0,1):
            k=ir[:,c]/np.sqrt((ir[:,c]**2).sum());y[:,c]+=wet*np.fft.irfft(np.fft.rfft(filt(y[:,c].copy(),120,5000),L)*np.fft.rfft(k,L),L)[:len(y)]
        y=np.tanh(y*1.25/np.percentile(np.abs(y),99.8)*.8);y*=.7/np.abs(y).max();y[-int(.15*SR):]*=np.linspace(1,0,int(.15*SR))[:,None]
        with wave.open(fn,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes())
def pad(fs,d,a=1.,r=1.5,br=3):
    t=T(d);y=0
    for f in fs:
        for k in range(1,br+1):
            for dt in(-.4,.4): y=y+np.sin(2*np.pi*(f*k+dt)*t+rg.random()*6)/k**1.7
    return y/len(fs)/2*env(len(t),a,r)*(1+.12*np.sin(2*np.pi*.4*t))
def pluck(f,d=1.4,b=5):
    t=T(d);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(b*.6+k*1.6))/k**1.3 for k in(1,2,3,4))
def boom(f=48,d=2.2): t=T(d);return np.sin(2*np.pi*(f*t+30*(1-np.exp(-t*14))/14))*np.exp(-t*2.3)+.35*noise(d,30,300)*np.exp(-t*6)
def whoosh(d,up=True):
    t=T(d);a=noise(d,200,900);b=noise(d,900,6000);k=t/d;k=k if up else 1-k;return (a*(1-k)+b*k)*np.sin(np.pi*t/d)**1.5
def tick(f=2600): t=T(.05);return np.sin(2*np.pi*f*t)*np.exp(-t*120)
def rev(x): return x[::-1].copy()
F=30.

R=np.random.default_rng(9);m=M(24)
def ting(f,d=1.6,b=5): x=T(d);return sum(np.sin(2*np.pi*f*k*x)*np.exp(-x*b*k**.7)/k for k in(1,2.76,5.4))
def beat(t,g):
    m.add(boom(48,.6),t,g);m.add(boom(42,.5),t+.21,g*.7)

def crack(t,g): m.add(noise(1.3,300,10000)*np.exp(-T(1.3)*7),t,g);m.add(boom(36,2.6),t,g*.85)
def chord(fs,d,t,g,a=.3,r=1.0): m.add(pad(fs,d,a,r),t,g)
# two of them, face to face
crack(0,1.0);chord([55,82.4,110],4.2,0,.36);chord([311.1,329.6],3.6,.4,.08,1)
for t in[.7,1.5,2.25,2.95]:beat(t,.7)
for i in range(10):m.add(ting(2200+R.random()*3500,.9,9),.3+R.random()*3,.045,R.random()*1.8-.9)
# reveal
m.add(rev(noise(.9,300,9000)*np.exp(-T(.9)*4)),112/F-.6,.45);chord([49,73.4,98],3.4,112/F,.40);crack(140/F,.95);crack(150/F,.5)
m.add(boom(32,2.6),158/F,1.1);chord([146.8,174.6,220,261.6],2.6,158/F,.26,.15);m.add(ting(1318,2.4,2),158/F,.35)
# one second apart: the same heartbeat, echoed
chord([43.7,87.3,130.8,164.8],3.9,212/F,.36);chord([329.6,392,523.3],3.6,216/F,.13,.8)
for t in[7.3,8.1,8.9,9.7]:beat(t,.75);m.add(filt(boom(60,.5),30,300),t+.4,.45)
m.add(ting(1568,1.6,4),222/F,.22,-.7);m.add(ting(2093,1.6,4),232/F,.22,.7)
# the touch
chord([55,110,164.8,220],5.0,318/F,.30,.8);x=T(4.76);m.add(np.sin(2*np.pi*np.cumsum(110*2**(x/4.76*2.6))/SR)*(x/4.76)**2.4,318/F,.42)
for t in[11.0,11.75,12.4,12.95,13.4,13.8,14.15,14.45,14.7]:beat(t,.6)
m.add(filt(noise(4.5,900,9000),900,9000)*(T(4.5)/4.5)**3,10.86,.32);m.add(rev(noise(1.2,200,9000)*np.exp(-T(1.2)*4)),461/F-1.2,.6)
m.add(boom(30,3.4),461/F,1.35);m.add(ting(2637,3,1.4),461/F,.45);m.add(noise(1.6,200,7000)*np.exp(-T(1.6)*4),461/F,.6)
# rewind
def rw(x0,d): return rev(x0)
sh=sum(np.pad(ting(1800+R.random()*4600,.8,8),(int(k),0))[:int(1.6*SR)] if True else 0 for k in[0]) if False else np.zeros(int(1.7*SR))
for i in range(38):
    t0=int(R.random()**2*.75*SR);q=ting(1700+R.random()*5200,.8,9);e=min(len(sh),t0+len(q));sh[t0:e]+=q[:e-t0]*.22
sh[:int(.9*SR)]+=noise(.9,900,11000)[:int(.9*SR)]*np.exp(-T(.9)[:int(.9*SR)]*13)*1.2
m.add(rev(sh),522/F-1.7,.95);x=T(2.9);m.add(np.sin(2*np.pi*np.cumsum(520-130*x+60*np.sin(2*np.pi*7*x))/SR)*np.sin(np.pi*x/2.9)*.5,470/F,.20);m.add(rev(whoosh(1.4)),520/F,.8);m.add(filt(noise(2.8,300,3000),300,3000)*(.5+.5*np.sign(np.sin(2*np.pi*11*T(2.8)))),472/F,.10)
m.add(boom(70,.4),556/F,.7)
# kitchen, quiet, then her hand
chord([82.4,123.5,164.8],3.2,558/F,.20,.8)
m.add(filt(whoosh(1.0),150,2500),570/F,.35);m.add(ting(1240,1.8,3.2),598/F,.75);m.add(boom(90,.25),598/F,.5)
m.add(filt(noise(1.3,400,3000),400,3000)*np.linspace(.2,1,int(1.3*SR)),600/F,.10)
crack(640/F,1.05);crack(652/F,.45);chord([36.7,55,73.4],2.7,642/F,.5,.1,.15);x=T(2.6);m.add(sum(np.sin(2*np.pi*f*x)for f in(277.2,293.7,440))*env(len(x),.05,.15)*.2,642/F,.55)
for t in[21.9,22.45,22.95,23.4]:beat(t,.8)
m.save('fin.wav',.32)
