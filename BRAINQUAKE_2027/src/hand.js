// First-person hands: one skinned mesh, posed by finger curls. Kept as dark, rim-lit forms so any viewer can be "you".
import * as THREE from 'three';import H from './hand_data.json';import G from './grip.json';export const GRIP={tip:new THREE.Vector3(...G.tip),dir:new THREE.Vector3(...G.dir)};
const dec=(s,T)=>new T(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer);
const geo=new THREE.BufferGeometry();{const p=dec(H.pos,Float32Array);geo.setAttribute('position',new THREE.BufferAttribute(p,3));geo.setIndex(new THREE.BufferAttribute(dec(H.idx,Uint32Array),1));const si=dec(H.si,Uint8Array),u=new Uint16Array(si);geo.setAttribute('skinIndex',new THREE.BufferAttribute(u,4));geo.setAttribute('skinWeight',new THREE.BufferAttribute(dec(H.sw,Float32Array),4));geo.computeVertexNormals()}
const FN=['thumb','index','middle','ring','pinky'];
export const handMat=()=>{const m=new THREE.MeshStandardMaterial({color:'#3b4058',roughness:.62});m.userData.rim={value:new THREE.Color('#35D9E8')};m.userData.k={value:.35};m.onBeforeCompile=s=>{s.uniforms.rimC=m.userData.rim;s.uniforms.rimK=m.userData.k;s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 rimC;uniform float rimK;').replace('#include <opaque_fragment>','float rf=pow(1.-saturate(dot(normalize(vViewPosition),normal)),3.);outgoingLight+=rimC*rf*rimK;\n#include <opaque_fragment>')};return m};
export class Hand{
  constructor(parent,left=false){this.g=new THREE.Group();this.in=new THREE.Group();this.g.add(this.in);if(left)this.in.scale.x=-1;this.mat=handMat();const B=this.bones=H.bones.map(b=>{const o=new THREE.Bone();o.name=b.name;return o});
    H.bones.forEach((b,i)=>{const pa=b.parent<0?null:H.bones[b.parent];B[i].position.set(...b.a.map((v,k)=>v-(pa?pa.a[k]:0)));if(pa)B[b.parent].add(B[i]);const d=new THREE.Vector3(...b.b).sub(new THREE.Vector3(...b.a)).normalize();B[i].userData.ax=new THREE.Vector3().crossVectors(d,new THREE.Vector3(0,1,0)).normalize();B[i].userData.d=d});
    const me=new THREE.SkinnedMesh(geo,this.mat);me.add(B[0]);me.frustumCulled=false;me.castShadow=me.receiveShadow=true;me.bind(new THREE.Skeleton(B));this.in.add(me);this.me=me;
    const sl=new THREE.Mesh(new THREE.CylinderGeometry(.040,.074,1.1,28,20,true),new THREE.MeshStandardMaterial({color:'#141a2b',roughness:.95,side:THREE.DoubleSide}));const sp=sl.geometry.attributes.position;for(let i=0;i<sp.count;i++){const y=sp.getY(i),a=Math.atan2(sp.getZ(i),sp.getX(i)),k=1+.035*Math.sin(y*85+a*2)+.02*Math.sin(a*5+y*30);sp.setX(i,sp.getX(i)*k);sp.setZ(i,sp.getZ(i)*k)}sl.geometry.computeVertexNormals();sl.rotation.x=-Math.PI/2;sl.position.set(0,.003,.615);sl.scale.y=1;sl.castShadow=true;const cf=new THREE.Mesh(new THREE.TorusGeometry(.040,.0065,10,32),sl.material);cf.position.set(0,.003,.066);cf.castShadow=true;this.in.add(sl,cf);
    this.id=Object.fromEntries(H.bones.map((b,i)=>[b.name,i]));parent.add(this.g);this.pose(POSE.relax)}
  pose(p,add){const q=new THREE.Quaternion();for(let f=0;f<5;f++){const n=FN[f],c=p[n];for(let k=0;k<3;k++){const b=this.bones[this.id[n+k]];let a=-(c[k]||0);if(add&&add[f]&&k<2)a-=add[f]*(k?.5:.5);b.quaternion.setFromAxisAngle(b.userData.ax,a);if(k===0){if(c[3])b.quaternion.premultiply(q.setFromAxisAngle(new THREE.Vector3(0,1,0),c[3]));if(c[4])b.quaternion.premultiply(q.setFromAxisAngle(new THREE.Vector3(0,0,1),c[4]))}}}}
}
// [curl base, curl mid, curl tip, spread(yaw), roll]
export const POSE={relax:{thumb:[.15,.2,.2,0,0],index:[.35,.4,.25],middle:[.42,.45,.28],ring:[.46,.48,.28],pinky:[.42,.45,.25]},
 type:{thumb:[.25,.12,.18,-.25,0],index:[.30,.62,.34,.06],middle:[.30,.68,.36,.02],ring:[.32,.66,.34,-.03],pinky:[.30,.52,.30,-.12]},
 grip:{...G.pose,ring:[1.22,1.25,.6,.0],pinky:[1.30,1.25,.6,-.06]},
 flat:{thumb:[.1,.12,.1,.1],index:[.12,.15,.1,.05],middle:[.10,.14,.1],ring:[.13,.16,.1],pinky:[.18,.18,.12,-.08]},
 hook:{thumb:[.45,.35,.3,-.4,.2],index:[1.0,1.05,.5],middle:[1.05,1.1,.5],ring:[1.05,1.1,.5],pinky:[1.0,1.05,.5]}};
export const mix=(a,b,k)=>Object.fromEntries(FN.map(n=>[n,[0,1,2,3,4].map(i=>(a[n][i]||0)*(1-k)+(b[n][i]||0)*k)]));
