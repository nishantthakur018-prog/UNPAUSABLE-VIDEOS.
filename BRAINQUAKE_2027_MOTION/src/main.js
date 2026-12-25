// NEW YEAR, minimal motion film. One object is passed from scene to scene. Everything is a pure function of time.
import {DUR,rnd,Q1,K1,Q2,K2,SLOT,WORDS,LATER,TAPS} from './cues.js';
const W=1080,H=1920,CX=540,CY=960,INK='#F4F1EC',DK='#121213',ACC='#FF5630',VIO='#7C5CFF',BLU='#2346FF',GR='#8B8B90';
const cv=document.getElementById('film'),out=cv.getContext('2d',{alpha:false});
const QS=+(new URLSearchParams(location.search).get('q')||1);cv.width=Math.round(W*QS);cv.height=Math.round(H*QS);
const off=document.createElement('canvas');off.width=cv.width;off.height=cv.height;const g=off.getContext('2d',{alpha:false});
// ---------- maths
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k,P=(t,a,d)=>cl((t-a)/d);
const outX=x=>x>=1?1:1-Math.pow(2,-10*x),inX=x=>x<=0?0:Math.pow(2,10*(x-1)),out3=x=>1-(1-x)**3,in3=x=>x**3,io=x=>x<.5?8*x**4:1-(-2*x+2)**4/2,ioS=x=>x*x*(3-2*x);
const spr=(t,a,z=.62,f=2.2)=>{const x=t-a;if(x<=0)return 0;const w=6.2832*f,wd=w*Math.sqrt(1-z*z);return 1-Math.exp(-z*w*x)*(Math.cos(wd*x)+z*w/wd*Math.sin(wd*x))};
const hex=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)),mc=(a,b,k)=>{const x=hex(a),y=hex(b);k=cl(k);return'#'+x.map((v,i)=>Math.round(mix(v,y[i],k)).toString(16).padStart(2,'0')).join('')};
const rgba=(c,a)=>{const x=hex(c);return`rgba(${x[0]},${x[1]},${x[2]},${cl(a)})`};
// ---------- drawing
const F=(s,w=500)=>`${w} ${s}px BQ`;const mem={};
const adv=(s,z,w,tr)=>{const k=s+'|'+w;let m=mem[k];if(!m){g.font=F(200,w);m=mem[k]=[...s].map((c,i)=>(g.measureText(s.slice(0,i+1)).width-g.measureText(c).width)/200).concat(g.measureText(s).width/200)}let sp=0;return m.map((v,i)=>{if(i&&s[i-1]===' ')sp+=.045*z;return v*z+i*tr*z+sp})};
const width=(s,z,w=500,tr=-.03)=>{const a=adv(s,z,w,tr);return a[a.length-1]-tr*z};
// text with a function per letter: f(i,n)->{x,y,a,s,r,c}
function T(s,x,y,z,{w=500,c=INK,al='c',tr=-.03,a=1,f=null}={}){if(a<=.003)return;const A=adv(s,z,w,tr),L=A[A.length-1]-tr*z,x0=al==='c'?x-L/2:al==='r'?x-L:x;g.font=F(z,w);g.textAlign='left';g.textBaseline='alphabetic';
 const base=g.globalAlpha;[...s].forEach((ch,i)=>{if(ch===' ')return;const o=f?f(i,s.length):null,al2=a*(o?.a??1);if(al2<=.003)return;g.globalAlpha=base*cl(al2);g.fillStyle=o?.c||c;const px=x0+A[i]+(o?.x||0),py=y+(o?.y||0);
  if(o&&(o.r||(o.s??1)!==1||(o.sy??1)!==1)){const hw=(A[i+1]-A[i])/2;g.save();g.translate(px+hw,py-z*.35);if(o.r)g.rotate(o.r);g.scale(o.s??1,(o.s??1)*(o.sy??1));g.fillText(ch,-hw,z*.35);g.restore()}else g.fillText(ch,px,py)});g.globalAlpha=base;return{x0,L,A}}
const rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,Math.max(0,Math.min(r,w/2,h/2)))};
const box=(cx,cy,w,h,r,c,st,lw=2)=>{rr(cx-w/2,cy-h/2,w,h,r);if(c){g.fillStyle=c;g.fill()}if(st){g.strokeStyle=st;g.lineWidth=lw;g.stroke()}};
const dot=(x,y,r,c)=>{if(r<=0)return;g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,7);g.fill()};
const glow=(x,y,r,c,a)=>{if(a<=.003||r<=1)return;const q=g.createRadialGradient(x,y,0,x,y,r);for(let i=0;i<=8;i++){const u=i/8;q.addColorStop(u,rgba(c,a*(1-u)**2*(1+u*.6)))}g.fillStyle=q;g.fillRect(x-r,y-r,r*2,r*2)};
const ringGlow=(x,y,r,wd,c,a)=>{if(a<=.003)return;const R=r+wd,q=g.createRadialGradient(x,y,Math.max(0,r-wd),x,y,R);q.addColorStop(0,rgba(c,0));q.addColorStop(.35,rgba(c,a*.6));q.addColorStop(.5,rgba(c,a));q.addColorStop(.65,rgba(c,a*.6));q.addColorStop(1,rgba(c,0));g.fillStyle=q;g.fillRect(x-R,y-R,R*2,R*2)};
const fill=c=>{g.fillStyle=c;g.fillRect(-50,-50,W+100,H+100)};
const cam=(x,y,z,fn,r=0)=>{g.save();g.translate(CX,CY);g.rotate(r);g.scale(z,z);g.translate(-x,-y);fn();g.restore()};
const line=(pts,c,w)=>{g.strokeStyle=c;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.beginPath();pts.forEach((p,i)=>i?g.lineTo(...p):g.moveTo(...p));g.stroke()};
const arrowPtr=(x,y,s,r=0,a=1)=>{if(a<=0)return;g.save();g.globalAlpha*=a;g.translate(x,y);g.rotate(r);g.scale(s,s);g.beginPath();[[0,0],[0,46],[11,36],[19,54],[28,50],[20,32],[35,31]].forEach((p,i)=>i?g.lineTo(...p):g.moveTo(...p));g.closePath();g.lineJoin='round';g.fillStyle='#0b0b0c';g.strokeStyle='#fff';g.lineWidth=5;g.stroke();g.fill();g.restore()};
const sendIcon=(x,y,z,r,c='#fff')=>{g.save();g.translate(x,y);g.rotate(r);g.scale(z,z);line([[0,15],[0,-15]],c,5);line([[-12,-3],[0,-15],[12,-3]],c,5);g.restore()};
const light=t=>{const q=g.createLinearGradient(0,0,0,H);q.addColorStop(0,'#E9EDFF');q.addColorStop(1,'#D3DBFF');g.fillStyle=q;g.fillRect(-50,-50,W+100,H+100);for(let i=0;i<9;i++)glow(CX+Math.sin(t*.55+i*2.1)*620,CY+Math.cos(t*.42+i*1.7)*950,430+rnd(i)*260,i%3?'#FFFFFF':'#A9B8FF',i%3?.85:.5)};
// ---------- icons (own drawings, 100-unit box)
const ICON=[
 {n:'Gym',c:['#FF7A45','#F0391B'],d(){line([[-28,0],[28,0]],'#fff',9);for(const s of[-1,1]){line([[s*20,-22],[s*20,22]],'#fff',11);line([[s*33,-13],[s*33,13]],'#fff',10)}}},
 {n:'Guitar',c:['#A98BFF','#6A3DF5'],d(){dot(-13,20,13,'#fff');dot(21,12,13,'#fff');line([[-4,20],[-4,-26],[30,-33],[30,12]],'#fff',8)}},
 {n:'Read',c:['#3FC6FF','#1277F0'],d(){for(const s of[-1,1]){g.beginPath();g.moveTo(0,-18);g.quadraticCurveTo(s*18,-32,s*34,-24);g.lineTo(s*34,20);g.quadraticCurveTo(s*18,13,0,26);g.closePath();g.fillStyle=s<0?'#fff':'rgba(255,255,255,.82)';g.fill()}}},
 {n:'Call Dad',c:['#5BE584','#17A84B'],d(){g.save();g.rotate(-.75);g.beginPath();g.roundRect(-34,-15,22,30,8);g.roundRect(12,-15,22,30,8);g.fillStyle='#fff';g.fill();line([[-26,-14],[-12,-25],[12,-25],[26,-14]],'#fff',13);g.restore()}},
 {n:'Travel',c:['#FFD15C','#FF9F1A'],d(){g.save();g.rotate(.78);g.fillStyle='#fff';g.beginPath();g.moveTo(0,-36);g.quadraticCurveTo(7,-26,7,-10);g.lineTo(36,12);g.lineTo(36,20);g.lineTo(7,11);g.lineTo(5,26);g.lineTo(14,34);g.lineTo(-14,34);g.lineTo(-5,26);g.lineTo(-7,11);g.lineTo(-36,20);g.lineTo(-36,12);g.lineTo(-7,-10);g.quadraticCurveTo(-7,-26,0,-36);g.fill();g.restore()}}];
const appIcon=(i,x,y,z,a=1,cr=.24)=>{const I=ICON[i];g.save();g.translate(x,y);const q=g.createLinearGradient(0,-z/2,0,z/2);q.addColorStop(0,I.c[0]);q.addColorStop(1,I.c[1]);rr(-z/2,-z/2,z,z,z*cr);g.fillStyle=q;g.fill();g.globalAlpha*=a;g.scale(z/105,z/105);I.d();g.restore()};
// ================= 1  the question (0 - 6.0)
const BX=90,BY=880,BW=900,BH=270,FS=46,TX=146,TY=972,SX=918,SY=1084;
const typed=(K,t)=>K.filter(k=>t>=k).length;
function caretX(s,K,t,z,w,tr){const n=typed(K,t);const A=adv(s,z,w,tr);let x=A[n];if(n>0&&n<=s.length){const k=outX(P(t,K[n-1],.12));x=mix(A[n-1],A[n],k)}return x}
function S1(t){fill(DK);
 const z1=io(P(t,.42,.62)),cx=caretX(Q1,K1,t,FS,500,-.03);const wh=io(P(t,4.55,.62));
 const Z=mix(mix(1,2.95,z1),3.5,wh),wantX=Math.max(TX+130,TX+cx-70);let fx=0;for(let i=0;i<8;i++){const u=t-i*.05;fx+=Math.max(TX+130,TX+caretX(Q1,K1,u,FS,500,-.03)-70)}fx/=8;
 const X=mix(mix(CX,fx,z1),SX-52,wh),Y=mix(mix(870,TY+34,z1),SY-22,wh);
 const wob=spr(t,1.2,.25,2.6),wo=(t>1.2?1-wob:0);
 cam(X,Y,Z,()=>{const a=1-P(t,.45,.3);
  T('23:58',CX,650,250,{w:500,tr:-.05,a});T('December 31',CX,752,54,{w:400,c:GR,tr:-.02,a});
  box(CX,BY+BH/2+wo*7,BW*(1+wo*.012),BH*(1-wo*.05),52,'#1E1E20','#2E2E31',2);
  T('Ask for anything',TX,TY,FS,{w:400,c:'#77777d',al:'l',a:1-P(t,1.2,.1)});
  line([[156,1068],[156,1100]],'#c9c9cd',4);line([[140,1084],[172,1084]],'#c9c9cd',4);
  // glow of the click
  ringGlow(TX,TY-16,30+outX(P(t,1.2,1.3))*120,60,ACC,.75*(1-P(t,1.3,1.1))*P(t,1.2,.06));
  T(Q1,TX,TY,FS,{al:'l',f:i=>t<K1[i]?{a:0}:{c:mc(ACC,INK,P(t,K1[i]+.16,.55)),a:P(t,K1[i]-.001,.06),y:(1-outX(P(t,K1[i],.18)))*9}});
  const on=t<1.2?0:typed(K1,t)<Q1.length||Math.floor((t-4.05)*2.6)%2===0;if(on)box(TX+cx+4,TY-16,3.2,54,2,mc(ACC,INK,P(t,1.2,.5)));
  // send button
  const pr=t>5.9?1-.16*(1-spr(t,5.9,.5,4))*1:1,ho=spr(t,5.0,.55,2.4);dot(SX,SY,36*(.8+.2*ho)*(t>=5.86?mix(1,.84,Math.sin(P(t,5.86,.16)*3.14)):1),mc('#3a3a3e',ACC,P(t,4.95,.18)));sendIcon(SX,SY,1.0,mix(1.571,0,spr(t,5.3,.5,2.4)));
  // pointer, then text beam
  const mv=out3(P(t,.15,.6)),px=mix(330,TX+2,mv),py=mix(1130,TY-14,mv),be=P(t,.92,.1);if(t<1.25){if(be<1)arrowPtr(px,py,mix(1,.42,z1),0,1-be);if(be>0){g.globalAlpha=be*(1-P(t,1.18,.06));for(const [c,w] of[['#0b0b0c',6],['#fff',3]]){line([[px,py-22],[px,py+22]],c,w);line([[px-8,py-25],[px,py-22],[px+8,py-25]],c,w);line([[px-8,py+25],[px,py+22],[px+8,py+25]],c,w)}g.globalAlpha=1}}
 })}
// ================= 2  the answer (6.0 - 9.6)
function S2(t){fill(DK);const m=outX(P(t,6,.62)),k=P(t,6.05,.45);
 const ex=in3(P(t,7.7,.3)); // bubble leaves
 const bx=CX+(SX-(SX-52))*3.5,by=CY+22*3.5;const w=mix(252,800,m),h=mix(252,190,m),x=mix(bx,600,m),y=mix(by,690,m)-ex*520;
 g.save();g.globalAlpha=1-ex;box(x,y,w,h,mix(126,60,m),mc(ACC,'#262628',ioS(k)));if(t<6.12)sendIcon(x,y,3.5*(1-P(t,6,.12)),0);T(Q1,x,y+27,78,{f:i=>({a:outX(P(t,6.18+i*.012,.25)),c:mc(ACC,INK,P(t,6.3+i*.012,.4))})});g.restore();
 // thinking
 const a=outX(P(t,6.6,.3))*(1-P(t,7.85,.18)),s='Rewinding 2026';if(a>0){const y2=mix(930,900,ex);g.globalAlpha=a;const r=-t*7;g.save();g.translate(116,y2-24);g.scale(1.35,1.35);g.rotate(r);g.strokeStyle='#9a9aa0';g.lineWidth=6;g.lineCap='round';g.beginPath();g.arc(0,0,19,.2,5.2);g.stroke();g.beginPath();g.moveTo(19*Math.cos(.2)-10,19*Math.sin(.2)-2);g.lineTo(19*Math.cos(.2),19*Math.sin(.2)-1);g.lineTo(19*Math.cos(.2)+3,19*Math.sin(.2)+10);g.stroke();g.restore();const sh=((t-6.6)*1.25%1.3)*s.length*1.3-2;T(s,172,y2,72,{w:400,al:'l',tr:-.02,f:i=>({a:outX(P(t,6.65+i*.016,.2)),c:mc('#6c6c72','#ffffff',Math.exp(-((i-sh)**2)/5))})});g.globalAlpha=1}
 // "I can't."
 const fall=in3(P(t,9.3,.3));const b=(s,x,t0,extra=0)=>T(s,x,1020+fall*900,210,{w:500,tr:-.045,al:'l',a:P(t,t0,.09)*(1-fall),f:i=>({y:(1-outX(P(t,t0+i*.012,.42)))*70,r:fall*(rnd(i+x)-.5)*1.6})});
 const L=width('I can’t',210,500,-.045),x0=CX-(L+34)/2;b('I',x0,8.1);b('can’t',x0+width('I ',210,500,-.045)-9,8.4);
 const dx=x0+L+26,s9=spr(t,9,.45,3);let X=dx,Y=1001,R=19*s9,sx=1,sy=1;if(t>9.24){const u=P(t,9.24,.36);X=mix(dx,CX,ioS(u));Y=1001-Math.sin(u*3.1416)*430-41*u;R=mix(19,30,u);const v=Math.abs(Math.cos(u*3.14));sy=1+v*.35;sx=1/sy}
 if(t>=9){glow(X,Y,R*7,ACC,.35*P(t,9.2,.2));g.save();g.translate(X,Y);g.scale(sx,sy);dot(0,0,R,mc(INK,ACC,P(t,9.05,.2)));g.restore()}}
// ================= 3  365 chances (9.6 - 15.0)
const N=365,COL=15,GAP=60;const order=[...Array(N).keys()].sort((a,b)=>rnd(a+5)-rnd(b+5)),rank=[];order.forEach((v,i)=>rank[v]=i);
function S3(t){fill('#09090C');const open=outX(P(t,10.45,.7))*(1-io(P(t,13.3,.4))),col=io(P(t,13.35,.45));
 glow(CX,CY,900,VIO,.20*P(t,9.6,.1)*(1-P(t,12.1,.9)));ringGlow(CX,CY,outX(P(t,9.6,1.1))*1200,170,VIO,.55*(1-P(t,9.65,.8)));
 const cnt=Math.round(365*io(P(t,10.6,1.1)));
 for(let i=0;i<N;i++){const r=Math.floor(i/COL),c=i%COL,rows=25,hx=CX+(c-7)*GAP,hy0=CY+(r-12)*GAP;const d=Math.hypot(hx-CX,hy0-CY),st=9.6+d/3600,q=spr(t,st,.6,1.7);const hy=hy0+(r<12?-1:r>12?1:(c<7?-1:1))*open*(r===12?150:150);
  if(t<st)continue;const mid=Math.abs(r-12)<1?1-open:1;let on=i<cnt?1:0,ig=Math.exp(-Math.max(0,cnt-i)/14)*(cnt<365?1:0);const left=rank[i]<11,offT=12.35+rank[i]/N*.75,die=left?0:P(t,offT,.14);
  let x=mix(CX,hx,q),y=mix(CY,hy,q);const k=on*(1-die);let R=mix(9,15,on)*(1-die*.45)*mix(.4,1,q),C=on?mc(mc('#8e74ff','#ffffff',ig),'#2a2a31',die):'#34343d';if(left&&t>12.7)C=mc(C,ACC,P(t,12.8,.3));
  if(col>0){const bx=CX-400+(i+.5)/N*800;x=mix(x,bx,col);y=mix(y,CY,col);R=mix(R,13,col);C=mc(C,INK,col)}
  if(P(t,13.8,.02)>0)continue;g.globalAlpha=mid*(r===12?(1-open*1)+0*c:1);dot(x,y,R*(1+ig*.7),C);g.globalAlpha=1}
 // words in the opening
 if(t>10.4&&t<12.15){const o=in3(P(t,12.0,.14));const z=230;g.globalAlpha=1-o;T(String(cnt),CX,CY+40-o*60,z,{w:600,tr:-.055,a:P(t,10.55,.15)});T('chances',CX,CY+130+o*40,76,{w:400,c:'#B9ACFF',a:P(t,11.0,.2),f:i=>({y:(1-outX(P(t,11+i*.02,.4)))*36,a:P(t,11+i*.02,.12)})});g.globalAlpha=1}
 if(t>12.1&&t<13.6){const o=P(t,13.3,.16);['How many','did you use?'].forEach((s,l)=>T(s,CX,CY-18+l*124,118,{w:500,a:1-o,f:i=>{const u=t-(12.12+l*.14+i*.017);return{a:cl(u/.12),y:(1-outX(cl(u/.45)))*46,c:mc(VIO,INK,cl(u/.5))}}}))}
 // progress bar, stuck at 99
 if(t>13.8){const full=t>=14.4,pct=full?100:99,sh=full?0:Math.sin(t*90)*2.2*P(t,13.95,.3);const ex=io(P(t,14.62,.38)),bh=mix(26+ (full?22*(1-spr(t,14.4,.4,3)):0),H*1.3,ex),bw=mix(800,W*1.5,ex),a=1-P(t,14.58,.12);
  rr(CX-400,CY-13,800,26,13);g.fillStyle='#24242b';g.fill();const fw=full?800:mix(800,792,outX(P(t,13.8,.15)));if(ex>0)box(CX,CY,bw,bh,mix(13,120,ex),mc('#F4F1EC','#E2E7FF',ex));else{rr(CX-400+sh,CY-bh/2,fw,bh,bh/2);g.fillStyle=full?'#fff':INK;g.fill()}
  T('2026',CX-400+sh,CY-52,84,{al:'l',w:500,a:a*P(t,13.82,.12)});T(pct+'%',CX+400+sh,CY-52,84,{al:'r',w:500,c:full?ACC:INK,a:a*P(t,13.88,.12),f:i=>({s:full?1+.35*Math.exp(-(t-14.4)*14):1})})}
}
// ================= 4  what did you put off (15.0 - 19.8)
const IZ=158,IG=196,ix=i=>CX+(i-2)*IG,Z4=92;
function S4(t){const night=io(P(t,17.55,.5));light(t);if(night>0){g.globalAlpha=night;const q=g.createLinearGradient(0,0,0,H);q.addColorStop(0,'#0A1040');q.addColorStop(.55,'#2B3FBF');q.addColorStop(1,'#F08A6A');g.fillStyle=q;g.fillRect(0,0,W,H);for(let i=0;i<3;i++){g.fillStyle=['#2a2f86','#191d5c','#0c0f36'][i];g.beginPath();g.moveTo(-60,H+10);for(let x=-60;x<=W+60;x+=30)g.lineTo(x,1330+i*170+Math.sin(x*.006+i*2.3+t*.05)*70+Math.sin(x*.017+i)*22);g.lineTo(W+60,H+10);g.fill()}g.globalAlpha=1}
 const gapW=width(' ',Z4,500,-.03)+4,Ws=WORDS.map(([s])=>width(s,Z4,500,-.03));
 // the line re-centres every time a word lands
 let shown=0,tot=0,xs=[];const pos=WORDS.map(()=>0);let c=0;const totAt=j=>Ws.slice(0,j).reduce((a,b)=>a+b,0)+gapW*Math.max(0,j-1);let off0=0;WORDS.forEach(([,t0],j)=>{const k=outX(P(t,t0,.42));off0=mix(off0,-totAt(j+1)/2,j?k:1)});let run=0;WORDS.forEach((_,j)=>{pos[j]=CX+off0+run+Ws[j]/2;run+=Ws[j]+gapW});
 const sp=io(P(t,17.0,.45));
 let fx=0;{let v=0;for(let q=0;q<4;q++)v+=outX(P(t,LATER[q+1]-.16,.34));fx=ix(0)+v*IG}const zi=io(P(t,17.62,.5)),zo=io(P(t,19.3,.36)),ZZ=mix(mix(1,2.75,zi),1,zo);
 cam(mix(mix(CX,fx,zi),CX,zo),CY,ZZ,()=>{WORDS.forEach(([s,t0],j)=>{if(t<t0-.02)return;const x=mix(pos[j],ix(j),sp),sq=io(P(t,17.3+j*.05,.24));
  if(sq<1){g.save();g.translate(x,CY);g.scale(1-sq*.9,1-sq*.6);g.globalAlpha=1-in3(sq);T(s,0,30,Z4,{a:P(t,t0,.1),f:i=>({x:(1-outX(P(t,t0,.4)))*46,c:mc(BLU,'#0C0D14',P(t,t0+.28,.4))})});g.restore();g.globalAlpha=1}
  const dq=spr(t,17.42+j*.05,.5,2.6);if(dq>0){const ic=spr(t,17.88+j*.045,.62,2.2),out=io(P(t,19.42+j*.02,.34)),y=CY;const X=mix(x,CX,out);
   if(ic<=0)dot(X,y,26*dq,'#0C0D14');else{const z=mix(52,IZ,ic)*mix(1,.5,out);appIcon(j,X,y,z,P(t,17.95+j*.045,.15),mix(.5,.24,cl(ic)));T(ICON[j].n,X,y+128,34,{w:500,tr:-.01,a:P(t,18+j*.05,.2)*(1-P(t,19.35,.12))})}
   const b0=LATER[j],b=spr(t,b0,.5,2.8);if(b>0){const nud=Math.sin((t-b0)*30)*Math.exp(-(t-b0)*7)*9;box(X+nud,y-138,176*b*mix(1,.3,out),56*b,28,'#fff');T('Tomorrow',X+nud,y-138+11,31*Math.max(.01,b),{w:600,tr:-.02,c:'#E0391B',a:(1-P(t,19.4,.12))})}}})});
}
// ================= 5  Tomorrow becomes Today (19.8 - 24.0)
const Z5=150;
function S5(t){fill('#141415');const inn=spr(t,19.76,.6,2),turn=P(t,22.8,.6),W1=width('Tomorrow',Z5,500,-.035)+170,W2=width('Today',Z5,500,-.035)+190;const tw=spr(t,23.02,.6,2.2),hot=ioS(P(t,23.0,.25));
 let pr=1;for(const p of[...TAPS,23.55])if(t>=p-.05)pr=Math.min(pr,1-.075*Math.sin(P(t,p-.05,.24)*3.14));
 glow(CX,CY,760,ACC,.34*hot);
 // every tap sends one more "Tomorrow" away
 TAPS.forEach((p,j)=>{const u=t-p;if(u<0)return;const k=outX(cl(u/.9)),nx=TAPS.filter(q=>t>=q&&q>p).reduce((a,q)=>a+outX(P(t,q,.6)),0);const y=CY-215*k-nx*165,a=.62*k*Math.pow(.55,nx)*(1-P(t,22.8,.35));T('Tomorrow',CX,y+45,Z5*mix(1,.74,k)*Math.pow(.86,nx),{w:500,tr:-.035,c:'#8d8d93',a,f:i=>({x:0})})});
 const w=mix(60,mix(W1,W2,tw),inn)*pr,h=mix(60,250,inn)*pr;box(CX,CY,w,h,130,mc('#232326',ACC,hot),mc('#3b3b40',ACC,hot),3);
 // letters: "To" stays, "morrow" falls, "day" arrives
 const a5=P(t,19.95,.2);if(a5>0){const s1=adv('Tomorrow',Z5,500,-.035),s2=adv('Today',Z5,500,-.035),l1=s1[8]+.035*Z5,l2=s2[5]+.035*Z5,x0=mix(CX-l1/2,CX-l2/2,tw);g.save();g.translate(CX,CY);g.scale(pr,pr);g.translate(-CX,-CY);
  T('To',x0,CY+54,Z5,{al:'l',tr:-.035,a:a5});[...'morrow'].forEach((ch,i)=>{const u=cl((t-(22.8+(5-i)*.045))/.55),k=u*u;if(u>=1)return;T(ch,CX-l1/2+s1[i+2]+k*(rnd(i+3)-.35)*260,CY+54-Math.sin(u*3.14)*60+k*1150,Z5,{al:'l',tr:-.035,a:a5*(1-u**4),f:()=>({r:k*(rnd(i+9)-.5)*5})})});
  [...'day'].forEach((ch,i)=>{const k=spr(t,23.12+i*.06,.5,2.4);if(t<23.12+i*.06)return;T(ch,x0+s2[i+2],CY+54-(1-k)*230,Z5,{al:'l',tr:-.035,c:'#fff',a:P(t,23.12+i*.06,.08)})});g.restore()}
 // pointer
 const m=out3(P(t,20.2,.62)),lv=in3(P(t,23.68,.25));let px=mix(1010,CX+190,m)+lv*300,py=mix(1700,CY+62,m)+lv*600;const tp=[...TAPS,23.55].reduce((a,p)=>Math.max(a,Math.sin(P(t,p-.06,.2)*3.14)),0);arrowPtr(px,py,2.1*(1-tp*.14),mix(.5,0,m),P(t,20.15,.1));
 TAPS.forEach(p=>ringGlow(px,py,outX(P(t,p,.5))*130,40,'#ffffff',.22*(1-P(t,p,.45))*(t>=p?1:0)));
 const fl=io(P(t,23.6,.42));if(fl>0){box(CX,CY,mix(W2,W*1.4,fl),mix(250,H*1.25,fl),mix(130,60,fl),ACC);T('Today',CX,CY+54,Z5*mix(1,1.5,fl),{tr:-.035,c:'#fff',a:1-P(t,23.66,.2)})}
}
// ================= 6  3 2 1 2027 (24.0 - 30.0)
const NB=[ACC,VIO,BLU];
const parts=(t,t0,x,y,n,sd,R,cs,gr=420)=>{const u=t-t0;if(u<0||u>2.6)return;for(let i=0;i<n;i++){const a=rnd(i+sd)*6.283,v=R*(.35+.65*Math.sqrt(rnd(i*2+sd+7))),k=1-Math.exp(-u*2.6),life=1.0+rnd(i+sd+31)*1.4,al=1-P(u,life*.55,life*.45);if(al<=0)continue;const f=q=>{const kk=1-Math.exp(-q*2.6);return[x+Math.cos(a)*v*kk,y+Math.sin(a)*v*kk+gr*q*q*.5]};const p=f(u),b=f(Math.max(0,u-.07));g.globalAlpha=al*(u>.7?.55+.45*Math.sin(t*38+i*9):1);line([b,p],cs[i%cs.length],3+rnd(i+3)*5)}g.globalAlpha=1};
function S6(t){
 if(t<25.8){const i=Math.floor((t-24)/.6+1e-6),u=t-24-i*.6;fill(NB[i]);
  // next colour arrives as a rising sheet at the end of each beat
  const roll=k=>k*1500;const cur=outX(cl(u/.34)),z=1180;const wob=(1-cur);
  T(String(3-i),CX,CY+z*.355-(-1)*roll(wob)*(i?1:.0),z,{w:600,tr:-.05,c:'#fff',f:()=>({s:i?1:mix(.6,1,cur),sy:1+wob*.25})});
  if(i&&cur<.98)T(String(4-i),CX,CY+z*.355-roll(cur),z,{w:600,tr:-.05,c:'#fff'});
  T('23:59:5'+(7+i),CX,300,72,{w:500,tr:.0,c:'#fff',a:.9});
  const ex=io(P(t,25.55,.25));if(ex>0){fillIris(1-ex)}
 }else{const bg=t>=26.4;fill('#08080B');const lp=P(t,25.8,.6);
  if(!bg){const y=mix(1980,CY,out3(lp)),y2=mix(1980,CY,out3(cl(lp-.14)));glow(CX,y,190,ACC,.7);const q=g.createLinearGradient(0,y,0,y2+60);q.addColorStop(0,rgba(ACC,.95));q.addColorStop(1,rgba(ACC,0));g.fillStyle=q;const wd=mix(15,7,lp);g.fillRect(CX-wd,y,wd*2,y2-y+60);dot(CX,y,mix(20,12,lp),'#fff')}
  else{const fl=1-P(t,26.4,.5),ex=io(P(t,29.55,.42));glow(CX,CY,1150,ACC,.55*fl+.10);glow(CX,CY,1150,VIO,.35*(1-P(t,27,.7))*(t>=27?1:0));
   parts(t,26.4,CX,CY,230,1,900,[ACC,'#FFB547','#fff']);parts(t,27,CX,CY,190,400,980,[VIO,'#3FC6FF','#fff']);parts(t,27.6,270,520,90,900,420,['#FFB547','#fff'],260);parts(t,28.2,830,430,90,1300,440,[ACC,'#FF9ACB','#fff'],260);parts(t,28.8,480,1500,80,1700,400,[VIO,'#fff'],260);
   const s=mix(1.7,1,spr(t,26.4,.55,2)),z=400*s,A=adv('2026',400,600,-.055),L=A[4]+22,sh=t>=27?Math.exp(-(t-27)*9):0;g.save();g.translate(CX+Math.sin(t*95)*14*sh,CY+Math.cos(t*83)*12*sh);
   // everything squeezes into a text caret
   g.scale(s*(1+.07*sh)*mix(1,.012,ex),s*(1+.07*sh)*mix(1,.62,ex));T('202',-L/2,140,400,{al:'l',w:600,tr:-.055,c:mc('#ffffff',ACC,ex)});
   const ro=t<26.72?0:cl(out3(P(t,26.72,.28))+Math.sin(P(t,27,.35)*3.14)*.05*(t>=27?1:0),0,1.06);g.save();g.beginPath();g.rect(-L/2+A[3]-20,-170,320,330);g.clip();T('6',-L/2+A[3],140-ro*330,400,{al:'l',w:600,tr:-.055,c:'#fff'});T('7',-L/2+A[3],140+(1-ro)*330,400,{al:'l',w:600,tr:-.055,c:mc(ACC,ACC,1)});g.restore();g.restore();
   const o=P(t,29.45,.15);['Happy','New','Year'].forEach((s2,j)=>{const ws=['Happy','New','Year'].map(q=>width(q,96)),gp=28,tot=ws.reduce((a,b)=>a+b)+gp*2;let x=CX-tot/2;for(let q=0;q<j;q++)x+=ws[q]+gp;const u=t-(27.6+j*.2);T(s2,x,CY+300,96,{al:'l',w:500,a:cl(u/.12)*(1-o),f:i=>({y:(1-outX(cl((u-i*.015)/.45)))*56,c:mc('#FFB547',INK,cl(u/.6))})})});
  }}
}
const fillIris=k=>{const R=k*1250;g.fillStyle='#08080B';g.beginPath();g.rect(-50,-50,W+100,H+100);g.moveTo(CX+Math.max(.1,R),CY);g.arc(CX,CY,Math.max(.1,R),0,Math.PI*2,true);g.fill()};
// ================= 7  your turn (30.0 - 37.2)
const Z7=58,PX=80,PW=920,PY=CY,T7=PX+54;
function S7(t){const wipe=outX(P(t,29.93,.5));fill(ACC);const LG='#F1F0EE';if(wipe>0){box(CX,CY,mix(20,W*1.3,wipe),mix(260,H*1.2,wipe),mix(8,40,wipe),LG)}
 const n=typed(K2,t),A=adv(Q2,Z7,500,-.03),zo=io(P(t,34.65,.6));
 // slot words
 let si=-1;SLOT.forEach(([,q],i)=>{if(t>=q)si=i});const clear=out3(P(t,34.72,.2));
 const slotW=i=>i<0?0:width(SLOT[i][0],Z7);let sw=0;if(si>=0)sw=mix(slotW(si-1),slotW(si),outX(P(t,SLOT[si][1],.3)));sw*=1-clear;
 const base=caretX(Q2,K2,t,Z7,500,-.03);let fx=0;for(let i=0;i<8;i++)fx+=Math.max(T7+130,T7+caretX(Q2,K2,t-i*.05,Z7,500,-.03)-60);fx/=8;fx+=mix(0,75,io(P(t,32.2,.4)));
 const zin=mix(3.4,2.9,outX(P(t,29.93,.8)));const Zm=mix(zin,1,zo),X=mix(fx,CX,zo),Y=mix(PY,CY,zo);
 const pb=io(P(t,36.55,.55));
 cam(X,Y,Zm,()=>{const k=spr(t,30.0,.7,1.8);g.save();g.globalAlpha=cl(k*3);g.shadowColor='rgba(20,20,40,.13)';g.shadowBlur=50*Zm*QS;g.shadowOffsetY=16*Zm*QS;box(PX+PW/2,PY,PW,mix(90,170,k),85,'#fff');g.restore();
  T(Q2,T7,PY+21,Z7,{al:'l',c:'#111',f:i=>t<K2[i]?{a:0}:{c:mc(ACC,'#111113',P(t,K2[i]+.15,.5)),a:P(t,K2[i]-.001,.05),y:(1-outX(P(t,K2[i],.16)))*8}});
  if(si>=0&&clear<1){g.save();g.beginPath();g.rect(T7+A[Q2.length]-6,PY-44,420,88);g.clip();const r=outX(P(t,SLOT[si][1],.3));const xx=T7+A[Q2.length];if(si>0&&r<1)T(SLOT[si-1][0],xx,PY+21-r*96,Z7,{al:'l',c:ACC});T(SLOT[si][0],xx,PY+21+(1-r)*96-clear*96,Z7,{al:'l',c:ACC});g.restore()}
  // blank for the viewer
  const bl=io(P(t,34.95,.45)),bx=T7+A[Q2.length];if(bl>0){g.fillStyle='#d6d4d0';rr(bx,PY+34,236*bl,5,2);g.fill()}
  const blink=(t<30.45||(t>32.1&&t<32.4)||t>34.9)?Math.floor((t-30)*2.4)%2===0:true;if(blink&&t<36.6)box(T7+base+sw+5,PY,3.4,mix(80,64,P(t,30,.3)),2,ACC);
  // post button
  const pr=1-.1*Math.sin(P(t,36.4,.2)*3.14),bk=spr(t,34.95,.6,2.2);if(bk>0){const x=PX+PW-104;box(x,PY,164*bk*pr,118*bk*pr,59,mc('#111113',ACC,P(t,36.45,.08)));T('Post',x,PY+15,44*Math.max(.01,bk)*pr,{w:600,c:'#fff'})}
 });
 ['Your','turn'].forEach((s,j)=>{const ws=[width('Your',150),width('turn',150)],tot=ws[0]+ws[1]+40,x=CX-tot/2+(j?ws[0]+40:0),u=t-(35.4+j*.25);T(s,x,CY-230,150,{al:'l',w:500,c:'#111113',a:cl(u/.12)*(1-P(t,36.5,.12)),f:i=>({y:(1-outX(cl((u-i*.02)/.5)))*80})})});
 T('Write it in the comments',CX,CY+190,50,{w:400,tr:-.02,c:'#111113',a:1-P(t,36.5,.12),f:i=>{const u=t-(35.75+i*.012);return{a:cl(u/.18),c:mc(ACC,'#77757a',cl(u/.5))}}});
 const m=out3(P(t,35.6,.72));if(t>35.6)arrowPtr(mix(1120,PX+PW-96,m),mix(1650,PY+22,m),1.7*(1-.14*Math.sin(P(t,36.38,.2)*3.14)),mix(.5,0,m),1-P(t,36.6,.1));
 if(pb>0){const x=mix(PX+PW-104,CX,pb);box(x,CY,mix(164,W*1.6,pb),mix(118,H*1.3,pb),mix(59,300,pb),mc(ACC,'#000000',P(t,36.75,.3)))}
}
// ================= 8  BRAINQUAKE (37.2 - 42)
const lg=document.getElementById('logo'),wm=document.getElementById('wordmark');
function S8(t){fill('#000000');const hb=t<37.8;if(hb){const k=spr(t,37.12,.5,2.4),p=1+.35*Math.sin(P(t,37.5,.28)*3.14)-inX(P(t,37.68,.12))*.7;const j=P(t,37.45,.35)*7;glow(CX,820,260*k,ACC,.5);dot(CX+Math.sin(t*120)*j,820+Math.cos(t*101)*j,26*k*p,ACC);return}
 const u=t-37.8,q=Math.exp(-u*5.5),sx=Math.sin(t*88)*30*q,sy=Math.cos(t*71)*26*q,k=mix(1.5,1,outX(cl(u/.8)));ringGlow(CX,820,outX(cl(u/1.1))*1300,200,ACC,.75*(1-cl(u/.8)));glow(CX,820,800,ACC,.18+.5*Math.exp(-u*5));
 g.save();g.translate(CX+sx,820+sy);g.globalCompositeOperation='lighter';const z=760*k*(1+u*.006);g.drawImage(lg,-z/2,-z/2,z,z);g.restore();
 const a=outX(P(t,38.1,.45));if(a>0){g.save();g.globalCompositeOperation='lighter';g.globalAlpha=a;const ww=720*mix(1.12,1,a),hh=ww*wm.naturalHeight/wm.naturalWidth;g.drawImage(wm,CX-ww/2+sx*.6,1262-hh/2,ww,hh);g.restore()}
 'Question what you|think you know'.split('|').forEach((s,l)=>T(s,CX,1410+l*66,52,{w:400,c:'#B9B6B2',tr:-.02,f:i=>{const v=t-(38.55+l*.25+i*.014);return{a:cl(v/.2),c:mc(ACC,'#C9C6C2',cl(v/.6))}}}));
}
const scene=t=>t<6?S1(t):t<9.6?S2(t):t<15?S3(t):t<19.8?S4(t):t<24?S5(t):t<29.95?S6(t):t<37.2?S7(t):S8(t);
// ---------- motion blur: real sub-frames where things move fast, shutter 200 degrees
const FASTW=[[.1,1.05],[4.5,5.7],[5.98,6.7],[8.05,8.9],[9.2,10.4],[10.45,11.2],[11.95,12.5],[13.3,13.85],[14.35,15.7],[15.8,16.5],[16.95,18.5],[18.12,19.5],[19.28,20.9],[20.95,21.4],[21.55,21.9],[22.15,22.5],[22.75,24.4],[24.55,24.95],[25.15,25.5],[25.55,29.4],[29.5,30.5],[32.38,32.72],[32.98,33.3],[33.58,33.9],[34.18,34.5],[34.65,35.3],[35.4,36.4],[36.5,37.3],[37.6,38.7]];
const grain=document.createElement('canvas');grain.width=grain.height=512;{const q=grain.getContext('2d'),d=q.createImageData(512,512);let s=77;for(let i=0;i<d.data.length;i+=4){s=(s*1103515245+12345)&0x7fffffff;const v=(s>>16)&255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=9}q.putImageData(d,0,0)}
function draw(t){t=cl(t,0,DUR-.001);const n=FASTW.some(([a,b])=>t>=a&&t<b)?(QS<.6?6:12):1,SH=.0100;
 for(let k=0;k<n;k++){let u=t+(n>1?(k/n)*SH:0);g.setTransform(QS,0,0,QS,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';scene(Math.min(u,DUR-.001));out.globalAlpha=1/(k+1);out.drawImage(off,0,0)}
 out.globalAlpha=1;const f=Math.round(t*30),ox=-Math.floor(rnd(f)*512),oy=-Math.floor(rnd(f+.5)*512);out.save();out.scale(QS,QS);out.globalCompositeOperation='overlay';for(let x=ox;x<W;x+=512)for(let y=oy;y<H;y+=512)out.drawImage(grain,x,y);out.restore()}
let cur=0;const ready=(async()=>{await Promise.all([400,500,600].map(w=>document.fonts.load(F(40,w))));await Promise.all([lg.decode(),wm.decode()]);draw(cur)})();
window.addEventListener('hf-seek',e=>{cur=e.detail.time;draw(cur)});window.__draw=draw;window.__ready=ready;window.__hf=window.__hf||{};(window.__hf.buildReady=window.__hf.buildReady||{}).film=ready;
