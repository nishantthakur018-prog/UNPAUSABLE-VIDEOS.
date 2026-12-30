import {mergeGeometries} from './node_modules/three/examples/jsm/utils/BufferGeometryUtils.js';
import {THREE,W,H,g,r,clamp,sm,ss,lerp,K,KL,rnd,hex,G,mk,box,sph,cyl,rock,glow,sky,pts,text,caps,begin,fade,pill} from './lib.js';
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
const skin=mk(sph(.135),0xc98068,{a:1,px:3,s:[.92,1.08,.95]},HD);const hair=mk(sph(.15,36,28,),0x4a1f6b,{a:1,p:[0,.03,-.045],s:[1.0,1.02,.80],px:3},HD);const bun=mk(sph(.07),0x4a1f6b,{a:1,p:[0,.17,-.09],px:3},HD);
skin.material.depthWrite=hair.material.depthWrite=bun.material.depthWrite=true;
for(const x of [-.05,.05]){mk(sph(.027),0xffffff,{p:[x,.0,.115],px:2},HD);mk(sph(.013),0x1a0d30,{p:[x,.0,.139],outline:false},HD);}
mk(sph(.018),0x7a1f3a,{p:[0,-.07,.118],s:[1,1.3,.5],outline:false},HD);
for(const x of [-.05,.05])mk(box(.045,.009,.012),0x3a1658,{p:[x,.05,.122],r:[0,0,x>0?-.25:.25],px:1.5},HD);mk(sph(.016),0xc98068,{p:[0,-.025,.13],px:1.5},HD);
for(const x of [-.075,.075])mk(sph(.02),0xff6a7a,{p:[x,-.045,.098],s:[1,.6,.4],outline:false},HD);
for(let i=0;i<7;i++)mk(sph(.05),0x4a1f6b,{p:[-.09+i*.03,.112-.0*i,.062-.016*Math.abs(i-3)],s:[.55,.75,.6],r:[0,0,(i-3)*-.22],px:2},HD).userData.fr=1;
const EAR=new THREE.Group();EAR.position.set(.142,-.005,-.005);HD.add(EAR);const e1=mk(sph(.034),0xc98068,{s:[.42,1.15,.8],px:2.5},EAR);mk(new THREE.TorusGeometry(.021,.005,10,30),0xa8604c,{p:[.013,.004,0],r:[0,Math.PI/2,0],s:[.8,1.15,1],outline:false},EAR);mk(sph(.011),0x4a1838,{p:[.0135,-.003,.002],s:[.4,1,1],outline:false},EAR);mk(sph(.008),0xffd34a,{p:[.012,-.045,0],px:1.5,e:.3},EAR);
const IN=new THREE.Group();IN.position.set(.045,.0,0);HD.add(IN);
const drum=mk(new THREE.CircleGeometry(.034,48),0xffc9a8,{ds:true,a:.8,outline:false,e:.15},IN);drum.position.set(.045,-.022,.0);drum.rotation.y=Math.PI/2;const dr=mk(new THREE.TorusGeometry(.034,.004,10,40),0xff7a90,{p:[.045,-.022,0],r:[0,Math.PI/2,0],px:2},IN);
const drP=drum.geometry=new THREE.RingGeometry(.0005,.034,48,14);const bones=[];for(const [p,q,w] of [[[.040,-.018,0],[.028,.006,.012],.0038],[[.028,.006,.012],[.012,.006,.0],.0045],[[.012,.006,0],[.002,.022,-.004],.0032]]){const a=V3(...p),b=V3(...q),d=b.clone().sub(a);const m=mk(cyl(w,w*1.2,d.length(),10),0xfff0d8,{px:2},IN);m.position.copy(a).addScaledVector(d,.5);m.quaternion.setFromUnitVectors(V3(0,1,0),d.normalize());bones.push(m);}
const cz=[];for(let i=0;i<=120;i++){const u=i/120,a=u*Math.PI*5.4,q=.046*(1-u*.86);cz.push(V3(.004+.022*u,.052+Math.sin(a)*q,Math.cos(a)*q));}const cc=new THREE.CatmullRomCurve3(cz);{const q=new THREE.TubeGeometry(cc,240,.0095,14),p=q.attributes.position,pp=cc.getSpacedPoints(240);for(let i=0;i<=240;i++){const k=1-.6*i/240;for(let j=0;j<15;j++){const n=i*15+j,c=pp[i];p.setXYZ(n,c.x+(p.getX(n)-c.x)*k,c.y+(p.getY(n)-c.y)*k,c.z+(p.getZ(n)-c.z)*k);}}q.computeVertexNormals();mk(q,0xb58aff,{px:2.5,rim:0xffd0ff},IN);}
const cg=[];for(let i=0;i<22;i++){const p=cc.getPointAt(i/22);cg.push(glow(i%2?0x5af0ff:0xffe95a,.02,[p.x+.011,p.y,p.z],IN,0));}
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

drops.forEach(d=>d.visible=false);bolt.visible=false;refl.visible=false;BR.visible=false;MQ.visible=true;
// frozen pose at the moment of impact
GL.position.set(.27,.012,-.13);GL.rotation.set(.5*Math.sin(1.4)*.55,0,-.33*Math.sin(2.2));GL.updateMatrixWorld();const GM=GL.matrixWorld.clone(),GQ=GL.quaternion.clone();
const IMP=V3(.028,0,.004).applyMatrix4(GM);const CEN=V3(0,.05,0).applyMatrix4(GM);
const SH=[];{const nA=15,nH=8,grid=[];for(let h=0;h<=nH;h++){grid.push([]);for(let a=0;a<nA;a++){const jh=(h===0||h===nH)?0:(rnd()-.5)*.75;const y=.12*(h+jh)/nH,an=(a+(rnd()-.5)*.7+(h%2)*.5)/nA*Math.PI*2,q=.0285+.008*y/.12;grid[h].push(V3(Math.cos(an)*q,y,Math.sin(an)*q));}}
 const polys=[];for(let h=0;h<nH;h++)for(let a=0;a<nA;a++){const A=grid[h][a],B=grid[h][(a+1)%nA],C=grid[h+1][(a+1)%nA],D=grid[h+1][a];if(rnd()>.45)polys.push([A,B,C,D]);else{polys.push([A,B,C],[A,C,D]);}}
 for(let a=0;a<7;a++)polys.push([V3(0,.004,0),grid[0][a*2],grid[0][(a*2+1)%nA],grid[0][(a*2+2)%nA]]);
 for(const P of polys){const c=P.reduce((x,y)=>x.add(y),V3()).multiplyScalar(1/P.length);const n=V3().crossVectors(P[1].clone().sub(P[0]),P[2].clone().sub(P[0])).normalize().multiplyScalar(.0009);const v=[];const L=P.map(p=>p.clone().sub(c));for(const s of [1,-1])for(let i=1;i<L.length-1;i++){const t=[L[0],L[i],L[i+1]];if(s<0)t.reverse();for(const p of t)v.push(p.x+n.x*s,p.y+n.y*s,p.z+n.z*s);}
  for(let i=0;i<L.length;i++){const a=L[i],b=L[(i+1)%L.length];const q=[[a,1],[a,-1],[b,-1],[a,1],[b,-1],[b,1]];for(const [p,s] of q)v.push(p.x+n.x*s,p.y+n.y*s,p.z+n.z*s);}
  const G1=new THREE.BufferGeometry();G1.setAttribute('position',new THREE.Float32BufferAttribute(v,3));G1.computeVertexNormals();
  const g0=new THREE.Group();S.add(g0);mk(G1,0x9fe8ff,{a:.5,ds:true,outline:false,rim:0xffffff,e:.1},g0);
  const ed=[];for(let i=0;i<L.length;i++){const a=L[i],b=L[(i+1)%L.length],d=b.clone().sub(a);const q=new THREE.CylinderGeometry(.00042,.00042,d.length(),5);q.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V3(0,1,0),d.clone().normalize()));q.translate((a.x+b.x)/2,(a.y+b.y)/2,(a.z+b.z)/2);ed.push(q);}
  const E=mk(mergeGeometries(ed),0xffffff,{outline:false,spec:false,e:.7},g0);
  const w=c.clone().applyMatrix4(GM);const o=w.clone().sub(CEN);o.y*=.5;o.normalize();const sp=1.2+3.2*Math.pow(rnd(),1.4);
  SH.push({g:g0,E,w,d:w.distanceTo(IMP),v:V3(o.x*sp+(rnd()-.5),Math.abs(o.y)*sp*.6+.6+rnd()*3.4,o.z*sp+(rnd()-.5)),ax:V3(rnd()-.5,rnd()-.5,rnd()-.5).normalize(),sp:(rnd()-.5)*140});}}
const WD=[];for(let i=0;i<150;i++){const a=rnd()*6.283,q=.026*Math.sqrt(rnd()),y=.012+rnd()*.07;const w=V3(Math.cos(a)*q,y,Math.sin(a)*q).applyMatrix4(GM);const s=.0025+rnd()*.0065;const m=mk(sph(s,12,10),0x58c2ff,{outline:i%3===0,px:1.4,e:.15},S);const k=.7+2.8*rnd();WD.push({m,w,v:V3(Math.cos(a)*k,.2+2.8*rnd(),Math.sin(a)*k),s});}
// sound shells
const SM=[];for(let i=0;i<4;i++){const m=new THREE.Mesh(new THREE.SphereGeometry(1,72,48),new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:2,blending:2,uniforms:{o:{value:1},c:{value:hex([0x5af0ff,0x8a7bff,0xff7ad0,0x8a7bff][i])}},vertexShader:'varying vec3 n,v,p;void main(){p=position;vec4 m=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-m.xyz);gl_Position=projectionMatrix*m;}',fragmentShader:'varying vec3 n,v,p;uniform float o;uniform vec3 c;void main(){float f=1.-abs(dot(n,v));float g=smoothstep(.46,.5,abs(fract(p.y*14.)-.5));gl_FragColor=vec4(c,o*(.05+.85*pow(f,2.6)+.10*g));}'}));m.position.copy(IMP);S.add(m);SM.push(m);}
// hero shard with the second reflection
const rc2=document.createElement('canvas');rc2.width=768;rc2.height=1024;{const c=rc2.getContext('2d');const q=c.createRadialGradient(384,430,40,384,470,620);q.addColorStop(0,'#eef8ff');q.addColorStop(.55,'#9fd4ff');q.addColorStop(1,'#5a7fe0');c.fillStyle=q;c.fillRect(0,0,768,1024);c.fillStyle='#120622';c.filter='blur(3px)';c.beginPath();c.ellipse(384,400,118,152,0,0,7);c.fill();c.beginPath();c.moveTo(310,510);c.quadraticCurveTo(120,580,80,860);c.lineTo(60,1040);c.lineTo(708,1040);c.lineTo(688,860);c.quadraticCurveTo(648,580,458,510);c.fill();
 // reaching hand
 c.filter='none';c.fillStyle='#1d0b36';c.strokeStyle='#4a2a80';c.lineWidth=7;c.lineJoin=c.lineCap='round';c.beginPath();c.ellipse(560,800,82,92,0,0,7);c.fill();c.stroke();const fin=[[492,745,455,610],[530,722,515,555],[572,718,585,550],[612,735,650,585],[630,810,705,745]];c.lineWidth=54;for(const f of fin){c.strokeStyle='#4a2a80';c.lineWidth=58;c.beginPath();c.moveTo(f[0],f[1]);c.lineTo(f[2],f[3]);c.stroke();}for(const f of fin){c.strokeStyle='#1d0b36';c.lineWidth=46;c.beginPath();c.moveTo(f[0],f[1]);c.lineTo(f[2],f[3]);c.stroke();}c.beginPath();c.ellipse(560,800,76,86,0,0,7);c.fill();
 c.fillStyle='#ffe95a';c.shadowColor='#ffb000';c.shadowBlur=50;for(const x of [338,430]){c.beginPath();c.ellipse(x,392,19,27,0,0,7);c.fill();c.fill();}c.shadowBlur=0;c.fillStyle='#120622';for(const x of [338,430]){c.beginPath();c.ellipse(x,394,5,17,0,0,7);c.fill();}
 c.fillStyle='rgba(255,255,255,.35)';c.beginPath();c.moveTo(90,0);c.lineTo(230,0);c.lineTo(60,420);c.lineTo(0,420);c.lineTo(0,250);c.fill();}
const HR=new THREE.Group();S.add(HR);{const sh=new THREE.Shape([[-.052,-.078],[.012,-.092],[.066,-.05],[.058,.046],[.016,.096],[-.046,.07],[-.068,.0]].map(p=>new THREE.Vector2(...p)));const q=new THREE.ShapeGeometry(sh);const p=q.attributes.position,u=q.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,(p.getX(i)+.072)/.144,(p.getY(i)+.096)/.192);const tx=new THREE.CanvasTexture(rc2);HR.add(new THREE.Mesh(q,new THREE.MeshBasicMaterial({map:tx,side:2})));const P=sh.getPoints();for(let i=0;i<P.length-1+1;i++){const a=P[i%P.length],b=P[(i+1)%P.length],d=V3(b.x-a.x,b.y-a.y,0);if(d.length()<1e-6)continue;const m=mk(cyl(.0024,.0024,d.length(),8),0xf4fdff,{e:.5,px:1.5},HR);m.position.set((a.x+b.x)/2,(a.y+b.y)/2,0);m.quaternion.setFromUnitVectors(V3(0,1,0),d.normalize());}}
const CK=[[0,.39],[14,.390004],[84,.39009],[112,.3902],[190,.3930],[215,.3933],[326,.39574],[430,.3962],[452,.3985],[545,.444],[575,.4485],[660,.45]];
const Q=new THREE.Quaternion();
window.N=660;
window.setFrame=f=>{const t=KL(f,CK),dt=t-.39;
 G.T.value.set(.84,.82,1.14);SK.set(0x3a2c8c,0x1a1250);
 G.WC.value.copy(IMP);G.WR.value=(f>150&&f<350)?343*dt:-9;const front=1500*dt,gone=ss(84,96,f);
 GL.visible=f<100;GL.children.forEach((m,i)=>{if(m.material&&m.material.uniforms&&m.material.uniforms.uA)m.material.uniforms.uA.value=(i===0?.42:i===3?.6:1)*(1-gone);if(i===1||i===2)m.visible=f<86;});
 const bt=Math.max(0,dt-.00009);
 SH.forEach(s=>{const vis=front>s.d;s.g.visible=vis;if(!vis)return;s.g.position.copy(s.w).addScaledVector(s.v,bt);s.g.position.y=Math.max(.004,s.g.position.y-4.9*bt*bt);s.g.quaternion.copy(GQ);Q.setFromAxisAngle(s.ax,s.sp*bt);s.g.quaternion.premultiply(Q);});
 WD.forEach(d=>{d.m.visible=f>84;d.m.position.copy(d.w).addScaledVector(d.v,bt);d.m.position.y=Math.max(.004,d.m.position.y-4.9*bt*bt);const w=1+.25*Math.sin(f*.2+d.s*9000);d.m.scale.set(w,2-w,w);});
 SM.forEach((m,i)=>{const q=343*dt-i*.055;m.visible=q>.01&&f>120&&f<452;m.scale.setScalar(Math.max(.001,q));m.material.uniforms.o.value=[1,.55,.4,.28][i]*ss(120,170,f)*(1-ss(432,450,f))*(f>326?.6:1);});
 WM.rotation.y=lerp(2.9,.75,sm(t/.42));HD.rotation.y=lerp(0,-.35,sm(t/.4));
 const xr=ss(338,366,f)*(1-ss(432,446,f));for(const [m,a] of [[skin,.88],[hair,.92],[bun,.92]]){m.material.uniforms.uA.value=1-xr*a;m.material.depthWrite=xr<.02;m.ol.visible=xr<.5;}
 HD.children.forEach(m=>{if(m.userData.fr)m.visible=xr<.35;});EAR.visible=xr<.5;IN.visible=f>330&&f<448;
 const sk=f>326?1:0;{const p=drP.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),q=Math.hypot(x,y)/.034;p.setZ(i,sk*.0042*Math.cos(q*9-f*.9)*(1-q*q));}drP.computeVertexNormals();}
 bones.forEach((b,i)=>{b.rotation.z+=0;b.position.y+=sk*.0006*Math.sin(f*1.3+i);});cg.forEach((m,i)=>{const k=Math.max(0,Math.sin(f*.22-i*.42));m.material.opacity=xr*k*ss(352,374,f);m.scale.setScalar(.018+.014*k);});
 wings.forEach(w=>w.rotation.z=w.s*(.35+.75*Math.sin(t*500*6.283)));
 // hero shard flies up and settles in front of the lens
 const hp=ss(452,560,f);HR.visible=f>440;HR.position.set(lerp(.27,.325,hp),lerp(.05,.36,hp),lerp(-.12,.12,hp));HR.rotation.set((1-hp)*5,(1-hp)*7+.12*Math.sin(f*.03),(1-hp)*3-.10);
 let c;if(f<205)c=K(f,[[0,[.36,.075,.13,.275,.058,-.13,40]],[60,[.42,.085,.10,.275,.062,-.13,40]],[92,[.47,.10,.12,.275,.065,-.13,42]],[205,[.10,.17,.17,.275,.065,-.13,46]]]);
 else if(f<436)c=K(f,[[205,[.10,.17,.17,.275,.065,-.13,46]],[240,[.55,.42,.55,.05,.5,-.7,52]],[300,[.42,1.40,-.45,-.36,1.35,-1.34,46]],[330,[.12,1.47,-.98,-.35,1.42,-1.35,42]],[372,[.045,1.46,-1.11,-.38,1.425,-1.335,36]],[436,[.03,1.49,-1.13,-.38,1.428,-1.335,35]]]);
 else c=K(f,[[436,[.03,1.49,-1.13,-.38,1.428,-1.335,35]],[456,[.34,1.30,.12,.1,.9,-.7,46]],[482,[.42,.60,.85,.25,.32,-.2,48]],[560,[.345,.37,.62,.325,.35,.12,36]],[660,[.335,.365,.50,.325,.345,.12,34]]]);
 const im=Math.exp(-Math.abs(f-326)/5)*(f>=326?.008:0);cam.position.set(c[0]+im*Math.sin(f*6),c[1]+im*Math.cos(f*7),c[2]);cam.fov=c[6];cam.lookAt(c[3],c[4],c[5]);cam.updateProjectionMatrix();
 begin(S,cam);
 if(f>=326&&f<332)fade('#bff4ff',.5*(1-(f-326)/6));
 g.save();g.fillStyle='rgba(13,6,32,.85)';g.strokeStyle='#ffe95a';g.lineWidth=6;g.beginPath();g.roundRect(225,215,630,140,34);g.fill();g.stroke();g.font='100px P8';g.fillStyle='#ffe95a';g.textBaseline='middle';g.textAlign='center';let x=315;for(const ch of t.toFixed(5)){g.fillText(ch,x,290);x+=ch==='.'?42:66;}g.font='46px P8';g.fillStyle='#fff';g.fillText('sec',x+18,302);g.restore();
 // compare card: the first reflection
 const ck=ss(588,600,f);if(ck>0){g.save();g.globalAlpha=ck;g.translate(lerp(-300,0,ck),0);g.fillStyle='#0d0620';g.strokeStyle='#fff';g.lineWidth=8;g.beginPath();g.roundRect(50,410,270,400,30);g.fill();g.stroke();g.save();g.beginPath();g.roundRect(62,422,246,320,22);g.clip();g.fillStyle='#6fa8ee';g.fillRect(50,410,270,340);g.drawImage(rc,118,455,134,268);g.restore();g.font='44px P8';g.textAlign='center';g.fillStyle='#ffe95a';g.fillText('0.390',185,792);g.restore();}
 caps(f,[{a:0,b:78,t:[['THIS GLASS HAS'],['0.00008 SECONDS LEFT','#ffe95a',1.1]],size:74},{a:100,b:192,t:[["IT'S ALREADY BROKEN."],['NOBODY CAN HEAR IT YET','#35e8ff']],size:70},
 {a:216,b:322,t:[['THE SOUND IS STILL'],['CROSSING THE ROOM','#ff7ad0',1.1]],size:80},{a:328,b:356,t:[['NOW.','#ffe95a',1.6]],size:100},{a:366,b:430,t:[['THE CRASH REACHES'],['HER EARDRUM','#ffb08a',1.2]],size:78,y:1420},
 {a:500,b:556,t:[['LOOK IN THIS SHARD','#35e8ff']],size:90,y:1470},{a:596,b:661,t:[['0.06 SECONDS LATER,'],["IT'S CLOSER",'#ff5a5a',1.55]],size:80,y:1450}]);
};window.ready=true;
