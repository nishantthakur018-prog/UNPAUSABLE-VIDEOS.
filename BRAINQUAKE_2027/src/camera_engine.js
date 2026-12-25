// Camera moves are written as keyframe tables: [time, position, look-at, fov, roll, ease into this key]
import * as THREE from 'three';
export class Rig{
  constructor(fov=50){this.cam=new THREE.PerspectiveCamera(fov,9/16,.01,400);this.s={x:0,y:0,z:0,lx:0,ly:0,lz:-1,fov,roll:0};this.hand=0;this.o={hand:.4}}
  keys(tl,K){let p=null;for(const [t,pos,look,fov=50,roll=0,ease='sine.inOut'] of K){const v={x:pos[0],y:pos[1],z:pos[2],lx:look[0],ly:look[1],lz:look[2],fov,roll};if(!p)tl.set(this.s,v,t);else if(ease==='cut')tl.set(this.s,v,t);else tl.fromTo(this.s,p.v,{...v,duration:t-p.t,ease,immediateRender:false},p.t);p={t,v}}}
  apply(t,shake=0){const s=this.s,c=this.cam,h=this.o.hand*.004,n=(a,b)=>Math.sin(t*a+b)*.6+Math.sin(t*a*2.17+b*1.7)*.3+Math.sin(t*a*4.3+b*3.1)*.1;
    const k=shake*.03,q=(a,b)=>Math.sin(t*a+b);
    c.position.set(s.x+n(.9,1)*h+q(61,1)*k,s.y+n(1.1,2)*h+q(73,2)*k,s.z+n(.7,3)*h);c.up.set(0,1,0);c.lookAt(s.lx+n(.8,4)*h*.8,s.ly+n(1.0,5)*h*.8,s.lz);c.rotateZ(s.roll+q(47,4)*k*.6+n(.6,6)*h*.5);if(c.fov!==s.fov){c.fov=s.fov;c.updateProjectionMatrix()}}
}
