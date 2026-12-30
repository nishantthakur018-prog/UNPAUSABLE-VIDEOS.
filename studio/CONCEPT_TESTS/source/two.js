import {THREE,W,H,g,clamp,sm,ss,lerp,K,KL,rnd,hex,G,mk,box,sph,cyl,rock,glow,sky,pts,text,caps,begin,fade,pill,GT} from './lib.js';
import {RoundedBoxGeometry} from './node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js';
const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(40,W/H,.1,4000);const SK=sky(S);const V3=(...a)=>new THREE.Vector3(...a);
const R=60; // planet radius; everything starts above its north pole
// ---- phone parts (each becomes a rock)
const PH=new THREE.Group();S.add(PH);const parts=[];
function part(build,ex,ore){const q=new THREE.Group();PH.add(q);build(q);parts.push({q,ex:V3(...ex),ore});return q;}
const sc=document.createElement('canvas');sc.width=512;sc.height=1024;{const c=sc.getContext('2d');const a=c.createLinearGradient(0,0,512,1024);a.addColorStop(0,'#2b1b7a');a.addColorStop(.5,'#c23b9a');a.addColorStop(1,'#ffb04a');c.fillStyle=a;c.fillRect(0,0,512,1024);c.fillStyle='#fff';c.textAlign='center';c.font='120px P8';c.fillText('18:00',256,230);c.font='38px P8';c.fillText('TODAY',256,110);const cs=['#35e8ff','#ff5a7a','#7ae05a','#ffe95a','#ffffff','#a77bff','#ff9a3a','#4a8bff'];for(let i=0;i<8;i++){c.fillStyle=cs[i];c.beginPath();c.roundRect(48+(i%4)*110,680+(i/4|0)*130,88,88,24);c.fill();}}
part(q=>{mk(new RoundedBoxGeometry(1.86,3.86,.05,5,.02),0x10101c,{},q);const m=new THREE.Mesh(new THREE.PlaneGeometry(1.74,3.72),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(sc)}));m.position.z=.03;q.add(m);},[.25,.1,2.6],0xd8ecff);
part(q=>{const sh=new THREE.Shape();const rr=(s,w,h,k)=>{s.moveTo(-w+k,-h);s.lineTo(w-k,-h);s.quadraticCurveTo(w,-h,w,-h+k);s.lineTo(w,h-k);s.quadraticCurveTo(w,h,w-k,h);s.lineTo(-w+k,h);s.quadraticCurveTo(-w,h,-w,h-k);s.lineTo(-w,-h+k);s.quadraticCurveTo(-w,-h,-w+k,-h);};rr(sh,1,2,.25);const ho=new THREE.Path();rr(ho,.92,1.92,.2);sh.holes.push(ho);const ge=new THREE.ExtrudeGeometry(sh,{depth:.2,bevelEnabled:false,curveSegments:10});ge.translate(0,0,-.13);mk(ge,0xb9c4e6,{},q);},[0,0,0],0xc9604a);
part(q=>{mk(new RoundedBoxGeometry(.95,2.3,.12,4,.05),0x2c2c44,{},q);mk(box(.8,.3,.02),0xffe95a,{p:[0,.7,.07],px:1.5},q);mk(box(.3,.12,.03),0xffb03a,{p:[0,1.18,0],px:1.5},q);q.children[0].position.y=0;},[1.55,-1.5,1.3],0xe9e2ff);
parts[2].home=V3(.38,-.5,-.03);
part(q=>{mk(box(.7,3.2,.05),0x1f9a62,{},q);for(const [x,y,w,h,c] of [[0,1.0,.45,.45,0x20203a],[-.12,.3,.3,.4,0x30304c],[.18,-.2,.22,.3,0xffd34a],[0,-.8,.42,.3,0x20203a],[-.15,-1.3,.2,.2,0xffd34a]])mk(box(w,h,.07),c,{p:[x,y,.05],px:2},q);for(let i=0;i<22;i++)mk(box(.05,.03,.03),0xffd34a,{p:[(rnd()-.5)*.6,(rnd()-.5)*3,.04],outline:false},q);},[.3,-.1,1.25],0xff8a3a);
parts[3].home=V3(-.5,.1,-.03);
part(q=>{for(const y of [.32,-.32]){mk(cyl(.24,.24,.16),0x2a2a40,{p:[0,y,0],r:[Math.PI/2,0,0]},q);mk(cyl(.13,.13,.19),0x3f7bff,{p:[0,y,0],r:[Math.PI/2,0,0],px:2},q);}},[1.5,1.9,.6],0x9adfff);parts[4].home=V3(.5,1.3,-.05);
part(q=>{mk(new RoundedBoxGeometry(1.96,3.96,.05,5,.02),0x7a5cff,{},q);},[-.2,.1,-2.6],0xf2dca8);parts[5].home=V3(0,0,-.12);
parts.forEach((p,i)=>{p.home=p.home||V3(0,0,i?0:.06);p.rocks=new THREE.Group();S.add(p.rocks);for(let j=0;j<3;j++){const m=mk(rock(.42-.09*j,i*3+j,1,.2),j===1?0x6d5a72:p.ore,{},p.rocks);m.position.set((j-1)*.45,(j%2)*.3-.1,(rnd()-.5)*.4);}p.land=V3(Math.cos(i*1.05+.3)*(1.4+.4*(i%2)),0,Math.sin(i*1.05+.3)*(1.2)+.5);});
// ---- planet group
const PL=new THREE.Group();PL.position.set(0,-3.2-R,0);S.add(PL);
const plMat=new THREE.ShaderMaterial({uniforms:{h:{value:0},L:{value:V3(-.45,.75,.6).normalize()},t:{value:0}},vertexShader:'varying vec3 p,n;void main(){p=normalize(position);n=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 p,n;uniform float h,t;uniform vec3 L;
float hs(vec3 q){return fract(sin(dot(q,vec3(12.98,78.2,37.7)))*43758.54);}
float ns(vec3 q){vec3 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 q){return ns(q)*.5+ns(q*2.1)*.27+ns(q*4.3)*.15+ns(q*9.)*.08;}
void main(){float d=dot(n,L);float b=mix(.4,.72,smoothstep(-.12,-.08,d));b=mix(b,1.,smoothstep(.3,.34,d));float v=fb(p*2.4+3.1);
float ld=max(smoothstep(.49,.50,v),smoothstep(.93,.95,p.y));vec3 c=mix(vec3(.13,.42,.85),mix(vec3(.36,.72,.36),vec3(.78,.62,.38),smoothstep(.58,.6,v)),ld);c=mix(c,vec3(.55,.48,.5),smoothstep(.975,.985,p.y));
float cl=fb(p*3.+vec3(t,0.,t*.5)+9.);c=mix(c,vec3(1.),smoothstep(.56,.58,cl)*.9*(1.-smoothstep(.9,.95,p.y)));c*=b;
float w=fb(p*3.6+vec3(t*2.,t,0.));vec3 lv=w>.56?vec3(.30,.07,.12):w>.5?vec3(.85,.2,.08):w>.43?vec3(1.,.5,.1):vec3(1.,.86,.35);
float m=smoothstep(0.,.12,h*1.2-fb(p*5.));gl_FragColor=vec4(mix(c,lv,m),1.);}`});
const planet=new THREE.Mesh(new THREE.SphereGeometry(R,160,120),plMat);PL.add(planet);const halo=glow(0x5fb8ff,R*3.1,[0,0,0],PL,.55);const MT=new THREE.Group();MT.position.y=R;PL.add(MT);
function mtn(rad,h,seed,c){const q=new THREE.CylinderGeometry(rad*.12,rad,h,11,6,false),p=q.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i)/h+.5;const a=Math.atan2(p.getZ(i),p.getX(i));const k=1+.22*Math.sin(a*3+seed+y*3)+.14*Math.sin(a*7+seed*2+y*5);p.setX(i,p.getX(i)*k);p.setZ(i,p.getZ(i)*k);}const n=q.toNonIndexed();n.computeVertexNormals();const m=mk(n,c,{spec:false},MT);return m;}
const mine=new THREE.Group();MT.add(mine);const M0=mtn(5.5,8,1,0x7a6288);M0.position.set(0,2.4,-7.5);const c0=mtn(1.55,2.3,1,0xf4f0ff);c0.position.set(0,5.75,-7.5);for(let i=0;i<9;i++){const a=Math.PI+.12+i/8*(Math.PI-.24),d=12+(i%3)*4;const m=mtn(4+i%3,5+i%4*1.4,i+2,[0x6a5880,0x84668a,0x5c5078][i%3]);m.position.set(Math.cos(a)*d*1.1,1.3,Math.sin(a)*d*.8-6.5);}
for(let i=0;i<34;i++){const a=rnd()*6.28,d=3.2+rnd()*4;const x=Math.cos(a)*d,z=Math.sin(a)*d*.8+1.2;if(z<-2)continue;const s=.5+rnd()*.6;mk(new THREE.ConeGeometry(.35*s,1.1*s,8),0x2f9a63,{p:[x,.6*s+.0,z],px:2,spec:false},MT);}
const holes=parts.map(p=>{const m=mk(cyl(.62,.5,.04,20),0x2a1830,{p:[p.land.x,.03,p.land.z],px:2,spec:false},MT);return m;});
const veins=[];for(let i=0;i<26;i++){const a=.9+rnd()*1.35,y=rnd()*4.6;const rr=5.5*(1-y/9.2)*1.12;veins.push(mk(rock(.16+rnd()*.14,i,1,.2),parts[i%6].ore,{p:[Math.cos(a)*rr,y-1.2,-7.5+Math.sin(a)*rr],e:.4,px:2},MT));}
// ---- dust: starts on planet, swirls into a disc, collapses into a star
const C=PL.position.clone();const ND=5200,D=[];const dust=pts(ND,i=>{const u=rnd()*2-1,a=rnd()*6.283,q=Math.sqrt(1-u*u);const o={a:V3(q*Math.cos(a),u,q*Math.sin(a)).multiplyScalar(R*Math.cbrt(.55+.45*rnd())),ra:R*(.35+2.2*Math.sqrt(rnd())),th:rnd()*6.283,y:(rnd()-.5)*9,b:V3(q*Math.cos(a),u,q*Math.sin(a)),k:.35+rnd()*1.0};D.push(o);return {p:[0,0,0],c:[0xffb04a,0xff6a3a,0xc78aff,0x6fd0ff,0xffe9a8,0xff7ab8][i%6],s:.45+rnd()*1.3};},S);
const DP=dust.geometry.attributes.position;
const starM=new THREE.ShaderMaterial({uniforms:{t:{value:0},k:{value:1}},vertexShader:'varying vec3 p,n,v;void main(){p=normalize(position);vec4 m=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-m.xyz);gl_Position=projectionMatrix*m;}',fragmentShader:`varying vec3 p,n,v;uniform float t;float w(vec3 q){return sin(q.x*7.+2.*sin(q.y*5.+t))+sin(q.y*8.+2.*sin(q.z*6.-t))+sin(q.z*7.+2.*sin(q.x*5.+t*.7));}void main(){float k=w(p*1.3);float f=dot(n,v);vec3 c=k>.9?vec3(1.,1.,.88):k>-.4?vec3(1.,.88,.42):vec3(1.,.66,.2);c=mix(vec3(1.,.42,.12),c,smoothstep(.28,.36,f));gl_FragColor=vec4(c,1.);}`});
const star=new THREE.Mesh(sph(20,64,48),starM);star.position.copy(C);S.add(star);const sg=glow(0xffa040,150,[C.x,C.y,C.z],S,0),sg2=glow(0xfff0c0,60,[C.x,C.y,C.z],S,0);
const ring=new THREE.Mesh(new THREE.TorusGeometry(1,.02,12,120),new THREE.MeshBasicMaterial({color:0x9fd8ff,transparent:true,blending:2,depthWrite:false}));ring.position.copy(C);S.add(ring);
const stars=pts(900,()=>{const u=rnd()*2-1,a=rnd()*6.283,q=Math.sqrt(1-u*u),d=600;return{p:[d*q*Math.cos(a),d*u,d*q*Math.sin(a)],c:[0xffffff,0xbfd0ff,0xffe0c0][rnd()*3|0],s:1+rnd()*2}},S,0);
// phone outline for the last shot
window.N=660;
window.setFrame=f=>{
 const ex=ss(72,112,f), ore=ss(168,205,f), fall=clamp((f-228)/42), pull=ss(318,372,f);
 G.T.value.set(1,1,1);
 const sp=ss(320,365,f);SK.set(sp>0?new THREE.Color(0xffa86a).lerp(new THREE.Color(0x120a30),sp).getHex():new THREE.Color(0x35207a).lerp(new THREE.Color(0xffa86a),ss(215,260,f)).getHex(),new THREE.Color(new THREE.Color(0x140b3a).lerp(new THREE.Color(0x4a3a9a),ss(215,260,f)*(1-sp)).getHex()).lerp(new THREE.Color(0x05030f),sp).getHex());stars.material.uniforms.o.value=sp;
 PH.visible=f<206;PH.rotation.y=f<72?.55*Math.sin(f*.045+.6)-.15:lerp(.55*Math.sin(72*.045+.6)-.15,-.72,ss(72,110,f))+ (f-110>0?(f-110)*.0035:0);PH.rotation.x=.12;PH.rotation.z=-.06*(1-ex);
 parts.forEach((p,i)=>{const d=ss(72+i*2,108+i*2,f);p.q.position.copy(p.home).lerp(p.ex,d);p.q.rotation.set(0,0,0);const k=ss(168+i*3,190+i*3,f);p.q.rotation.y=k*3;p.q.scale.setScalar(Math.max(.001,1-k));
  p.rocks.visible=k>.05&&f<272;const w=PH.localToWorld(p.ex.clone());const u=clamp((f-228-i*3)/30);const e=u*u;p.rocks.position.set(lerp(w.x,p.land.x,sm(u)),lerp(w.y,-3.35,e),lerp(w.z,p.land.z,sm(u)));p.rocks.rotation.set(f*.03+i,f*.045,0);p.rocks.scale.setScalar(k*1.12);
  const cl=ss(258+i*3,276+i*3,f);holes[i].scale.set(1-cl+.001,1,1-cl+.001);holes[i].visible=cl<.98;});
 const showW=f>205;PL.visible=showW&&f<468;MT.visible=f<366;MT.scale.setScalar(1);
 PL.position.y=C.y-(1-ss(205,240,f))*9;
 veins.forEach((v,i)=>{const k=ss(262+i,274+i,f);v.scale.setScalar(k*(1+.15*Math.sin(f*.2+i))+.001);v.material.uniforms.uE.value=.35+.3*Math.sin(f*.15+i);});
 const heat=ss(382,420,f);plMat.uniforms.h.value=heat*1.05;plMat.uniforms.t.value=f*.004;planet.rotation.y=f*.004*sp;halo.material.color.set(heat>.4?0xff7a30:0x5fb8ff);halo.material.opacity=.55*sp;planet.scale.setScalar(1-ss(446,467,f)*.35);planet.visible=f<466;halo.visible=f<460;
 // dust
 dust.visible=f>440;const sw=ss(444,488,f),co=clamp((f-520)/34),ce=co*co*co;if(dust.visible){for(let i=0;i<ND;i++){const o=D[i];const th=o.th+(f-440)*.9/Math.sqrt(o.ra)*.35;const x=lerp(o.a.x,Math.cos(th)*o.ra,sw),z=lerp(o.a.z,Math.sin(th)*o.ra,sw),y=lerp(o.a.y,o.y,sw);
   const k=1-ce;const bl=Math.sin(clamp((f-514)/20)*3.14)*0;DP.setXYZ(i,C.x+x*k,C.y+y*k+(1-k)*0,C.z+z*k);}DP.needsUpdate=true;dust.material.uniforms.o.value=ss(440,452,f)*(1-ss(552,558,f));}
 const on=f>=554;star.visible=on;const pop=on?1+.5*Math.exp(-(f-554)/6)*Math.cos((f-554)*.35):0;star.scale.setScalar(pop);star.rotation.y=f*.01;starM.uniforms.t.value=f*.06;sg.material.opacity=on?.9:.45*ce;sg.scale.setScalar(on?150*pop:70+60*(1-ce));sg2.material.opacity=on?.55:ce*.8;
 ring.visible=f>=548&&f<590;const rk=(590-f)/42;ring.visible=f>520&&f<556;ring.scale.setScalar(Math.max(.1,150*(1-clamp((f-520)/34)**2)));ring.lookAt(cam.position);ring.material.opacity=.8;
 // camera: one single take
 const c=K(f,[[0,[0,.1,6.6,0,0,0]],[70,[0,.05,7.6,0,0,0]],[112,[.3,1.6,15.2,0,-.3,0]],[170,[-.4,1.7,14.2,0,-.3,0]],[215,[0,.6,13.4,0,-.4,0]],[262,[0,1.0,17.5,0,-.4,-3]],[318,[.8,1.0,19,0,.2,-4]],[378,[6,C.y+60,250,0,C.y,0]],[440,[-10,C.y+45,240,0,C.y,0]],[500,[-40,C.y+120,265,0,C.y,0]],[545,[-20,C.y+60,190,0,C.y,0]],[575,[0,C.y+5,118,0,C.y,0]],[660,[0,C.y,104,0,C.y,0]]]);
 const sh=f>=548&&f<575?Math.exp(-Math.abs(f-554)/6)*2:0;cam.position.set(c[0]+sh*Math.sin(f*7),c[1]+sh*Math.cos(f*9),c[2]);cam.lookAt(c[3],c[4],c[5]);
 begin(S,cam);
 if(f>=552&&f<566)fade('#fff',f<555?.9:1-(f-555)/11);
 // phone frame closes around the star
 const pk=ss(592,614,f);if(pk>0){g.save();const w=lerp(1500,660,pk),h=lerp(2700,1230,pk),x=W/2-w/2,y=880-h/2;g.fillStyle='rgba(12,6,34,'+(.82*pk)+')';g.beginPath();g.rect(0,0,W,H);g.roundRect(x,y,w,h,90);g.fill('evenodd');g.lineWidth=34;g.strokeStyle='#0d0620';g.beginPath();g.roundRect(x,y,w,h,90);g.stroke();g.lineWidth=20;g.strokeStyle='#b9c4e6';g.stroke();g.fillStyle='#0d0620';g.beginPath();g.roundRect(W/2-80,y+34,160,40,20);g.fill();g.restore();}
 // rewind badge + date
 const dates=[[0,'TODAY'],[84,'1 YEAR AGO'],[172,'A FEW YEARS AGO'],[262,'MILLIONS OF YEARS AGO'],[384,'4.5 BILLION YEARS AGO'],[452,'BEFORE EARTH EXISTED'],[556,'BEFORE THE SUN']];let d=dates[0][1];for(const q of dates)if(f>=q[0])d=q[1];
 if(f<592){pill('◀◀  '+d,250,'#ff5ad0',50);}
 caps(f,[{a:0,b:70,t:[['YOUR PHONE,'],['PLAYED BACKWARDS','#ffe95a',1.15]],size:84,y:1500},{a:92,b:166,t:[['IT COMES APART'],['PIECE BY PIECE','#35e8ff']],size:82,y:1520},{a:184,b:250,t:[['EVERY PIECE'],['WAS A ROCK','#ff9a4a',1.2]],size:88,y:1500},{a:268,b:326,t:[['DEEP INSIDE'],['A MOUNTAIN','#35e8ff',1.2]],size:88,y:1500},{a:392,b:446,t:[['EARTH WAS'],['A BALL OF LAVA','#ff9a4a',1.2]],size:88,y:1500},{a:464,b:524,t:[['AND BEFORE THAT,'],['JUST DUST','#c79aff',1.25]],size:86,y:1500},{a:562,b:592,t:[['FROM DYING STARS','#ffe95a']],size:96,y:1500},{a:606,b:661,t:[["YOU'RE HOLDING"],['STARDUST','#ffe95a',1.5]],size:88,y:1570}]);
};window.ready=true;
