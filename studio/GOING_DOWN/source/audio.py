import re
src=open('../pilots/audio3.py').read();src=src[:src.index('# lightning opening')].replace('m=M(22)','m=M(640/24)');exec(src)
G=24
def sw(f0,f1,d,shape='s'): x=T(d);return np.sin(2*np.pi*np.cumsum(np.linspace(f0,f1,len(x)))/SR)
def bell(f,d=2.2): x=T(d);return (np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*2.01*f*x)*np.exp(-x*3)+.2*np.sin(2*np.pi*3.02*f*x)*np.exp(-x*6))*np.exp(-x*2.1)
def creak(d,f0,f1):
    x=T(d);p=np.cumsum(np.linspace(f0,f1,len(x))*(1+.25*np.sin(2*np.pi*3.1*x)))/SR;s=np.sign(np.sin(2*np.pi*p))*.5+noise(d,80,900)[:len(x)]*.4;return filt(s,150,1400)*np.sin(np.pi*x/d)**1.5
def knock(g=1): x=T(.6);return (np.sin(2*np.pi*88*x)*np.exp(-x*16)+.7*np.sin(2*np.pi*213*x)*np.exp(-x*26)+.5*np.sin(2*np.pi*640*x)*np.exp(-x*34)+filt(noise(.6,200,3000)[:len(x)]*np.exp(-x*70),200,3000))*g
D_=640/G
# car hum all the way until it stops
def mot(a,b,g):
    d=(b-a)/G;x=T(d);h=sum(np.sin(2*np.pi*f*x+i)/(i+1) for i,f in enumerate((50,100,150,233)))*.5+filt(noise(d,60,500),60,500)[:len(x)]*.8;m.add(h*env(len(x),.12,.15),a/G,g)
m.add(filt(noise(3,100,900),100,900)*.5,0,.12)
# 1 the button lights by itself
m.add(filt(noise(.05,800,6000)*np.exp(-T(.05)*80),800,6000),13/G,.8);m.add(bell(880),16/G,.55);m.add(bell(660),30/G,.40);m.add(pad([55,58.3,110],4,.6,.8),.3,.28);m.add(boom(40,2),16/G,.55)
m.add(boom(52,1.2),60/G,.8);mot(60,424,.26)
# 2 sea
w=noise(3.0,200,5000);m.add(w*env(len(w),.5,.6)*(.7+.3*np.sin(2*np.pi*.8*T(3.0)[:len(w)])),66/G,.30);m.add(filt(whoosh(1.6),80,900),108/G,1.0);R=np.random.default_rng(3)
for i in range(26):
    f=300+R.random()*700;x=T(.10);m.add(np.sin(2*np.pi*np.cumsum(f*(1+x*7))/SR)*np.sin(np.pi*x/.10),(112+R.random()*40)/G,.10,R.random()*1.6-.8)
# under water: low, wide
u=noise((640-126)/G,30,240);m.add(u*env(len(u),.8,.3),126/G,.42);m.add(pad([73.4,110,146.8,220],5.4,1,1.4),130/G,.26)
x=T(2.6);m.add(np.sin(2*np.pi*np.cumsum(260+130*np.sin(np.pi*x/2.6)**2)/SR)*np.sin(np.pi*x/2.6)**2,150/G,.13,-.5);m.add(np.sin(2*np.pi*np.cumsum(190+90*np.sin(np.pi*x/2.6))/SR)*np.sin(np.pi*x/2.6)**2,196/G,.13,.6)
# dark
m.add(pad([49,51.9,98],5,1.2,1),204/G,.42);m.add(boom(33,3),240/G,1.0);m.add(creak(1.6,46,31),226/G,.28,.5)
# wreck
m.add(pad([41.2,61.7,65.4,123.5],4.2,.6,.9),264/G,.5);m.add(creak(2.4,38,24),276/G,.42,-.5);m.add(bell(196,3.2),300/G,.28);m.add(bell(185,3),326/G,.2)
# plunge
x=T(3.0);m.add(np.sin(2*np.pi*np.cumsum(70*2**(x/3*2.2))/SR)*(x/3)**1.6,348/G,.34);n=noise(3.0,200,3000);m.add(n*(T(3.0)[:len(n)]/3)**2,348/G,.38)
for i in range(9):m.add(creak(.5+R.random()*.5,60+R.random()*50,40),(352+i*7+R.random()*4)/G,.34,R.random()*1.6-.8)
for t in(358,371,383,396,407):m.add(boom(45,.8),t/G,.7);m.add(filt(noise(.2,1000,7000)*np.exp(-T(.2)*30),1000,7000),t/G,.16)
m.add(boom(29,3),423/G,1.35);m.add(knock(1),423/G,.8);m.add(bell(880),442/G,.45);m.add(bell(660),452/G,.32)
# silence, then
m.add(pad([36.7,38.9],5.6,1.5,.4),440/G,.22)
for t in(474,476,478):m.add(filt(noise(.09,1000,8000)*np.exp(-T(.09)*40),1000,8000),t/G,.35)
m.add(boom(38,1),480/G,.7);m.add(rev(filt(noise(.8,100,2000),100,2000)*np.exp(-T(.8)*4)),480/G-.0,.18)
x=T(2.2);m.add(sum(np.sin(2*np.pi*f*x*(1+.002*np.sin(6*x+f)))for f in(277.2,293.7,415.3))*np.exp(-x*1.2)*.25,496/G,.6)
for t,g in((506,1.0),(516,1.0),(526,1.25)):m.add(knock(),t/G,g);m.add(boom(50,.9),t/G,g*.6)
# new button
m.add(filt(noise(.05,800,6000)*np.exp(-T(.05)*80),800,6000),559/G,.5);x=T(.85);m.add(filt(noise(.85,500,4000),500,4000)[:len(x)]*np.sin(np.pi*x/.85),562/G,.22);m.add(knock(.6),584/G,.4)
m.add(bell(587),590/G,.6);m.add(bell(415),602/G,.55);m.add(boom(30,2.4),590/G,1.2);m.add(pad([36.7,55,58.3,73.4],2.2,.2,.15),590/G,.5)
x=T(1.5);m.add(sw(60,240,1.5)*(x/1.5)**2,604/G,.4)
m.add(boom(30,.9),626/G,1.4);m.add(creak(.55,90,40),626/G,.6);n=noise(.58,200,6000);m.add(n*(T(.58)[:len(n)]/.58),626/G,.6)
m.save('p1.wav',.32)
