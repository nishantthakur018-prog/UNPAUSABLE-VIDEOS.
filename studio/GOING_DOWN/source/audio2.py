import re
src=open('../pilots/audio3.py').read();src=src[:src.index('# lightning opening')].replace('m=M(22)','m=M(690/24)');exec(src)
G=24
def sw(f0,f1,d,shape='s'): x=T(d);return np.sin(2*np.pi*np.cumsum(np.linspace(f0,f1,len(x)))/SR)
def bell(f,d=2.2): x=T(d);return (np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*2.01*f*x)*np.exp(-x*3)+.2*np.sin(2*np.pi*3.02*f*x)*np.exp(-x*6))*np.exp(-x*2.1)
def creak(d,f0,f1):
    x=T(d);p=np.cumsum(np.linspace(f0,f1,len(x))*(1+.25*np.sin(2*np.pi*3.1*x)))/SR;s=np.sign(np.sin(2*np.pi*p))*.5+noise(d,80,900)[:len(x)]*.4;return filt(s,150,1400)*np.sin(np.pi*x/d)**1.5
def knock(g=1): x=T(.6);return (np.sin(2*np.pi*88*x)*np.exp(-x*16)+.7*np.sin(2*np.pi*213*x)*np.exp(-x*26)+.5*np.sin(2*np.pi*640*x)*np.exp(-x*34)+filt(noise(.6,200,3000)[:len(x)]*np.exp(-x*70),200,3000))*g
D_=690/G
def mot(a,b,g):
    d=(b-a)/G;x=T(d);h=sum(np.sin(2*np.pi*f*x+i)/(i+1) for i,f in enumerate((50,100,150,233)))*.5+filt(noise(d,60,500),60,500)[:len(x)]*.8;m.add(h*env(len(x),.12,.15),a/G,g)
m.add(filt(noise(3,100,900),100,900)*.5,0,.12)

R=np.random.default_rng(9)
def grind(d,lo=60,hi=700):
    x=T(d);n=filt(noise(d,lo,hi),lo,hi)[:len(x)];return n*(.65+.35*np.sin(2*np.pi*7.3*x)*np.sin(2*np.pi*1.7*x))
def rush(a,b,g):
    d=(b-a)/G;x=T(d);e=np.sin(np.pi*np.clip(x/d,0,1))**.8;m.add(filt(noise(d,120,4500),120,4500)[:len(x)]*e,a/G,g);m.add(np.sin(2*np.pi*np.cumsum(55+130*e)/SR)*e,a/G,g*.9);m.add(grind(d,40,300)*e,a/G,g*1.3)
def shard(f,d=1.8): x=T(d);return sum(np.sin(2*np.pi*f*k*x)*np.exp(-x*(2+k))/k for k in(1,2.76,5.4))
def clang(g=1):
    x=T(1.6);return (sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*q) for f,a,q in((71,1.2,7),(143,.8,6),(231,.5,5),(387,.35,5),(612,.25,7),(1130,.12,10)))+filt(noise(1.6,300,5000)[:len(x)]*np.exp(-x*60),300,5000)*1.2)*g
# 1 straight through the sea floor
m.add(boom(34,2.6),0,1.35);m.add(knock(1),0,.7);m.add(grind(3.2,80,1600)*env(int(3.2*SR),.02,1),0,.55);m.add(creak(1.4,70,40),.2,.35,-.4);mot(0,468,.24);m.add(boom(46,1.4),32/G,.9)
g=grind((168-60)/G,45,420);m.add(g*env(len(g),.4,.5),60/G,.42);m.add(pad([49,58.3,98],5.2,1,1.2),30/G,.34)
for t in(28,49,71,88):m.add(filt(noise(.35,200,2500)*np.exp(-T(.35)*14),200,2500),t/G,.35,R.random()*1.4-.7)
# drill bit
m.add(shard(523,2.4),112/G,.22,.4);m.add(clang(.5),126/G,.5,.4);m.add(creak(1.1,52,34),132/G,.35,.5);m.add(boom(40,1.6),106/G,.7)
rush(156,236,.42);m.add(boom(36,2),236/G,1.0)
# diamonds
m.add(pad([146.8,220,293.7,440],3.2,.4,1),234/G,.24)
for i in range(16):m.add(shard(1200+R.random()*2600,1.1),(238+i*3.4+R.random()*2)/G,.045+.03*R.random(),R.random()*1.8-.9)
rush(292,336,.40);m.add(boom(36,2),334/G,.95)
# mantle
m.add(pad([55,82.4,110,164.8],3.8,.5,1),332/G,.42);g=grind(76/G,35,240);m.add(g*env(len(g),.3,.4),334/G,.55);m.add(boom(48,1.2),368/G,.7);m.add(creak(1.6,44,28),372/G,.3,-.5)
rush(400,470,.62)
for t in(414,424,433,441,448,454,459,463):m.add(boom(46,.7),t/G,.6);m.add(creak(.5,80,45),t/G,.28,R.random()*1.4-.7)
# stop
m.add(boom(27,3.2),468/G,1.5);m.add(clang(1),468/G,.9);m.add(creak(1.5,64,24),471/G,.45);f_=filt(noise(172/G,30,160),30,160);m.add(f_*env(len(f_),.6,.1),468/G,.40)
for i in range(18):m.add(filt(noise(.03,900,6000)*np.exp(-T(.03)*120),900,6000),(476+R.random()*140)/G,.12*R.random()+.04,R.random()*1.6-.8)
# knocking: far, then in the steel
for t,g in((504,.8),(512,.8),(520,.95)):m.add(knock(),t/G,g,-.35);m.add(boom(50,.8),t/G,g*.5)
x=T(3.6);m.add(sum(np.sin(2*np.pi*f*x*(1+.002*np.sin(6*x+f)))for f in(277.2,293.7,415.3))*np.sin(np.pi*x/3.6)*.16,506/G,.6)
for t,g in((540,1.0),(550,1.05),(560,1.2)):m.add(clang(),t/G,g,-.15);m.add(boom(44,1.2),t/G,g*.8)
# the hand
d=(628-574)/G;x=T(d);m.add(creak(d,34,120),574/G,.75);m.add(creak(d,51,83),574/G,.5,.4);m.add(filt(noise(d,900,5000),900,5000)[:len(x)]*(x/d)**2*(.6+.4*np.sin(2*np.pi*11*x)),574/G,.30);m.add(np.sin(2*np.pi*np.cumsum(60*2**(x/d*1.6))/SR)*(x/d)**2,574/G,.5);m.add(pad([36.7,38.9,73.4,77.8],2.6,1.6,.15),572/G,.5)
m.add(boom(30,2.6),628/G,1.5);m.add(filt(noise(.09,1000,8000)*np.exp(-T(.09)*40),1000,8000),628/G,.5);m.add(knock(.8),650/G,.55);m.add(knock(.8),658/G,.55)
m.save('p2.wav',.32)
