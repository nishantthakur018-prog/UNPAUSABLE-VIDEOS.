// Every frame is a pure function of t (seconds). window.draw(t) paints it. 25 s, frame 750 = frame 0.
import * as T from 'three';import {RoomEnvironment} from './lib/RoomEnvironment.js';
import {BALLS,R,ball,bounces,cyanCount,V0,V1,visitorX} from './sim.js';
const C=document.getElementById('c'),g=C.getContext('2d'),W=1080,H=1920,LEN=25;
const BG='#080B12',ICE='#EDF4FA',CY='#35D9E8',VI='#8667FF',AM='#FFB547',GR='#93A1B3';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),S=(t,a,b)=>{const x=cl((t-a)/(b-a));return x*x*(3-2*x)};
const io=(t,a,b,f=.16)=>S(t,a,a+f)*(1-S(t,b-f,b));
const A=(a,f)=>{if(a<=.003)return;g.save();g.globalAlpha*=a;f();g.restore()};
function txt(s,x,y,size,{c=ICE,f='SG',w=700,al='center',ls=0}={}){g.font=`${w} ${size}px ${f}`;g.textAlign=al;g.textBaseline='alphabetic';g.letterSpacing=ls+'px';g.fillStyle=c;g.fillText(s,x,y);g.letterSpacing='0px'}
function ring(x,y,r,c,w=6,dash){g.strokeStyle=c;g.lineWidth=w;if(dash)g.setLineDash(dash);g.beginPath();g.arc(x,y,r,0,7);g.stroke();g.setLineDash([])}
// sim time: live 0-14, freeze, slow replay of the visitor, freeze on it, then the opening again (s=t-25) so the end joins the start
const REP0=16.1,REP1=20.6,RS0=7.2,RS1=10.1;
const sim=t=>t<14?t:t<REP0?14:t<REP1?RS0+(t-REP0)*(RS1-RS0)/(REP1-REP0):t<23?RS1:t-LEN;

// ---------- 3D room ----------
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H,false);r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.0;r.outputColorSpace=T.SRGBColorSpace;
const sc=new T.Scene();sc.background=new T.Color(BG);sc.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;sc.environmentIntensity=.35;
const cam=new T.PerspectiveCamera(50,W/H,.1,100);cam.position.set(0,2.3,8.6);cam.lookAt(0,1.15,0);
sc.add(new T.HemisphereLight(0x9fb8d8,0x080b12,.6));const key=new T.DirectionalLight(0xffffff,1.6);key.position.set(-3,6,5);sc.add(key);
const rim=new T.DirectionalLight(0x35d9e8,.7);rim.position.set(3,2,-4);sc.add(rim);
const fc=document.createElement('canvas');fc.width=1024;fc.height=576;{const x=fc.getContext('2d');x.fillStyle='#0e1522';x.fillRect(0,0,1024,576);
  x.strokeStyle='rgba(53,217,232,.16)';x.lineWidth=2;for(let i=0;i<=16;i++){x.beginPath();x.moveTo(i*64,0);x.lineTo(i*64,576);x.stroke()}for(let j=0;j<=9;j++){x.beginPath();x.moveTo(0,j*64);x.lineTo(1024,j*64);x.stroke()}
  x.strokeStyle='rgba(53,217,232,.55)';x.lineWidth=6;x.strokeRect(3,3,1018,570)}
const ft=new T.CanvasTexture(fc);ft.colorSpace=T.SRGBColorSpace;ft.anisotropy=8;
const floor=new T.Mesh(new T.PlaneGeometry(4.6,2.6),new T.MeshStandardMaterial({map:ft,roughness:.8}));floor.rotation.x=-Math.PI/2;sc.add(floor);
const wall=new T.Mesh(new T.PlaneGeometry(4.6,2.9),new T.MeshStandardMaterial({color:0x0b111c,roughness:.9}));wall.position.set(0,1.45,-1.3);sc.add(wall);
const edge=new T.Mesh(new T.BoxGeometry(4.6,.02,.02),new T.MeshBasicMaterial({color:0x35d9e8}));edge.position.set(0,.01,-1.3);sc.add(edge);
const shc=document.createElement('canvas');shc.width=shc.height=128;{const x=shc.getContext('2d'),q=x.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(0,0,0,.75)');q.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=q;x.fillRect(0,0,128,128)}
const shTex=new T.CanvasTexture(shc);
const shadow=()=>{const m=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:shTex,transparent:true,depthWrite:false}));m.rotation.x=-Math.PI/2;sc.add(m);return m};
const mat=c=>new T.MeshPhysicalMaterial({color:c,emissive:c,emissiveIntensity:.32,roughness:.28,clearcoat:.6});
const MC=mat(0x35d9e8),MP=mat(0x8667ff),MD=new T.MeshStandardMaterial({color:0x080b12,roughness:.4});
const geo=new T.SphereGeometry(R,48,32);
const balls=BALLS.map(b=>{const m=new T.Mesh(geo,b[0]=='c'?MC:MP);sc.add(m);return{b,m,sh:shadow()}});
// the visitor: a purple penguin made of plain shapes, same purple as the ignored balls
const P=new T.Group(),Pin=new T.Group();P.add(Pin);sc.add(P);const add=(geom,m,x,y,z,sx=1,sy=1,sz=1)=>{const q=new T.Mesh(geom,m);q.position.set(x,y,z);q.scale.set(sx,sy,sz);Pin.add(q);return q};
const sp=new T.SphereGeometry(1,40,28);
add(sp,MP,0,.62,0,.40,.58,.36);add(sp,MP,0,1.28,0,.27,.27,.26);                         // body, head
add(new T.ConeGeometry(.07,.2,20),MP,0,1.24,.29).rotation.x=Math.PI/2;                    // beak
add(sp,MD,-.1,1.35,.22,.035,.045,.03);add(sp,MD,.1,1.35,.22,.035,.045,.03);               // eyes
const fl=add(sp,MP,-.4,.72,0,.07,.3,.14),fr=add(sp,MP,.4,.72,0,.07,.3,.14);fl.rotation.z=-.35;fr.rotation.z=.35;   // flippers
const lf=add(sp,MP,-.14,.04,.12,.12,.04,.17),rf=add(sp,MP,.14,.04,.12,.12,.04,.17);          // feet
const psh=shadow();psh.scale.set(1.3,.8,1);
const VZ=-.65;P.scale.setScalar(.85);
function place(s){
  for(const o of balls){const p=ball(o.b,s);o.m.position.set(p.x,p.y,p.z);const k=1-cl((p.y-R)/2.2);o.sh.position.set(p.x,.004,p.z);o.sh.scale.setScalar(.75*(.6+.4*k));o.sh.material.opacity=.35+.6*k}
  const vx=visitorX(s),on=s>V0-.5&&s<V1+.5;P.visible=on;psh.visible=on;
  if(on){const ph=(s-V0)*7.5;P.position.set(vx,Math.abs(Math.sin(ph))*.04,VZ);P.rotation.y=-Math.PI/2*.55;Pin.rotation.z=.11*Math.sin(ph);
    lf.position.y=.04+.05*Math.max(0,Math.sin(ph));rf.position.y=.04+.05*Math.max(0,-Math.sin(ph));fl.rotation.z=-.35-.25*Math.max(0,Math.sin(ph*2));fr.rotation.z=.35+.25*Math.max(0,Math.sin(ph*2));psh.position.set(vx,.003,VZ)}}
const scr=v=>{const p=v.clone().project(cam);return[(p.x+1)/2*W,(1-p.y)/2*H]};
const cyanHits=BALLS.map((b,i)=>b[0]=='c'?bounces(b,-30,30).map(s=>({s,i})):[]).flat().sort((a,b)=>a.s-b.s);
const ANSWER=cyanCount();

window.draw=t=>{
  t=((t%LEN)+LEN)%LEN;const s=sim(t);place(s);r.render(sc,cam);
  g.globalAlpha=1;g.drawImage(r.domElement,0,0);
  // ---------- 0-5.5 s: the job, and a real demo of how to count ----------
  const op=t<14?1-S(t,5.4,5.7):S(t,24.3,24.7);
  A(op,()=>{txt('ATTENTION TEST',W/2,300,40,{c:CY,f:'PM',w:500,ls:4});txt('COUNT THE',W/2,420,104);txt('CYAN BOUNCES',W/2,530,104,{c:CY});
    txt('Ignore the purple ones.',W/2,620,46,{f:'IN',w:600})});
  if(t<5.7){
    for(const h of cyanHits)if(h.s>0&&h.s<5.5&&t>=h.s&&t<h.s+.5){const p=ball(BALLS[h.i],h.s),[x,y]=scr(new T.Vector3(p.x,0,p.z)),k=(t-h.s)/.5;A(1-k,()=>ring(x,y,30+70*k,CY,7))}
  }
  {const n=t<5.7?cyanHits.filter(h=>h.s>0&&h.s<=t).length:0;A(t<14?1-S(t,5.4,5.7):S(t,24.3,24.7),()=>{txt(String(n),W/2,1560,150,{c:CY});txt('CYAN BOUNCES',W/2,1630,34,{c:GR,f:'PM',w:500,ls:3})})}
  // ---------- 5.5-14 s: you count ----------
  A(io(t,5.5,14.02,.2),()=>{txt('NOW YOU',W/2,420,104);txt('KEEP COUNTING',W/2,530,104,{c:CY});
    const k=cl((14-t)/8.5);g.fillStyle='#1b2433';g.fillRect(240,1580,600,14);g.fillStyle=AM;g.fillRect(240,1580,600*k,14);txt('TIME',W/2,1550,32,{c:GR,f:'PM',w:500,ls:3})});
  // ---------- 14-16.1 s: the count ----------
  A(io(t,14,16.1,.12),()=>{g.fillStyle='rgba(8,11,18,.62)';g.fillRect(0,0,W,H);txt('STOP.',W/2,430,90,{c:AM});txt('HOW MANY?',W/2,540,110);
    A(S(t,15.3,15.45),()=>{txt(String(ANSWER),W/2,1520,220,{c:CY});txt('CYAN BOUNCES',W/2,1610,38,{c:GR,f:'PM',w:500,ls:3})})});
  // ---------- 16.1-23 s: the penguin ----------
  if(t>=REP0&&t<23){const[x,y]=scr(new T.Vector3(P.position.x,.75,VZ)),a=S(t,16.3,16.6);
    A(a,()=>{ring(x,y,190,AM,8,[22,16]);});
    A(io(t,REP0,REP1+.05,.12),()=>{txt('REPLAY  0.6x',70,230,36,{c:AM,f:'PM',w:500,al:'left',ls:3});txt('DID YOU SEE',W/2,420,100);txt('THE PENGUIN?',W/2,530,104,{c:VI})});
    A(io(t,17.7,REP1+.05),()=>{txt('In a famous 1999 study,',W/2,1520,52,{f:'IN',w:600});txt('half the people missed a gorilla.',W/2,1590,52,{f:'IN',w:600})});
    A(S(t,REP1,REP1+.2)*(1-S(t,22.85,23)),()=>{txt('IT WAS PURPLE',W/2,430,106,{c:VI});txt('like the balls you ignored.',W/2,520,54,{f:'IN',w:600});
      for(const o of balls)if(o.b[0]=='p'){const[bx,by]=scr(o.m.position);A(S(t,21.0,21.3),()=>ring(bx,by,46,VI,5))}
      A(S(t,21.7,22),()=>{txt('Missed it? Your brain',W/2,1520,50,{f:'IN',w:600});txt('filtered it out.',W/2,1585,50,{f:'IN',w:600,c:CY})})})}
  // ---------- 23-25 s: comment, follow, back to the start ----------
  A(io(t,23,24.45,.15),()=>{txt('Did you see it?',W/2,430,100);txt('Tell me.',W/2,540,100,{c:AM});
    txt('Try it on a friend.',W/2,1520,52,{f:'IN',w:600});txt('Follow for more brain tests',W/2,1590,40,{c:GR,f:'PM',w:500})});
  txt('Simplified demo, not a lab test',W/2,1860,26,{c:'#4a5668',f:'IN',w:600});
};
await Promise.all(['700 60px SG','600 40px IN','500 40px PM'].map(f=>document.fonts.load(f)));
draw(0);window.ready=true;
if(!navigator.webdriver){const s0=performance.now();(function l(){draw((performance.now()-s0)/1000%LEN);requestAnimationFrame(l)})()}
