# Sound effects, all synthesised, placed from assets/audio/cues.json -> assets/audio/sfx.wav
import numpy as np,soundfile as sf,json,sys
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;C=json.load(open('assets/audio/cues.json'));D=C['duration'];N=int(D*SR);rg=np.random.default_rng(5);dry=np.zeros((N+SR*5,2));wet=np.zeros_like(dry)
T=lambda d:np.arange(int(d*SR))/SR
def f(x,c,k='low',o=2):return sosfilt(butter(o,c,k,fs=SR,output='sos'),x,axis=0)
nz=lambda t:rg.normal(size=len(t))
def put(x,t,g=1,pan=0,r=0):
    i=int(round(t*SR));x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],-1)*1.414 if x.ndim==1 else x;e=min(len(x),len(dry)-i);dry[i:i+e]+=x[:e]*g
    if r:wet[i:i+e]+=x[:e]*g*r
def res(t,fs,ds,a=None):return sum((a[i] if a else 1)*np.sin(2*np.pi*q*t+i)*np.exp(-t*d) for i,(q,d) in enumerate(zip(fs,ds)))
def key(v=0,sp=0):
    t=T(.12);p=1+(v-2.5)*.05;x=f(nz(t),[1500*p,7000],'band')*np.exp(-t*210)*.9+res(t,[(210 if sp else 330)*p,720*p],[70,120],[.5,.2])
    u=T(.05);x[int(.055*SR):int(.055*SR)+len(u)]+=.35*f(nz(u),[2500,9000],'band')*np.exp(-u*300);return x
def whoosh(d,lo,hi,peak=.6):
    t=T(d);k=t/d;n=nz(t);o=np.zeros(len(t));B=20;L=len(t)//B
    for i in range(B):s=slice(i*L,(i+1)*L if i<B-1 else len(t));q=np.exp(-((i/B-peak)/.35)**2);c=lo*(hi/lo)**q;a=max(0,s.start-2000);o[s]=f(n[a:s.stop],[c*.6,c*1.7],'band')[-(s.stop-s.start):]
    return o*np.exp(-((k-peak)/.22)**2)
def step(o=0):
    t=T(.22);x=np.sin(2*np.pi*(82*t-60*t*t))*np.exp(-t*30)+.35*f(nz(t),900)*np.exp(-t*40)
    if o:x+=.5*f(nz(t),[1800,7000],'band')*np.exp(-((t-.05)/.045)**2)
    return x
def one(e):
    t0,n,g=e['t'],e['name'],e.get('g',1)
    if n in('key','space'):put(key(e.get('v',0),n=='space'),t0,.26*g,(e.get('v',0)-2.5)*.09,.05)
    elif n=='enter':put(key(0,1),t0,.42,.2,.06)
    elif n=='boot':
        t=T(1.2);put(res(t,[220,330,440,660],[3,3.5,4,5])*np.minimum(1,t/.02),t0,.075,0,.5);put(f(nz(t),[60,300],'band')*np.exp(-t*9),t0,.6);t=T(.03);put(nz(t)*np.exp(-t*300),t0,.25)
    elif n=='impact':
        t=T(1.1);x=np.sin(2*np.pi*(40*t+95/28*(1-np.exp(-28*t))))*np.exp(-t*4.5);put(np.tanh(2*x),t0,.42*g,0,.08);t=T(.09);put(f(nz(t),[900,8000],'band')*np.exp(-t*60),t0,.42*g,0,.3)
    elif n=='sub':t=T(1.8);put(np.sin(2*np.pi*(36*t+30/9*(1-np.exp(-9*t))))*np.exp(-t*2.2),t0,.45*g)
    elif n=='shatter':
        for i in range(46):q=rg.random()**1.6*.7;t=T(.16);put(res(t,[rg.uniform(2200,7800),rg.uniform(3000,9500)],[38,55]),t0+q,.045*g*(1-q),rg.uniform(-.9,.9),.5)
    elif n=='whoosh':put(whoosh(.75,220,4200),t0-.38,.55*g,0,.15)
    elif n=='riser_short':t=T(.68);put(f(nz(t),[400,6000],'band')*(t/.68)**3,t0,.4)
    elif n=='click':t=T(.05);x=f(nz(t),[1200,6000],'band')*np.exp(-t*260);put(x,t0,.5,.25);put(x,t0+.085,.32,.25)
    elif n=='glitch':
        for i in range(15):t=T(rg.uniform(.012,.05));sq=np.sign(np.sin(2*np.pi*rg.choice([110,440,1760,3520,55])*t))*.4+nz(t)*.3;put(f(sq,7000),t0+i*.042+rg.random()*.012,.17,rg.uniform(-.8,.8))
    elif n=='pages':
        for i in range(12):t=T(.09);put(f(nz(t),[1400,6500],'band')*np.sin(np.pi*t/.09)**2,t0+i*.075,.20+.08*(i%2),(-1)**i*.6,.15)
    elif n=='swarm':
        t=T(1.6);x=f(nz(t),[2500,9000],'band')*(.5+.5*np.sin(2*np.pi*(19*t+6*t*t)))*np.sin(np.pi*np.minimum(1,t/1.6))**1.5;put(x,t0-.35,.20,0,.3)
    elif n=='collapse':t=T(1.0);k=t;x=np.sin(2*np.pi*(900*t-820*t*t/2))*k**2*.35+f(nz(t),[300,5000],'band')*k**3*.6;put(x,t0-1,.42);t=T(.02);put(nz(t),t0,.4)
    elif n=='cloth':put(f(whoosh(.5,300,1100,.5),1800),t0,.5*g,.2)
    elif n=='book':
        t=T(.75);put(f(nz(t),[500,4200],'band')*np.sin(np.pi*t/.75)**2*(.7+.3*np.sin(2*np.pi*23*t)),t0,.20,.2,.08);t=T(.2);put(res(t,[140,230],[30,45])+.4*f(nz(t),1500)*np.exp(-t*60),t0+.78,.35,-.1,.08)
    elif n=='pen_up':t=T(.12);put(res(t,[2100,3400,820],[60,80,50]),t0,.10,.3);put(res(t,[2500,3900],[70,90]),t0+.09,.06,.3)
    elif n=='write':
        d=e['d'];t=T(d);n_=f(nz(t),[2200,7600],'band');m=np.interp(t,np.arange(0,d+.2,.055),np.clip(rg.random(len(np.arange(0,d+.2,.055)))*1.5-.25,0,1));put(n_*m,t0,.15,.15,.04);put(f(nz(t),[180,520],'band')*m,t0,.10,.15)
    elif n=='line':t=T(1.1);put((np.sin(2*np.pi*(330*t+270*t*t))+.5*np.sin(2*np.pi*(495*t+405*t*t)))*np.sin(np.pi*t/1.1)**2,t0-.1,.07,0,.7);put(whoosh(.8,500,5200),t0-.1,.3,0,.3)
    elif n=='tick_soft':t=T(.1);put(res(t,[1200],[60]),t0,.08)
    elif n=='lid':
        t=T(.30);put(np.sin(2*np.pi*(95*t-80*t*t))*np.exp(-t*22)+.7*f(nz(t),2600)*np.exp(-t*55),t0,.95,0,.25);t=T(.04);put(f(nz(t),[2000,8000],'band')*np.exp(-t*220),t0,.5);put(whoosh(.8,150,700,.75),t0-.75,.3)
    elif n=='clock':t=T(.05);x=res(t,[1900,3100,950],[130,160,90]);put(x,t0,.32,-.35,.35);put(x,t0+.045,.18,-.35,.3);t=T(.5);put(np.sin(2*np.pi*1046*t)*np.exp(-t*9),t0+.05,.06,-.3,.6)
    elif n=='chair':
        t=T(.75);w=np.sign(np.sin(2*np.pi*(58*t+9*np.sin(2*np.pi*2.1*t))))*.3+nz(t)*.6;put(f(w,[180,1300],'band')*np.sin(np.pi*t/.75)**.7,t0,.36,.1,.12);put(f(whoosh(.6,250,900,.5),1500),t0+.45,.4)
    elif n=='handle':t=T(.16);put(res(t,[620,1430,2350,3900],[34,48,60,80],[.6,.5,.35,.2])+.4*nz(t)*np.exp(-t*150),t0,.24,.3,.2);put(res(t,[430,1100],[40,60]),t0+.28,.22,.3,.2)
    elif n=='door':
        t=T(1.1);fr=np.cumsum(120+130*t+25*np.sin(2*np.pi*3*t))/SR;cr=np.sin(2*np.pi*fr)*np.sin(2*np.pi*fr*2.01)*np.sin(np.pi*t/1.1)**2*(.5+.5*np.sin(2*np.pi*31*t));put(f(cr,[300,2600],'band'),t0,.08,-.3,.2);put(whoosh(1.5,140,2600,.35),t0-.1,.45,0,.3)
        t=T(D-t0);w=f(nz(t),[180,900],'band')*(.6+.4*np.sin(2*np.pi*.23*t))*np.minimum(1,t/1.0)*np.minimum(1,(D-t0-t)/2.4);put(w,t0,.055)
        for i in range(17):
            q=1+rg.random()*8.2
            for k in range(rg.integers(2,5)):t=T(.085);fq=rg.uniform(3000,4700);put(np.sin(2*np.pi*(fq*t+rg.uniform(-9000,9000)*t*t))*np.sin(np.pi*t/.085)**2,t0+q+k*.12,.020,rg.uniform(-.8,.8),.5)
    elif n in('step','step_out'):put(step(n=='step_out'),t0,.55 if n=='step' else .42,.12,.10 if n=='step' else .02)
    elif n=='send':t=T(.16);put(np.sin(2*np.pi*(520*t+1500*t*t))*np.sin(np.pi*t/.16)**1.5,t0,.12,.2,.25)
    elif n=='reply':
        for q,m in((0,659),(.085,880)):t=T(.4);put(np.sin(2*np.pi*m*t)*np.exp(-t*13)*np.minimum(1,t/.004),t0+q,.11,-.2,.45)
    elif n=='brand':t=T(1.9);put(np.tanh(2.5*np.sin(2*np.pi*(31*t+75/14*(1-np.exp(-14*t))))*np.exp(-t*2)),t0,.5);t=T(.9);put(f(nz(t),[200,2600],'band')*np.exp(-t*8)*(.5+.5*np.sign(np.sin(2*np.pi*27*t))),t0,.3,0,.3)
    else:print('no sound for',n)
for e in C['sfx']:one(e)
t=T(D);room=f(nz(t),[70,420],'band')*.012+np.sin(2*np.pi*118*t)*.0016+f(nz(t),[1000,2600],'band')*.0022;s=C['scenes'];en=np.interp(t,[0,.8,1.2,21.5,21.9,29.4,30.2,49,49.6,53.9,54.1,54.95,55.05,61.9,62.4,D],[.45,.5,1,1,0,0,1,1,0,0,1,1,.35,.35,0,0]);dry[:N]+=(room*en)[:,None]
q=T(1.6);ir=rg.normal(size=(len(q),2))*np.exp(-q*4.2)[:,None];ir=f(f(ir,6000),200,'high');ir/=np.sqrt((ir**2).sum(0));w=np.stack([fftconvolve(wet[:,k],ir[:,k])[:len(wet)] for k in(0,1)],-1)
x=(dry+w*.8)[:N];x=np.tanh(x*.95);sf.write('assets/audio/sfx.wav',x.astype(np.float32),SR,subtype='PCM_16');print('sfx peak',abs(x).max())
