// Every frame is a pure function of t (seconds). window.draw(t) paints it. 24 s, frame 720 = frame 0.
import * as T from 'three';
const C=document.getElementById('c'),g=C.getContext('2d'),W=1080,H=1920,LEN=24;
const BG='#080B12',ICE='#EDF4FA',CY='#35D9E8',VI='#8667FF',AM='#FFB547',GR='#93A1B3';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),S=(t,a,b)=>{const x=cl((t-a)/(b-a));return x*x*(3-2*x)};
const io=(t,a,b,f=.18)=>S(t,a,a+f)*(1-S(t,b-f,b));
const A=(a,f)=>{if(a<=.003)return;g.save();g.globalAlpha*=a;f();g.restore()};
function txt(s,x,y,size,{c=ICE,f='SG',w=700,al='center',ls=0}={}){g.font=`${w} ${size}px ${f}`;g.textAlign=al;g.textBaseline='alphabetic';g.letterSpacing=ls+'px';g.fillStyle=c;g.fillText(s,x,y);g.letterSpacing='0px'}
// both lines: exactly the same half length HL (this is what the video promises)
const HL=1.15,CY0=-.5,FIN=.5,ANG=38*Math.PI/180,DEP=.6,XA=-.8,XB=.8;

// ---------- 3D ----------
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H,false);r.outputColorSpace=T.SRGBColorSpace;
const sc=new T.Scene();sc.background=new T.Color(BG);
const cam=new T.PerspectiveCamera(30,W/H,.1,100);
// faint floor grid far below, gives depth when the camera turns
const gc=document.createElement('canvas');gc.width=gc.height=1024;{const x=gc.getContext('2d');x.strokeStyle='rgba(53,217,232,.22)';x.lineWidth=3;
  for(let i=0;i<=16;i++){x.beginPath();x.moveTo(i*64,0);x.lineTo(i*64,1024);x.stroke();x.beginPath();x.moveTo(0,i*64);x.lineTo(1024,i*64);x.stroke()}}
const gt=new T.CanvasTexture(gc);gt.anisotropy=8;gt.colorSpace=T.SRGBColorSpace;
const grid=new T.Mesh(new T.PlaneGeometry(26,26),new T.MeshBasicMaterial({map:gt,transparent:true,opacity:.55,depthWrite:false}));grid.rotation.x=-Math.PI/2;grid.position.y=-3.1;sc.add(grid);
const fog=document.createElement('canvas');fog.width=4;fog.height=256;
// rods
const cyl=new T.CylinderGeometry(1,1,1,20,1,true);
const rodMat=c=>new T.MeshBasicMaterial({color:c,transparent:true});
const glowMat=c=>new T.MeshBasicMaterial({color:c,transparent:true,opacity:.16,blending:T.AdditiveBlending,depthWrite:false});
function Rod(c,rad=.045){const m=new T.Mesh(cyl,rodMat(c)),gl=new T.Mesh(cyl,glowMat(c));sc.add(m);sc.add(gl);
  const up=new T.Vector3(0,1,0);return{m,gl,set(a,b,op=1,col){const d=b.clone().sub(a),L=d.length();for(const[q,k]of[[m,rad],[gl,rad*3.2]]){q.position.copy(a).add(b).multiplyScalar(.5);q.scale.set(k,Math.max(L,1e-4),k);q.quaternion.setFromUnitVectors(up,d.normalize());q.visible=op>.003}
    m.material.opacity=op;gl.material.opacity=.16*op;if(col){m.material.color.set(col);gl.material.color.set(col)}}}}
const V=(x,y,z)=>new T.Vector3(x,y,z);
// figure: k=+1 arrowheads (outside corner, walls go away), k=-1 tails (inside corner, walls come toward you)
function Figure(k,col,wallCol){
  const line=Rod(CY),fins=[0,1,2,3].map(()=>Rod(CY,.04));
  const wc=document.createElement('canvas');wc.width=256;wc.height=512;{const x=wc.getContext('2d');x.fillStyle=wallCol;x.globalAlpha=.55;x.fillRect(0,0,256,512);x.globalAlpha=1;
    x.strokeStyle='rgba(237,244,250,.35)';x.lineWidth=3;for(let i=1;i<6;i++){x.beginPath();x.moveTo(0,i*512/6);x.lineTo(256,i*512/6);x.stroke()}for(let i=1;i<4;i++){x.beginPath();x.moveTo(i*64,0);x.lineTo(i*64,512);x.stroke()}}
  const wt=new T.CanvasTexture(wc);wt.colorSpace=T.SRGBColorSpace;
  const walls=[-1,1].map(s=>{const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(new Float32Array(12),3));
    geo.setAttribute('uv',new T.Float32BufferAttribute([0,1,0,0,1,0,1,1],2));geo.setIndex([0,1,2,0,2,3]);
    const m=new T.Mesh(geo,new T.MeshBasicMaterial({map:wt,transparent:true,side:T.DoubleSide,depthWrite:false}));sc.add(m);return{m,s}});
  const edges=[0,1,2,3].map(()=>Rod(col,.03));
  return{k,line,fins,walls,edges};
}
const FA=Figure(1,AM,'#3a2a10'),FB=Figure(-1,VI,'#221a48');
function placeFig(F,x,{finOut=0,finOp=1,wall=0,wallOp=1}){
  const{k}=F,c=CY0;F.line.set(V(x,c-HL,0),V(x,c+HL,0));
  let i=0;for(const end of[1,-1])for(const s of[-1,1]){
    // end=1 top, -1 bottom. arrowheads: fin points back toward the middle (k=1); tails: away from it (k=-1)
    const tip=V(x,c+end*HL,0),dir=V(s*Math.sin(ANG),-end*k*Math.cos(ANG),-k*DEP/FIN).normalize();
    const off=dir.clone().multiplyScalar(finOut*1.6).add(V(s*finOut*.6,end*finOut*.6,0));
    const a=tip.clone().add(off),b=a.clone().add(V(s*Math.sin(ANG)*FIN,-end*k*Math.cos(ANG)*FIN,-k*DEP));F.fins[i++].set(a,b,finOp*(1-cl(finOut)))}
  // walls grow from the line out along the fins (wall = 0..1)
  F.walls.forEach(({m,s},j)=>{const L=wall*1.4,X=x+s*Math.sin(ANG)*FIN*L,Z=-k*DEP*L,dy=k*Math.cos(ANG)*FIN*L;
    const p=m.geometry.attributes.position;p.setXYZ(0,x,c+HL,0);p.setXYZ(1,x,c-HL,0);p.setXYZ(2,X,c-HL+dy,Z);p.setXYZ(3,X,c+HL-dy,Z);p.needsUpdate=true;
    m.material.opacity=cl(wall*3)*wallOp;m.visible=wall>.002&&wallOp>.002;
    F.edges[j*2].set(V(x,c+HL,0),V(X,c+HL-dy,Z),cl(wall*3)*wallOp);F.edges[j*2+1].set(V(x,c-HL,0),V(X,c-HL+dy,Z),cl(wall*3)*wallOp)});
}
const scr=v=>{const p=v.clone().project(cam);return[(p.x+1)/2*W,(1-p.y)/2*H]};

window.draw=t=>{
  t=((t%LEN)+LEN)%LEN;
  // ----- motion -----
  const meas=S(t,3.3,3.9)*(1-S(t,5.9,6.5));                       // 3.3-6.5: lines side by side
  const sway=.11*Math.sin(2*Math.PI*t*2/LEN)*(1-meas)*(1-S(t,17,17.6)*(1-S(t,22.3,23.4)));
  const orbit=.4*S(t,10.2,12.3)*(1-S(t,16.6,17.6));
  const ang=sway+orbit,D=11.2;
  cam.position.set(Math.sin(ang)*D,.15*Math.sin(2*Math.PI*t/LEN)*(1-meas),Math.cos(ang)*D);cam.lookAt(0,cam.position.y,0);
  const finOut=S(t,3.15,3.75)*(1-S(t,6.05,6.6));
  const xa=XA+meas*(-.32-XA),xb=XB+meas*(.32-XB);
  const wA=S(t,12.3,13.3)*(1-S(t,22.3,23.2)),wB=S(t,14.7,15.7)*(1-S(t,22.3,23.2));
  placeFig(FA,xa,{finOut,wall:wA});placeFig(FB,xb,{finOut,wall:wB});
  r.render(sc,cam);g.globalAlpha=1;g.drawImage(r.domElement,0,0);
  // labels A / B under the lines
  const lab=(1-meas)*(1-S(t,10.2,10.8)*(1-S(t,22.3,23)));
  A(lab,()=>{for(const[x,s,c]of[[xa,'A',ICE],[xb,'B',ICE]]){const[px,py]=scr(V(x,CY0-HL-.55,0));txt(s,px,py+30,78,{c})}});
  // ----- 0-3.2: the question -----
  A(1-S(t,3.0,3.3)+S(t,23.35,23.8),()=>{txt('BRAIN TEST',W/2,250,40,{c:CY,f:'PM',w:500,ls:4});txt('WHICH LINE',W/2,375,112);txt('IS LONGER?',W/2,490,112,{c:CY})});
  A(io(t,1.0,3.25),()=>{txt('A or B? Pick one.',W/2,1840,56,{f:'IN',w:600})});
  // ----- 3.3-6.4: same length -----
  if(meas>.01){const[x1,y1]=scr(V(xa,CY0+HL,0)),[,y2]=scr(V(xa,CY0-HL,0)),[x2]=scr(V(xb,0,0));
    A(S(t,3.9,4.2)*(1-S(t,5.8,6.1)),()=>{g.strokeStyle=AM;g.lineWidth=5;g.setLineDash([18,12]);for(const y of[y1,y2]){g.beginPath();g.moveTo(x1-170,y);g.lineTo(x2+170,y);g.stroke()}g.setLineDash([])})}
  A(io(t,3.5,6.3),()=>{txt('SAME',W/2,375,120,{c:AM});txt('LENGTH.',W/2,490,120,{c:AM})});
  A(io(t,3.6,6.3),()=>{txt("They're the same length. Exactly.",W/2,1840,50,{f:'IN',w:600})});
  // ----- 6.4-10.2: you know, but -----
  A(io(t,6.5,8.9),()=>{txt('YOU KNOW NOW.',W/2,375,96);txt('B STILL LOOKS',W/2,480,96,{c:CY});txt('LONGER.',W/2,585,96,{c:CY})});
  A(io(t,6.5,10.1),()=>{txt(t<8.5?'But B still looks longer.':'Even now that you know. Why?',W/2,1840,50,{f:'IN',w:600})});
  A(io(t,8.9,10.25),()=>{txt('WHY?',W/2,470,190,{c:AM})});
  // ----- 10.2-17: corners -----
  A(io(t,10.3,12.4),()=>{txt('YOUR BRAIN KNOWS',W/2,375,84);txt('THESE SHAPES',W/2,470,84,{c:CY})});
  A(io(t,10.3,12.4),()=>{txt('Your brain knows these shapes.',W/2,1840,46,{f:'IN',w:600})});
  A(io(t,12.45,14.7),()=>{txt('A = CORNER OF',W/2,375,88,{c:AM});txt('A BUILDING',W/2,470,88,{c:AM});txt('close to you',W/2,545,48,{f:'IN',w:600})});
  A(io(t,12.45,14.7),()=>{txt('A is the corner of a building. Close to you.',W/2,1840,46,{f:'IN',w:600})});
  A(io(t,14.75,17.1),()=>{txt('B = CORNER OF',W/2,375,88,{c:VI});txt('A ROOM',W/2,470,88,{c:VI});txt('far away',W/2,545,48,{f:'IN',w:600})});
  A(io(t,14.75,17.1),()=>{txt('B is the corner of a room. Far away.',W/2,1840,44,{f:'IN',w:600})});
  // ----- 17.1-20.2: the big answer -----
  A(io(t,17.15,19.85),()=>{txt('FAR AWAY?',W/2,375,96,{c:VI});txt('YOUR BRAIN',W/2,480,96);txt('STRETCHES IT.',W/2,585,96,{c:CY})});
  A(io(t,17.15,19.85),()=>{txt(t<18.35?'Far things look small,':'so your brain stretches them.',W/2,1840,50,{f:'IN',w:600})});
  { // ghost of B growing: what your brain does
    const k=S(t,17.6,18.8)*(1-S(t,19.5,19.85));if(k>.01){const[bx,ty]=scr(V(xb,CY0+HL,0)),[,by]=scr(V(xb,CY0-HL,0)),e=(by-ty)*.09*k;
      A(.9*k,()=>{g.strokeStyle=VI;g.lineWidth=10;g.setLineDash([16,10]);g.beginPath();g.moveTo(bx+46,ty-e);g.lineTo(bx+46,by+e);g.stroke();g.setLineDash([])})}}
  // ----- 20.2-22.2: honesty -----
  A(io(t,19.85,22.1),()=>{txt("THAT'S THE",W/2,375,92);txt('FAMOUS IDEA.',W/2,480,92,{c:CY})});
  A(io(t,19.85,22.1),()=>{txt('Scientists still argue about it.',W/2,1840,50,{f:'IN',w:600})});
  // ----- 22.2-24: comment, follow, back to the start -----
  A(io(t,22.1,23.45),()=>{txt('Did you pick B?',W/2,390,96);txt('Tell me.',W/2,500,96,{c:AM})});
  A(io(t,22.15,23.55),()=>{txt('Follow for more brain tests',W/2,1840,44,{c:GR,f:'PM',w:500})});
};
await Promise.all(['700 60px SG','600 40px IN','500 40px PM'].map(f=>document.fonts.load(f)));
draw(0);window.ready=true;
if(!navigator.webdriver){const s0=performance.now();(function l(){draw((performance.now()-s0)/1000%LEN);requestAnimationFrame(l)})()}
