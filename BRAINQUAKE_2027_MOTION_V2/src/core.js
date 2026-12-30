// Engine: every frame is a pure function of time. Immediate-mode: a scene calls text()/rr()/caps() each sub-frame; what it does not call is hidden.
import * as THREE from 'three';
import GL from './glyphs.json';
THREE.ColorManagement.enabled=false;
export const W=1080,H=1920,FOV=40,D0=960/Math.tan(FOV*Math.PI/360);
export const INK='#F4F1EC',DK='#0B0B0D',ACC='#FF5630',VIO='#7C5CFF',BLU='#2346FF',LG='#F1F0EE',NAVY='#0A1040';
// ---------- maths and easing (named, so the timeline can refer to them)
export const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k,TAU=6.283185307;
export const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
export const EASE={lin:x=>x,out2:x=>1-(1-x)**2,out3:x=>1-(1-x)**3,out4:x=>1-(1-x)**4,outX:x=>x>=1?1:1-2**(-10*x),in2:x=>x*x,in3:x=>x**3,in4:x=>x**4,inX:x=>x<=0?0:2**(10*(x-1)),io3:x=>x<.5?4*x**3:1-(-2*x+2)**3/2,io4:x=>x<.5?8*x**4:1-(-2*x+2)**4/2,io5:x=>x<.5?16*x**5:1-(-2*x+2)**5/2,ioS:x=>x*x*(3-2*x),
 back:x=>{const c=1.4;return 1+(c+1)*(x-1)**3+c*(x-1)**2}};
export const fr=t=>Math.floor(t*30+.02)/30; // counters change once per frame, never inside the blur
export const P=(t,a,d)=>cl((t-a)/d);
export const spr=(t,a,z=.62,f=2.2)=>{const x=t-a;if(x<=0)return 0;const w=TAU*f,wd=w*Math.sqrt(1-z*z);return 1-Math.exp(-z*w*x)*(Math.cos(wd*x)+z*w/wd*Math.sin(wd*x))};
const _h={};export const rgb=c=>_h[c]||(_h[c]=[0,1,2].map(i=>parseInt(c.length===4?c[i+1]+c[i+1]:c.slice(1+i*2,3+i*2),16)/255));
export const mc=(a,b,k)=>{const x=typeof a==='string'?rgb(a):a,y=typeof b==='string'?rgb(b):b;k=cl(k);return[mix(x[0],y[0],k),mix(x[1],y[1],k),mix(x[2],y[2],k)]};
const C3=c=>typeof c==='string'?rgb(c):c;
// ---------- renderer, targets
const cv=document.getElementById('film');export const QS=+(new URLSearchParams(location.search).get('q')||1);
cv.width=Math.round(W*QS);cv.height=Math.round(H*QS);
const R=new THREE.WebGLRenderer({canvas:cv,antialias:false,preserveDrawingBuffer:true,alpha:false});R.setPixelRatio(1);R.setSize(cv.width,cv.height,false);R.outputColorSpace=THREE.LinearSRGBColorSpace;R.autoClear=false;R.sortObjects=true;
const RT=(s,ty,dep)=>new THREE.WebGLRenderTarget(Math.round(W*QS*s),Math.round(H*QS*s),{type:ty,depthBuffer:!!dep,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter});
const rtS=RT(1,THREE.UnsignedByteType,true),rtA=RT(1,THREE.HalfFloatType),b1=RT(.25,THREE.HalfFloatType),b2=RT(.25,THREE.HalfFloatType),c1=RT(.0833,THREE.HalfFloatType),c2=RT(.0833,THREE.HalfFloatType);
for(const r of[rtA,b1,c1])r.texture.wrapS=r.texture.wrapT=THREE.MirroredRepeatWrapping; // lens curve never shows an edge
const cam=new THREE.PerspectiveCamera(FOV,W/H,8,60000),scene=new THREE.Scene();
const qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),qs=new THREE.Scene(),quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2));quad.frustumCulled=false;qs.add(quad);
const VQ='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const SM=(f,u,o={})=>new THREE.ShaderMaterial({vertexShader:VQ,fragmentShader:f,uniforms:u,depthTest:false,depthWrite:false,...o});
const pass=(m,t)=>{quad.material=m;R.setRenderTarget(t);R.render(qs,qc)};
// background: vertical gradient plus up to three soft lights
const V3=()=>new THREE.Vector3(),V4=()=>new THREE.Vector4();
const bgM=SM(`varying vec2 v;uniform vec3 a,b,m;uniform vec4 gp[3];uniform vec3 gc[3];void main(){float y=v.y;vec3 c=y>.5?mix(m,a,(y-.5)*2.):mix(b,m,y*2.);vec2 p=(v-.5)*vec2(1080.,1920.);for(int i=0;i<3;i++){float d=length(p-gp[i].xy)/max(gp[i].z,1.);float q=exp(-d*d*2.2)*gp[i].w;c=mix(c,gc[i],q);}gl_FragColor=vec4(c,1.);}`,{a:{value:V3()},b:{value:V3()},m:{value:V3()},gp:{value:[V4(),V4(),V4()]},gc:{value:[V3(),V3(),V3()]}});
const addM=SM('varying vec2 v;uniform sampler2D s;uniform float k;void main(){gl_FragColor=vec4(texture2D(s,v).rgb*k,1.);}',{s:{value:null},k:{value:1}},{blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,blendEquation:THREE.AddEquation,transparent:true});
const brM=SM('varying vec2 v;uniform sampler2D s;uniform float th;void main(){vec3 c=texture2D(s,v).rgb;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(th,th+.35,l),1.);}',{s:{value:null},th:{value:.6}});
const blM=SM('varying vec2 v;uniform sampler2D s;uniform vec2 d;void main(){vec3 c=texture2D(s,v).rgb*.2;float w=.2;for(int i=1;i<8;i++){float f=float(i),q=.2*exp(-f*f/18.);c+=(texture2D(s,v+d*f).rgb+texture2D(s,v-d*f).rgb)*q;w+=2.*q;}gl_FragColor=vec4(c/w,1.);}',{s:{value:null},d:{value:new THREE.Vector2()}});
// finish: lens curve, colour split, digital tearing, glow, vignette, film grain
const poM=SM(`varying vec2 v;uniform sampler2D s,g1,g2;uniform float bar,ca,gl,seed,vig,gr,bl,fl,gs;uniform vec3 fc;
float h(float n){return fract(sin(n)*43758.5453);}float h2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
vec2 W(vec2 u,float k){vec2 p=(u-.5)*vec2(.5625,1.);float r=dot(p,p);return .5+p*(1.+k*r*2.4-k*.12)/vec2(.5625,1.);}
void main(){vec2 u=v;if(gl>0.){float y=floor(u.y*26.+h(seed)*7.),y2=floor(u.y*90.);float n=h(y+seed*3.7),n2=h(y2+seed*9.1);u.x+=gl*((n>.62?(h(y*2.3+seed)-.5)*.34:0.)+(n2>.86?(h(y2+seed*1.3)-.5)*.12:0.));u=mix(u,fract(u),step(.001,gl));}
vec3 c;float q=ca*.012;c.r=texture2D(s,W(u,bar-q*3.)+vec2(gl*.012,0.)).r;c.g=texture2D(s,W(u,bar)).g;c.b=texture2D(s,W(u,bar+q*3.)-vec2(gl*.012,0.)).b;
vec2 z=W(u,bar);c+=bl*(texture2D(g1,z).rgb*.55+texture2D(g2,z).rgb*.75);c=mix(c,fc,fl);
float d=length((v-.5)*vec2(.8,1.));c*=1.-vig*smoothstep(.3,.85,d);
float n=h2(floor(v*vec2(1080.,1920.))+gs*vec2(17.3,9.1))-.5+.5*(h2(floor(v*vec2(540.,960.))+gs*vec2(3.3,29.1))-.5);c+=n*gr*(.35+.65*(1.-abs(dot(c,vec3(.333))-.5)*1.4));gl_FragColor=vec4(c,1.);}`,
{s:{value:rtA.texture},g1:{value:b1.texture},g2:{value:c1.texture},bar:{value:0},ca:{value:0},gl:{value:0},seed:{value:0},vig:{value:0},gr:{value:0},bl:{value:0},fl:{value:0},fc:{value:V3()},gs:{value:0}});
// ---------- scene state set by each scene
export const S={};
const reset=()=>Object.assign(S,{bg:[DK,DK,DK],gl:[],cam:{},bar:0,ca:0,glitch:0,vig:0,grain:.05,bloom:0,th:.6,flash:0,fc:'#ffffff',lens:0,focus:0});
// camera: orbit around a target. zoom 1 = one unit is one pixel at the target
export const camera=o=>Object.assign(S.cam,o);
const _t=new THREE.Vector3(),_e=new THREE.Euler();
function placeCam(jx,jy,lx,ly){const c=S.cam,z=c.z??1,f=c.fov||FOV,d=960/Math.tan(f*Math.PI/360)/z;cam.fov=f;_t.set(0,0,d).applyEuler(_e.set(-(c.pitch||0),c.yaw||0,0,'YXZ'));cam.position.set(c.x||0,c.y||0,c.tz||0).add(_t);cam.up.set(0,1,0);cam.lookAt(c.x||0,c.y||0,c.tz||0);if(c.roll)cam.rotateZ(c.roll);if(c.dolly)cam.translateZ(-c.dolly);
 // lens blur: move the eye inside the aperture and shear the picture so the focus plane stays sharp
 cam.updateMatrixWorld();cam.clearViewOffset();cam.updateProjectionMatrix();const e=cam.projectionMatrix.elements;let sx=jx,sy=jy;if(S.lens){const fd=d-(c.dolly||0)-(S.focus||0);cam.translateX(lx*S.lens);cam.translateY(ly*S.lens);cam.updateMatrixWorld();sx-=lx*S.lens*e[0]/fd;sy-=ly*S.lens*e[5]/fd}
 e[8]+=sx;e[9]+=sy;cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()}
// ---------- objects
const pool={};let used=new Set(),ord=0;
const get=(id,mk)=>{const o=pool[id]||(pool[id]=mk(),scene.add(pool[id]),pool[id].frustumCulled=false,pool[id]);used.add(o);o.visible=true;o.renderOrder=ord++;return o};
const adv=(f,s,tr)=>{const F=GL[f],a=[0];let x=0;[...s].forEach((c,i)=>{x+=F.g[c].a+(F.kern[c+s[i+1]]||0)+tr;a.push(x)});return a};
export const width=(s,z,f='b5',tr=-.03)=>{const a=adv(f,s,tr);return(a[a.length-1]-tr)*z};
export const fit=(s,w,f='b8',tr=-.04)=>w/width(s,1,f,tr);
const shapes=(f,ch)=>{const sp=new THREE.ShapePath();for(const c of GL[f].g[ch].p){const[a,...n]=c;a==='M'?sp.moveTo(...n):a==='L'?sp.lineTo(...n):a==='Q'?sp.quadraticCurveTo(...n):a==='C'?sp.bezierCurveTo(...n):0}
 // fonts wind outer contours one way and holes the other: overlapping strokes (A, K) stay separate solid shapes
 const L=sp.subPaths.filter(p=>p.curves.length).map(p=>({v:p.getPoints(16).filter((q,i,v)=>i===0||Math.hypot(q.x-v[i-1].x,q.y-v[i-1].y)>1e-5)}));const ar=v=>Math.abs(THREE.ShapeUtils.area(v));const ins=(q,v)=>{let r=false;for(let i=0,j=v.length-1;i<v.length;j=i++)if((v[i].y>q.y)!==(v[j].y>q.y)&&q.x<(v[j].x-v[i].x)*(q.y-v[i].y)/(v[j].y-v[i].y)+v[i].x)r=!r;return r};
 const sg=v=>Math.sign(THREE.ShapeUtils.area(v)),big=[...L].sort((a,b)=>ar(b.v)-ar(a.v))[0],hole=L.map(a=>big&&sg(a.v)!==sg(big.v)),out=[],o2=L.map((a,i)=>L.filter((b,j)=>j!==i&&!hole[j]&&ar(b.v)>ar(a.v)&&ins(a.v[0],b.v)));L.forEach((a,i)=>{if(!hole[i]){const s=new THREE.Shape(a.v);a.s=s;out.push(s)}});L.forEach((a,i)=>{if(hole[i]){const p=o2[i].filter(b=>b.s).sort((x,y)=>ar(x.v)-ar(y.v))[0];const h=new THREE.Path(a.v);p&&p.s.holes.push(h)}});return out};
const PV=.36,gc={};
const geo=(f,ch,ex)=>{const k=f+ch+(ex||'');if(gc[k])return gc[k];const s=shapes(f,ch);const g=ex?new THREE.ExtrudeGeometry(s,{depth:ex,bevelEnabled:true,bevelThickness:.012,bevelSize:.009,bevelSegments:3,curveSegments:14}):new THREE.ShapeGeometry(s,16);g.translate(-GL[f].g[ch].a/2,-PV,ex?-ex/2:0);return gc[k]=g};
const flat=()=>new THREE.MeshBasicMaterial({transparent:true,depthTest:false,depthWrite:false,side:THREE.DoubleSide});
// solid type: studio light, one large softbox above, one strip that slides with the camera
const solid=()=>new THREE.ShaderMaterial({uniforms:{c:{value:V3()},sd:{value:V3()},k:{value:1},sw:{value:0}},vertexShader:'varying vec3 n,p,o;void main(){n=normalMatrix*normal;vec4 q=modelViewMatrix*vec4(position,1.);p=q.xyz;o=normal;gl_Position=projectionMatrix*q;}',
 fragmentShader:'varying vec3 n,p,o;uniform vec3 c,sd;uniform float k,sw;void main(){vec3 N=normalize(n),V=normalize(-p),r=reflect(-V,N);float f=smoothstep(.6,.95,abs(o.z));vec3 b=mix(sd,c,f);float l=.60+.22*N.y+.26*max(0.,N.z-.2)+.10*(o.z>.5?1.:0.)*smoothstep(-900.,700.,p.y);float soft=smoothstep(.25,.95,r.y);float strip=smoothstep(.10,.0,abs(r.x-.55+sw))+.7*smoothstep(.06,.0,abs(r.x+.62+sw));vec3 q=b*mix(.45+.55*max(0.,N.y),l+.12,f)+strip*mix(.55,.10,f)*mix(vec3(1.),c,.35)+soft*.10*(1.-f);gl_FragColor=vec4(q*k,1.);}'});
const _m=new THREE.Matrix4(),_q=new THREE.Quaternion(),_v=new THREE.Vector3(),_s=new THREE.Vector3(),_e2=new THREE.Euler();
// text(id,string,{x,y,z,size,tr,al,f,c,a,rx,ry,rz,ex},(i,n,ch,cx)=>per-letter {x,y,z,rx,ry,rz,s,sx,sy,a,c})
export function text(id,s,o={},fn){const{f='b5',size=100,tr=-.03,al='c',c=INK,a=1,ex=0,side=null,sw=0,k=1,dt=false}=o;if(a<=.003||size<=0)return null;const A=adv(f,s,tr),L=(A[A.length-1]-tr)*size,x0=al==='c'?-L/2:al==='r'?-L:0;
 const G=get('t:'+id,()=>new THREE.Object3D());G.matrixAutoUpdate=false;_v.set(o.x||0,o.y||0,o.z||0);_q.setFromEuler(_e2.set(o.rx||0,o.ry||0,o.rz||0,'YXZ'));G.matrix.compose(_v,_q,_s.set(o.sx??1,o.sy??1,1));G.matrixWorldNeedsUpdate=true;
 const n=s.length,ro=ord;ord+=n;const U=G.userData;U.m=U.m||[];U.m.forEach(m=>m.visible=false);const pos=[];
 [...s].forEach((ch,i)=>{const cx=x0+(A[i]+GL[f].g[ch].a/2)*size;pos.push(cx);if(ch===' ')return;const q=fn?fn(i,n,ch,cx)||{}:{};const al2=a*(q.a??1);if(al2<=.003)return;let m=U.m[i];if(!m){m=U.m[i]=new THREE.Mesh(undefined,ex?solid():flat());m.matrixAutoUpdate=false;m.frustumCulled=false;G.add(m)}
  m.visible=true;m.geometry=geo(f,ch,ex);m.renderOrder=ro+i;const z=size*(q.s??1);_v.set(cx+(q.x||0),PV*size+(q.y||0),q.z||0);_q.setFromEuler(_e2.set(q.rx||0,q.ry||0,q.rz||0,'YXZ'));m.matrix.compose(_v,_q,_s.set(z*(q.sx??1),z*(q.sy??1),z));m.matrixWorldNeedsUpdate=true;const col=C3(q.c||c);
  if(ex){const u=m.material.uniforms;u.c.value.set(...col);u.sd.value.set(...C3(side||mc(col,'#000000',.55)));u.sw.value=sw;u.k.value=k*al2}else{m.material.color.setRGB(...col);m.material.opacity=al2;m.material.depthTest=dt}});
 return{L,x0,pos,A}}
// rounded rectangle with an exact edge at any zoom: panels, caret, bars, buttons, shadows (soft), rings (bw)
const rrG=new THREE.PlaneGeometry(1,1);
export function rr(id,o){if((o.a??1)<=.003||o.w<=0||o.h<=0)return;const m=get('r:'+id,()=>{const q=new THREE.Mesh(rrG,new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,side:THREE.DoubleSide,uniforms:{sz:{value:new THREE.Vector2()},r:{value:0},c:{value:V3()},b:{value:V3()},bw:{value:0},a:{value:1},ba:{value:0},so:{value:0},pad:{value:0}},
 vertexShader:'varying vec2 p;uniform vec2 sz;uniform float pad;void main(){p=position.xy*(sz+pad*2.);gl_Position=projectionMatrix*modelViewMatrix*vec4(p,0.,1.);}',
 fragmentShader:'varying vec2 p;uniform vec2 sz;uniform float r,bw,a,ba,so;uniform vec3 c,b;void main(){vec2 q=abs(p)-sz*.5+r;float d=length(max(q,0.))+min(max(q.x,q.y),0.)-r;float w=max(fwidth(d)*.7,so);float f=so>0.?exp(-pow(max(d+so,0.)/so,2.)*1.4):smoothstep(w,-w,d);float e=bw>0.?smoothstep(-bw-w,-bw+w,d):0.;vec4 o=vec4(mix(c,b,e),f*mix(a,ba,e));gl_FragColor=o;}'}));q.matrixAutoUpdate=false;return q});
 const u=m.material.uniforms,r=Math.max(0,Math.min(o.r||0,o.w/2,o.h/2));u.sz.value.set(o.w,o.h);u.r.value=r;u.c.value.set(...C3(o.c||INK));u.b.value.set(...C3(o.bc||o.c||INK));u.bw.value=o.bw||0;u.a.value=(o.a??1)*(o.fa??1);u.ba.value=(o.a??1)*(o.ba??1);u.so.value=o.so||0;u.pad.value=(o.so||0)*2.5+2;
 _v.set(o.x||0,o.y||0,o.z||0);_q.setFromEuler(_e2.set(o.rx||0,o.ry||0,o.rz||0,'YXZ'));m.matrix.compose(_v,_q,_s.set(o.s??1,o.s??1,1));m.matrixWorldNeedsUpdate=true;m.material.blending=o.add?THREE.AdditiveBlending:THREE.NormalBlending}
export const glow=(id,x,y,r,c,a,z=0)=>rr('g'+id,{x,y,z,w:r*.02,h:r*.02,r:r*.01,c,a,so:r*.5,add:true});
// capsules: thousands of round dots that become streaks when they move. add(ax,ay,az,bx,by,bz,radius,[r,g,b],alpha)
export function caps(id,cap,fill,o={}){const m=get('c:'+id,()=>{const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3));g.setIndex([0,1,2,0,2,3]);const at=(n,k)=>{const b=new THREE.InstancedBufferAttribute(new Float32Array(cap*k),k);b.setUsage(THREE.DynamicDrawUsage);g.setAttribute(n,b);return b};const u={A:at('A',4),B:at('B',3),C:at('C',4)};
  const q=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,uniforms:{vp:{value:new THREE.Vector2(W*QS,H*QS)},mn:{value:.6}},vertexShader:`attribute vec4 A,C;attribute vec3 B;uniform vec2 vp;uniform float mn;varying vec2 p;varying float L,r;varying vec4 c;void main(){vec4 a=modelViewMatrix*vec4(A.xyz,1.),b=modelViewMatrix*vec4(B,1.);float n=-12.;c=C;if(a.z>n&&b.z>n){gl_Position=vec4(2.,2.,2.,1.);return;}if(a.z>n)a=mix(b,a,(n-b.z)/(a.z-b.z));if(b.z>n)b=mix(a,b,(n-a.z)/(b.z-a.z));vec4 ca=projectionMatrix*a,cb=projectionMatrix*b;vec2 sa=ca.xy/ca.w*vp*.5,sb=cb.xy/cb.w*vp*.5;float ra=A.w*projectionMatrix[1][1]*vp.y*.5/ca.w;r=max(ra,mn);c.a*=min(1.,ra/mn);vec2 d=sa-sb;L=length(d);vec2 e=L>.01?d/L:vec2(1.,0.),nn=vec2(-e.y,e.x);L*=.5;vec2 mid=(sa+sb)*.5;p=vec2(position.x*(L+r+1.),position.y*(r+1.));gl_Position=vec4((mid+e*p.x+nn*p.y)/(vp*.5),0.,1.);}`,
  fragmentShader:'varying vec2 p;varying float L,r;varying vec4 c;void main(){float d=length(vec2(max(abs(p.x)-L,0.),p.y))-r;float f=smoothstep(.7,-.7,d);if(f*c.a<.004)discard;gl_FragColor=vec4(c.rgb,c.a*f);}'}));q.matrixAutoUpdate=false;q.userData.u=u;return q});
 const u=m.userData.u,A=u.A.array,B=u.B.array,C=u.C.array;let n=0;fill((ax,ay,az,bx,by,bz,r,c,a)=>{if(a<=.003||r<=0||n>=cap)return;A[n*4]=ax;A[n*4+1]=ay;A[n*4+2]=az;A[n*4+3]=r;B[n*3]=bx;B[n*3+1]=by;B[n*3+2]=bz;C[n*4]=c[0];C[n*4+1]=c[1];C[n*4+2]=c[2];C[n*4+3]=a;n++});m.geometry.instanceCount=n;u.A.needsUpdate=u.B.needsUpdate=u.C.needsUpdate=true;m.material.blending=o.add?THREE.AdditiveBlending:THREE.NormalBlending}
// outline of a glyph as a line that can be drawn on. returns nothing; prog 0..1, tail 0..1
const og={};const outG=(f,ch)=>{const k=f+ch;if(og[k])return og[k];const pos=[],nor=[],uu=[],ix=[];const cs=[];shapes(f,ch).forEach(s=>[s,...s.holes].forEach(p=>cs.push(p.getSpacedPoints(150))));cs.forEach((v,ci)=>{const n=v.length-1,b=pos.length/3;for(let i=0;i<=n;i++){const a=v[(i-1+n)%n],c=v[(i+1)%n],l=Math.hypot(c.x-a.x,c.y-a.y)||1,nx=-(c.y-a.y)/l,ny=(c.x-a.x)/l;for(const s of[-1,1]){pos.push(v[i].x-GL[f].g[ch].a/2,v[i].y-PV,0);nor.push(nx*s,ny*s,s);uu.push(i/n)}if(i<n){const q=b+i*2;ix.push(q,q+1,q+2,q+1,q+3,q+2)}}});const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('nn',new THREE.Float32BufferAttribute(nor,3));g.setAttribute('uu',new THREE.Float32BufferAttribute(uu,1));g.setIndex(ix);return og[k]=g};
export function outline(id,ch,o){if((o.a??1)<=.003)return;const m=get('o:'+id,()=>{const q=new THREE.Mesh(undefined,new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,side:THREE.DoubleSide,uniforms:{w:{value:1},k:{value:1},t0:{value:0},a:{value:1},c:{value:V3()},hc:{value:V3()}},vertexShader:'attribute vec3 nn;attribute float uu;uniform float w;varying float u,s;void main(){u=uu;s=nn.z;gl_Position=projectionMatrix*modelViewMatrix*vec4(position+vec3(nn.xy*w,0.),1.);}',fragmentShader:'varying float u,s;uniform float k,a,t0;uniform vec3 c,hc;void main(){float q=fract(u+t0);if(q>k)discard;float h=k<1.?exp(-(k-q)*22.):0.;float e=smoothstep(1.,.55,abs(s));gl_FragColor=vec4(mix(c,hc,h),a*e);}'}));q.matrixAutoUpdate=false;return q});m.geometry=outG(o.f||'b8',ch);const u=m.material.uniforms;u.w.value=(o.lw||3)/o.size;u.k.value=o.k??1;u.t0.value=o.t0||0;u.a.value=o.a??1;u.c.value.set(...C3(o.c||INK));u.hc.value.set(...C3(o.hc||'#ffffff'));_v.set(o.x||0,o.y||0,o.z||0);_q.setFromEuler(_e2.set(o.rx||0,o.ry||0,o.rz||0,'YXZ'));m.matrix.compose(_v,_q,_s.set(o.size,o.size,o.size));m.matrixWorldNeedsUpdate=true;m.material.blending=o.add?THREE.AdditiveBlending:THREE.NormalBlending}
export const glyphA=(f,ch)=>GL[f].g[ch].a;
// words that break: a picture of the words cut into glass-like cells, each cell moved by fn(cell)
const F2D={b5:'500',b7:'700',b8:'800'};
export function shards(id,{w,h,cells=70,seed=1,lines},fn,o={}){const m=get('s:'+id,()=>{const c=document.createElement('canvas'),sc=Math.min(2,4000/Math.max(w,h));c.width=w*sc;c.height=h*sc;const g=c.getContext('2d');g.scale(sc,sc);g.translate(w/2,h/2);g.scale(1,-1);
  for(const L of lines){const A=adv(L.f||'b8',L.s,L.tr??-.04),len=(A[A.length-1]-(L.tr??-.04))*L.size,x0=(L.x||0)-len/2;[...L.s].forEach((ch,i)=>{g.save();g.translate(x0+A[i]*L.size,L.y);g.scale(L.size,L.size);g.beginPath();for(const q of GL[L.f||'b8'].g[ch].p){const[a,...n]=q;a==='M'?g.moveTo(...n):a==='L'?g.lineTo(...n):a==='Q'?g.quadraticCurveTo(...n):a==='C'?g.bezierCurveTo(...n):g.closePath()}g.fillStyle=`rgb(${C3(L.c||INK).map(v=>Math.round(v*255))})`;g.fill();g.restore()})}
  const tx=new THREE.CanvasTexture(c);tx.generateMipmaps=true;tx.minFilter=THREE.LinearMipmapLinearFilter;tx.anisotropy=4;tx.premultiplyAlpha=true;
  const P0=[];for(let i=0;i<cells;i++)P0.push([(rnd(i*2+seed*91)-.5)*w,(rnd(i*2+1+seed*91)-.5)*h]);const cell=[],pos=[],uv=[],id2=[];
  P0.forEach((p,i)=>{let v=[[-w/2,-h/2],[w/2,-h/2],[w/2,h/2],[-w/2,h/2]];P0.forEach((q,j)=>{if(i===j||!v.length)return;const mx=(p[0]+q[0])/2,my=(p[1]+q[1])/2,nx=q[0]-p[0],ny=q[1]-p[1],sd=a=>(a[0]-mx)*nx+(a[1]-my)*ny,r=[];v.forEach((a,k)=>{const b=v[(k+1)%v.length],da=sd(a),db=sd(b);if(da<=0)r.push(a);if(da*db<0){const u=da/(da-db);r.push([mix(a[0],b[0],u),mix(a[1],b[1],u)])}});v=r});if(v.length<3)return;const cx=v.reduce((a,b)=>a+b[0],0)/v.length,cy=v.reduce((a,b)=>a+b[1],0)/v.length,n=cell.length;cell.push({x:cx,y:cy,i:n});for(let k=1;k<v.length-1;k++)for(const a of[v[0],v[k],v[k+1]]){pos.push(a[0]-cx,a[1]-cy,0);uv.push(a[0]/w+.5,a[1]/h+.5);id2.push(n)}});
  const g2=new THREE.BufferGeometry();g2.setAttribute('position',new THREE.Float32BufferAttribute(pos.slice(),3));g2.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g2.setAttribute('col',new THREE.Float32BufferAttribute(new Float32Array(id2.length*4),4));
  const q=new THREE.Mesh(g2,new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,side:THREE.DoubleSide,uniforms:{s:{value:tx}},blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,vertexShader:'attribute vec4 col;varying vec4 c;varying vec2 v;void main(){v=uv;c=col;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec4 c;varying vec2 v;uniform sampler2D s;void main(){vec4 q=texture2D(s,v);gl_FragColor=vec4(q.rgb*c.rgb*c.a,q.a*c.a);}'}));q.userData={cell,base:pos,id2};return q});
 const{cell,base,id2}=m.userData,p=m.geometry.attributes.position.array,c=m.geometry.attributes.col.array;const T=cell.map(q=>{const r=fn(q)||{};_q.setFromEuler(_e2.set(r.rx||0,r.ry||0,r.rz||0));_m.compose(_v.set(q.x+(r.x||0),q.y+(r.y||0),r.z||0),_q,_s.setScalar(r.s??1));const e=_m.elements,sh=r.sh??(.55+.45*Math.abs(e[10]/(r.s||1))),cc=r.c?C3(r.c):[1,1,1];return{e:e.slice(),k:[cc[0]*sh,cc[1]*sh,cc[2]*sh,(r.a??1)*(o.a??1)]}});
 for(let i=0;i<id2.length;i++){const{e,k}=T[id2[i]],x=base[i*3],y=base[i*3+1];p[i*3]=e[0]*x+e[4]*y+e[12];p[i*3+1]=e[1]*x+e[5]*y+e[13];p[i*3+2]=e[2]*x+e[6]*y+e[14];c.set(k,i*4)}m.geometry.attributes.position.needsUpdate=m.geometry.attributes.col.needsUpdate=true;m.matrixAutoUpdate=false;m.matrix.makeTranslation(o.x||0,o.y||0,o.z||0);m.matrixWorldNeedsUpdate=true}
// any custom mesh
export const mesh=(id,mk)=>get('m:'+id,mk);
export{THREE};
// ---------- one frame
const HAL=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};
export function frame(t,scn,n,shutter){R.setRenderTarget(rtA);R.setClearColor(0,1);R.clear();
 for(let k=0;k<n;k++){const u=t+(k+.5)/n*shutter;reset();used=new Set();ord=0;scn(u);for(const i in pool)if(!used.has(pool[i]))pool[i].visible=false;
  const b=bgM.uniforms;b.a.value.set(...C3(S.bg[0]));b.m.value.set(...C3(S.bg[1]));b.b.value.set(...C3(S.bg[2]));for(let i=0;i<3;i++){const g=S.gl[i];b.gp.value[i].set(g?g[0]:0,g?g[1]:0,g?g[2]:1,g?g[4]:0);b.gc.value[i].set(...(g?C3(g[3]):[0,0,0]))}
  pass(bgM,rtS);R.setRenderTarget(rtS);R.clearDepth();const an=k*2.39996,rd=Math.sqrt((k+.5)/n);placeCam((HAL(k+1,2)-.5)*2/(W*QS),(HAL(k+1,3)-.5)*2/(H*QS),Math.cos(an)*rd,Math.sin(an)*rd);R.render(scene,cam);addM.uniforms.s.value=rtS.texture;addM.uniforms.k.value=1/n;pass(addM,rtA)}
 const p=poM.uniforms;if(S.bloom>0){brM.uniforms.s.value=rtA.texture;brM.uniforms.th.value=S.th;pass(brM,b1);const px=1/(W*.25),py=1/(H*.25);const bl=(a,b,x,y)=>{blM.uniforms.s.value=a.texture;blM.uniforms.d.value.set(x,y);pass(blM,b)};bl(b1,b2,px*1.3,0);bl(b2,b1,0,py*1.3);bl(b1,c2,px*3.4,0);bl(c2,c1,0,py*3.4)}
 p.bar.value=S.bar;p.ca.value=S.ca;p.gl.value=S.glitch;p.seed.value=Math.floor(t*20)+1;p.vig.value=S.vig;p.gr.value=S.grain;p.bl.value=S.bloom;p.fl.value=S.flash;p.fc.value.set(...C3(S.fc));p.gs.value=S.gs??(Math.round(t*30)%97);pass(poM,null)}
