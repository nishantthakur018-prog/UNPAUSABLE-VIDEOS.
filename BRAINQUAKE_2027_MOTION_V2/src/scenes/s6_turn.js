import {THREE,camera,S,text,rr,glow,width,fit,mesh,mix,cl,P,EASE,spr,mc,rnd,LG,INK,ACC} from '../core.js';
import {A,Q2,K2,SLOT,at} from '../timeline.js';
import {caretX} from './s1_request.js';
const FS=60,PW=940,TX=-PW/2+58,PY=-60,BXX=PW/2-108,YZ=fit('YOUR',1030),TZ=fit('TURN.',1030);
const ptr=()=>{const s=new THREE.Shape();[[0,0],[0,-46],[11,-36],[19,-54],[28,-50],[20,-32],[35,-31]].forEach((p,i)=>i?s.lineTo(...p):s.moveTo(...p));const g=new THREE.Object3D();const o=new THREE.Mesh(new THREE.ExtrudeGeometry(s,{depth:.1,bevelEnabled:true,bevelThickness:0,bevelSize:4,bevelSegments:1}),new THREE.MeshBasicMaterial({color:0xffffff,depthTest:false,transparent:true}));const i=new THREE.Mesh(new THREE.ShapeGeometry(s),new THREE.MeshBasicMaterial({color:0x0b0b0c,depthTest:false,transparent:true}));o.renderOrder=9000;i.renderOrder=9001;o.frustumCulled=i.frustumCulled=false;g.add(o,i);return g};
export function turn(t){const sh=A('tur.shrink',t),fi=A('tur.field',t),pu=A('tur.push',t),pl=A('tur.pull',t),bl=A('tur.blank',t),fl=A('tur.fill',t);
 S.bg=['#F6F5F3',LG,'#DEDDDB'];S.gl=[[-300,500,900,'#ffffff',.6]];S.vig=.05;S.grain=.03;
 const m=pu*(1-pl);let fx=0;for(let i=0;i<8;i++)fx+=TX+Math.max(110,caretX(Q2,K2,t-i*.05,FS)-40)+(t-i*.05>38.95?EASE.ioS(P(t-i*.05,38.9,.35))*110:0);fx/=8;
 camera({x:mix(0,fx,m),y:mix(0,PY+10,m),z:mix(1,2.75,m)*(1+P(t,36,1)*.03*(1-sh)),yaw:mix(0,mix(-.44,.30,EASE.ioS(P(t,37.6,3.0))),m),pitch:.16*m,roll:mix(0,mix(.05,-.03,P(t,37.6,3)),m)});S.lens=9*m;S.ca=.2+m*.3;
 [36,36.6].forEach(x=>{if(t>x){const q=Math.exp(-(t-x)*12);S.bar+=.35*q;S.ca+=1.6*q;S.cam.y+=Math.sin(t*90)*12*q}});
 // two words the size of the wall; then they step back and make room for yours
 const hide=(1-P(t,42.62,.12))*(1-EASE.ioS(cl(m*1.6))),cz=.27;const yo=EASE.outX(P(t,35.98,.35)),tu=EASE.outX(P(t,36.58,.35));
 const Y0=40,Y1=-TZ*.727-10;const yy=(a,b)=>mix(a,b,sh);const wY=width('YOUR',YZ*cz,'b8',-.04),wT=width('TURN.',YZ*cz,'b8',-.04),tot=wY+wT+34;
 text('your','YOUR',{f:'b8',size:mix(YZ,YZ*cz,sh),tr:-.04,x:mix(0,-tot/2+wY/2,sh),y:yy(Y0,240),c:'#111113',a:hide*P(t,35.98,.04)},(i)=>({rx:(1-EASE.outX(P(t,35.98+i*.03,.4)))*-1.4,z:(1-yo)*400}));
 text('turn','TURN.',{f:'b8',size:mix(TZ,YZ*cz,sh),tr:-.04,x:mix(0,tot/2-wT/2,sh),y:yy(Y1,240),c:'#111113',a:hide*P(t,36.58,.04)},(i,n,ch)=>({ry:(1-EASE.outX(P(t,36.58+i*.03,.4)))*1.5,c:ch==='.'?ACC:'#111113'}));
 if(t<36.4){const k=EASE.io4(P(t,35.98,.3));rr('bar',{w:mix(26,1030,EASE.io4(P(t,36.06,.26))),h:mix(500,10,EASE.io4(P(t,35.98,.16))),r:10,y:mix(0,-0,k)+4*k,c:ACC,a:1-P(t,36.3,.08)})}
 // the field swings up out of the page
 if(fi>0){const rx=(1-fi)*-1.25,y=PY-(1-fi)*500;rr('fs',{y:y-46,z:-30,w:PW*.96,h:150,r:80,rx,c:'#3b3a4a',a:.22*fi*(1-fl),so:46});rr('field',{y,w:PW,h:170,r:85,rx,c:'#ffffff',a:fi>0?1:0});
  if(t>37.9)text('typed2',Q2,{size:FS,al:'l',x:TX,y:PY-21,z:3},(i)=>{const u=t-K2[i];if(u<0)return{a:0};const k=EASE.outX(cl(u/.24));return{a:cl(u/.03),z:(1-k)*95,rx:(1-k)*-.9,s:1+(1-k)*.3,c:mc(ACC,'#111113',cl((u-.14)/.5))}});
  // a drum of possible words, one per beat
  const w2=caretX(Q2,K2,99,FS),R=96;let sw=0;SLOT.forEach(([s,b],i)=>{const e=i<2?SLOT[i+1][1]:40.8,k=EASE.outX(P(t,b,.32)),o=EASE.outX(P(t,e,.32));if(t<b||o>=1)return;const an=(1-k)*-1.5+o*1.5;text('slot'+i,s,{size:FS,al:'l',x:TX+w2,y:PY-21+Math.sin(an)*R*.8,z:4-(1-Math.cos(an))*R,rx:-an,c:ACC,a:Math.cos(an)**1.5})});
  SLOT.forEach(([s,b],i)=>{sw=mix(sw,width(s,FS)+6,EASE.outX(P(t,b,.28)))});sw*=1-EASE.outX(P(t,40.8,.28));
  if(bl>0)rr('blank',{x:TX+w2+118*bl,y:PY-36,z:3,w:236*bl,h:5,r:2,c:'#c9c7c3'});
  const on=t<37.95?t%.6<.35:(t>40.9?(t-40.9)%.6<.36:true);if(on&&t>37.5)rr('car2',{x:TX+(t<37.95?0:caretX(Q2,K2,t,FS))+sw+8,y:PY,z:5,w:4,h:66,r:2,c:ACC});
  const b=spr(t,41.0,.6,2.3),pr=1-.12*Math.sin(P(t,42.48,.22)*3.14);
  if(b>0&&fl<=0){rr('post',{x:BXX,y:PY,z:4,w:172*b*pr,h:122*b*pr,r:61,c:mc('#111113',ACC,P(t,42.55,.06))});text('postT','POST',{f:'b7',size:44*Math.max(.01,b)*pr,tr:.02,x:BXX,y:PY-16*b*pr,z:5,c:'#fff'})}
  text('com','Write it in the comments',{size:54,tr:-.02,y:-255,c:'#77757a',a:1-P(t,42.62,.12)},i=>{const u=t-(41.3+i*.012);return{a:cl(u/.15),c:mc(ACC,'#77757a',cl(u/.5)),y:(1-EASE.outX(cl(u/.35)))*-24}});
  const h=A('tur.hand',t);if(t>41.55&&t<42.75){const g=mesh('ptr',ptr);g.renderOrder=9000;const z=1.75*(1-.14*Math.sin(P(t,42.46,.22)*3.14));g.position.set(mix(760,BXX+14,h),mix(-900,PY-24,h),30);g.rotation.z=mix(-.6,0,h);g.scale.set(z,z,1);g.children.forEach(c=>c.material.opacity=1-P(t,42.62,.1))}}
 if(fl>0){const k=A('tur.black',t);rr('pf',{x:mix(BXX,0,fl),y:mix(PY,0,fl),z:6,w:mix(172,2300,fl),h:mix(122,3300,fl),r:mix(61,500,fl),c:mc(ACC,'#000000',k)});S.vig*=1-k}
}
