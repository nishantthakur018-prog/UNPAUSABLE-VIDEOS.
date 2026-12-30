// 00:54-01:08 THE FIRST ACTION
import {B,Text,C} from '../typography_engine.js';import {T,CY,AM} from '../transitions.js';
export default({tl,at,type,line,rig,lid,door,handle,LI,gap,shake,blur,W6})=>{
  tl.fromTo(line.s,{a:1,th:10},{a:0,th:3,duration:.5,ease:'power2.out',immediateRender:false},at(54));T.to(tl,'dim',1,0,at(54),.35,'power2.out');
  // closing the laptop
  tl.fromTo(lid.rotation,{x:-.22},{x:Math.PI/2,duration:at(55)-at(54.1),ease:'power2.in',immediateRender:false},at(54.1));shake.push([at(55),.35]);T.to(tl,'fade',0,.86,at(54.99),.03,'none');T.to(tl,'fade',.86,0,at(55.7),.7,'power1.inOut');
  rig.keys(tl,[[at(53.95),[.0,1.13,.50],[0,.86,-.06],56,0,'cut'],[at(55),[0,1.09,.47],[0,.79,.0],54,0,'sine.inOut'],
    [at(55.55),[-.10,1.02,.24],[-.262,.79,-.16],40,.0,'cut'],[at(56.4),[-.12,1.0,.20],[-.262,.79,-.16],40,.0,'sine.inOut'],[at(57.4),[-.10,1.03,.27],[-.24,.80,-.16],43,0,'power2.inOut'],
    // stand: lean forward first, then rise, settle
    [at(57.9),[-.02,1.10,.30],[.10,.86,-.30],52,.03,'power2.in'],[at(58.75),[.14,1.66,.66],[.50,1.50,-.8],54,-.05,'power3.inOut'],[at(59.25),[.24,1.61,.76],[2.6,1.25,.25],60,.01,'power2.out'],
    [at(59.6),[.85,1.60,.70],[3.4,1.18,.32],60,.012,'sine.in'],[at(60.1),[1.35,1.60,.58],[3.4,1.14,.30],60,-.012,'none'],[at(60.6),[1.85,1.60,.48],[3.4,1.10,.26],60,.012,'none'],[at(61.2),[2.42,1.58,.42],[3.4,1.02,.50],56,0,'sine.out'],[at(62),[2.56,1.55,.40],[3.4,1.08,.54],54,0,'sine.inOut'],
    [at(63),[2.95,1.60,.34],[6,1.42,.36],64,0,'power2.inOut'],[at(64),[3.75,1.62,.35],[14,1.66,.38],62,.008,'sine.inOut'],[at(66),[5.6,1.62,.38],[20,1.95,.40],58,-.006,'none'],[at(68),[6.5,1.63,.40],[24,2.6,.42],56,0,'sine.out']]);
  tl.fromTo(W6,{walk:0},{walk:1,duration:.4,immediateRender:false},at(58.9));tl.to(W6,{walk:0,duration:.4},at(61.1));tl.to(W6,{walk:.8,duration:.4},at(62.7));tl.to(W6,{walk:0,duration:.8},at(65.4));
  // door
  tl.fromTo(handle.rotation,{x:0},{x:.62,duration:.3,ease:'power2.inOut',immediateRender:false},at(61.55));tl.to(handle.rotation,{x:0,duration:.4,ease:'back.out(3)'},at(62.35));
  tl.fromTo(door.rotation,{y:0},{y:1.95,duration:at(63.4)-at(61.95),ease:'power2.out',immediateRender:false},at(61.92));
  T.hit(tl,at(62),{ca:.03,zoom:0,bloom:1.0});tl.fromTo('#nil',{},{duration:.01},0);
  T.to(tl,'warm',0,1,at(61.9),1.6);T.to(tl,'bk',1,.35,at(62.4),1);T.to(tl,'vig',.55,.25,at(62),1.6);
  // type
  const y=new Text(type,['YOU CAN’T','CHANGE','YESTERDAY.'],{size:190,fit:780,y:330,leading:.95,color:C.ice}).span(at(59),at(61.6));B.slideLines(tl,y,at(59),{d:.6,st:.10});T.to(tl,'dim',0,.30,at(59),.4);T.to(tl,'dim',.30,0,at(61.1),.4);
  y.lines[2].chars.forEach((c,i)=>{B.ft(tl,c.u.uFrag,{value:.0001},{value:.9},at(60.6)+i*.03,.9,'power1.in');B.ft(tl,c.u.uA,{value:1},{value:0},at(60.95)+i*.03,.45,'none')});y.lines.slice(0,2).forEach(L=>L.chars.forEach((c,i)=>B.ft(tl,c.u.uA,{value:1},{value:0},at(61.0)+i*.02,.35,'none')));blur.push([at(59),at(59.4),3]);
  const m=new Text(type,['BUT YOU CAN','CHANGE'],{size:170,fit:760,same:true,y:520,leading:.95,color:C.mid}).span(at(63.9),at(66)),m2=new Text(type,['TOMORROW.'],{size:190,fit:850,y:270,color:C.mid}).span(at(64.4),at(66));B.mask(tl,m,at(64),{d:.6});B.assemble(tl,m2,at(64.5),{d:.6,from:1.0});B.maskOut(tl,m,at(65.6),{d:.35,st:.008});B.maskOut(tl,m2,at(65.6),{d:.35,st:.008});
  const s=new Text(type,['START','NOW.'],{size:470,fit:860,y:350,leading:.86,depth:70,side:'#8a2c10',color:C.mid}).span(at(65.7),at(68.05));s.lines[1].chars.forEach(c=>B.ft(tl,c.g.position,{z:3200},{z:0},at(66.72),.28,'expo.in'));s.lines[1].chars.forEach(c=>{tl.set(c.u.uA,{value:0},0);tl.set(c.u.uA,{value:1},at(66.72))});s.lines[0].chars.forEach(c=>B.ft(tl,c.g.position,{z:3200},{z:0},at(65.74),at(66)-at(65.74),'expo.in'));
  T.hit(tl,at(66),{ca:.05,zoom:.14,flash:.25});T.hit(tl,at(67),{ca:.06,zoom:.18,flash:.35});shake.push([at(66),.7],[at(67),1]);B.ft(tl,s.g.rotation,{y:-.30},{y:.16},at(65.9),2.0,'sine.inOut');blur.push([at(65.6),at(66.1),4],[at(66.7),at(67.1),4]);B.explode(tl,s,at(67.7),{to:7,d:.35});blur.push([at(67.7),at(68.1),4]);
};
