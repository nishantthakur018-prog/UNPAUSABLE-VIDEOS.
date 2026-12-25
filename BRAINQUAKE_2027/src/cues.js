// Central cue sheet: the single source for picture AND sound timing.
import {at} from './beat_map.js';
const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
// natural typing: uneven gaps, a longer breath after each word
const type=(s,a,b,seed)=>{let g=[],n=0;[...s].forEach((c,i)=>{n+=i?(.6+rnd(i+seed*37)*.9)*(s[i-1]===' '?1.55:1):0;g.push(n)});const L=n||1;return g.map(x=>at(a+(b-a)*x/L))};
export const SCENES={s1:[at(0),at(7)],s2:[at(7),at(18)],s3:[at(18),at(30)],s4:[at(30),at(41)],s5:[at(41),at(54)],s6:[at(54),at(68)],s7:[at(68),at(75)]};
export const CHAT=[
 {who:'me',text:'I think I wasted 2026.',keys:type('I think I wasted 2026.',7.7,10.0,1),t:at(10.5)},
 {who:'ai',text:'Why do you feel that way?',think:at(10.75),t:at(11.5)},
 {who:'me',text:'I had so many plans.',keys:type('I had so many plans.',12.3,13.6,2),t:at(13.8)},
 {who:'me',text:"I kept saying I'd start tomorrow.",keys:type("I kept saying I'd start tomorrow.",14.05,15.6,3),t:at(15.8)},
 {who:'me',text:'But tomorrow never came.',keys:type('But tomorrow never came.',16.1,17.35,4),t:at(17.6)},
 {who:'ai',text:'Then be honest about what happened.',think:at(17.8),t:at(18.3)},
 {who:'ai',text:'You had time. What did you do with it?',think:at(18.9),t:at(19.5)},
 {who:'me',text:'So what should I do now?',keys:type('So what should I do now?',30.6,32.0,5),t:at(32.3)},
 {who:'ai',text:'Stop trying to fix an entire year in one night.',think:at(32.6),t:at(33.3)},
 {who:'ai',text:'Choose one thing you will actually do tomorrow.',think:at(35.0),t:at(35.7)},
];
export const WRITE={day:[at(42.9),at(44.6)],tom:[at(44.95),at(46.7)],prom:[at(47.0),at(48.3)],line:[at(48.55),at(49.35)]};
const E=(t,name,g=1)=>({t:at(t),name,g});
export const STEPS=[59.0,59.5,60.0,60.5,61.0].map(x=>at(x)).concat([63,63.75,64.5,65.25].map(x=>at(x)));
// sound events (one per visible action) -> tools/make_sfx.py
export const SFX=[E(.0,'key'),E(1,'boot'),E(2,'impact'),E(3.0,'shatter',.7),E(4,'impact',.9),E(6.4,'whoosh'),E(7.35,'click'),
 E(21,'glitch'),E(21.3,'riser_short'),E(22,'impact'),E(23.55,'pages'),E(24,'impact',.9),E(26,'impact'),E(26,'swarm'),E(28,'collapse'),E(29,'sub',.22),
 E(38,'sub',.55),E(40.2,'cloth',.6),E(41.6,'book'),E(42.55,'pen_up'),E(49.35,'line'),E(50,'tick_soft'),E(52,'impact'),E(53.6,'whoosh',.6),
 E(55,'lid'),E(56.5,'clock'),E(57.5,'chair'),E(61.5,'handle'),E(62,'door'),E(62,'impact',.8),E(66,'impact',.7),E(67.0,'impact',.8),E(68,'line'),E(68.5,'impact',.6),E(70.5,'whoosh',.5),E(73,'brand')];
CHAT.forEach(m=>{(m.keys||[]).forEach((t,i)=>SFX.push({t,name:m.text[i]===' '?'space':'key',g:.75+rnd(i*7+t)*.4,v:Math.floor(rnd(i*3+t*11)*6)}));SFX.push({t:m.t,name:m.who==='me'?'send':'reply',g:1});if(m.who==='me')SFX.push({t:m.t-.03,name:'enter',g:1})});
Object.entries(WRITE).forEach(([k,[a,b]])=>SFX.push({t:a,name:'write',d:b-a,g:1}));
STEPS.forEach((t,i)=>SFX.push({t,name:i<5?'step':'step_out',g:1}));
SFX.sort((a,b)=>a.t-b.t);
export {at,rnd,E};
