import * as THREE from 'three';
import { Hair, pathOf, person, STAND, walkPose, scissors, face, stopwatch, tube, car } from './hair.js';
import { blinkAt } from './head.js';
import { glowSprite } from './props.js';
import { materials } from './materials.js';
import { rng } from './textures.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';

export const DURATION = 29.4;
export const CAPTIONS = [
  [0.0, 'What if you'], [0.46, 'NEVER cut'], [0.9, 'your hair again?'], [1.75, 'It grows'], [2.15, '15 centimetres'], [3.0, 'a year'], [3.57, 'So after'], [4.0, '20 years'], [4.69, "you'd be dragging"], [5.47, '3 metres'], [6.05, 'behind you'],
  [7.09, "But you won't"], [8.08, 'Because every hair'], [8.88, 'on your head'], [9.28, 'has a TIMER'], [10.22, 'It grows for'], [10.85, '2 to 6 years'], [11.89, 'Then it lets go'], [12.6, 'and falls out'], [13.65, 'About a hundred'], [14.29, 'of yours'], [14.85, 'do that today'],
  [15.84, 'And each new hair'], [16.6, 'starts again'], [17.12, 'from ZERO'], [18.12, 'So for most people'], [19.0, 'hair stops'], [19.75, 'by itself'], [20.52, 'around the waist'], [21.24, 'at most'], [22.09, "But one woman's"], [22.65, 'timer'], [23.0, 'barely stopped'], [23.97, 'Her hair reached'], [24.88, '5.6 metres'], [26.13, "That's longer"], [26.7, 'than a CAR'], [27.69, 'So where'], [28.2, 'would yours stop?', 29.3],
];
export const FADES = [[6.90, 6.98, 7.02, 7.1]];
const X = V(1, 0, 0), BROWN = 0x5a3118;
const noGround = sc => sc.children.filter(o => o.isMesh && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
const nape = (h, z = -.10) => h.j.head.localToWorld(V(0, -.045, z));
// hair path of someone standing: down the back, to the floor, then trailing
function backPath(h, trail = [], z = -.02) { const n = nape(h), w = (x, y, q) => h.root.localToWorld(V(x, y, q)); return pathOf([n, w(0, 1.42, -.165 + z), w(0, 1.15, -.17 + z), w(0, .85, -.185 + z), w(0, .45, -.2 + z), w(0, .12, -.24 + z), w(0, .03, -.42 + z), ...(trail.length ? trail : [w(0, .02, -1.2), w(0, .02, -4), w(0, .02, -7)])], 120); }
const sway = (t, k = 1) => Math.sin(t * 1.7) * .012 * k;

// 1 · the scissors close in, he looks terrified, the hair explodes
function s1({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.4 }), m = person(), H = new Hair({ color: BROWN, n: 620, seg: 46 }), sc = scissors(), c = cam(33); scene.add(m.root, H.mesh, sc); sc.scale.setScalar(1.7);
  return { scene, camera: c, update(t) {
    const g = easeOut(range(t, .42, 1.6)), bye = easeIn(range(t, .42, .95)), fear = 1 - smooth(range(t, .4, .8));
    m.setPose({ ...STAND, neck: [.02, -.28 * fear + .3 * (1 - fear), .10 * fear], head: [-.06 + .16 * g, -.22 * fear + .2 * (1 - fear), .06], chest: [sway(t), 0, 0], lSh: [-.2 - .5 * fear, 0, .3 + .25 * g], rSh: [-.2 - .5 * fear, 0, -.3 - .25 * g], lEl: [-.8, 0, 0], rEl: [-.8, 0, 0] });
    m.face({ open: .62 + .10 * Math.sin(t * 9) + .2 * g, worry: 1, look: [lerp(.7, .5, g) * fear, lerp(0, -.5, g)] }); m.root.updateMatrixWorld(true);
    H.set(m.j.head, lerp(.16, 2.1, g), backPath(m), X, { t: t * 3, sway: 1.2 * g, wid: d => .15 + .05 * Math.sin(3.1 * g) + .03 * smooth(d) });
    const sn = Math.abs(Math.sin(t * 13)); sc.open(.08 + .3 * sn * (1 - bye)); sc.position.set(lerp(.33, .75, bye), lerp(1.66, .6, bye) + .012 * Math.sin(t * 7), lerp(.22, .5, bye)); sc.rotation.set(.1, -.7, 1.15 - 2.6 * bye);
    const k = easeInOut(range(t, .3, 1.7)); const s = shake(t, 1.2 * (1 - k) + 1.5 * Math.exp(-((t - .5) ** 2) * 40)); place(c, [lerp(1.05, 2.2, k) + s[0], lerp(1.68, 1.35, k) + s[1], lerp(1.25, 1.35, k)], [lerp(.07, -.02, k), lerp(1.575, .98, k), lerp(0, -.3, k)]);
    return { dof: { focus: c.position.distanceTo(V(0, 1.6, .05)), aperture: .0025, maxblur: .008 }, bloom: .4 };
  } };
}
// 2 · one year, one ruler
function rulerTex() { const c = document.createElement('canvas'); c.width = 256; c.height = 1536; const x = c.getContext('2d'); x.fillStyle = '#ffd84a'; x.fillRect(0, 0, 256, 1536); x.fillStyle = '#1b1b1b'; x.font = '700 62px Cap, sans-serif'; x.textAlign = 'right'; for (let i = 0; i <= 150; i++) { const y = 18 + i * 10, w = i % 10 ? (i % 5 ? 36 : 58) : 88; x.fillRect(0, y - 2, w, i % 10 ? 3 : 5); if (i % 10 === 0 && i) x.fillText(i / 10, 180, y + 20 > 1500 ? 1500 : y + 21); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
function s2({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2 }), m = person(), H = new Hair({ color: BROWN, n: 620, seg: 40 }), c = cam(30); scene.add(m.root, H.mesh);
  const r = new THREE.Mesh(new THREE.BoxGeometry(.05, .3, .006), [0, 1, 2, 3, 4, 5].map(i => new THREE.MeshPhysicalMaterial(i === 4 ? { map: rulerTex(), roughness: .35, clearcoat: .6 } : { color: 0xffd84a, roughness: .4 }))); r.castShadow = true; scene.add(r);
  return { scene, camera: c, update(t) {
    m.setPose({ ...STAND, neck: [0, .1, 0], head: [.03, .12 * smooth(t), 0], chest: [sway(t), 0, 0] }); m.face({ blink: blinkAt(t, .9), look: [-.2, 0] }); m.root.updateMatrixWorld(true);
    const g = smooth(range(t, .12, 1.45)); H.set(m.j.head, lerp(.22, .43, g), backPath(m), X, { t, sway: .3 });
    const n = nape(m); r.position.set(.02, n.y - .105, n.z - .135); r.rotation.y = 1.35; r.position.z -= .14 * (1 - easeOut(range(t, 0, .28)));
    const s = shake(t, .4); place(c, [1.5 - .1 * t + s[0], 1.67 + s[1], -.58 + .02 * t], [0, 1.60, -.12]);
    return { dof: { focus: 1.36, aperture: .003, maxblur: .008 }, label: [`+${Math.round(15 * g)} cm`, 'in one year'] };
  } };
}
// 3 · twenty years later: he walks, three metres follow
function s3({ makeStage }) {
  const scene = makeStage({ shadowSize: 4.2, sunDir: [-4, 6, 1] }), m = person(), H = new Hair({ color: BROWN, n: 560, seg: 84, rad: .0046 }), c = cam(40); scene.add(m.root, H.mesh);
  const f = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), floorMat(0xdfe7ef, 0xcfd9e4)); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f);
  return { scene, camera: c, update(t) {
    const L = lerp(.55, 3.25, smooth(range(t, 0, 2.1))), stop = 2.72, tm = Math.min(t, stop), z = tm * .85, j = Math.max(0, t - stop), jerk = j > 0 ? Math.exp(-j * 5) * Math.sin(Math.min(1, j * 9) * Math.PI / 2) + .22 * smooth(j * 5) : 0;
    m.root.position.z = z; const w = walkPose(tm * 5.4); m.setPose({ ...w, neck: [.03 - .55 * jerk, 0, 0], head: [-.35 * jerk, .7 * smooth(range(t, 2.95, 3.3)), 0], chest: [w.chest[0] - .25 * jerk, w.chest[1], 0], lSh: jerk ? [w.lSh[0] - .7 * jerk, 0, .13 + jerk] : w.lSh, rSh: jerk ? [w.rSh[0] - .7 * jerk, 0, -.13 - jerk] : w.rSh }); m.face({ open: .9 * smooth(j * 6), worry: smooth(j * 6) }); m.root.updateMatrixWorld(true);
    const b = z - .32, wob = q => .10 * Math.sin((z - q) * 0 + (b - q) * 2.0 + 1) * smooth(q * 1.2) * (1 - .5 * smooth(j * 6)); const tr = [.35, .8, 1.3, 1.9, 2.6, 3.4].map(q => V(.10 * Math.sin((b - q) * 2.3) * smooth(q), .02, b - q)); 
    H.set(m.j.head, L, backPath(m, tr), X, { t, sway: .5, wid: d => .13 - .03 * smooth(d / .5) + .06 * smooth((d - 1.5) / .8) });
    const s = shake(t, 1); place(c, [.62 + s[0], lerp(.95, .50, smooth(t / 2.4)) + s[1], z - lerp(2.2, 3.35, smooth(t / 2.2))], [.03, lerp(1.22, 1.02, smooth(t / 2.4)), z]);
    const y = Math.round(20 * smooth(range(t, .05, 2.1))); return { dof: { focus: 2.6, aperture: .0012, maxblur: .006 }, label: [`${y} year${y === 1 ? '' : 's'}`, `${(y * .15).toFixed(1)} m of hair`] };
  } };
}
let FL; function floorMat(a, b) { const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#' + a.toString(16); x.fillRect(0, 0, 512, 512); x.fillStyle = '#' + b.toString(16); x.fillRect(0, 0, 256, 256); x.fillRect(256, 256, 256, 256); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(20, 20); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.MeshPhysicalMaterial({ map: t, roughness: .35, clearcoat: .35, envMapIntensity: .7 }); }
// 4 · but you won't: the hair snaps back
function s4({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.4 }), m = person(), H = new Hair({ color: BROWN, n: 600, seg: 50 }), c = cam(33); scene.add(m.root, H.mesh); m.root.rotation.y = .5;
  return { scene, camera: c, update(t) {
    const g = 1 - easeIn(range(t, .02, .3)), sh = easeOut(range(t, .3, .55)); m.setPose({ ...STAND, neck: [0, -.1, .12 * sh], head: [.04 - .12 * sh, -.15, .1 * sh], lSh: [-.1, .1, .14 + .28 * sh], rSh: [-.1, -.1, -.14 - .28 * sh], lEl: [-.3 - 1.2 * sh, 0, .5 * sh], rEl: [-.3 - 1.2 * sh, 0, -.5 * sh], lWr: [-.5 * sh, 0, 1.2 * sh], rWr: [-.5 * sh, 0, -1.2 * sh] }); m.face({ open: .35 * g, worry: .7, look: [0, .1], blink: blinkAt(t, .32) }); m.root.updateMatrixWorld(true);
    H.set(m.j.head, lerp(.62, 2.8, g), backPath(m), V(Math.cos(.5), 0, -Math.sin(.5)), { t, sway: 1 - sh, wid: d => .15 - .03 * smooth(d) });
    const s = shake(t, .5 + 3 * Math.exp(-((t - .3) ** 2) * 90)); place(c, [.25 + s[0], 1.55 + s[1], 2.45 - .12 * t], [0, 1.36, 0]); return { dof: { focus: 2.1, aperture: .002, maxblur: .006 } };
  } };
}
// ---- skin worlds ----
const skinM = () => { const k = materials().skin.clone(); k.color.set(0xe0a283); k.roughness = .48; return k; };
const hairM = (c = BROWN) => new THREE.MeshPhysicalMaterial({ color: c, roughness: .35, clearcoat: .4, clearcoatRoughness: .3, sheen: .4 });
// 5 · every hair has a timer
function s5({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.2, sunDir: [-2, 7, 3] }), c = cam(36), R = rng(12), _ = noGround(scene), sk = skinM(), g = new THREE.PlaneGeometry(14, 14, 180, 180), p = g.attributes.position, hs = [];
  for (let i = -4; i <= 4; i++) for (let j = -7; j <= 2; j++) hs.push([(i + (j & 1) * .5) * .62 + (R() - .5) * .2, j * .58 + (R() - .5) * .2]);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = -p.getY(i); let z = .02 * Math.sin(x * 5 + Math.sin(y * 4)) * Math.sin(y * 6 + 1) + .012 * Math.sin(x * 17 + y * 9); for (const [a, b] of hs) { const d = Math.hypot(x - a, y - b); if (d < .3) z += .055 * Math.exp(-((d - .075) ** 2) / .0022) - .05 * Math.exp(-(d * d) / .003); } p.setZ(i, z); }
  g.computeVertexNormals(); const f = new THREE.Mesh(g, sk); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f);
  const hm = hairM(), F = hs.map(([x, z], i) => { const a = R() * .5 - .25, L = 1.0 + R() * .8; const h = tube([V(x, -.15, z), V(x, .25, z), V(x + a * .5, L * .5, z - .12), V(x + a * 1.3, L, z - .5)], .036, hm, 40, 14, true); scene.add(h); const w = face(.17); w.position.set(x + .02, .34, z + .2); scene.add(w); w.o = R(); w.s = .10 + R() * .12; w.d = i; return w; });
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0, 1.3)); const s = shake(t, 1); place(c, [lerp(.5, .15, k) + s[0], lerp(5.4, 2.1, k) + s[1], lerp(3.2, 3.2, k) - .15 * t], [0, .15, lerp(-.2, -.35, k)]);
    F.forEach(w => { const v = (w.o + w.s * t) % 1, a = easeOut(range(t, .55 + (w.d % 9) * .04, .95 + (w.d % 9) * .04)); w.quaternion.copy(c.quaternion); w.scale.setScalar(.001 + a * (1 + .5 * Math.sin(Math.PI * a) * .4)); w.p(v, v > .8 ? 0xe8402f : v > .55 ? 0xf5a623 : 0x24c25e); });
    return { dof: { focus: c.position.distanceTo(V(0, .3, .2)), aperture: .004, maxblur: .010 } };
  } };
}
// cut block of skin with one follicle in the middle
function block(scene) {
  noGround(scene); const g = new THREE.Group(), R = rng(4); scene.add(g); const M = (c, r = .55, x = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: r, sheen: .4, sheenRoughness: .5, ...x }), bx = (h, y, m) => { const q = new THREE.PlaneGeometry(5, 2.4, 160, 60), p = q.attributes.position; return q; };
  // layers with wavy borders, as extruded shapes; the front is the cut
  const layer = (top, bot, m, z = 0) => { const s = new THREE.Shape(), N = 120; for (let i = 0; i <= N; i++) { const x = -3 + 6 * i / N; i ? s.lineTo(x, top(x)) : s.moveTo(x, top(x)); } for (let i = N; i >= 0; i--) { const x = -3 + 6 * i / N; s.lineTo(x, bot(x)); } const e = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 3, bevelEnabled: false }), m); e.position.z = -3 + z; e.receiveShadow = e.castShadow = true; g.add(e); return e; };
  const dip = x => [-1.05, 0, 1.05].reduce((a, q) => a - .10 * Math.exp(-((x - q) ** 2) / .006), 0), A = x => .012 * Math.sin(x * 9) + .01 * Math.sin(x * 21) + dip(x), B = x => -.13 + .022 * Math.sin(x * 14) + dip(x) * .7, C = x => -1.05 + .05 * Math.sin(x * 5 + 1);
  layer(A, B, M(0xe8ab8a, .5)); layer(B, C, M(0xe2776d, .6)); layer(C, () => -2.4, M(0xf3c877, .6));
  for (let i = 0; i < 90; i++) { const r = .07 + R() * .09, b = new THREE.Mesh(new THREE.SphereGeometry(r, 18, 14), i % 3 ? M(0xf7d489, .4) : M(0xf0bf66, .4)); b.position.set(-2 + 4 * R(), -1.22 - R() * 1.0, .0); b.scale.z = .45; b.receiveShadow = true; g.add(b); }
  for (let i = 0; i < 60; i++) { const y = -.25 - R() * .7, x = -2 + 4 * R(); if (Math.min(...[-1.05, 0, 1.05].map(q => Math.abs(x - q))) < .22) continue; const f = tube([V(x, y, .004), V(x + .09, y + .02 * (R() - .5), .012), V(x + .2, y + .03 * (R() - .5), .004)], .006, M(0xf0a097, .6), 8, 6); g.add(f); }
  const vm = M(0xc22a2f, .35), vb = M(0x4767b5, .35); g.add(tube([V(-2.2, -1.02, .03), V(-1, -1.10, .05), V(0, -1.05, .06), V(1, -1.12, .05), V(2.2, -1.03, .03)], .03, vm), tube([V(-2.2, -1.16, .03), V(-1, -1.21, .05), V(0, -1.17, .05), V(1, -1.22, .05), V(2.2, -1.14, .03)], .026, vb));
  const fol = x => { const q = new THREE.Group(); q.position.x = x; g.add(q); const sh = M(0xb9473f, .5), pts = [[.0, -.98], [.12, -.97], [.165, -.88], [.15, -.76], [.095, -.62], [.085, -.4], [.08, -.15], [.085, -.13]].map(p => new THREE.Vector2(...p)), l = new THREE.Mesh(new THREE.LatheGeometry(pts, 40), sh); l.scale.z = .28; q.add(l); const inn = new THREE.Mesh(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p.x * .72, p.y + .02)), 40), M(0x5e1f22, .8)); inn.scale.z = .30; inn.position.z = .006; q.add(inn); const gl = new THREE.Mesh(new THREE.SphereGeometry(.075, 24, 18), M(0xf6dc9a, .3)); gl.scale.set(1.2, 1.5, .5); gl.position.set(.15, -.33, .02); gl.rotation.z = -.5; q.add(gl); const pap = new THREE.Mesh(new THREE.SphereGeometry(.045, 24, 18), M(0xff7d6e, .3, { emissive: 0x7a1510, emissiveIntensity: .6 })); pap.position.set(0, -.93, .05); q.add(pap); q.pap = pap; q.add(tube([V(-.05, -1.04, .06), V(-.02, -.98, .07), V(0, -.93, .06)], .012, vm, 12, 8)); return q; };
  g.fol = [-1.05, 0, 1.05].map(fol); return g;
}
function hairPiece(L = 2.6, r = .046, m = hairM(), b0 = 1) { const g = new THREE.Group(), s = tube([V(0, 0, 0), V(0, L * .3, 0), V(.03 * b0, L * .6, .02 * b0), V(.14 * b0, L, .05 * b0)], r, m, 60, 16, true), b = new THREE.Mesh(new THREE.SphereGeometry(.085, 28, 22), m.clone()); b.scale.set(1, 1.25, .8); b.position.y = .02; b.castShadow = true; g.add(s, b); g.bulb = b; return g; }
// 6 · it grows for years, then lets go
function s6({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.6, sunDir: [-2, 4, 5] }), c = cam(35), g = block(scene), h = hairPiece(3.4); scene.add(h); const side = [hairPiece(3.2), hairPiece(2.9)]; side[0].position.set(-1.05, -.86, .10); side[1].position.set(1.05, -.86, .10); scene.add(...side);
  const w = stopwatch(.23); scene.add(w); const red = glowSprite(0xff3020, .5); scene.add(red);
  return { scene, camera: c, update(t) {
    const T = 1.72, y = smooth(range(t, .1, T)), out = Math.max(0, t - T - .12), lift = easeIn(out / 1.25) * 3.2 + .10 * easeOut(out * 4), ring = t > T ? Math.sin((t - T) * 60) * .05 * Math.exp(-(t - T) * 3) : 0;
    h.position.set(.0 + .25 * easeIn(out / 1.4), lerp(-2.1, -.86, y) + lift, .10 + .5 * easeIn(out / 1.4)); h.rotation.z = -.55 * easeIn(out / 1.3); h.bulb.scale.set(1, 1.25, .8).multiplyScalar(lerp(1, .62, smooth(range(t, T - .1, T + .25)))); h.bulb.position.y = t < T ? -.84 - h.position.y : .02;
    const cl = [new THREE.Plane(V(0, 1, 0), .86)]; h.traverse(o => { if (o.isMesh && o !== h.bulb) { o.material.clippingPlanes = t < T ? cl : null; o.material.clipShadows = true; } });
    g.fol[1].pap.scale.setScalar(1 + .25 * Math.sin(t * 9) * (t < T ? 1 : 0) - .3 * smooth(out * 3));
    w.position.set(.47 + ring, -.60, .32); w.rotation.set(-.05, -.12, ring * 2); w.face.p(Math.min(1, .001 + y), t > T ? 0xe8402f : y > .8 ? 0xf5a623 : 0x24c25e); w.btn.position.y = .23 * (1.32 - .08 * smooth(range(t, T, T + .1)));
    red.position.copy(w.position).setZ(.2); red.material.opacity = t > T ? .8 * Math.exp(-(t - T) * 2) : 0; red.scale.setScalar(1.1);
    const k = easeInOut(range(t, T + .1, 3.3)), s = shake(t, 1); place(c, [lerp(.35, .1, k) + s[0], lerp(-.25, .55, k) + s[1], lerp(3.7, 4.5, k) - .15 * Math.min(t, T)], [lerp(.08, .05, k), lerp(-.42, .28, k), 0]);
    return { dof: { focus: 3.6, aperture: .0012, maxblur: .005 }, bloom: .4, label: [t > T ? 'TIME’S UP' : `${(6 * y).toFixed(0)} year${Math.round(6 * y) === 1 ? '' : 's'}`, t > T ? '' : 'of growing'] };
  } };
}
// 7 · a hundred a day
function s7({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.6, sunDir: [-2, 6, 2] }), c = cam(36), R = rng(77), f = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), new THREE.MeshPhysicalMaterial({ color: 0x5f9db3, roughness: .2, clearcoat: 1, envMapIntensity: .9 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f); const M = materials();
  const gt = new THREE.MeshStandardMaterial({ color: 0xcfe0e6, roughness: .8 }); for (let i = -6; i <= 6; i++) { if (i & 1) { for (const a of [0, 1]) { const l = new THREE.Mesh(new THREE.BoxGeometry(a ? .012 : 12, .002, a ? 12 : .012), gt); l.position.set(a ? i * .42 : 0, .001, a ? 0 : i * .42); scene.add(l); } } }
  const d = new THREE.Mesh(new THREE.CylinderGeometry(.24, .25, .02, 64), M.steelBright); d.position.y = .01; d.receiveShadow = true; scene.add(d); const ho = new THREE.MeshStandardMaterial({ color: 0x111418, roughness: 1 }); for (let r = 0; r < 4; r++) for (let i = 0; i < Math.max(1, r * 6); i++) { const q = new THREE.Mesh(new THREE.CylinderGeometry(.017, .017, .006, 18), ho), a = i / Math.max(1, r * 6) * 6.283; q.position.set(Math.cos(a) * r * .062, .0195, Math.sin(a) * r * .062); scene.add(q); }
  const hm = hairM(0x3c2010), S = []; for (let i = 0; i < 100; i++) { const L = .36 + R() * .36, a = R() * 6.283, k = (R() - .5) * 5, p = []; let x = 0, z = 0, an = a; for (let j = 0; j < 9; j++) { p.push(V(x, .012 * R(), z)); an += k * .16 + (R() - .5) * .9; x += Math.cos(an) * L / 8; z += Math.sin(an) * L / 8; } const m = tube(p, .0030, hm, 48, 6); const rr = .50 * Math.sqrt(R()), aa = R() * 6.283; m.X = [Math.cos(aa) * rr * .75 - x / 2, Math.sin(aa) * rr - z / 2]; m.at = -.35 + 1.75 * (i / 100) ** .8; m.w = [R() - .5, R() - .5, R() - .5]; scene.add(m); S.push(m); }
  return { scene, camera: c, update(t) { let n = 0; for (const m of S) { const q = t - m.at, fall = 1.5 * (1 - clamp(q / .5)), k = clamp(q / .5); m.visible = q > 0; if (k >= 1) n++; m.position.set(m.X[0] + .12 * m.w[0] * fall, .024 + fall, m.X[1] + .12 * m.w[1] * fall); m.rotation.set(m.w[0] * 2.4 * (1 - k), m.w[1] * 2 * (1 - k), m.w[2] * 2.4 * (1 - k)); }
    const s = shake(t, .8); place(c, [.25 + s[0], 1.75 - .12 * t + s[1], 1.45 - .08 * t], [0, 0, -.10]); return { dof: { focus: 2.15, aperture: .0025, maxblur: .008 }, label: [`${n}`, 'hairs a day, on average'] }; } };
}
const CL = [new THREE.Plane(V(0, 1, 0), .86)];
// 8 · and a new one starts from zero
function s8({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.4, sunDir: [-2, 4, 5] }), c = cam(35), g = block(scene), h = hairPiece(1.55, .036, hairM(0x6b3b1e), .22); h.bulb.scale.multiplyScalar(.8); scene.add(h); const side = [hairPiece(3.2), hairPiece(2.9)]; side[0].position.set(-1.05, -.86, .10); side[1].position.set(1.05, -.86, .10); scene.add(...side); const w = stopwatch(.23); scene.add(w);
  return { scene, camera: c, update(t) { const y = easeInOut(range(t, .15, 2.2)); h.position.set(0, lerp(-2.45, -1.0, y), .10); h.bulb.position.y = -.84 - h.position.y; h.traverse(o => { if (o.isMesh && o !== h.bulb) { o.material.clippingPlanes = CL; o.material.clipShadows = true; } }); const rs = 1 - easeInOut(range(t, .1, .75)); w.position.set(.47, -.60, .32); w.rotation.set(-.05, -.12, 0); w.face.p(rs > .001 ? rs : .012 * range(t, .9, 2.2) + .001, rs > .01 ? 0xe8402f : 0x24c25e); g.fol[1].pap.scale.setScalar(1 + .3 * Math.sin(t * 9)); const k = easeInOut(range(t, .5, 2.1)), s = shake(t, .8); place(c, [lerp(.3, .22, k) + s[0], lerp(-.35, .02, k) + s[1], lerp(3.3, 2.75, k)], [.12, lerp(-.5, -.16, k), 0]); return { dof: { focus: 3, aperture: .0012, maxblur: .005 }, label: ['0', 'back to zero'] }; } };
}
// 9 · three people, three limits, all by the waist
function s9({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.8, sunDir: [-2.5, 6, -4] }), c = cam(36), D = [[-.58, { shirt: 0x2fa7a0, skin: 0x8a5a3c, jeans: 0x3a3f4d, brow: 0x15100c, hair: 0x1a110b }, 0x1a110b, .50, 1.9], [0, { shirt: 0xf2b134 }, BROWN, .72, 2.3], [.58, { shirt: 0xe4576b, skin: 0xf0bd9c, jeans: 0x26436e, female: true, brow: 0x8a5a20, hair: 0xc98a35 }, 0xc98a35,   .70, 2.6]];
  const P = D.map(([x, o, col, L, T], i) => { const m = person(o), H = new Hair({ color: col, n: 520, seg: 40, seed: 20 + i, width: 1.05 }); m.root.position.x = x; m.root.rotation.y = 0; scene.add(m.root, H.mesh); return { m, H, L, T, i }; });
  const bar = new THREE.Mesh(new THREE.BoxGeometry(2.2, .014, .014), new THREE.MeshBasicMaterial({ color: 0xff3b2a, toneMapped: false })); bar.position.set(0, .90, -.34); scene.add(bar);
  return { scene, camera: c, update(t) { for (const q of P) { const g = easeOut(range(t, .05, q.T)), hit = t - q.T * .8; q.m.setPose({ ...STAND, chest: [sway(t + q.i), 0, 0], neck: [.02, .05 * Math.sin(t + q.i * 2), 0], head: [0, .1 * Math.sin(t * .9 + q.i * 2), 0] }); q.m.root.updateMatrixWorld(true); q.H.set(q.m.j.head, lerp(.14, q.L, g), backPath(q.m), X, { t: t + q.i, sway: .35 * (1 - g) + .12, wid: d => .15 - .035 * smooth(d / .6) }); }
    const b = easeOut(range(t, 2.15, 2.55)); bar.scale.x = Math.max(.001, b); const s = shake(t, .8), k = easeInOut(range(t, 0, 3.8)); place(c, [lerp(-.5, .28, k) + s[0], 1.3 + s[1], lerp(-5.3, -4.75, k)], [0, 1.12, 0]); return { dof: { focus: 5, aperture: .0004, maxblur: .004 }, bloom: .4 }; } };
}
const LADY = { shirt: 0x7b4bc4, jeans: 0x2a2d3a, skin: 0xe8b590, female: true, brow: 0x15110f, hair: 0x1c1310 };
// 10 · her timer barely stopped
function s10({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.6, sunDir: [-3, 6, -3] }), c = cam(35), m = person(LADY), H = new Hair({ color: 0x1c1310, n: 640, seg: 60, seed: 9 }), w = stopwatch(.17); scene.add(m.root, H.mesh, w);
  return { scene, camera: c, update(t) { m.setPose({ ...STAND, chest: [sway(t), 0, 0], head: [.02, .12 * Math.sin(t), 0] }); m.root.updateMatrixWorld(true); H.set(m.j.head, lerp(.9, 2.7, smooth(range(t, .2, 1.95))), backPath(m), X, { t, sway: .3, wid: d => .15 - .03 * smooth(d / .6) + .08 * smooth((d - 1.4) / .5) }); w.position.set(.0, 2.02 + .01 * Math.sin(t * 5), -.12); w.rotation.set(0, Math.PI - .15 * (1 - t), .03 * Math.sin(t * 22)); const v = .93 + .045 * Math.min(1, t / .7) + .006 * Math.sin(t * 16) * (t > .7 ? 1 : 0); w.face.p(v, 0xf5a623); const s = shake(t, .8), k = smooth(range(t, .3, 1.95)); place(c, [lerp(-.5, -1.15, k) + s[0], lerp(1.55, 1.05, k) + s[1], lerp(-2.9, -3.7, k)], [0, lerp(1.55, 1.16, k), -.15]); return { dof: { focus: 3, aperture: .0012, maxblur: .005 } }; } };
}
// 11 · 5.6 metres next to a car
function s11({ makeStage }) {
  const scene = makeStage({ shadowSize: 5.5, sunDir: [-4, 8, 1.5] }), c = cam(36), m = person(LADY), H = new Hair({ color: 0x1c1310, n: 640, seg: 110, seed: 9, rad: .0062, width: 1.25 }), k = car(); scene.userData.key.shadow.camera.far = 40; scene.add(m.root, H.mesh, k); k.rotation.y = -Math.PI / 2; k.position.set(1.42, 0, -2.75);
  const ZH = -.35; m.root.rotation.x = -Math.PI / 2; m.root.position.set(0, .15, ZH + 1.62); k.position.set(1.5, 0, ZH - 2.25);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ color: 0x93a6ba, roughness: .9 })); road.rotation.x = -Math.PI / 2; road.receiveShadow = true; scene.add(road);
  const white = new THREE.MeshBasicMaterial({ color: 0xffffff }), tp = new THREE.Group(); scene.add(tp); for (let i = 0; i <= 56; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(i % 10 ? .14 : .34, .008, .028), white); b.position.set(-.52 - (i % 10 ? 0 : .10), .008, ZH - i * .1); tp.add(b); b.i = i; }
  scene.userData.key.target.position.set(.5, 0, -2.5); scene.userData.key.position.set(-3.5, 8, -1);
  return { scene, camera: c, update(t) { const g = easeInOut(range(t, .05, 1.8)); m.setPose({ ...STAND, chest: [sway(t), 0, 0], lSh: [0, 0, .35], rSh: [0, 0, -.35] }); m.face({ blink: blinkAt(t, .7, 2.6), look: [.2, .1] }); m.root.updateMatrixWorld(true); tp.children.forEach(b => { b.visible = b.i / 56 <= g + .001; });
    const n = nape(m), z = q => ZH - q; H.set(m.j.head, lerp(1.0, 6.0, g), pathOf([n, V(0, .06, n.z - .10), V(0, .04, z(.05)), V(0, .03, z(.4)), V(.03, .02, z(1.2)), V(-.03, .02, z(2.4)), V(.02, .02, z(3.6)), V(0, .02, z(4.8)), V(0, .02, z(7))], 160), X, { wid: d => .13 + .05 * smooth(d / .8) });
    const q = easeInOut(range(t, .1, 2.5)), s = shake(t, 1); place(c, [lerp(-1.5, .62, q) + s[0], lerp(1.5, 14.2, q) + s[1], lerp(1.7, -2.4, q)], [lerp(.05, .62, q), lerp(.1, 0, q), lerp(-1.1, -2.95, q)]); return { dof: { focus: 6, aperture: .0002, maxblur: .003 }, label: [`${(5.6 * g).toFixed(1)} m`, 'a real world record'] }; } };
}
// 12 · and yours? the scissors come back
function s12({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.2 }), m = person(), H = new Hair({ color: BROWN, n: 620, seg: 44 }), sc = scissors(), c = cam(33); scene.add(m.root, H.mesh, sc); sc.scale.setScalar(1.7);
  return { scene, camera: c, update(t) { const a = smooth(range(t, .2, .8)), fear = smooth(range(t, 1.2, 1.6)); m.setPose({ ...STAND, neck: [.02, lerp(.1, .25, a) - .53 * fear, .1 * fear], head: [.05 * (1 - a) - .06 * fear, .25 * a - .47 * fear, .08 * a], chest: [sway(t), .1 * a, 0], lSh: [-.2 * a - .5 * fear, 0, .2 + .1 * fear], rSh: [-.2 * a - .5 * fear, 0, -.2 - .1 * fear], lEl: [-.8 * fear - .2, 0, 0], rEl: [-.8 * fear - .2, 0, 0] }); m.face({ open: .62 * fear, worry: .3 + .7 * fear, look: [.7 * fear + .5 * (1 - a), 0], blink: blinkAt(t, .75) }); m.root.updateMatrixWorld(true);
    H.set(m.j.head, .16 + .52 * (1 - smooth(range(t, 1.5, 1.8)) * 0), backPath(m), X, { t, sway: .3 }); const k = easeOut(range(t, 1.1, 1.65)); sc.open(.08 + .3 * Math.abs(Math.sin((t - 1.9) * 13))); sc.position.set(lerp(.85, .33, k), 1.66 + .012 * Math.sin((t - 1.9) * 7), lerp(.5, .22, k)); sc.rotation.set(.1, -.7, 1.15); const q = easeInOut(t / 1.8); place(c, [lerp(.75, 1.05, q), lerp(1.6, 1.68, q), lerp(1.75, 1.25, q)], [lerp(.02, .07, q), lerp(1.5, 1.575, q), 0]); return { dof: { focus: c.position.distanceTo(V(0, 1.6, .05)), aperture: .0025, maxblur: .008 }, bloom: .4 }; } };
}
export const SHOTS = [[0, 1.68, s1], [1.68, 3.5, s2], [3.5, 7.0, s3], [7.0, 8.02, s4], [8.02, 10.1, s5], [10.1, 13.55, s6], [13.55, 15.75, s7], [15.75, 18.0, s8], [18.0, 21.98, s9], [21.98, 23.9, s10], [23.9, 27.55, s11], [27.55, 30, s12]].map(([start, end, build]) => ({ start, end, build }));
