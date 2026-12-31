// First 3 s hook: same timing as the reference, our own scientist, button and mosquito.
import * as THREE from 'three';
import { makeHuman } from './human.js';
import { kf, cam, place, ikArm } from './anim.js';
export const DURATION = 3.2, FADES = [];
export const CAPTIONS = [[0, 'This button'], [1.2, 'deletes every'], [1.8, 'mosquito']];
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.55, ...o });
const mesh = (g, m, p = [0, 0, 0], s = [1, 1, 1]) => { const x = new THREE.Mesh(g, m); x.position.set(...p); x.scale.set(...s); x.castShadow = x.receiveShadow = true; return x; };
const ball = (r, m, p, s) => mesh(new THREE.SphereGeometry(r, 40, 24), m, p, s);
// capsule from a to b
const bone = (a, b, r, m) => { const d = V(...b).sub(V(...a)); const x = mesh(new THREE.CapsuleGeometry(r, d.length(), 8, 20), m);
  x.position.copy(V(...a).addScaledVector(d, 0.5)); x.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); return x; };

function button() {
  const g = new THREE.Group();
  const yellow = mat(0xf2b705, { roughness: 0.35, metalness: 0.2 }), black = mat(0x17181c, { roughness: 0.4 });
  g.add(mesh(new THREE.BoxGeometry(0.52, 0.17, 0.32), yellow, [0, -0.04, 0]));
  for (let i = -3; i <= 3; i++) { const s = mesh(new THREE.BoxGeometry(0.035, 0.19, 0.005), black, [i * 0.075, -0.04, 0.162]); s.rotation.z = -0.6; g.add(s); }
  g.add(mesh(new THREE.BoxGeometry(0.54, 0.025, 0.34), black, [0, 0.052, 0]));
  g.add(mesh(new THREE.CylinderGeometry(0.135, 0.145, 0.045, 48), mat(0xb9bec6, { metalness: 0.9, roughness: 0.25 }), [0, 0.085, 0]));
  const red = mat(0xe8231c, { roughness: 0.18, emissive: 0xff2a12, emissiveIntensity: 0.12 });
  const dome = mesh(new THREE.SphereGeometry(0.11, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), red, [0, 0.105, 0], [1, 0.8, 1]); g.add(dome);
  // green outline that switches on while the hand lifts it
  const halo = new THREE.MeshBasicMaterial({ color: 0x8dff4a, side: THREE.BackSide, transparent: true, opacity: 0 });
  const rim = new THREE.Mesh(new THREE.BoxGeometry(0.565, 0.215, 0.365), halo); rim.position.y = -0.033; g.add(rim);
  return { g, red, halo };
}

function hand() {
  const g = new THREE.Group(), skin = mat(0xd69a78, { roughness: 0.6 });
  // pinch point is the origin; thumb below, index above, arm leaving to +x/+y
  g.add(bone([0.0, 0.075, 0.03], [0.11, 0.15, 0.0], 0.038, skin), bone([0.11, 0.15, 0], [0.25, 0.13, -0.02], 0.047, skin));
  g.add(bone([0.0, -0.085, 0.06], [0.12, -0.09, 0.02], 0.043, skin), bone([0.12, -0.09, 0.02], [0.26, 0.01, -0.02], 0.054, skin));
  g.add(ball(0.105, skin, [0.31, 0.07, -0.04], [1.15, 1, 0.75]));
  for (let i = 0; i < 3; i++) g.add(bone([0.29 + i * 0.045, 0.1 - i * 0.02, -0.07], [0.17 + i * 0.06, 0.01 - i * 0.04, -0.13], 0.034, skin));
  g.add(bone([0.36, 0.1, -0.05], [1.3, 0.55, -0.1], 0.095, skin));
  return g;
}

function mosquito() {
  const g = new THREE.Group(), body = mat(0x4a4450, { roughness: 0.5 }), dark = mat(0x22202a);
  g.add(ball(0.13, body, [0, 0, 0], [1, 1.5, 1]), ball(0.09, body, [0, 0.21, 0.04]));
  for (const s of [-1, 1]) {
    g.add(ball(0.045, mat(0xd8342a, { roughness: 0.15 }), [s * 0.055, 0.235, 0.11]));
    g.add(ball(0.17, mat(0xdff2ff, { transparent: true, opacity: 0.5 }), [s * 0.23, 0.08, -0.08], [1.25, 0.45, 0.08]));
    g.add(bone([s * 0.08, 0.08, 0.06], [s * 0.19, 0.32, 0.1], 0.014, dark)); // arms reaching up
    g.add(bone([s * 0.07, -0.12, 0.04], [s * 0.25, -0.32, 0.08], 0.014, dark), bone([s * 0.25, -0.32, 0.08], [s * 0.2, -0.55, 0.1], 0.012, dark));
    g.add(bone([s * 0.02, 0.28, 0.08], [s * 0.1, 0.38, 0.1], 0.007, dark));
  }
  g.add(bone([0, 0.18, 0.12], [0, 0.04, 0.3], 0.012, dark));
  return g;
}

function scientist() {
  const h = makeHuman('plain');
  const coat = mat(0xeef1f4, { roughness: 0.75 }), trousers = mat(0x2b3242, { roughness: 0.8 }), shoe = mat(0x1a1a1d, { roughness: 0.4 });
  const cloth = h.j.spine.children.find(o => o.isMesh).material;
  h.root.traverse(o => { if (o.isMesh && o.material === cloth) o.material = coat; });
  for (const k of ['l', 'r']) { h.j[k + 'Hip'].traverse(o => { if (o.isMesh) o.material = trousers; }); h.j[k + 'An'].traverse(o => { if (o.isMesh) o.material = shoe; }); }
  // tie, collar, glasses
  h.j.chest.add(mesh(new THREE.BoxGeometry(0.045, 0.26, 0.02), mat(0x0f7c8c), [0, 0.12, 0.128]));
  for (const s of [-1, 1]) h.j.head.add(mesh(new THREE.TorusGeometry(0.03, 0.005, 8, 28), mat(0x15161a), [s * 0.038, 0.11, 0.102]));
  h.j.head.add(mesh(new THREE.BoxGeometry(0.016, 0.005, 0.005), mat(0x15161a), [0, 0.115, 0.103]));
  return h;
}

function shot({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const man = scientist(), btn = button(), arm = hand(), bug = mosquito(), camera = cam(32);
  man.root.scale.set(1.12, 1, 1.12);
  scene.add(man.root, btn.g, arm, bug);
  const HOLD = [0, 1.13, 0.36];
  return { scene, camera, update(t) {
    // character: appears at 1.2, walks in, settles by 2.0
    man.root.visible = t >= 1.2;
    const z = kf(t, [[1.2, -2.6], [1.5, -0.8], [2.0, 0]], x => 1 - (1 - x) * (1 - x));
    man.root.position.set(0, 0, z);
    const w = t < 2.0 ? Math.sin((t - 1.2) * 11) * 0.4 * Math.max(0, 1 - (t - 1.2) / 0.8) : 0;
    man.setPose({ chest: [0.02 + Math.sin(t * 3) * 0.008, 0, 0], head: [kf(t, [[2.0, 0.12], [2.35, -0.02]]), 0, 0],
      lHip: [w, 0, 0.07], rHip: [-w, 0, -0.07], lKn: [Math.max(0, -w), 0, 0], rKn: [Math.max(0, w), 0, 0] });
    // button: close to the lens, turns flat to the viewer, then lands in the arms
    const pos = t < 1.2 ? kf(t, [[0, [-0.02, 1.34, 2.0]], [0.35, [-0.01, 1.41, 2.0]], [1.2, [-0.05, 1.23, 2.0]]])
      : kf(t, [[1.2, [-0.05, 1.23, 2.0]], [1.5, HOLD], [2.0, HOLD]]);
    if (t >= 1.5) { pos[2] += z; pos[1] += Math.abs(w) * 0.03; }
    btn.g.position.set(...pos);
    btn.g.scale.setScalar(kf(t, [[0, 0.66], [0.5, 0.78], [1.1, 1.12], [1.2, 1.12], [1.5, 1.25]]));
    btn.g.rotation.set(kf(t, [[0, 0.25], [0.8, 0.5], [1.5, 0.45]]), kf(t, [[0, -0.7], [1.0, 0.1], [1.5, 0]]), kf(t, [[0, -1.15], [0.35, -0.75], [1.0, 0], [1.5, 0]]));
    btn.halo.opacity = kf(t, [[0.35, 0], [0.55, 0.85], [1.15, 0.85], [1.45, 0]]);
    btn.red.emissiveIntensity = 0.12 + (t > 2.3 && t < 2.95 ? 1.3 * Math.sin((t - 2.3) / 0.65 * Math.PI) : 0);
    // hand: from top left, swings to the right side, lets go and leaves
    const off = kf(t, [[0, [0.1, 0.16, 0]], [0.45, [0.14, 0.12, 0]], [1.0, [0.23, 0.02, 0]], [1.5, [0.26, 0.04, 0]]]);
    const out = kf(t, [[1.5, 0], [1.85, 1]], x => x * x);
    arm.visible = t < 1.85;
    arm.position.set(pos[0] + off[0] + out * 1.0, pos[1] + off[1] + out * 0.35, pos[2] + 0.02);
    arm.scale.setScalar(kf(t, [[0, 0.78], [1.1, 0.95], [1.5, 0.9]]));
    arm.rotation.z = kf(t, [[0, 0.75], [0.5, 0.45], [1.0, 0], [1.5, 0]]);
    // the mosquito that had it drops out of frame
    bug.visible = t < 0.75;
    bug.position.set(kf(t, [[0, -0.14], [0.7, -0.1]]), kf(t, [[0, 0.97], [0.2, 0.93], [0.7, 0.2]], x => x * x), 1.95);
    bug.rotation.z = 0.2 + t * 0.6; bug.scale.setScalar(0.8);
    // arms follow the button
    if (man.root.visible) for (const [k, s] of [['l', 1], ['r', -1]]) {
      const tgt = V(s * 0.21, HOLD[1] - 0.09, HOLD[2] - 0.01 + z);
      ikArm(man, k, tgt, V(s * 0.8, 0.8, z - 0.2), V(0, 0, 1));
    }
    // camera: still, small pull back, then a turn to the side at the end
    const a = kf(t, [[2.85, 0], [3.2, 0.42]]), d = kf(t, [[0, 4.9], [1.2, 4.9], [1.55, 4.55], [2.85, 4.35], [3.2, 3.9]]);
    place(camera, [Math.sin(a) * d, 1.2, Math.cos(a) * d], [0, 1.15, 0]);
    return { bloom: 0.3 };
  } };
}
export const SHOTS = [{ start: 0, end: DURATION, build: shot }];
