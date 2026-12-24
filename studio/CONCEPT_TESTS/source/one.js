import {THREE,W,H,g,r,clamp,sm,ss,lerp,K,KL,rnd,hex,G,mk,box,sph,cyl,rock,glow,sky,pts,text,caps,begin,fade} from './lib.js';
const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(45,W/H,.005,2000);const V3=(...a)=>new THREE.Vector3(...a);
const SK=sky(S);
// room
const wall=0x5b57a8;
const wl=(x,y,w,h)=>mk(box(w,h,.12),wall,{p:[x,y,-2],spec:false,outline:false},S);
wl(-1.24,1.4,2.5,2.8);wl(1.96,1.4,2,2.8);wl(.485,.5,.96,1);wl(.485,2.55,.96,.5);
for(const [x,y,w,h] of [[.485,1.0,1.06,.06],[.485,2.3,1.06,.06],[0.0,1.65,.06,1.36],[.97,1.65,.06,1.36],[.485,1.65,.035,1.3],[.485,1.65,.96,.035]])mk(box(w,h,.17),0xf2e6ff,{p:[x,y,-1.97],px:2},S);
mk(box(8,.1,6),0x3b3578,{p:[0,-.05,.5],spec:false,outline:false},S);
for(let i=-8;i<9;i++)mk(box(.012,.004,6),0x2a2560,{p:[i*.3,.002,.5],outline:false,spec:false},S);for(let i=-7;i<11;i++)mk(box(8,.004,.012),0x2a2560,{p:[0,.002,i*.3],outline:false,spec:false},S);
mk(box(1.6,.85,.5),0x3f8f8a,{p:[-1.35,.42,-1.7],px:2},S);mk(box(1.66,.05,.56),0xf0dcc0,{p:[-1.35,.87,-1.7],px:2},S);
mk(box(.6,.6,.3),0x3f8f8a,{p:[-1.0,1.95,-1.85],px:2},S);
// table
mk(box(1.3,.05,.7),0xd98a4a,{p:[-.05,.725,-.62]},S);for(const x of [-.62,.52])for(const z of [-.9,-.34])mk(cyl(.025,.02,.7,10),0xb06a34,{p:[x,.35,z],px:2},S);
mk(cyl(.13,.09,.05),0xff5a7a,{p:[-.35,.775,-.6],px:2},S);mk(sph(.05),0xffc23a,{p:[-.38,.82,-.6],px:2},S);mk(sph(.05),0x7ae05a,{p:[-.30,.82,-.57],px:2},S);
// lamp
mk(cyl(.006,.006,1.2,6),0x20183f,{p:[.1,2.35,-.7],outline:false},S);mk(cyl(.04,.2,.16,28,true),0xff9a3a,{p:[.1,1.76,-.7],ds:true,e:.25},S);const bulb=mk(sph(.05),0xfff2b0,{p:[.1,1.71,-.7],e:1,outline:false},S);glow(0xffb050,1.3,[.1,1.68,-.68],S,.45);
// glass
const GL=new THREE.Group();S.add(GL);const pr=[];for(const [x,y] of [[0,0],[.028,0],[.036,.12],[.033,.12],[.026,.012],[0,.012]])pr.push(new THREE.Vector2(x,y));
mk(new THREE.LatheGeometry(pr,36),0x9fe8ff,{a:.42,ds:true,outline:false,rim:0xffffff},GL);mk(new THREE.TorusGeometry(.0345,.0022,10,40),0xf4fdff,{p:[0,.12,0],r:[Math.PI/2,0,0],outline:false,e:.4},GL);mk(new THREE.TorusGeometry(.0275,.002,10,40),0xd0f4ff,{p:[0,.002,0],r:[Math.PI/2,0,0],outline:false,e:.3},GL);
mk(cyl(.031,.026,.07),0x48b8ff,{p:[0,.049,0],a:.6,outline:false},GL);
const drops=[];for(let i=0;i<9;i++)drops.push(mk(sph(.004+rnd()*.006,12,10),0x8fdcff,{px:1.5,e:.2},GL));
// reflection (canvas texture on a curved patch)
const rc=document.createElement('canvas');rc.width=256;rc.height=512;{const c=rc.getContext('2d');c.fillStyle='rgba(255,255,255,.75)';c.beginPath();c.ellipse(128,300,112,190,0,0,7);c.filter='blur(14px)';c.fill();c.filter='blur(2px)';c.fillStyle='#120622';c.beginPath();c.ellipse(128,190,33,42,0,0,7);c.fill();c.beginPath();c.moveTo(104,222);c.quadraticCurveTo(60,245,58,330);c.lineTo(50,470);c.lineTo(206,470);c.lineTo(198,330);c.quadraticCurveTo(196,245,152,222);c.fill();c.filter='none';c.fillStyle='#ffe95a';c.shadowColor='#ffb000';c.shadowBlur=14;for(const x of [115,141]){c.beginPath();c.ellipse(x,188,5,7,0,0,7);c.fill();}}
const refl=new THREE.Mesh(new THREE.CylinderGeometry(.0368,.031,.088,24,1,true,-.62,1.24),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(rc),transparent:true,opacity:0,depthWrite:false}));refl.position.y=.06;refl.renderOrder=5;GL.add(refl);
// woman
const WM=new THREE.Group();WM.position.set(-.42,0,-1.32);S.add(WM);
for(const x of [-.07,.07]){mk(cyl(.045,.035,.5,14),0x9a5a48,{p:[x,.27,0],px:2},WM);mk(box(.08,.06,.17),0x35e8ff,{p:[x,.03,.03],px:2},WM);}
mk(cyl(.12,.24,.62,28),0xff4f86,{p:[0,.8,0],px:3},WM);mk(sph(.13),0xff4f86,{p:[0,1.14,0],s:[1.15,.75,.8],px:3},WM);mk(cyl(.04,.045,.12,14),0xc98068,{p:[0,1.26,0],px:2},WM);
for(const s of [-1,1]){const a=new THREE.Group();a.position.set(s*.15,1.18,0);a.rotation.set(-.5,0,s*.5);WM.add(a);mk(cyl(.035,.03,.42,14),0xc98068,{p:[0,-.21,0],px:2},a);mk(sph(.042),0xc98068,{p:[0,-.44,0],px:2},a);}
const HD=new THREE.Group();HD.position.set(0,1.43,0);WM.add(HD);
const skin=mk(sph(.135),0xc98068,{a:1,px:3,s:[.92,1.08,.95]},HD);const hair=mk(sph(.15,36,28,),0x4a1f6b,{a:1,p:[0,.025,-.03],s:[1,1.06,.95],px:3},HD);const bun=mk(sph(.07),0x4a1f6b,{a:1,p:[0,.17,-.09],px:3},HD);
skin.material.depthWrite=hair.material.depthWrite=bun.material.depthWrite=true;
for(const x of [-.05,.05]){mk(sph(.027),0xffffff,{p:[x,.0,.115],px:2},HD);mk(sph(.013),0x1a0d30,{p:[x,.0,.139],outline:false},HD);}
mk(sph(.018),0x7a1f3a,{p:[0,-.07,.118],s:[1,1.3,.5],outline:false},HD);
// brain
const BR=new THREE.Group();HD.add(BR);BR.position.set(0,.03,-.01);
for(const s of [-1,1]){const q=new THREE.IcosahedronGeometry(.1,40),p=q.attributes.position;for(let i=0;i<p.count;i++){const v=V3().fromBufferAttribute(p,i),n=v.clone().normalize();const w=Math.sin(n.x*13+3*Math.sin(n.y*6+s)+2*Math.sin(n.z*7));const k=1+.07*Math.sign(w)*Math.pow(Math.abs(w),.45);v.multiplyScalar(k);p.setXYZ(i,v.x*.52+s*.047,v.y*.82,v.z*1.05);}q.computeVertexNormals();mk(q,0xff8fb4,{px:2,rim:0xffd0f0},BR);}
const sig=[];for(let i=0;i<26;i++){const m=glow(i%3?0x5af0ff:0xffe95a,.03,[0,0,0],BR,1);m.userData={s:i%2?1:-1,o:i/26,h:(rnd()-.5)*.05};sig.push(m);}
// outside
pts(300,()=>({p:[(rnd()-.5)*300,rnd()*120,-150-rnd()*60],c:0xcfd8ff,s:.35+rnd()*.4}),S,.8);
for(let i=0;i<16;i++)mk(box(3+rnd()*4,3+rnd()*7,3),0x1c1650,{p:[-30+i*4.2,-1,-46-rnd()*8],outline:false,spec:false},S);
for(let i=0;i<14;i++)mk(rock(5+rnd()*5,i,2,.15),0x322a78,{p:[-34+i*5.5,33+rnd()*5,-52-rnd()*8],outline:false,spec:false,s:[1.4,.7,1]},S);
const bolt=new THREE.Group();S.add(bolt);function seg(a,b,w){const d=b.clone().sub(a),m=new THREE.Mesh(cyl(w*.8,w,d.length()*1.03,8),new THREE.MeshBasicMaterial({color:0xffffff}));m.position.copy(a).addScaledVector(d,.5);m.quaternion.setFromUnitVectors(V3(0,1,0),d.normalize());bolt.add(m);const o=new THREE.Mesh(cyl(w*2.1,w*2.1,m.geometry.parameters.height,8),new THREE.MeshBasicMaterial({color:0x7a5cff,transparent:true,opacity:.5,blending:2,depthWrite:false}));m.add(o);}
const mainB=[];{let p=V3(8,34,-40);mainB.push(p);for(let i=0;i<17;i++){const q=p.clone().add(V3((rnd()-.52)*2.6,-1.95,(rnd()-.5)*1.4));seg(p,q,.13);glow(0x9a7cff,4.6,[q.x,q.y,q.z],bolt,.35);mainB.push(q);if(i%3===1){let a=q.clone();const dx=rnd()>.5?1:-1;for(let j=0;j<5;j++){const b=a.clone().add(V3(dx*(.5+rnd()*1.2),-.9-rnd()*.8,(rnd()-.5)));seg(a,b,.055-.007*j);a=b;}}p=q;}}
const BP=mainB[9];
const plasma=[];for(let i=0;i<60;i++)plasma.push(glow([0xffffff,0xb79cff,0x6fd8ff][i%3],.12+rnd()*.25,[0,0,0],bolt,.9)),plasma[i].userData={a:rnd()*6.28,q:.25+rnd()*.9,y:(rnd()-.5)*5,v:rnd()*2+1};
// mosquito
const MQ=new THREE.Group();MQ.position.set(.3,1.5,-.5);MQ.scale.setScalar(.0085);MQ.rotation.y=-.95;S.add(MQ);
mk(sph(1),0x7a4a8a,{s:[.75,.85,.9]},MQ);mk(sph(.55),0x5a3570,{p:[0,-.1,1.15]},MQ);for(const s of [-1,1])mk(sph(.33),0xff3a5a,{p:[s*.33,.0,1.35],px:2},MQ);
for(let i=0;i<7;i++)mk(sph(.5-.045*i),i%2?0xe0b8e8:0x5a3570,{p:[0,-.1-.17*i,-.95-.5*i],px:2},MQ);mk(cyl(.05,.015,1.7,8),0x2a1540,{p:[0,-.65,1.95],r:[.95,0,0],px:2},MQ);
for(const s of [-1,1]){for(let j=0;j<3;j++){const c=new THREE.CatmullRomCurve3([V3(s*.5,-.4,.5-.5*j),V3(s*1.9,.5,.9-1*j),V3(s*2.4,-1.6,1.1-1.35*j),V3(s*2.9,-2.4,1.2-1.5*j)]);mk(new THREE.TubeGeometry(c,20,.055,6),0x3a2050,{px:2},MQ);}
 const c=new THREE.CatmullRomCurve3([V3(s*.1,-.3,1.6),V3(s*.7,.3,2.3),V3(s*1.0,.2,2.9)]);mk(new THREE.TubeGeometry(c,12,.035,6),0x3a2050,{px:1},MQ);}
const wings=[];for(const s of [-1,1]){const sh=new THREE.Shape();sh.moveTo(0,0);sh.bezierCurveTo(1.2,1,3.8,1.1,4.6,.2);sh.bezierCurveTo(4.2,-.7,1.6,-.7,0,0);const w=new THREE.Group();w.position.set(s*.35,.7,0);MQ.add(w);const q=new THREE.ShapeGeometry(sh,20);const m=mk(q,0xc8f6ff,{a:.55,ds:true,outline:false,e:.25},w);m.rotation.x=-Math.PI/2;m.scale.x=s;for(let v=0;v<3;v++){const l=mk(cyl(.025,.025,3.6,5),0x6fb0d8,{outline:false,p:[s*2,.02,-.25+.25*v],r:[0,(v-1)*.09*s,Math.PI/2]},w);}w.s=s;wings.push(w);}
const CK=[[0,0],[80,.009],[135,.028],[150,.030],[255,.034],[285,.104],[395,.112],[425,.132],[515,.146],[572,.384],[590,.3886],[645,.3899],[660,.39]];
const cp=[ // camera pos, target, fov
[0,[.42,1.05,1.75],[.12,.92,-.8],52],[85,[.40,1.02,1.25],[.14,.95,-.8],50],
[125,[.38,1.42,-.95],[.46,1.62,-3],52],[150,[.62,2.6,-6],[4,12,-40],52],[190,[BP.x-3,BP.y-1.5,BP.z+15],[BP.x,BP.y,BP.z],48],[235,[BP.x-.6,BP.y-.6,BP.z+4.6],[BP.x,BP.y+.2,BP.z],48],[252,[BP.x-.4,BP.y-.4,BP.z+4],[BP.x,BP.y+.2,BP.z],48],
[290,[.5,1.62,.35],[.3,1.5,-.5],45],[312,[.352,1.515,-.375],[.3,1.5,-.5],42],[390,[.268,1.522,-.365],[.3,1.5,-.5],42],
[430,[-.18,1.6,-.45],[-.42,1.45,-1.32],42],[462,[-.33,1.54,-.72],[-.42,1.46,-1.32],42],[512,[-.52,1.54,-.70],[-.42,1.46,-1.32],42]];
const X0=.27,Z0=-.2;
function glassY(t){return Math.max(.0,.75-4.905*t*t)+.004;}
window.N=660;
window.setFrame=f=>{const t=KL(f,CK);
 const fl=t>=.0275?(t<.05?1:(t<.16?.55+.45*Math.exp(-(t-.05)*30):.35+.35*Math.max(0,Math.sin(t*70)))):0; bolt.visible=t>=.0275&&t<.06; const fk=bolt.visible?.86+.14*Math.sin(f*2.1):1;
 const n=lerp(.62,1.06,fl)*1;G.T.value.set(n*lerp(.86,1,fl),n*lerp(.8,.98,fl),n*lerp(1.12,1.15,fl));
 SK.set(fl>.6?0x5a46b8:0x241b62,fl>.6?0x2a1f70:0x0c0830);
 const tl=ss(515,560,f);let gy=glassY(t);const roll=clamp(t/.39);GL.position.set(X0,gy,Z0+.02+.05*roll);GL.rotation.set(.5*Math.sin(roll*1.4)*(1-.45*roll),0,-.33*Math.sin(roll*2.2));
 if(f<4){}drops.forEach((d,i)=>{const k=roll;d.position.set((.02+.01*(i%4))*Math.cos(i*2.1)*(1+k),.13+.02*(i%5)*k+.035*k,(.02+.008*(i%3))*Math.sin(i*2.1)*(1+k));d.visible=t>.004;});
 refl.material.opacity=ss(588,606,f)*.95;refl.rotation.y=-GL.rotation.y;
 WM.rotation.y=lerp(2.9,.75,sm(t/.42));HD.rotation.y=lerp(0,-.35,sm(t/.4));
 const xr=ss(440,466,f)*(1-ss(515,530,f));skin.material.uniforms.uA.value=1-xr*.78;hair.material.uniforms.uA.value=1-xr*.88;bun.material.uniforms.uA.value=1-xr*.88;for(const m of [skin,hair,bun]){m.material.depthWrite=xr<.02;m.ol.visible=xr<.5;}BR.visible=f>430&&f<535;
 sig.forEach((m,i)=>{const u=m.userData,p=((f-440)/70+u.o)%1;m.position.set(u.s*(.05+.045*Math.sin(p*3.14)),-.01+u.h+.075*Math.sin(p*3.14),lerp(.125,-.11,p));m.material.opacity=xr*Math.sin(p*3.14);m.scale.setScalar(.034);});
 wings.forEach(w=>w.rotation.z=w.s*(.35+.75*Math.sin(t*500*6.283)));MQ.position.y=1.5+.002*Math.sin(f*.08);
 plasma.forEach((m,i)=>{const u=m.userData;m.visible=f>170;const a=u.a+f*.09*u.v;m.position.set(BP.x+Math.cos(a)*u.q,BP.y+((u.y+f*.06*u.v+2.5)%5)-2.5,BP.z+Math.sin(a)*u.q);});
 const lo=cp.map(k=>[k[0],k[1].concat(k[2],k[3])]);let c=K(f,lo);
 if(f>512){const e=K(f,[[512,[-.52,1.54,-.70,-.42,1.46,-1.32,42]],[545,[.3,.62,.62,.2,.55,-.5,44]],[580,[.33,.16,.42,.262,.075,-.2,42]],[606,[.31,.115,.2,.283,.055,-.15,40]],[660,[.30,.10,.135,.287,.052,-.15,38]]]);c=e;}
 cam.position.set(c[0],c[1],c[2]);cam.fov=c[6];cam.lookAt(c[3],c[4],c[5]);cam.updateProjectionMatrix();
 for(const o of bolt.children)if(o.isMesh)o.children[0].material.opacity=.5*fk;
 begin(S,cam);
 if(f>=136&&f<143)fade('#fff',1-(f-136)/7);
 // clock
 g.save();g.fillStyle='rgba(13,6,32,.85)';g.strokeStyle='#ffe95a';g.lineWidth=6;g.beginPath();g.roundRect(290,215,500,140,34);g.fill();g.stroke();g.restore();
 g.save();g.font='100px P8';g.fillStyle='#ffe95a';g.textBaseline='middle';g.textAlign='center';const ts=t.toFixed(3);let x=390;for(const ch of ts){g.fillText(ch,x,290);x+=ch==='.'?42:66;}g.font='46px P8';g.fillStyle='#fff';g.fillText('sec',x+25,302);g.restore();
 caps(f,[{a:0,b:62,t:[['THIS GLASS HITS THE FLOOR'],['IN 0.390 SECONDS','#ffe95a',1.1]],size:66},{a:66,b:124,t:[['UNTIL THEN, YOU CAN'],['GO ANYWHERE','#35e8ff',1.15]],size:78},
 {a:180,b:254,t:[['30,000°C','#ffe95a',1.5],[''],['5x HOTTER THAN THE'],["SUN'S SURFACE",'#ff7ab8']],size:76},
 {a:308,b:394,t:[['ONE WINGBEAT:'],['0.002 SECONDS','#35e8ff',1.15]],size:78},
 {a:452,b:514,t:[['THE FLASH HIT HER EYES.'],["HER BRAIN HASN'T NOTICED",'#ff9ac4']],size:68},
 {a:584,b:618,t:[['WAIT...']],size:110,y:1480},{a:620,b:661,t:[["WHO'S IN THE"],['REFLECTION?','#ffe95a',1.25]],size:92,y:1440}]);
};window.ready=true;
