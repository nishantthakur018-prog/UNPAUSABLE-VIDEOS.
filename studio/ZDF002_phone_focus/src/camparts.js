// Phone camera module, phone body, light rays, field lines, sensor pixels and the branding card.
// Units: the camera module is about 1.3 wide. Optical axis is +Y: light comes in from the top, the sensor is at the bottom.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { rng } from './textures.js';
import { glowSprite } from './props.js';

const sh = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
function ctex(w, h, draw, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.canvas = c;
  return t;
}

export const MAT = {};
function mats() {
  if (MAT.ready) return MAT;
  MAT.ready = true;
  MAT.black = new THREE.MeshPhysicalMaterial({ color: 0x15161a, roughness: 0.55, clearcoat: 0.2 });
  MAT.blackGloss = new THREE.MeshPhysicalMaterial({ color: 0x0b0c0f, roughness: 0.18, clearcoat: 1, metalness: 0.2 });
  MAT.can = new THREE.MeshPhysicalMaterial({ color: 0xc9ccd2, metalness: 1, roughness: 0.28, clearcoat: 0.3 });
  MAT.alu = new THREE.MeshPhysicalMaterial({ color: 0x9aa3b0, metalness: 1, roughness: 0.22 });
  MAT.gold = new THREE.MeshPhysicalMaterial({ color: 0xe8b04a, metalness: 1, roughness: 0.25 });
  const wire = ctex(64, 512, (g, w, h) => { for (let y = 0; y < h; y += 8) { const gr = g.createLinearGradient(0, y, 0, y + 8); gr.addColorStop(0, '#6a2a08'); gr.addColorStop(0.5, '#ffb07a'); gr.addColorStop(1, '#6a2a08'); g.fillStyle = gr; g.fillRect(0, y, w, 8); } });
  wire.repeat.set(1, 6);
  MAT.copper = new THREE.MeshPhysicalMaterial({ color: 0xe07a3a, map: wire, metalness: 1, roughness: 0.3, emissive: 0xff5a10, emissiveIntensity: 0 });
  MAT.magnetN = new THREE.MeshPhysicalMaterial({ color: 0xd8333a, metalness: 0.4, roughness: 0.35, clearcoat: 0.6 });
  MAT.magnetS = new THREE.MeshPhysicalMaterial({ color: 0x2f6cf0, metalness: 0.4, roughness: 0.35, clearcoat: 0.6 });
  MAT.glass = new THREE.MeshPhysicalMaterial({ color: 0xe8f6ff, roughness: 0.03, metalness: 0, transparent: true, opacity: 0.32, clearcoat: 1, iridescence: 1, iridescenceIOR: 1.6, iridescenceThicknessRange: [200, 600], side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 2.2 });
  MAT.glassEdge = new THREE.MeshPhysicalMaterial({ color: 0x9fd8ff, roughness: 0.1, transparent: true, opacity: 0.55, clearcoat: 1 });
  MAT.ir = new THREE.MeshPhysicalMaterial({ color: 0x66d6ff, roughness: 0.05, transparent: true, opacity: 0.45, clearcoat: 1, iridescence: 1, iridescenceThicknessRange: [300, 700], depthWrite: false });
  MAT.pcb = new THREE.MeshPhysicalMaterial({ color: 0x0f3b2a, roughness: 0.45, clearcoat: 0.6 });
  MAT.flex = new THREE.MeshPhysicalMaterial({ color: 0xd9861e, roughness: 0.4, clearcoat: 0.8, transparent: true, opacity: 0.95 });
  MAT.spring = new THREE.MeshPhysicalMaterial({ color: 0xd9c08a, metalness: 1, roughness: 0.25 });
  const die = ctex(512, 512, (g, w, h) => {
    g.fillStyle = '#1a1030'; g.fillRect(0, 0, w, h);
    const cols = ['#ff3b4f', '#3bff7a', '#3b8bff', '#3bff7a'];
    for (let y = 0; y < 64; y++) for (let x = 0; x < 64; x++) { g.fillStyle = cols[(y % 2) * 2 + (x % 2)]; g.globalAlpha = 0.55; g.fillRect(x * 8 + 1, y * 8 + 1, 6, 6); }
    g.globalAlpha = 1; g.strokeStyle = '#c8a24a'; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
  });
  MAT.die = new THREE.MeshPhysicalMaterial({ map: die, roughness: 0.15, metalness: 0.3, clearcoat: 1, iridescence: 0.8, iridescenceThicknessRange: [250, 650] });
  return MAT;
}

// ---------- one lens element: an aspheric-looking meniscus made with a lathe ----------
export function lensElement(R = 0.26, { bulge = 0.05, back = -0.02, edge = 0.03, wavy = 0 } = {}) {
  const M = mats();
  const pts = [];
  const n = 28;
  for (let i = 0; i <= n; i++) { const r = R * i / n; const u = r / R; pts.push(new THREE.Vector2(r, edge / 2 + bulge * (1 - u * u) + wavy * Math.sin(u * Math.PI * 2) * u)); }
  for (let i = n; i >= 0; i--) { const r = R * i / n; const u = r / R; pts.push(new THREE.Vector2(r, -edge / 2 + back * (1 - u * u) - wavy * 0.6 * Math.sin(u * Math.PI * 1.5) * u)); }
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.LatheGeometry(pts, 72), M.glass); body.renderOrder = 4; g.add(body);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(R, edge * 0.55, 8, 72), M.glassEdge); rim.rotation.x = Math.PI / 2; g.add(rim);
  const flange = new THREE.Mesh(new THREE.RingGeometry(R, R * 1.18, 72), M.black); flange.rotation.x = -Math.PI / 2; g.add(flange);
  g.body = body;
  return g;
}
export const LENS_SPECS = [
  [0.2, { bulge: 0.06, back: 0.01, edge: 0.03 }],
  [0.22, { bulge: 0.02, back: -0.04, edge: 0.025 }],
  [0.24, { bulge: 0.035, back: 0.02, edge: 0.025, wavy: 0.012 }],
  [0.26, { bulge: -0.01, back: -0.03, edge: 0.03, wavy: 0.015 }],
  [0.28, { bulge: 0.02, back: 0.025, edge: 0.03, wavy: 0.02 }],
];
export function lensStack(gap = 0.085) {
  const g = new THREE.Group(); g.elements = [];
  LENS_SPECS.forEach(([R, o], i) => { const e = lensElement(R, o); e.position.y = (LENS_SPECS.length - 1 - i) * gap; g.add(e); g.elements.push(e); e.baseY = e.position.y; });
  return g;
}

// square plate with a round hole (extruded), lying flat
function holePlate(w, d, hole, thick, mat) {
  const s = new THREE.Shape(); s.moveTo(-w / 2, -d / 2); s.lineTo(w / 2, -d / 2); s.lineTo(w / 2, d / 2); s.lineTo(-w / 2, d / 2); s.lineTo(-w / 2, -d / 2);
  const hp = new THREE.Path(); hp.absarc(0, 0, hole, 0, Math.PI * 2, true); s.holes.push(hp);
  const geo = new THREE.ExtrudeGeometry(s, { depth: thick, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.008, bevelSegments: 2, curveSegments: 48 });
  geo.rotateX(-Math.PI / 2);
  return new THREE.Mesh(geo, mat);
}
function flatSpring(r = 0.47) {
  const M = mats(); const g = new THREE.Group();
  const ring = new THREE.Mesh(new THREE.TorusGeometry(r * 0.72, 0.012, 6, 64), M.spring); ring.rotation.x = Math.PI / 2; ring.scale.z = 0.35; g.add(ring);
  for (let i = 0; i < 4; i++) {
    const a = i * Math.PI / 2 + Math.PI / 4;
    const pts = []; for (let k = 0; k <= 20; k++) { const u = k / 20; const aa = a + u * 1.2; const rr = r * (0.72 + 0.28 * u); pts.push(new THREE.Vector3(Math.cos(aa) * rr, 0, Math.sin(aa) * rr)); }
    g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, 0.011, 6), M.spring));
    const pad = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.012, 0.09), M.spring); pad.position.copy(pts[20]); g.add(pad);
  }
  return g;
}

// ---------- full camera module ----------
export function cameraModule() {
  const M = mats(); const g = new THREE.Group(); const P = {};
  const add = (name, obj, y) => { obj.position.y = y; obj.userData.y0 = y; g.add(obj); P[name] = obj; return obj; };
  // PCB + flex
  const pcb = new THREE.Group();
  pcb.add(new THREE.Mesh(new THREE.BoxGeometry(1.35, 0.06, 1.35), M.pcb));
  for (let i = 0; i < 10; i++) for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.008, 0.04), M.gold); p.position.set(-0.6 + i * 0.133, 0.031, s * 0.63); pcb.add(p); }
  const flex = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.02, 1.2), M.flex); flex.position.set(0.15, -0.02, 1.2); pcb.add(flex);
  add('pcb', pcb, 0);
  // image sensor
  const sensor = new THREE.Group();
  sensor.add(new THREE.Mesh(new THREE.BoxGeometry(0.82, 0.05, 0.7), M.blackGloss));
  const die = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.5), M.die); die.rotation.x = -Math.PI / 2; die.position.y = 0.026; sensor.add(die);
  for (let i = 0; i < 12; i++) for (const s of [-1, 1]) { const wb = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.008, 0.06), M.gold); wb.position.set(-0.3 + i * 0.055, 0.02, s * 0.29); sensor.add(wb); }
  add('sensor', sensor, 0.055); P.die = die;
  // holder with IR filter
  add('holder', holePlate(1.15, 1.15, 0.34, 0.12, M.black), 0.1);
  add('ir', new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.018, 0.58), M.ir), 0.25);
  // lower spring
  add('spring1', flatSpring(), 0.3);
  // lens carrier (barrel) + lenses + coil move together as 'carrier'
  const car = new THREE.Group();
  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.31, 0.31, 0.5, 64, 1, true), M.black); barrel.material = M.black.clone(); barrel.material.side = THREE.DoubleSide; car.add(barrel);
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.31, 0.02, 8, 64), M.blackGloss); lip.rotation.x = Math.PI / 2; lip.position.y = 0.25; car.add(lip);
  const stack = lensStack(0.085); stack.position.y = -0.17; car.add(stack);
  const coil = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.22, 64, 1, true), M.copper); coil.material.side = THREE.DoubleSide; car.add(coil);
  const coilTop = new THREE.Mesh(new THREE.RingGeometry(0.31, 0.38, 64), M.copper); coilTop.rotation.x = -Math.PI / 2; coilTop.position.y = 0.11; car.add(coilTop);
  add('carrier', car, 0.55); P.coil = coil; P.stack = stack; P.barrel = barrel;
  // magnets (4, on the sides of the can)
  const mags = new THREE.Group();
  for (let i = 0; i < 4; i++) {
    const a = i * Math.PI / 2; const m = new THREE.Group();
    const n = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.32, 0.5), M.magnetN); n.position.x = -0.05; m.add(n);
    const s2 = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.32, 0.5), M.magnetS); s2.position.x = 0.05; m.add(s2);
    m.position.set(Math.cos(a) * 0.48, 0, Math.sin(a) * 0.48); m.rotation.y = -a; mags.add(m);
  }
  add('magnets', mags, 0.55);
  add('spring2', flatSpring(), 0.82);
  // shield can: four walls + top with hole
  const can = new THREE.Group(); const canM = M.can.clone();
  for (let i = 0; i < 4; i++) { const w = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.58, 0.02), canM); const a = i * Math.PI / 2; w.position.set(Math.sin(a) * 0.6, 0, Math.cos(a) * 0.6); w.rotation.y = a; can.add(w); }
  const top = holePlate(1.2, 1.2, 0.33, 0.02, canM); top.position.y = 0.28; can.add(top);
  add('can', can, 0.56);
  // cover glass + bezel ring (part of the phone's camera bump)
  const cover = new THREE.Group();
  const bez = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.05, 16, 72), M.alu); bez.rotation.x = Math.PI / 2; cover.add(bez);
  const cg = new THREE.Mesh(new THREE.CylinderGeometry(0.41, 0.41, 0.025, 72), M.glass); cover.add(cg);
  add('cover', cover, 1.0);
  sh(g);
  g.traverse(o => { if (o.isMesh && o.material.transparent) o.castShadow = false; });
  // spread per part for the exploded view
  const SPREAD = { pcb: -0.9, sensor: -0.45, holder: -0.15, ir: 0.15, spring1: 0.35, carrier: 0.75, magnets: 0.75, spring2: 1.25, can: 1.75, cover: 2.4 };
  const ROT = { magnets: 0.6, can: -0.5, spring1: 0.8, spring2: -0.8, cover: 0.3 };
  g.P = P;
  g.state = { explode: 0, focus: 0, magOut: 0 };
  // explode 0..1 ; focus -1..1 moves the carrier along the axis; magOut pushes the magnets outward for viewing
  g.set = ({ explode = 0, focus = 0, magOut = 0, canGone = 0 } = {}) => {
    for (const k in P) { const o = P[k]; if (o.userData.y0 === undefined) continue; o.position.y = o.userData.y0 + explode * (SPREAD[k] || 0); o.rotation.y = explode * (ROT[k] || 0); }
    P.carrier.position.y += focus * 0.07;
    P.magnets.children.forEach((m, i) => { const a = i * Math.PI / 2, r = 0.48 + magOut * 0.25; m.position.set(Math.cos(a) * r, 0, Math.sin(a) * r); });
    P.can.visible = canGone < 0.99; P.can.scale.setScalar(1 + canGone * 0.3);
    canM.transparent = canGone > 0; canM.opacity = 1 - canGone;
  };
  g.set();
  return g;
}

// ---------- phone (back faces +Z) ----------
export function phone({ color = 0x1b2a4a } = {}) {
  const M = mats(); const g = new THREE.Group();
  const bodyM = new THREE.MeshPhysicalMaterial({ color, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.15, metalness: 0.15 });
  const body = new THREE.Mesh(new RoundedBoxGeometry(5.6, 11.6, 0.62, 8, 0.75), bodyM); g.add(body);
  const frame = new THREE.Mesh(new RoundedBoxGeometry(5.66, 11.66, 0.42, 8, 0.78), M.alu); g.add(frame);
  // screen on the front (-Z)
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 11.2), new THREE.MeshBasicMaterial({ color: 0x05070b })); scr.position.z = -0.315; scr.rotation.y = Math.PI; g.add(scr); g.screen = scr;
  // camera bump, top-left of the back
  const bump = new THREE.Mesh(new RoundedBoxGeometry(2.4, 2.4, 0.22, 6, 0.5), new THREE.MeshPhysicalMaterial({ color: 0x24375e, roughness: 0.15, clearcoat: 1, metalness: 0.2 }));
  bump.position.set(-1.25, 3.95, 0.38); g.add(bump);
  // main lens (front view of the module)
  const lens = frontLens(0.62); lens.position.set(-1.25, 4.3, 0.5); g.add(lens); g.lens = lens;
  const lens2 = frontLens(0.36); lens2.position.set(-0.75, 3.3, 0.5); g.add(lens2);
  const flash = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.04, 32), new THREE.MeshPhysicalMaterial({ color: 0xfff6d8, roughness: 0.3, emissive: 0xffeeaa, emissiveIntensity: 0.1 }));
  flash.rotation.x = Math.PI / 2; flash.position.set(-1.8, 3.35, 0.5); g.add(flash); g.flash = flash;
  sh(g);
  return g;
}
// what you see looking straight into a phone camera: bezel, dark glass, concentric inner rings, coloured coating glints
export function frontLens(R = 0.6) {
  const M = mats(); const g = new THREE.Group();
  const bez = new THREE.Mesh(new THREE.TorusGeometry(R, R * 0.1, 20, 80), M.alu); g.add(bez);
  const well = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.95, R * 0.8, R * 0.3, 64, 1, true), M.blackGloss); well.rotation.x = Math.PI / 2; well.position.z = -R * 0.15; g.add(well);
  const back = new THREE.Mesh(new THREE.CircleGeometry(R * 0.8, 64), new THREE.MeshPhysicalMaterial({ color: 0x050608, roughness: 0.2, clearcoat: 1, iridescence: 1, iridescenceThicknessRange: [300, 900] }));
  back.position.z = -R * 0.3; g.add(back);
  for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(R * (0.25 + i * 0.15), R * 0.012, 8, 64), new THREE.MeshPhysicalMaterial({ color: [0x3a7bff, 0x9b5cff, 0x30ffc0, 0x5a6a80][i], metalness: 0.8, roughness: 0.2, emissive: [0x0a1f55, 0x22104a, 0x0a3a30, 0x000000][i] })); r.position.z = -R * (0.28 - i * 0.05); g.add(r); }
  const dome = new THREE.Mesh(new THREE.SphereGeometry(R * 0.92, 48, 24, 0, Math.PI * 2, 0, 0.55), new THREE.MeshPhysicalMaterial({ color: 0x0c1018, roughness: 0.02, transparent: true, opacity: 0.35, clearcoat: 1, iridescence: 1, depthWrite: false }));
  dome.rotation.x = Math.PI / 2; dome.position.z = -R * 0.72; g.add(dome);
  // inner aperture iris
  const iris = new THREE.Mesh(new THREE.RingGeometry(R * 0.12, R * 0.24, 6), new THREE.MeshPhysicalMaterial({ color: 0x1a1c22, metalness: 0.9, roughness: 0.3 })); iris.position.z = -R * 0.12; g.add(iris);
  const glint = glowSprite(0xbfe0ff, R * 0.4); glint.position.set(-R * 0.35, R * 0.35, 0.05); g.add(glint); g.glint = glint;
  return g;
}

// ---------- a glowing tube along a curve with moving dashes (rays, field lines, current) ----------
export function flowTube(points, { radius = 0.01, color = [1, 0.9, 0.6], speed = 1, dashes = 12, closed = false } = {}) {
  const curve = new THREE.CatmullRomCurve3(points, closed);
  const geo = new THREE.TubeGeometry(curve, Math.max(32, points.length * 8), radius, 8, closed);
  const mat = new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 }, uHead: { value: 1 }, uOp: { value: 1 }, uColor: { value: new THREE.Vector3(...color) }, uDash: { value: dashes }, uSpeed: { value: speed } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uTime,uHead,uOp,uDash,uSpeed; uniform vec3 uColor; varying vec2 vUv;
      void main(){ float u = vUv.x; if (u > uHead) discard;
        float d = 0.45 + 0.55*smoothstep(0.3, 0.9, 0.5+0.5*sin((u*uDash - uTime*uSpeed)*6.2831));
        float tip = smoothstep(uHead-0.05, uHead, u);
        gl_FragColor = vec4(uColor*(1.6*d + tip*2.0), uOp); }`,
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false,
  });
  const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; m.renderOrder = 6;
  m.set = (t, head = 1, op = 1) => { mat.uniforms.uTime.value = t; mat.uniforms.uHead.value = head; mat.uniforms.uOp.value = op; m.visible = head > 0.001 && op > 0.001; };
  return m;
}

// straight glowing segment that can be re-pointed each frame
export function beam(color = 0xffe7a0) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 8, 1, true), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.8, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
  m.renderOrder = 7; m.frustumCulled = false; const tmp = new THREE.Vector3();
  m.set = (a, b, r = 0.006, op = 0.8) => { m.position.copy(a).add(b).multiplyScalar(0.5); tmp.subVectors(b, a); const L = tmp.length(); m.scale.set(r, Math.max(L, 1e-4), r); if (L > 1e-5) m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), tmp.normalize()); m.material.opacity = op; m.visible = op > 0.01; };
  return m;
}

// ---------- a photo drawn in code (flower + bokeh) and a plane that shows it with adjustable blur ----------
let _photo;
export function photoTexture() {
  if (_photo) return _photo;
  const r = rng(5);
  _photo = ctex(768, 1024, (g, w, h) => {
    const bg = g.createLinearGradient(0, 0, 0, h); bg.addColorStop(0, '#0f5a6e'); bg.addColorStop(0.6, '#1d8a5a'); bg.addColorStop(1, '#0d3b2a'); g.fillStyle = bg; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) { g.globalAlpha = 0.18 + r() * 0.25; g.fillStyle = ['#ffd46b', '#9cf0ff', '#ffffff', '#b6ff8a'][i % 4]; g.beginPath(); g.arc(r() * w, r() * h * 0.7, 20 + r() * 60, 0, 7); g.fill(); }
    g.globalAlpha = 1;
    g.strokeStyle = '#2f9a3a'; g.lineWidth = 22; g.beginPath(); g.moveTo(w * 0.5, h * 0.55); g.bezierCurveTo(w * 0.45, h * 0.75, w * 0.58, h * 0.85, w * 0.52, h); g.stroke();
    g.fillStyle = '#3fbf4a'; g.beginPath(); g.ellipse(w * 0.64, h * 0.78, 90, 34, -0.5, 0, 7); g.fill();
    const cx = w * 0.5, cy = h * 0.45;
    for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; g.save(); g.translate(cx, cy); g.rotate(a); const pg = g.createLinearGradient(0, 0, 0, -230); pg.addColorStop(0, '#ff2f7a'); pg.addColorStop(1, '#ffb0d0'); g.fillStyle = pg; g.beginPath(); g.ellipse(0, -125, 52, 120, 0, 0, 7); g.fill(); g.strokeStyle = 'rgba(160,0,60,0.5)'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, -30); g.lineTo(0, -220); g.stroke(); g.restore(); }
    const cg = g.createRadialGradient(cx, cy, 5, cx, cy, 75); cg.addColorStop(0, '#ffef5a'); cg.addColorStop(1, '#e08a00'); g.fillStyle = cg; g.beginPath(); g.arc(cx, cy, 75, 0, 7); g.fill();
    for (let i = 0; i < 90; i++) { const a = r() * 7, d = Math.sqrt(r()) * 65; g.fillStyle = '#7a3a00'; g.beginPath(); g.arc(cx + Math.cos(a) * d, cy + Math.sin(a) * d, 4, 0, 7); g.fill(); }
    // a bee
    const bx = w * 0.72, by = h * 0.28;
    g.fillStyle = 'rgba(255,255,255,0.7)'; g.beginPath(); g.ellipse(bx - 10, by - 34, 22, 34, -0.4, 0, 7); g.fill(); g.beginPath(); g.ellipse(bx + 18, by - 30, 20, 30, 0.4, 0, 7); g.fill();
    g.fillStyle = '#ffc61a'; g.beginPath(); g.ellipse(bx, by, 46, 30, 0.2, 0, 7); g.fill();
    g.fillStyle = '#1a1a1a'; for (const dx of [-14, 8]) { g.fillRect(bx + dx, by - 28, 12, 56); } g.beginPath(); g.arc(bx - 44, by - 6, 16, 0, 7); g.fill();
  });
  _photo.wrapS = _photo.wrapT = THREE.ClampToEdgeWrapping;
  return _photo;
}
export function photoPlane(w, h) {
  const mat = new THREE.ShaderMaterial({
    uniforms: { map: { value: photoTexture() }, uBlur: { value: 0 }, uBright: { value: 1 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D map; uniform float uBlur, uBright; varying vec2 vUv;
      void main(){ vec3 c = vec3(0.); float n = 0.;
        for (int i = 0; i < 24; i++){ float a = float(i)*2.39996; float r = sqrt(float(i)/24.0)*uBlur; c += texture2D(map, vUv + vec2(cos(a), sin(a))*r*vec2(1.0,0.75)).rgb; n += 1.; }
        gl_FragColor = vec4(c/n*uBright, 1.0);
        #include <colorspace_fragment>
      }`,
    toneMapped: false,
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
  m.setBlur = b => { mat.uniforms.uBlur.value = b; };
  return m;
}

// ---------- a canvas panel whose drawing is redone on demand (graphs, labels, logo) ----------
export function canvasPanel(w, h, pxW, pxH, draw) {
  const c = document.createElement('canvas'); c.width = pxW; c.height = pxH;
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide }));
  m.renderOrder = 8;
  m.redraw = (...a) => { const g = c.getContext('2d'); g.clearRect(0, 0, pxW, pxH); draw(g, pxW, pxH, ...a); tex.needsUpdate = true; };
  m.redraw(0);
  return m;
}

// the Hook Lab logo: a hook drawn with paths + the name
export function drawLogo(g, w, h, k = 1, glitch = 0) {
  g.save();
  const cx = w / 2;
  const draw = (dx, color) => {
    g.save(); g.translate(dx, 0);
    // hook icon
    g.lineCap = 'round'; g.lineWidth = 26; g.strokeStyle = color;
    g.beginPath(); g.moveTo(cx, h * 0.08); g.lineTo(cx, h * 0.36); g.arc(cx - 52, h * 0.36, 52, 0, Math.PI * 0.95, false); g.stroke();
    g.beginPath(); g.moveTo(cx - 104, h * 0.37); g.lineTo(cx - 84, h * 0.30); g.stroke();
    g.beginPath(); g.arc(cx, h * 0.06, 16, 0, 7); g.lineWidth = 12; g.stroke();
    // lens ring around the hook
    g.lineWidth = 10; g.beginPath(); g.arc(cx - 26, h * 0.25, 150, 0, 7); g.stroke();
    g.font = `900 ${Math.round(h * 0.15)}px Cap, sans-serif`; g.textAlign = 'center'; g.fillStyle = color;
    g.fillText('THE HOOK LAB', cx, h * 0.74);
    g.font = `700 ${Math.round(h * 0.065)}px Cap, sans-serif`; g.globalAlpha *= 0.85;
    g.fillText('HOW THINGS REALLY WORK', cx, h * 0.88);
    g.restore();
  };
  g.globalAlpha = k;
  if (glitch > 0) { g.globalCompositeOperation = 'lighter'; draw(-14 * glitch, '#ff2a6a'); draw(14 * glitch, '#2af0ff'); g.globalCompositeOperation = 'source-over'; }
  draw(0, '#ffffff');
  g.restore();
}
