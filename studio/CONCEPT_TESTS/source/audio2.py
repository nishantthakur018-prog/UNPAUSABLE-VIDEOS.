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

m=M(22);H=326/F
m.add(pad([55,82.4,110],11.2,.3,.25),0,.30);m.add(pad([207.6,261.6,311.1],7,2,.4,2),4,.09)
for i in range(21): m.add(tick(2600 if i%2 else 1900),i*.5,.16,.3*(-1)**i)
rg2=np.random.default_rng(5)
for i in range(70):
    u=(i/70)**.7;m.add(noise(.02,2500,12000)*np.exp(-T(.02)*250),.45+u*2.3,.10+.22*rg2.random(),rg2.random()*1.4-.7)
m.add(filt(boom(50,1.4),20,220),3.0,.7)
for i in range(18):m.add(filt(pluck(rg2.choice([2093,2637,3136]),.7,8),200,900),3.3+i*.19,.12,rg2.random()*1.4-.7)
for k in range(9):
    x=T(.5);p=np.sin(2*np.pi*np.cumsum(np.linspace(190+38*k,120+30*k,len(x)))/SR)*np.sin(np.pi*x/.5)**2;m.add(p,6.6+k*.43,.16+.03*k,.5-.06*k)
m.add(noise(4.3,120,700)*np.linspace(0,1,int(4.3*SR))**2.5,H-4.32,.55)
c=noise(1.3,1800,14000)*np.exp(-T(1.3)*5);m.add(c,H,1.5);m.add(boom(55,1.2),H,1.1)
for i in range(60):
    d=rg2.random()**1.7*1.8;f=2200+rg2.random()*6500;x=T(.35);m.add(np.sin(2*np.pi*f*x)*np.exp(-x*(14+rg2.random()*20)),H+.01+d,.26*(1-d/2.4),rg2.random()*1.8-.9)
x=T(3.4);m.add(np.sin(2*np.pi*3300*x)*env(len(x),.4,1.6),H+.5,.045)
for k in range(4):
    for o in(0,.2):m.add(boom(50,.5),H+.75+k*.66+o,.55)
m.add(whoosh(1.3),14.5,.8)
for i in range(26):
    f=1800+rg2.random()*4200;x=T(.6);m.add(np.sin(2*np.pi*f*x)*np.exp(-x*8),15.2+rg2.random()*3.2,.07,rg2.random()*1.6-.8)
m.add(pad([49,73.4,103.8],7.2,1.2,.6),14.8,.42);m.add(rev(boom(60,1.6)),17.0,.6);m.add(boom(36,2.6),18.65,1.0)
m.add(boom(33,2.2),596/F,1.3);x=T(2.1);m.add(sum(np.sin(2*np.pi*f*x*(1+.004*np.sin(9*x)))for f in(311,330,466,494,659))*env(len(x),.02,1.2)*.28,596/F,.6);m.save('ep2.wav')
