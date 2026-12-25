import * as THREE from 'three';
import {at,CHAT,rnd,STEPS,WRITE} from './cues.js';import {DUR} from './beat_map.js';import {Rig} from './camera_engine.js';import {Post,fx} from './visual_effects.js';import {showTexts} from './typography_engine.js';import {Line} from './transitions.js';import {drawUI,state,fontsReady,uiCanvas,layout} from './chat_ui.js';import * as RM from './room.js';import {A,P,redrawPages,hoursM} from './abstract.js';import {POSE,mix,GRIP} from './hand.js';import {build} from './master_timeline.js';
const W=1080,H=1920,canvas=document.getElementById('film');const r=new THREE.WebGLRenderer({canvas,antialias:false,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});const Q=+(new URLSearchParams(location.search).get('q')||1);r.setPixelRatio(1);r.setSize(Math.round(W*Q),Math.round(H*Q),false);r.autoClear=false;r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFShadowMap;
const post=new Post(r,Math.round(W*Q),Math.round(H*Q));
const type=new THREE.Scene(),TC=new THREE.PerspectiveCamera(2*Math.atan(960/2400)*180/Math.PI,9/16,10,9000);TC.position.z=2400;const line=new Line(type);
const rig=new Rig(),rigA=new Rig(),rigP=new Rig();rigA.o.hand=0;rigP.o.hand=.0;
const shake=[],blur=[],upd=[],frag={k:0},W6={walk:0};
// the chat window broken into layers (scene 3)
const layers=[];{const t=new THREE.CanvasTexture(uiCanvas);t.colorSpace=THREE.SRGBColorSpace;const defs=[[560,96,2640,360],[560,456,2640,330],[560,786,2640,330],[560,1116,2640,330],[560,1446,2640,180],[760,1630,1680,260],[0,0,560,2000]];defs.forEach(([x,y,w,h],i)=>{const g=new THREE.PlaneGeometry(w/3200*RM.SW,h/2000*RM.SH),u=g.attributes.uv;for(let k=0;k<4;k++){u.setX(k,(x+u.getX(k)*w)/3200);u.setY(k,1-(y+(1-u.getY(k))*h)/2000)}const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({map:RM.screenM.map,side:THREE.DoubleSide,transparent:true}));const h0=new THREE.Vector3(((x+w/2)/3200-.5)*RM.SW,RM.SY+(.5-(y+h/2)/2000)*RM.SH,.004);RM.lid.add(m);layers.push({m,h0,i})})}
// brand card
const logo={win:[1e9,1e9],s:{k:1,wa:0}};const mk=(id,w,y)=>{const im=document.getElementById(id),t=new THREE.Texture(im);t.colorSpace=THREE.SRGBColorSpace;const m=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({map:t,transparent:true,blending:THREE.AdditiveBlending,depthTest:false}));m.position.y=y;m.userData.w=w;m.visible=false;type.add(m);return{m,t,im}};const lg=mk('logo',760,330),wm=mk('wordmark',900,-180);
const ctx={at,type,line,rig,rigA,rigP,shake,blur,upd,frag,W6,logo,px2w:RM.px2w,pageW:RM.pageW,flap:RM.flap,lid:RM.lid,door:RM.door,handle:RM.handle,LI:RM.LI,gap:RM.gap};
RM.lid.rotation.x=-.22;const M=build(ctx);
const keys=CHAT.flatMap((m,j)=>(m.keys||[]).map((t,i)=>{const ch=m.text[i].toLowerCase(),k='qwertasdfgzxcvb'.includes(ch);return{t,sp:ch===' ',left:ch===' '?i%2:k,f:ch===' '?0:1+Math.floor(rnd(i*5+j*13)*3.99),x:(rnd(i*3+j)-.5),z:(rnd(i*7+j)-.5)}}).concat(m.keys?[{t:m.t-.02,left:false,f:4,x:1.3,z:0}]:[]));
const ss=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)},lp=(a,b,k)=>a+(b-a)*k;const v3=new THREE.Vector3(),v4=new THREE.Vector3(),q1=new THREE.Quaternion();
const arm=(h,rx,dy,back,roll)=>{const c=rig.cam;v4.set(rx,0,back).applyQuaternion(q1.setFromAxisAngle(new THREE.Vector3(0,1,0),Math.atan2(rig.s.x-rig.s.lx,rig.s.z-rig.s.lz)));v4.add(c.position);v4.y=c.position.y+dy;h.g.quaternion.setFromRotationMatrix(new THREE.Matrix4().lookAt(v4,h.g.position,new THREE.Vector3(0,1,0)));h.g.rotateZ(roll)};
const rimC=(h,c,k)=>{h.mat.userData.rim.value.set(c);h.mat.userData.k.value=k};
function typing(t,on){for(const [h,left] of [[RM.L,true],[RM.R,false]]){const add=[0,0,0,0,0];let dy=0,dx=0,dz=0,w=0;for(const k of keys){if(!!k.left!==left)continue;const d=t-k.t;if(d<-.6||d>.7)continue;const p=d<0?Math.exp(-Math.pow(d/.045,2)):Math.exp(-Math.pow(d/.075,2));add[k.f]+=.42*p;add.forEach((_,f)=>{if(f!==k.f)add[f]-=.10*p});dy-=.0035*p;const g=Math.exp(-Math.pow(d/.16,2));dx+=k.x*g;dz+=k.z*g;w+=g}
    w=Math.max(1,w);const s=left?-1:1,rest=1-on;h.g.position.set(s*.080+dx/w*.016,.802+dy-rest*.004,.165+dz/w*.012+rest*.018);h.g.rotation.set(.06,s*.20,-s*.10);h.pose(POSE.type,add)}}
function world(t){const {LI,R,L,pen}=RM;const b=(x)=>at(x);state.mode=t<b(1)?'off':t<b(7)?'lock':'chat';state.clock=t<b(7)?'23:41':t<b(18)?'23:44':t<b(30)?'23:49':'23:56';state.hide=false;state.lk=1-ss(b(1.85),b(1.97),t)*(1-ss(b(6.4),b(6.8),t));state.gone=ss(b(37.65),b(38.0),t)*(1-ss(b(50),b(50.1),t));
  drawUI(t);const mor=t>=b(55.3);RM.drawClock(mor?(t<b(56.5)?'05:59':'06:00'):t<b(7)?'23:41':'23:56',mor?'FRI 01 JAN 2027':'THU 31 DEC 2026',mor&&t>=b(56.5)?1:0);
  const on=t<b(1)?0:1,closed=ss(-.22,1.5,RM.lid.rotation.x),fl=t>=b(1)&&t<b(1.25)?(.4+.6*rnd(Math.floor(t*30))):1;RM.screenM.color.setScalar((t<b(7)?1.0:1.0)*fl*(state.mode==='chat'?1.25:1.1));
  LI.scr.intensity=on*fl*(1-closed)*.40;RM.lid.updateWorldMatrix(true,false);LI.scr.position.set(0,.115,.13).applyMatrix4(RM.lid.matrixWorld);RM.laptop.userData.glow.color.set('#1d5a73').multiplyScalar(on*(1-closed)*.9+.02);RM.laptop.userData.glow.visible=true;
  const lm=ss(b(40.1),b(40.9),t)*(t<b(55.2)?1:0);LI.lamp.intensity=.42*lm;LI.lamp.castShadow=lm>0&&t<b(50);
  const dawn=ss(b(55.5),b(62),t);LI.win.intensity=lp(.22,2.2,dawn);LI.win.color.setRGB(lp(.10,.42,dawn),lp(.2,.46,dawn),lp(.65,.72,dawn));LI.hemi.intensity=lp(.30,11,dawn)+(t<b(1)?-.12:0);RM.city.material.color.setRGB(lp(.75,1.3,dawn),lp(.8,1.0,dawn),lp(1,1.5,dawn));
  const open=RM.door.rotation.y/1.95;LI.sun.intensity=t<b(61.9)?0:lp(0,4.2,ss(.02,.5,open));LI.door.intensity=(t>b(55.5)&&t<b(61.95)?.10*ss(b(56),b(60),t):ss(0,.35,open)*2.2)*(t<b(64)?1:0);LI.sun.castShadow=t>b(61.8)&&t<b(64.5);RM.gap.visible=t>b(55.4)&&t<b(63);RM.gap.userData.m.opacity=ss(b(56),b(60),t)*(1-ss(.03,.25,RM.door.rotation.y));RM.out.visible=t>b(61.8);RM.skyM.uniforms.k.value=lp(1.25,1,ss(b(62),b(64),t));
  // hands
  const ty=(t>=b(7)&&t<b(18.2))||(t>=b(29.5)&&t<b(36.4));R.g.visible=L.g.visible=false;R.in.position.set(0,0,0);R.in.rotation.set(0,0,0);pen.visible=t>b(39);
  if(ty){R.g.visible=L.g.visible=true;const up=ss(b(7),b(7.6),t);let a=0;for(const k of keys){const d=Math.abs(t-k.t);if(d<.7)a=Math.max(a,1-ss(.25,.7,d))}typing(t,Math.max(a,.0));for(const h of[R,L]){h.g.position.z+=(1-up)*.14;h.g.position.y-=(1-up)*.05;if(t>b(17.7)&&t<b(20)){h.g.position.z+=.05*ss(b(17.7),b(18.2),t)}}rimC(R,'#35D9E8',.5);rimC(L,'#35D9E8',.5)}
  // notebook: open, then write
  const tip=RM.drawPage(t);
  if(t>=b(40.6)&&t<b(50)){R.g.visible=true;rimC(R,'#FFB547',.35);const wr=ss(b(42.35),b(42.85),t);
    const e=RM.flap.rotation.z;v3.set(.150*Math.cos(e),.150*Math.sin(e)+.012,.075);RM.flap.localToWorld(v4.set(0,0,0));v3.applyQuaternion(RM.book.quaternion).add(v4);const reach=ss(b(40.6),b(41.45),t),away=ss(b(42.15),b(42.5),t);
    const o={x:lp(.56,v3.x+.075+away*.25,reach),y:lp(.86,v3.y+.022,reach)+.05*Math.sin(Math.PI*reach),z:lp(.55,v3.z+.140+away*.05,reach)};
    const tw=RM.pageW(tip[0],tip[1],tip[2]*.012);const sway=Math.sin(tip[0]*.012)*.0015;const E=new THREE.Euler(.10,.62,-.80,'YXZ');q1.setFromEuler(E);const off=GRIP.tip.clone().applyQuaternion(q1);const wp={x:tw.x-off.x,y:tw.y-off.y+sway*.3,z:tw.z-off.z};const pdw=GRIP.dir.clone().applyQuaternion(q1);
    const k=Math.max(wr,0);R.g.position.set(lp(o.x,wp.x,k),lp(o.y,wp.y,k)+.05*Math.sin(Math.PI*k),lp(o.z,wp.z,k));R.g.quaternion.setFromEuler(new THREE.Euler(.05,.25,-.25,'YXZ')).slerp(q1,k);R.pose(mix(mix(POSE.relax,POSE.hook,reach*.45),POSE.grip,k));
    pen.position.copy(tw);const pd=v3.copy(pdw);if(k<1){pen.position.lerp(v4.set(.45,.758,.10),1-k);pd.lerp(v4.set(.1,.02,-1),1-k).normalize()}pen.quaternion.setFromUnitVectors(v4.set(0,1,0),pd)}
  else{pen.position.set(.45,.758,.10);pen.quaternion.setFromUnitVectors(v4.set(0,1,0),v3.set(.1,.02,-1).normalize())}
  // closing the lid
  if(t>=b(53.9)&&t<b(55.6)){R.g.visible=true;rimC(R,'#35D9E8',.5);v3.set(.085,.229,-.004);RM.lid.localToWorld(v3);const a=RM.lid.rotation.x;R.g.position.set(v3.x+.05,v3.y+.030+.012*Math.sin(Math.max(0,a)),v3.z+.145);arm(R,.30,-.30,.10,-.10);R.pose(mix(POSE.hook,POSE.flat,.25+.55*closed))}
  // the handle
  if(t>=b(60.6)&&t<b(63.1)){R.g.visible=true;rimC(R,t<b(62)?'#6f8fe0':'#FFB547',.6);v3.set(-.055,0,-.05);RM.handle.localToWorld(v3);const k=ss(b(60.7),b(61.5),t),rl=ss(b(62.1),b(62.6),t);const g=ss(b(61.3),b(61.55),t);R.g.position.set(v3.x-.085-(1-k)*.34-rl*.30,v3.y+.034-(1-k)*.34-rl*.25,v3.z+.015+(1-k)*.20+rl*.12);arm(R,.24,-.34,.05,-.25);R.pose(mix(POSE.flat,POSE.hook,g*(1-rl)*.92))}
  // chat window in layers
  const fk=frag.k;for(const {m,h0,i} of layers){m.visible=t>=b(20.95)&&t<b(21.76);if(m.visible){const e=Math.max(0,fk*1.25-i*.035),z=e*e;m.position.set(h0.x*(1+z*1.4)+(rnd(i)-.5)*.05*z,h0.y+(h0.y-RM.SY)*z*1.6,h0.z+z*(.05+rnd(i+3)*.26));m.rotation.set((rnd(i+5)-.5)*2.2*z,(rnd(i+7)-.5)*2.4*z,(rnd(i+9)-.5)*1.2*z)}}
  RM.screen.visible=!(t>=b(20.95)&&t<b(21.76));
}
function step(t){M.time(t,false);rig.apply(t,0);world(t);for(const f of upd)f(t);showTexts(t);
  let sk=0;for(const [a,g] of shake)if(t>=a&&t<a+.7)sk+=g*Math.exp(-(t-a)*7);
  if(rig.into&&t>=rig.into.t0&&t<at(39.9)){const w=RM.px2w(state.word?.x??1900,state.word?.y??1000),k=ss(rig.into.t0,rig.into.t1,t),n=v3.set(0,.215,.977),d=.075,s=rig.s;const e=k*k*(1.6-.6*k);s.x=lp(s.x,w.x,e);s.y=lp(s.y,w.y+n.y*d,e);s.z=lp(s.z,w.z+n.z*d,e);s.lx=lp(s.lx,w.x,ss(0,.7,k));s.ly=lp(s.ly,w.y,ss(0,.7,k));s.lz=lp(s.lz,w.z,ss(0,.7,k))}
  // footsteps: one drop per step, side sway every two
  rig.apply(t,sk*.12);if(W6.walk>0){const p=(t-STEPS[0])/.5;const f=t<at(62)?1:.667;const c=rig.cam,ph=((t-(t<at(62)?STEPS[0]:STEPS[5]))/(t<at(62)?.5:.75));c.position.y+=W6.walk*(-.018*Math.cos(ph*2*Math.PI));c.position.z+=W6.walk*.016*Math.sin(ph*Math.PI);c.rotateZ(W6.walk*.008*Math.sin(ph*Math.PI))}
  rigA.apply(t,sk);rigP.apply(t,sk*.5);type.position.set(sk*14*Math.sin(t*67),sk*18*Math.sin(t*83+1),0);line.apply(t<at(.98)?1:1);
  for(const {m,im} of[lg,wm]){m.visible=t>=logo.win[0];const w=m.userData.w*logo.s.k;m.scale.set(w,w*(im.naturalHeight||1)/(im.naturalWidth||1),1)}wm.m.material.opacity=logo.s.wa;
}
const pick=t=>t>=at(21.75)&&t<at(29.5)?[A,rigA.cam]:t>=at(49.5)&&t<at(53.95)?[P,rigP.cam]:t>=at(72.95)?[null,null]:[RM.W,rig.cam];
export function draw(t){t=Math.max(0,Math.min(DUR-1/60,t));let n=1;for(const [a,b,k] of blur)if(t>=a&&t<b)n=Math.max(n,k);if(Q<1)n=Math.min(n,2);const sh=.55/30;post.begin();for(let i=0;i<n;i++){const s=n>1?t+((i+.5)/n-.5)*sh:t;step(Math.max(0,s));const [sc,cam]=pick(s);post.sub(sc,cam,type,TC,1/n)}post.end(t)}
hoursM.uniforms.ps.value=Q;window.__draw=draw;window.__DUR=DUR;
let cur=0;window.__hf=window.__hf||{};window.__hf.buildReady=window.__hf.buildReady||{};
const ready=(async()=>{await Promise.all(['500 60px BQInter','700 60px BQGrotesk','500 60px BQMono'].map(f=>document.fonts.load(f)));await Promise.all([lg,wm].map(async q=>{await q.im.decode();q.t.needsUpdate=true}));fontsReady();RM.clockReset();redrawPages();draw(cur)})();
window.__hf.buildReady.film=ready;window.__ready=ready;
window.addEventListener('hf-seek',e=>{cur=e.detail.time;draw(cur)});

