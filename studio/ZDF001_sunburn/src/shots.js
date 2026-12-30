import * as THREE from 'three';
import { makeHuman } from './human.js';
import { glowSprite, sparks, streak, rippleOverlay } from './props.js';
import { beachSet, towel, umbrella, sun, waveRay, photon, fryingPan, steam, heatWaves, thermometer, skinBlock, dnaHelix, cell, sunscreen, insideBody } from './beach.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';

export const DURATION = 34.6;

// [start, text, end?]
export const CAPTIONS = [
  [0.24, 'If you lie'], [0.64, 'in the sun'], [1.20, 'for too long'], [2.16, 'your skin turns'], [3.12, 'red and painful'],
  [4.48, 'Some people think'], [5.36, 'the sun is literally'], [6.64, 'cooking your skin'],
  [8.08, 'But a sunburn'], [8.96, "isn't a heat"], [9.60, 'burn at all'],
  [10.64, "It's caused by"], [11.44, 'invisible'], [12.08, 'ultraviolet rays'],
  [13.76, 'They slip deep'], [14.64, 'into your skin'], [15.52, 'and smash into'], [16.48, 'the DNA'], [17.28, 'inside your cells'],
  [18.56, 'The damaged cells'], [19.76, 'sense the broken'], [20.64, 'DNA'], [21.20, 'and self-destruct'],
  [22.56, 'Then your body'], [23.20, 'floods the area'], [24.00, 'with blood'], [24.56, 'to clean up'], [25.12, 'the mess'],
  [25.84, 'which makes your'], [26.48, 'skin red'], [27.52, 'hot'], [27.92, 'and swollen'],
  [28.88, 'So sunscreen works'], [30.16, 'by blocking'], [30.88, 'those rays'], [31.84, 'before they ever'], [32.64, 'reach your DNA', 34.4],
];
// [fadeInStart, fullStart, fullEnd, fadeOutEnd] to black, on the "But" turn
export const FADES = [[7.84, 7.98, 8.04, 8.2]];

function surfaceHit(scene, target, from, to) {
  scene.updateMatrixWorld(true);
  const rc = new THREE.Raycaster(from, to.clone().sub(from).normalize(), 0, 10);
  const hits = rc.intersectObject(target, false);
  if (!hits.length) return { point: to.clone(), normal: from.clone().sub(to).normalize() };
  const n = hits[0].face.normal.clone().transformDirection(target.matrixWorld);
  return { point: hits[0].point, normal: n };
}

// ---------- the sunbather ----------
const SKIN0 = new THREE.Color(0xd99b7a), SKIN1 = new THREE.Color(0xe2503e);
const SHEEN0 = new THREE.Color(0xffc8b0), SHEEN1 = new THREE.Color(0xff6a50);
function burn(h, k) {
  h.skin.color.copy(SKIN0).lerp(SKIN1, k);
  h.skin.sheenColor.copy(SHEEN0).lerp(SHEEN1, k);
  h.skin.emissive.setRGB(0.12 * k, 0.0, 0.0);
}
// lying on his back: feet at z = feetZ, head towards -z, face up
function lyingMan(scene, { feetZ = 1.0, y = 0.135, shades = false } = {}) {
  const h = makeHuman('beach', { shades });
  h.root.rotation.x = -Math.PI / 2; h.root.position.set(0, y, feetZ);
  scene.add(h.root);
  return h;
}
function lie(h, t, { pain = 0, roll = 0 } = {}) {
  const br = Math.sin(t * 1.8) * 0.015;
  const sh = Math.sin(t * 21) * 0.025 * pain;
  h.setPose({
    chest: [br, 0, 0], neck: [-0.1 - 0.15 * pain, roll + sh, 0], head: [-0.05 - 0.1 * pain, roll * 0.5, sh * 0.6],
    lSh: [0.2, 0, 0.32 + 0.1 * pain], rSh: [0.2, 0, -0.32 - 0.1 * pain], lEl: [-0.15 - 0.4 * pain, 0, 0], rEl: [-0.15 - 0.4 * pain, 0, 0],
    lHip: [0, 0, 0.09], rHip: [0, 0, -0.09], lKn: [0.05 * pain, 0, 0], rKn: [0.12 * pain, 0, 0],
    lAn: [-0.35, 0, -0.1], rAn: [-0.35, 0, 0.1],
  });
}

function placeUp(c, pos, look, up = [0, 0, -1]) { c.position.set(...pos); c.up.set(...up).normalize(); c.lookAt(...look); }
function beachStage(makeStage, opts = {}) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-4, 7, -6], sun: 2.6, ...opts });
  beachSet(scene);
  return scene;
}

// ============ 1: wide beach, the sun blazing ============
function shot1({ makeStage }) {
  const scene = beachStage(makeStage);
  const tw = towel(); tw.position.z = 0.12; scene.add(tw);
  const h = lyingMan(scene, { shades: true });
  const um = umbrella(); um.position.set(-1.9, 0, -1.6); scene.add(um);
  const s = sun(0.9); s.position.set(1.0, 3.6, -15.6); scene.add(s);
  const c = cam(50);
  return {
    scene, camera: c,
    update(t) {
      lie(h, t); h.setMouth(0); burn(h, 0.12 * range(t, 0, 2.1));
      const k = easeInOut(range(t, 0, 2.2));
      place(c, [lerp(0.9, 0.55, k), lerp(2.2, 1.55, k), lerp(3.4, 2.4, k)], [lerp(0.1, 0.0, k), lerp(0.45, 0.55, k), -1.4]);
      s.update(t, c);
      return { dof: { focus: c.position.distanceTo(V(0, 0.2, 0)), aperture: 0.0012, maxblur: 0.006 }, bloom: 1.1 };
    },
  };
}

// ============ 2: skin turning red and painful ============
function shot2({ makeStage }) {
  const scene = beachStage(makeStage, { shadowSize: 1.5 });
  const tw = towel(); tw.position.z = 0.12; scene.add(tw);
  const h = lyingMan(scene, { shades: true });
  lie(h, 0);
  const hit = surfaceHit(scene, h.armor.plate, V(0.05, 1.2, -0.3), V(0.05, 0.2, -0.3));
  const rp = rippleOverlay(h.armor.plate);
  const hw = heatWaves(9, { width: 0.6, height: 0.6 }); hw.position.copy(hit.point); scene.add(hw);
  const c = cam(40);
  return {
    scene, camera: c,
    update(t) {
      const pain = smooth(range(t, 1.0, 2.0));
      lie(h, t, { pain: pain * 0.6, roll: 0 });
      h.setMouth(pain * (0.7 + 0.15 * Math.sin(t * 8)));
      burn(h, lerp(0.12, 0.85, smooth(range(t, 0.0, 1.8))));
      h.root.updateMatrixWorld(true);
      const u = rp.material.uniforms;
      u.uCenter.value.copy(h.armor.plate.worldToLocal(hit.point.clone()));
      u.uAmp.value = 0.65 * smooth(range(t, 0.9, 1.6)); u.uRadius.value = 0.04 + easeOut(range(t, 0.9, 2.3)) * 0.2;
      u.uRings.value = 260; u.uSpot.value = 0.05; u.uSpotAmp.value = 0.6; u.uTime.value = t;
      hw.update(t, smooth(range(t, 0.3, 1.2)));
      const k = easeInOut(range(t, 0, 2.3));
      const sh = shake(t, 0.6 + 1.5 * pain, 4);
      placeUp(c, [lerp(0.45, 0.3, k) + sh[0], lerp(1.8, 1.5, k) + sh[1], lerp(0.25, 0.05, k)], [0.0, 0.22, lerp(-0.35, -0.42, k)]);
      return { dof: { focus: c.position.distanceTo(V(0, 0.25, -0.5)), aperture: 0.006, maxblur: 0.01 }, bloom: 0.5 };
    },
  };
}

// ============ 3: "cooking your skin": sunbather in a giant frying pan ============
function shot3({ makeStage }) {
  const scene = beachStage(makeStage, { shadowSize: 3 });
  const pan = fryingPan(1.3); scene.add(pan);
  const h = lyingMan(scene, { feetZ: 0.88, y: 0.16, shades: true });
  const st = steam(30, { area: 2.0, height: 1.8, size: 0.5 }); st.position.y = 0.1; scene.add(st);
  const hw = heatWaves(12, { width: 1.8, height: 1.0, seed: 8 }); hw.position.set(0, 0.2, 0); scene.add(hw);
  const glow = new THREE.PointLight(0xff6a20, 0, 5); glow.position.set(0, 0.6, 0); scene.add(glow);
  const fl = []; // flame tongues under the rim
  for (let i = 0; i < 16; i++) { const g = glowSprite(i % 2 ? 0xff7a1a : 0xffc040, 0.35); const a = i / 16 * Math.PI * 2; g.position.set(Math.cos(a) * 1.25, 0.05, Math.sin(a) * 1.25); g.userData.a = a; scene.add(g); fl.push(g); }
  const s = sun(0.9); s.position.set(-3, 6.5, -16); scene.add(s);
  const c = cam(44);
  return {
    scene, camera: c,
    update(t) {
      lie(h, t, { pain: 0.8, roll: Math.sin(t * 3) * 0.25 });
      h.setMouth(0.85 + 0.1 * Math.sin(t * 9));
      burn(h, lerp(0.7, 1.0, range(t, 0, 3)));
      pan.update(t); st.update(t, 1); hw.update(t, 1);
      glow.intensity = 3 + Math.sin(t * 13) * 0.6;
      for (const g of fl) { const f = 0.5 + 0.5 * Math.sin(t * 11 + g.userData.a * 5); g.scale.setScalar(0.25 + 0.2 * f); g.material.opacity = 0.6 + 0.4 * f; }
      const a = lerp(0.55, 1.05, easeInOut(range(t, 0, 3.6)));
      const R = lerp(3.6, 3.1, range(t, 0, 3.6));
      place(c, [Math.sin(a) * R, lerp(2.6, 2.2, range(t, 0, 3.6)), Math.cos(a) * R], [0, 0.35, 0]);
      s.update(t, c);
      return { dof: { focus: R, aperture: 0.001, maxblur: 0.005 }, bloom: 0.9 };
    },
  };
}

// ============ 4: "isn't a heat burn": thermometer is only mild ============
function shot4({ makeStage }) {
  const scene = beachStage(makeStage, { shadowSize: 2.5 });
  const tw = towel(); tw.position.z = 0.12; scene.add(tw);
  const h = lyingMan(scene, { shades: true });
  const th = thermometer(); th.position.set(0.7, 0, -0.65); th.rotation.y = 0.75; scene.add(th);
  const um = umbrella(); um.position.set(-1.9, 0, -1.6); scene.add(um);
  const c = cam(42);
  return {
    scene, camera: c,
    update(t) {
      lie(h, t, { pain: 0.3 }); h.setMouth(0.3); burn(h, 0.8);
      th.set(lerp(0.95, 0.42, easeInOut(range(t, 0.3, 1.6))));
      const k = easeInOut(range(t, 0, 2.6));
      place(c, [lerp(2.2, 1.85, k), lerp(1.35, 1.15, k), lerp(1.5, 1.35, k)], [lerp(0.45, 0.25, k), lerp(0.6, 0.45, k), lerp(-0.5, -0.4, k)]);
      const focus = lerp(c.position.distanceTo(V(0.7, 0.8, -0.65)), c.position.distanceTo(V(0, 0.25, -0.3)), smooth(range(t, 1.6, 2.3)));
      return { dof: { focus, aperture: 0.004, maxblur: 0.01 }, bloom: 0.5 };
    },
  };
}

// ============ 5: the sun fires invisible ultraviolet rays ============
function shot5({ makeStage }) {
  const scene = beachStage(makeStage, { shadowSize: 3, sunDir: [3, 7, -4] });
  const tw = towel(); tw.position.z = 0.12; scene.add(tw);
  const h = lyingMan(scene, { shades: true });
  lie(h, 0);
  const SP = V(1.4, 2.7, -3.0);
  const s = sun(0.45); s.position.copy(SP); scene.add(s);
  const targets = [V(0, 0.27, -0.35), V(0.25, 0.2, -0.1), V(-0.22, 0.2, -0.05), V(0.08, 0.22, 0.25), V(-0.06, 0.26, -0.7), V(0.15, 0.2, 0.6)];
  const rays = targets.map((p, i) => { const r = waveRay(SP.clone().add(V((i - 2.5) * 0.12, 0, 0)), p, { amp: 0.06, waves: 26, radius: 0.014, seed: i * 1.7 }); scene.add(r); return r; });
  const flashes = targets.map(p => { const g = glowSprite(0xb070ff, 0.2); g.position.copy(p); scene.add(g); return g; });
  const c = cam(55);
  return {
    scene, camera: c,
    update(t) {
      lie(h, t); h.setMouth(0); burn(h, 0.8);
      rays.forEach((r, i) => { const t0 = 0.35 + i * 0.22; const hd = easeIn(range(t, t0, t0 + 0.9)); r.set(t, hd, 0, 1); const f = flashes[i]; const it = t - t0 - 0.9; f.material.opacity = it > 0 ? 0.5 + 0.4 * Math.sin(t * 20 + i) : 0; f.scale.setScalar(0.12 + 0.06 * Math.sin(t * 15 + i)); });
      const k = easeInOut(range(t, 0, 3.1));
      place(c, [lerp(-1.35, -1.1, k), lerp(0.85, 0.95, k), lerp(2.6, 2.3, k)], [lerp(0.5, 0.45, k), lerp(0.8, 0.75, k), -1.3]);
      s.update(t, c);
      return { dof: { focus: c.position.distanceTo(V(0, 0.2, 0)), aperture: 0.0008, maxblur: 0.004 }, bloom: 1.0 };
    },
  };
}

// skin block scene shared by 6, 9 and 11
function blockScene(makeStage) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-2, 6, 4] });
  const b = skinBlock(); b.position.y = 0.95; scene.add(b);
  return { scene, b, top: 0.95, front: b.D / 2 };
}
function blockCam(c, t, T, s = 0) {
  const k = easeInOut(range(t, 0, T));
  place(c, [lerp(1.3, 1.0, k) + s, lerp(2.05, 1.85, k), lerp(2.75, 2.45, k)], [lerp(0.05, 0.0, k), lerp(0.5, 0.55, k), 0.15]);
}

// ============ 6: UV photons slip deep into the skin ============
function shot6({ makeStage }) {
  const { scene, b, top, front } = blockScene(makeStage);
  const N = 6, ph = [], tr = [], fl = [];
  for (let i = 0; i < N; i++) {
    const p = photon(0.07); scene.add(p); ph.push(p);
    const s = streak(0xc89aff); scene.add(s); tr.push(s);
    const f = glowSprite(0xb070ff, 0.12); scene.add(f); fl.push(f);
  }
  const xs = [-0.55, -0.3, -0.08, 0.15, 0.36, 0.58];
  const c = cam(38);
  return {
    scene, camera: c,
    update(t) {
      b.set({ t });
      for (let i = 0; i < N; i++) {
        const t0 = 0.2 + i * 0.25;
        const x0 = xs[i] + 0.25, x1 = xs[i];
        const start = V(x0, top + 1.6, front + 0.04), surf = V(x1 + 0.02, top, front + 0.04), end = V(x1, top - 0.16 - (i % 3) * 0.02, front + 0.04);
        let p;
        const ta = t0 + 0.5; // reaches the surface
        if (t < ta) p = start.clone().lerp(surf, easeIn(range(t, t0, ta)));
        else p = surf.clone().lerp(end, easeOut(range(t, ta, ta + 0.9)));
        ph[i].position.copy(p); ph[i].setOpacity(t > t0 ? 1 : 0);
        const tail = t < ta ? start.clone().lerp(surf, easeIn(range(t - 0.12, t0, ta))) : surf.clone().lerp(end, easeOut(range(t - 0.25, ta, ta + 0.9)));
        tr[i].set(tail, p, 0.008, t > t0 ? 0.8 : 0);
        const it = t - (ta + 0.9);
        fl[i].position.copy(end); fl[i].material.opacity = it > 0 ? 0.6 + 0.3 * Math.sin(t * 25 + i) : 0; fl[i].scale.setScalar(0.1 + 0.05 * Math.sin(t * 17 + i));
      }
      blockCam(c, t, 2.6);
      return { dof: { focus: c.position.distanceTo(V(0, top - 0.1, front)), aperture: 0.002, maxblur: 0.006 }, bloom: 0.8 };
    },
  };
}

// ============ 7: a photon smashes into the DNA ============
function shot7({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-2, 5, 5] });
  const blobs = insideBody(scene);
  const dna = dnaHelix({ turns: 3, height: 3.2, radius: 0.3, pairs: 40 }); dna.position.set(0, 1.4, 0); dna.rotation.z = 0.35; scene.add(dna);
  const R = dna.rungs[20];
  const p = photon(0.09); scene.add(p);
  const tr = streak(0xc89aff); scene.add(tr);
  const flash = glowSprite(0xd8b0ff, 0.6); scene.add(flash);
  const spA = sparks(120, { speed: 0.9, spread: 1.6, gravity: 0, life: 0.9, size: 0.03, seed: 7, color: [0.75, 0.4, 1.0] });
  const spB = sparks(60, { speed: 0.6, spread: 1.6, gravity: 0, life: 1.1, size: 0.025, seed: 8, color: [1.0, 0.25, 0.2] });
  scene.add(spA, spB);
  const redM = new THREE.MeshPhysicalMaterial({ color: 0xff2020, emissive: 0xaa0000, roughness: 0.3, clearcoat: 1 });
  const bad = [dna.rungs[20], dna.rungs[21]];
  const TI = 0.95;
  const c = cam(40);
  return {
    scene, camera: c,
    update(t) {
      blobs.update(t);
      const it = t - TI;
      dna.rotation.y = 0.5 + t * 0.12;
      scene.updateMatrixWorld(true);
      const hitP = R.pair.localToWorld(V(0, 0, 0));
      const from = hitP.clone().add(V(1.6, 0.9, 1.2));
      const pp = it < 0 ? from.clone().lerp(hitP, easeIn(range(t, 0, TI))) : hitP;
      p.position.copy(pp); p.setOpacity(it < 0 ? 1 : Math.max(0, 1 - it * 4));
      tr.set(from.clone().lerp(hitP, easeIn(range(t - 0.15, 0, TI))), pp, 0.01, it < 0 ? 0.8 : Math.max(0, 0.8 - it * 3));
      const k = smooth(range(it, 0, 0.35));
      for (const [j, r] of bad.entries()) for (const [si, hv] of r.halves.entries()) {
        hv.piv.rotation.z = (si ? -1 : 1) * 0.6 * k * (j ? 1 : -1);
        hv.piv.rotation.y = (si ? 1 : -1) * 0.25 * k;
        if (it > 0 && hv.m.material !== redM) { hv.m.userData.old = hv.m.material; hv.m.material = redM; }
        if (it <= 0 && hv.m.userData.old) hv.m.material = hv.m.userData.old;
      }
      redM.emissiveIntensity = 0.6 + 0.5 * Math.sin(t * 16);
      flash.position.copy(hitP); flash.material.opacity = it > 0 ? Math.exp(-it * 5) : 0; flash.scale.setScalar(0.3 + (it > 0 ? it * 1.5 : 0));
      spA.position.copy(hitP); spB.position.copy(hitP); spA.update(it * 0.7); spB.update(it * 0.6);
      const ck = easeInOut(range(t, 0, 2.2));
      const s = shake(t, it > 0 ? 6 * Math.exp(-it * 4) + 0.4 : 0.4, 9);
      const d = lerp(2.5, 1.75, ck);
      place(c, [hitP.x - 0.35 + s[0] * 2, hitP.y + 0.15 + s[1] * 2, hitP.z + d], [hitP.x, hitP.y, hitP.z]);
      return { dof: { focus: d, aperture: 0.006, maxblur: 0.012 }, bloom: 0.9 };
    },
  };
}

// ============ 8: the damaged cell self-destructs ============
function shot8({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const blobs = insideBody(scene);
  const ce = cell(0.6, 3); ce.position.set(0, 1.4, 0); scene.add(ce);
  const others = [[-1.25, 2.0, -0.8], [1.2, 0.7, -0.9], [1.35, 2.3, -1.6], [-1.1, 0.6, -1.4]].map((p, i) => { const o = cell(0.55, 10 + i); o.position.set(...p); scene.add(o); return o; });
  const sp = sparks(140, { speed: 0.9, spread: 2.0, gravity: 0, life: 1.2, size: 0.035, seed: 15, color: [1.0, 0.45, 0.55] });
  sp.position.set(0, 1.4, 0); scene.add(sp);
  const flash = glowSprite(0xff9aa0, 1.2); flash.position.set(0, 1.4, 0.2); scene.add(flash);
  const TB = 3.05;
  const c = cam(38);
  return {
    scene, camera: c,
    update(t) {
      blobs.update(t);
      const it = t - TB;
      ce.set({ t, alert: smooth(range(t, 0.15, 1.2)), bleb: smooth(range(t, 1.5, 3.0)), burst: it });
      others.forEach((o, i) => o.set({ t: t + i * 2 }));
      sp.update(it); flash.material.opacity = it > 0 ? Math.exp(-it * 4) : 0; flash.scale.setScalar(0.8 + (it > 0 ? it * 2 : 0));
      const k = easeInOut(range(t, 0, 4));
      const s = shake(t, it > 0 ? 5 * Math.exp(-it * 3.5) + 0.5 : 0.5 + 0.8 * smooth(range(t, 1.5, 3.0)), 13);
      place(c, [lerp(0.5, 0.25, k) + s[0] * 2, lerp(1.65, 1.5, k) + s[1] * 2, lerp(2.7, 2.1, k)], [0, 1.4, 0]);
      return { dof: { focus: c.position.distanceTo(V(0, 1.4, 0)), aperture: 0.004, maxblur: 0.012 }, bloom: 0.8 };
    },
  };
}

// ============ 9: blood floods the area, skin swells and reddens ============
function shot9({ makeStage }) {
  const { scene, b, top, front } = blockScene(makeStage);
  const rp = rippleOverlay(b.top);
  const hw = heatWaves(12, { width: 1.3, height: 0.8, seed: 4 }); hw.position.set(0, top + 0.06, 0); scene.add(hw);
  const c = cam(38);
  return {
    scene, camera: c,
    update(t) {
      const f = smooth(range(t, 0.2, 2.6));
      b.set({ t: t * 1.5, flood: f, red: smooth(range(t, 0.8, 3.0)), swell: smooth(range(t, 1.2, 3.2)) });
      const u = rp.material.uniforms;
      u.uCenter.value.set(0, 0.05, 0); u.uAmp.value = 0.7 * smooth(range(t, 1.0, 1.8)); u.uRadius.value = 0.1 + easeOut(range(t, 1.0, 3.3)) * 0.8;
      u.uRings.value = 120; u.uSpot.value = 0.1; u.uSpotAmp.value = 0.4; u.uTime.value = t;
      hw.update(t, smooth(range(t, 1.5, 2.5)));
      blockCam(c, t, 3.3, -0.1);
      return { dof: { focus: c.position.distanceTo(V(0, top - 0.3, front)), aperture: 0.002, maxblur: 0.006 }, bloom: 0.6 };
    },
  };
}

// ============ 10: red, hot and swollen ============
function shot10({ makeStage }) {
  const scene = beachStage(makeStage, { shadowSize: 1.5 });
  const tw = towel(); tw.position.z = 0.12; scene.add(tw);
  const h = lyingMan(scene);
  lie(h, 0);
  const hit = surfaceHit(scene, h.armor.plate, V(0.02, 1.2, -0.25), V(0.02, 0.2, -0.25));
  const rp = rippleOverlay(h.armor.plate);
  const hw = heatWaves(14, { width: 0.7, height: 0.8, seed: 9 }); hw.position.copy(hit.point); scene.add(hw);
  const st = steam(10, { area: 0.6, height: 0.8, size: 0.25, seed: 3 }); st.position.copy(hit.point); scene.add(st);
  const c = cam(36);
  return {
    scene, camera: c,
    update(t) {
      lie(h, t, { pain: 1, roll: Math.sin(t * 2.4) * 0.3 });
      h.setMouth(0.9 + 0.08 * Math.sin(t * 10));
      burn(h, 1);
      const sw = 1 + 0.04 * smooth(range(t, 1.3, 2.4)) + 0.01 * Math.sin(t * 6);
      h.armor.plate.scale.set(sw, 1, sw);
      h.root.updateMatrixWorld(true);
      const u = rp.material.uniforms;
      u.uCenter.value.copy(h.armor.plate.worldToLocal(hit.point.clone()));
      u.uAmp.value = 0.8; u.uRadius.value = 0.12 + 0.12 * (0.5 + 0.5 * Math.sin(t * 2.5)); u.uRings.value = 300; u.uSpot.value = 0.07; u.uSpotAmp.value = 0.7; u.uTime.value = t;
      u.uBlot.value = 0.6;
      hw.update(t, 1); st.update(t, 0.6);
      const k = easeInOut(range(t, 0, 3));
      const s = shake(t, 1.6, 17);
      placeUp(c, [lerp(-0.4, -0.3, k) + s[0], lerp(1.6, 1.38, k) + s[1], lerp(0.05, -0.05, k)], [0, 0.22, lerp(-0.45, -0.5, k)]);
      return { dof: { focus: c.position.distanceTo(V(0, 0.25, -0.5)), aperture: 0.006, maxblur: 0.01 }, bloom: 0.55 };
    },
  };
}

// ============ 11: sunscreen blocks the rays at the surface ============
function shot11({ makeStage }) {
  const { scene, b, top, front } = blockScene(makeStage);
  const bt = sunscreen(); bt.rotation.z = Math.PI * 0.82; scene.add(bt);
  const squirt = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 1, 16), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.3, clearcoat: 1 })); scene.add(squirt);
  const N = 7, ph = [], tr = [], sp = [];
  const xs = [-0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6];
  for (let i = 0; i < N; i++) {
    const p = photon(0.07); scene.add(p); ph.push(p);
    const s = streak(0xc89aff); scene.add(s); tr.push(s);
    const k = sparks(30, { speed: 0.5, spread: 1.4, gravity: -1, life: 0.6, size: 0.022, seed: 60 + i, color: [0.8, 0.6, 1.0], dir: V(0, 1, 0.3) });
    k.position.set(xs[i], top + 0.06, front - 0.15); scene.add(k); sp.push(k);
  }
  const c = cam(38);
  return {
    scene, camera: c,
    update(t) {
      b.set({ t });
      // bottle squeezes, white film spreads
      const sq = smooth(range(t, 0.1, 0.4)) * (1 - smooth(range(t, 1.0, 1.3)));
      const bp = V(lerp(0.75, 0.35, smooth(range(t, 0, 0.6))) + 0.35 * smooth(range(t, 1.0, 1.6)), top + 0.42 + 0.1 * smooth(range(t, 1.0, 1.6)), 0.25);
      bt.position.copy(bp); bt.body.scale.set(1 - 0.18 * sq, 1, 0.62 * (1 - 0.18 * sq));
      const fk = easeOut(range(t, 0.25, 1.0));
      b.film.visible = fk > 0.01; b.film.scale.set(Math.max(0.01, fk), 1, Math.max(0.01, fk)); b.film.position.x = 0.4 * (1 - fk);
      scene.updateMatrixWorld(true);
      const tip = bt.localToWorld(bt.tip.clone());
      const ground = V(tip.x - 0.05, top + 0.05, tip.z);
      squirt.visible = sq > 0.05;
      squirt.position.copy(tip).add(ground).multiplyScalar(0.5); squirt.scale.set(sq, Math.max(0.01, tip.distanceTo(ground)), sq);
      squirt.quaternion.setFromUnitVectors(V(0, 1, 0), tip.clone().sub(ground).normalize());
      for (let i = 0; i < N; i++) {
        const t0 = 1.0 + i * 0.16, ta = t0 + 0.55;
        const start = V(xs[i] + 0.2, top + 1.8, front - 0.15), hitP = V(xs[i], top + 0.06, front - 0.15);
        const p = start.clone().lerp(hitP, easeIn(range(t, t0, ta)));
        ph[i].position.copy(p); ph[i].setOpacity(t < t0 ? 0 : t < ta ? 1 : Math.max(0, 1 - (t - ta) * 5));
        tr[i].set(start.clone().lerp(hitP, easeIn(range(t - 0.12, t0, ta))), p, 0.008, t > t0 && t < ta + 0.15 ? 0.8 : 0);
        sp[i].update(t - ta);
      }
      blockCam(c, t, 3.0, 0.1);
      return { dof: { focus: c.position.distanceTo(V(0, top, front)), aperture: 0.002, maxblur: 0.006 }, bloom: 0.8 };
    },
  };
}

// ============ 12: protected sunbather, rays fizzle above him ============
function shot12({ makeStage }) {
  const scene = beachStage(makeStage);
  const tw = towel(); tw.position.z = 0.12; scene.add(tw);
  const h = lyingMan(scene, { shades: true });
  const bt = sunscreen(); bt.position.set(0.55, 0.07, 0.35); bt.rotation.set(0, 0.4, -Math.PI / 2); scene.add(bt);
  const um = umbrella(); um.position.set(-1.9, 0, -1.6); scene.add(um);
  const SP = V(2.2, 5.8, -6);
  const s = sun(0.7); s.position.copy(SP); scene.add(s);
  const targets = [V(0, 0.42, -0.35), V(0.25, 0.36, -0.1), V(-0.22, 0.36, -0.05), V(0.08, 0.38, 0.25), V(-0.06, 0.42, -0.7)];
  const rays = targets.map((p, i) => { const r = waveRay(SP.clone().add(V((i - 2) * 0.12, 0, 0)), p, { amp: 0.06, waves: 24, radius: 0.013, seed: i }); scene.add(r); return r; });
  const sps = targets.map((p, i) => { const k = sparks(30, { speed: 0.4, spread: 1.5, gravity: -0.5, life: 0.5, size: 0.025, seed: 90 + i, color: [0.85, 0.7, 1.0], dir: V(0, 1, 0) }); k.position.copy(p); scene.add(k); return k; });
  const c = cam(46);
  return {
    scene, camera: c,
    update(t) {
      lie(h, t); h.setMouth(0); burn(h, 0.05);
      rays.forEach((r, i) => { const t0 = 0.2 + i * 0.3; r.set(t, easeIn(range(t, t0, t0 + 0.8)), 0, 1); const it = t - t0 - 0.8; sps[i].update(it < 0 ? -1 : it % 0.7); });
      const k = easeOut(range(t, 0, 2.8));
      placeUp(c, [lerp(0.35, 0.6, k), lerp(1.5, 2.6, k), lerp(0.7, 1.3, k)], [0.1, 0.2, lerp(-0.25, -0.15, k)]);
      s.update(t, c);
      return { dof: { focus: c.position.distanceTo(V(0, 0.2, 0)), aperture: 0.001, maxblur: 0.005 }, bloom: 0.9 };
    },
  };
}

export const SHOTS = [
  { start: 0.0, end: 2.1, build: shot1 },
  { start: 2.1, end: 4.4, build: shot2 },
  { start: 4.4, end: 8.0, build: shot3 },
  { start: 8.0, end: 10.6, build: shot4 },
  { start: 10.6, end: 13.7, build: shot5 },
  { start: 13.7, end: 16.3, build: shot6 },
  { start: 16.3, end: 18.5, build: shot7 },
  { start: 18.5, end: 22.5, build: shot8 },
  { start: 22.5, end: 25.8, build: shot9 },
  { start: 25.8, end: 28.8, build: shot10 },
  { start: 28.8, end: 31.8, build: shot11 },
  { start: 31.8, end: DURATION + 1, build: shot12 },
];
