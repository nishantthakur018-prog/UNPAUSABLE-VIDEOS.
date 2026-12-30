// 01:08-01:15 FINAL QUESTION
import {B,Text,C} from '../typography_engine.js';import {T,MI,CY,AM} from '../transitions.js';import * as THREE from 'three';
export default({tl,at,type,line,rig,shake,blur,logo})=>{
  rig.keys(tl,[[at(68),[6.5,1.63,.40],[24,2.6,.42],56],[at(70.6),[8.0,1.75,.42],[26,3.4,.45],50,0,'sine.inOut'],[at(75),[8.4,1.8,.42],[26,3.6,.45],49,0,'none']]);
  // the horizon line travels across, the sentence rises out of it
  tl.set(line.s,{...MI,glow:0,th:14,rot:0,y:40,x:-1100,len:0,a:1},at(68));tl.fromTo(line.s,{x:-1100,len:900},{x:0,len:800,duration:.55,ease:'expo.out',immediateRender:false},at(68));
  const a=new Text(type,['DON’T WASTE','2027 WAITING','TO START.'],{size:180,fit:800,y:330,leading:.98,color:C.mid}).span(at(68.2),at(70.7));B.mask(tl,a,at(68.35),{d:.6,st:.014});B.maskOut(tl,a,at(70.2),{d:.35,st:.006,dir:'down'});
  T.to(tl,'dim',0,.955,at(70.35),.45);T.to(tl,'bk',.35,1,at(70.4),.5);T.to(tl,'vig',.25,.5,at(70.4),.5);T.to(tl,'warm',1,0,at(70.4),.5);
  // the line turns cold-to-amber and becomes the empty blank for the viewer's own answer
  tl.to(line.s,{...AM,glow:.5,y:-250,len:760,th:10,duration:.5,ease:'power3.inOut'},at(70.4));
  const q=new Text(type,['WHAT IS','ONE THING','YOU WILL CHANGE','IN 2027?'],{size:158,fit:800,y:250,leading:1.02,colors:[C.ice,C.amber,C.ice,C.ice]}).span(at(70.5),at(73));B.words(tl,q,at(70.6),{st:.09,d:.45});B.fade(tl,q,at(72.75),{d:.2});
  const cur=new Text(type,['|'],{font:'mono',size:110,color:C.cyan,x:-350,y:-190}).span(at(71.4),at(73));tl.set(cur.chars[0].u.uA,{value:1},at(71.4));for(const x of[71.75,72.25,72.75])tl.set(cur.chars[0].u.uA,{value:0},at(x));for(const x of[72,72.5])tl.set(cur.chars[0].u.uA,{value:1},at(x));
  const w=new Text(type,['WRITE IT BELOW. ↓'].map(s=>s.replace(' ↓','')),{font:'mono',size:66,color:C.ice,y:-345}).span(at(71.4),at(73));B.type(tl,w,at(71.5),{st:.035});B.fade(tl,w,at(72.75),{d:.2});
  tl.fromTo(line.s,{a:1},{a:0,duration:.2,immediateRender:false},at(72.75));
  // brand
  T.to(tl,'dim',.955,1,at(72.7),.25);T.hit(tl,at(73),{ca:.09,zoom:.2,flash:.7,bloom:1});shake.push([at(73),1]);T.to(tl,'vig',.5,0,at(72.7),.2);
  logo.win=[at(73),1e9];tl.fromTo(logo.s,{k:1.35},{k:1,duration:.7,ease:'expo.out',immediateRender:false},at(73));tl.to(logo.s,{k:1.03,duration:1.4,ease:'none'},at(73.7));tl.fromTo(logo.s,{wa:0},{wa:1,duration:.3,immediateRender:false},at(73.25));
  const g=new Text(type,['QUESTION WHAT YOU','THINK YOU KNOW.'],{size:60,fit:700,same:true,y:-420,leading:1.2,color:C.ice,track:.02}).span(at(73.5),1e9);B.words(tl,g,at(73.55),{st:.07,d:.4,dy:30});
};
