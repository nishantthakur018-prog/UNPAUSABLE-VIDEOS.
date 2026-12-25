import {camera,S,text,rr,glow,width,fit,outline,caps,mix,cl,P,EASE,spr,mc,rnd,rgb,glyphA,INK,ACC,VIO,BLU,TAU} from '../core.js';
import {A,at} from '../timeline.js';
import {ROWS} from './s4_tomorrow.js';
const DZ=fit('DAY',1024,'b8',-.045),TO=ROWS[0];const totH=TO.size*.727+40+DZ*.727,YT=totH/2-TO.size*.727,YD=-totH/2;
const Z=850,TR=-.05,DG=[['2',0,0],['0',1,0],['2',0,1],['7',1,1]].map(([ch,c,r])=>{const s=r?'27':'20',L=width(s,Z,'b8',TR),x=c?L/2-glyphA('b8',ch)*Z/2:-L/2+glyphA('b8',ch)*Z/2;return{ch,x,y:r?-372:372,c,r}});
export function today(t){const d=A('yea.day',t),co=A('yea.collapse',t),u=t-28.8;S.bg=[ACC,ACC,'#F03E1A'];S.vig=.12;S.grain=.04;camera({z:1+u*.05,roll:Math.sin(t*63)*.012*Math.exp(-u*8)});S.bar=.7*Math.exp(-u*9)+co*.6;S.ca=2.6*Math.exp(-u*8)+co*2;S.flash=.45*Math.exp(-u*22);
 const f=(gi)=>{const k=EASE.in4(P(t,at('yea.collapse')+gi*.02,.32));return k};
 [...'TO'].forEach((ch,j)=>{const lw=width('TO',TO.size,'b8',-.045),x=-lw/2+width('TO'.slice(0,j)+ch,TO.size,'b8',-.045)-glyphA('b8',ch)*TO.size/2,k=f(j),y=mix(TO.y,YT,EASE.outX(P(t,28.8,.4)));const cy=y+TO.size*.36;text('to'+j,ch,{f:'b8',size:TO.size*(1-k*.97),x:mix(x,0,k)+Math.sin(k*3.14)*160*(j?1:-1),y:mix(cy,0,k)-TO.size*.36*(1-k*.97),rz:k*2.4,c:'#fff'})});
 [...'DAY'].forEach((ch,j)=>{const lw=width('DAY',DZ,'b8',-.045),x=-lw/2+width('DAY'.slice(0,j+1),DZ,'b8',-.045)-glyphA('b8',ch)*DZ/2,k=f(j+2),q=EASE.outX(P(t,28.74+j*.05,.3));const cy=YD+DZ*.36;text('da'+j,ch,{f:'b8',size:DZ*(1-k*.97)*mix(1.9,1,q),x:mix(x,0,k)+Math.sin(k*3.14)*160*(j-1),y:mix(cy,0,k)-DZ*.36*(1-k*.97)*mix(1.9,1,q),z:(1-q)*700,rz:k*-2.4,c:'#160603',a:P(t,28.74+j*.05,.04)})});
 // the light shuts to a point
 const R=mix(2600,0,co);if(co>0)rr('iris',{w:R*2+5200,h:R*2+5200,r:R+2600,c:ACC,bc:'#060508',bw:2600,a:1,fa:0});
}
export function year(t){const ln=A('yea.line',t),dr=A('yea.draw',t),so=A('yea.solid',t),orb=A('yea.orbit',t),th=A('yea.thin',t),wh=A('yea.white',t),u=t-31.2,on=t>=31.2;
 S.bg=['#0A0610','#0B0710','#050308'];S.gl=on?[[0,0,1000,ACC,.20+.5*Math.exp(-u*4)],[-500,700,700,VIO,.25*so]]:[[0,0,500,ACC,.16*ln]];S.vig=.45;S.bloom=(on?mix(.75,.22,EASE.out2(P(t,31.2,.7))):.7)*(1-wh);S.th=.62;
 const beat=on?Math.exp(-((t-31.2)%.6)*8):0,bar=on?Math.exp(-((t-31.2)%2.4)*6):0;
 camera({z:on?mix(.80,.93,EASE.out3(P(t,31.2,.5)))*(1+orb*.05)*(1+bar*.02):mix(1.6,.93,EASE.io3(P(t,30.0,1.1))),yaw:on?mix(-.62,.46,orb)*(1-th):mix(.5,-.62,EASE.io3(P(t,30.2,1.0))),pitch:on?mix(.24,-.16,orb)*(1-th):mix(0,.24,dr),roll:on?mix(-.05,.04,orb)*(1-th):-.05*dr});
 S.lens=on?0:10*dr;if(on){S.flash=.95*Math.exp(-u*18);S.fc='#FFE1D6';S.bar=.8*Math.exp(-u*8);S.ca=.25+3*Math.exp(-u*7);const q=Math.exp(-u*8);S.cam.x=Math.sin(t*87)*26*q;S.cam.y=Math.cos(t*71)*26*q}
 // construction geometry, thin and quiet: the shapes the numbers are made from
 const g=EASE.io3(P(t,30.35,.7))*(1-EASE.io3(P(t,31.25,.5)));if(g>0){DG.forEach((d,i)=>{const a=.45*g;if(d.ch!=='7')rr('gc'+i,{x:d.x,y:d.y+(d.ch==='2'?95:0),z:-20,w:(d.ch==='0'?560:430)*g,h:(d.ch==='0'?640:430)*g,r:330,c:VIO,bc:'#8E74FF',bw:2.2,fa:0,a:1,ba:a});rr('gx'+i,{x:d.x,y:d.y+(d.r?-307:307)*1,z:-20,w:1500*g,h:2,c:'#8E74FF',a:a*.8});rr('gy'+i,{x:d.x,y:0,z:-20,w:2,h:2200*g,c:'#8E74FF',a:a*.5})})}
 // point -> line -> digits drawn by light, echoed in depth
 if(!on){const w=mix(6,1100,ln)*(1-EASE.io3(P(t,30.35,.5)));rr('pt',{w:Math.max(12,w),h:12,r:6,c:'#FFD9CC',a:1-P(t,30.7,.15)});glow('ptg',0,0,500,ACC,.7*(1-P(t,30.5,.4)))}
 const echo=6;if(t>30.3)for(let e=echo-1;e>=0;e--)DG.forEach((d,i)=>{const back=on?e*mix(60,330,so)*(1+.0*bar)+((t-31.2)*240%330)*(e?1:0):e*60;if(on&&e===0)return;const k=cl(dr*1.25-e*.05-i*.04),pu=on?.55*Math.exp(-90*(((t-31.2)%.6)-e*.05)**2):0;outline('o'+e+i,d.ch,{x:d.x,y:d.y,z:-back,size:Z,lw:e?3.2:6,k,t0:.12*i,c:mc(d.ch==='7'?ACC:'#FF8A6B',VIO,e/echo),hc:'#ffffff',a:(on?(.50+pu)*(1-e/echo)*(1-th):e?.35*(1-e/echo):1)*cl(k*9),add:true})});
 // solid: heavy, one overshoot, no wobble
 if(on){DG.forEach((d,i)=>{const s=spr(t,31.17+i*.02,.68,1.9),k=EASE.io4(P(t,at('yea.thin')+i*.03,.5));text('d'+i,d.ch,{f:'b8',size:Z*mix(1.25,1,s)*mix(1,.5,k),tr:0,ex:.26,x:mix(d.x,0,k),y:mix(d.y,d.r?-90:90,k)-Z*.36*mix(1.25,1,s)*mix(1,.5,k),z:mix(500,0,s)+beat*14*(i%2?1:-1),ry:k*1.5708+(1-s)*.5,rx:(1-s)*-.25,c:mc(d.ch==='7'?ACC:'#F4F1EC','#FF5630',P(k,.6,.4)),side:d.ch==='7'?'#8E1E06':mc('#A79FB8',ACC,P(k,.4,.4)),sw:mix(-.9,.8,(t*.42)%1)})});
  // a few sparks, far behind the number
  const sp=(id,t0,n,c,x,y)=>caps(id,n,add=>{for(let i=0;i<n;i++){const a=rnd(i+x)*TAU,v=500+900*rnd(i+3+x),el=(rnd(i+9)-.5)*1.6,f=q=>{const w=Math.max(0,q-t0),k=1-Math.exp(-w*2.2);return[x+Math.cos(a)*Math.cos(el)*v*k,y+Math.sin(a)*Math.cos(el)*v*k-w*w*130,-900+Math.sin(el)*v*k]};const w=t-t0;if(w<0||w>1.9)return;add(...f(t),...f(t-.05),4.5,rgb(c[i%c.length]),(1-P(w,.7+rnd(i)*.6,.5))*.8)}},{add:true});sp('sp1',31.2,110,['#FFB547','#ffffff',ACC],0,0);sp('sp2',33.6,80,['#8E74FF','#ffffff'],160,300);
  text('hny','HAPPY NEW YEAR',{f:'b7',size:50,tr:mix(.7,.30,EASE.out4(P(t,32.4,1.0))),y:-815,z:60,c:INK,a:P(t,32.4,.15)*(1-P(t,35.2,.15))},i=>({a:P(t,32.4+Math.abs(i-6.5)*.025,.12)}));text('zero','00:00:00',{f:'m5',size:40,tr:.08,y:775,c:'#B9A9C9',a:P(t,31.5,.1)*(1-P(t,35.2,.15))})}
 // the page turns white around a single upright line
 if(th>0){const b=EASE.io4(P(t,35.5,.3));rr('wht',{w:mix(0,2400,wh),h:3200,z:-10,c:'#F1F0EE',a:wh>0?1:0});rr('bar',{w:mix(80,26,b),h:mix(620,500,b),r:10,c:ACC,a:P(t,35.62,.08)})}
}
