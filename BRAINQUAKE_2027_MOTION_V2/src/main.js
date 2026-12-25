import {frame,QS} from './core.js';
import {DUR,SAMPLES,SCENES} from './timeline.js';
import {request} from './scenes/s1_request.js';import {chances} from './scenes/s2_chances.js';import {gone} from './scenes/s3_gone.js';import {question,night} from './scenes/s4_tomorrow.js';import {today,year} from './scenes/s5_2027.js';import {turn} from './scenes/s6_turn.js';import {brand} from './scenes/s7_brand.js';
// scenes hand over an object, not a cut: dot, eleven days, line, hole in the "o", falling letters, point, upright line, button, black
const scene=t=>t<7.2?request(t):t<14.4?chances(t):t<19.2?gone(t):t<21.6?question(t):t<28.8?night(t):t<30?today(t):t<35.99?year(t):t<43.2?turn(t):brand(t);
const SHUT=1/60; // 180 degrees at 30 fps
const draw=t=>{t=Math.max(0,Math.min(DUR-.02,t));let n=(SAMPLES.find(([a,b])=>t>=a-1e-4&&t<b-1e-4)||[0,0,8])[2];if(QS<.6)n=Math.max(4,Math.round(n/2));
 // never blur across a scene change
 const nx=[7.2,14.4,19.2,21.6,28.8,30,35.99,43.2,4.8,5.7,18,31.2,44.4,27,28.2].filter(c=>c>t+1e-4&&c<t+SHUT)[0];frame(t+1e-5,scene,n,nx?Math.max(.0005,nx-t-2e-5):SHUT)};
let cur=0;const ready=(async()=>{await Promise.all(['logo','wordmark'].map(i=>document.getElementById(i).decode()));draw(cur)})();
window.addEventListener('hf-seek',e=>{cur=e.detail.time;draw(cur)});window.__draw=draw;window.__ready=ready;window.__hf=window.__hf||{};(window.__hf.buildReady=window.__hf.buildReady||{}).film=ready;
