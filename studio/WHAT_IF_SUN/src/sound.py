"""All sound made here with numpy. sound.py <voice take.wav> <out folder>: voice, music, places, hits as separate tracks + mix.wav"""
import sys,os,numpy as np,soundfile as sf,pyloudnorm as pl;from scipy.signal import butter,sosfiltfilt,fftconvolve,resample_poly
SR=48000;DUR=63.0;N=int(SR*DUR);t=np.arange(N)/SR;R=np.random.default_rng(7);OUT=sys.argv[2];os.makedirs(OUT,exist_ok=True)
def bp(x,a,b,o=2):return sosfiltfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2):return sosfiltfilt(butter(o,a,'low',fs=SR,output='sos'),x)
def hp(x,a,o=2):return sosfiltfilt(butter(o,a,'high',fs=SR,output='sos'),x)
nz=lambda n=N:R.normal(0,1,n)
def env(*p):return np.interp(t,[a for a,_ in p],[b for _,b in p])
def st(x,w=.0):y=np.roll(x,int(.011*SR));return np.stack([x+w*y,x-w*y],1)
norm=lambda x:x/(np.abs(x).max()+1e-9)
irn=int(3.2*SR);ir=np.stack([lp(R.normal(0,1,irn),4200)*np.exp(-np.arange(irn)/SR/.75) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
def rev(x,g):return x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
def put(tr,at,x,g=1.,pan=0.):
    i=int(at*SR);x=x[:max(0,N-i)];tr[i:i+len(x)]+=np.stack([x*np.sqrt(.5-pan/2),x*np.sqrt(.5+pan/2)],1)*g*1.41
tt=lambda d:np.arange(int(d*SR))/SR
def hit(f0=95,f1=34,d=2.6):q=tt(d);ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-q*9))/SR;x=np.sin(ph)*np.exp(-q*1.9)+.35*np.sin(2*ph)*np.exp(-q*4);x+=lp(nz(len(q)),900)*np.exp(-q*16)*1.6;return norm(np.tanh(1.5*x))
def whoosh(d,a=300,b=2500):q=tt(d);x=bp(nz(len(q)),a,b);return norm(x*np.sin(np.pi*q/d)**2)
def tick():q=tt(.09);return norm((np.sin(2*np.pi*2100*q)+.5*np.sin(2*np.pi*3260*q))*np.exp(-q*75)+hp(nz(len(q)),3000)*np.exp(-q*260)*.5)
# voice
V=[(0,2.28,.12),(2.72,3.52,2.62),(4.62,5.03,5.1),(5.66,7.66,5.65),(8.4,13.2,10.1),(14.1,16.98,16.6),(17.38,18.83,21.0),(18.95,23.08,26.1),(23.18,25.96,30.7),(26.57,28.62,33.75),(29.56,32.96,37.0),(33.6,35.62,40.85),(36.1,39.2,43.4),(39.65,41.95,47.2),(42.42,43.3,49.65),(44.0,46.97,51.4),(47.65,49.93,54.55),(50.93,51.82,57.6),(52.4,54.2,58.6)]
a,r=sf.read(sys.argv[1]);a=resample_poly(a,SR,r) if r!=SR else a;vo=np.zeros(N)
for x,y,p in V:
    c=a[int(x*SR):int(y*SR)].copy();f=int(.02*SR);c[:f]*=np.linspace(0,1,f);c[-f:]*=np.linspace(1,0,f);i=int(p*SR);vo[i:i+len(c)]+=c
vo=hp(vo,70);vo=vo+.22*bp(vo,90,190)+.18*hp(vo,3200);e=np.sqrt(lp(vo**2,12).clip(1e-9));vo*=(np.maximum(e,.03)/.03)**-.28;vo=st(vo);vo=vo+(rev(vo,1)-vo)*.045
# music: slow dark chords, D minor
mu=np.zeros((N,2));CH=[(0,2.5,(36.7,73.4,110,146.8)),(4.7,10.4,(36.7,110,146.8,174.6)),(10,17.4,(36.7,73.4,146.8,220)),(17,20.4,(43.65,130.8,174.6,220)),(26,30.6,(29.1,58.3,116.5,174.6)),(30.2,36.8,(32.7,98,130.8,196)),(36.2,43.6,(36.7,73.4,110,155.6)),(43,51.4,(29.1,87.3,116.5,138.6)),(51,57.6,(43.65,130.8,174.6,261.6)),(57,62.6,(36.7,73.4,110,146.8))]
for s0,s1,fs in CH:
    q=tt(s1-s0);L=s1-s0;ev=np.clip(q/1.6,0,1)**1.5*np.clip((L-q)/1.2,0,1) if s0 else np.clip((L-q)/.012,0,1)*np.clip(q/.05,0,1)
    for j,f in enumerate(fs):
        for d in(-1,0,1):
            ff=f*(1+d*.0022);x=sum(np.sin(2*np.pi*ff*h*q+R.random()*6.28)/h**1.7 for h in range(1,7));x*=ev*(1+.12*np.sin(2*np.pi*(.13+.05*j)*q+j));put(mu,s0,x*(.9 if j==0 else .42),.09,d*.7)
for i,(u,v,per) in enumerate([(4.9,10,1.0),(10.4,16.6,.75),(26.2,36,.9),(43.4,51,1.0)]):      # quiet pulse
    x=u
    while x<v:q=tt(.4);put(mu,x,np.sin(2*np.pi*(52+30*np.exp(-q*40))*q)*np.exp(-q*11),.30+.15*(x-u)/(v-u));x+=per
mu=rev(mu,.8);mu[int(2.5*SR):int(2.5*SR)+int(.012*SR)]*=np.linspace(1,0,int(.012*SR))[:,None];mu[int(2.512*SR):int(4.7*SR)]*=.0
# places
pc=np.zeros((N,2));g=env((0,1),(2.49,1),(2.5,0),(DUR,0));pc+=st(norm(lp(nz(),75))*.75*g+norm(bp(nz(),90,420))*.20*g*(1+.4*np.sin(2*np.pi*.9*t)),.3)
city=env((0,0),(6.6,0),(6.9,1),(9.0,1),(9.4,0),(17.1,0),(17.5,1),(20.2,1),(22.6,.75),(25.6,.6),(26.1,0),(54.2,0),(54.5,.8),(55.2,.8),(55.4,0),(DUR,0));birds=env((0,0),(6.6,0),(7,1),(9,1),(9.3,0),(17.2,0),(17.6,1),(20.4,1),(21.4,0),(51.2,0),(51.5,1),(54.2,.6),(54.6,0),(DUR,0))
pc+=st((norm(lp(nz(),220))*.42+norm(bp(nz(),300,1100))*.13*(1+.5*np.sin(2*np.pi*.21*t)))*city,.5)
for _ in range(16):
    x=R.choice([R.uniform(6.8,8.4),R.uniform(17.4,24)]);q=tt(2.4);put(pc,x,norm(bp(nz(len(q)),160,900))*np.sin(np.pi*q/2.4)**3*.16,1,R.uniform(-.8,.8))
for x,f in((7.35,392),(18.6,440),(23.1,349)):q=tt(.45);y=lp(sum(np.sin(2*np.pi*f*h*q)/h for h in(1,2,3,4,5))+sum(np.sin(2*np.pi*f*1.26*h*q)/h for h in(1,2,3)),1500)*np.clip(q/.02,0,1)*np.clip((.45-q)/.08,0,1);put(pc,x,norm(y),.045,.5)
b=np.zeros((N,2))
for _ in range(120):
    x=R.uniform(6.6,57);n=R.integers(2,5);f=R.uniform(2600,4600)
    for j in range(n):q=tt(.09);put(b,min(x+j*.13,60),np.sin(2*np.pi*np.cumsum(f*(1+.18*np.sin(2*np.pi*q/.09*R.choice([.5,1]))))/SR)*np.sin(np.pi*q/.09)**2,.055,R.uniform(-.9,.9))
pc+=rev(b,.5)*birds[:,None]
wind=env((0,0),(22.4,0),(24.5,.25),(26,0),(38.3,0),(39,.9),(40.6,1),(41,.35),(41.8,.8),(43.3,1),(46.6,1),(47.2,.15),(55.2,0),(55.6,.8),(57.2,.7),(58,.1),(61,0),(DUR,0));w=norm(bp(nz(),180,700))*(.6+.4*np.sin(2*np.pi*.17*t+1))+.5*norm(bp(nz(),700,1500))*(.5+.5*np.sin(2*np.pi*.11*t))**2;pc+=st(w*wind*.34,.6)
for x in(39.7,44.2,45.3,46.0):       # ice
    for j in range(5):q=tt(.5);f=R.uniform(300,1400);put(pc,x+j*R.uniform(.02,.09),np.sin(2*np.pi*f*(1+.5*np.exp(-q*30))*q)*np.exp(-q*22)+hp(nz(len(q)),2500)*np.exp(-q*90)*.4,.10,R.uniform(-.7,.7))
# hits and science sounds
fx=np.zeros((N,2));put(fx,0,hit(120,38,2.4),.75);q=tt(1.5);put(fx,2.5,norm(np.sin(2*np.pi*np.cumsum(70*np.exp(-q*2.2)+18)/SR)*np.exp(-q*3.2)),.80)
i=0
for m in range(0,9):x=10.5+(16.6-10.5)*(m/8.33);put(fx,x,tick(),.20,0)
q=tt(6.1);put(fx,10.5,norm(np.sin(2*np.pi*np.cumsum(np.linspace(110,440,len(q)))/SR)*np.linspace(.15,1,len(q))**2+.5*bp(nz(len(q)),500,3000)*np.linspace(0,.6,len(q))**2),.10);put(fx,15.7,whoosh(1.0),.22);put(fx,16.6,hit(150,48,1.8),.55)
put(fx,20.2,norm(np.sin(2*np.pi*np.cumsum(np.linspace(190,28,int(2.32*SR)))/SR)*np.linspace(.1,1,int(2.32*SR))**1.5),.24);put(fx,22.52,hit(80,27,3.4),1.0)
q=tt(3.0);put(fx,27.2,norm(np.sin(2*np.pi*np.cumsum(np.linspace(38,72,len(q)))/SR)*np.linspace(.05,1,len(q))**1.4),.42);put(fx,30.2,hit(100,30,3.0),.85);put(fx,30.3,whoosh(2.4,120,900),.28)
for x,g in((36.4,.30),(38.5,.22),(43.3,.25),(46.9,.45),(57.4,.55)):put(fx,x,hit(70,30,2.8),g)
for x in(6.65,17.3,25.85,51.2,55.2):put(fx,x-.25,whoosh(.55,250,1800),.11)
put(fx,61.0,hit(85,36.7,2.0),.65);fx=rev(fx,.28)
M=pl.Meter(SR);lev=lambda x,L:x*10**((L-M.integrated_loudness(x))/20);vo=lev(vo,-15.5);mu=lev(mu,-28);pc=lev(pc,-28);fx=fx*.50
key=np.sqrt(lp(vo.mean(1)**2,3).clip(0));duck=1-.45*np.clip(key/.05,0,1);mu*=duck[:,None];pc*=(.35+.65*duck)[:,None];end=np.clip((62.7-t)/1.4,0,1)[:,None]
for n,x in dict(voice=vo,music=mu,places=pc,hits=fx).items():sf.write(f'{OUT}/{n}.wav',(x*end if n!='voice' else x)*.8,SR,subtype='PCM_16')
mix=vo+(mu+pc+fx)*end;mix=lev(mix,-14.6);pk=.86;ab=np.abs(mix).max(1);G=np.minimum(1,pk/np.maximum(ab,1e-6));from scipy.ndimage import minimum_filter1d,uniform_filter1d
G=uniform_filter1d(minimum_filter1d(G,int(.012*SR)),int(.010*SR));mix=np.clip(mix*G[:,None],-pk,pk);sf.write(f'{OUT}/mix.wav',mix,SR,subtype='PCM_24')
print('loudness %.1f peak %.2f dB'%(M.integrated_loudness(mix),20*np.log10(np.abs(mix).max())))
for a in range(0,63,3):print(a,'%.0f'%(20*np.log10(np.sqrt((mix[a*SR:(a+3)*SR]**2).mean())+1e-6)),end=' | ')
