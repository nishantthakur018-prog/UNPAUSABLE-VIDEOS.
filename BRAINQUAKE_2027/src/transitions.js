// THE LINE: one graphic element that carries the whole film. Cursor -> timeline -> pen stroke -> path -> laptop lid light -> door gap -> horizon -> blank for the viewer's goal.
import * as THREE from 'three';import {fx} from './visual_effects.js';
export class Line{constructor(parent){this.s={x:0,y:0,len:12,th:120,rot:0,a:0,r:.21,g:.85,b:.91,glow:.4};this.m=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({transparent:true,depthTest:false}));this.m.renderOrder=5;parent.add(this.m)}
  apply(blink=1){const s=this.s;this.m.visible=s.a*blink>.003;this.m.position.set(s.x,s.y,0);this.m.scale.set(Math.max(.01,s.len),Math.max(.01,s.th),1);this.m.rotation.z=s.rot;this.m.material.color.setRGB(s.r*(1+s.glow),s.g*(1+s.glow),s.b*(1+s.glow));this.m.material.opacity=s.a}}
export const CY={r:.035,g:.69,b:.80},AM={r:1,g:.46,b:.063},IC={r:.84,g:.90,b:.955},MI={r:.0024,g:.0033,b:.006};
export const T={
  hit(tl,t,{ca=.05,flash=0,zoom=.10,bloom=.7}={}){tl.fromTo(fx,{ca},{ca:.0025,duration:.5,ease:'expo.out',immediateRender:false},t);if(zoom)tl.fromTo(fx,{zoom},{zoom:0,duration:.35,ease:'power3.out',immediateRender:false},t);tl.fromTo(fx,{bloom},{bloom:.36,duration:.6,ease:'power2.out',immediateRender:false},t);if(flash)tl.fromTo(fx,{flash},{flash:0,duration:.28,ease:'power2.out',immediateRender:false},t)},
  glitch(tl,t,d=.4,g=1){tl.fromTo(fx,{glitch:0},{glitch:g,duration:d*.4,ease:'steps(4)',immediateRender:false},t);tl.to(fx,{glitch:0,duration:d*.6,ease:'steps(5)'},t+d*.4)},
  zoomIn(tl,t,d=.5,z=.5){tl.fromTo(fx,{zoom:0},{zoom:z,duration:d,ease:'expo.in',immediateRender:false},t);tl.set(fx,{zoom:0},t+d)},
  to(tl,k,a,b,t,d,ease='power2.inOut'){tl.fromTo(fx,{[k]:a},{[k]:b,duration:d,ease,immediateRender:false},t)}};
