// Kinetic typography: every glyph is real geometry (flat or extruded) with its own transform, mask, tint and shatter amount.
// Type scene units are pixels of the 1080x1920 frame, origin in the centre, y up.
import * as THREE from 'three';import {Font} from 'three/examples/jsm/loaders/FontLoader.js';import data from './fonts.json';import {rnd} from './cues.js';
const F={sg:new Font(data.sg),mono:new Font(data.mono)};
export const C={mid:'#080B12',navy:'#071321',cyan:'#35D9E8',violet:'#8667FF',amber:'#FFB547',ice:'#EDF4FA'};
const VS=`attribute vec3 cen;attribute vec3 rn;uniform float uFrag,uSize;uniform vec2 uOff;varying vec2 vP;varying vec3 vN;
mat3 R(vec3 a,float t){a=normalize(a);float s=sin(t),c=cos(t),o=1.-c;return mat3(o*a.x*a.x+c,o*a.x*a.y-a.z*s,o*a.z*a.x+a.y*s,o*a.x*a.y+a.z*s,o*a.y*a.y+c,o*a.y*a.z-a.x*s,o*a.z*a.x-a.y*s,o*a.y*a.z+a.x*s,o*a.z*a.z+c);}
void main(){vec3 p=position;vN=normal;if(uFrag>0.){float d=max(0.,uFrag-rn.x*.25);vec3 q=rn*2.-1.;mat3 m=R(q+.01,d*(3.+rn.y*6.));p=cen+m*(p-cen)*max(0.,1.-d*.55);p+=vec3(q.x*.9+cen.x/uSize*1.2,q.y*.9+cen.y/uSize-d*.35,q.z*2.2)*uSize*d*(.5+rn.z);vN=m*vN;}
p.xy+=uOff;vP=p.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`;
const FS=`uniform vec3 uC,uSide;uniform float uA,uGlow;uniform vec4 uClip;varying vec2 vP;varying vec3 vN;void main(){if(vP.x<uClip.x||vP.y<uClip.y||vP.x>uClip.z||vP.y>uClip.w)discard;vec3 n=normalize(vN);float f=smoothstep(.6,.95,abs(n.z));vec3 c=mix(uSide*(.35+.65*max(0.,dot(n,normalize(vec3(-.4,.8,.3))))),uC,f);gl_FragColor=vec4(c*(1.+uGlow),uA);}`;
const cache={};
function glyph(f,ch,size,depth){const k=[f,ch,size,depth].join('|');if(cache[k])return cache[k];const sh=F[f].generateShapes(ch,size);if(!sh.length)return null;
  let g=depth?new THREE.ExtrudeGeometry(sh,{depth,bevelEnabled:false,curveSegments:8}):new THREE.ShapeGeometry(sh,10);g=g.index?g.toNonIndexed():g;const p=g.attributes.position,n=p.count,cen=new Float32Array(n*3),rn=new Float32Array(n*3);
  for(let i=0;i<n;i+=3)for(let a=0;a<3;a++){const m=(p.getComponent(i,a)+p.getComponent(i+1,a)+p.getComponent(i+2,a))/3,r=rnd(i*3+a*17+ch.charCodeAt(0));for(let j=0;j<3;j++){cen[(i+j)*3+a]=m;rn[(i+j)*3+a]=r}}
  g.setAttribute('cen',new THREE.BufferAttribute(cen,3));g.setAttribute('rn',new THREE.BufferAttribute(rn,3));g.computeBoundingBox();const b=g.boundingBox;return cache[k]={g,x0:b.min.x,x1:b.max.x,y0:b.min.y,y1:b.max.y}}
const adv=(f,ch,size)=>{const d=F[f].data,q=d.glyphs[ch]||d.glyphs['?'];return q.ha*size/d.resolution};
export const width=(s,f,size,tr=0)=>[...s].reduce((a,c)=>a+adv(f,c,size)+tr*size,-tr*size);
export class Text{
  constructor(parent,lines,o={}){o={font:'sg',size:150,fit:0,leading:.98,track:-.02,color:C.ice,align:'c',depth:0,x:0,y:0,z:0,side:C.violet,...o};this.o=o;this.g=new THREE.Group();this.g.position.set(o.x,o.y,o.z);this.g.visible=false;parent.add(this.g);this.chars=[];this.lines=[];this.win=[1e9,-1e9];
    lines=[].concat(lines);const S=lines.map(s=>o.fit?Math.min(o.size,o.size*o.fit/width(s,o.font,o.size,o.track)):o.size);if(o.same){const m=Math.min(...S);S.fill(m)}
    const H=S.reduce((a,s)=>a+s*o.leading,0);let y=H/2;let w=0;
    lines.forEach((s,li)=>{const z=S[li],W=width(s,o.font,z,o.track);y-=z*o.leading;let x=o.align==='c'?-W/2:o.align==='r'?-W:0;const L={y:y+z*.18,size:z,w:W,x0:x,chars:[]};const col=o.colors?o.colors[li]:o.color;
      for(const ch of s){const q=glyph(o.font,ch,z,o.depth);if(q){const gx=x+(q.x0+q.x1)/2,cy=z*.35,u={uC:{value:new THREE.Color(col)},uSide:{value:new THREE.Color(o.side)},uA:{value:1},uGlow:{value:0},uFrag:{value:0},uSize:{value:z},uOff:{value:new THREE.Vector2()},uClip:{value:new THREE.Vector4(-1e6,-1e6,1e6,1e6)}};
          const mat=new THREE.ShaderMaterial({vertexShader:VS,fragmentShader:FS,uniforms:u,transparent:true,side:THREE.DoubleSide,depthWrite:!!o.depth,depthTest:!!o.depth||!!o.world});const me=new THREE.Mesh(q.g,mat);me.position.set(-(q.x0+q.x1)/2,-cy,-o.depth/2);me.frustumCulled=false;const g=new THREE.Group();g.add(me);g.position.set(gx,L.y+cy,0);this.g.add(g);
          const c={ch,g,m:me,u,home:g.position.clone(),li,wi:w,i:this.chars.length,size:z,cy};this.chars.push(c);L.chars.push(c)}else w++;x+=adv(o.font,ch,z)+o.track*z}
      w++;this.lines.push(L)});
    Text.all.push(this)}
  span(a,b){this.win=[a,b];return this}
  words(){const m={};this.chars.forEach(c=>(m[c.wi]??=[]).push(c));return Object.values(m)}
}
Text.all=[];
export const showTexts=t=>{for(const x of Text.all)x.g.visible=t>=x.win[0]&&t<x.win[1]};
// ---------- behaviour library. tl = master timeline, x = Text, t = absolute time
const ft=(tl,o,a,b,t,d,ease='power3.out')=>tl.fromTo(o,a,{...b,duration:d,ease,immediateRender:false},t);
const per=(x,f)=>x.chars.forEach((c,i)=>f(c,i,x.chars.length));
export const B={ft,
  chars(tl,x,t,{st=.03,d=.3,dy=60}={}){per(x,(c,i)=>{ft(tl,c.u.uA,{value:0},{value:1},t+i*st,d*.5,'none');ft(tl,c.g.position,{y:c.home.y-dy},{y:c.home.y},t+i*st,d,'power4.out')})},
  type(tl,x,t,{st=.045}={}){per(x,(c,i)=>ft(tl,c.u.uA,{value:0},{value:1},t+i*st,.001,'none'))},
  words(tl,x,t,{st=.12,d=.4,dy=70}={}){x.words().forEach((w,i)=>w.forEach(c=>{ft(tl,c.u.uA,{value:0},{value:1},t+i*st,d*.4,'none');ft(tl,c.g.position,{y:c.home.y-dy},{y:c.home.y},t+i*st,d,'expo.out')}))},
  slam(tl,x,t,{from=5,d=.24,ease='expo.in',lead=true}={}){const a=lead?t-d:t;ft(tl,x.g.scale,{x:from,y:from,z:from},{x:1,y:1,z:1},a,d,ease);per(x,c=>ft(tl,c.u.uA,{value:0},{value:1},a,d*.7,'none'))}, // lands ON t
  explode(tl,x,t,{to=9,d=.35}={}){ft(tl,x.g.scale,{x:1,y:1,z:1},{x:to,y:to,z:to},t,d,'expo.in');per(x,c=>ft(tl,c.u.uA,{value:1},{value:0},t+d*.6,d*.4,'none'))},
  persp(tl,x,t,{d=.6,rx=-1.45,st=.0}={}){per(x,(c,i)=>{ft(tl,c.g.rotation,{x:rx},{x:0},t+i*st,d,'expo.out');ft(tl,c.g.position,{z:-300},{z:0},t+i*st,d,'expo.out');ft(tl,c.u.uA,{value:0},{value:1},t+i*st,d*.3,'none')})},
  turn(tl,x,t,{d=.7,from=-1.2,to=0,ease='expo.out'}={}){ft(tl,x.g.rotation,{y:from},{y:to},t,d,ease)},
  track(tl,x,t,{from=.0,to=.12,d=2,ease='sine.out'}={}){per(x,c=>ft(tl,c.g.position,{x:c.home.x*(1+from)},{x:c.home.x*(1+to)},t,d,ease))},
  mask(tl,x,t,{d=.55,st=.02,dir='up'}={}){per(x,(c,i)=>{const h=c.size*1.12,s=dir==='up'?-1:1;tl.set(c.u.uClip.value,{x:-1e6,z:1e6,y:-c.size*.24,w:c.size*.92},t-.001);ft(tl,c.u.uOff.value,{y:s*h},{y:0},t+c.li*.09+i*st,d,'expo.out')})},
  maskOut(tl,x,t,{d=.4,st=.012,dir='up'}={}){per(x,(c,i)=>{const s=dir==='up'?1:-1;tl.set(c.u.uClip.value,{x:-1e6,z:1e6,y:-c.size*.24,w:c.size*.92},t-.001);ft(tl,c.u.uOff.value,{y:0},{y:s*c.size*1.14},t+i*st,d,'expo.in')})},
  slideLines(tl,x,t,{d=.55,dist=1300,st=.08,alt=true}={}){x.lines.forEach((L,i)=>L.chars.forEach(c=>ft(tl,c.g.position,{x:c.home.x+(alt&&i%2?-1:1)*dist},{x:c.home.x},t+i*st,d,'expo.out')))},
  slideOut(tl,x,t,{d=.4,dist=1400,st=.05}={}){x.lines.forEach((L,i)=>L.chars.forEach(c=>ft(tl,c.g.position,{x:c.home.x},{x:c.home.x+(i%2?1:-1)*dist},t+i*st,d,'expo.in')))},
  drop(tl,x,t,{d=.5,dist=1500,st=.025}={}){per(x,(c,i)=>ft(tl,c.g.position,{y:c.home.y+dist},{y:c.home.y},t+i*st,d,'bounce.out'))},
  elastic(tl,x,t,{d=1.1,from=.5}={}){ft(tl,x.g.scale,{x:from,y:from,z:1},{x:1,y:1,z:1},t,d,'elastic.out(1,.45)');per(x,c=>ft(tl,c.u.uA,{value:0},{value:1},t,.08,'none'))},
  shatter(tl,x,t,{d=1,to=1.4,ease='power2.out',st=0}={}){per(x,(c,i)=>{ft(tl,c.u.uFrag,{value:0.0001},{value:to},t+i*st,d,ease);ft(tl,c.u.uA,{value:1},{value:0},t+i*st+d*.45,d*.55,'power1.in')})},
  assemble(tl,x,t,{d=.8,from=1.2,st=.02}={}){per(x,(c,i)=>{ft(tl,c.u.uFrag,{value:from},{value:0},t+i*st,d,'expo.out');ft(tl,c.u.uA,{value:0},{value:1},t+i*st,d*.35,'none')})},
  scatter(tl,x,t,{d=.9,r=900}={}){per(x,(c,i)=>{const a=rnd(i+3)*6.28,q=r*(.5+rnd(i+9));ft(tl,c.g.position,{x:c.home.x,y:c.home.y,z:0},{x:c.home.x+Math.cos(a)*q,y:c.home.y+Math.sin(a)*q,z:(rnd(i+5)-.3)*1600},t,d,'expo.in');ft(tl,c.g.rotation,{z:0,x:0},{z:(rnd(i)-.5)*7,x:(rnd(i+1)-.5)*5},t,d,'expo.in');ft(tl,c.u.uA,{value:1},{value:0},t+d*.7,d*.3,'none')})},
  through(tl,x,t,{d=.7,z=2700}={}){ft(tl,x.g.position,{z:x.o.z},{z},t,d,'expo.in')},
  fade(tl,x,t,{d=.35,a=1,b=0}={}){per(x,c=>ft(tl,c.u.uA,{value:a},{value:b},t,d,'power1.inOut'))},
  drift(tl,x,t,{d=2,to=1.05,from=1}={}){ft(tl,x.g.scale,{x:from,y:from,z:from},{x:to,y:to,z:to},t,d,'sine.out')},
  pulse(tl,x,times,amp=.05){times.forEach(q=>{ft(tl,x.g.scale,{x:1+amp,y:1+amp,z:1+amp},{x:1,y:1,z:1},q,.38,'power3.out')})},
  path(tl,x,t,{d=1,f,st=.03}){per(x,(c,i)=>{const o={k:0};tl.fromTo(o,{k:0},{k:1,duration:d,ease:'power3.inOut',immediateRender:false,onUpdate(){const p=f(o.k,c,i);c.g.position.set(p[0],p[1],p[2]||0);c.g.rotation.z=p[3]||0}},t+i*st)})},
};
