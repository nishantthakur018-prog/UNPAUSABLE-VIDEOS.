# Part 3 sound: liquid iron, the solid core, weightless silence, things falling up
src=open('helpers_audio.py').read();src=src[:src.index('# lightning opening')].replace('m=M(22)','m=M(690/24)');exec(src)
G=24
def creak(d,f0,f1):
    x=T(d);p=np.cumsum(np.linspace(f0,f1,len(x))*(1+.25*np.sin(2*np.pi*3.1*x)))/SR;s=np.sign(np.sin(2*np.pi*p))*.5+noise(d,80,900)[:len(x)]*.4;return filt(s,150,1400)*np.sin(np.pi*x/d)**1.5
def grind(d,lo=60,hi=700):
    x=T(d);n=filt(noise(d,lo,hi),lo,hi)[:len(x)];return n*(.65+.35*np.sin(2*np.pi*7.3*x)*np.sin(2*np.pi*1.7*x))
def shard(f,d=1.8): x=T(d);return sum(np.sin(2*np.pi*f*k*x)*np.exp(-x*(2+k))/k for k in(1,2.76,5.4))
def clang(g=1):
    x=T(1.6);return (sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*q) for f,a,q in((71,1.2,7),(143,.8,6),(231,.5,5),(387,.35,5),(612,.25,7),(1130,.12,10)))+filt(noise(1.6,300,5000)[:len(x)]*np.exp(-x*60),300,5000)*1.2)*g
def blub(f): x=T(.25);return np.sin(2*np.pi*np.cumsum(f*(1+2.5*x))/SR)*np.exp(-x*18)
def mot(a,b,g):
    d=(b-a)/G;x=T(d);h=sum(np.sin(2*np.pi*f*x+i)/(i+1) for i,f in enumerate((50,100,150,233)))*.5+filt(noise(d,60,500),60,500)[:len(x)]*.8;m.add(h*env(len(x),.12,.15),a/G,g)
def ting(f,d=1.6,b=5): x=T(d);return sum(np.sin(2*np.pi*f*k*x)*np.exp(-x*b*k**.7)/k for k in(1,2.76,5.4))
R=np.random.default_rng(31)
# 1 the outer core: a roaring, bubbling sea of metal
m.add(boom(34,2.6),0,1.3);mot(0,468,.22);r=filt(noise(468/G,30,420),30,420);m.add(r*env(len(r),.05,.4),0,.55)
m.add(pad([41.2,61.7,82.4],12,.4,1.2),0,.36)
for i in range(70):m.add(filt(blub(60+R.random()*160),40,900),R.random()*(282/G),.25+.25*R.random(),R.random()*1.6-.8)
for t in(44,104,176):m.add(boom(46,1.2),t/G,.55)
# 2 something solid is coming
x=T(40/G);m.add(np.sin(2*np.pi*np.cumsum(np.interp(x,[0,40/G],[60,340]))/SR)*(x/(40/G))**2,244/G,.45);m.add(whoosh(1.6),(284-38)/G,.9)
m.add(boom(26,3.4),284/G,1.6);m.add(clang(1.2),284/G,.9);m.add(filt(noise(.5,800,9000)*np.exp(-T(.5)*9),800,9000),284/G,.6)
# 3 the inner core: crystal
m.add(pad([110,164.8,220,329.6],7,.8,1.5,2),292/G,.22);g_=grind((468-296)/G,40,260);m.add(g_*env(len(g_),.3,.6),296/G,.45)
for i in range(26):m.add(shard(1300+R.random()*2800,1.2),(296+R.random()*160)/G,.04+.04*R.random(),R.random()*1.8-.9)
for t in(290,356,416):m.add(boom(44,1.0),t/G,.5)
m.add(creak(1.4,70,30),448/G,.45)
# 4 stop at the centre, then weightless quiet
m.add(boom(27,3.2),468/G,1.5);m.add(clang(1),468/G,.9);f_=filt(noise(1.2,30,160),30,160);m.add(f_*env(len(f_),.02,.8),468/G,.4)
m.add(pad([329.6,415.3,493.9,659.3],(578-480)/G,1.5,1.2,2),480/G,.16)
for t in(506,552):m.add(boom(40,1.4),t/G,.35)
for i in range(9):m.add(ting(1800+R.random()*1500,2.0,2.5),(490+i*10+R.random()*6)/G,.05,R.random()*1.6-.8)
# 5 moving again; everything falls up and hits the ceiling; counter ticks
mot(578,690,.22);x=T((690-578)/G);m.add(np.sin(2*np.pi*np.cumsum(np.interp(x,[0,x[-1]],[45,120]))/SR)*(x/x[-1]),578/G,.35)
for t in(626,634,639,643,646,650,652,655):m.add(clang(.35),t/G,.35+.2*R.random(),R.random()*1.4-.7);m.add(ting(2200+R.random()*1800,.7,6),t/G,.12)
tt=592
while tt<686:m.add(tick(2400),tt/G,.25);tt+=max(2,int(14-(tt-592)*.13))
m.add(rev(noise(1.4,200,8000)*np.exp(-T(1.4)*3)),664/G-1.4,.6);m.add(boom(30,2.4),664/G,1.2);m.add(pad([36.7,38.9,73.4,77.8],1.1,.05,.3),664/G,.5)
m.save('p3.wav',.30)
