// 00:41-00:54 THE DECISION
import {B,Text,C} from '../typography_engine.js';import {T,AM} from '../transitions.js';import {pathM,nodes,curve} from '../abstract.js';import {WRITE} from '../cues.js';import * as THREE from 'three';
export default({tl,at,type,line,rig,rigP,flap,pageW,shake,blur,upd})=>{
  const c=pageW(600,700);
  rig.keys(tl,[[at(39.9),[.02,1.08,.42],[.0,.86,-.08],50,0,'cut'],[at(41.2),[.20,1.24,.50],[.31,.76,.10],50,.02,'power2.inOut'],[at(42.4),[.29,1.24,.42],[c.x,.758,c.z],46,0,'sine.inOut'],[at(43.0),[.315,1.075,.245],[c.x,.758,c.z-.035],44,.03,'power2.inOut'],[at(44.9),[.325,1.06,.235],[c.x+.004,.758,c.z-.018],44,.03,'sine.inOut'],[at(47),[.33,1.05,.25],[c.x+.004,.758,c.z+.012],44,.02,'sine.inOut'],[at(48.5),[.33,1.02,.26],[c.x,.758,c.z+.038],44,.0,'sine.inOut'],[at(49.5),[.40,.80,.158],[.52,.757,.115],58,-.05,'expo.in']]);
  tl.fromTo(flap.rotation,{z:0},{z:Math.PI*.985,duration:at(42.45)-at(41.5),ease:'power2.inOut',immediateRender:false},at(41.5));
  T.zoomIn(tl,at(49.05),at(49.5)-at(49.05),.35);blur.push([at(49.1),at(49.9),4]);
  // --- path world: the stroke becomes a road with twelve points
  const O={k:.08};tl.fromTo(O,{k:.07},{k:.62,duration:at(51.8)-at(49.5),ease:'power2.out',immediateRender:false},at(49.5));tl.to(O,{k:1,duration:at(53.4)-at(51.8),ease:'expo.out'},at(51.95));
  rigP.keys(tl,[[at(49.5),[-1.6,.35,4.0],[0,0,1.2],70,-.22],[at(50.4),[-.2,1.25,4.4],[.1,1.25,-2],58,0,'expo.out'],[at(51.8),[.1,1.35,3.4],[0,2.0,-6],56,.02,'sine.inOut'],[at(52.1),[.1,1.5,2.4],[0,2.9,-9],66,0,'expo.out'],[at(53.3),[0,1.7,1.2],[0,3.6,-12],62,0,'sine.out'],[at(54),[0,2.6,-3],[0,4.0,-20],62,0,'power3.in']]);
  upd.push(t=>{if(t<at(49.4)||t>at(54.1))return;pathM.uniforms.k.value=O.k;nodes.forEach((n,i)=>{const q=Math.max(0,Math.min(1,(O.k-n.u)/.06)),s=q<=0?.001:1+1.2*Math.exp(-q*4)*(q<1?1:.0);n.g.visible=q>0;n.s.scale.setScalar(s);const p=((t*1.0+i*.13)%1);n.r.scale.setScalar(q<1?q*2:1+p*.5);n.r.material.opacity=q<1?1-q*.4:.6*(1-p);n.r.lookAt(rigP.cam.position)})});
  const a=new Text(type,['YOU DON’T','NEED A','PERFECT','YEAR.'],{size:215,fit:800,same:true,y:335,leading:.94,color:C.ice}).span(at(49.9),at(52));B.words(tl,a,at(50),{st:.16,d:.5});
  // "PERFECT" is struck through, then thrown away
  const pf=a.lines[2];tl.set(line.s,{...AM,glow:.6,y:pf.chars[0].home.y+335,x:-pf.w/2-20,len:0,th:16,a:1,rot:.02},at(51.0));tl.fromTo(line.s,{len:0,x:-pf.w/2-20},{len:pf.w+40,x:0,duration:.28,ease:'power3.inOut',immediateRender:false},at(51.0));tl.set(line.s,{a:0},at(51.62));B.scatter(tl,a,at(51.45),{d:at(52)-at(51.45),r:1300});blur.push([at(51.6),at(52.2),4]);
  const b=new Text(type,['YOU NEED','A DIFFERENT','FIRST','DAY.'],{size:330,fit:850,y:200,leading:.90,colors:[C.ice,C.ice,C.amber,C.amber]}).span(at(51.7),at(54));B.slam(tl,b,at(52),{from:4.5,d:.26});b.lines.slice(2).forEach(L=>L.chars.forEach(c=>tl.set(c.u.uGlow,{value:.25},0)));T.hit(tl,at(52),{ca:.08,zoom:.18,flash:.45});shake.push([at(52),1]);B.drift(tl,b,at(52.05),{from:1,to:1.045,d:1.4});
  // everything flattens into one horizontal line = the light in the closing laptop
  b.chars.forEach(c=>{B.ft(tl,c.g.scale,{y:1},{y:.004},at(53.5),.45,'expo.in');B.ft(tl,c.g.position,{y:c.home.y},{y:-190+60},at(53.5),.45,'expo.in');B.ft(tl,c.u.uA,{value:1},{value:0},at(53.9),.08,'none')});T.to(tl,'dim',.12,1,at(53.5),.45,'power2.in');T.to(tl,'dim',0,.12,at(51.9),.1);
  tl.set(line.s,{...AM,glow:1,x:0,y:60,rot:0,th:10,len:0,a:1},at(53.7));tl.fromTo(line.s,{len:700},{len:1080,duration:.25,ease:'power3.out',immediateRender:false},at(53.75));
};
