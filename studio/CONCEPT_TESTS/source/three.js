import {THREE,W,H,g,clamp,sm,ss,lerp,K,KL,rnd,hex,G,mk,box,sph,cyl,rock,glow,sky,pts,text,caps,begin,fade} from './lib.js';
const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(40,W/H,.05,3000);const V3=(...a)=>new THREE.Vector3(...a);
const A=new THREE.Group(),B=new THREE.Group();S.add(A,B);const SK=sky(S);
const star=pts(700,()=>{const a=rnd()*6.283,y=.05+rnd()*.9,q=Math.sqrt(1-y*y);return{p:[700*q*Math.cos(a),700*y,700*q*Math.sin(a)],c:0xffffff,s:.8+rnd()*1.6}},S,.9);
// aurora
const AU=[];for(let k=0;k<3;k++){const q=new THREE.PlaneGeometry(900,190,160,1);const m=new THREE.Mesh(q,new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:2,blending:2,uniforms:{t:{value:0},c:{value:hex([0x3affa0,0x46d8ff,0xb060ff][k])},k:{value:k*2.1}},vertexShader:'varying vec2 u;uniform float t,k;void main(){u=uv;vec3 p=position;p.z+=60.*sin(p.x*.011+t+k)+25.*sin(p.x*.031-t*1.3+k);p.y+=22.*sin(p.x*.008+t*.7+k*2.);gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}',fragmentShader:'varying vec2 u;uniform float t,k;uniform vec3 c;void main(){float r=.55+.45*sin(u.x*90.+6.*sin(u.x*17.+t)+k);float a=smoothstep(0.,.12,u.y)*pow(1.-u.y,1.6)*r*smoothstep(0.,.15,u.x)*smoothstep(1.,.85,u.x);gl_FragColor=vec4(c,a*.75);}'}));m.position.set(-60+60*k,150+36*k,-430-40*k);A.add(m);AU.push(m);}
// snow ground
const hgt=(x,z)=>.10*Math.sin(x*.35+z*.2)+.07*Math.sin(x*.9-z*.5)+.0*x+ (z<-14?(-14-z)*.02*(1+Math.sin(x*.08)):0);
const gq=new THREE.PlaneGeometry(420,320,210,200);gq.rotateX(-Math.PI/2);gq.translate(0,0,-40);{const p=gq.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,hgt(p.getX(i),p.getZ(i)));gq.computeVertexNormals();}
mk(gq,0xdfe6ff,{outline:false,spec:false},A);
for(let i=0;i<13;i++){const h=18+rnd()*26;const q=rock(h,i+2,2,.3);const m=mk(q,0x7c82c4,{spec:false,px:2,p:[-170+i*28,-h*.35,-175-rnd()*40],s:[1.3,.85,1]},A);}
for(let i=0;i<20;i++){const x=(rnd()-.5)*90,z=-6-rnd()*30;if(Math.abs(z)<4)continue;mk(rock(.3+rnd()*.7,i,1,.25),0x9aa2d8,{spec:false,p:[x,hgt(x,z)+.1,z]},A);}
// ---- mammoth (faces +x)
const M=new THREE.Group();A.add(M);const F1=0x8a4f34,F2=0x6b3a2a,F3=0xa8623c;
const body=new THREE.Group();M.add(body);
mk(sph(1),F1,{s:[1.45,1.05,.85],p:[0,2.15,0],spec:false,px:4},body);mk(sph(.8),F1,{s:[1,1,.9],p:[.75,2.75,0],spec:false,px:4},body);mk(sph(.7),F2,{s:[1,1,.95],p:[-1.05,2.0,0],spec:false,px:4},body);
// hair skirts
for(let k=0;k<3;k++)for(let i=0;i<30;i++){const a=i/30*6.283+k*.1;const x=Math.cos(a)*(1.42-.05*k),z=Math.sin(a)*(.82-.03*k);const l=.75+.22*Math.sin(i*2.7+k)+.1*k;const y=1.45+.42*k+.12*Math.cos(a);const h=mk(new THREE.ConeGeometry(.17,l,7),[F2,F1,F3][k],{p:[x,y,z],r:[Math.PI-.16*Math.sin(a),0,-.16*Math.cos(a)],spec:false,px:2.5},body);h.userData={a:i+k*5};}
const HD=new THREE.Group();HD.position.set(1.5,2.75,0);M.add(HD);
mk(sph(.72),F1,{s:[.9,1.05,.85],p:[.15,.05,0],spec:false,px:4},HD);mk(sph(.48),F2,{s:[.95,1,.9],p:[.05,.72,0],spec:false,px:4},HD);
for(let i=0;i<14;i++){const a=i/14*6.283;mk(new THREE.ConeGeometry(.12,.5,6),F2,{p:[.05+Math.cos(a)*.3,.95-.1*Math.abs(Math.sin(a)),Math.sin(a)*.3],r:[.6*Math.sin(a),0,-.6*Math.cos(a)],spec:false,px:2},HD);}
const ears=[];for(const s of [-1,1]){const e=new THREE.Group();e.position.set(-.12,.15,s*.55);HD.add(e);mk(sph(.3),F2,{s:[.7,1,.25],p:[-.1,-.12,s*.1],spec:false,px:3},e);e.s=s;ears.push(e);
 const c=new THREE.CatmullRomCurve3([V3(.5,-.35,s*.3),V3(.85,-1.05,s*.5),V3(1.55,-1.45,s*.72),V3(2.25,-1.15,s*.68),V3(2.5,-.45,s*.42),V3(2.35,.0,s*.2)]);const q=new THREE.TubeGeometry(c,60,.12,14),p=q.attributes.position;const ce=c.getSpacedPoints(60);for(let i=0;i<=60;i++){const k=1-.8*Math.pow(i/60,1.6);for(let j=0;j<=14;j++){const n=i*15+j;p.setXYZ(n,ce[i].x+(p.getX(n)-ce[i].x)*k,ce[i].y+(p.getY(n)-ce[i].y)*k,ce[i].z+(p.getZ(n)-ce[i].z)*k);}}q.computeVertexNormals();mk(q,0xfff0d0,{px:3},HD);
 mk(sph(.17),F2,{p:[.62,.12,s*.43],s:[.7,1,.6],spec:false,px:2},HD);mk(sph(.10,32,24),0xe8a24a,{p:[.71,.13,s*.475],px:2},HD);mk(sph(.065),0x140a20,{p:[.752,.13,s*.523],outline:false},HD);mk(sph(.02),0xffffff,{p:[.78,.165,s*.573],outline:false,e:1},HD);
}
const lids=[-1,1].map(s=>mk(sph(.118),F1,{p:[.71,.13,s*.475],spec:false,px:2,s:[1,1,1]},HD));
const TR=[];{let par=HD;for(let i=0;i<13;i++){const j=new THREE.Group();j.position.set(i?0:.72,i?-.2:-.12,0);par.add(j);const w=.27*(1-.055*i);mk(sph(w,20,14),i%2?F2:F1,{s:[1,.75,1],spec:false,px:3},j);TR.push(j);par=j;}}
const LG=[];for(const [x,z] of [[.85,.45],[.85,-.45],[-.9,.45],[-.9,-.45]]){const h=new THREE.Group();h.position.set(x,1.6,z);M.add(h);mk(cyl(.36,.31,1.0,16),F2,{p:[0,-.4,0],spec:false,px:4},h);const k=new THREE.Group();k.position.y=-.85;h.add(k);mk(cyl(.31,.35,.75,16),F2,{p:[0,-.33,0],spec:false,px:4},k);for(let i=0;i<3;i++)mk(sph(.08),0xe8d2b0,{p:[.29,-.64,(i-1)*.15],px:2},k);h.k=k;LG.push(h);}
const tail=mk(new THREE.ConeGeometry(.12,1.1,8),F2,{p:[-1.75,2.0,0],r:[0,0,2.8],spec:false},body);
const prints=[];for(let i=0;i<90;i++){const x=-i*.62-1.2,z=(i%2?.42:-.42);prints.push(mk(cyl(.3,.24,.02,18),0x8f9ade,{outline:false,spec:false,p:[x,hgt(x,z)+.015,z]},A));}
const snow=pts(900,()=>({p:[0,0,0],c:0xffffff,s:.03+rnd()*.045}),A,.85),SN=[];for(let i=0;i<900;i++)SN.push([(rnd()-.5)*26,rnd()*12,(rnd()-.5)*26,.6+rnd()*.9,rnd()*6]);
const puff=[];for(let i=0;i<14;i++)puff.push(glow(0xdff0ff,1,[0,0,0],A,0));
// ---- pyramids
{const sand=new THREE.PlaneGeometry(900,700,90,60);sand.rotateX(-Math.PI/2);const p=sand.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,1.2*Math.sin(p.getX(i)*.05+p.getZ(i)*.03)+.6*Math.sin(p.getX(i)*.12));sand.computeVertexNormals();mk(sand,0xffb35a,{outline:false,spec:false,p:[0,-1.5,-150]},B);
 for(const [x,z,s] of [[-22,-120,46],[42,-165,44],[78,-205,26]]){for(let i=0;i<30;i++){const w=s*(1-i/30);mk(box(w*1.6,s/30+.02,w*1.6),i>26?0xffe9b0:0xf0a04a,{p:[x,i*s/30+.5,z],r:[0,.5,0],spec:false,outline:i%1===0&&i<1},B);}const e=mk(new THREE.ConeGeometry(s*1.13,s,4),0xf6ab52,{p:[x,s/2,z],r:[0,.5+Math.PI/4,0],spec:false,px:3},B);e.visible=false;}
 const sun=new THREE.Mesh(new THREE.CircleGeometry(34,60),new THREE.MeshBasicMaterial({color:0xfff0b0}));sun.position.set(25,52,-420);B.add(sun);glow(0xff8a4a,240,[25,52,-425],B,.8);
 for(let k=0;k<6;k++){const q=new THREE.Group();q.position.set(-22+k*4.4,-.4,40-k*1.6);B.add(q);mk(cyl(.32,.5,1.5,14),[0xf4ead8,0x3aa8c8,0xd8583a][k%3],{p:[0,.8,0],px:2},q);mk(sph(.32),0x8a5238,{p:[0,1.85,0],px:2},q);mk(sph(.34),0x1a1020,{p:[0,1.95,-.05],px:1},q);q.k=k;(B.w=B.w||[]).push(q);}}
window.N=690;
window.setFrame=f=>{
 const py=f>=236&&f<318;A.visible=!py;B.visible=py;star.visible=!py;
 if(py){G.L.value.set(.55,.6,-.25);G.T.value.set(1.05,.95,.95);G.F.value.copy(hex(0xff8a5a));G.D.value=.0022;SK.set(0xff9a55,0x7a3a90);}
 else{G.L.value.set(-.35,.8,.45);G.T.value.set(.74,.80,1.08);G.F.value.copy(hex(0x37489c));G.D.value=f>500?.0045:.006;SK.set(0x35509c,0x0a0a34);}
 AU.forEach(m=>m.material.uniforms.t.value=f*.02);
 // walk
 const wv=f<395?1:1-ss(395,412,f);const go=f>=525?ss(525,545,f):0;const dist=f<395?f*.022:395*.022+.022*8*ss(395,412,f)+(f>=525?(f-525)*.022*go:0);M.position.x=dist;const ph=dist*3.0;
 const amp=wv+go;LG.forEach((h,i)=>{const p=ph+[0,Math.PI,Math.PI*1.5,Math.PI*.5][i];h.rotation.z=.34*Math.sin(p)*amp;h.k.rotation.z=-.42*Math.max(0,Math.cos(p))*amp;});
 body.position.y=.05*Math.sin(ph*2)*amp;const call=ss(410,428,f)*(1-ss(468,492,f));const sad=ss(492,520,f);HD.position.y=2.75+.05*Math.sin(ph*2+.5)*amp;HD.rotation.z=.05*Math.sin(ph)*amp+.38*call-.22*sad*(1-go);
 TR.forEach((j,i)=>{const rest=i<2?.10:(i>8?.20:.02)+.035*Math.sin(f*.05-i*.35);j.rotation.z=lerp(rest,i<2?.75:.16+.02*Math.sin(f*.8-i),call);});
 ears.forEach(e=>{e.rotation.y=e.s*(.12*Math.sin(f*.09)+.4*call);});body.children.forEach(h=>{if(h.userData.a!==undefined)h.rotation.y=.12*Math.sin(f*.11+h.userData.a*.5);});tail.rotation.z=2.8+.12*Math.sin(f*.07);
 const bk=f<200?Math.max(0,1-Math.abs(f-46)/5):0;lids.forEach((l,i)=>{l.visible=bk>.02;l.scale.setScalar(.6+.42*bk);});
 prints.forEach((p,i)=>{p.position.x=Math.floor(dist/.62)*.62-i*.62-.7+(i%2?0:.0);const z=((i+Math.floor(dist/.62))%2?.42:-.42);p.position.z=z;p.position.y=hgt(p.position.x,z)+.012;p.scale.setScalar(Math.max(.05,1-i/90*.75));});
 {const P=snow.geometry.attributes.position,cx=cam.position.x*.0+dist+1;for(let i=0;i<900;i++){const o=SN[i];P.setXYZ(i,cx+((o[0]-f*.05*o[3]+1300)%26)-13,((o[1]-f*.022*o[3]+1200)%12),o[2]+.4*Math.sin(f*.03+o[4]));}P.needsUpdate=true;}
 // breath from the raised trunk
 const tip=new THREE.Vector3();TR[12].updateWorldMatrix(true,false);tip.setFromMatrixPosition(TR[12].matrixWorld);puff.forEach((m,i)=>{const t=((f-428)-i*3)/34;const on=f>=428&&t>0&&t<1;m.visible=on;if(on){m.position.set(tip.x+t*1.2+.15*i%3,tip.y+t*1.5+.1*Math.sin(i),tip.z+.3*Math.sin(i*2));m.scale.setScalar(.4+t*1.7);m.material.opacity=.42*(1-t);}});
 // cameras
 let c;const d=dist;
 if(f<236)c=K(f,[[0,[d+2.95,3.1,2.15,d+2.2,2.88,.45,24]],[58,[d+3.1,3.1,2.6,d+2.2,2.85,.4,26]],[125,[d+4.6,2.2,9.5,d+.8,2.5,0,40]],[236,[d+3.2,1.5,11.5,d+.8,2.7,0,42]]]);
 else if(f<318)c=K(f,[[236,[-16,7,84,-6,16,-140,44]],[318,[-4,11,70,-2,16,-140,44]]]);
 else if(f<492)c=K(f,[[318,[d+7.5,1.0,7.6,d+1.6,2.7,0,44]],[405,[d+6.8,.9,8.4,d+1.9,2.8,0,45]],[492,[d+6.6,.8,9.4,d+2.0,3.3,0,46]]]);
 else c=K(f,[[492,[d+2,4,17,d,2.2,0,42]],[570,[d-3,8,38,d-1,2.6,0,42]],[690,[d-6,11,62,d-2,4.5,0,42]]]);
 const hh=.012*Math.sin(f*.13);cam.position.set(c[0],c[1]+hh,c[2]);cam.fov=c[6];cam.lookAt(c[3],c[4],c[5]);cam.updateProjectionMatrix();
 begin(S,cam);
 for(const q of [236,318,492])if(f>=q-4&&f<q+6)fade('#0a0628',1-Math.abs(f-q)/6);
 if(f>=232)0;
 if(f<560)text('imagined scene · based on fossil evidence',W/2,1800,32,'#cfd8ff',{a:.75});
 caps(f,[{a:0,b:56,t:[['NO HUMAN EVER'],['SAW THIS MOMENT','#ffe95a',1.1]],size:86,y:1480},{a:76,b:146,t:[['THE LAST'],['MAMMOTH ON EARTH','#35e8ff',1.1]],size:88,y:1480},{a:156,b:230,t:[['ALONE ON AN ARCTIC ISLAND'],['4,000 YEARS AGO','#ffe95a',1.25]],size:66,y:1500},{a:246,b:314,t:[['THE PYRAMIDS'],['WERE ALREADY BUILT','#ffe95a']],size:84,y:1500},{a:416,b:482,t:[['IT CALLED OUT','#35e8ff']],size:100,y:1540},{a:512,b:578,t:[['NOTHING ANSWERED']],size:88,y:1500},{a:596,b:691,t:[['NOBODY SAW THIS.'],['UNTIL NOW.','#ffe95a',1.2]],size:92,y:1480}]);
 if(f>676)fade('#000',(f-676)/14*.9);
};window.ready=true;
