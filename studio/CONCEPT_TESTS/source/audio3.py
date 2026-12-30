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

R=np.random.default_rng(9);m=M(22)
def ting(f,d=1.6,b=5): x=T(d);return sum(np.sin(2*np.pi*f*k*x)*np.exp(-x*b*k**.7)/k for k in(1,2.76,5.4))
def beat(t,g):
    m.add(boom(48,.6),t,g);m.add(boom(42,.5),t+.21,g*.7)
# lightning opening
c=noise(1.5,300,9000)*np.exp(-T(1.5)*6);m.add(c,0,1.0);m.add(boom(38,3),0,.9);m.add(filt(noise(4,30,300),30,300)*np.exp(-T(4)*.9),.2,.8)
m.add(pad([55,82.4,110],8.6,.4,.5),0,.34);m.add(pad([311.1,329.6,493.9],7,2.4,.6,2),1.2,.09)
for i in range(18):m.add(ting(2200+R.random()*3800,.9,9),.3+R.random()*5.2,.05,R.random()*1.8-.9)
for t,g in[(1.3,.45),(2.35,.55),(3.3,.65),(4.15,.75),(4.95,.85),(5.65,.95),(6.3,1.0),(6.9,1.05),(7.45,1.1)]:beat(t,g)
m.add(filt(noise(.12,300,2500)*np.exp(-T(.12)*40),200,2500),1.22,.35)
x=T(3.2);m.add(np.sin(2*np.pi*np.cumsum(np.interp(x,[0,3.2],[70,420])**1.0)/SR)*np.linspace(0,1,len(x))**2.2*.5,5.05,.45);m.add(whoosh(2.4),5.9,1.0);m.add(rev(noise(1.6,200,8000)*np.exp(-T(1.6)*3)),6.65,.7)
# inside the eye: muffled, huge, wet
I=8.28;m.add(boom(31,3.4),I,1.25);inn=pad([41.2,61.7,82.4,123.5],9.4,.6,1);m.add(inn,I,.5);m.add(pad([246.9,329.6,415.3],5.4,1.6,1.2,2),I+.6,.12);m.add(noise(9,40,260)*(.6+.4*np.sin(2*np.pi*.35*T(9))),I,.40)
for i in range(16):m.add(filt(ting(500+R.random()*900,1.3,4),200,1500),I+.4+i*.33,.09,R.random()*1.8-.9)
for t in[9.4,10.6,11.8,13.0,14.2,15.3,16.3]:m.add(filt(boom(40,.8),20,130),t,.95);m.add(filt(boom(36,.7),20,130),t+.25,.65)
# the flip
m.add(whoosh(2.4),13.35,1.0);x=T(2.3);m.add(np.sin(2*np.pi*np.cumsum(140+120*np.sin(np.pi*x/2.3))/SR)*np.sin(np.pi*x/2.3)**2,13.4,.30);m.add(boom(45,1.4),474/F,.8)
# lightning reveals it
m.add(rev(noise(.9,300,9000)*np.exp(-T(.9)*4)),514/F-.9,.6)
for t,g in[(514,1.25),(524,.7),(566,.9)]:m.add(noise(1.2,400,11000)*np.exp(-T(1.2)*9),t/F,g);m.add(boom(36,2.4),t/F,g*.85)
x=T(4.8);m.add(sum(np.sin(2*np.pi*f*x*(1+.003*np.sin(7*x+f)))for f in(277.2,293.7,415.3,440))*env(len(x),.05,.9)*.20*(.6+.4*x/4.8),514/F,.62);m.add(pad([36.7,55,73.4],4.8,.3,.7),17.2,.5)
for t in[18.2,18.9,19.5,20.0,20.45,20.85,21.2]:beat(t,.6)
m.add(ting(2637,2.6,1.8),602/F,.55,.35);m.add(ting(3951,2.2,2.2),606/F,.32,-.3);m.add(boom(30,2),602/F,.9);m.save('ep3.wav',.32)
