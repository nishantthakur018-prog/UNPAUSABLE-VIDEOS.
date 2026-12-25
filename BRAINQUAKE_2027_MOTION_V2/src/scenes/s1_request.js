import {camera,S,text,rr,glow,width,fit,shards,caps,mix,cl,P,EASE,spr,mc,rnd,INK,ACC,DK} from '../core.js';
import {A,Q1,K1,SLAM,at} from '../timeline.js';
const FS=46,TX=-394,TY=-60,BY=-90,SX=378,SY=-174;
export const caretX=(s,K,t,z,sp=.12)=>{const n=K.filter(k=>t>=k).length;const w=i=>i?width(s.slice(0,i),z,'b5',-.03)-.03*z+(s[i-1]===' '?0:0):0;return n?mix(w(n-1),w(n),EASE.outX(P(t,K[n-1],sp))):0};
// giant words: four lines that fill a 9:16 frame edge to edge
export const LN=[{s:'GIVE',y:462},{s:'ME',y:20},{s:'2026',y:-330},{s:'BACK.',y:-640}].map(l=>({...l,size:Math.min(fit(l.s,1010),l.s==='ME'?560:999),f:'b8'}));
{let y=0;const G=42,hs=LN.map(l=>l.size*.727),tot=hs.reduce((a,b)=>a+b)+G*3;y=tot/2;LN.forEach((l,i)=>{y-=hs[i];l.y=y;y-=G})}
export function request(t){
 if(t<5.7)chat(t);else cant(t)}
function chat(t){const rev=A('req.reveal',t),push=A('req.push',t),orb=A('req.orbit',t),wh=A('req.whip',t),lv=A('req.leave',t),fl=A('req.fill',t);
 S.bg=['#101013','#0C0C0E','#070708'];S.vig=.5;S.bloom=.5;S.th=.72;
 // camera: macro on the cursor in the dark, out to see where we are, then an orbiting dolly that follows the typing
 let fx=0;for(let i=0;i<8;i++)fx+=Math.max(TX+120,TX+caretX(Q1,K1,t-i*.05,FS)-64);fx/=8;
 const z=mix(mix(mix(5.2,.86,rev),3.05,push),3.7,wh)*mix(1,.62,EASE.io3(P(t,4.2,.5)));
 camera({x:mix(mix(mix(TX,0,rev),fx,push),SX,wh),y:mix(mix(mix(TY+16,70,rev),TY+14,push),SY,wh),z,yaw:mix(mix(mix(0,-.5,rev),.42,push),-.34,orb)*(1-wh),pitch:mix(mix(0,.30,rev),.10,push)*(1-wh),roll:mix(mix(0,-.05,rev),.03,push)*(1-wh)+Math.sin(wh*3.14)*.05});
 S.lens=mix(26,10,push)*(1-wh)*rev;S.bar=.10*push*(1-wh)+fl*.5;S.ca=.25*push+fl*1.5;
 const dk=1-P(t,4.22,.25),ui=P(t,.55,.35)*dk;
 glow('light',mix(-900,900,rev),500,900,'#5a6cff',.16*ui,-300);
 text('clock','23:58',{size:250,tr:-.055,y:330,z:-60,a:ui*(1-P(t,1.3,.4)),f:'b5'},(i)=>({y:(1-EASE.outX(P(t,.58+i*.035,.5)))*-160,rx:(1-EASE.outX(P(t,.58+i*.035,.6)))*1.2,a:P(t,.58+i*.035,.1)}));
 text('date','DEC 31',{f:'m5',size:44,tr:.12,y:238,z:-60,c:'#8B8B90',a:ui*(1-P(t,1.3,.4))});
 // panel builds from the cursor outwards, and floats above its own shadow
 const pw=mix(40,900,EASE.out4(P(t,.55,.6))),ph=mix(60,270,EASE.out4(P(t,.68,.5)));
 rr('sh',{x:0,y:BY-40,z:-90,w:pw,h:ph,r:60,c:'#000000',a:.55*ui,so:60});
 rr('panel',{x:mix(TX+20,0,pw/900),y:BY+(1-ph/270)*30,w:pw,h:ph,r:52,c:'#1D1D20',bc:'#3A3A40',bw:1.6,a:ui});
 text('hint','Ask for anything',{size:FS,al:'l',x:TX,y:TY,c:'#74747a',z:4,a:ui*P(t,.85,.2)*(1-P(t,1.7,.06))});
 rr('p1',{x:-376,y:SY,z:3,w:32,h:4,r:2,c:'#c9c9cd',a:ui});rr('p2',{x:-376,y:SY,z:3,w:4,h:32,r:2,c:'#c9c9cd',a:ui});
 // letters land from in front of the glass, still hot, then cool down
 if(t>1.7)text('typed',Q1,{size:FS,al:'l',x:TX,y:TY,z:5,a:dk},(i)=>{const u=t-K1[i];if(u<0)return{a:0};const k=EASE.outX(cl(u/.26));return{a:cl(u/.03),z:(1-k)*95,rx:(1-k)*-.9,s:1+(1-k)*.35,c:mc(ACC,INK,cl((u-.16)/.6))}});
 const cx=TX+caretX(Q1,K1,t,FS)+7,on=t<.55?(t<.22||t>.38):t<1.75?t%.6<.4:t<3.5||(t-3.5)%.5<.28;
 if(on&&dk>0){rr('caret',{x:cx,y:TY+16,z:7,w:mix(5,3.2,push),h:54,r:2,c:mc('#ffffff',ACC,P(t,.4,.4)*(1-P(t,3.4,.3))),a:dk});glow('cg',cx,TY+16,130,ACC,.30*(1-P(t,1.2,.6)),2)}
 // send button: arms, is pressed, then becomes the whole screen
 const arm=spr(t,3.95,.5,2.6),pr=1-.18*Math.sin(P(t,4.1,.2)*3.14);const R=36*(.82+.18*arm)*pr;
 const g=mix(R*2,3400,fl);rr('btn',{x:SX*(1-fl),y:mix(SY,0,fl),z:6,w:g,h:g,r:g/2*mix(1,.7,fl),c:mc('#3a3a3e',ACC,P(t,3.92,.15)),a:P(t,.8,.2)});
 const rot=mix(1.571,0,arm),q=1-P(t,4.2,.14);[[0,0,4.5,30,0],[-6,9.5,4.5,18,-.785],[6,9.5,4.5,18,.785]].forEach(([x,y,w,h,r],i)=>{const c=Math.cos(-rot),s=Math.sin(-rot);rr('ar'+i,{x:SX+(x*c-y*s)*pr,y:SY+(x*s+y*c)*pr,z:8,w,h,r:2.5,rz:-rot+r,c:'#fff',a:q*P(t,.8,.2)})});
 // the words leave the chat and come at the viewer, one line per sixteenth
 if(t>4.2){const hit=t-4.8;const zc=S.cam.z,cxx=S.cam.x,cyy=S.cam.y;const k=EASE.io3(P(t,4.2,.5));camera({x:mix(cxx,0,k),y:mix(cyy,0,k),z:mix(zc,1,k)});if(t>=4.7)camera({x:0,y:0,z:1});
  SLAM.forEach(([,t0],i)=>{const l=LN[i],u=t-(t0-.3);if(u<=0)return;const fly=EASE.in3(cl(u/.3)),ov=t>t0?Math.exp(-(t-t0)*11)*Math.sin((t-t0)*34)*.055:0;const zz=mix(-9000,0,fly)+ov*900;
   text('sl'+i,l.s,{f:'b8',size:l.size,tr:-.04,y:l.y,z:zz,ry:(1-fly)*(i%2?-1.1:1.1),rx:(1-fly)*-.7,c:i===2?'#ffffff':'#160603',a:cl(u/.05)},(j,n)=>({z:Math.max(0,t-4.95)*(rnd(i*7+j)-.4)*120,s:1}))});
  const im=SLAM.reduce((a,[,x],i)=>a+(t>x?Math.exp(-(t-x)*13)*(i===2?1.5:.7):0),0);S.bar=im*.55;S.ca=.2+im*1.8;S.cam.roll=im*.02*Math.sin(t*61);S.cam.x+=Math.sin(t*83)*im*12;S.cam.y+=Math.cos(t*97)*im*12;S.cam.z=(S.cam.z||1)*(1+Math.max(0,hit)*.035);S.vig=.18;S.bloom=.0;S.lens=0;
  text('meta','SENT 23:58:41',{f:'m5',size:34,tr:.06,al:'l',x:-505,y:LN[0].y+LN[0].size*.727+34,c:'#160603',a:P(t,5.0,.05)});
  if(t>5.5){const g=P(t,5.5,.2);S.glitch=.35+g*.9;S.ca=2+g*3}}
}
function cant(t){const u=t-5.7,k=A('req.shatter',t);S.bg=['#0A0A0C','#08080A','#050506'];S.vig=.35;S.bloom=.6;S.th=.55;
 S.flash=.8*Math.exp(-u*30);S.fc=ACC;camera({z:1+u*.02,yaw:.10*Math.sin(u*.8)});S.ca=2*Math.exp(-u*8);S.lens=14*k;
 const h=LN[0].y+LN[0].size*.8;shards('w1',{w:1080,h:h*2,cells:120,seed:3,lines:LN.map((l,i)=>({s:l.s,size:l.size,y:l.y,c:i===2?'#ffffff':ACC}))},q=>{const r=rnd(q.i),r2=rnd(q.i+99),r3=rnd(q.i+199),d=Math.hypot(q.x,q.y)||1;const out=k*(420+r*1300)+u*30;return{x:q.x/d*out*.75,y:q.y/d*out*.9-u*u*30,z:k*(r2-.62)*2300,rx:k*(r-.5)*6+u*(r2-.5),ry:k*(r2-.5)*6+u*(r-.5),rz:k*(r3-.5)*2,a:.9*(1-P(t,5.95+r*.5,.7)),s:1-.25*k,sh:undefined}});
 // silence. two small words in a large dark room
 const Z=150,L=width('I can’t',Z),x0=-L/2-8,fall=EASE.in3(P(t,6.86,.34));
 text('cant','I can’t',{size:Z,y:-50,a:1},i=>{const t0=i<2?6.0:6.15+(i-2)*.02,v=EASE.outX(P(t,t0,.6));return{a:P(t,t0,.12)*(1-fall),z:(1-v)*260-fall*900,rx:fall*(rnd(i)-.5)*3,ry:fall*(rnd(i+4)-.5)*2,y:-fall*200*rnd(i+8)}});
 // the full stop refuses to stay
 const b=spr(t,6.45,.42,3);if(b>0){const m=A('req.dotUp',t),X=mix(L/2+16,0,m),Y=mix(-36,0,m)+Math.sin(m*3.1416)*330,v=Math.abs(Math.cos(m*3.14))*(m>0&&m<1?1:0),R=mix(14,24,m)*b;glow('dg',X,Y,260,ACC,.5*P(t,6.6,.3));rr('dot',{x:X,y:Y,w:R*2/(1+v*.3),h:R*2*(1+v*.3),r:R*1.4,c:mc(INK,ACC,P(t,6.5,.15))})}
}
