// Right eye cut in half, seen from above, looking up the screen. Nose side = left.
// The blind spot is on the nose side of the eye because the picture is flipped by the lens: a dot on the RIGHT lands on the LEFT.
import * as T from 'three';import {RoomEnvironment} from './lib/RoomEnvironment.js';
const S=(t,a,b)=>{const x=Math.min(1,Math.max(0,(t-a)/(b-a)));return x*x*(3-2*x)};
export function makeEye(W,H){
  const r=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(W,H,false);r.localClippingEnabled=true;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.05;
  const s=new T.Scene();s.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;s.environmentIntensity=.55;
  const cut=[new T.Plane(new T.Vector3(0,0,-1),0)],G=new T.Group();s.add(G);
  const key=new T.DirectionalLight(0xffffff,2.2);key.position.set(-2,2.5,4);s.add(key);const rim=new T.DirectionalLight(0x35d9e8,1.6);rim.position.set(3,-1,-2);s.add(rim);
  const N=new T.Vector3(0,.417,0),RI=.93,ang=15.5*Math.PI/180;              // nodal point, inner radius, blind spot angle
  const hit=d=>{const b=N.dot(d),c=N.lengthSq()-RI*RI;return N.clone().addScaledVector(d,-b+Math.sqrt(b*b-c))};
  const D=hit(new T.Vector3(-Math.sin(ang),-Math.cos(ang),0)),F=hit(new T.Vector3(0,-1,0)),aD=Math.atan2(D.y,D.x),hw=.105;
  const M=(c,o={})=>new T.MeshPhysicalMaterial({color:c,roughness:.45,clippingPlanes:cut,side:T.DoubleSide,...o}),add=(geo,m)=>{const q=new T.Mesh(geo,m);G.add(q);return q};
  // retina picture: warm orange with vessels that start at the optic disc
  const tc=document.createElement('canvas');tc.width=tc.height=1024;const x=tc.getContext('2d');x.fillStyle='#b8431f';x.fillRect(0,0,1024,1024);
  let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
  for(let i=0;i<5000;i++){x.fillStyle=`rgba(${rnd()<.5?'90,20,10':'240,130,70'},.06)`;x.beginPath();x.arc(rnd()*1024,rnd()*1024,2+rnd()*9,0,7);x.fill()}
  const P=v=>[512+v.x/RI*500,512-v.y/RI*500],[dx,dy]=P(D);
  const ves=(a,l,w,px,py,n)=>{x.strokeStyle=n%2?'rgba(110,8,12,.85)':'rgba(150,24,20,.8)';for(let i=0;i<l;i++){a+=(rnd()-.5)*.22;const nx=px+Math.cos(a)*13,ny=py+Math.sin(a)*13;x.lineWidth=w*(1-i/l)+1;x.lineCap='round';x.beginPath();x.moveTo(px,py);x.lineTo(nx,ny);x.stroke();px=nx;py=ny;if(n<2&&i>5&&rnd()<.1)ves(a+(rnd()<.5?-.6:.6),l-i,w*.6,px,py,n+1)}};
  for(const a of[-3.0,-2.5,-2.0,-1.62,-1.2,-.12,-.3])ves(a,46,10,dx,dy,0);
  const tex=new T.CanvasTexture(tc);tex.colorSpace=T.SRGBColorSpace;
  const cup=new T.SphereGeometry(RI,96,64),pa=cup.attributes.position,uv=cup.attributes.uv;for(let i=0;i<pa.count;i++)uv.setXY(i,.5+pa.getX(i)/RI*.488,.5+pa.getY(i)/RI*.488);
  const front=new T.Plane(new T.Vector3(0,-1,0),.72),inner=add(cup,M(0xffffff,{map:tex,roughness:.6}));inner.material.clippingPlanes=[...cut,front];
  add(new T.SphereGeometry(1,96,64),M(0xe9e4dc,{roughness:.35,clippingPlanes:[...cut,front]}));
  // cut faces: sclera, choroid and retina; the retina stops at the nerve
  const a0=Math.PI/2+.76,a1=Math.PI/2-.76+2*Math.PI,gD=aD+2*Math.PI;
  const face=(ri,ro,c,b,e,z)=>{const m=add(new T.RingGeometry(ri,ro,160,1,b,e-b),new T.MeshStandardMaterial({color:c,roughness:.7,side:T.DoubleSide}));m.position.z=z;return m};
  const gd=gD>a1?gD-2*Math.PI:gD;
  for(const[b,e]of[[a0,gd-hw],[gd+hw,a1]]){face(.95,1.0,0xf3efe8,b,e,.001);face(.925,.952,0x5a1512,b,e,.002);face(.885,.927,0xff8a4a,b,e,.003)}
  // light sensors along the retina, none at the nerve
  const sens=new T.InstancedMesh(new T.CapsuleGeometry(.0085,.03,4,8),new T.MeshBasicMaterial({color:0x35d9e8}),130);G.add(sens);let n=0;const o=new T.Object3D();
  for(let i=0;i<150&&n<130;i++){const a=a0+.25+(a1-a0-.5)*i/149;if(Math.abs(a-gd)<hw+.02)continue;o.position.set(Math.cos(a)*.868,Math.sin(a)*.868,.012);o.rotation.z=a-Math.PI/2;o.updateMatrix();sens.setMatrixAt(n++,o.matrix)}sens.count=n;
  // optic nerve
  const dir=D.clone().normalize(),end=D.clone().addScaledVector(dir,.62).add(new T.Vector3(-.03,-.05,0)),path=new T.CatmullRomCurve3([D.clone().addScaledVector(dir,-.015),D.clone().addScaledVector(dir,.3),end]);
  add(new T.TubeGeometry(path,40,.125,32),M(0xd8b98a,{roughness:.55}));
  for(let i=-4;i<=4;i++){const off=new T.Vector3(-dir.y,dir.x,0).multiplyScalar(i*.024),m=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(path.points.map(p=>p.clone().add(off))),30,.0105,8),new T.MeshStandardMaterial({color:i%2?0xffe2a8:0xf0c47e,roughness:.5}));G.add(m)}
  const disc=new T.Mesh(new T.CircleGeometry(.1,40),new T.MeshBasicMaterial({color:0xffe9c4,side:T.DoubleSide,clippingPlanes:cut}));disc.position.copy(D).multiplyScalar(.985);disc.lookAt(0,0,0);G.add(disc);
  const halo=new T.Mesh(new T.TorusGeometry(.17,.011,12,64),new T.MeshBasicMaterial({color:0x8667ff,transparent:true}));halo.position.copy(D).setZ(.05);G.add(halo);
  // front of the eye: cornea, iris, lens
  const cor=add(new T.SphereGeometry(.62,64,48),M(0xcfeefa,{transparent:true,opacity:.28,roughness:.05,clippingPlanes:[...cut,new T.Plane(new T.Vector3(0,1,0),-.72)]}));cor.position.y=.56;
  for(const k of[-1,1]){const m=new T.Mesh(new T.BoxGeometry(.42,.05,.02),new T.MeshStandardMaterial({color:0x2f8fb0,roughness:.5}));m.position.set(k*.42,.7,.02);m.rotation.z=-k*.12;G.add(m)}
  const iris=add(new T.RingGeometry(.2,.64,64),M(0x2f8fb0));iris.rotation.x=Math.PI/2;iris.position.y=.7;
  const lens=add(new T.SphereGeometry(.3,48,32),M(0xe8f6ff,{transparent:true,opacity:.55,roughness:.08}));lens.scale.set(1,.42,1);lens.position.y=.56;
  // cross and dot in front of the eye, and their light
  const Yt=1.72,X=(Yt-N.y)*Math.tan(ang),ice=new T.MeshBasicMaterial({color:0xedf4fa,toneMapped:false}),cy=new T.MeshBasicMaterial({color:0x35d9e8,toneMapped:false});
  for(const q of[[.17,.034],[.034,.17]]){const m=new T.Mesh(new T.PlaneGeometry(...q),ice);m.position.set(0,Yt,0);G.add(m)}
  const dt=new T.Mesh(new T.CircleGeometry(.07,40),cy);dt.position.set(X,Yt,0);G.add(dt);
  const ray=(a,b,c)=>{const l=a.distanceTo(b),m=new T.Mesh(new T.CylinderGeometry(.009,.009,l,8).translate(0,-l/2,0),new T.MeshBasicMaterial({color:c,toneMapped:false,transparent:true,opacity:.9}));m.position.copy(a);m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),a.clone().sub(b).normalize());G.add(m);return m};
  const r1=ray(new T.Vector3(0,Yt-.12,.03),F.clone().setZ(.03),0xedf4fa),r2=ray(new T.Vector3(X-.02,Yt-.09,.03),D.clone().setZ(.03),0x35d9e8);
  const cam=new T.PerspectiveCamera(20,W/H,.1,50),proj=v=>{const p=v.clone().applyMatrix4(G.matrixWorld).project(cam);return[(p.x+1)/2*W,(1-p.y)/2*H]};
  return{canvas:r.domElement,draw(t){
    const z=S(t,14.1,14.6),dist=16.4-8.6*z;                                 // push in to the blind spot for "no light sensors"
    const fx=-.02*(1-z)+(D.x+.05)*z,fy=-.22*(1-z)+(D.y-.17)*z;G.rotation.y=.16-.05*(t-11.5);
    cam.position.set(fx,fy-dist*.22,dist);cam.lookAt(fx,fy,0);
    const g1=S(t,11.7,12.1),g2=S(t,11.8,12.35);r1.scale.y=Math.max(.001,g1);r2.scale.y=Math.max(.001,g2);
    halo.scale.setScalar(1+.12*Math.sin(t*9));halo.material.opacity=S(t,12.1,12.35);
    G.updateMatrixWorld(true);cam.updateMatrixWorld(true);r.render(s,cam);
    return{disc:proj(D.clone().multiplyScalar(.86).setZ(.05)),nerve:proj(D.clone().addScaledVector(dir,.38).setZ(.1)),retina:proj(new T.Vector3(Math.cos(-1.0)*.905,Math.sin(-1.0)*.905,.01))}}};
}
