import sys;sys.path.insert(0,'/home/claude/projects/awe_circuit/kit')
import sound as S,numpy as np
from sound import *
D=22.16;m=Mix(D,seed=77);m.voice('audio/vo.wav');R=np.random.default_rng(6)
S.MOOD['play']=dict(db=-26,root=41,chords=[(0,7,12,16),(-3,4,9,12),(5,9,12,17),(-5,2,7,11)],bar=1.92,pad=.45,pulse=(.24,.30),arp=(.24,.30),bright=2300,low=.7)
S.MOOD['tick']=dict(db=-27,root=38,chords=[(0,7,12,15),(-4,3,8,12)],bar=2.4,pad=.6,pulse=(.4,.22),arp=(.8,.16),bright=1500,low=.6)
m.score([(0,6.40,'play'),(6.40,6.56,'silence'),(6.56,13.32,'tick'),(13.32,D,'play')])
wh=lambda a,g=.2,d=.55,n='cut':m.add('transition',fx.whoosh(d,260,2600,.6),a,g,name=n)
def water(a,d,g,n='water'):
    x=filt(fx.n(d),500,7000)*env(int(d*SR),.08,.15)*(.75+.25*np.sin(tt(d)*29));m.add('foley',x,a,g,name=n)
pop=lambda a,g=.06,f=600:m.add('foley',fx.blip(f),a,g,name='pop')
m.add('foley',fx.chime(1046,.8),.86,.06,name='tick')
wh(2.15)
for k in range(12):pop(2.75+.11*k,.035,380+35*k)
wh(4.55);[m.add('foley',fx.thud(110,.25),a,.08,name='hand') for a in(4.85,5.2,5.55,5.9)]
water(6.5,1.75,.07);m.add('foley',fx.thud(75,.4),7.55,.2,name='wrong')
wh(8.15);[m.add('foley',fx.drop(.3),a,.06,name='drop') for a in(8.6,9.05,9.5,9.9,10.35,10.7)]
wh(10.85,.22,.9,'dive inside')
for k in range(34):m.add('foley',filt(fx.n(.03),2000,6000)*np.exp(-tt(.03)*90),11.15+.062*k,.025,R.uniform(-.4,.4),name='tiny legs' if k==0 else None)
wh(13.2);wh(13.5,.16,.6,'flip');water(14.2,.7,.09,'splash');water(14.9,.95,.04,'swish')
wh(15.75);water(15.95,1.35,.08,'rinse')
wh(17.2);m.add('transition',fx.thud(70,.5),17.5,.24,name='no soap')
wh(18.0)
for k in range(9):pop(18.55+.09*k,.045,800-45*k)
wh(20.55);[m.add('foley',filt(fx.n(.09),1200,5000)*np.exp(-tt(.09)*35),a,.09,name='crunch') for a in(21.35,21.6,21.85)];m.add('foley',fx.chime(1318,1.),21.5,.06,name='done')
m.master('audio',-14.);b=m.check();print(m.report,b)
