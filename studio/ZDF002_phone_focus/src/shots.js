import * as THREE from 'three';
import { glowSprite, sparks } from './props.js';
import { cameraModule, phone, frontLens, lensStack, lensElement, LENS_SPECS, flowTube, beam, photoPlane, canvasPanel, drawLogo, MAT } from './camparts.js';
import { lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';

export const DURATION = 31.4;
// [fadeInStart, fullStart, fullEnd, fadeOutEnd] to black
export const FADES = [];

// dark navy tech studio with coloured rim lights
function techStage(makeStage, { key = 2.0, sunDir = [-3, 6, 5] } = {}) {
  const scene = makeStage({ shadowSize: 3, sunDir, sun: key });
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(0x03050b); u.mid.value.set(0x081226); u.horizon.value.set(0x123a63); u.floorC.value.set(0x050912);
  scene.traverse(o => { if (o.material && o.material.isShadowMaterial) o.visible = false; });
  const c1 = new THREE.PointLight(0x2ef2ff, 6, 12); c1.position.set(3, 2, -2.5); scene.add(c1);
  const c2 = new THREE.PointLight(0xff3d9a, 5, 12); c2.position.set(-3.2, 1.2, -2); scene.add(c2);
  scene.environmentIntensity = 1.2;
  return scene;
}
// floating dust motes catching the light (deterministic)
function motes(scene, n = 60, spread = 4, seed = 1) {
  const g = new THREE.Group(); let s = seed;
  const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) { const m = glowSprite(i % 3 ? 0x7fdcff : 0xffd0f0, 0.02 + r() * 0.03); m.material.opacity = 0.25 + r() * 0.35; m.userData = { p: V((r() - 0.5) * spread, r() * spread * 0.8, (r() - 0.5) * spread), ph: r() * 6 }; g.add(m); }
  g.update = t => g.children.forEach(m => { const u = m.userData; m.position.set(u.p.x + Math.sin(t * 0.3 + u.ph) * 0.1, u.p.y + Math.sin(t * 0.2 + u.ph * 2) * 0.08, u.p.z); });
  scene.add(g); return g;
}

// ============ 1: extreme macro of the lens elements gliding (the mystery) ============
function shot1({ makeStage }) {
  const scene = techStage(makeStage);
  const st = lensStack(0.16); scene.add(st);
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.9, 64, 1, true), MAT.black); ring.material = MAT.black.clone(); ring.material.side = THREE.DoubleSide; ring.position.y = 0.32;
  const gl = [0, 1, 2].map(i => { const g = glowSprite([0x9ff8ff, 0xffd0ff, 0xffffff][i], 0.15); scene.add(g); return g; });
  const mo = motes(scene, 40, 2, 3);
  const c = cam(30);
  return {
    scene, camera: c,
    update(t) {
      st.elements.forEach((e, i) => { e.position.y = e.baseY + Math.sin(t * 2.2 + i * 0.9) * 0.03 * (i % 2 ? 1 : -1) + easeInOut(range(t, 0, 1.6)) * 0.04 * i; e.rotation.y = t * 0.3 * (i % 2 ? 1 : -1); });
      gl.forEach((g, i) => { const a = t * 1.4 + i * 2.1; g.position.set(Math.cos(a) * 0.2, 0.05 + i * 0.25, Math.sin(a) * 0.2 + 0.05); g.material.opacity = 0.5 + 0.4 * Math.sin(t * 3 + i); });
      mo.update(t);
      const k = easeInOut(range(t, 0, 1.7));
      place(c, [lerp(0.75, 0.55, k), lerp(1.2, 0.95, k), lerp(1.0, 0.8, k)], [0.0, lerp(0.4, 0.32, k), 0]);
      const f = c.position.distanceTo(V(0, 0.45, 0));
      const rack = smooth(range(t, 0.2, 1.1));
      return { dof: { focus: lerp(f * 0.45, f, rack), aperture: 0.05, maxblur: 0.025 }, bloom: 1.0, ca: 2 };
    },
  };
}

// ============ 2: phone flies at the viewer, the lens snaps into focus ============
function shot2({ makeStage }) {
  const scene = techStage(makeStage, { sunDir: [-2, 5, 8] });
  const ph = phone(); scene.add(ph);
  const L = V(-1.25, 4.3, 0.5);
  const mo = motes(scene, 70, 10, 7);
  const c = cam(34);
  const TS = 1.15; // focus snap (global 2.75)
  return {
    scene, camera: c,
    update(t) {
      mo.update(t);
      const k = easeOut(range(t, 0, TS));
      ph.rotation.set(lerp(-0.5, -0.05, k), lerp(0.9, 0.12, k), lerp(0.4, 0.0, k));
      ph.position.set(lerp(2.5, 1.25, k), lerp(-6, -4.3, k), lerp(-22, 0, k));
      // after the snap: hold and drift in on the lens
      const k2 = easeInOut(range(t, TS, 2.15));
      const camZ = lerp(4.2, 3.1, k2);
      const s = shake(t, t > TS ? 5 * Math.exp(-(t - TS) * 6) : 0.4, 2);
      place(c, [0.15 + s[0] * 3, 0.1 + s[1] * 3, camZ], [0, 0, 0]);
      ph.lens.glint.material.opacity = 0.6 + 0.4 * Math.sin(t * 5);
      scene.updateMatrixWorld(true);
      const lensW = ph.localToWorld(L.clone());
      const dist = c.position.distanceTo(lensW);
      const snap = t < TS ? 0 : 1;
      const flash = t > TS ? Math.exp(-(t - TS) * 14) * 0.85 : 0;
      return { dof: { focus: snap ? dist : dist * 0.55, aperture: snap ? 0.012 : 0.04, maxblur: 0.025 }, bloom: 0.9, flash };
    },
  };
}

// ============ 3: the camera explodes into its parts ============
function shot3({ makeStage }) {
  const scene = techStage(makeStage);
  const m = cameraModule(); scene.add(m);
  const mo = motes(scene, 50, 4, 11);
  const c = cam(38);
  const flashes = [];
  return {
    scene, camera: c,
    update(t) {
      mo.update(t);
      const e = easeInOut(range(t, 0.35, 1.9));
      m.set({ explode: e });
      m.rotation.y = 0.6 + t * 0.35;
      const k = easeInOut(range(t, 0, 2.65));
      const s = shake(t, t > 0.35 && t < 0.6 ? 4 : 0.5, 5);
      place(c, [lerp(2.0, 2.9, k) + s[0], lerp(1.6, 2.2, k) + s[1], lerp(2.4, 3.6, k)], [0, lerp(0.6, 1.25, k), 0]);
      return { dof: { focus: c.position.distanceTo(V(0, 1.1, 0)), aperture: 0.0015, maxblur: 0.008 }, bloom: 0.8, ca: 1.5 };
    },
  };
}

// lens stack ray paths: parallel rays bend step by step and meet at F
function rayPaths(xs, topY, lensYs, F, past = 0.25) {
  return xs.map(x => {
    const pts = [V(x, topY, 0)];
    lensYs.forEach((y, i) => { const f = (i + 1) / (lensYs.length + 1); pts.push(V(x * (1 - f * 0.55), y, 0)); });
    const last = pts[pts.length - 1];
    pts.push(F.clone());
    const dir = F.clone().sub(last).normalize(); pts.push(F.clone().addScaledVector(dir, past));
    return pts;
  });
}

// ============ 4: macro on the stack of lenses bending light ============
function shot4({ makeStage }) {
  const scene = techStage(makeStage, { sunDir: [-2, 5, 6] });
  const st = lensStack(0.22); scene.add(st);
  const lensYs = st.elements.map(e => e.position.y).sort((a, b) => b - a);
  const xs = [-0.15, -0.1, -0.05, 0.05, 0.1, 0.15];
  const F = V(0, -0.55, 0);
  const rays = rayPaths(xs, 1.9, lensYs, F, 0.0).map((p, i) => { const r = flowTube(p.map((q, k) => k === 0 ? q : q), { radius: 0.006, color: [1.0, 0.85, 0.45], dashes: 6, speed: 2 }); scene.add(r); return r; });
  const fp = glowSprite(0xfff0b0, 0.2); fp.position.copy(F); scene.add(fp);
  const mo = motes(scene, 50, 3, 21);
  const c = cam(34);
  return {
    scene, camera: c,
    update(t) {
      mo.update(t);
      st.elements.forEach((e, i) => { e.rotation.y = t * 0.25 * (i % 2 ? 1 : -1); });
      rays.forEach((r, i) => r.set(t, easeIn(range(t, 0.4 + i * 0.06, 1.7 + i * 0.06)), 1));
      fp.material.opacity = smooth(range(t, 1.7, 2.1)) * (0.7 + 0.3 * Math.sin(t * 9)); fp.scale.setScalar(0.12 + 0.05 * Math.sin(t * 7));
      const k = easeInOut(range(t, 0, 3.5));
      const a = lerp(0.35, -0.2, k);
      place(c, [Math.sin(a) * lerp(1.6, 2.2, k), lerp(0.9, 0.55, k), Math.cos(a) * lerp(1.6, 2.2, k)], [0, lerp(0.6, 0.3, k), 0]);
      return { dof: { focus: c.position.distanceTo(V(0, 0.45, 0)), aperture: 0.006, maxblur: 0.014 }, bloom: 1.0, ca: 1.5 };
    },
  };
}

// ============ 5: the lenses never change shape (a squished ghost gets crossed out) ============
function shot5({ makeStage }) {
  const scene = techStage(makeStage);
  const [R, o] = LENS_SPECS[4];
  const ln = lensElement(R * 2.6, { ...o, bulge: o.bulge * 4, back: o.back * 3, edge: 0.07 }); ln.rotation.x = 1.15; ln.position.set(0.0, 1.2, 0); scene.add(ln);
  const ghost = lensElement(R * 2.6, { ...o, bulge: o.bulge * 4, back: o.back * 3, edge: 0.07 });
  ghost.traverse(c => { if (c.isMesh) { c.material = new THREE.MeshBasicMaterial({ color: 0xff3355, transparent: true, opacity: 0.35, depthWrite: false, side: THREE.DoubleSide, toneMapped: false }); } });
  ghost.rotation.x = 1.15; ghost.position.set(0, 1.2, 0.02); scene.add(ghost);
  const X = canvasPanel(1.1, 1.1, 256, 256, (g, w, h, k) => { g.strokeStyle = '#ff2a4a'; g.lineCap = 'round'; g.lineWidth = 30; g.shadowColor = '#ff2a4a'; g.shadowBlur = 20; const a = Math.min(1, k * 2), b = Math.max(0, k * 2 - 1); g.beginPath(); g.moveTo(40, 40); g.lineTo(40 + 176 * a, 40 + 176 * a); g.stroke(); if (b > 0) { g.beginPath(); g.moveTo(216, 40); g.lineTo(216 - 176 * b, 40 + 176 * b); g.stroke(); } });
  X.position.set(0, 1.2, 0.6); X.scale.setScalar(0.75); scene.add(X);
  const mo = motes(scene, 40, 3, 5);
  const c = cam(36);
  let lastK = -1;
  return {
    scene, camera: c,
    update(t) {
      mo.update(t);
      ln.rotation.z = t * 0.4;
      const sq = Math.sin(clamp(range(t, 0.3, 1.0)) * Math.PI) ;
      ghost.visible = t > 0.25 && t < 2.0;
      ghost.scale.set(1 + 0.25 * sq, 1 - 0.65 * sq, 1 + 0.25 * sq);
      ghost.rotation.z = t * 0.4;
      ghost.traverse(o => { if (o.isMesh) o.material.opacity = 0.35 * (1 - smooth(range(t, 1.5, 2.0))); });
      const xk = smooth(range(t, 0.75, 1.15)) * (1 - smooth(range(t, 1.6, 2.0)));
      const key = Math.round(smooth(range(t, 0.75, 1.15)) * 40);
      if (key !== lastK) { X.redraw(key / 40); lastK = key; }
      X.material.opacity = xk > 0 ? 1 - smooth(range(t, 1.6, 2.0)) : 0;
      const s = shake(t, t > 0.75 && t < 1.0 ? 3 : 0.4, 8);
      place(c, [0.3 + s[0], 1.6 + s[1], 4.0], [0, 1.15, 0]);
      return { dof: { focus: 4.0, aperture: 0.002, maxblur: 0.008 }, bloom: 0.9 };
    },
  };
}

// module with the can removed, magnets + field lines
function actuatorScene(makeStage) {
  const scene = techStage(makeStage);
  const m = cameraModule(); scene.add(m);
  m.set({ canGone: 1 });
  m.P.cover.visible = false; m.P.spring2.visible = false;
  // field lines: loops from magnets through the coil
  const lines = [];
  for (let i = 0; i < 8; i++) {
    const a = i / 8 * Math.PI * 2;
    const pts = [];
    for (let k = 0; k <= 24; k++) { const u = k / 24; const r = lerp(0.62, 0.3, Math.sin(u * Math.PI)); const y = 0.55 + Math.sin(u * Math.PI * 2) * 0.22; pts.push(V(Math.cos(a) * r, y + (u - 0.5) * 0.1, Math.sin(a) * r)); }
    const l = flowTube(pts, { radius: 0.007, color: [0.2, 0.95, 1.0], dashes: 5, speed: 1.2 }); scene.add(l); lines.push(l);
  }
  // electrons racing round the coil
  const el = []; for (let i = 0; i < 16; i++) { const g = glowSprite(0xffb050, 0.06); scene.add(g); el.push(g); }
  const coilGlow = new THREE.PointLight(0xff7a20, 0, 2); coilGlow.position.y = 0.55; scene.add(coilGlow);
  return { scene, m, lines, el, coilGlow };
}
function runCurrent(ctx, t, cur, y) {
  MAT.copper.emissiveIntensity = cur * (0.6 + 0.2 * Math.sin(t * 20));
  ctx.coilGlow.intensity = cur * 3; ctx.coilGlow.position.y = y;
  ctx.el.forEach((g, i) => { const a = t * 6 + i / ctx.el.length * Math.PI * 2; g.position.set(Math.cos(a) * 0.4, y + Math.sin(i * 3.1) * 0.08, Math.sin(a) * 0.4); g.material.opacity = cur * 0.9; });
}

// ============ 6: a coil of wire sits between magnets ============
function shot6({ makeStage }) {
  const ctx = actuatorScene(makeStage);
  const { scene, m, lines } = ctx;
  const can = cameraModule(); // a can that lifts off
  can.P.can.position.y = 0.56; scene.add(can.P.can);
  const mo = motes(scene, 40, 3, 31);
  const c = cam(38);
  return {
    scene, camera: c,
    update(t) {
      mo.update(t);
      const lift = easeIn(range(t, 0.0, 0.7));
      can.P.can.position.y = 0.56 + lift * 2.5; can.P.can.rotation.y = lift * 0.8; can.P.can.visible = lift < 0.99;
      const mo2 = smooth(range(t, 1.4, 2.3)) * 0.6;
      m.set({ canGone: 1, magOut: mo2 });
      m.rotation.y = 0.3 + t * 0.25;
      const hl = smooth(range(t, 0.5, 1.0));
      MAT.copper.emissiveIntensity = 0.25 * hl * (0.5 + 0.5 * Math.sin(t * 6));
      lines.forEach((l, i) => l.set(t, easeOut(range(t, 1.6 + i * 0.05, 2.6 + i * 0.05)), 0.8));
      const k = easeInOut(range(t, 0, 3.1));
      place(c, [lerp(1.5, 1.25, k), lerp(1.9, 1.5, k), lerp(1.7, 1.55, k)], [0, 0.5, 0]);
      return { dof: { focus: c.position.distanceTo(V(0, 0.55, 0)), aperture: 0.002, maxblur: 0.008 }, bloom: 0.9 };
    },
  };
}

// servo-like focus motion: steps with overshoot, deterministic in t
function servo(t) {
  const steps = [[0.5, 1], [1.5, -0.8], [2.4, 0.6], [3.3, -0.5], [4.2, 0.9], [5.1, 0.2]];
  let v = 0;
  for (const [ts, target] of steps) {
    if (t < ts) break;
    const a = t - ts; const prev = v;
    v = target + (prev - target) * Math.exp(-a * 12) * Math.cos(a * 30);
  }
  return v;
}

// ============ 7a/7b: current flows, the lens stack slides forward and back ============
function shot7({ makeStage }, variant) {
  const ctx = actuatorScene(makeStage);
  const { scene, m, lines } = ctx;
  m.set({ canGone: 1, magOut: 0.6 });
  const arrows = canvasPanel(0.35, 0.9, 128, 320, (g, w, h, dir) => {
    g.fillStyle = '#2ef2ff'; g.shadowColor = '#2ef2ff'; g.shadowBlur = 18;
    const tri = (y, up) => { g.beginPath(); g.moveTo(w / 2, up ? y - 40 : y + 40); g.lineTo(w / 2 - 44, up ? y + 20 : y - 20); g.lineTo(w / 2 + 44, up ? y + 20 : y - 20); g.fill(); };
    g.globalAlpha = dir > 0 ? 1 : 0.25; tri(70, true); g.globalAlpha = dir < 0 ? 1 : 0.25; tri(250, false);
    g.globalAlpha = 0.6; g.fillRect(w / 2 - 6, 110, 12, 100);
  });
  arrows.position.set(0.72, 0.62, 0.95); arrows.scale.setScalar(0.6); scene.add(arrows);
  const label = canvasPanel(1.2, 0.36, 512, 154, (g, w, h) => {
    g.fillStyle = 'rgba(8,20,40,0.85)'; g.strokeStyle = '#2ef2ff'; g.lineWidth = 6; g.beginPath(); g.roundRect(6, 6, w - 12, h - 12, 30); g.fill(); g.stroke();
    g.fillStyle = '#ffffff'; g.font = '900 64px Cap, sans-serif'; g.textAlign = 'center'; g.fillText('< 0.5 mm', w / 2, h / 2 + 22);
  });
  label.position.set(-0.05, 1.12, 0.62); label.scale.setScalar(0.42); scene.add(label);
  const mo = motes(scene, 40, 3, 41 + variant);
  const c = cam(variant ? 34 : 40);
  let lastDir = 0;
  return {
    scene, camera: c,
    update(t) {
      mo.update(t);
      const T = t + (variant ? 3.1 : 0);
      const f = servo(T);
      m.set({ canGone: 1, magOut: 0.6, focus: f * 1.6 });
      m.P.cover.visible = false; m.P.spring2.visible = false;
      m.rotation.y = variant ? 0.9 : 0.35 + t * 0.12;
      const cy = m.P.carrier.position.y;
      runCurrent(ctx, T, smooth(range(t, 0.0, 0.3)), cy);
      lines.forEach(l => l.set(T, 1, 0.55));
      const v = servo(T + 0.02) - servo(T - 0.02); const dir = Math.abs(v) < 0.004 ? 0 : Math.sign(v);
      if (dir !== lastDir) { arrows.redraw(dir); lastDir = dir; }
      arrows.material.opacity = smooth(range(t, 0.2, 0.5)); arrows.visible = !variant;
      label.visible = !!variant; label.material.opacity = smooth(range(t, 0.9, 1.3));
      if (variant) {
        const k = easeInOut(range(t, 0, 3));
        place(c, [lerp(-0.15, 0.05, k), lerp(1.0, 0.9, k), lerp(2.8, 2.5, k)], [-0.1, 0.75, 0]);
      } else {
        const k = easeInOut(range(t, 0, 3.2));
        place(c, [lerp(1.6, 1.9, k), lerp(1.3, 1.0, k), lerp(1.8, 1.2, k)], [0, 0.6, 0]);
      }
      label.lookAt(c.position); arrows.lookAt(c.position);
      return { dof: { focus: c.position.distanceTo(V(0, 0.6, 0)), aperture: 0.002, maxblur: 0.008 }, bloom: 0.9 };
    },
  };
}

// ============ 8: special pixels check whether the light lines up (phase detection) ============
function shot8({ makeStage }) {
  const scene = techStage(makeStage, { sunDir: [-2, 6, 3] });
  // pixel grid with micro-lenses
  const N = 14, P = 0.1;
  const geo = new THREE.SphereGeometry(0.045, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2);
  const cols = [0xff3b4f, 0x3bff7a, 0x3b8bff];
  const pd = [];
  const grid = new THREE.Group(); scene.add(grid);
  const base = new THREE.Mesh(new THREE.BoxGeometry(N * P + 0.1, 0.04, N * P + 0.1), MAT.blackGloss); base.position.y = -0.02; grid.add(base);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const special = (x === 6 || x === 7) && (y === 6);
    const col = special ? 0xffffff : cols[[0, 1, 1, 2][(y % 2) * 2 + (x % 2)]];
    const mat = new THREE.MeshPhysicalMaterial({ color: col, roughness: 0.1, clearcoat: 1, transparent: true, opacity: 0.85, emissive: col, emissiveIntensity: special ? 0.1 : 0.12 });
    const m = new THREE.Mesh(geo, mat); m.position.set((x - N / 2 + 0.5) * P, 0, (y - N / 2 + 0.5) * P); grid.add(m);
    if (special) { pd.push(m); const half = new THREE.Mesh(new THREE.BoxGeometry(0.046, 0.05, 0.092), MAT.black); half.position.set(m.position.x + (x === 6 ? -0.023 : 0.023), 0.0, m.position.z); grid.add(half); }
  }
  const target = V(0.0, 0.03, 0.05);
  const bL = beam(0xff5ad2), bR = beam(0x2ef2ff); scene.add(bL, bR);
  const spL = glowSprite(0xff5ad2, 0.15), spR = glowSprite(0x2ef2ff, 0.15); scene.add(spL, spR);
  // graph panel: two light profiles that slide together
  const graph = canvasPanel(1.5, 0.75, 640, 320, (g, w, h, off, ok) => {
    g.fillStyle = 'rgba(6,14,30,0.82)'; g.strokeStyle = ok ? '#3bff7a' : '#ffffff'; g.lineWidth = 6; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 28); g.fill(); g.stroke();
    const hump = (cx, col) => { g.strokeStyle = col; g.lineWidth = 9; g.shadowColor = col; g.shadowBlur = 16; g.beginPath(); for (let x = 30; x <= w - 30; x += 4) { const y = h - 50 - 190 * Math.exp(-(((x - cx) / 55) ** 2)); x === 30 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke(); g.shadowBlur = 0; };
    hump(w / 2 - off, '#ff5ad2'); hump(w / 2 + off, '#2ef2ff');
    g.fillStyle = ok ? '#3bff7a' : '#ffd31a'; g.font = '900 44px Cap, sans-serif'; g.textAlign = 'center'; g.fillText(ok ? 'LINED UP ✓' : 'OUT OF FOCUS', w / 2, 62);
  });
  graph.position.set(0, 1.12, -0.2); scene.add(graph);
  const c = cam(38);
  let lastKey = '';
  return {
    scene, camera: c,
    update(t) {
      const k = easeInOut(range(t, 0.8, 2.6));
      const off = lerp(170, 0, k); const ok = k > 0.98;
      const key = Math.round(off) + (ok ? 'y' : 'n');
      if (key !== lastKey) { graph.redraw(off, ok); lastKey = key; }
      graph.material.opacity = smooth(range(t, 0.3, 0.6));
      const spread = lerp(0.35, 0.0, k);
      const fl = V(-0.7, 1.0, 0.4), fr = V(0.7, 1.0, 0.4);
      const hl = target.clone().add(V(-spread, 0, 0)), hr = target.clone().add(V(spread, 0, 0));
      const on = smooth(range(t, 0.1, 0.5));
      bL.set(fl, hl, 0.012, 0.75 * on); bR.set(fr, hr, 0.012, 0.75 * on);
      spL.position.copy(hl); spR.position.copy(hr); spL.material.opacity = spR.material.opacity = on;
      pd.forEach(p => { p.material.emissive.set(ok ? 0x3bff7a : 0xffffff); p.material.emissiveIntensity = ok ? 1.2 + 0.4 * Math.sin(t * 12) : 0.15 + 0.25 * on; });
      const ck = easeInOut(range(t, 0, 3.7));
      place(c, [lerp(0.2, 0.05, ck), lerp(1.75, 1.6, ck), lerp(2.9, 2.55, ck)], [0, lerp(0.6, 0.62, ck), 0]);
      return { dof: { focus: c.position.distanceTo(V(0, 0.4, 0)), aperture: 0.002, maxblur: 0.008 }, bloom: 0.9 };
    },
  };
}

// ============ 9: rays converge on the sensor, the picture goes sharp, click ============
function shot9({ makeStage }) {
  const scene = techStage(makeStage, { sunDir: [-2, 6, 5] });
  const m = cameraModule(); scene.add(m);
  m.set({ canGone: 1 });
  m.P.cover.visible = false; m.P.spring2.visible = false; m.P.magnets.visible = false; m.P.spring1.visible = false;
  const xs = [-0.2, -0.13, -0.065, 0.065, 0.13, 0.2];
  const top = xs.map(() => beam(0xffe7a0)), low = xs.map(() => beam(0xffe7a0));
  [...top, ...low].forEach(b => scene.add(b));
  const spot = glowSprite(0xfff2c0, 0.2); scene.add(spot);
  const ph = photoPlane(0.9, 1.2); ph.position.set(0.88, 0.75, 0); scene.add(ph);
  const frame = canvasPanel(1.0, 1.3, 400, 520, (g, w, h, ok) => { g.strokeStyle = ok ? '#3bff7a' : '#ffd31a'; g.lineWidth = 10; const L = 70; for (const [x, y, sx, sy] of [[10, 10, 1, 1], [w - 10, 10, -1, 1], [10, h - 10, 1, -1], [w - 10, h - 10, -1, -1]]) { g.beginPath(); g.moveTo(x, y + sy * L); g.lineTo(x, y); g.lineTo(x + sx * L, y); g.stroke(); } });
  frame.position.set(0.88, 0.75, 0.01); scene.add(frame);
  const SY = 0.085; // sensor surface
  const TC = 1.5;   // click (global 26.4)
  const c = cam(40);
  let lastOk = null;
  return {
    scene, camera: c,
    update(t) {
      const err = lerp(1, 0, easeInOut(range(t, 0.0, TC - 0.05)));
      const wob = t < TC ? Math.sin(t * 9) * 0.25 * err : 0;
      m.set({ canGone: 1, focus: err * 1.2 + wob });
      m.P.cover.visible = false; m.P.spring2.visible = false;
      m.rotation.y = -0.2;
      scene.updateMatrixWorld(true);
      const lensY = m.P.carrier.position.y;
      const yf = SY + (lensY - 0.55) * 4.0; // where the rays meet
      xs.forEach((x, i) => {
        const a = V(x, 2.3, 0), L = V(x * 0.85, lensY, 0);
        top[i].set(a, L, 0.006, 0.75);
        const s = (SY - lensY) / (yf - lensY);
        const X = L.x * (1 - s);
        low[i].set(L, V(X, SY, 0), 0.006, 0.8);
      });
      const blurR = Math.abs(yf - SY);
      spot.position.set(0, SY + 0.01, 0); spot.scale.setScalar(0.08 + blurR * 1.2); spot.material.opacity = 0.9;
      ph.setBlur(clamp(blurR * 0.18, 0, 0.05));
      const ok = t >= TC; if (ok !== lastOk) { frame.redraw(ok); lastOk = ok; }
      frame.scale.setScalar(ok ? 1 + 0.08 * Math.exp(-(t - TC) * 10) : 1.05 + 0.03 * Math.sin(t * 10));
      const k = easeInOut(range(t, 0, 2.0));
      const s = shake(t, t > TC ? 5 * Math.exp(-(t - TC) * 8) : 0.4, 3);
      place(c, [lerp(0.7, 0.6, k) + s[0] * 2, lerp(1.0, 0.95, k) + s[1] * 2, lerp(3.6, 3.3, k)], [0.42, 0.62, 0]);
      const flash = t > TC ? Math.exp(-(t - TC) * 12) * 0.9 : 0;
      return { dof: { focus: c.position.distanceTo(V(0.4, 0.6, 0)), aperture: 0.0015, maxblur: 0.006 }, bloom: 0.9, flash };
    },
  };
}

// ============ 10: the photo on the phone screen snaps sharp ============
function shot10({ makeStage }) {
  const scene = techStage(makeStage, { sunDir: [2, 5, -6] });
  const ph = phone(); ph.rotation.y = Math.PI; scene.add(ph);
  const pic = photoPlane(5.2, 11.2); pic.position.set(0, 0, -0.32); pic.rotation.y = Math.PI; ph.add(pic);
  const ui = canvasPanel(5.2, 11.2, 520, 1120, (g, w, h, box, ok) => {
    g.fillStyle = 'rgba(0,0,0,0.45)'; g.fillRect(0, h - 210, w, 210); g.fillRect(0, 0, w, 90);
    g.fillStyle = '#fff'; g.beginPath(); g.arc(w / 2, h - 105, 56, 0, 7); g.fill(); g.strokeStyle = '#000'; g.lineWidth = 6; g.beginPath(); g.arc(w / 2, h - 105, 46, 0, 7); g.stroke();
    g.fillStyle = '#ffd31a'; g.font = '700 30px Cap, sans-serif'; g.textAlign = 'center'; g.fillText('PHOTO', w / 2, h - 180);
    const s = 150 * box; g.strokeStyle = ok ? '#ffd31a' : 'rgba(255,211,26,0.8)'; g.lineWidth = 5; g.strokeRect(w / 2 - s / 2, h * 0.45 - s / 2, s, s);
    if (ok) { g.fillStyle = '#ffd31a'; g.font = '700 26px Cap, sans-serif'; g.fillText('AF LOCK', w / 2, h * 0.45 - s / 2 - 14); }
  });
  ui.position.set(0, 0, -0.33); ui.rotation.y = Math.PI; ph.add(ui);
  const TS = 0.7; // "snaps" (global 27.6)
  const c = cam(36);
  let lastKey = '';
  return {
    scene, camera: c,
    update(t) {
      const sharp = smooth(range(t, TS, TS + 0.12));
      pic.setBlur(lerp(0.035, 0, sharp));
      const box = t < TS ? 1.4 - 0.2 * Math.sin(t * 8) : 1 + 0.15 * Math.exp(-(t - TS) * 10);
      const key = box.toFixed(2) + (t >= TS);
      if (key !== lastKey) { ui.redraw(box, t >= TS); lastKey = key; }
      ph.rotation.set(0.05, Math.PI + 0.12 - t * 0.05, -0.03);
      const k = easeOut(range(t, 0, 1.9));
      const s = shake(t, t > TS ? 4 * Math.exp(-(t - TS) * 7) : 0.6, 6);
      place(c, [0.3 + s[0] * 3, 0.6 + s[1] * 3, lerp(19, 16.5, k)], [0, 0.4, 0]);
      return { dof: { focus: 16.8, aperture: 0.0008, maxblur: 0.005 }, bloom: 0.6, flash: t > TS ? Math.exp(-(t - TS) * 14) * 0.35 : 0 };
    },
  };
}

// ============ 11: glitch, the camera reassembles, The Hook Lab ============
function shot11({ makeStage }) {
  const scene = techStage(makeStage, { sunDir: [-3, 6, 6] });
  const m = cameraModule(); scene.add(m);
  const logo = canvasPanel(3.5, 1.97, 1100, 620, (g, w, h, k, gl) => drawLogo(g, w, h, k, gl));
  logo.position.set(0, 3.0, 0.2); scene.add(logo);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1.15, 0.012, 8, 128), new THREE.MeshBasicMaterial({ color: 0x2ef2ff, transparent: true, toneMapped: false, blending: THREE.AdditiveBlending })); ring.rotation.x = Math.PI / 2; scene.add(ring);
  const sp = sparks(120, { speed: 1.2, spread: 2, gravity: 0, life: 0.8, size: 0.03, seed: 4, color: [0.5, 0.9, 1.0], dir: V(0, 1, 0) });
  sp.position.set(0, 0.6, 0); scene.add(sp);
  const mo = motes(scene, 70, 6, 51);
  const TA = 1.0; // fully assembled
  const c = cam(40);
  let lastKey = '';
  return {
    scene, camera: c,
    update(t) {
      mo.update(t);
      m.set({ explode: 1 - easeInOut(range(t, 0.1, TA)) });
      m.rotation.y = 1.4 - t * 0.6;
      sp.update(t - TA);
      ring.position.y = 0.6; ring.scale.setScalar(t > TA ? 1 + (t - TA) * 2.5 : 0.01); ring.material.opacity = t > TA ? Math.max(0, 1 - (t - TA) * 1.2) : 0;
      const lk = smooth(range(t, 1.05, 1.5));
      const gl = t > 1.05 && t < 1.5 ? 1 - range(t, 1.05, 1.5) : (Math.sin(t * 7) > 0.97 ? 0.5 : 0);
      const key = lk.toFixed(2) + gl.toFixed(2);
      if (key !== lastKey) { logo.redraw(lk, gl); lastKey = key; }
      const k = easeInOut(range(t, 0, 2.6));
      const s = shake(t, t > TA && t < TA + 0.4 ? 4 : 0.4, 12);
      place(c, [lerp(1.6, 0.0, k) + s[0], lerp(3.0, 2.3, k) + s[1], lerp(3.4, 6.6, k)], [0, lerp(1.0, 2.15, k), 0]);
      logo.lookAt(c.position);
      const glitch = t < 0.28 ? (1 - t / 0.28) : (t > 1.05 && t < 1.25 ? 0.5 : 0);
      return { dof: { focus: 3, aperture: 0, maxblur: 0 }, bloom: 1.0, glitch, flash: t > TA ? Math.exp(-(t - TA) * 14) * 0.5 : 0 };
    },
  };
}

export const SHOTS = [
  { start: 0.0, end: 1.6, build: shot1 },
  { start: 1.6, end: 3.75, build: shot2 },
  { start: 3.75, end: 6.4, build: shot3 },
  { start: 6.4, end: 9.9, build: shot4 },
  { start: 9.9, end: 12.15, build: shot5 },
  { start: 12.15, end: 15.2, build: shot6 },
  { start: 15.2, end: 18.35, build: a => shot7(a, 0) },
  { start: 18.35, end: 21.2, build: a => shot7(a, 1) },
  { start: 21.2, end: 24.9, build: shot8 },
  { start: 24.9, end: 26.9, build: shot9 },
  { start: 26.9, end: 28.8, build: shot10 },
  { start: 28.8, end: DURATION + 1, build: shot11 },
];
