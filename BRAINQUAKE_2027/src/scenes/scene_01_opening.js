// 00:00-00:07 THE LAST NIGHT
import {B,Text,C} from '../typography_engine.js';import {T,CY} from '../transitions.js';import {fx} from '../visual_effects.js';
export default({tl,at,type,line,rig,shake,blur})=>{
  // cursor (the first form of THE LINE) and a tiny clock on frame 0
  tl.set(line.s,{x:-262,y:150,len:15,th:118,a:1,...CY,glow:.5},0);
  const d=new Text(type,['31 DEC 2026'],{font:'mono',size:88,color:C.ice,y:150,x:22,track:-.03}).span(0,at(.98));d.chars.forEach((c,i)=>{tl.set(c.u.uA,{value:i<6?1:0},0);if(i>=6)tl.set(c.u.uA,{value:1},at(.12+(i-6)*.13))});
  const cx=d.chars.map(c=>c.home.x+22+34);cx.forEach((x,i)=>{if(i>=5)tl.set(line.s,{x},i<6?0.001:at(.12+(i-6)*.13))});
  tl.set(line.s,{a:0},at(.98));
  T.hit(tl,at(1),{ca:.03,zoom:.06,flash:.25});
  rig.keys(tl,[[0,[.24,1.22,1.12],[.0,.88,-.05],44],[at(1),[.22,1.20,1.05],[0,.88,-.06],44,0,'sine.in'],[at(4),[.05,1.04,.62],[0,.875,-.08],48,0,'power3.out'],[at(6.4),[.02,1.0,.50],[0,.872,-.08],50,0,'sine.inOut'],[at(7.3),[0,.985,.345],[0,.862,-.09],50,0,'power4.inOut']]);
  const y=new Text(type,['ANOTHER','YEAR.'],{size:330,fit:860,y:170,leading:.9,colors:[C.ice,C.cyan]}).span(at(1.7),at(3.95));
  B.slam(tl,y,at(2),{from:7,d:.27});T.hit(tl,at(2),{ca:.09,zoom:.2,flash:.35});shake.push([at(2),1]);T.to(tl,'dim',0,.9,at(1.85),.15);B.track(tl,y,at(2.05),{from:0,to:.05,d:.95});B.shatter(tl,y,at(3),{d:.9,to:1.5});T.glitch(tl,at(2.9),.3,.7);blur.push([at(1.7),at(2.12),6],[at(3),at(3.5),3]);
  const w=new Text(type,['WHAT DID','I DO','WITH IT?'],{size:300,fit:840,y:170,leading:.92,same:true,colors:[C.ice,C.ice,C.amber]}).span(at(3.5),at(6.9));
  B.slam(tl,{g:w.g,chars:w.chars},at(4),{from:.12,d:.42,ease:'expo.in'});T.hit(tl,at(4),{ca:.07,zoom:.14});shake.push([at(4),.7]);B.track(tl,w,at(4.02),{from:0,to:.035,d:2.2});B.maskOut(tl,w,at(6.1),{d:.45,st:.012});blur.push([at(3.6),at(4.1),5],[at(6.4),at(7.1),4]);T.to(tl,'dim',.9,0,at(6.35),.5);
};
