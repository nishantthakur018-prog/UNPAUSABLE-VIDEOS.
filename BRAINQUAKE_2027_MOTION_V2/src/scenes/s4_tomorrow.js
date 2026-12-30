import {THREE,camera,S,text,rr,glow,width,fit,mesh,mix,cl,P,EASE,spr,mc,rnd,rgb,glyphA,INK,ACC,BLU} from '../core.js';
import {A,PUT,LATER,at} from '../timeline.js';
// ---------- the question, set large and ragged, not centred
const TR=-.045,X0=-500,ZS=[fit('What did',985,'b8',TR),fit('you put',985,'b8',TR),fit('off?',985,'b8',TR)],Z=ZS[2],LY=[430,170,-300],LINES=[['What did',0],['you put',2],['off?',4]];
const OX=X0+(glyphA('b8','o')/2)*Z,OY=LY[2]+.268*Z; // centre of the hole in the "o"
export function question(t){const dr=A('tom.drift',t),th=A('tom.through',t);S.bg=['#F3F5FF','#EEF1FF','#D9E0FF'];S.gl=[[-420+Math.sin(t)*200,600,760,'#ffffff',.9],[480,-500+Math.cos(t*.8)*160,820,'#A9B8FF',.55],[-300,-820,600,'#ffffff',.7]];S.vig=.06;S.grain=.03;
 const near=th;const D=2637;camera({x:mix(0,OX,EASE.io3(P(t,20.75,.55))),y:mix(20,OY,EASE.io3(P(t,20.75,.55))),z:mix(mix(.94,1.03,dr),1,P(t,20.75,.5))*mix(1,38,near**1.2),yaw:mix(mix(.34,-.16,dr),0,EASE.io3(P(t,20.75,.5))),pitch:mix(.10,0,dr)*(1-P(t,20.75,.4)),roll:mix(-.03,.02,dr)*(1-P(t,20.75,.4))});
 S.flash=1-P(t,19.2,.25);S.fc='#ECEFFF';S.bar=th*.9*(1-th);S.ca=Math.sin(th*3.14)*1.2;
 rr('hole',{x:OX,y:OY,z:-1,w:.40*Z,h:.44*Z,r:.2*Z,c:'#0B1450',a:EASE.ioS(P(t,20.55,.25))});
 LINES.forEach(([s,w0],l)=>{const w1=s.indexOf(' ');text('q'+l,s,{f:'b8',size:ZS[l],tr:TR,al:'l',x:X0,y:LY[l]},(i)=>{const wi=w0+(w1>=0&&i>w1?1:0),j=wi===w0?i:i-w1-1,q=t-PUT[wi][1]-j*.018,k=EASE.outX(cl(q/.55));return{a:cl(q/.05),rx:(1-k)*1.5,y:(1-k)*-150,z:(1-k)*320,c:mc(BLU,'#0B0C14',cl((q-.12)/.45))}})});
}
// ---------- night: a flight over blue ridges
const terr=()=>{const g=new THREE.PlaneGeometry(9000,16000,150,350);g.rotateX(-Math.PI/2);g.translate(0,0,-5200);return new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:{s:{value:0},k:{value:1},f:{value:new THREE.Vector3()}},vertexShader:`varying float h,d;varying vec2 q;uniform float s;
 float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec4 a=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1,0),vec2(127.1,311.7)),dot(i+vec2(0,1),vec2(127.1,311.7)),dot(i+vec2(1,1),vec2(127.1,311.7))))*43758.5453);return mix(mix(a.x,a.y,f.x),mix(a.z,a.w,f.x),f.y);}
 void main(){vec3 p=position;vec2 w=vec2(p.x,p.z-s);float v=smoothstep(200.,2100.,abs(p.x));h=(n(w*.0011)*.62+n(w*.0027)*.26+n(w*.007)*.10);p.y=-760.+pow(h,1.6)*1900.*(.22+.95*v);q=w;vec4 m=modelViewMatrix*vec4(p,1.);d=-m.z;gl_Position=projectionMatrix*m;}`,
 fragmentShader:'varying float h,d;varying vec2 q;uniform vec3 f;uniform float k;void main(){float z=q.y/62.;float w=fwidth(z);float l=smoothstep(.5-w*1.1,.5,abs(fract(z)-.5)+.0);l*=clamp(1.3-w*1.6,0.,1.);vec3 c=mix(vec3(.022,.035,.17),vec3(.07,.10,.42),h);c=mix(c,vec3(.36,.47,1.),l*.62*(.35+h));float fg=1.-exp(-pow(max(d-1500.,0.)/5200.,1.5)*1.7);gl_FragColor=vec4(mix(c,f,fg)*k,1.);}'}))};
// ---------- small drawings of the things that were put off (kept from version 1)
const line=(g,p,w)=>{g.lineWidth=w;g.lineCap=g.lineJoin='round';g.strokeStyle='#fff';g.beginPath();p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.stroke()},dot=(g,x,y,r)=>{g.fillStyle='#fff';g.beginPath();g.arc(x,y,r,0,7);g.fill()};
const ICON=[['#FF7A45','#F0391B',g=>{line(g,[[-28,0],[28,0]],9);for(const s of[-1,1]){line(g,[[s*20,-22],[s*20,22]],11);line(g,[[s*33,-13],[s*33,13]],10)}}],['#A98BFF','#6A3DF5',g=>{dot(g,-13,20,13);dot(g,21,12,13);line(g,[[-4,20],[-4,-26],[30,-33],[30,12]],8)}],['#3FC6FF','#1277F0',g=>{for(const s of[-1,1]){g.beginPath();g.moveTo(0,-18);g.quadraticCurveTo(s*18,-32,s*34,-24);g.lineTo(s*34,20);g.quadraticCurveTo(s*18,13,0,26);g.closePath();g.fillStyle=s<0?'#fff':'rgba(255,255,255,.8)';g.fill()}}],['#FFD15C','#FF9F1A',g=>{g.rotate(.78);g.fillStyle='#fff';g.beginPath();[[0,-36],[7,-26],[7,-10],[36,12],[36,20],[7,11],[5,26],[14,34],[-14,34],[-5,26],[-7,11],[-36,20],[-36,12],[-7,-10],[-7,-26]].forEach((p,i)=>i?g.lineTo(...p):g.moveTo(...p));g.fill()}],['#5BE584','#17A84B',g=>{g.rotate(-.75);g.fillStyle='#fff';g.beginPath();g.roundRect(-34,-15,22,30,8);g.roundRect(12,-15,22,30,8);g.fill();line(g,[[-26,-14],[-12,-25],[12,-25],[26,-14]],13)}]];
const icon=i=>{const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');g.scale(512/105,512/105);g.translate(52.5,52.5);const q=g.createLinearGradient(0,-50,0,50);q.addColorStop(0,ICON[i][0]);q.addColorStop(1,ICON[i][1]);g.beginPath();g.roundRect(-50,-50,100,100,25);g.fillStyle=q;g.fill();ICON[i][2](g);const tx=new THREE.CanvasTexture(c);tx.anisotropy=4;return new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({map:tx,transparent:true,depthTest:false,depthWrite:false}))};
const WZ=fit('Tomorrow',960,'b8',-.045);
// full-screen setting: TO / MOR / ROW
const ROWS=[['TO',[0,1]],['MOR',[2,3,4]],['ROW',[5,6,7]]].map(([s,ix])=>({s,ix,size:fit(s,1024,'b8',-.045)}));{const G=40,hs=ROWS.map(r=>r.size*.727);let y=(hs.reduce((a,b)=>a+b)+G*2)/2;ROWS.forEach((r,i)=>{y-=hs[i];r.y=y;y-=G})}
export{ROWS};
const FOG=['#14205F','#2E45C8'];
export function night(t0){const t=t0>=27&&t0<28.2?27:t0; // everything stops for 1.2 s
 const u=t-21.6,ar=A('tom.arrive',t),ga=A('tom.gather',t),gr=A('tom.grow',t),dk=EASE.ioS(P(t,26.3,.7));
 S.bg=[mc('#070C33','#050716',dk),mc('#2A3FC0','#050716',dk),mc('#101A5C','#050716',dk)];S.gl=[[160,-40,820,'#FF9A7A',.34*(1-dk)],[-300,300,900,'#4B64FF',.35*(1-dk)]];S.vig=.35;S.bloom=.35;S.th=.75;if(t0>=27&&t0<28.2)S.gs=11;
 // the camera steps round the queue of Tomorrows, one kick per beat, then swings back to face the last one
 const step=LATER.reduce((a,[,b])=>a+EASE.outX(P(t,b,.6)),0)/LATER.length,sw=(step*.8+.2*P(t,22.2,3.2))*(1-EASE.io3(P(t,25.25,.8)));
 camera({x:mix(0,40,sw),y:mix(-160,60,ar)*(1-gr)+sw*70,tz:-sw*260,z:mix(.7,1,ar)*mix(1,.87,sw),pitch:mix(.35,.07,ar)*(1-gr)+sw*.13,yaw:(mix(-.10,0,ar)+sw*.50)*(1-gr),roll:mix(.09,0,ar)-sw*.05,fov:mix(40,52,sw)});S.flash=.35*Math.exp(-u*12);S.fc='#2A3FC0';
 if(dk<1){const m=mesh('terr',terr);m.material.uniforms.s.value=u*620+ar*900;m.material.uniforms.f.value.set(...mc('#1B2A8C','#050716',dk));m.material.uniforms.k.value=1;m.position.set(0,-60,500);m.renderOrder=-1}
 // copies: each beat the word is put off again, and slides further away
 const n=LATER.length;for(let j=0;j<n;j++){const b=LATER[j][1];if(t<b)continue;let k=0;for(let i=j;i<n;i++)k+=EASE.outX(P(t,LATER[i][1],.5));k*=1-ga;const zz=-k*mix(1250,560,sw),yy=k*mix(118,150,sw);if(ga<1&&k>.01)text('cp'+j,'Tomorrow',{f:'b8',size:WZ,tr:-.045,y:-90+yy,z:zz,c:mc('#C9D2FF','#3E55E0',cl(k/4.5)),a:(1-ga)*mix(.8,mix(.2,.38,sw),cl(k/5))})}
 // the word itself
 const st=LATER.reduce((a,[,b])=>a+(t>b?Math.exp(-(t-b)*12):0),0),L=width('Tomorrow',WZ,'b8',-.045);
 if(gr<=0)text('tw','Tomorrow',{f:'b8',size:WZ*(1+st*.07),tr:-.045+(1-ar)*.3,y:-90,z:mix(-6000,0,ar)+st*70,c:'#ffffff',a:P(t,21.62,.15)},(i)=>({y:(1-EASE.outX(P(t,21.7+i*.03,.5)))*-90}));
 LATER.forEach(([s,b],j)=>{const e=j<n-1?LATER[j+1][1]:25.7,q=t-b;if(q<0||t>e+.12)return;const k=EASE.outX(cl(q/.35)),o=P(t,e-.02,.12),w=width(s,84,'b5',-.02),x=-(w+112)/2;const ic=mesh('ic'+j,()=>icon(j));ic.position.set(x+40,-243+(1-k)*-60,20);const z=92*spr(t,b,.55,3)*(1-o);ic.scale.set(Math.max(z,.01),Math.max(z,.01),1);
  text('it'+j,s,{size:84,tr:-.02,al:'l',x:x+112,y:-273,z:20,a:cl(q/.08)*(1-o)},i=>({y:(1-EASE.outX(cl((q-i*.012)/.35)))*-46}))});
 // grows until there is nothing else left to look at, then the whole picture freezes. After the silence, letters start to fall
 if(gr>0){const A0=[];let px=-L/2;const up='TOMORROW';ROWS.forEach((r,ri)=>{const lw=width(r.s,r.size,'b8',-.045);r.ix.forEach((gi,j)=>{const ch=up[gi],x1=-lw/2+width(r.s.slice(0,j)+ch,r.size,'b8',-.045)-glyphA('b8',ch)*r.size/2,x0=-L/2+(gi+.5)/8*L,g=EASE.io3(P(t,26.4+gi*.012,.5));const f=ri?EASE.in2(P(t0,28.2+(7-gi)*.06,.62)):0;const z=mix(WZ,r.size,g);
   text('big'+gi,ch,{f:'b8',size:z,x:mix(x0,x1,g),y:mix(-90,r.y,g)-f*2300,z:Math.sin(g*3.14)*500+f*500*(rnd(gi)-.2),rz:f*(rnd(gi+3)-.5)*3,rx:f*(rnd(gi+5)-.5)*3,c:'#ffffff',a:P(t,26.4,.08)})})});if(gr<.4)text('tw2','Tomorrow',{f:'b8',size:WZ,tr:-.045,y:-90,a:1-P(t,26.4,.1)});
  text('fz','23:59:59',{f:'m5',size:40,tr:.08,y:ROWS[0].y+ROWS[0].size*.727+46,c:'#8FA0FF',a:P(t,26.7,.2)});S.bar=Math.sin(P(t,26.4,.6)*3.14)*.6;S.ca=.2+Math.sin(P(t,26.4,.6)*3.14)*1.5}
}
