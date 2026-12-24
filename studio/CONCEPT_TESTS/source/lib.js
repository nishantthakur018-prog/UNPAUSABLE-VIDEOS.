import * as THREE from 'three';
export {THREE};
THREE.ColorManagement.enabled=false;
export const W=1080,H=1920;
export const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
r.outputColorSpace=THREE.LinearSRGBColorSpace; r.setPixelRatio(1); r.setSize(W,H);
export const out=document.createElement('canvas'); out.width=W; out.height=H; document.body.appendChild(out);
export const g=out.getContext('2d');
await new FontFace('P8','url(p8.woff2)').load().then(f=>document.fonts.add(f));
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), sm=x=>{x=clamp(x);return x*x*(3-2*x)}, lerp=(a,b,t)=>a+(b-a)*t;
export const ss=(a,b,x)=>sm((x-a)/(b-a));
export function K(f,k){if(f<=k[0][0])return k[0][1];for(let i=0;i<k.length-1;i++)if(f<=k[i+1][0]){const t=sm((f-k[i][0])/(k[i+1][0]-k[i][0]));const a=k[i][1],b=k[i+1][1];return Array.isArray(a)?a.map((v,j)=>lerp(v,b[j],t)):lerp(a,b,t);}return k[k.length-1][1];}
export function KL(f,k){if(f<=k[0][0])return k[0][1];for(let i=0;i<k.length-1;i++)if(f<=k[i+1][0])return lerp(k[i][1],k[i+1][1],(f-k[i][0])/(k[i+1][0]-k[i][0]));return k[k.length-1][1];}
let sd=7; export const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
export const hex=h=>new THREE.Vector3((h>>16&255)/255,(h>>8&255)/255,(h&255)/255);
export const G={L:{value:new THREE.Vector3(-.5,.85,.55)},T:{value:new THREE.Vector3(1,1,1)},F:{value:hex(0x1a1040)},D:{value:0},WC:{value:new THREE.Vector3()},WR:{value:-9}};
const VS=`varying vec3 vN,vV,vW;void main(){vW=(modelMatrix*vec4(position,1.)).xyz;vec4 mv=modelViewMatrix*vec4(position,1.);vN=normalMatrix*normal;vV=-mv.xyz;gl_Position=projectionMatrix*mv;}`;
const FS=`varying vec3 vN,vV,vW;uniform vec3 uWC;uniform float uWR;uniform vec3 uC,uL,uT,uF,uRim;uniform float uE,uS,uA,uD;
void main(){vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 V=normalize(vV),L=normalize(mat3(viewMatrix)*uL);
float d=dot(N,L);float b=mix(.52,.78,smoothstep(-.17,-.13,d));b=mix(b,1.,smoothstep(.33,.37,d));
vec3 c=uC*b;c=mix(c,c*vec3(.72,.66,1.05),(1.-b)*1.4);float s=dot(N,normalize(L+V));
c=mix(c,vec3(1.),uS*.9*smoothstep(.972,.98,s));float rim=1.-max(dot(N,V),0.);c+=uRim*uS*.45*smoothstep(.70,.76,rim)*step(d,.55);
c=c*uT+uC*uE;if(uWR>0.){float w=uWR-distance(vW,uWC);c=mix(c,vec3(.75,1.,1.),smoothstep(-.012,0.,w)*(1.-smoothstep(.02,.034,w)));for(int i=1;i<5;i++){float q=abs(w-.085*float(i));c=mix(c,vec3(.45,.85,1.),(1.-smoothstep(.006,.016,q))*(.62-.12*float(i)));}c+=vec3(.10,.16,.30)*smoothstep(0.,.02,w)*(1.-smoothstep(.02,.5,w));}c=mix(uF,c,exp(-uD*length(vV)));gl_FragColor=vec4(c,uA);}`;
const OV=`uniform float uP;void main(){vec4 cp=projectionMatrix*modelViewMatrix*vec4(position,1.);vec3 n=normalMatrix*normal;vec2 o=normalize((projectionMatrix*vec4(n,0.)).xy+1e-5);cp.xy+=o*uP*cp.w*vec2(1.78,1.);gl_Position=cp;}`;
export function mat(c,o={}){return new THREE.ShaderMaterial({vertexShader:VS,fragmentShader:FS,side:o.ds?2:0,transparent:o.a!==undefined,depthWrite:o.a===undefined,uniforms:{uC:{value:hex(c)},uE:{value:o.e||0},uS:{value:o.spec===false?0:1},uRim:{value:hex(o.rim||0x66c8ff)},uA:{value:o.a??1},uL:G.L,uT:G.T,uF:G.F,uD:G.D,uWC:G.WC,uWR:G.WR}});}
export function mk(geo,c,o={},parent){const m=new THREE.Mesh(geo,mat(c,o));if(o.outline!==false){const om=new THREE.ShaderMaterial({vertexShader:OV,fragmentShader:'void main(){gl_FragColor=vec4(.06,.03,.13,1.);}',side:1,uniforms:{uP:{value:(o.px||3)*2/H}}});m.ol=new THREE.Mesh(geo,om);m.add(m.ol);}
 if(o.p)m.position.set(...o.p);if(o.r)m.rotation.set(...o.r);if(o.s)Array.isArray(o.s)?m.scale.set(...o.s):m.scale.setScalar(o.s);parent.add(m);return m;}
export const box=(x,y,z)=>new THREE.BoxGeometry(x,y,z), sph=(q,a=32,b=24)=>new THREE.SphereGeometry(q,a,b), cyl=(a,b,h,n=28,o=false)=>new THREE.CylinderGeometry(a,b,h,n,1,o);
export function rock(q,seed=1,n=1,amp=.25){const geo=new THREE.IcosahedronGeometry(q,n),p=geo.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i);const k=1+amp*Math.sin(x/q*3.1+seed*7)*Math.cos(y/q*2.7+seed*3)+amp*.6*Math.sin(z/q*4.3+seed*5);p.setXYZ(i,x*k,y*k,z*k);}geo.computeVertexNormals();return geo;}
const gc=document.createElement('canvas');gc.width=gc.height=128;{const c=gc.getContext('2d'),q=c.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(.25,'rgba(255,255,255,.5)');q.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=q;c.fillRect(0,0,128,128);}
export const GT=new THREE.CanvasTexture(gc);
export function glow(c,s,p,parent,a=1){const m=new THREE.Sprite(new THREE.SpriteMaterial({map:GT,color:c,transparent:true,opacity:a,blending:2,depthWrite:false}));m.scale.setScalar(s);m.position.set(...p);parent.add(m);return m;}
export function sky(parent){const m=new THREE.Mesh(new THREE.SphereGeometry(900,32,24),new THREE.ShaderMaterial({side:1,depthWrite:false,uniforms:{a:{value:hex(0)},b:{value:hex(0)}},vertexShader:'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 p;uniform vec3 a,b;void main(){gl_FragColor=vec4(mix(a,b,smoothstep(-.15,.55,p.y)),1.);}'}));m.renderOrder=-9;m.frustumCulled=false;parent.add(m);m.set=(x,y)=>{m.material.uniforms.a.value=hex(x);m.material.uniforms.b.value=hex(y);};return m;}
export function pts(n,fn,parent,op=1){const p=new Float32Array(n*3),c=new Float32Array(n*3),s=new Float32Array(n);for(let i=0;i<n;i++){const o=fn(i);p.set(o.p,i*3);const h=hex(o.c);c.set([h.x,h.y,h.z],i*3);s[i]=o.s;}
 const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.BufferAttribute(p,3));q.setAttribute('col',new THREE.BufferAttribute(c,3));q.setAttribute('sz',new THREE.BufferAttribute(s,1));
 const m=new THREE.Points(q,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{o:{value:op}},vertexShader:'attribute vec3 col;attribute float sz;varying vec3 c;void main(){c=col;vec4 v=modelViewMatrix*vec4(position,1.);gl_PointSize=clamp(sz*1900./-v.z,2.,60.);gl_Position=projectionMatrix*v;}',fragmentShader:'varying vec3 c;uniform float o;void main(){float d=length(gl_PointCoord-.5);if(d>.5)discard;gl_FragColor=vec4(c,o*smoothstep(.5,.35,d));}'}));m.frustumCulled=false;parent.add(m);return m;}
export function text(t,x,y,size,col,o={}){g.save();g.font=`${size}px P8`;g.textAlign=o.align||'center';g.textBaseline='middle';g.lineJoin='round';g.globalAlpha=o.a??1;const w=g.measureText(t).width;if(w>980){size*=980/w;g.font=`${size}px P8`;}
 g.lineWidth=size*.26;g.strokeStyle='#0d0620';g.strokeText(t,x,y+size*.05);g.fillStyle=col;g.fillText(t,x,y);g.restore();}
export function caps(f,list){for(const c of list){if(f<c.a||f>=c.b)continue;const u=c.a===0?1:clamp((f-c.a)/6),k=1+.18*Math.sin(u*Math.PI)*(1-u*.4),al=Math.min(c.a===0?1:clamp((f-c.a+1)/4),clamp((c.b-f)/4));const sz=c.size||84,lh=sz*1.16;
 c.t.forEach((l,i)=>text(l[0],W/2,(c.y||1390)+i*lh,sz*(l[2]||1)*(u<1?.8+.2*k*u+.0:1),l[1]||'#fff',{a:al}));}}
export function begin(S,cam){cam.updateMatrixWorld();r.render(S,cam);g.drawImage(r.domElement,0,0);const q=g.createLinearGradient(0,0,0,H);q.addColorStop(0,'rgba(8,3,24,.45)');q.addColorStop(.22,'rgba(8,3,24,0)');q.addColorStop(.66,'rgba(8,3,24,0)');q.addColorStop(1,'rgba(8,3,24,.5)');g.fillStyle=q;g.fillRect(0,0,W,H);}
export function fade(c,a){if(a<=0)return;g.globalAlpha=a;g.fillStyle=c;g.fillRect(0,0,W,H);g.globalAlpha=1;}
export function pill(t,y,col='#35e8ff',size=44){g.save();g.font=`${size}px P8`;const w=g.measureText(t).width+60;g.fillStyle='rgba(13,6,32,.82)';g.strokeStyle=col;g.lineWidth=5;g.beginPath();g.roundRect(W/2-w/2,y-size*.8,w,size*1.6,size*.8);g.fill();g.stroke();g.textAlign='center';g.textBaseline='middle';g.fillStyle='#fff';g.fillText(t,W/2,y+2);g.restore();}
