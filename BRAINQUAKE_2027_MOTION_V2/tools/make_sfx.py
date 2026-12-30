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
def tone(f0,f1,d,g=1,dec=12):t=T(d);return g*np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/(2*d)))*np.exp(-t*dec)*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.01)
def one(e):
    t0,n,g,v=e['t'],e['name'],e['g'],e.get('v',0)
    if n in('key','space'):put(key(v,n=='space'),t0,.34*g,(v-2.5)*.08,.06)
    elif n=='click':x=f(nz(T(.05)),[1200,6500],'band')*np.exp(-T(.05)*250);put(x,t0-.03,.45*g,.1);put(x,t0+.05,.30*g,.1);put(tone(190,120,.08,1,45),t0,.35*g)
    elif n=='whoosh':put(whoosh(.62,240,4600,.55),t0-.06,.5*g,0,.15)
    elif n=='sub':t=T(1.6);put(np.sin(2*np.pi*(38*t+3*(1-np.exp(-9*t))))*np.exp(-t*2.4),t0,.5*g)
    elif n=='glow':t=T(.9);put((np.sin(2*np.pi*392*t)+.6*np.sin(2*np.pi*587*t)+.3*np.sin(2*np.pi*784*t))*np.sin(np.pi*np.minimum(1,t/.9))**2,t0,.05*g,0,.8)
    elif n=='tick':put(tone(1500,1300,.06,1,70),t0,.2*g,0,.2)
    elif n=='send':put(whoosh(.45,500,5200,.4),t0-.02,.45*g,.2,.2);put(tone(420,880,.18,1,9),t0,.14*g,.2,.3)
    elif n=='rewind':
        for i in range(9):put(tone(1500-90*i,700-40*i,.07,1,22),t0+i*.115,.07*g,(-1)**i*.4,.3)
    elif n=='pop':put(tone(300+60*v,560+90*v,.10,1,26),t0,.30*g,0,.15);x=f(nz(T(.03)),3000,'high')*np.exp(-T(.03)*200);put(x,t0,.12*g)
    elif n=='rise':t=T(.36);put(np.sin(2*np.pi*(260*t+1500*t*t))*np.sin(np.pi*t/.36)**1.2,t0,.16*g,0,.3)
    elif n=='impact':
        t=T(1.2);put(np.tanh(2.2*np.sin(2*np.pi*(38*t+100/28*(1-np.exp(-28*t))))*np.exp(-t*4.2)),t0,.40*g,0,.08);t=T(.1);put(f(nz(t),[800,8000],'band')*np.exp(-t*55),t0,.40*g,0,.3)
    elif n=='swarm':
        for i in range(60):q=(i/60)**.8*.62;put(tone(900+1500*rg.random(),1600+1500*rg.random(),.04,1,60),t0+q,.05*g,rg.uniform(-.9,.9),.3)
    elif n=='counter':
        for i in range(34):u=i/33;q=1.1*(u**.25/2**.75 if u<.5 else 1-((1-u)**.25)/2**.75);put(tone(1100+900*u,1000+900*u,.03,1,90),t0+q,.12*g,-.3+.6*u,.1)
    elif n=='powerdown':
        for i in range(30):put(tone(900-20*i,500-12*i,.045,1,50),t0+i*.026,.07*g,rg.uniform(-.8,.8),.25)
        t=T(1.0);put(np.sin(2*np.pi*(320*t-130*t*t))*np.exp(-t*3)*np.minimum(1,t/.05),t0,.12*g,0,.2)
    elif n=='drop':put(tone(700-60*v,260-15*v,.13,1,20),t0,.26*g,(v-2)*.3,.25)
    elif n=='badge':put(tone(780,740,.10,1,30),t0,.20*g,0,.2);put(tone(1170,1110,.12,1,26),t0+.06,.16*g,0,.3)
    elif n=='later':put(tone(620-90*v,540-80*v,.26,1,11),t0,.16*g,0,.5);put(whoosh(.4,300,1700,.4),t0,.22*g)
    elif n=='letters':
        for i in range(6):put(tone(640-70*i,330-30*i,.11,1,22),t0+i*.045,.2*g,(2.5-i)*.2,.2);
        for i in range(6):put(f(nz(T(.05)),1800)*np.exp(-T(.05)*110),t0+.45+i*.05,.16*g,(2.5-i)*.25)
    elif n=='day':
        for i,m in enumerate((523,659,784)):t=T(.6);put(np.sin(2*np.pi*m*t)*np.exp(-t*7)*np.minimum(1,t/.003),t0+i*.06,.15*g,(i-1)*.3,.5)
    elif n=='num':t=T(.5);put(np.tanh(2*np.sin(2*np.pi*(55*t+4*(1-np.exp(-30*t))))*np.exp(-t*8)),t0,.42*g);put(whoosh(.34,400,5000,.35),t0-.1,.45*g);put(tone(880*1.122**v,880*1.122**v,.22,1,14),t0,.14*g,0,.4)
    elif n=='launch':t=T(.62);put((np.sin(2*np.pi*(700*t+1500*t*t))+.35*np.sin(2*np.pi*(1405*t+3010*t*t)))*np.sin(np.pi*np.minimum(1,t/.62))**.8*(.8+.2*np.sin(2*np.pi*22*t)),t0,.10*g,0,.5);put(f(nz(t),[1500,8000],'band')*(1-t/.7)*.6,t0,.22*g)
    elif n=='crackle':
        for i in range(70):q=.12+rg.random()**.8*1.5;d=T(.03);put(f(nz(d),1800,'high')*np.exp(-d*rg.uniform(120,260)),t0+q,.26*g*(1-q/1.9),rg.uniform(-.95,.95),.25)
    elif n=='slot':
        for i in range(5):put(tone(1000+120*v,900,.02,1,120),t0+i*.035,.14*g)
        put(tone(330+50*v,500+60*v,.14,1,18),t0+.15,.24*g,0,.2)
    elif n=='brand':t=T(1.9);put(np.tanh(2.5*np.sin(2*np.pi*(31*t+75/14*(1-np.exp(-14*t))))*np.exp(-t*2)),t0,.45*g);t=T(.9);put(f(nz(t),[200,2600],'band')*np.exp(-t*8)*(.5+.5*np.sign(np.sin(2*np.pi*27*t))),t0,.3*g,0,.3)
    elif n=='slam':t=T(.7);put(np.tanh(2.4*np.sin(2*np.pi*(44*t+70/30*(1-np.exp(-30*t))))*np.exp(-t*7)),t0,.42*g,0,.1);x=f(nz(T(.12)),[500,6000],'band')*np.exp(-T(.12)*42);put(x,t0,.42*g,(-.25,.25,0,.1)[v%4],.3);put(whoosh(.26,500,5200,.8),t0-.22,.35*g,(-.4,.4,0,.2)[v%4])
    elif n=='glitch':
        for i in range(9):d=.012+.02*rg.random();t=T(d);put(np.sign(np.sin(2*np.pi*rg.choice([220,440,1760,3300])*t))*.5+f(nz(t),3000,'high')*.5,t0+i*.021,.16*g,rg.uniform(-.7,.7),.1)
    elif n=='shatter':
        x=f(nz(T(.18)),2500,'high')*np.exp(-T(.18)*30);put(x,t0,.34*g,0,.3)
        for i in range(46):q=rg.random()**2*.9;h=rg.uniform(2200,7600);d=rg.uniform(.04,.16);put(tone(h,h*.985,d,1,30),t0+q,.05*g*(1-q*.8),rg.uniform(-.95,.95),.5)
    elif n=='rev':t=T(.9);k=t/.9;put((f(nz(t),[400,7000],'band')*.8+.2*np.sin(2*np.pi*(180*t+260*t*t)))*k**3*np.minimum(1,(.9-t)/.01),t0,.42*g,0,.2)
    elif n=='month':put(tone(520+34*v,500+34*v,.05,1,55),t0,.24*g,-.4+.07*v,.15);put(f(nz(T(.02)),2500,'high')*np.exp(-T(.02)*260),t0,.20*g,-.4+.07*v)
    elif n=='brake':t=T(.5);put(np.sin(2*np.pi*(900*t-1300*t*t*.5))*np.exp(-t*7)*.5+f(nz(t),[1500,5000],'band')*np.exp(-t*12),t0-.05,.22*g,0,.4)
    elif n=='stamp':t=T(.35);put(np.sin(2*np.pi*(70*t+2*(1-np.exp(-40*t))))*np.exp(-t*13),t0,.40*g);put(f(nz(T(.06)),[700,3500],'band')*np.exp(-T(.06)*70),t0,.36*g,0,.35);put(tone(330-22*v,322-22*v,.5,1,7),t0+.02,.10*g,0,.9)
    elif n=='rise2':t=T(.6);put(np.sin(2*np.pi*(90*t+260*t*t))*(t/.6)**1.5*np.minimum(1,(.6-t)/.01),t0,.26*g,0,.3);put(whoosh(.6,200,6000,.95),t0,.5*g)
    elif n=='stop':t=T(1.6);put(np.sin(2*np.pi*36*t)*np.exp(-t*2.6),t0,.34*g,0,.2);t=T(.02);put(f(nz(t),1500,'high')*np.exp(-t*300),t0,.3*g,0,.9)
    elif n=='draw':t=T(.9);put((np.sin(2*np.pi*(330*t+300*t*t))+.4*np.sin(2*np.pi*(662*t+604*t*t)))*(.6+.4*np.sin(2*np.pi*31*t))*np.sin(np.pi*t/.9)**.7,t0,.10*g,0,.5)
    elif n=='gather':
        for i in range(120):q=1.15*(1-(1-i/120)**1.6);h=600+2600*(i/120)**1.5;put(tone(h*rg.uniform(.9,1.1),h,.03,1,70),t0+q,.045*g,rg.uniform(-.9,.9),.3)
    else:print('no sound for',n)
for e in C['sfx']:one(e)
t=T(D);room=f(nz(t),[70,420],'band')*.010+f(nz(t),[1000,2600],'band')*.002;dry[:N]+=(room*np.interp(t,[0,4.6,4.8,5.7,5.9,7.0,7.2,18.4,18.6,19.1,19.2,27,27.05,28.7,28.8,D],[1,1,0,0,1,1,0,0,1,1,0,0,.5,.5,0,0]))[:,None]
q=T(1.4);ir=rg.normal(size=(len(q),2))*np.exp(-q*4.6)[:,None];ir=f(f(ir,6500),220,'high');ir/=np.sqrt((ir**2).sum(0));w=np.stack([fftconvolve(wet[:,k],ir[:,k])[:len(wet)] for k in(0,1)],-1)
k=np.interp(T(D),[0,4.4,4.5,D],[.7,.7,1,1]);x=np.tanh((dry+w*.8)[:N]*k[:,None]*.95);sf.write('assets/audio/sfx.wav',x.astype(np.float32),SR,subtype='PCM_16');print('sfx peak',abs(x).max())
