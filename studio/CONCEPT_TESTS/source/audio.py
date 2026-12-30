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
# ---------- ONE
m=M(22);m.add(pad([55,82.4,110],22,.5,1),0,.35);m.add(pad([220,261.6,329.6],9,2,3,2),0,.10);m.add(pad([207.6,261.6,311.1],9,2,3,2),13.5,.12)
for i in range(0,44):
    if not(150<=i*15<=260):m.add(tick(2600 if i%2 else 1900),i*.5,.22,.3*(-1)**i)
m.add(pluck(1760,1.2),0.05,.3);m.add(pluck(2637,.9),.1,.2);m.add(whoosh(1.5),3.2,.6)
m.add(noise(.16,1500,12000)*np.exp(-T(.16)*30),136/F,1.5);m.add(boom(42,3),136/F,1.0);t=T(4);cr=noise(4,1200,9000)*(rg.random(len(t))>.0)*np.abs(np.repeat(rg.random(400)**5,len(t)//400));m.add(cr*env(len(t),.05,.7),138/F,.8);m.add((np.sign(np.sin(2*np.pi*100*t))*.2+np.sin(2*np.pi*50*t))*env(len(t),.3,.7),4.6,.18)
m.add(whoosh(1.1,False),8.5,.6)
t=T(3.6);w=sum(np.sin(2*np.pi*500*k*t+2*np.sin(2*np.pi*5*t))/k for k in(1,2,3,4));m.add(w*env(len(t),.7,.6)*(.75+.25*np.sin(2*np.pi*1.4*t)),9.7,.14,-.25)
m.add(whoosh(1.1),13.1,.5)
for k in range(4):
    for o in(0,.22): m.add(boom(50,.5)*1,14.7+k*.72+o,.5)
for i in range(26):m.add(pluck(rg.choice([1318,1568,1975,2349]),.25,22),15+i*.085,.07,rg.random()*1.4-.7)
m.add(whoosh(1.9),16.9,.8);m.add(rev(boom(60,1.4)),17.9,.6);m.add(boom(36,3),588/F,1.1);t=T(2.4);m.add(sum(np.sin(2*np.pi*f*t*(1+.004*np.sin(9*t))) for f in(311,330,466,494))*env(len(t),.02,1.6)*.25,588/F,.5);m.save('one.wav')
# ---------- TWO
m=M(22);ch=[[65.4,98,130.8],[55,82.4,110],[43.65,87.3,130.8],[49,98,146.8]]
for i in range(4):m.add(pad(ch[i],6.4,.8,1.4),i*5.2,.42)
m.add(pad([523,659,784],2.9,.05,1.2,2),19.1,.12)
ar=[523.3,659.3,784,1046.5,784,659.3]
for i in range(66):
    x=rev(pluck(ar[i%6]*[1,.841,.667,.75][min(3,int(i*.28/5.2))],.42,7));m.add(x,i*.28,.16,.5*np.sin(i))
m.add(rev(whoosh(.8)),2.2,.7)
for i in range(6):m.add(pluck(1100+170*i,.3,18),(76+i*5)/F,.35,.6*(-1)**i);m.add(tick(3500),(74+i*5)/F,.6)
for i in range(6):m.add(noise(.18,150,2400)*np.exp(-T(.18)*22),(170+i*4)/F,.7);m.add(rev(noise(.35,100,1500)*np.exp(-T(.35)*10)),(246+i*3)/F,.6);m.add(boom(70,.5),(258+i*3)/F,.35)
m.add(whoosh(2.4),10.4,.8);t=T(3.4);m.add(noise(3.4,30,260)*env(len(t),.8,.9),12.3,.7);m.add(noise(3,400,2500)*env(3*SR,.8,.9)*(rg.random(3*SR)**6),12.6,.5)
m.add(rev(boom(40,2)),13.2,.5);m.add(whoosh(3.2),15.2,.5);m.add(rev(noise(1.5,200,9000)*np.exp(-T(1.5)*3)),17.0,1.0);m.add(boom(34,3.5),554/F,1.4);m.add(noise(1.6,100,7000)*np.exp(-T(1.6)*4),554/F,.6);m.add(boom(90,.4),612/F,.7);m.add(pluck(1046,1.8,3),612/F,.4);m.save('two.wav')
# ---------- THREE
m=M(23);n=noise(23,180,1100);tt=T(23);m.add(n*(.55+.45*np.sin(2*np.pi*.13*tt+1)),0,.28,-.3);m.add(noise(23,500,1700)*(.5+.5*np.sin(2*np.pi*.09*tt)),0,.13,.4)
m.add(pad([73.4,110,146.8],9,1.2,2),0,.34);m.add(pad([58.3,116.5,174.6],4,.4,1),7.7,.4);m.add(pad([73.4,110],7,1,2),10.6,.28);m.add(pad([58.3,87.3,146.8],8,1.5,1.2),15.6,.36)
for f,ts in[(587.3,1.0),(523.3,2.0),(440,3.0),(349.2,4.2),(392,5.2),(440,6.2),(698.5,8.0),(659.3,8.7),(587.3,9.4),(440,17.0),(349.2,18.0),(293.7,19.4),(440,20.4),(293.7,21.3)]:m.add(pluck(f,2.6,1.6),ts,.26,.2)
import math
for ph in[k*math.pi/2 for k in range(1,19)]:
    f=ph/3/.022
    if f<395 and not 232<f<318:
        z=.35 if f<60 else .8;m.add(boom(58,.5),f/F,.45*z);m.add(noise(.28,900,6000)*np.exp(-T(.28)*13),f/F+.02,.22*z)
m.add(boom(50,2),236/F,.5)
t=T(1.9);f0=np.interp(t,[0,.25,1.0,1.9],[95,190,235,120]);p=2*np.pi*np.cumsum(f0)/SR;v=sum(np.sin(k*p+.6*np.sin(p*.5))*np.exp(-((k*f0-620)/520)**2)+.25*np.sin(k*p)/k for k in range(1,14));v=v*(1+.35*np.sin(2*np.pi*27*t))+.5*noise(1.9,300,1800)
v=v/np.abs(v).max()*env(len(t),.12,.7);m.add(v,14.2,1.25,.1);m.add(filt(v,100,900),15.0,.25,-.7);m.add(filt(v,100,600),15.8,.12,.8);m.save('three.wav',.35)
