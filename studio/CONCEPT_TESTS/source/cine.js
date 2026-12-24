// cinematic renderer: PBR + HDR target + depth of field + bloom + grade
import * as THREE from 'three';export {THREE};
export const W=1080,H=1920;
export const r=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});r.setPixelRatio(1);r.setSize(W,H);r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;r.toneMapping=THREE.NoToneMapping;
export const out=document.createElement('canvas');out.width=W;out.height=H;document.body.appendChild(out);export const g=out.getContext('2d');
await new FontFace('P8','url(p8.woff2)').load().then(f=>document.fonts.add(f));
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=x=>{x=clamp(x);return x*x*(3-2*x)},lerp=(a,b,t)=>a+(b-a)*t,ss=(a,b,x)=>sm((x-a)/(b-a));
export function K(f,k){if(f<=k[0][0])return k[0][1];for(let i=0;i<k.length-1;i++)if(f<=k[i+1][0]){const t=sm((f-k[i][0])/(k[i+1][0]-k[i][0]));const a=k[i][1],b=k[i+1][1];return Array.isArray(a)?a.map((v,j)=>lerp(v,b[j],t)):lerp(a,b,t);}return k[k.length-1][1];}
export function KL(f,k){if(f<=k[0][0])return k[0][1];for(let i=0;i<k.length-1;i++)if(f<=k[i+1][0])return lerp(k[i][1],k[i+1][1],(f-k[i][0])/(k[i+1][0]-k[i][0]));return k[k.length-1][1];}
let sd=11;export const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
export const V3=(...a)=>new THREE.Vector3(...a);
const RT=(w,h,o={})=>new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,...o});
const A=RT(W,H,{samples:4,depthTexture:new THREE.DepthTexture(W,H)}),hw=W/2,hh=H/2,B1=RT(hw,hh),B2=RT(W/4,H/4),B3=RT(W/4,H/4);
const qs=new THREE.Scene(),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),qm=new THREE.Mesh(new THREE.PlaneGeometry(2,2));qs.add(qm);qm.frustumCulled=false;
const pass=(fs,u)=>new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:u,vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;'+fs});
const coc=`uniform float n,fr,fo,ap;uniform sampler2D dT;float dz(vec2 q){float d=texture2D(dT,q).x;return n*fr/(fr-d*(fr-n));}float cc(vec2 q){float z=dz(q);return clamp(ap*abs(z-fo)/z,0.,1.);}`;
const du={cT:{value:A.texture},dT:{value:A.depthTexture},n:{value:1},fr:{value:1},fo:{value:1},ap:{value:0}};
const dof=pass(coc+`uniform sampler2D cT;void main(){float c=cc(u);float z0=dz(u);vec3 s=min(texture2D(cT,u).rgb,vec3(14.));float w=1.;for(int i=1;i<34;i++){float a=float(i)*2.39996,q=sqrt(float(i)/33.);vec2 o=vec2(cos(a)*1.7778,sin(a))*q*.021;vec2 p=u+o;float k=cc(p);float ok=smoothstep(q-.12,q+.05,dz(p)>z0?min(k,c):k);s+=min(texture2D(cT,p).rgb,vec3(14.))*ok;w+=ok;}gl_FragColor=vec4(s/w,c);}`,du);
const bright=pass('uniform sampler2D t;void main(){vec3 c=min(texture2D(t,u).rgb,vec3(9.));float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.95,2.2,l),1.);}',{t:{value:B1.texture}});
const blur=pass('uniform sampler2D t;uniform vec2 d;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-12;i<=12;i++){float x=float(i);float k=exp(-x*x/60.);s+=texture2D(t,u+d*x).rgb*k;w+=k;}gl_FragColor=vec4(s/w,1.);}',{t:{value:null},d:{value:new THREE.Vector2()}});
const B4=RT(W/4,H/4);
export const grade={ex:{value:1},bl:{value:.55},tint:{value:new THREE.Vector3(1,1,1)},vig:{value:.55},sd:{value:0},ca:{value:.0012},lift:{value:new THREE.Vector3(.004,.002,.012)}};
const fin=pass(coc+`uniform sampler2D cT,bT,gT;uniform float ex,bl,vig,sd,ca;uniform vec3 tint,lift;
vec3 aces(vec3 x){x*=.62;return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
vec3 S(vec2 q){vec4 b=texture2D(bT,q);return mix(texture2D(cT,q).rgb,b.rgb,smoothstep(.04,.16,max(b.a,cc(q))));}
void main(){vec2 d=u-.5;vec2 o=d*ca*dot(d,d)*8.;vec3 c=vec3(S(u+o).r,S(u).g,S(u-o).b);c+=texture2D(gT,u).rgb*bl;c*=ex*tint;c*=1.-vig*smoothstep(.12,.62,dot(d*vec2(1.,.92),d));c=aces(c+lift);c=pow(c,vec3(1./2.2));c=mix(c,c*c*(3.-2.*c),.28);
float gr=fract(sin(dot(gl_FragCoord.xy+sd,vec2(12.9898,78.233)))*43758.5453)-.5;c+=gr*.028;gl_FragColor=vec4(c,1.);}`,{...du,bT:{value:B1.texture},gT:{value:B2.texture},...grade});
function run(m,t){qm.material=m;r.setRenderTarget(t);r.render(qs,qc);}
export function shoot(S,cam,focus,ap,f){cam.updateMatrixWorld();r.setRenderTarget(A);r.setClearColor(0,1);r.clear();r.render(S,cam);du.n.value=cam.near;du.fr.value=cam.far;du.fo.value=focus;du.ap.value=ap;grade.sd.value=f%61*1.7;
 run(dof,B1);run(bright,B2);blur.uniforms.t.value=B2.texture;blur.uniforms.d.value.set(1.6/(W/4),0);run(blur,B3);blur.uniforms.t.value=B3.texture;blur.uniforms.d.value.set(0,1.6/(H/4));run(blur,B2);blur.uniforms.t.value=B2.texture;blur.uniforms.d.value.set(4/(W/4),0);run(blur,B3);blur.uniforms.t.value=B3.texture;blur.uniforms.d.value.set(0,4/(H/4));run(blur,B4);fin.uniforms.gT.value=B4.texture;run(fin,null);g.drawImage(r.domElement,0,0);
 const q=g.createLinearGradient(0,H*.66,0,H);q.addColorStop(0,'rgba(4,2,14,0)');q.addColorStop(1,'rgba(4,2,14,.5)');g.fillStyle=q;g.fillRect(0,0,W,H);}
export function pbr(c,o={}){const {cc=0,ccr=.1,...q}=o;return new THREE.MeshPhysicalMaterial({color:c,roughness:.55,metalness:0,clearcoat:cc,clearcoatRoughness:ccr,...q});}
export function add(geo,m,p,parent,o={}){const x=new THREE.Mesh(geo,m);x.position.set(...p);if(o.r)x.rotation.set(...o.r);if(o.s)x.scale.set(...o.s);x.castShadow=o.cast!==false;x.receiveShadow=o.recv!==false;parent.add(x);return x;}
export function canvas(w,h,fn,srgb=true){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}
export function envFrom(S){const p=new THREE.PMREMGenerator(r);return p.fromScene(S,.03).texture;}
export function text(t,x,y,size,col,o={}){g.save();g.font=`${size}px P8`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.globalAlpha=o.a??1;const w=g.measureText(t).width;if(w>980){size*=980/w;g.font=`${size}px P8`;}g.shadowColor='rgba(0,0,0,.75)';g.shadowBlur=26;g.lineWidth=size*.17;g.strokeStyle='#0a0518';g.strokeText(t,x,y+size*.03);g.shadowBlur=0;g.fillStyle=col;g.fillText(t,x,y);g.restore();}
export function caps(f,L){for(const c of L){if(f<c.a||f>=c.b)continue;const u=c.a===0?1:clamp((f-c.a)/7),al=Math.min(c.a===0?1:clamp((f-c.a+1)/4),clamp((c.b-f)/5));const sz=c.size||84;c.t.forEach((l,i)=>text(l[0],W/2,(c.y||1400)+i*sz*1.18,sz*(l[2]||1)*(.86+.14*sm(u)+.05*Math.sin(u*Math.PI)),l[1]||'#fff',{a:al}));}}
export function clock(s){g.save();g.fillStyle='rgba(8,4,20,.72)';g.strokeStyle='#ffd84a';g.lineWidth=5;g.beginPath();g.roundRect(225,215,630,140,34);g.fill();g.stroke();g.font='100px P8';g.fillStyle='#ffd84a';g.textBaseline='middle';g.textAlign='center';let x=315;for(const ch of s){g.fillText(ch,x,290);x+=ch==='.'?42:66;}g.font='46px P8';g.fillStyle='#fff';g.fillText('sec',x+18,302);g.restore();}
export function black(a,c='#000'){if(a<=0)return;g.globalAlpha=Math.min(1,a);g.fillStyle=c;g.fillRect(0,0,W,H);g.globalAlpha=1;}
