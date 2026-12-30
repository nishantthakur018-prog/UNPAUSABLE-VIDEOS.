# Original temporary soundtrack, synthesised from scratch (120 BPM, 75 s). Replace with a licensed track: see tools/analyze_audio.py
import numpy as np,soundfile as sf,sys,json
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=75;N=SR*D;rg=np.random.default_rng(27)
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
# ---- 0-7 the last night
put(music,pad([33,40,45],7.4,.55,300,1.2,1.0),0);
for t,g in((2,1),(4,.9)):put(dry,boom(),t,.75*g);put(wet,boom(),t,.35)
for i,m in enumerate([69,68,64]):put(wet,piano(m,4,.30),4.5+i*.5)
# ---- 7-18 the confession: muted motif, opening filter
CH=[([57,60,64],33),([53,57,60],29),([48,52,55],36),([55,59,62],31)]
for b in range(6):
    t0=7+b*2 if b<5 else 17;d=2 if b<5 else 1;c,r=CH[b%4];put(music,pad(c,d+.5,.26+.03*b,420+90*b,.3,.5),t0);put(music,sub(r+0,d-.05,.20+.03*b,1.2),t0)
    for i in range(int(d*4)):
        m=[c[0],c[2],c[1]+12,c[2]][i%4]+12;x=pluck(m,.5,.15+.012*b,500+b*330);put(music,x,t0+i*.25,1,(-.35,.35)[i%2]);put(wet,x,t0+i*.25,.35)
for t in np.arange(8,18,1.):K(t,.38+.03*(t-8));
for t in np.arange(12.25,18,.5):put(dry,hat(),t,.05+.012*(t-12))
# ---- 18-22 tension
put(music,pad([57,58,64,69],4.1,.42,800,1.5,.1),18);put(music,sub(33,3.9,.35),18)
for i,t in enumerate(np.arange(18,22,.125)):put(dry,hat(),t,.03+.10*(i/32)**2,(-.5,.5)[i%2])
for t in(18,19,20,20.5,21,21.25,21.5,21.625,21.75,21.875):K(t,.55)
put(music,riser(3.0),19,.55)
# ---- 22-28 the year disappears
for t0,r in((22,33),(24,29),(26,31)):
    put(dry,boom(),t0,.85);put(wet,boom(),t0,.3)
    for t,l in((0,.7),(.75,.35),(1.25,.6)):K(t0+t,1 if t==0 else .8);put(music,sub(r,l,.62,3),t0+t)
    put(dry,snare(),t0+1,.55);put(wet,snare(),t0+1,.22)
    rs=saw(mf(r+12),2,(-22,0,19),30);tt=T(2);rs=np.tanh(1.6*filt(rs,1100)*(.55+.45*np.sin(2*np.pi*4*tt)))*env(2,.01,.03);put(music,rs,t0,.20)
    for i in range(16):put(dry,hat(),t0+i*.125,.12 if i%2 else .19,(-.4,.4)[i%2])
    for i in range(8):x=pluck([69,72,76,81,80,76,72,68][i],.4,.18,3800);put(music,x,t0+i*.25,1,(.4,-.4)[i%2]);put(wet,x,t0+i*.25,.3)
rv=riser(.9)[:];put(music,rv,27.1,.55)
put(dry,boom(),28,1.0);put(wet,boom(),28,.7)
# ---- 30-41 the quiet question: piano in a big room
for t,m,g in((30.5,57,.8),(31.5,64,.6),(33.25,60,.8),(34.25,59,.55),(35.75,57,.7),(36.5,64,.5),(38,45,1),(38,64,.8),(38.5,69,.7),(39.5,71,.6),(40.25,72,.6)):put(music,piano(m,4,.34*g),t);put(wet,piano(m,4,.34*g),t,.85)
put(music,pad([45,52],11,.22,260,2.5,2),30);put(dry,boom(),38,.35);put(wet,boom(),38,.35)
# ---- 41-49.5 the decision: motif returns, warmer (F C G Am), pulse opens up
C2=[([53,57,60],29),([48,52,55],36),([55,59,62],31),([57,60,64],33),([53,57,60],29)]
for b,(c,r) in enumerate(C2):
    t0=41+b*2;d=2 if b<4 else 1;put(music,pad(c,d+.4,.26+.03*b,450+170*b,.3,.4),t0);put(music,sub(r,d-.05,.24+.03*b,1.4),t0);x=piano(c[2]+12,3,.24);put(music,x,t0);put(wet,x,t0,.6)
    for i in range(int(d*4)):x=pluck([c[0],c[1],c[2],c[1]][i%4]+12+(12 if i%4==3 else 0),.5,.12+.02*b,700+b*420);put(music,x,t0+i*.25,1,(-.35,.35)[i%2]);put(wet,x,t0+i*.25,.3)
for t in np.arange(43,50,.5):K(t,.30+.06*(t-43))
for t in np.arange(45.25,50,.5):put(dry,hat(),t,.10)
# 50-54
put(music,pad([55,59,62,67],2.1,.42,1800,.05,.05),50);put(music,sub(31,1.95,.45),50);put(music,riser(2.0),50,.55)
for i in range(8):put(dry,snare(),51+i*.125,.10+.045*i)
for t in(50,50.5,51,51.5):K(t,.7)
put(dry,boom(),52,.85);put(wet,boom(),52,.35)
for t in(52,52.75,53.25):K(t,1);put(music,sub(36,.45,.6,2.5),t)
put(dry,snare(),53,.5);put(music,pad([60,64,67,72],2.0,.5,2600,.01,.6),52)
for i in range(6):x=pluck([72,76,79,84,79,76][i],.4,.2,4200);put(music,x,52+i*.25,1,(.4,-.4)[i%2]);put(wet,x,52+i*.25,.35)
# ---- 55.5-62 dawn
put(music,pad([48,55],6.4,.24,350,3,.05),55.5);put(music,pad([64,67,72],3.9,.22,1200,3.2,.05),58)
for t,m in((56.5,72),(57.5,67),(58.5,64),(59.5,67),(60.5,72)):x=piano(m,3.5,.28);put(music,x,t);put(wet,x,t,.8)
put(music,riser(1.85),60,.6)
# ---- 62-73 the drop: major, wide, moving
DR=[([60,64,67],36),([55,59,62],31),([57,60,64],33),([53,57,60],29),([60,64,67],36),([55,59,62],31)]
ME=[[79,None,76,79,None,84,None,83],[79,None,74,79,None,83,None,79],[81,None,76,81,None,84,83,81],[77,None,81,84,None,81,79,77],[79,None,76,79,None,84,None,88],[86,None,83,79,None,None,None,None]]
for b,(c,r) in enumerate(DR):
    t0=62+b*2;d=min(2,72.5-t0)
    if d<=0:continue
    thin=b==4;st=pad(c+[c[0]+12],d+.05,.62,900 if thin else 3600,.01,.06);put(music,st,t0,.9);put(wet,st,t0,.12)
    for t,l in((0,.7),(.75,.45),(1.25,.65)):
        if t<d:K(t0+t,1);put(music,sub(r,min(l,d-t),.66,2.4),t0+t)
    for t in(.5,1.5):
        if t<d and not thin:put(dry,snare(),t0+t,.56);put(wet,snare(),t0+t,.18)
    for i in range(int(d*8)):put(dry,hat(o=i%4==2),t0+i*.125,.10 if i%2 else .15,(-.35,.35)[i%2])
    for i in range(int(d*4)):
        x=pluck((c+[c[0]+12])[i%4]+12,.45,.17,3600);put(music,x,t0+i*.25,1,(.5,-.5)[i%2]);put(wet,x,t0+i*.25,.25)
        m=ME[b][i]
        if m:t=T(.42);l=(saw(mf(m),.42,(-8,7),16)*.6+np.sin(2*np.pi*mf(m)*t))*np.exp(-t*3)*env(.42,.005,.06);l=filt(l,5200);put(music,l,t0+i*.25,.13);put(wet,l,t0+i*.25,.12)
for t,g in((62,1),(66,.8),(67,.8)):put(dry,boom(),t,.75*g);put(wet,boom(),t,.25)
c=T(2.2);cr=filt(rg.normal(size=(len(c),2)),4500,'high')*np.exp(-c*2.1)[:,None]
for t,g in((52,.16),(62,.24),(66,.16),(73,.2)):put(dry,cr,t,g)
# ---- 73 brand
put(dry,boom(),73,1.0);put(wet,boom(),73,.4);put(music,pad([48,55,60,64,67],2.0,.6,2200,.005,1.5),73);[ (put(music,piano(m,2,.3),73),put(wet,piano(m,2,.3),73,.8)) for m in(60,72,79)]
# ---- mixing: ducking, reverb, silences, tape slow-down into the collapse
ir_t=T(3.4);ir=rg.normal(size=(len(ir_t),2))*np.exp(-ir_t*2.1)[:,None];ir=filt(filt(ir,5200),180,'high');ir/=np.sqrt((ir**2).sum(0));wv=np.stack([fftconvolve(wet[:,k],ir[:,k])[:len(wet)] for k in(0,1)],-1)
def gate(x,a,b,g,f=.012):
    i,j=int(a*SR),int(b*SR);n=int(f*SR);x[i-n:i]*=np.linspace(1,g,n)[:,None];x[i:j]*=g;x[j:j+n]*=np.linspace(g,1,n)[:,None]
m=music*duck[:,None]
gate(m,27.92,28.0,0);gate(dry,27.92,28,0);gate(m,28.05,29.95,.04);gate(dry,28.9,30.3,.0,.5);gate(wv,29.0,30.4,.03,.5)
gate(m,51.88,52,0);gate(dry,51.88,52,0);gate(m,55.0,55.5,.0);gate(wv,55.05,56.2,.12,.15);gate(m,61.80,62,0);gate(wv,61.80,62,.15);gate(m,72.6,73,0);gate(dry,72.6,73,0)
mix=(m+dry+wv*.55)[:N]
# lid closes at 55: the whole track is swallowed between 54 and 55 by a closing low-pass
i,j=54*SR,55*SR;seg=mix[i-4800:j].copy();o=np.zeros_like(seg);B=16;L=len(seg)//B
for b in range(B):
    f=9000*2**(-b/B*6);y=filt(seg,f);w=np.zeros(len(seg));w[b*L:(b+1)*L if b<B-1 else len(seg)]=1;w=np.convolve(w,np.ones(480)/480,'same');o+=y*w[:,None]
mix[i:j]=o[4800:]
mix=filt(mix,28,'high');mix*=.62/np.percentile(np.abs(mix),99.9);mix=np.tanh(mix*1.15)/1.15;f=int(.25*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]
sf.write(sys.argv[1],mix.astype(np.float32),SR,subtype='PCM_16');print('peak',abs(mix).max(),'rms',np.sqrt((mix**2).mean()))
