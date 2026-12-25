# Original soundtrack, synthesised from scratch (100 BPM, 42 s).
import numpy as np,soundfile as sf,sys,json
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=42;N=SR*D;rg=np.random.default_rng(27)
def bus():return np.zeros((N+SR*6,2))
dry,wet,duck=bus(),bus(),np.ones(N+SR*6)
mf=lambda m:440*2**((m-69)/12)
def filt(x,f,k='low',o=2):return sosfilt(butter(o,np.clip(f,20,SR*.45) if np.isscalar(f) else f,k,fs=SR,output='sos'),x,axis=0)
def put(b,x,t,g=1,pan=0):
    i=int(round(t*SR));x=np.asarray(x)
    if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],-1)*1.414
    b[i:i+len(x)]+=x[:max(0,len(b)-i)]*g
T=lambda d:np.arange(int(d*SR))/SR
def env(d,a=.004,r=.05):
    t=T(d);return np.minimum(1,t/a)*np.minimum(1,(d-t)/r)
def saw(f,d,det=(0,),h=24):
    t=T(d);o=0
    for q in det:
        ff=f*2**(q/1200);k=np.arange(1,min(h,int(15000/ff))+1);o=o+sum(np.sin(2*np.pi*ff*n*t+n*q)/n for n in k)
    return o/len(det)
def kick(g=1):
    t=T(.42);return g*(np.sin(2*np.pi*(46*t+ (150-46)/38*(1-np.exp(-38*t))))*np.exp(-t*8.5)+.25*rg.normal(size=len(t))*np.exp(-t*260))
def sub(m,d,g=1,drive=1.8):
    t=T(d);f=mf(m);return g*np.tanh(drive*np.sin(2*np.pi*(f*t+f*.55/30*(1-np.exp(-30*t))))*np.exp(-t*1.3/d*1.6))*np.minimum(1,(d-t)/.05)*np.minimum(1,t/.003)
def snare(g=1):
    t=T(.32);return g*(.75*filt(rg.normal(size=len(t)),[900,9000],'band')*np.exp(-t*15)+.55*np.sin(2*np.pi*(185*t+3*(1-np.exp(-40*t))))*np.exp(-t*24))
def hat(g=1,o=0):
    d=.28 if o else .055;t=T(d);return g*filt(rg.normal(size=len(t)),7500,'high')*np.exp(-t*(14 if o else 75))
def pluck(m,d=.6,g=1,br=2600):
    t=T(d);x=saw(mf(m),d,(-6,5),14);return g*filt(x,br)*np.exp(-t*5.5)*np.minimum(1,t/.002)*env(d)
def piano(m,d=3.2,g=1):
    t=T(d);f=mf(m);o=sum(np.sin(2*np.pi*f*n*(1+.0004*n*n)*t)*np.exp(-t*(1.1+.55*n))/n**1.5 for n in range(1,9));return g*o*np.minimum(1,t/.004)*env(d,.003,.4)
def pad(ms,d,g=1,cut=900,a=.8,r=.8):
    L=sum(saw(mf(m),d,(-9,4),12) for m in ms);Rr=sum(saw(mf(m),d,(8,-5),12) for m in ms);x=np.stack([L,Rr],-1);x=filt(x,cut);t=T(d);e=np.minimum(1,t/a)*np.minimum(1,(d-t)/r);return g*x*e[:,None]/len(ms)
def riser(d,g=1):
    t=T(d);k=t/d;n=rg.normal(size=len(t));o=np.zeros(len(t));B=24;L=len(t)//B
    for i in range(B):s=slice(i*L,(i+1)*L if i<B-1 else len(t));o[s]=filt(n[max(0,s.start-2000):s.stop],[250*2**(i/B*4.6),min(20000,900*2**(i/B*4.4))],'band')[-(s.stop-s.start):]
    return g*(o*.7*k**2+.18*np.sin(2*np.pi*(110*t+110*1.5*t*t/d))*k**1.5)*np.minimum(1,(d-t)/.01)
def boom(g=1):
    t=T(2.6);return g*(np.tanh(2.2*np.sin(2*np.pi*(33*t+58/11*(1-np.exp(-11*t))))*np.exp(-t*1.9))+.5*filt(rg.normal(size=len(t)),1400)*np.exp(-t*7))
def K(t,g=1):
    put(dry,kick(),t,.80*g);i=int(t*SR);n=int(.26*SR);duck[i:i+n]=np.minimum(duck[i:i+n],1-.62*g*np.exp(-np.arange(n)/SR*13))
music=bus()
b=.6
def clap(g=1):
    t=T(.34);e=sum((t>=q)*np.exp(-np.maximum(0,t-q)*w) for q,w in((0,170),(.011,170),(.023,24)));return g*filt(rg.normal(size=len(t)),[1100,8000],'band')*e*.55+g*.35*np.sin(2*np.pi*(190*t+3*(1-np.exp(-40*t))))*np.exp(-t*26)
def rim(g=1):t=T(.09);return g*(np.sin(2*np.pi*1650*t)*np.exp(-t*85)+.6*np.sin(2*np.pi*820*t)*np.exp(-t*70))
def bell(m,d=1.6,g=1):
    t=T(d);f=mf(m);return g*(np.sin(2*np.pi*f*t+1.7*np.exp(-t*7)*np.sin(2*np.pi*f*3.5*t))*np.exp(-t*3.2)+.25*np.sin(2*np.pi*f*2*t)*np.exp(-t*5))*np.minimum(1,t/.002)*env(d)
def b808(m,d,g=1,to=None):
    t=T(d);f=mf(m)*np.ones(len(t))
    if to:f=mf(m)*(mf(to)/mf(m))**np.clip((t-d*.55)/(d*.3),0,1)
    ph=2*np.pi*(np.cumsum(f)/SR+1.1*(1-np.exp(-32*t))/6);return g*np.tanh(2.6*np.sin(ph)*np.exp(-t*.9/d))*np.minimum(1,(d-t)/.04)*np.minimum(1,t/.002)
def K(t,g=1):
    put(dry,kick(),t,.85*g);i=int(t*SR);n=int(.24*SR);duck[i:i+n]=np.minimum(duck[i:i+n],1-.6*g*np.exp(-np.arange(n)/SR*14))
def Bl(m,t,g=.17,p=0,w=.35):x=bell(m);put(music,x,t,g,p);put(wet,x,t,g*w*2)
# key: F minor -> A flat major at 2027
# ---- 0-9.6 quiet room, clock tick, one soft motif
put(music,pad([41,48,56],9.4,.42,330,1.0,.3),0)
for i in range(15):put(dry,rim(),.0+i*b,.055 if i%2 else .085,(-.3,.3)[i%2])
for t,m in((0,68),(.6,72),(1.2,67),(2.4,65),(3.0,72),(4.8,68),(5.4,72),(6.0,67),(7.2,65),(8.1,60),(8.4,61),(9.0,56)):x=piano(m,3,.26);put(music,x,t);put(wet,x,t,.8)
put(music,riser(1.5),8.1,.4)
# ---- groove
CH=[([56,60,63],29),([56,61,65],37-12),([55,60,63],32),([55,58,63],27)]
ME=[[80,None,79,None,75,None,72,75],[77,None,None,75,None,73,None,72],[80,None,79,None,75,79,None,82],[84,None,82,79,None,75,None,None]]
def bar(t0,i,full=1,lead=1,hats=1,g=1,beats=4,cut=2200):
    c,r=CH[i%4];d=beats*b;put(music,pad(c,d+.05,.34*g,cut,.01,.08),t0)
    if full:
        for q,l,o in((0,1.3,None),(1.75,.7,None),(2.5,1.5,r+7)):
            if q<beats:put(music,b808(r,min(l,beats-q)*b,.62*g,o),t0+q*b)
        for q in(0,1.75,2.5):
            if q<beats:K(t0+q*b,g)
    for q in(2,):
        if q<beats and full:put(dry,clap(),t0+q*b,.62*g);put(wet,clap(),t0+q*b,.16)
    if hats:
        for k in range(int(beats*4)):
            put(dry,hat(),t0+k*b/4,(.17 if k%2==0 else .10)*g,(-.35,.35)[k%2])
        for k in range(6):put(dry,hat(),t0+(beats-.75)*b+k*b/8,.05+.018*k)
    if lead:
        for k,m in enumerate(ME[i%4]):
            if m and k*.5<beats:Bl(m,t0+k*b/2,.15*g,(-.35,.35)[k%2])
for i in range(4):bar(9.6+i*2.4,i,lead=i!=2 or 1)
# ---- 19.2-24 stripped, building
bar(19.2,0,full=0,lead=0,hats=0,g=.8,cut=700);bar(21.6,1,full=0,lead=0,hats=0,g=.9,cut=1300)
for i in range(8):K(19.2+i*b,.45+.05*i)
for i in range(16):put(dry,rim(),19.2+i*b/2,.07,(-.4,.4)[i%2])
for t,m in((21,72),(21.6,72),(22.2,72),(23.1,84)):Bl(m,t,.17)
for i in range(16):put(dry,hat(),21.6+i*b/4,.04+.007*i)
for i in range(8):put(dry,snare(),22.8+i*b/4,.06+.03*i)
put(music,riser(1.8),22.2,.55)
# ---- 24-25.8 three hits
for t,r in((24,29),(24.6,32),(25.2,34)):K(t,1);put(music,b808(r,.5,.7),t);put(dry,clap(),t,.55);put(wet,clap(),t,.3);put(music,pad([r+24,r+31,r+36,r+40],.45,.7,3400,.004,.08),t);[put(dry,hat(),t+k*.15,.14) for k in range(4)]
# ---- 26.4 lift, major
CH=[([60,63,68],32),([58,63,67],27),([60,65,68],29),([61,65,68],25)]
ME=[[84,None,80,84,None,87,None,84],[82,None,79,82,None,87,84,82],[80,None,84,None,87,None,84,80],[85,None,84,80,None,77,80,82]]
c_=T(2.4);cr=filt(rg.normal(size=(len(c_),2)),4500,'high')*np.exp(-c_*2)[:,None]
for i in range(2):bar(26.4+i*2.4,i,cut=4200,g=1.05)
for i in range(2):bar(31.2+i*2.4,i+2,cut=2600,g=.85)
bar(36.0,0,beats=1,lead=0,g=.8,cut=2600,hats=0)
for t,g in((9.6,.2),(26.4,.3),(27.0,.18),(37.8,.24)):put(dry,cr,t,g);put(dry,boom(),t,.8 if t!=27 else .4);put(wet,boom(),t,.25)
# ---- 37.8 brand
put(music,pad([44,56,60,63,68],4.1,.62,2400,.005,2.6),37.8)
for k,m in enumerate((68,72,75,80)):x=piano(m+12,3.4,.26);put(music,x,37.8+k*.15);put(wet,x,37.8+k*.15,.8)
ir_t=T(2.8);ir=rg.normal(size=(len(ir_t),2))*np.exp(-ir_t*2.6)[:,None];ir=filt(filt(ir,5600),200,'high');ir/=np.sqrt((ir**2).sum(0));wv=np.stack([fftconvolve(wet[:,k],ir[:,k])[:len(wet)] for k in(0,1)],-1)
def gate(x,a,b_,g,f=.012):
    i,j=int(a*SR),int(b_*SR);n=int(f*SR);x[i-n:i]*=np.linspace(1,g,n)[:,None];x[i:j]*=g;x[j:j+n]*=np.linspace(g,1,n)[:,None]
m=music*duck[:,None]
for x in(m,dry):gate(x,9.45,9.6,0,.02);gate(x,25.72,26.4,0,.05);gate(x,36.62,37.8,0,.08)
gate(wv,9.45,9.6,.2);gate(wv,25.9,26.4,.15,.2);gate(wv,37.0,37.8,.12,.3)
mix=filt((m+dry+wv*.5)[:N],28,'high');i=int(9.6*SR);k=np.ones(N);k[:i]=.40;k[int(37.8*SR):]=.72;mix*=k[:,None]
mix*=.62/np.percentile(np.abs(mix),99.9);mix=np.tanh(mix*1.2)/1.2;f=int(.9*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]**1.5
sf.write(sys.argv[1],mix.astype(np.float32),SR,subtype='PCM_16');print('peak',abs(mix).max())
