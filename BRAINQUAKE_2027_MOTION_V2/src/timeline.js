// MASTER TIMELINE. 100 BPM: beat 0.6 s, bar 2.4 s, 20 bars = 48 s. Every main move: [start, duration, easing]. Picture and sound both read this file.
import {EASE,P,rnd} from './core.js';
export const DUR=48,BEAT=.6;
export const SCENES={request:0,chances:7.2,gone:14.4,tomorrow:19.2,y2027:28.8,turn:36.0,brand:43.2};
export const TL={
 // 1 the request
 'req.reveal':[.55,.75,'io4'],'req.push':[1.15,.8,'io4'],'req.orbit':[1.15,2.6,'ioS'],'req.whip':[3.6,.5,'io5'],'req.press':[4.12,.22,'lin'],'req.leave':[4.2,.6,'in3'],'req.fill':[4.2,.55,'in4'],'req.hold':[4.8,.9,'lin'],
 'req.shatter':[5.7,1.5,'out4'],'req.dotUp':[6.72,.48,'ioS'],
 // 2 365 chances
 'cha.form':[7.2,1.0,'out4'],'cha.orbit':[7.2,2.6,'out2'],'cha.unroll':[9.45,.9,'io4'],'cha.crane':[9.45,1.25,'io3'],'cha.count':[9.6,1.2,'io3'],'cha.open':[9.6,.8,'io4'],'cha.expand':[11.72,.42,'in4'],'cha.off':[12.3,.9,'lin'],'cha.dive':[13.3,1.1,'in3'],'cha.line':[13.55,.85,'io4'],
 // 3 the year is gone
 'gon.run':[14.4,2.4,'yearRun'],'gon.turn':[15.7,1.15,'io4'],'gon.creep':[16.8,1.2,'lin'],'gon.end':[18.0,.05,'lin'],'gon.break':[18.0,1.2,'outX'],'gon.white':[18.86,.34,'in4'],
 // 4 tomorrow
 'tom.drift':[19.2,1.9,'ioS'],'tom.through':[20.85,.75,'in4'],'tom.fly':[21.6,5.4,'lin'],'tom.arrive':[21.6,.6,'outX'],'tom.gather':[25.75,.5,'io4'],'tom.grow':[26.4,.6,'in3'],
 // 5 today, 2027
 'yea.day':[28.8,.35,'outX'],'yea.collapse':[29.62,.4,'in4'],'yea.line':[30.0,.45,'out4'],'yea.draw':[30.3,.9,'io3'],'yea.solid':[31.2,.5,'outX'],'yea.orbit':[31.2,4.0,'ioS'],'yea.thin':[35.3,.55,'io4'],'yea.white':[35.62,.38,'in4'],
 // 6 your turn
 'tur.shrink':[37.05,.6,'io4'],'tur.field':[37.3,.8,'out4'],'tur.push':[37.45,.75,'io4'],'tur.pull':[40.65,.75,'io4'],'tur.blank':[41.0,.4,'io4'],'tur.hand':[41.55,.75,'out3'],'tur.press':[42.5,.22,'lin'],'tur.fill':[42.6,.55,'io5'],'tur.black':[42.85,.3,'lin'],
 // 7 brainquake
 'bra.gather':[43.2,1.2,'io3'],'bra.orbit':[43.2,3.6,'out3'],'bra.mark':[45.0,.5,'outX'],'bra.line':[45.6,.8,'lin']};
EASE.yearRun=x=>x<.62?.80*(x/.62)**2.2:.80+.20*(1-(1-(x-.62)/.38)**2.6);
export const A=(k,t)=>{const v=TL[k];if(!v)throw Error('no cue '+k);return EASE[v[2]](P(t,v[0],v[1]))};
export const at=k=>TL[k][0],end=k=>TL[k][0]+TL[k][1];
const type=(s,a,b,seed)=>{let g=[],n=0;[...s].forEach((c,i)=>{n+=i?(.55+rnd(i+seed*37)*.9)*(s[i-1]===' '?1.5:1):0;g.push(n)});return g.map(x=>a+(b-a)*x/n)};
export const Q1='Give me 2026 back.',K1=type(Q1,1.75,3.45,1),Q2='In 2027, I will ',K2=type(Q2,37.95,38.85,4);
export const SLAM=[['GIVE',4.5],['ME',4.65],['2026',4.8],['BACK.',4.95]];
export const ASK=[['HOW MANY',12.0],['DID YOU',12.3],['USE?',12.6]];
export const PUT=[['What',19.2],['did',19.5],['you',19.8],['put',20.1],['off?',20.4]];
export const LATER=[['Gym',22.2],['Guitar',22.8],['Read more',23.4],['Travel',24.0],['Call Dad',24.6]];
export const MONTHS='JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split(' ');
export const SLOT=[['call.',39.0],['start.',39.6],['finish.',40.2]];
// how many sub-frames each stretch gets (motion blur 180 degrees, lens blur). still moments get fewer
export const SAMPLES=[[0,.5,8],[.5,2,16],[2,3.5,12],[3.5,4.25,18],[4.25,5.0,20],[5.0,5.68,10],[5.68,6.2,16],[6.2,7.2,12],[7.2,9.4,12],[9.4,10.9,16],[10.9,11.7,10],[11.7,14.4,16],[14.4,16.8,20],[16.8,18,8],[18,18.6,16],[18.6,19.2,14],[19.2,20.8,12],[20.8,22.2,18],[22.2,26.4,12],[26.4,27.02,18],[27.02,28.18,8],[28.18,30,16],[30,31.2,12],[31.2,31.8,18],[31.8,35.2,12],[35.2,36.4,18],[36.4,38,14],[38,42.4,12],[42.4,43.2,18],[43.2,44.4,10],[44.4,45.2,14],[45.2,49,8]];
// ---------- sound cues
export const SFX=[];const E=(t,name,g=1,v=0)=>SFX.push({t,name,g,v});
E(0,'sub',.6);E(0.02,'tick',.6);E(.6,'whoosh',.8);E(.75,'glow',.5);K1.forEach((t,i)=>E(t,Q1[i]===' '?'space':'key',.8+rnd(i)*.4,Math.floor(rnd(i*3+1)*6)));
E(3.7,'whoosh',.8);E(4.15,'click',1.1);E(4.2,'send',.9);SLAM.forEach(([,t],i)=>E(t,'slam',i===2?1.3:.75,i));E(5.52,'glitch',.9);E(5.7,'shatter',.8);E(6.0,'pop',.4);E(6.15,'pop',.4);E(6.45,'tick');E(6.75,'rise',.9);
E(7.2,'impact',1.2);E(7.22,'swarm',.8);E(9.45,'whoosh',.8);E(9.6,'counter',.8);E(10.8,'impact',.7);E(10.8,'pop',.6);E(11.6,'whoosh',1);ASK.forEach(([,t],i)=>E(t,'pop',.8,i));E(12.3,'powerdown',.8);E(13.5,'rev',1);E(13.9,'whoosh',.9);
MONTHS.forEach((m,i)=>E(0,'month',.7,i));E(16.8,'brake',.9);[17.1,17.4,17.7].forEach(t=>E(t,'tick',.9));E(18,'impact',1.3);E(18.0,'shatter',1.1);E(18.75,'whoosh',.7);
PUT.forEach(([,t],i)=>E(t,'pop',.7,i));E(21.0,'whoosh',1);LATER.forEach(([,t],i)=>{E(t,'stamp',.9,i)});E(25.8,'whoosh',.6);E(26.4,'rise2',.9);E(27.0,'stop',1);
[28.2,28.26,28.32,28.38,28.44,28.5].forEach((t,i)=>E(t,'drop',.7,i));E(28.8,'slam',1.3,2);E(28.8,'day',.9);E(29.6,'rev',.8);E(30.0,'tick',1);E(30.3,'draw',.9);E(31.2,'impact',1.3);E(31.24,'crackle',.5);E(33.6,'impact',.5);E(35.5,'whoosh',.9);
E(36.0,'slam',.9,0);E(36.6,'slam',.9,1);E(37.3,'whoosh',.6);K2.forEach((t,i)=>E(t,Q2[i]===' '?'space':'key',.8+rnd(i+50)*.4,Math.floor(rnd(i*3+9)*6)));SLOT.forEach(([,t],i)=>E(t,'slot',1,i));E(40.8,'whoosh',.6);E(42.55,'click',1.2);E(42.7,'whoosh',.8);
E(43.2,'gather',1);E(44.4,'brand',1.3);E(45.0,'pop',.6);E(45.6,'tick',.5);
// month clicks follow the real position of the playhead
const run=t=>A('gon.run',t);SFX.filter(e=>e.name==='month').forEach(e=>{let a=14.4,b=16.8;for(let k=0;k<30;k++){const m=(a+b)/2;run(m)<e.v/12+.004?a=m:b=m}e.t=a});
SFX.sort((a,b)=>a.t-b.t);
