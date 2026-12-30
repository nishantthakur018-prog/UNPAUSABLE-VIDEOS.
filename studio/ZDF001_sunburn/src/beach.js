// Props for the sunburn short: beach set, sun, UV rays, frying pan, thermometer,
// skin cross-section, DNA, cell, sunscreen. Every animated piece exposes update(...) that depends only on its inputs.
import * as THREE from 'three';
import { materials } from './materials.js';
import { glowTexture, rng } from './textures.js';
import { glowSprite } from './props.js';

const shadow = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
const std = (color, rough = 0.6, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: rough, ...extra });
function canvasTex(w, h, draw, repeat = [1, 1], srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

// ---------------- beach set ----------------
export function beachSet(scene, { sea = true } = {}) {
  const r = rng(4);
  const sandTex = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#e9cf98'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26000; i++) { const v = r(); g.fillStyle = v < 0.5 ? 'rgba(190,150,90,0.25)' : 'rgba(255,245,215,0.35)'; g.fillRect(r() * w, r() * h, 1.5, 1.5); }
    g.strokeStyle = 'rgba(200,165,105,0.18)'; g.lineWidth = 6;
    for (let k = 0; k < 9; k++) { g.beginPath(); for (let x = 0; x <= w; x += 8) g.lineTo(x, k * 60 + 20 + Math.sin(x * 0.03 + k) * 9); g.stroke(); }
  }, [14, 14]);
  const bump = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { const v = Math.floor(r() * 255); g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(r() * w, r() * h, 1, 1); } }, [40, 40], false);
  const sand = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), std(0xffffff, 0.95, { map: sandTex, bumpMap: bump, bumpScale: 1.2 }));
  sand.rotation.x = -Math.PI / 2; sand.position.y = -0.001; sand.receiveShadow = true; scene.add(sand);
  if (sea) {
    const seaM = new THREE.Mesh(new THREE.PlaneGeometry(200, 60), new THREE.MeshPhysicalMaterial({ color: 0x1f8fd0, roughness: 0.12, metalness: 0.1, clearcoat: 1 }));
    seaM.rotation.x = -Math.PI / 2; seaM.position.set(0, 0.002, -45); scene.add(seaM);
    const foam = new THREE.Mesh(new THREE.PlaneGeometry(200, 0.5), std(0xffffff, 0.8));
    foam.rotation.x = -Math.PI / 2; foam.position.set(0, 0.004, -15); scene.add(foam);
    scene.userData.sea = seaM; scene.userData.foam = foam;
  }
  return sand;
}

export function towel() {
  const t = canvasTex(256, 512, (g, w, h) => {
    const cols = ['#1d6fd6', '#ffffff', '#ff4b6e', '#ffffff'];
    for (let i = 0; i < 16; i++) { g.fillStyle = cols[i % 4]; g.fillRect(0, i * h / 16, w, h / 16 + 1); }
  });
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.015, 2.05), std(0xffffff, 0.95, { map: t }));
  m.position.y = 0.008; m.receiveShadow = true;
  return m;
}

export function umbrella() {
  const g = new THREE.Group();
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 2.1, 12), std(0xf2f2f2, 0.4)); pole.position.y = 1.05; g.add(pole);
  const t = canvasTex(512, 64, (c, w, h) => { for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#ffffff' : '#ff4b4b'; c.fillRect(i * w / 8, 0, w / 8 + 1, h); } });
  const canopy = new THREE.Mesh(new THREE.ConeGeometry(1.15, 0.38, 8, 1, true), std(0xffffff, 0.7, { map: t, side: THREE.DoubleSide }));
  canopy.position.y = 2.0; g.add(canopy);
  g.rotation.z = 0.12;
  return shadow(g);
}

// ---------------- sun ----------------
export function sun(size = 1) {
  const g = new THREE.Group();
  const core = new THREE.Mesh(new THREE.SphereGeometry(size, 48, 24), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.0, 0.9, 0.45).multiplyScalar(3), toneMapped: false }));
  g.add(core);
  const g1 = glowSprite(0xffd060, size * 5); g1.material.opacity = 0.9; g.add(g1);
  const g2 = glowSprite(0xfff2b0, size * 2.6); g.add(g2);
  // rotating ray fans
  const rays = new THREE.Group();
  const rm = new THREE.MeshBasicMaterial({ color: 0xffe28a, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
  for (let i = 0; i < 14; i++) {
    const tri = new THREE.Mesh(new THREE.ConeGeometry(size * 0.18, size * 2.2, 3), rm);
    const a = i / 14 * Math.PI * 2; tri.position.set(Math.cos(a) * size * 2.0, Math.sin(a) * size * 2.0, 0); tri.rotation.z = a - Math.PI / 2;
    rays.add(tri);
  }
  g.add(rays);
  g.update = (t, cam) => { rays.rotation.z = t * 0.25; if (cam) rays.quaternion.copy(cam.quaternion).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), t * 0.25)); const p = 1 + 0.04 * Math.sin(t * 3); g1.scale.setScalar(size * 5 * p); };
  return g;
}

// ---------------- UV ray: a glowing sine-wave tube with travelling pulses ----------------
export function waveRay(from, to, { amp = 0.05, waves = 8, radius = 0.012, color = [0.62, 0.25, 1.0], seed = 0 } = {}) {
  const dir = to.clone().sub(from); const L = dir.length(); dir.normalize();
  const side = new THREE.Vector3().crossVectors(dir, Math.abs(dir.y) > 0.9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0)).normalize();
  const pts = [];
  for (let i = 0; i <= 200; i++) { const u = i / 200; pts.push(from.clone().addScaledVector(dir, u * L).addScaledVector(side, Math.sin(u * waves * Math.PI * 2 + seed) * amp)); }
  const curve = new THREE.CatmullRomCurve3(pts);
  const geo = new THREE.TubeGeometry(curve, 400, radius, 8, false);
  const mat = new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 }, uHead: { value: 1 }, uTail: { value: 0 }, uColor: { value: new THREE.Vector3(...color) }, uOp: { value: 1 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uTime,uHead,uTail,uOp; uniform vec3 uColor; varying vec2 vUv;
      void main(){ float u = vUv.x; if (u > uHead || u < uTail) discard;
        float pulse = 0.55 + 0.45*pow(0.5+0.5*sin(u*60.0 - uTime*14.0), 3.0);
        float tip = smoothstep(uHead-0.04, uHead, u)*1.5;
        float edge = 1.0 - abs(vUv.y - 0.5)*0.0;
        gl_FragColor = vec4(uColor*(2.2*pulse + tip*2.0), uOp*edge); }`,
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false,
  });
  const m = new THREE.Mesh(geo, mat); m.frustumCulled = false;
  m.curve = curve; m.length = L;
  m.set = (time, head, tail = 0, op = 1) => { mat.uniforms.uTime.value = time; mat.uniforms.uHead.value = head; mat.uniforms.uTail.value = tail; mat.uniforms.uOp.value = op; m.visible = head > tail; };
  return m;
}

// glowing UV photon (a bright core + purple halo); place with .position
export function photon(size = 0.05) {
  const g = new THREE.Group();
  const halo = glowSprite(0x9a4dff, size * 3); g.add(halo);
  const core = glowSprite(0xf0d8ff, size); g.add(core);
  g.setOpacity = (o) => { halo.material.opacity = o; core.material.opacity = o; g.visible = o > 0.01; };
  return g;
}

// ---------------- frying pan + steam ----------------
export function fryingPan(R = 1.35) {
  const M = materials();
  const g = new THREE.Group();
  const dark = new THREE.MeshPhysicalMaterial({ color: 0x26282c, metalness: 0.7, roughness: 0.35, clearcoat: 0.5 });
  const pts = [new THREE.Vector2(0, 0), new THREE.Vector2(R, 0), new THREE.Vector2(R + 0.12, 0.22), new THREE.Vector2(R + 0.16, 0.24), new THREE.Vector2(R + 0.13, 0.25), new THREE.Vector2(R + 0.0, 0.035), new THREE.Vector2(0, 0.035)];
  const body = new THREE.Mesh(new THREE.LatheGeometry(pts, 96), dark); g.add(body);
  const handle = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.07, 0.16), std(0x2b1a10, 0.7)); handle.position.set(R + 0.9, 0.19, 0); handle.rotation.z = 0.12; g.add(handle);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.3, 12), M.steel); neck.rotation.z = Math.PI / 2 + 0.12; neck.position.set(R + 0.17, 0.17, 0); g.add(neck);
  // oil bubbles
  const r = rng(12); const bub = new THREE.Group();
  const bm = new THREE.MeshPhysicalMaterial({ color: 0xffe9a0, transparent: true, opacity: 0.6, roughness: 0.05, clearcoat: 1 });
  for (let i = 0; i < 70; i++) { const a = r() * Math.PI * 2, d = Math.sqrt(r()) * (R - 0.1); const s = new THREE.Mesh(new THREE.SphereGeometry(0.012 + r() * 0.025, 12, 8), bm); s.position.set(Math.cos(a) * d, 0.04, Math.sin(a) * d); s.userData.ph = r() * 10; bub.add(s); }
  g.add(bub);
  const oil = new THREE.Mesh(new THREE.CircleGeometry(R - 0.02, 64), new THREE.MeshPhysicalMaterial({ color: 0xc89a30, transparent: true, opacity: 0.35, roughness: 0.02, clearcoat: 1 }));
  oil.rotation.x = -Math.PI / 2; oil.position.y = 0.038; g.add(oil);
  g.update = (t) => { for (const s of bub.children) { const k = (t * 1.7 + s.userData.ph) % 1; s.scale.setScalar(0.3 + k * 1.1); s.visible = k < 0.92; } };
  return shadow(g);
}

// rising steam puffs (normal blended soft sprites), deterministic in t
export function steam(count = 26, { area = 1.2, height = 1.6, seed = 5, size = 0.45 } = {}) {
  const r = rng(seed); const g = new THREE.Group();
  const tex = glowTexture('rgba(255,255,255,0.9)', 'rgba(255,255,255,0)');
  for (let i = 0; i < count; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0.5 }));
    s.userData = { x: (r() - 0.5) * area, z: (r() - 0.5) * area * 0.6, ph: r(), sp: 0.5 + r() * 0.5 };
    g.add(s);
  }
  g.update = (t, strength = 1) => {
    for (const s of g.children) {
      const u = s.userData, k = (t * 0.45 * u.sp + u.ph) % 1;
      s.position.set(u.x + Math.sin(k * 6 + u.ph * 9) * 0.1, k * height, u.z);
      s.scale.setScalar(size * (0.35 + k));
      s.material.opacity = strength * 0.55 * Math.sin(k * Math.PI);
    }
  };
  return g;
}

// heat shimmer lines: wavy translucent ribbons rising
export function heatWaves(count = 7, { width = 0.8, height = 0.7, seed = 2, color = 0xff8a3c } = {}) {
  const g = new THREE.Group(); const r = rng(seed);
  for (let i = 0; i < count; i++) {
    const pts = []; for (let k = 0; k <= 20; k++) pts.push(new THREE.Vector3(Math.sin(k * 0.9) * 0.03, k / 20 * 0.28, 0));
    const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.006, 6), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
    m.userData = { x: (r() - 0.5) * width, z: (r() - 0.5) * 0.15, ph: r() };
    g.add(m);
  }
  g.update = (t, s = 1) => { for (const m of g.children) { const u = m.userData, k = (t * 0.7 + u.ph) % 1; m.position.set(u.x, k * height, u.z); m.material.opacity = s * 0.7 * Math.sin(k * Math.PI); } };
  return g;
}

// ---------------- thermometer ----------------
export function thermometer() {
  const g = new THREE.Group();
  const board = new THREE.Mesh(new THREE.BoxGeometry(0.26, 1.2, 0.04), std(0xffffff, 0.4)); board.position.y = 0.75; g.add(board);
  const marks = canvasTex(128, 512, (c, w, h) => {
    c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.fillStyle = '#222'; c.font = 'bold 22px sans-serif';
    for (let i = 0; i <= 10; i++) { const y = 470 - i * 42; c.fillRect(78, y, i % 2 ? 20 : 34, 4); if (i % 2 === 0) c.fillText(String(i * 5), 8, y + 8); }
    c.fillStyle = '#e23'; c.fillRect(78, 470 - 9 * 42 - 2, 40, 6);
  }, [1, 1]);
  const face = new THREE.Mesh(new THREE.PlaneGeometry(0.24, 1.0), new THREE.MeshStandardMaterial({ map: marks, roughness: 0.5 })); face.position.set(0, 0.78, 0.021); g.add(face);
  const glass = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.35, roughness: 0.05, clearcoat: 1 });
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.95, 24), glass); tube.position.set(0.02, 0.8, 0.06); g.add(tube);
  const bulbM = new THREE.MeshPhysicalMaterial({ color: 0xe0202a, emissive: 0x500000, roughness: 0.2, clearcoat: 1 });
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.06, 24, 16), bulbM); bulb.position.set(0.02, 0.27, 0.06); g.add(bulb);
  const liq = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 1, 16), bulbM); liq.position.set(0.02, 0.3, 0.06); g.add(liq);
  const stake = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.005, 0.25, 8), std(0x888888, 0.4, { metalness: 0.8 })); stake.position.y = 0.1; g.add(stake);
  // level 0..1 of the scale
  g.set = (lv) => { const hgt = 0.02 + lv * 0.84; liq.scale.y = hgt; liq.position.y = 0.3 + hgt / 2; };
  g.set(0.4);
  return shadow(g);
}

// ---------------- skin cross-section ----------------
// A cut-away block of skin. Top at y = 0. Front cut face at z = D/2.
export function skinBlock({ W = 1.6, D = 1.0 } = {}) {
  const g = new THREE.Group(); const r = rng(31);
  const layers = [ // name, top, bottom, color
    ['epi', 0.0, -0.22, 0xf2c3a6], ['derm', -0.22, -0.72, 0xe79a92], ['fat', -0.72, -0.95, 0xf6dd8c],
  ];
  const mats = {};
  for (const [n, a, b, c] of layers) {
    const m = std(c, 0.65); mats[n] = m;
    const box = new THREE.Mesh(new THREE.BoxGeometry(W, a - b, D), m); box.position.y = (a + b) / 2; g.add(box);
  }
  // top skin surface: subdivided plane we can swell + redden
  const topG = new THREE.PlaneGeometry(W, D, 80, 50); topG.rotateX(-Math.PI / 2);
  const base = topG.attributes.position.array.slice();
  const topM = new THREE.MeshPhysicalMaterial({ color: 0xe8ab8a, roughness: 0.5, sheen: 0.5, sheenColor: new THREE.Color(0xffc8b0), clearcoat: 0.1 });
  const top = new THREE.Mesh(topG, topM); top.position.y = 0.002; g.add(top);
  // the thin outer layer seen on the cut face
  const horny = new THREE.Mesh(new THREE.BoxGeometry(W, 0.035, 0.01), std(0xf6d6bc, 0.7)); horny.position.set(0, -0.016, D / 2 + 0.003); g.add(horny);
  // epidermis cells on the cut face (instanced), each with a nucleus
  const cellsG = new THREE.Group(); g.add(cellsG);
  const cellM = std(0xf7c9ae, 0.5), nucM = std(0x8a4a8c, 0.45);
  const cellGeo = new THREE.SphereGeometry(1, 16, 10), nucGeo = new THREE.SphereGeometry(1, 12, 8);
  const cells = [];
  for (let row = 0; row < 5; row++) for (let i = 0; i < 22; i++) {
    const x = -W / 2 + 0.04 + (i + (row % 2) * 0.5) * (W - 0.06) / 22, y = -0.055 - row * 0.034;
    if (x > W / 2 - 0.03) continue;
    const s = 0.026 - row * 0.0015 + r() * 0.004;
    const c = new THREE.Mesh(cellGeo, cellM); c.position.set(x, y, D / 2); c.scale.set(s * (row === 0 ? 1.5 : 1.05), s * (row === 0 ? 0.55 : 0.9), s * 0.6); cellsG.add(c);
    const n = new THREE.Mesh(nucGeo, nucM); n.position.set(x, y, D / 2 + s * 0.45); n.scale.setScalar(s * 0.38); cellsG.add(n);
    cells.push({ c, n, x, y, row });
  }
  // collagen fibres on the dermis face
  const fibM = std(0xf7c7c0, 0.7);
  for (let i = 0; i < 9; i++) {
    const pts = []; const y0 = -0.3 - i * 0.045; for (let k = 0; k <= 30; k++) pts.push(new THREE.Vector3(-W / 2 + k / 30 * W, y0 + Math.sin(k * 0.7 + i) * 0.012, D / 2));
    g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, 0.006, 6), fibM));
  }
  // fat lobules on the fat face
  const fm = std(0xffe9a8, 0.4);
  for (let i = 0; i < 18; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.055 + r() * 0.02, 18, 12), fm); b.position.set(-W / 2 + 0.07 + i * (W - 0.1) / 18, -0.835 + (r() - 0.5) * 0.05, D / 2 - 0.02); b.scale.z = 0.5; g.add(b); }
  // blood vessel loop across the dermis face (half buried in the cut face)
  const vesM = new THREE.MeshPhysicalMaterial({ color: 0xc0202a, roughness: 0.35, clearcoat: 0.6, emissive: 0x300000 });
  const vpts = [];
  for (let k = 0; k <= 60; k++) { const u = k / 60; const x = -W / 2 + u * W; vpts.push(new THREE.Vector3(x, -0.5 + Math.sin(u * Math.PI * 3) * 0.09 + (Math.abs(Math.sin(u * Math.PI * 3)) > 0.8 ? 0.05 : 0), D / 2)); }
  const vCurve = new THREE.CatmullRomCurve3(vpts);
  const vessel = new THREE.Mesh(new THREE.TubeGeometry(vCurve, 200, 1, 16), vesM); g.add(vessel);
  // second deeper vessel
  const v2pts = []; for (let k = 0; k <= 40; k++) { const u = k / 40; v2pts.push(new THREE.Vector3(-W / 2 + u * W, -0.64 + Math.sin(u * 9 + 1) * 0.02, D / 2)); }
  const v2Curve = new THREE.CatmullRomCurve3(v2pts);
  const vessel2 = new THREE.Mesh(new THREE.TubeGeometry(v2Curve, 120, 1, 14), vesM.clone()); vessel2.material.color.set(0x8a1a3a); g.add(vessel2);
  // red blood cells (discs) that travel along the main vessel
  const rbcM = new THREE.MeshPhysicalMaterial({ color: 0xff2a2a, roughness: 0.3, clearcoat: 0.8, emissive: 0x550000 });
  const rbcGeo = new THREE.TorusGeometry(0.6, 0.45, 10, 20);
  const rbcs = [];
  for (let i = 0; i < 46; i++) { const m = new THREE.Mesh(rbcGeo, rbcM); m.userData = { ph: r(), off: (r() - 0.5) * 0.8, sp: 0.7 + r() * 0.5, rot: r() * 6 }; g.add(m); rbcs.push(m); }
  // hairs
  const hairM = std(0x3a2618, 0.6);
  for (let i = 0; i < 7; i++) { const h = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.005, 0.18, 6), hairM); h.position.set(-W / 2 + 0.15 + i * 0.22 + r() * 0.05, 0.07, (r() - 0.3) * D * 0.7); h.rotation.set(0.3 + r() * 0.3, 0, (r() - 0.5) * 0.6); g.add(h); }

  const c0 = new THREE.Color(0xe8ab8a), c1 = new THREE.Color(0xe2493c);
  const d0 = new THREE.Color(0xe79a92), d1 = new THREE.Color(0xf0605a);
  g.vCurve = vCurve; g.W = W; g.D = D; g.cells = cells; g.top = top;
  // state: swell 0..1, red 0..1, flood 0..1 (vessel width + rbc count), t for rbc flow
  g.set = ({ swell = 0, red = 0, flood = 0, t = 0 } = {}) => {
    const p = topG.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = base[i * 3], z = base[i * 3 + 2];
      const bump = Math.exp(-((x / (W * 0.38)) ** 2) - ((z / (D * 0.55)) ** 2));
      p.setY(i, swell * 0.09 * bump + 0.004 * Math.sin(x * 40) * Math.sin(z * 37));
    }
    p.needsUpdate = true; topG.computeVertexNormals();
    topM.color.copy(c0).lerp(c1, red);
    mats.derm.color.copy(d0).lerp(d1, red * 0.6);
    mats.epi.color.set(0xf2c3a6).lerp(new THREE.Color(0xf2948a), red * 0.5);
    const vr = 0.026 + flood * 0.03;
    vesM.emissiveIntensity = 1 + flood * 1.5;
    for (const [i, m] of rbcs.entries()) {
      const u = m.userData; const active = i < 14 + flood * 32;
      const k = ((t * 0.12 * u.sp * (1 + flood) + u.ph) % 1);
      const p0 = vCurve.getPointAt(k);
      m.position.set(p0.x, p0.y + u.off * vr * 0.6, p0.z + vr * 0.75);
      m.scale.setScalar(active ? 0.014 + flood * 0.004 : 0.0001);
      m.rotation.set(0.3, u.rot + t, 0.2);
    }
  };
  // vessel thickness is done by rebuilding the tube radius through a scale on a unit-radius tube around its own curve
  // (cheap: precompute two tubes and blend via visibility)
  const thin = new THREE.TubeGeometry(vCurve, 200, 0.026, 16), thick = new THREE.TubeGeometry(vCurve, 200, 0.056, 16);
  vessel.geometry = thin; vessel2.geometry = new THREE.TubeGeometry(v2Curve, 120, 0.018, 14);
  const thickM = new THREE.Mesh(thick, vesM); thickM.visible = false; g.add(thickM);
  const mid = new THREE.Mesh(new THREE.TubeGeometry(vCurve, 200, 0.041, 16), vesM); mid.visible = false; g.add(mid);
  const set0 = g.set;
  g.set = (o = {}) => {
    set0(o); const f = o.flood || 0;
    vessel.visible = f < 0.33; mid.visible = f >= 0.33 && f < 0.66; thickM.visible = f >= 0.66;
  };
  // a white sunscreen film over the top (scale y to grow)
  const film = new THREE.Mesh(new THREE.BoxGeometry(W, 0.05, D), new THREE.MeshPhysicalMaterial({ color: 0xfafaff, roughness: 0.35, clearcoat: 0.6, transparent: true, opacity: 0.92 }));
  film.position.y = 0.03; film.visible = false; g.add(film); g.film = film;
  g.set();
  return shadow(g);
}

// ---------------- DNA double helix (along Y) ----------------
export function dnaHelix({ turns = 3, height = 3, radius = 0.32, pairs = 36 } = {}) {
  const g = new THREE.Group();
  const bbM = new THREE.MeshPhysicalMaterial({ color: 0x2f7dff, roughness: 0.25, clearcoat: 1, emissive: 0x0a1f55 });
  const bbM2 = new THREE.MeshPhysicalMaterial({ color: 0xff9f1c, roughness: 0.25, clearcoat: 1, emissive: 0x552800 });
  const strand = (ph, m) => {
    const pts = []; for (let i = 0; i <= 240; i++) { const u = i / 240; const a = u * turns * Math.PI * 2 + ph; pts.push(new THREE.Vector3(Math.cos(a) * radius, u * height - height / 2, Math.sin(a) * radius)); }
    return new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 480, 0.035, 12), m);
  };
  g.add(strand(0, bbM), strand(Math.PI, bbM2));
  const cols = [0x3ad16a, 0xff3b5c, 0xffd21f, 0x9b5cff];
  const rungs = [];
  for (let i = 0; i < pairs; i++) {
    const u = (i + 0.5) / pairs; const a = u * turns * Math.PI * 2; const y = u * height - height / 2;
    const pair = new THREE.Group(); pair.position.y = y; pair.rotation.y = -a; g.add(pair);
    const halves = [];
    for (const s of [1, -1]) {
      const piv = new THREE.Group(); piv.position.x = s * radius; pair.add(piv);
      const m = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, radius * 0.96, 12), new THREE.MeshPhysicalMaterial({ color: cols[(i * 2 + (s > 0 ? 0 : 1)) % 4], roughness: 0.3, clearcoat: 0.8 }));
      m.rotation.z = Math.PI / 2; m.position.x = -s * radius * 0.48; piv.add(m);
      const ball = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 12), s > 0 ? bbM : bbM2); piv.add(ball);
      halves.push({ piv, m });
    }
    rungs.push({ pair, halves, y, a });
  }
  g.rungs = rungs;
  return shadow(g);
}

// ---------------- cell: translucent membrane, nucleus, organelles ----------------
export function cell(R = 0.6, seed = 3) {
  const g = new THREE.Group(); const r = rng(seed);
  const mem = new THREE.Mesh(new THREE.SphereGeometry(R, 64, 48), new THREE.ShaderMaterial({
    uniforms: { uCol: { value: new THREE.Color(0xffb0a0) }, uRim: { value: new THREE.Color(0xff6f8a) }, uAlert: { value: 0 }, uOp: { value: 1 } },
    vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 uCol,uRim; uniform float uAlert,uOp; varying vec3 vN; varying vec3 vV;
      void main(){ float f = pow(1.0 - abs(dot(vN,vV)), 2.2); vec3 c = mix(uCol, uRim, f); c = mix(c, vec3(1.0,0.08,0.1), uAlert*0.7);
        gl_FragColor = vec4(c*(0.9+f*0.8), uOp*(0.22 + f*0.7)); }`,
    transparent: true, depthWrite: false, side: THREE.DoubleSide,
  }));
  mem.renderOrder = 3; g.add(mem);
  const nucM = new THREE.MeshPhysicalMaterial({ color: 0x7a3fa0, roughness: 0.35, clearcoat: 0.8, emissive: 0x220833 });
  const nuc = new THREE.Mesh(new THREE.SphereGeometry(R * 0.36, 40, 30), nucM); g.add(nuc);
  const nucl = new THREE.Mesh(new THREE.SphereGeometry(R * 0.1, 20, 14), std(0x3a1450, 0.5)); nucl.position.set(R * 0.1, R * 0.1, R * 0.28); g.add(nucl);
  const org = new THREE.Group(); g.add(org);
  const mito = std(0xff8a3c, 0.45);
  for (let i = 0; i < 9; i++) {
    const m = new THREE.Mesh(new THREE.CapsuleGeometry(R * 0.05, R * 0.14, 6, 12), mito);
    const d = new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).normalize().multiplyScalar(R * (0.55 + r() * 0.25));
    m.position.copy(d); m.rotation.set(r() * 3, r() * 3, r() * 3); org.add(m);
  }
  const ves = std(0x6fd3ff, 0.3);
  for (let i = 0; i < 12; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(R * 0.035, 12, 8), ves); m.position.copy(new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).normalize().multiplyScalar(R * (0.5 + r() * 0.35))); org.add(m); }
  // blebs (bubbles that grow out of the membrane before it breaks up)
  const blebs = [];
  const blebM = mem.material.clone(); blebM.uniforms = THREE.UniformsUtils.clone(mem.material.uniforms);
  for (let i = 0; i < 10; i++) { const d = new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).normalize(); const b = new THREE.Mesh(new THREE.SphereGeometry(R * 0.25, 32, 24), blebM); b.userData.d = d; b.userData.ph = r(); g.add(b); blebs.push(b); }
  // apoptotic bodies: fragments that fly apart
  const frags = [];
  for (let i = 0; i < 14; i++) {
    const fg = new THREE.Group();
    const s = new THREE.Mesh(new THREE.SphereGeometry(R * (0.12 + r() * 0.1), 24, 16), blebM); fg.add(s);
    if (i % 2 === 0) { const n = new THREE.Mesh(new THREE.SphereGeometry(R * 0.07, 14, 10), nucM); fg.add(n); }
    fg.userData.v = new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).normalize().multiplyScalar(R * (1.2 + r()));
    fg.userData.spin = r() * 4; fg.visible = false; g.add(fg); frags.push(fg);
  }
  g.mem = mem; g.nuc = nuc; g.nucM = nucM;
  // alert 0..1 (red pulsing), bleb 0..1, burst time since break-up (<0 before)
  g.set = ({ t = 0, alert = 0, bleb = 0, burst = -1 } = {}) => {
    const whole = burst < 0;
    mem.visible = nuc.visible = nucl.visible = org.visible = whole;
    const wob = 1 + Math.sin(t * 5) * 0.015 * (1 + alert * 2);
    mem.scale.set(wob, 2 - wob, wob);
    const shrink = 1 - 0.25 * bleb; g.scale.setScalar(shrink);
    mem.material.uniforms.uAlert.value = alert * (0.5 + 0.5 * Math.sin(t * 14));
    nucM.emissive.setRGB(0.13 + alert * 0.5 * (0.5 + 0.5 * Math.sin(t * 14)), 0.03, 0.2);
    org.rotation.y = t * 0.2;
    for (const b of blebs) {
      const k = whole ? Math.max(0, bleb - b.userData.ph * 0.5) / (1 - b.userData.ph * 0.5) : 0;
      b.visible = whole && k > 0.01;
      b.position.copy(b.userData.d).multiplyScalar(R * (0.85 + 0.25 * k)); b.scale.setScalar(Math.min(1, k * 1.4) * (1 + 0.05 * Math.sin(t * 8 + b.userData.ph * 9)));
    }
    for (const f of frags) {
      f.visible = !whole;
      if (!whole) { const e = 1 - Math.exp(-burst * 2.2); f.position.copy(f.userData.v).multiplyScalar(e); f.rotation.set(burst * f.userData.spin, burst, 0); f.scale.setScalar(1 - 0.3 * Math.min(1, burst / 3)); }
    }
  };
  g.set();
  return g;
}

// ---------------- sunscreen bottle (nozzle on +Y) ----------------
export function sunscreen() {
  const g = new THREE.Group();
  const lbl = canvasTex(512, 256, (c, w, h) => {
    const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#ffb21f'); gr.addColorStop(1, '#ff6a00'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    c.fillStyle = '#fff'; c.beginPath(); c.arc(110, 128, 60, 0, 7); c.fill();
    c.fillStyle = '#ff8a00'; c.beginPath(); c.arc(110, 128, 34, 0, 7); c.fill();
    c.fillStyle = '#fff'; c.font = 'bold 74px sans-serif'; c.fillText('SPF', 200, 120); c.font = 'bold 84px sans-serif'; c.fillText('50', 210, 205);
  });
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.11, 0.3, 10, 32), new THREE.MeshPhysicalMaterial({ map: lbl, roughness: 0.3, clearcoat: 0.8 }));
  body.scale.z = 0.62; g.add(body);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.085, 0.09, 24), std(0xffffff, 0.3)); cap.position.y = 0.27; g.add(cap);
  const noz = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.025, 0.06, 12), std(0xffffff, 0.3)); noz.position.y = 0.34; g.add(noz);
  g.body = body; g.tip = new THREE.Vector3(0, 0.37, 0);
  return shadow(g);
}

// warm "inside the body" backdrop for a stage made with makeStage
export function insideBody(scene) {
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(0x6a1830); u.mid.value.set(0xa8344c); u.horizon.value.set(0xe07a78); u.floorC.value.set(0x7a2236);
  scene.traverse(o => { if (o.material && o.material.isShadowMaterial) o.visible = false; });
  // drifting blurred blobs for depth
  const r = rng(77); const blobs = new THREE.Group();
  for (let i = 0; i < 16; i++) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.3 + r() * 0.5, 24, 16), new THREE.MeshStandardMaterial({ color: r() < 0.5 ? 0xff9a9a : 0xffc2a8, roughness: 0.6, transparent: true, opacity: 0.35 }));
    m.position.set((r() - 0.5) * 12, (r() - 0.5) * 8, -4 - r() * 8); m.userData.ph = r() * 6; blobs.add(m);
  }
  scene.add(blobs);
  blobs.update = t => { for (const m of blobs.children) m.position.y += Math.sin(t * 0.5 + m.userData.ph) * 0.0; blobs.position.y = Math.sin(t * 0.3) * 0.15; };
  return blobs;
}
