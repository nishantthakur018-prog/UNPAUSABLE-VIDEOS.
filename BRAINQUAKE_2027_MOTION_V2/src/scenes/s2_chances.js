import {camera,S,text,rr,glow,width,caps,mix,cl,P,EASE,spr,mc,rnd,rgb,fr,INK,ACC,VIO,TAU} from '../core.js';
import {A,ASK,at} from '../timeline.js';
export const N=365,COL=15,GAP=60;
const ord=[...Array(N).keys()].sort((a,b)=>rnd(a+5)-rnd(b+5)),rank=[];ord.forEach((v,i)=>rank[v]=i);
const surv=ord.slice(0,11).sort((a,b)=>a%COL-b%COL),sidx=Object.fromEntries(surv.map((v,i)=>[v,i]));
const SP=[...Array(N)].map((_,i)=>{const y=1-2*(i+.5)/N,r=Math.sqrt(1-y*y),f=i*2.399963;return[r*Math.cos(f),y,r*Math.sin(f)]});
const DUST=[...Array(900)].map((_,i)=>{const a=rnd(i*3)*TAU,b=Math.acos(2*rnd(i*3+1)-1),r=700+rnd(i*3+2)*2600;return[r*Math.sin(b)*Math.cos(a),r*Math.cos(b)*1.2,r*Math.sin(b)*Math.sin(a),rnd(i+7)]});
const RS=400;
function pos(i,t){const st=7.2+rnd(i+31)*.12,q=spr(t,st,.55,1.25),un=EASE.io4(P(t,at('cha.unroll')+(i/N)*.28,.72)),sp=SP[i];
 const spin=(t-7.2)*.9+2.2*Math.exp(-(t-7.2)*2.4),c=Math.cos(spin),s=Math.sin(spin);const pul=1+.05*Math.exp(-((t-7.2)%.6)*9);let x=(sp[0]*c-sp[2]*s)*RS*q*pul,y=sp[1]*RS*q*pul,z=(sp[0]*s+sp[2]*c)*RS*q*pul;
 const r=Math.floor(i/COL),co=i%COL,op=A('cha.open',t),gx=(co-7)*GAP,gy=(12-r)*GAP+(r<12?1:r>12?-1:(co<7?1:-1))*op*200;
 x=mix(x,gx,un);y=mix(y,gy,un);z=mix(z,0,un)+Math.sin(un*3.14)*(rnd(i+3)-.3)*700;
 // the dive: everything comes past the lens, eleven days line up
 const dv=A('cha.dive',t),k=sidx[i];if(k===undefined)z+=dv*(1500+rnd(i+77)*2600);else{const l=EASE.io4(P(t,at('cha.line')+k*.02,.62));x=mix(x,(k-5)*100,l);y=mix(y,0,l);z=mix(z,Math.sin(l*3.14)*500,1)*(l<1?1:0)}
 return[x,y,z]}
export function chances(t){const un=A('cha.unroll',t),cr=A('cha.crane',t),orb=A('cha.orbit',t),ex=A('cha.expand',t),dv=A('cha.dive',t),v=A('cha.count',t);
 S.bg=['#0B0818','#0E0A1E','#050409'];S.gl=[[0,60,900,VIO,.26*(1-P(t,12,1.4))]];S.vig=.45;S.bloom=mix(.75,.30,EASE.ioS(P(t,9.6,.5)));S.th=.45;const u=t-7.2;
 S.flash=.55*Math.exp(-u*16);S.fc=VIO;const hit=Math.exp(-u*7);S.bar=hit*.6+ex*(1-P(t,12.14,.1))*.8+dv*.7;S.ca=hit*2+.15+dv*2.2+Math.exp(-Math.abs(t-10.8)*14)*.9;
 const near=Math.sin(Math.PI*EASE.ioS(P(t,7.75,1.35)))**2;camera({x:near*150,y:near*70,z:(1+near*1.5)*mix(mix(mix(.62,1.12,orb),.78,EASE.ioS(P(t,8.7,.9))),1,cr)*(1+P(t,10.8,1)*.03),yaw:mix(mix(-.9,.35,orb),0,cr),pitch:mix(mix(-.25,.34,orb)+Math.sin(cr*3.14)*.75,0,cr),roll:mix(mix(.22,-.06,orb),0,cr)});
 S.lens=mix(26,0,cr);S.focus=mix(300,0,cr);const dt=.02,vio=rgb('#8E74FF'),wh=[1,1,1],off=rgb('#2B2838'),acc=rgb(ACC);const cnt=365*v;
 caps('dust',900,add=>DUST.forEach((d,i)=>{const f=q=>{const a=(q-7.2)*.10,k=1+1.6*Math.exp(-(q-7.2)*3.2),z=d[2]*k+A('cha.dive',q)*3800;return[(d[0]*Math.cos(a)-z*Math.sin(a))*k,d[1]*k,d[0]*Math.sin(a)+z*Math.cos(a)]};const a=f(t),b=f(t-dt);add(...a,...b,2.4+d[3]*2.6,vio,(.25+.4*d[3])*P(t,7.2,.1))}));
 const op=EASE.ioS(P(t,at('cha.unroll'),.8));
 caps('days',N,add=>{for(let i=0;i<N;i++){const a=pos(i,t),b=pos(i,t-dt);const s=sidx[i]!==undefined,on=t<9.45?1:cl(Math.max(1-op,(cnt-i)/2)),ig=t>9.6&&t<10.9?Math.exp(-Math.abs(cnt-i)/9):0;const die=s?0:P(t,at('cha.off')+rank[i]/N*.8,.12);const lit=on*(1-die);const depth=t<10.5?mix(.10+.90*cl((a[2]+RS*.9)/(1.7*RS))**1.5,1,op):1;
  let c=mc(mc(off,vio,lit),wh,ig);if(s)c=mc(c,acc,P(t,12.7,.3));const R=(1+(1-op)*(a[2]/RS)*.35)*mix(6.5,12.5,Math.max(lit*(1-.2*(1-op)),0))*(1+ig*.7)*(s?1+.35*P(t,12.7,.2)*(1-P(t,13.9,.3)):1);add(...a,...b,R,c,depth*(s?1:1-P(t,14.1,.25)))}});
 // the number: solid, heavy, slow to move
 if(t>9.55&&t<12.16){const s=String(Math.round(365*A('cha.count',fr(t)))),pk=t>10.8?Math.exp(-(t-10.8)*8)*Math.cos((t-10.8)*20):0;const Z=mix(306,324,P(t,10.8,.8));
  text('n365',s,{f:'b8',size:Z*(1+pk*.10),tr:-.045,ex:.34,y:-Z*.36+46,z:mix(-1500,60,EASE.out4(P(t,9.55,.7)))+ex*2500,ry:mix(1.2,-.46,EASE.out3(P(t,9.55,1.25)))+EASE.ioS(P(t,10.8,1.0))*.80,rx:mix(-.6,.16,EASE.out3(P(t,9.55,1.2))),c:'#ffffff',side:'#5B3BEA',sw:mix(.8,-.5,P(t,10.6,1.3)),a:P(t,9.55,.08)});
  text('chw','CHANCES',{f:'b7',size:62,tr:mix(.9,.34,EASE.out4(P(t,10.8,.9)))+ex*1.2,y:-158,c:'#BFB2FF',a:P(t,10.8,.12)*(1-P(t,11.8,.15)),z:40},i=>({a:P(t,10.8+Math.abs(i-3)*.03,.1),ry:(1-EASE.outX(P(t,10.8+Math.abs(i-3)*.03,.5)))*1.5}))}
 if(t>11.98&&t<14.3){const Z=126;ASK.forEach(([s,t0],l)=>text('ask'+l,s,{f:'b8',size:Z,tr:-.035,y:96-l*132,c:INK,z:dv*1700*(1+l*.2)},(i,n)=>{const q=t-t0-i*.012,k=EASE.outX(cl(q/.5));return{a:cl(q/.06)*(1-P(t,13.95,.2)),rx:(1-k)*1.45,y:(1-k)*-70,z:(1-k)*160,x:dv*(i-n/2)*70,c:mc(VIO,INK,cl(q/.45))}}))}
}
export const survivors=surv;
