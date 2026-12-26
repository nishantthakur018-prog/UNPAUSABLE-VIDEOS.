// 52 s, 30 fps. Every frame depends only on t. 3D frames come from tools/scene.py through /frames/NNNN.jpg
const C=document.getElementById('c'),g=C.getContext('2d'),W=1080,H=1920,BG='#080B12',ICE='#EDF4FA',CY='#35D9E8',VI='#8667FF',AM='#FFB547';
const CX=150,DX=930,Y=700,R=44;                       // the experiment. Same measured layout as before (../tools/geometry.py). Never animated from 0 to 20.5 s
const D0=20.55,DE=21.55,FILL=43.25;                   // dot becomes the light on the eye; brain opens into the picture
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),S=(t,a,b)=>{const x=cl((t-a)/(b-a));return x*x*x*(x*(6*x-15)+10)},mix=(a,b,k)=>a+(b-a)*k,io=(t,a,b,f=.2)=>S(t,a,a+f)*(1-S(t,b-f,b));
const A=(a,f)=>{if(a<=.004)return;g.save();g.globalAlpha*=a;f();g.restore()};
const [vo,track]=await Promise.all(['vo.json','track.json'].map(f=>fetch('/data/'+f).then(r=>r.json())));
const step=+(await fetch('/step').then(r=>r.text()));
await Promise.all(['70px SG','50px IN','30px PM'].map(f=>document.fonts.load(f)));
function txt(s,x,y,z,{c=ICE,f='SG',al='left',ls=0,sh=0}={}){g.font=`${z}px ${f}`;g.textAlign=al;g.letterSpacing=ls+'px';if(sh){g.shadowColor='rgba(0,0,0,.85)';g.shadowBlur=sh;g.shadowOffsetY=3}g.fillStyle=c;g.fillText(s,x,y);g.shadowColor='transparent';g.letterSpacing='0px'}
const title=(a,b,y,k,z=84)=>A(k,()=>{txt(a,W/2,y,z,{al:'center',sh:18});b&&txt(b,W/2,y+z*1.06,z,{al:'center',c:AM,sh:18})});
function cross(x=CX,y=Y){g.strokeStyle=ICE;g.lineWidth=17;g.beginPath();g.moveTo(x-48,y);g.lineTo(x+48,y);g.moveTo(x,y-48);g.lineTo(x,y+48);g.stroke()}
function dot(x=DX,y=Y,r=R){g.fillStyle=ICE;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
function eyeIcon(x,y,w,open,c){const h=w*.33*open,low=(1-open)*w*.12;g.strokeStyle=c;g.lineWidth=9;g.lineCap='round';g.save();g.beginPath();g.moveTo(x-w/2,y);g.quadraticCurveTo(x,y-h*2,x+w/2,y);g.quadraticCurveTo(x,y+h*2,x-w/2,y);g.clip();g.fillStyle=c;g.beginPath();g.arc(x,y,w*.17,0,7);g.fill();g.restore();
  for(const s of[-1,1]){g.beginPath();g.moveTo(x-w/2,y);g.quadraticCurveTo(x,y+s*h*2+low*2,x+w/2,y);g.stroke()}A(1-open,()=>{for(const k of[-.28,0,.28]){g.beginPath();g.moveTo(x+k*w,y+low+4);g.lineTo(x+k*w*1.25,y+low+24);g.stroke()}});g.lineCap='butt'}
// label like in episodes 1-4: small mono capitals, coloured underline, thin line to the thing itself
function label(s,key,t,k,dx,dy,c=CY,sub){A(k,()=>{const p=track[Math.round(t*30)][key],x=p[0]+dx,y=p[1]+dy,al=dx<0?'right':'left';g.font='34px PM';const w=g.measureText(s).width,m=dx<0?-1:1,e=k<1?k:1;
  g.strokeStyle=c;g.lineWidth=4;g.shadowColor='rgba(0,0,0,.8)';g.shadowBlur=8;g.beginPath();g.moveTo(p[0],p[1]);g.lineTo(x,y+14);g.lineTo(x+m*w*e,y+14);g.stroke();g.shadowColor='transparent';g.fillStyle=c;g.beginPath();g.arc(p[0],p[1],8,0,7);g.fill();txt(s,x,y,34,{f:'PM',al,sh:10});sub&&txt(sub,x,y+52,27,{f:'PM',al,sh:10,c:'#C6D2DE'})})}
// captions: word by word, important word in amber
const CAP=[];for(const l of vo){const w=l.text.split(' ').filter(Boolean);let on=false;const it=w.map(q=>{const st=q.startsWith('*');if(st)on=true;const o={s:q.replaceAll('*',''),am:on};if(q.endsWith('*'))on=false;return o});const n=it.reduce((a,b)=>a+b.s.length+1.5,0);let u=0;for(const q of it){q.t=l.t+l.d*u/n;u+=q.s.length+1.5}
  const big=it.reduce((a,b)=>a+b.s.length+1,0),lim=big/Math.ceil(big/34)+5;let ch=[],len=0;const push=e=>{if(ch.length)CAP.push({w:ch,a:ch[0].t,b:e});ch=[];len=0};for(const q of it){if(len+q.s.length>lim)push(q.t-.02);ch.push(q);len+=q.s.length+1}push(l.t+l.d+.35)}
for(let i=0;i<CAP.length-1;i++)CAP[i].b=Math.min(CAP[i].b,CAP[i+1].a-.02);
function captions(t,y=1470){for(const c of CAP){if(t<c.a-.08||t>c.b)continue;g.font='58px IN';const sp=g.measureText(' ').width,L=[[]];let w=0;const tot=c.w.reduce((a,q)=>a+g.measureText(q.s).width+sp,0),lim=tot>860?Math.max(tot/2+90,420):900;for(const q of c.w){const m=g.measureText(q.s).width;if(w+m>lim){L.push([]);w=0}L.at(-1).push([q,m]);w+=m+sp}
  A(S(t,c.a-.08,c.a+.05)*(1-S(t,c.b-.12,c.b)),()=>L.forEach((l,i)=>{let x=W/2-(l.reduce((a,q)=>a+q[1]+sp,-sp))/2;for(const[q,m]of l){A(mix(.32,1,S(t,q.t-.06,q.t+.08)),()=>txt(q.s,x,y+i*70,58,{f:'IN',c:q.am?AM:ICE,sh:14}));x+=m+sp}}))}}
const note=(s,k)=>A(k*.75,()=>txt(s,W/2,1655,24,{f:'PM',al:'center',ls:2,c:'#AEBBC9',sh:8}));
// 3D picture with a light film finish: soft glow, dark corners, grain
const gr=document.createElement('canvas');gr.width=gr.height=512;{const x=gr.getContext('2d'),d=x.createImageData(512,512);let s=9;for(let i=0;i<d.data.length;i+=4){s=(s*48271)%2147483647;const v=s/2147483647*255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0)}
let img=null,key='';const small=document.createElement('canvas');small.width=270;small.height=480;const sg=small.getContext('2d');
window.prepare=async t=>{if(t<D0||t>44.4)return;const f=cl(Math.round(t*30/step)*step,612,1330),k=String(f).padStart(4,'0');if(k==key)return;const i=new Image();i.src='/frames/'+k+'.jpg';try{await i.decode();img=i;key=k}catch{img=null;key='';window.missing=(window.missing||0)+1}};
function film(t){if(!img)return;g.imageSmoothingQuality='high';g.drawImage(img,0,0,W,H);sg.filter='contrast(1.9) brightness(.62) blur(7px)';sg.drawImage(img,0,0,270,480);g.save();g.globalCompositeOperation='screen';g.globalAlpha*=.30;g.drawImage(small,0,0,W,H);g.restore();
  const v=g.createRadialGradient(W/2,H*.48,H*.30,W/2,H*.48,H*.66);v.addColorStop(0,'rgba(4,6,12,0)');v.addColorStop(1,'rgba(4,6,12,.62)');g.fillStyle=v;g.fillRect(0,0,W,H);
  const b=g.createLinearGradient(0,1330,0,1640);b.addColorStop(0,'rgba(4,6,12,0)');b.addColorStop(1,'rgba(4,6,12,.55)');g.fillStyle=b;g.fillRect(0,1330,W,590);
  g.save();g.globalCompositeOperation='overlay';g.globalAlpha*=.075;const n=Math.round(t*30);for(let i=0;i<3;i++)for(let j=0;j<4;j++)g.drawImage(gr,i*512-(n*197)%256,j*512-(n*131)%128);g.restore()}
function distance(t){const y=1290,px=mix(650,545,.5-.5*Math.cos(Math.max(0,t-12.7)*Math.PI/2.6));A(.85,()=>{eyeIcon(330,y,110,1,ICE);g.setLineDash([4,14]);g.strokeStyle='#5d6a7c';g.lineWidth=4;g.beginPath();g.moveTo(408,y);g.lineTo(px-24,y);g.stroke();g.setLineDash([]);g.strokeStyle=ICE;g.lineWidth=8;g.beginPath();g.roundRect(px-12,y-72,24,144,10);g.stroke();txt('ABOUT 20 CM',700,y+12,32,{f:'PM'})})}
function inst(a,b,k,sub){A(k,()=>{txt(a,CX-52,935,72);txt(b,CX-52,1012,72,{c:AM});sub&&txt(sub,CX-50,1085,38,{f:'IN'})})}
function eyes(k,cl_){A(k,()=>{eyeIcon(390,1230,180,1-cl_,cl_>.5?VI:ICE);eyeIcon(690,1230,180,1,ICE);txt('LEFT',390,1355,30,{f:'PM',al:'center',c:cl_>.5?'#A995FF':ICE});txt('RIGHT',690,1355,30,{f:'PM',al:'center'})})}
function opening(k){title('CAN YOU MAKE','THIS DOT DISAPPEAR?',400,k,84)}
function field(t){const f=S(t,44.0,44.9),h0=88;g.lineWidth=7;g.strokeStyle='#4d6485';for(let i=-9;i<=9;i++){const y=Y+i*38,d=Math.abs(i*38),h=d<h0?Math.sqrt(h0*h0-d*d)*(1-f):0;g.beginPath();g.moveTo(430,y);if(h>1){g.lineTo(DX-h,y);g.moveTo(DX+h,y)}g.lineTo(W,y);g.stroke()}
  A(1-S(t,44.7,45.0),()=>{g.setLineDash([12,12]);g.strokeStyle=AM;g.lineWidth=5;g.beginPath();g.arc(DX,Y,h0+12,0,7);g.stroke();g.setLineDash([])})}
window.draw=t=>{
  g.globalAlpha=1;g.fillStyle=BG;g.fillRect(0,0,W,H);
  // ---- the experiment: 0 to 20.5 s. Only words move.
  if(t<DE){
    opening(1-S(t,2.75,2.95));
    inst('CLOSE YOUR','LEFT EYE',io(t,2.95,4.4));inst('KEEP YOUR','RIGHT EYE OPEN',io(t,4.4,5.9));eyes(io(t,2.95,5.9),S(t,3.15,3.55));
    A(io(t,5.9,7.7),()=>{g.strokeStyle=CY;g.lineWidth=6;g.beginPath();g.arc(CX,Y,82,0,7);g.stroke()});inst('STARE ONLY AT','THE CROSS',io(t,5.9,7.7));
    inst('HOLD YOUR PHONE','ABOUT 20 CM AWAY',io(t,7.7,10.6));inst('KEEP YOUR EYE','ON THE CROSS',io(t,10.6,12.6));inst('MOVE YOUR PHONE','SLOWLY',io(t,12.6,19.9),t>17.4?'Not yet? Go a little slower.':'Closer, or farther. Eye on the cross.');
    A(io(t,7.7,19.9,.4),()=>distance(t));
    title('WHERE DID','IT GO?',930,io(t,20.0,21.0,.12),100);
    A(1-S(t,D0,D0+.45),()=>cross(CX-S(t,D0,D0+.6)*260));
    if(t<D0)dot()
  }
  // ---- the dot becomes the light on a real eye, and the camera never stops again until the brain
  if(t>=D0&&t<44.4){const p=track[Math.round(t*30)]?.light||[0,0],k=S(t,D0,21.35),x=mix(DX,p[0],k),y=mix(Y,p[1],k);
    if(t<21.9){const q=S(t,D0+.12,21.75);film(t);{const r=q*q*2600+1,m=g.createRadialGradient(x,y,r*.25,x,y,r);m.addColorStop(0,'rgba(8,11,18,'+(1-S(q,.05,.5))+')');m.addColorStop(1,'rgba(8,11,18,'+(1-S(q,.72,1))+')');g.fillStyle=m;g.fillRect(0,0,W,H)}if(t<21.75)A(1-S(t,21.45,21.75),()=>{g.shadowColor='#dff6ff';g.shadowBlur=60*Math.sin(Math.PI*cl(k));dot(x,y,mix(R,31,k)+46*Math.sin(Math.PI*k));g.shadowColor='transparent'})}
    else film(t);
    label('RETINA','retina',t,io(t,26.9,29.7),70,190,CY);label('OPTIC DISC','disc',t,io(t,27.3,29.9),-70,-230,AM,'OPTIC NERVE LEAVES HERE');
    label('LIGHT-DETECTING CELLS','cell',t,io(t,31.7,33.0),60,120,CY,'RODS AND CONES');
    title('NO PHOTORECEPTORS','HERE',330,io(t,33.1,37.7),84);A(io(t,33.3,35.2),()=>{const p=track[Math.round(t*30)].disctop;g.strokeStyle=AM;g.lineWidth=4;g.setLineDash([]);g.beginPath();g.moveTo(W/2,450);g.lineTo(p[0],mix(450,p[1],S(t,33.3,33.7)));g.stroke()});
    label('SIGNAL','spot',t,io(t,33.8,34.95),50,170,CY);label('NO SIGNAL','spot',t,io(t,35.7,37.8),110,230,AM);
    note('CELLS ENLARGED  /  COLOURS STYLISED',io(t,31.4,37.9));
    A(io(t,38.95,40.7),()=>{txt('OPTIC NERVE',W/2,330,38,{f:'PM',al:'center',sh:12});g.fillStyle=CY;g.fillRect(W/2-125,346,250*S(t,39,39.4),4)});
    A(io(t,42.0,43.6),()=>{const q=track[Math.round(t*30)],P=['nerve','chi','lgn','v1'].map(k=>q[k]);g.strokeStyle=CY;g.lineWidth=5;g.setLineDash([3,13]);g.lineCap='round';g.beginPath();g.moveTo(...P[0]);g.quadraticCurveTo(P[1][0],P[1][1],P[2][0],P[2][1]);g.quadraticCurveTo((P[2][0]+P[3][0])/2,P[2][1]-60,P[3][0]-30,P[3][1]);g.stroke();g.setLineDash([]);g.lineCap='butt'});
    label('VISUAL CORTEX','v1',t,io(t,42.2,43.5),-120,330,CY);note('CONCEPTUAL VISUALISATION',io(t,41.6,43.5))}
  // ---- the brain opens into the picture you saw at the start
  if(t>=FILL&&t<46.2){const p=track[Math.min(1330,Math.round(t*30))].v1,k=S(t,FILL,44.0),r=k*2100;g.save();g.beginPath();g.arc(mix(p[0],W/2,k),p[1],r,0,7);g.clip();g.fillStyle=BG;g.fillRect(0,0,W,H);A(1-S(t,45.75,46.1),()=>field(t));cross();g.restore();A(1-S(t,43.8,44),()=>{g.strokeStyle=AM;g.lineWidth=10;g.shadowColor=AM;g.shadowBlur=26;g.beginPath();g.arc(mix(p[0],W/2,k),p[1],r,0,7);g.stroke();g.shadowColor='transparent'});
    title('THE GAP','IS FILLED IN',1180,io(t,44.6,46.0),84);note('SIMPLIFIED PICTURE',io(t,44.1,46))}
  if(t>=45.8){if(t>=46.2)cross();A(S(t,45.8,46.1),()=>dot());title('YOUR BRAIN','FILLS IN THE GAP',1010,io(t,46.3,48.5),84);title('QUESTION WHAT','YOU THINK YOU KNOW.',1010,io(t,48.8,51.65),80);opening(S(t,51.65,51.93))}
  if(t>=22)captions(t);
};
await prepare(0);draw(0);window.ready=true;
