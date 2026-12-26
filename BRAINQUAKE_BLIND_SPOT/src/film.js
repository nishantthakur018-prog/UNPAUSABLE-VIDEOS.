// Every frame is a pure function of t (seconds). window.draw(t) paints it.
import {makeEye} from './eye.js';
const C=document.getElementById('c'),g=C.getContext('2d'),W=1080,H=1920;
const BG='#080B12',ICE='#EDF4FA',CY='#35D9E8',VI='#8667FF';
// The experiment. These numbers come from tools/geometry.py. Never animate them between 0 and 11.5 s.
const CX=150,DX=930,Y=700,R=44;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),S=(t,a,b)=>{const x=cl((t-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k;
const io=(t,a,b,f=.16)=>S(t,a,a+f)*(1-S(t,b-f,b));   // visible from a to b
const A=(a,f)=>{if(a<=.003)return;g.save();g.globalAlpha*=a;f();g.restore()};
function txt(s,x,y,size,{c=ICE,f='SG',w=700,al='left',ls=0}={}){g.font=`${w} ${size}px ${f}`;g.textAlign=al;g.textBaseline='alphabetic';g.letterSpacing=ls+'px';g.fillStyle=c;g.fillText(s,x,y);g.letterSpacing='0px'}
function cross(x,y,k=1,c=ICE){g.strokeStyle=c;g.lineWidth=17*k;g.lineCap='butt';g.beginPath();g.moveTo(x-48*k,y);g.lineTo(x+48*k,y);g.moveTo(x,y-48*k);g.lineTo(x,y+48*k);g.stroke()}
function dot(x,y,r=R,c=CY){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
function eyeIcon(x,y,w,open,c){ // lids meet when open=0
  const h=w*.33*open;g.strokeStyle=c;g.lineWidth=9;g.lineCap='round';g.lineJoin='round';
  g.save();g.beginPath();g.moveTo(x-w/2,y);g.quadraticCurveTo(x,y-h*2,x+w/2,y);g.quadraticCurveTo(x,y+h*2,x-w/2,y);g.clip();g.fillStyle=c;g.beginPath();g.arc(x,y,w*.17,0,7);g.fill();g.restore();
  const low=(1-open)*w*.12;g.beginPath();g.moveTo(x-w/2,y);g.quadraticCurveTo(x,y-h*2+low*2,x+w/2,y);g.stroke();g.beginPath();g.moveTo(x-w/2,y);g.quadraticCurveTo(x,y+h*2+low*2,x+w/2,y);g.stroke();
  A(1-open,()=>{for(const k of[-.28,0,.28]){g.beginPath();g.moveTo(x+k*w,y+low+4);g.lineTo(x+k*w*1.25,y+low+24);g.stroke()}})}
function arrowUp(x,y,c){g.strokeStyle=c;g.lineWidth=8;g.lineCap=g.lineJoin='round';g.beginPath();g.moveTo(x,y+62);g.lineTo(x,y);g.moveTo(x-20,y+22);g.lineTo(x,y);g.lineTo(x+20,y+22);g.stroke()}
// Opening screen: used at 0 s and again at 20 s, so the loop has no seam
function opening(t,a,top,big,closed){A(a,()=>{
  txt(top,CX-48,380,46,{c:CY,f:'PM',w:500,ls:3});txt(big,CX-52,500,big.length>19?76:92,{});
  eyeIcon(390,1010,190,1-closed,closed>.5?VI:ICE);eyeIcon(690,1010,190,1,ICE);
  txt('LEFT: CLOSED',390,1140,32,{f:'PM',w:500,al:'center',c:VI});txt('RIGHT: OPEN',690,1140,32,{f:'PM',w:500,al:'center'})})}
function distance(t,a){A(a*.9,()=>{ // side view: eye on the left, phone sliding slowly in and out
  const y=1330,k=.5-.5*Math.cos((t-5)*Math.PI/2.4),px=mix(700,520,t<5?0:k);
  eyeIcon(270,y,110,1,ICE);g.setLineDash([4,14]);g.strokeStyle='#5d6a7c';g.lineWidth=4;g.beginPath();g.moveTo(350,y);g.lineTo(px-24,y);g.stroke();g.setLineDash([]);
  g.strokeStyle=ICE;g.lineWidth=8;g.beginPath();g.roundRect(px-12,y-72,24,144,10);g.stroke();
  txt('about 20 cm',800,y+12,34,{f:'PM',w:500})})}
function field(t,a){ // simple stripes: the brain continues the pattern across the gap
  A(a,()=>{g.lineWidth=7;g.strokeStyle='#33435a';const f=S(t,15.95,16.6),hole=86;
    for(let i=-9;i<=9;i++){const y=Y+i*38,d=Math.abs(i*38),h=d<hole?Math.sqrt(hole*hole-d*d):0,q=h*(1-f);
      g.beginPath();g.moveTo(520,y);if(h){g.lineTo(DX-q,y);g.moveTo(DX+q,y)}g.lineTo(1080,y);g.stroke()}
    A(1-S(t,16.5,16.75),()=>{g.setLineDash([12,12]);g.strokeStyle=VI;g.lineWidth=6;g.beginPath();g.arc(DX,Y,hole+10,0,7);g.stroke();g.setLineDash([])})})}
function caption(s,a,y=1500,c=ICE,size=78){A(a,()=>txt(s,W/2,y+(1-a)*14,size,{al:'center',c}))}
let eye;
window.draw=t=>{
  g.globalAlpha=1;g.fillStyle=BG;g.fillRect(0,0,W,H);
  const test=t<11.62||t>=15.38;
  // 0-2 s
  if(t<2.05)opening(t,1-S(t,1.88,2.02),'TRY THIS.','Close your left eye',S(t,.03,.4));
  A((1-S(t,1.6,1.85)),()=>txt('This dot can vanish',DX+R+6,820,40,{f:'IN',w:600,al:'right',c:CY}));
  // 2-10 s: all words sit under the cross, because that is where the viewer is looking
  A(io(t,2.0,5.0),()=>{const p=.5+.5*Math.sin((t-2)*7);g.strokeStyle=CY;g.lineWidth=6;A(.45+.5*p,()=>{g.beginPath();g.arc(CX,Y,82,0,7);g.stroke()});
    arrowUp(CX,815,CY);txt('FOCUS HERE',CX-52,950,60,{c:CY});txt('Right eye open. Look only at the cross.',CX-50,1020,38,{f:'IN',w:600})});
  A(io(t,4.95,10.1,.2),()=>{txt('KEEP YOUR EYE',CX-52,900,66);txt('ON THE CROSS',CX-52,975,66);A(S(t,6.2,6.5),()=>txt('Move the phone slowly',CX-50,1050,38,{f:'IN',w:600,c:CY}));distance(t,S(t,5.0,5.4))});
  A(io(t,10.22,11.66,.1),()=>{txt('IT DISAPPEARED?',CX-52,930,84);A(S(t,10.7,10.9),()=>txt('Not yet? Move a little slower.',CX-50,1010,40,{f:'IN',w:600,c:CY}))});
  // 11.6-15.5 s: the eye
  if(t>=11.55&&t<15.55){const a=S(t,11.55,11.85)*(1-S(t,15.36,15.5));const P=eye.draw(t);
    A(a,()=>{g.drawImage(eye.canvas,0,0);
      const lab=(k,s,dx,dy,c,al,on)=>A(on,()=>{const[p,q]=P[k];g.strokeStyle=c;g.lineWidth=4;g.beginPath();g.moveTo(p,q);g.lineTo(p+dx,q+dy);g.stroke();dot(p,q,8,c);txt(s,p+dx+(al=='left'?14:-14),q+dy+12,38,{f:'PM',w:500,al,c})});
      const z=1-S(t,14.2,14.5);
      lab('retina','RETINA',50,90,ICE,'left',S(t,12.1,12.3)*z);lab('nerve','OPTIC NERVE',150,30,ICE,'left',S(t,13.1,13.3)*z);
      lab('disc','BLIND SPOT',-120,30,'#B7A5FF','right',S(t,11.95,12.15)*z);
      txt('Right eye, seen from above. Simplified.',W/2,1610,30,{f:'IN',w:600,al:'center',c:'#93A1B3'});
      caption("That's your blind spot",io(t,11.75,13.0));caption('The nerve leaves here',io(t,13.0,14.38));
      caption('No light sensors here',io(t,14.4,15.42,.1))})}
  // 15.4-17.2 s: filling in
  field(t,S(t,15.42,15.6)*(1-S(t,17.0,17.25)));
  A(io(t,15.45,17.25),()=>{txt('Your brain',CX-52,1150,88);txt('fills the gap',CX-52,1250,88,{c:'#B7A5FF'});txt('Simplified picture',CX-50,1320,32,{f:'IN',w:600,c:'#93A1B3'})});
  // 17.2-20 s: same picture as the opening
  if(t>17.1){opening(t,S(t,17.2,17.45),'TRY IT AGAIN.',t<19.55?'Send this to someone':'Close your left eye',1-S(t,19.6,19.95));
    A(S(t,18.35,18.6)*(1-S(t,19.4,19.6)),()=>txt('Can they make it vanish?',DX+R+6,820,40,{f:'IN',w:600,al:'right',c:CY}));
    A(S(t,19.7,19.95),()=>txt('This dot can vanish',DX+R+6,820,40,{f:'IN',w:600,al:'right',c:CY}))}
  // the test itself
  if(test){A(t<11.7?1-S(t,11.45,11.62):S(t,15.38,15.48),()=>cross(CX,Y));
    A(t<11.7?1-S(t,11.45,11.62):t<17?S(t,15.38,15.48)*(1-S(t,15.8,16.05)):S(t,17.1,17.3),()=>dot(DX,Y))}
};
await Promise.all(['700 60px SG','500 60px SG','600 40px IN','500 40px PM'].map(f=>document.fonts.load(f)));
eye=makeEye(W,H);draw(0);window.ready=true;
if(!navigator.webdriver){const s=performance.now();(function l(){draw((performance.now()-s)/1000%20);requestAnimationFrame(l)})()}
