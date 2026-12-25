// 00:30-00:41 THE UNCOMFORTABLE QUESTION (quiet)
import {B,Text,C} from '../typography_engine.js';import {T,CY} from '../transitions.js';import {state} from '../chat_ui.js';
export default({tl,at,type,line,rig,px2w,blur})=>{
  const w=px2w(1900,1000),n=.10;const P=(p,d)=>[p.x,p.y+d*.2,p.z+d*.98];
  rig.keys(tl,[[at(29.6),[.03,1.0,.40],[0,.862,-.09],50,.01,'cut'],[at(32.4),[.0,.975,.32],[0,.858,-.09],50,0,'sine.inOut'],[at(35.6),[0,.95,.262],[0,.860,-.09],50,0,'sine.inOut'],[at(36.4),[0,.945,.250],[0,.862,-.09],50,0,'sine.inOut']]);
  tl.fromTo(rig.o,{hand:.4},{hand:.12,duration:2,immediateRender:false},at(34));
  tl.fromTo(state,{solo:0},{solo:1,duration:1.0,ease:'power2.inOut',immediateRender:false},at(36.5));
  // camera travels INTO the two words on the screen
  rig.into={t0:at(36.4),t1:at(38.1)};
  const o=new Text(type,['ONE','THING.'],{size:420,fit:800,y:170,leading:.88,colors:[C.ice,C.amber]}).span(at(37.7),at(40.35));
  o.chars.forEach((c,i)=>{B.ft(tl,c.u.uA,{value:0},{value:1},at(37.8),.7,'power1.inOut');B.ft(tl,c.u.uA,{value:1},{value:0},at(39.8)+i*.02,.45,'power1.in')});B.drift(tl,o,at(37.7),{from:.90,to:1.06,d:at(40.3)-at(37.7)});T.to(tl,'dim',0,.93,at(37.6),.7);T.to(tl,'dim',.93,0,at(39.8),.6);
};
