import {camera,S,text,rr,glow,width,caps,shards,fit,mix,cl,P,EASE,spr,mc,rnd,rgb,fr,INK,ACC} from '../core.js';
import {A,MONTHS,at} from '../timeline.js';
const MX=1150,L=MX*12,EX=L; // one month is 1150 units of real travel
export function gone(t){const run=A('gon.run',t),turn=A('gon.turn',t),cp=A('gon.creep',t),done=t>=18,br=A('gon.break',t),u=t-18,wh=A('gon.white',t);
 S.bg=['#08080A','#0A0A0D','#050506'];S.vig=.45;S.bloom=.3;S.th=.6;
 const px=L*(done?1:run*.9905),v=(A('gon.run',t+.01)-A('gon.run',t-.01))/.02;
 // tracking shot down the length of the year: low, oblique, then it swings round to face the end
 const first=EASE.io4(P(t,14.4,.7));
 camera({x:mix(px+mix(0,260,first),EX-330,turn),y:mix(mix(0,170,first),150,turn),z:mix(mix(1,1.30,first),.94,turn)*(1+cp*.07)*(done?1+.05*Math.exp(-u*5):1),yaw:mix(mix(0,-1.02,first),0,turn),pitch:mix(.16*first,0,turn),roll:mix(-.07*first,0,turn)+Math.sin(t*2)*.0});
 S.lens=mix(mix(0,14,first),0,turn);S.bar=v*.45;S.ca=.2+v*.8;
 if(done){S.bar=.5*Math.exp(-u*9);S.ca=3.2*Math.exp(-u*7);S.flash=.9*Math.exp(-u*26);S.fc='#ffffff';const q=Math.exp(-u*9);S.cam.x+=Math.sin(t*91)*34*q;S.cam.y+=Math.cos(t*77)*34*q;S.cam.roll=.03*q*Math.sin(t*60)}
 // 365 ticks, taller on the first of the month; days already spent go dark
 caps('ticks',380,add=>{for(let d=0;d<=365;d++){const x=d/365*L,m=MONTHS.findIndex((_,i)=>Math.abs(x-i*MX)<L/730),big=m>=0||d===365,past=x<px,near=Math.exp(-Math.abs(x-px)/90);const h=(big?150:60)*(1-turn*.55)+near*60*(1-turn);const c=mc(past?'#6b6b73':'#c9c9d0',ACC,near*.9);if(Math.abs(x-px)<9000)add(x,-14,0,x,-14-h,0,big?5:2.6,c,(past?.6:1)*first*(done?1-P(t,18.0,.12):1))}});
 MONTHS.forEach((m,i)=>{const x=i*MX,q=EASE.outX(P(px,x-500,700));if(Math.abs(x-px)>5200)return;text('mo'+i,m,{f:'b8',size:150,tr:-.03,al:'l',x:x+24,y:mix(-420,-330,q),z:-40,rx:(1-q)*1.3,c:mc('#8d8d96','#3a3a40',P(px,x+250,900)),a:q*first*(1-P(turn,.72,.28)*(i>10?1:.0))*(done?0:1)})});
 // the line itself
 const x0=t<14.75?mix(-560,-3000,P(t,14.45,.3)):-3000,x1=t<14.8?Math.max(px,mix(560,px,P(t,14.45,.35))):px;rr('track',{x:L/2,y:0,z:-2,w:L,h:6,r:3,c:'#2a2a30',a:first*(done?0:1)});
 const ex=wh>0?mix(26,4600,wh):done?26+60*Math.exp(-u*7):10;rr('line',{x:(x0+x1)/2+wh*0,y:0,w:x1-x0,h:mix(10,ex,done?1:0),r:done?4:5,c:done?'#ffffff':INK,a:1});if(wh>0)rr('wl',{x:EX-330,y:0,w:9000,h:ex,r:0,c:'#ECEFFF',a:1});
 rr('head',{x:px,y:0,w:22,h:mix(22,70,first),r:11,c:ACC,a:(done?0:1)*P(t,14.5,.1)});glow('hg',px,0,220,ACC,.5*(done?0:1)*P(t,14.5,.2),5);
 const rf=A('gon.run',fr(t)),pc=Math.min(99,Math.floor(rf*99.99)),mi=Math.min(11,Math.floor(rf*12));
 // the month rides with the playhead and flips over like a station board
 if(!done&&turn<.95&&t>14.55){let a=14.4,b=16.8;for(let k=0;k<22;k++){const m=(a+b)/2;A('gon.run',m)<mi/12?a=m:b=m}const q=EASE.outX(P(t,a,.16));text('big',MONTHS[mi],{f:'b8',size:400,tr:-.045,al:'l',x:px+34,y:250,z:0,c:INK,a:first*(1-P(turn,.55,.35))},i=>({rx:(1-q)*1.2,y:(1-q)*-60}))}
 const jit=t>16.8&&!done?Math.sin(t*95)*1.6*cp:0;
 // read-out: rides on the playhead, then becomes the only thing that matters
 const Zp=mix(120,170,turn);if(!done||u<.9)text('pc',(done?100:pc)+'%',{f:'b7',size:Zp*(done?1+.25*Math.exp(-u*12):1),tr:-.05,al:'r',x:mix(px+330,EX+150,turn)+jit,y:mix(90,-226,turn),z:4,c:done?ACC:INK,a:first*(done?1-P(t,18.5,.3):1)});
 text('lab','DEC 31  23:59',{f:'m5',size:36,tr:.06,al:'l',x:EX-828,y:-92,c:'#8B8B90',a:P(t,16.7,.2)*(done?0:1)});
 const Y=fit('2026',1000);if(turn>.02&&!done)text('y26','2026',{f:'b8',size:Y,tr:-.04,x:EX-330,y:44,z:mix(-700,0,turn),ry:(1-turn)*.4,c:INK,a:P(turn,.1,.5)},i=>({y:(1-EASE.out4(P(turn,.15+i*.1,.6)))*-120+jit*.4*(i%2?1:-1)}));
 if(done){const slow=u*18;shards('y26s',{w:1080,h:460,cells:95,seed:8,lines:[{s:'2026',size:Y,y:44-Y*.36-20,c:INK}]},q=>{const a=rnd(q.i),b=rnd(q.i+50),c=rnd(q.i+90),k=br;const dx=(q.x-520)/900;return{x:q.x*k*.85+(a-.6)*k*380-slow*a,y:(q.y*1.5+(b-.35)*760)*k-u*u*70,z:k*(c-.55)*2100+slow*3,rx:k*(a-.5)*7+u*(a-.5)*.8,ry:k*(b-.5)*7+u*(b-.5)*.8,rz:k*(c-.5)*3,sh:undefined}},{x:EX-330,y:Y*.36+20});S.lens=16*br}
}
