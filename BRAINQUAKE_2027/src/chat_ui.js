// The chat window: a generic assistant, drawn as a pure function of time on the laptop's screen texture.
import * as THREE from 'three';import {CHAT,at} from './cues.js';
export const UW=3200,UH=2000,COL=1560;const X0=(UW-COL)/2,X1=X0+COL,FS=104,LH=140,IN_Y=1650;
const c=document.createElement('canvas');c.width=UW;c.height=UH;const g=c.getContext('2d');
export const tex=new THREE.CanvasTexture(c);tex.colorSpace=THREE.SRGBColorSpace;tex.anisotropy=8;tex.minFilter=THREE.LinearMipmapLinearFilter;
const F=(s,w=500,f='BQInter')=>`${w} ${s}px ${f}`;let ready=0;export const fontsReady=()=>{ready++;last='';lay=null};
let lay=null,last='';
const wrap=(s,w)=>{g.font=F(FS);const L=[''];for(const q of s.split(' ')){const n=L[L.length-1]?L[L.length-1]+' '+q:q;if(g.measureText(n).width>w)L.push(q);else L[L.length-1]=n}return L};
export function layout(){if(lay)return lay;g.font=F(FS);let y=0;lay=CHAT.map(m=>{const L=wrap(m.text,m.who==='me'?COL-420:COL-190),w=Math.max(...L.map(s=>g.measureText(s).width)),h=L.length*LH+(m.who==='me'?70:20);const o={m,L,w,h,y};y+=h+66;return o});return lay}
const rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,r)};
const ease=x=>1-Math.pow(1-Math.max(0,Math.min(1,x)),4);
export const state={mode:'off',hide:false,solo:0,gone:0,lk:1,clock:'23:41',date:'31 DEC 2026'};
export function drawUI(t){
  const L=layout();if(state.mode==='off'){if(last!=='off'){g.fillStyle='#010204';g.fillRect(0,0,UW,UH);tex.needsUpdate=true;last='off'}return}
  const blink=Math.floor(t*1.9)%2===0;
  if(state.mode==='lock'){const k='lock'+state.clock+blink+state.lk.toFixed(2);if(k===last)return;last=k;const q=g.createLinearGradient(0,0,0,UH);q.addColorStop(0,'#0a1830');q.addColorStop(1,'#1a2f52');g.fillStyle=q;g.fillRect(0,0,UW,UH);g.globalAlpha=state.lk;g.textAlign='center';g.fillStyle='#EDF4FA';g.font=F(430,700,'BQGrotesk');g.fillText(state.clock,UW/2,1010);g.font=F(120,500,'BQMono');g.fillStyle='#35D9E8';g.fillText(state.date,UW/2,1240);g.fillStyle='rgba(237,244,250,.75)';if(blink)g.fillRect(UW/2-6,1420,12,110);g.globalAlpha=1;tex.needsUpdate=true;return}
  const vis=L.filter(o=>t>=o.m.t),cur=CHAT.find(m=>t<m.t&&t>=(m.think??m.keys?.[0]??1e9)),n=cur?.keys?cur.keys.filter(k=>t>=k).length:0;
  const lt=vis.length?vis[vis.length-1].m.t:0,kin=ease((t-lt)/.45),dots=cur?.think?Math.floor(t*6)%3:-1;
  const key=[state.mode,vis.length,kin>=1?1:kin.toFixed(3),n,blink,dots,state.clock,state.hide,state.solo.toFixed(2),state.gone.toFixed(2),ready].join();if(key===last)return;last=key;
  g.fillStyle='#0A101B';g.fillRect(0,0,UW,UH);
  const solo=state.solo,dim=1-solo*.93;g.globalAlpha=dim;
  // top bar + side rail
  g.fillStyle='#0D1524';g.fillRect(0,0,560,UH);g.fillStyle='rgba(134,103,255,.9)';rr(60,130,440,96,26);g.fill();g.fillStyle='#EDF4FA';g.textAlign='left';g.font=F(46);g.fillText('+  New chat',110,193);
  ['Learn guitar','Gym plan (final)','Gym plan v2','Business idea','Read 20 books','Wake up at 5'].forEach((s,i)=>{g.fillStyle='rgba(237,244,250,.30)';g.font=F(44);g.fillText(s,90,340+i*104)});
  g.fillStyle='#0A101B';g.fillRect(560,0,UW-560,96);g.textAlign='right';g.fillStyle='rgba(237,244,250,.6)';g.font=F(48,500,'BQMono');g.fillText(state.date+'  '+state.clock,UW-60,64);
  // messages, stacked up from the input box
  if(!state.hide&&vis.length){const bot=vis[vis.length-1],nx=cur?.think?170:0,end=bot.y+bot.h+66+nx,prev=vis.length>1?vis[vis.length-2].y+vis[vis.length-2].h+66:0;const off=IN_Y-40-(vis.length>1||nx?prev+(end-prev)*kin:end);
    g.save();g.beginPath();g.rect(560,96,UW-560,IN_Y-120);g.clip();
    vis.forEach((o,i)=>{const y=o.y+off,a=i===vis.length-1?kin:1,old=vis.length-1-i;if(y<-600)return;let A=a*(old>2?.45:1);g.globalAlpha=A*dim;
      if(o.m.who==='me'){const w=o.w+110;g.fillStyle='#17405A';rr(X1-w,y,w,o.h,52);g.fill();g.fillStyle='#EDF4FA';g.textAlign='left';g.font=F(FS);o.L.forEach((s,j)=>g.fillText(s,X1-w+55,y+35+LH*j+102))}
      else{g.fillStyle='#8667FF';g.beginPath();g.arc(X0+48,y+76,40,0,7);g.fill();g.fillStyle='#0A101B';g.beginPath();g.arc(X0+48,y+76,15,0,7);g.fill();g.fillStyle='#EDF4FA';g.textAlign='left';g.font=F(FS);
        o.L.forEach((s,j)=>{g.fillText(s,X0+140,y+10+LH*j+102);const k=s.indexOf('one thing');if(k>=0){const x=X0+140+g.measureText(s.slice(0,k)).width,w=g.measureText('one thing').width;state.word={x:x+w/2,y:y+10+LH*j+66,w};if(solo>0){g.globalAlpha=A*(1-state.gone);g.fillText('one thing',x,y+10+LH*j+102);g.globalAlpha=A*dim}}})}
    });
    if(cur?.think){const y=bot.y+bot.h+66+off;g.globalAlpha=dim;for(let i=0;i<3;i++){g.fillStyle=i===dots?'#8667FF':'rgba(134,103,255,.35)';g.beginPath();g.arc(X0+170+i*64,y+76,i===dots?22:16,0,7);g.fill()}}
    g.restore()}
  g.globalAlpha=dim;g.fillStyle='#121C2E';rr(X0-30,IN_Y,COL+60,220,60);g.fill();g.strokeStyle=n?'#35D9E8':'rgba(53,217,232,.4)';g.lineWidth=5;g.stroke();
  g.font=F(FS);g.textAlign='left';const s=n?cur.text.slice(0,n):'';let sx=X0+50;const w=g.measureText(s).width,mx=COL-260;g.save();g.beginPath();g.rect(X0+30,IN_Y,mx+50,220);g.clip();if(w>mx)sx-=w-mx;
  if(s){g.fillStyle='#EDF4FA';g.fillText(s,sx,IN_Y+146)}else{g.fillStyle='rgba(237,244,250,.28)';g.fillText('Say it honestly...',X0+50,IN_Y+146)}
  if(n||blink){g.fillStyle='#35D9E8';g.fillRect(sx+(s?w+8:-14),IN_Y+58,9,108)}g.restore();
  g.fillStyle=n?'#35D9E8':'#22324A';g.beginPath();g.arc(X1-70,IN_Y+110,66,0,7);g.fill();g.strokeStyle='#0A101B';g.lineWidth=13;g.beginPath();g.moveTo(X1-70,IN_Y+142);g.lineTo(X1-70,IN_Y+80);g.moveTo(X1-96,IN_Y+106);g.lineTo(X1-70,IN_Y+80);g.lineTo(X1-44,IN_Y+106);g.stroke();g.globalAlpha=1;tex.needsUpdate=true}
export const uiCanvas=c;
