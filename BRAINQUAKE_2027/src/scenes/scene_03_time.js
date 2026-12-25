// 00:18-00:30 THE YEAR DISAPPEARS
import {B,Text,C} from '../typography_engine.js';import {T,AM,CY} from '../transitions.js';import {fx} from '../visual_effects.js';import {pages,bend,setTiles,tiles,ticks,hours,hoursM,dust} from '../abstract.js';import {rnd} from '../cues.js';
export default({tl,at,type,line,rig,rigA,shake,blur,upd,frag})=>{
  rig.keys(tl,[[at(18),[0,.945,.255],[0,.858,-.09],50],[at(20.9),[0,.925,.215],[0,.868,-.09],50,.02,'sine.inOut'],[at(21.75),[0,.876,-.02],[0,.872,-.10],64,.10,'expo.in']]);
  tl.fromTo(frag,{k:0},{k:1,duration:at(21.75)-at(20.95),ease:'power2.in',immediateRender:false},at(20.95));T.glitch(tl,at(20.9),.55,.9);T.zoomIn(tl,at(21.3),at(21.75)-at(21.3),.45);blur.push([at(21.2),at(22.2),4]);
  // --- time world camera
  rigA.keys(tl,[[at(21.75),[0,0,9],[0,0,0],78,-.5],[at(22),[0,0,5.6],[0,0,0],60,0,'expo.out'],[at(23.4),[.1,.1,5.0],[0,0,0],60,.03,'none'],[at(24),[0,0,1.2],[0,0,-6],84,.25,'expo.in'],[at(24.02),[0,.4,6.4],[0,0,0],55,-.10,'cut'],[at(25.5),[1.6,.6,6.0],[0,0,0],55,.03,'sine.inOut'],[at(26),[.2,0,4.2],[0,0,0],58,0,'expo.in'],[at(28),[0,0,3.7],[0,0,0],56,0,'sine.out'],[at(28.6),[0,0,3.0],[0,0,0],56,0,'power2.out'],[at(30),[0,0,2.9],[0,0,0],56,0,'none']]);
  const O={tk:0,ring:0,rs:3,form:0,col:0};
  tl.fromTo(O,{tk:0},{tk:1,duration:at(24)-at(22.35),ease:'power1.in',immediateRender:false},at(22.35));
  tl.fromTo(O,{ring:-1.2},{ring:2.2,duration:at(26)-at(24),ease:'power2.inOut',immediateRender:false},at(24));tl.fromTo(O,{rs:6},{rs:2.55,duration:.7,ease:'expo.out',immediateRender:false},at(24));tl.to(O,{rs:9,duration:.45,ease:'expo.in'},at(25.55));
  tl.fromTo(O,{form:0},{form:1,duration:.95,ease:'expo.out',immediateRender:false},at(25.8));tl.fromTo(O,{col:0},{col:1,duration:at(28)-at(27.1),ease:'power2.in',immediateRender:false},at(27.1));
  upd.push(t=>{if(t<at(21.7)||t>at(30))return;const a=t<at(24),b=t>=at(24)&&t<at(26);
    pages.forEach((m,i)=>{m.visible=t<at(26);if(a){const u=(t-at(21.75))*1.1+i*.31,z=((u*7+i*2.6)%26)-19,s=i%2?1:-1;m.position.set(s*(1.7+rnd(i)*1.5),(rnd(i+4)-.5)*5.6,z);m.rotation.set(Math.sin(u+i)*.7,s*-.5+u*.9*(rnd(i+2)-.3),(rnd(i+6)-.5)*1.2+u*.3);m.scale.setScalar(.75);bend(m,.5*Math.sin(u*2+i));m.material.opacity=Math.min(1,(z+19)/5)}
      else if(b){const an=O.ring+i/12*6.2832;m.position.set(Math.sin(an)*O.rs,Math.cos(an)*O.rs*1.12,Math.sin(an*2+t)*.4);m.rotation.set(.12*Math.sin(t*2+i),.35*Math.sin(an),-Math.sin(an)*.12);m.scale.setScalar(.58);bend(m,.22*Math.sin(t*3+i));m.material.opacity=1}});
    tiles.visible=a&&t>at(21.9);if(tiles.visible)setTiles(O.tk,-2.2);ticks.visible=t<at(26);ticks.position.z=((t-at(21.7))*9)%4.8;
    hours.visible=t>=at(25.8);hoursM.uniforms.form.value=O.form;hoursM.uniforms.col.value=O.col;hoursM.uniforms.T.value=Math.min(t,at(28.2));hours.position.y=.62;hours.position.z=0;dust.visible=t<at(28.1);dust.position.z=t<at(26)?((t*5)%6):2;hoursM.uniforms.a.value=t<at(28)?1:0});
  // 365 DAYS. extruded block, hits, then the camera flies through it
  const a=new Text(type,['365','DAYS.'],{size:470,fit:880,y:180,leading:.86,depth:90,side:C.violet,colors:[C.ice,C.cyan]}).span(at(21.7),at(24.02));
  B.slam(tl,a,at(22),{from:8,d:.24});B.turn(tl,a,at(21.8),{from:-1.5,to:-.16,d:.9});B.ft(tl,a.g.rotation,{x:.5},{x:.05},at(21.8),.9,'expo.out');B.ft(tl,a.g.rotation,{y:-.16},{y:.14},at(22.75),.75,'sine.inOut');B.through(tl,a,at(23.5),{d:at(24)-at(23.5),z:2500});T.hit(tl,at(22),{ca:.10,zoom:.22,flash:.4});shake.push([at(22),1.2]);blur.push([at(23.4),at(24.15),4]);T.to(tl,'dim',0,.18,at(21.9),.1);
  // 12 MONTHS. mask reveal inside the ring of calendar pages, leaves on a tracking stretch
  const m1=new Text(type,['12'],{size:560,y:290,color:C.ice}).span(at(23.95),at(26)),m2=new Text(type,['MONTHS.'],{size:210,fit:700,y:-10,color:C.amber}).span(at(24.4),at(26));
  B.mask(tl,m1,at(24),{d:.5,dir:'down'});B.mask(tl,m2,at(24.5),{d:.5,st:.03});B.track(tl,m2,at(24.6),{from:0,to:.10,d:1.0});B.slideOut(tl,m1,at(25.6),{d:.4});B.slideOut(tl,m2,at(25.6),{d:.4,dist:-1400});T.hit(tl,at(24),{ca:.07,zoom:.12,flash:.25});shake.push([at(24),.8]);blur.push([at(25.6),at(26.2),3]);
  // 8,760 = exactly 8,760 points; HOURS. arrives with perspective
  const h=new Text(type,['HOURS.'],{size:250,fit:780,y:-70,color:C.ice}).span(at(26.4),at(28));B.persp(tl,h,at(26.5),{d:.7,st:.05,rx:-1.5});
  h.chars.forEach((c,i)=>{B.ft(tl,c.g.position,{x:c.home.x,y:c.home.y},{x:0,y:372},at(27.2)+i*.03,at(27.95)-at(27.38),'expo.in');B.ft(tl,c.g.scale,{x:1,y:1},{x:.02,y:.02},at(27.2)+i*.03,at(27.95)-at(27.38),'expo.in')});
  T.hit(tl,at(26),{ca:.08,zoom:.16,flash:.3});shake.push([at(26),1]);T.to(tl,'dim',.18,0,at(25.6),.3);
  // collapse to a single point, freeze, dark
  tl.set(line.s,{x:0,y:302,len:16,th:16,a:1,...AM,glow:3},at(28));T.hit(tl,at(28),{ca:.13,zoom:.35,flash:.8});shake.push([at(28),1.5]);tl.fromTo(line.s,{len:900,th:6},{len:14,th:14,duration:.35,ease:'expo.out',immediateRender:false},at(28));
  tl.fromTo(line.s,{a:1},{a:0,duration:.12,ease:'none',immediateRender:false},at(29));T.to(tl,'fade',0,1,at(29.0),.15,'none');T.to(tl,'fade',1,0,at(29.75),.9);
};
