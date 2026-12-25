"""Original score + sound design, synthesised from scratch (numpy only, no samples, no licences needed). 96 BPM: one bar = 2.5 s, so every scene cut lands on a bar line."""
import numpy as np, os, sys
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.io import wavfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from path import steps
SR=48000; DUR=73.0; N=int(SR*DUR); R=np.random.RandomState(27); ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B=.625; BAR=2.5
def bus(): return np.zeros((N+SR*6,2))
def add(b,x,t,g=1,pan=0):
    i=int(t*SR); 
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(b)-i); b[i:i+n]+=x[:n]*g
def flt(x,kind,f,o=2): return sosfilt(butter(o,np.array(f)/(SR/2),kind,output='sos'),x,axis=0)
def T(d): return np.arange(int(d*SR))/SR
def env(n,a,r): e=np.ones(n); a=int(a*SR); r=int(r*SR); e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2; e[-r:]*=np.cos(np.linspace(0,np.pi/2,r))**2; return e
hz=lambda m:440*2**((m-69)/12)
def piano(m,v=.7,d=5.):
    t=T(d); f=hz(m); x=np.zeros_like(t); inh=.00035*(1+max(0,m-50)*.04); K=min(22,int(9000/f))
    for k in range(1,K+1):
        fk=f*k*np.sqrt(1+inh*k*k); a=np.sin(np.pi*k*.12)/k**1.05*np.exp(-k*(.16+.30*(1-v))); tau=(3.6*2**(-(m-50)/22))/(1+.32*k)
        for det in(-.00025,.0003): x+=a*np.sin(2*np.pi*fk*(1+det)*t+R.rand()*6.28)*(.72*np.exp(-t/tau)+.28*np.exp(-t/(tau*3.4)))
    kn=flt(R.randn(int(.05*SR)),'bandpass',[180,1600])*np.exp(-T(.05)/.010); x[:len(kn)]+=kn*.10*v; x*=np.minimum(1,t/.004); x*=env(len(x),.001,.6); return flt(x,'lowpass',900+5200*v*v)*v*.42
def strings(ms,d,bright=1600,a=1.1,r=1.4):
    t=T(d); L_=np.zeros((len(t),2))
    for m in ms:
        for j in range(6):
            f=hz(m)*(1+R.normal(0,.0021)); vib=1+.0022*np.sin(2*np.pi*(4.7+R.rand())*t+R.rand()*6.28)*np.minimum(1,t/1.5); ph=2*np.pi*np.cumsum(f*vib)/SR+R.rand()*6.28; s=sum(np.sin(k*ph)/k**1.25 for k in range(1,min(13,int(7000/f))+1)); p=R.uniform(-.8,.8); L_[:,0]+=s*np.cos((p+1)*np.pi/4); L_[:,1]+=s*np.sin((p+1)*np.pi/4)
    L_=flt(L_,'lowpass',bright); return L_*env(len(t),min(a,d*.45),min(r,d*.45))[:,None]*.030
def sub(m,d,a=.05,r=.8): t=T(d); f=hz(m); return (np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)+.10*np.sin(6*np.pi*f*t))*env(len(t),a,r)*.20
def boom(v=1.,f0=62,f1=33,d=3.2): t=T(d); f=f1+(f0-f1)*np.exp(-t/.07); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.75); n=flt(R.randn(len(t)),'lowpass',420)*np.exp(-t/.09)*.9; return np.tanh((x+n)*1.4)*v*.62*env(len(t),.002,.8)
def drum(v=1.): t=T(1.4); f=58+60*np.exp(-t/.035); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.26)+flt(R.randn(len(t)),'bandpass',[90,900])*np.exp(-t/.035)*.7; return x*v*.36*env(len(t),.001,.3)
def tick(v=1.,deep=True): t=T(.35); x=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/q) for f,a,q in((210,1,.03),(412,.6,.022),(1130,.28,.010),(2470,.12,.005))); return (x+flt(R.randn(len(t)),'bandpass',[900,5000])*np.exp(-t/.003)*.3)*v*.24
def sweep(d,peak,lo,hi,v=1.):
    n=int(d*SR); t=np.linspace(0,1,n); x=R.randn(n,2); e=np.where(t<peak,(t/peak)**2.4,((1-t)/(1-peak))**1.6); out=np.zeros((n,2)); K=8
    for i in range(K):
        c=lo*(hi/lo)**(i/(K-1)); w=np.exp(-((i/(K-1)-np.where(t<peak,t/peak,1-.6*(t-peak)/(1-peak)))/.17)**2); out+=flt(x,'bandpass',[c*.72,min(c*1.38,20000)])*w[:,None]
    return out*e[:,None]*v*.30
def noise(d,band,v=1.,mod=.35,rate=.25): n=int(d*SR); x=flt(R.randn(n,2),'bandpass',band); k=max(2,int(d*rate)+2); m=np.interp(np.arange(n),np.linspace(0,n,k*2),1+mod*R.uniform(-1,1,k*2)); return x*m[:,None]*v
def verb(x,d=3.4,bright=5200,pre=.022):
    n=int(d*SR); t=np.arange(n)/SR; ir=R.randn(n,2)*(np.exp(-t/(d/6.2)))[:,None]; ir=.6*flt(ir,'lowpass',bright)+.4*flt(ir,'lowpass',1500); ir[:int(.01*SR)]*=np.linspace(0,1,int(.01*SR))[:,None]; ir/=np.sqrt((ir**2).sum(0)); ir=np.vstack([np.zeros((int(pre*SR),2)),ir]); return np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
# ------------------------------------------------ score
P,ST,LO,DR=bus(),bus(),bus(),bus()
CH=dict(Dm=(38,[62,65,69]),Bb=(34,[62,65,70]),F=(41,[60,65,69]),C=(36,[60,64,67]),Gm=(43-12,[62,67,70]),A=(33,[61,64,69]),CE=(40,[60,64,67]),FA=(33,[60,65,69]))
add(ST,strings([38,45,50],6.0,500,a=2.5,r=1.5),0,1.0); add(LO,sub(26,5.5,.8,1.5),0,.55)                                  # 0-5 mystery
add(P,piano(81,.28),.72,.7,.3); add(P,piano(74,.30),2.75,.8,-.2); add(P,piano(77,.28),2.75+B/2,.7,.2); add(P,piano(81,.30),2.75+B,.7,.3)
for i,(c,mel) in enumerate([('Dm',[(0,69),(1.5,72),(2,74)]),('Bb',[(0,70),(1.5,69),(3,65)]),('F',[(0,69),(1.5,72),(2.5,77)]),('CE',[(0,76),(2,74),(3,72)])]):   # 5-15 sparse piano
    t=5+i*BAR; b,ch=CH[c]; add(P,piano(b+12,.42),t,.85,-.3); [add(P,piano(q-12,.30),t+.03*k+B*.5,.6,-.1) for k,q in enumerate(ch)]; [add(P,piano(m,.46),t+B*x,.95,.2) for x,m in mel]; add(ST,strings([b+12,*[q-12 for q in ch]],3.6,700),t-.3,.55+.12*i); add(LO,sub(b,2.6),t,.35)
for i,c in enumerate(['Dm','Bb','Gm','A']):                                                                              # 15-25 pulse builds
    t=15+i*BAR; b,ch=CH[c]; add(LO,sub(b,2.55),t,.62+.05*i); add(ST,strings([b+12,b+19,*[q-12 for q in ch]],3.4,800+260*i),t-.3,.75+.10*i)
    for k in range(8): m=[ch[0],ch[2],ch[1],ch[2],ch[0]+12,ch[2],ch[1],ch[2]][k]; add(P,piano(m,.26+.03*i+.05*(k==0),3),t+k*B/2,.62,(-1)**k*.35)
    add(P,piano(b+12,.5),t,.8,-.3); add(P,piano([81,82,82,85][i],.40),t+B*2,.65,.3)
    for k in range(4): add(DR,drum(.30+.07*i+.15*(k==0)),t+k*B,.55)
for i,c in enumerate(['Bb','F','C','Dm','Bb','C']):                                                                      # 25-40 energy
    t=25+i*BAR; b,ch=CH[c]; e=i/5; add(LO,sub(b,2.55),t,.72); add(ST,strings([b+12,b+19,*ch],3.4,1100+260*i),t-.25,.72+.09*i)
    for k in range(8): m=[ch[0],ch[1],ch[2],ch[0]+12,ch[1]+12,ch[0]+12,ch[2],ch[1]][k]; add(P,piano(m,.34+.12*e+.06*(k%4==0),3),t+k*B/2,.66,(-1)**k*.4)
    add(P,piano(b+12,.55),t,.8,-.3); add(P,piano([77,76,79,81,82,84][i],.5+.08*e),t,.8,.25); add(P,piano([74,77,76,77,81,79][i],.45),t+B*2.5,.7,.25)
    for k in range(4): add(DR,drum(.42+.2*e+.22*(k==0)),t+k*B,.6)
    if i>2: [add(DR,drum(.28+.1*e),t+k*B+B/2,.5) for k in(1,3)]
seq=['F','CE','Dm','Bb','FA','C']; mel=[[(0,72)],[(0,72),(2,76)],[(0,77),(2,76),(3,74)],[(0,74),(1.5,77),(3,81)],[(0,81),(1,84),(3,81)],[(0,79),(1.5,84),(3,88)]]
for i,c in enumerate(seq):                                                                                               # 40-55 quiet, then hope
    t=40+i*BAR; b,ch=CH[c]; e=i/5; add(LO,sub(b,2.55),t,.25+.5*e); add(ST,strings([b+12,*ch]+([ch[0]+12,ch[1]+12] if i>2 else []),3.5,900+420*i),t-.25,.45+.55*e)
    add(P,piano(b+12,.42+.15*e),t,.85,-.3)
    if i>0: [add(P,piano([ch[0],ch[1],ch[2],ch[0]+12,ch[1]+12,ch[2],ch[0]+12,ch[1]][k],.28+.2*e,3),t+k*B/2,.55+.1*e,(-1)**k*.4) for k in range(8)]
    [add(P,piano(m,.48+.17*e),t+B*x,.95,.2) for x,m in mel[i]]
    if i>1: [add(DR,drum(.3+.3*e+.2*(k==0)),t+k*B,.6) for k in range(4)]
add(P,piano(41,.45),55,.9,-.3); add(P,piano(69,.42),55,.8,.1); add(P,piano(72,.42),55+B*1.5,.8,.2); add(P,piano(77,.45),55+B*2.5,.85,.25); add(ST,strings([53,60,65],3.2,800),54.9,.55)          # 55: the room again, nearly alone
seq=['Bb','F','C','Dm','Bb']; mel=[[(0,82),(1.5,81),(2,77)],[(0,81),(1.5,84),(3,89)],[(0,88),(2,84),(3,79)],[(0,81),(1.5,86),(3,84)],[(0,82),(1.5,81),(3,79)]]
for i,c in enumerate(seq):                                                                                               # 57.5-70 climax
    t=57.5+i*BAR; b,ch=CH[c]; q=[1,1,.95,.80,.66][i]; add(LO,sub(b,2.55),t,.85*q); add(LO,sub(b+12,2.55),t,.25*q); add(ST,strings([b+12,b+19,*ch,ch[0]+12,ch[1]+12,ch[2]+12],3.5,2900*q),t-.12,1.0*q)
    for k in range(8): add(P,piano([ch[0],ch[2],ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12,ch[0]+12,ch[2]][k],.52*q,3),t+k*B/2,.65,(-1)**k*.4)
    add(P,piano(b,.6*q),t,.8,-.35); add(P,piano(b+12,.62*q),t,.85,-.3); [add(P,piano(m,.66*q),t+B*x,1.0,.2) or add(P,piano(m-12,.5*q),t+B*x,.6,.1) for x,m in mel[i]]
    if i<4: [add(DR,drum((.62+.3*(k==0))*q),t+k*B,.68) for k in range(4)]; [add(DR,drum(.38*q),t+k*B+B/2,.5) for k in(1,3)]
[add(P,piano(m,.55,6),70+.02*k,.8,p) for k,(m,p) in enumerate(((29,-.4),(41,-.3),(60,0),(65,.1),(67,.2),(72,.3),(81,.4)))]; add(ST,strings([41,53,60,65,69],3.6,1100,a=.15,r=2.8),70,.62); add(LO,sub(29,3.2,.02,2.4),70,.8)
# ------------------------------------------------ sound design
X,XW=bus(),bus()      # dry-ish / roomy
add(XW,boom(.8,58,30,3.5),.70,.9); add(X,noise(5.6,[60,400],.05)*env(int(5.6*SR),2,1)[:,None],0); add(XW,sweep(1.1,.65,300,5200,.55),1.95); add(XW,sweep(1.5,.75,200,6500,.5),3.95)      # opening
t=T(10.6); hum=(np.sin(2*np.pi*50*t)*.5+np.sin(2*np.pi*100*t)*.35+np.sin(2*np.pi*150*t)*.1)*env(len(t),1.5,1)*.016; add(X,hum,4.6); add(X,hum[:int(9*SR)]*env(int(9*SR),.5,2),54.8); add(X,noise(10.6,[120,900],.010)*env(int(10.6*SR),1,1)[:,None],4.6)     # lamp + room tone
def creak(d=.5,f=310,v=1.): n=int(d*SR); t=np.arange(n)/SR; p=np.cumsum(26+34*np.sin(np.pi*t/d)+R.normal(0,2,n))/SR; x=(np.diff(np.floor(p),prepend=0)>0).astype(float); y=sum(flt(x,'bandpass',[f*k*.94,f*k*1.06])*a for k,a in((1,1),(2.3,.7),(4.1,.4))); return y/np.abs(y).max()*np.sin(np.pi*t/d)**.6*v*.12
add(XW,creak(.32,280,.55),10.2,.8,.4)
sn=noise(10.2,[2600,11000],.055,.25,2)+noise(10.2,[900,2600],.018,.3,3); se=np.interp(np.arange(len(sn))/SR,[0,.8,2.3,4,6,9,10.2],[0,1,.95,.5,.32,.30,0]); add(X,sn*se[:,None],15.0); add(X,noise(10.4,[150,700],.075,.6,.5)*env(int(10.4*SR),3,1)[:,None],15)          # sand + desert wind
for k in range(16): add(XW,tick(.62+.28*(k%2==0)),15+k*B,.8,.15*(-1)**k)
add(XW,boom(.72,60,34,2.6),15.45,.8); add(XW,sweep(1.3,.45,900,7500,.42),17.95)
for t0,p in((28.6,-.35),(31.6,0),(34.6,.35)):                                                                             # doors: latch, hinge, air, light
    l=T(.2); add(XW,(np.sin(2*np.pi*520*l)*np.exp(-l/.012)+np.sin(2*np.pi*1730*l)*np.exp(-l/.007)*.6+flt(R.randn(len(l)),'bandpass',[400,3000])*np.exp(-l/.006))*.20,t0-.05,.9,p); add(XW,(np.sin(2*np.pi*140*l)*np.exp(-l/.03))*.22,t0+.02,.8,p)
    add(XW,creak(.75,230,.5),t0+.10,.7,p); add(XW,sweep(1.7,.5,160,2400,.42),t0); add(XW,boom(.34,70,45,1.6),t0+.35,.7,p)
l=T(1.2); add(XW,(np.sin(2*np.pi*np.cumsum(48+40*np.exp(-l/.03))/SR)*np.exp(-l/.18)+flt(R.randn(len(l)),'lowpass',500)*np.exp(-l/.05)*.6)*.34,39.75,.8); add(X,noise(15.8,[140,800],.060,.6,.4)*env(int(15.8*SR),1.5,1.5)[:,None],39.6)    # doors shut far behind, open air
for i,(a,b) in enumerate(steps()):                                                                                       # footsteps from the animation's own schedule
    if b>468: break
    d=T(.28); g=np.interp(b,[120,300,468],[1,.75,.30]); heel=flt(R.randn(len(d)),'bandpass',[90,700])*np.exp(-d/.018)*1.2+np.sin(2*np.pi*78*d)*np.exp(-d/.03)*.7; toe=np.roll(flt(R.randn(len(d)),'bandpass',[700,4200])*np.exp(-d/.022),int(.055*SR))*.35; toe[:int(.055*SR)]=0; add(XW,(heel+toe)*.17*g,40+b/30,1.,(-1)**i*.12)
for t0,v in((45.8,.62),(47.25,.66),(49.0,.72)): add(XW,boom(v,66,38,2.2),t0,.72)
add(XW,creak(.55,250,.9),57.55,.8,.35); add(XW,creak(.3,340,.5),58.5,.7,.35); add(X,flt(R.randn(int(.9*SR),2),'bandpass',[500,3500])*np.sin(np.linspace(0,np.pi,int(.9*SR)))[:,None]**2*.012,58.0)      # chair, cloth
add(XW,sweep(2.6,.93,150,7500,.75),55.1); add(XW,boom(1.0,64,30,4),57.5,.95); add(XW,sweep(1.0,.55,300,4200,.32),64.2); add(XW,boom(.6,60,34,2.6),64.55,.75)
add(XW,sweep(1.6,.95,200,7000,.5),68.45); add(XW,boom(1.0,60,29,3.2),70.0,.95); g=T(2.6); add(XW,sum(a*np.sin(2*np.pi*f*g)*np.exp(-g/q) for f,a,q in((1396.9,.5,.7),(2093,.35,.5),(2793.8,.22,.35),(4186,.1,.2)))*.045,70.02,1.,0)       # logo
# ------------------------------------------------ mix
print('reverb'); pv,sv,xv=verb(P,3.6,5000),verb(ST,4.2,4200),verb(XW,2.8,6000)
music=P*1.0+pv*.42+ST*.95+sv*.55+LO*.75+DR*.8+verb(DR,2.2,2500)*.35
duck=np.ones(len(music)); 
for t0 in(57.5,70.0): i=int((t0-.28)*SR); duck[i:i+int(.27*SR)]*=np.linspace(1,.35,int(.27*SR))
music*=duck[:,None]; sfx=X+XW*.85+xv*.42
def fin(x): x=x[:N].copy(); k=int(.9*SR); x[-k:]*=np.linspace(1,0,k)[:,None]**1.5; return flt(x,'highpass',24)
music,sfx=fin(music),fin(sfx); mix=music+sfx*1.55; g=10**(-1.5/20)
# gentle bus glue then peak-safe limiting
e=np.sqrt(flt(np.maximum(flt((mix**2).mean(1),'lowpass',6,1),1e-9),'lowpass',6,1).clip(1e-9)); th=.24; gain=np.where(e>th,(th/e)**.25,1); mix*=gain[:,None]*1.12; pk=np.abs(mix).max(1); from scipy.ndimage import maximum_filter1d,uniform_filter1d
lim=np.minimum(1,.80/np.maximum(maximum_filter1d(pk,int(.006*SR)),1e-6)); mix*=uniform_filter1d(lim,int(.003*SR))[:,None]; mix=np.clip(mix,-.84,.84)
A=f'{ROOT}/assets/audio'; w=lambda n,x:wavfile.write(f'{A}/{n}.wav',SR,(np.clip(x,-1,1)*32767).astype(np.int16)); w('final_mix',mix); k=max(np.abs(music).max(),np.abs(sfx).max(),1)/.9; w('music_stem',music/k); w('sfx_stem',sfx/k)
for a,b in((0,5),(5,15),(15,25),(25,40),(40,45),(45,55),(55,57.4),(57.5,65),(65,70),(70,73)): s=mix[int(a*SR):int(b*SR)]; print(f'{a:5}-{b:<5} rms {20*np.log10(np.sqrt((s**2).mean())+1e-9):6.1f} dB  peak {np.abs(s).max():.2f}   music {20*np.log10(np.sqrt((music[int(a*SR):int(b*SR)]**2).mean())+1e-9):6.1f}  sfx {20*np.log10(np.sqrt((sfx[int(a*SR):int(b*SR)]**2).mean())+1e-9):6.1f}')
