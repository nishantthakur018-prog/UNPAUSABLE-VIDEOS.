# Part 4 sound: deep water hum (hook), back in time through crystal core, liquid iron, grinding rock, a stop,
# doors opening on silent water, the fall back in, and the Part 1 panel tick at the end.
src=open('helpers_audio.py').read();src=src[:src.index('# lightning opening')].replace('m=M(22)','m=M(672/24)');exec(src)
G=24
def grind(d,lo=60,hi=700):
    x=T(d);n=filt(noise(d,lo,hi),lo,hi)[:len(x)];return n*(.65+.35*np.sin(2*np.pi*7.3*x)*np.sin(2*np.pi*1.7*x))
def shard(f,d=1.8): x=T(d);return sum(np.sin(2*np.pi*f*k*x)*np.exp(-x*(2+k))/k for k in(1,2.76,5.4))
def clang(g=1):
    x=T(1.6);return (sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*q) for f,a,q in((71,1.2,7),(143,.8,6),(231,.5,5),(387,.35,5),(612,.25,7),(1130,.12,10)))+filt(noise(1.6,300,5000)[:len(x)]*np.exp(-x*60),300,5000)*1.2)*g
def blub(f): x=T(.25);return np.sin(2*np.pi*np.cumsum(f*(1+2.5*x))/SR)*np.exp(-x*18)
def bubble(f): x=T(.18);return np.sin(2*np.pi*np.cumsum(f*(1+3*x))/SR)*np.exp(-x*30)
def mot(a,b,g):
    d=(b-a)/G;x=T(d);h=sum(np.sin(2*np.pi*f*x+i)/(i+1) for i,f in enumerate((50,100,150,233)))*.5+filt(noise(d,60,500),60,500)[:len(x)]*.8;m.add(h*env(len(x),.12,.15),a/G,g)
R=np.random.default_rng(44)
# 0 hook: the doors already open on deep water: low hum, sinking bubbles, door rumble
h=filt(noise(44/G+.3,25,180),25,180);m.add(h*env(len(h),.01,.3),0,.7);m.add(pad([36.7,55,73.4],44/G+.4,.02,.3),0,.45)
for i in range(14):m.add(filt(bubble(300+R.random()*500),150,2000),R.random()*(42/G),.18,R.random()*1.4-.7)
d_=filt(noise(44/G,80,900),80,900);m.add(d_*env(len(d_),.02,.2),0,.28)
# 1 back in time: tape-rewind glitch into the crystal core, then racing up
m.add(rev(noise(.6,300,9000)*np.exp(-T(.6)*5)),44/G-.6,.7);m.add(boom(30,2.6),44/G,1.4);m.add(clang(1),44/G,.7)
mot(44,436,.22);r=filt(noise((436-44)/G,30,420),30,420);m.add(r*env(len(r),.05,.4),44/G,.5)
m.add(pad([110,164.8,220,329.6],(140-48)/G,.6,.6,2),48/G,.2);g_=grind((140-46)/G,40,260);m.add(g_*env(len(g_),.2,.3),46/G,.4)
for i in range(18):m.add(shard(1300+R.random()*2800,1.2),(48+R.random()*88)/G,.04+.04*R.random(),R.random()*1.8-.9)
# 2 liquid iron
m.add(boom(34,2.0),140/G,1.1);m.add(pad([41.2,61.7,82.4],(250-140)/G,.3,.8),140/G,.34)
for i in range(46):m.add(filt(blub(60+R.random()*160),40,900),(140+R.random()*108)/G,.25+.25*R.random(),R.random()*1.6-.8)
# 3 mantle and crust: grinding rock, heavy, slower
m.add(boom(40,1.8),250/G,1.0);g2=grind((380-250)/G,50,600);m.add(g2*env(len(g2),.3,.4),250/G,.55)
m.add(pad([49,73.4,98],(380-252)/G,.8,.6),252/G,.26)
m.add(boom(44,1.4),380/G,.9);g3=grind((444-380)/G,80,1200);m.add(g3*env(len(g3),.1,.2),380/G,.6)
for t in(312,382):m.add(boom(46,1.0),t/G,.5)
# 4 breaking through the sea floor and the stop
m.add(whoosh(1.2),436/G,.8);m.add(filt(noise(1.0,60,900)*np.exp(-T(1.0)*2),60,900),444/G,.8)
m.add(boom(27,3.2),462/G,1.6);m.add(clang(1.2),462/G,1.0)
# 5 doors open: quiet deep water
x=T(48/G);m.add(filt(noise(48/G,120,1400),120,1400)*np.sin(np.pi*x/x[-1])**1.2,476/G,.35);m.add(pad([36.7,55,73.4,110],(600-476)/G,1.2,1,2),476/G,.30)
for i in range(16):m.add(filt(bubble(250+R.random()*450),150,2000),(480+R.random()*110)/G,.12,R.random()*1.4-.7)
for t in(472,530):m.add(boom(40,1.2),t/G,.45)
m.add(filt(noise(1.0,80,900),80,900)*env(int(1.0*SR),.05,.4),578/G,.3)
# 6 the fall back in: motor drops, counter ticks DOWN, then the cover clicks back
m.add(boom(30,2.4),600/G,1.3);x=T((672-600)/G);m.add(np.sin(2*np.pi*np.cumsum(np.interp(x,[0,x[-1]],[120,45]))/SR)*(x/x[-1])**.5,600/G,.3)
tt=604
while tt<668:m.add(tick(2400),tt/G,.22);tt+=max(3,int(4+(tt-604)*.12))
m.add(filt(clang(.5),300,6000),642/G,.4);m.add(tick(3100),646/G,.6)
m.save('p4.wav',.30)
