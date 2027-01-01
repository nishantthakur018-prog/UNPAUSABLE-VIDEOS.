import * as THREE from 'three';
import { person, STAND, tube } from './hair.js';
import { blinkAt } from './head.js';
import { glowSprite } from './props.js';
import { rng } from './textures.js';
import { broccoli, floret, aphid, germ, hand, tap, bowl, soap, mark } from './broc.js';
import { lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';

export const CAPTIONS = [
  [0.00, 'This broccoli looks'],
  [0.88, 'clean'],
  [1.28, 'So why wash'],
  [1.92, 'it?'],
  [2.32, 'It grew outside'],
  [3.12, 'where soil carries'],
  [4.00, 'bacteria'],
  [4.44, 'Then it passed'],
  [5.28, 'through a lot'],
  [5.68, 'of hands'],
  [6.48, 'But a quick'],
  [7.04, 'splash is not'],
  [7.76, 'enough'],
  [8.32, 'Broccoli is waxy'],
  [9.52, 'so water rolls'],
  [10.40, 'right off'],
  [11.04, 'And tiny aphids'],
  [12.00, 'can hide deep'],
  [12.64, 'inside'],
  [13.36, 'So flip it head'],
  [14.16, 'down'],
  [14.32, 'and swish it in'],
  [15.12, 'cool water'],
  [15.92, 'Then rinse it under'],
  [16.56, 'the tap'],
  [16.88, 'and rub'],
  [17.36, 'No soap'],
  [18.16, 'It won\'t remove'],
  [19.04, 'every germ'],
  [19.84, 'But it does'],
  [20.32, 'cut them down', 21.96],
];
export const DURATION = 22.16;
export const FADES = [[6.38, 6.45, 6.5, 6.58]];
const noGround = sc => sc.children.filter(o => o.isMesh && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
const P = (c, r = .6, x = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: r, ...x });
const dof = (c, p, a = .002) => ({ focus: c.position.distanceTo(p), aperture: a, maxblur: .007 });
const pop = (t, a) => { const k = range(t, a, a + .28); return k ? easeOut(k) * (1 + .35 * Math.sin(Math.PI * k)) : 0.001; };
function counter(scene, y = 0, col = 0xd9a066) { const g = new THREE.Mesh(new THREE.BoxGeometry(8, .12, 3), P(col, .45, { clearcoat: .4 })); g.position.y = y - .06; g.receiveShadow = true; scene.add(g); noGround(scene); return g; }

// holds the broccoli in the right hand and brings it to the mouth
function eater({ makeStage }, happy) {
  const scene = makeStage({ shadowSize: 2.2 }), m = person(), b = broccoli({ n: 220 }), c = cam(30); scene.add(m.root, b); b.scale.setScalar(.25);
  return { scene, m, b, c, pose(t, near) {
    m.setPose({ ...STAND, neck: [.05 * near, 0, 0], head: [.08 * near, -.12 * (1 - near), .04], chest: [Math.sin(t * 1.7) * .012, 0, 0] }); m.root.updateMatrixWorld(true);
    const T = V(lerp(-.19, -.13, near), lerp(1.17, 1.27, near), lerp(.36, .27, near)); ikArm(m, 'r', T, V(-.6, .9, .1), V(0, 0, 1)); m.root.updateMatrixWorld(true);
    b.position.set(T.x + .01, T.y - .03, T.z + .03); b.rotation.set(-.15 * near, t * .25, -.12 - .15 * near);
  } };
}
// 1 · looks clean
function s1(a) { const e = eater(a), { m, c } = e; const q = mark(true); q.scale.setScalar(.22); e.scene.add(q);
  return { scene: e.scene, camera: c, update(t) { const near = smooth(range(t, .15, 1.1)) * (1 - smooth(range(t, 1.25, 1.55))); e.pose(t, near); m.face({ open: .6 * near, worry: .35 + .65 * smooth(range(t, 1.35, 1.8)), look: [-.5 * smooth(range(t, 1.3, 1.6)), -.4 * smooth(range(t, 1.3, 1.6))], blink: blinkAt(t, 1.95) });
    q.position.set(-.19, 1.73, .2); q.scale.setScalar(.15 * pop(t, .85)); q.visible = t > .85;
    const k = easeOut(t / 2.3), s = shake(t, .7); place(c, [lerp(.55, .18, k) + s[0], 1.48 + s[1], lerp(2.5, 1.75, k)], [-.08, lerp(1.34, 1.42, k), 0]); return { dof: dof(c, V(-.08, 1.45, .2)) }; } };
}
// 2 · from the soil
function s2({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.6, sunDir: [-3, 5, 3] }), c = cam(36), R = rng(9); noGround(scene);
  const soil = new THREE.Mesh(new THREE.PlaneGeometry(20, 20, 200, 200), P(0x5a3d26, 1)); const p = soil.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, .035 * Math.sin(p.getX(i) * 6.5) + .02 * R()); soil.geometry.computeVertexNormals(); soil.rotation.x = -Math.PI / 2; soil.receiveShadow = true; scene.add(soil);
  const clod = new THREE.IcosahedronGeometry(1, 0), cm = P(0x4a3120, 1); for (let i = 0; i < 260; i++) { const o = new THREE.Mesh(clod, cm); o.scale.setScalar(.012 + .03 * R()); o.position.set(-2.5 + 5 * R(), .02, -3 + 4.5 * R()); o.castShadow = true; scene.add(o); }
  const leaf = new THREE.SphereGeometry(1, 24, 16), lm = P(0x3f7f3a, .6, { sheen: .5 });
  const plant = (x, z, k, n) => { const g = new THREE.Group(), b = broccoli({ n, seed: 11 + Math.round(x * 3 + z) }); b.position.y = .02; b.scale.setScalar(.72); g.add(b); for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283 + x, l = new THREE.Mesh(leaf, lm); l.scale.set(.15, .022, .38); l.position.set(Math.sin(a) * .34, .2 + .05 * R(), Math.cos(a) * .34); l.rotation.set(-.5, a, 0, 'YXZ'); l.castShadow = l.receiveShadow = true; g.add(l); } g.position.set(x, 0, z); g.scale.setScalar(k); scene.add(g); };
  plant(0, 0, 1, 260); for (const [x, z] of [[-1.3, -1.2], [1.3, -1.25], [0, -2.5], [-2, -3], [2, -2.8]]) plant(x, z, .9, 90);
  const G = []; for (let i = 0; i < 26; i++) { const g = germ(.032); const a = R() * 6.283; g.a = a; g.o = R(); g.r = .14 + .06 * R(); g.h = .2 + .5 * R(); scene.add(g); G.push(g); }
  return { scene, camera: c, update(t) { for (const g of G) { const q = easeInOut(range(t, .5 + g.o * .9, 1.5 + g.o * .9)), rr = lerp(.75 + g.o * .4, g.r, Math.min(1, q * 2)); g.position.set(Math.sin(g.a) * rr, lerp(.07, g.h, clamp(q * 2 - 1)), Math.cos(g.a) * rr + .03); g.rotation.set(0, g.a * .2 * Math.sin(t + g.o * 9), Math.sin(t * 6 + g.o * 20) * .35); g.scale.setScalar(pop(t, .35 + g.o * .8)); }
    const k = easeInOut(t / 2.4), s = shake(t, 1); place(c, [lerp(.9, .35, k) + s[0], lerp(1.9, 1.15, k) + s[1], lerp(2.7, 2.0, k)], [0, .35, 0]); return { dof: dof(c, V(0, .4, .2), .003) }; } };
}
// 3 · a lot of hands
function s3({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-2, 5, 3] }), c = cam(34); counter(scene, 0); const b = broccoli({ n: 260 }); b.scale.setScalar(.62); scene.add(b);
  const H = [[.9, 0x8a5a3c, 0x2fa7a0, 0], [-1, 0xf0bd9c, 0xe4576b, .35], [1, 0xd99a74, 0x4767b5, .7], [-1, 0xa9714c, 0x3a3f4d, 1.05]].map(([s, sk, sl, at]) => { const h = hand(sk, sl, s); h.s = s; h.at = at; scene.add(h); return h; });
  const G = Array.from({ length: 16 }, (_, i) => { const g = germ(.022), a = i * 2.4; g.position.set(Math.sin(a) * .24, .38 + (i % 5) * .055, Math.cos(a) * .24); scene.add(g); g.i = i; return g; });
  return { scene, camera: c, update(t) { for (const h of H) { const q = range(t, h.at - .25, h.at + .5), k = Math.sin(Math.PI * q); h.position.set(h.s * lerp(1.1, .22, k), .26 + .05 * h.at, .3 + .04 * h.at); h.rotation.set(0, h.s * Math.PI / 2, 0); h.visible = q > 0 && q < 1; }
    for (const g of G) { g.scale.setScalar(pop(t, .15 + g.i * .085)); g.rotation.z = Math.sin(t * 5 + g.i) * .3; } b.rotation.y = .3 * t; b.rotation.z = .05 * Math.sin(t * 9);
    const s = shake(t, 1.2); place(c, [.15 + s[0], 1.25 + s[1], 2.15 - .1 * t], [0, .36, 0]); return { dof: dof(c, V(0, .4, .2), .003) }; } };
}
function sinkSet(scene) { noGround(scene); const f = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), P(0x9fb7c6, .25, { metalness: .7 })); f.rotation.x = -Math.PI / 2; f.position.y = -.75; f.receiveShadow = true; scene.add(f); }
// 4 · a quick splash
function s4({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-2, 5, 4] }), c = cam(35); sinkSet(scene); const t1 = tap(1.2), b = broccoli({ n: 240 }), h = hand(); t1.position.set(0, 1.25, 0); scene.add(t1, b, h); b.add; const x = mark(false); x.scale.setScalar(.5); scene.add(x);
  return { scene, camera: c, update(t) { const k = range(t, 0, 1.15), px = lerp(-.34, .28, easeInOut(k)); b.scale.setScalar(.6); b.position.set(px, -.05, 0); b.rotation.z = -.2; h.position.set(px + .02, -.08, .2); h.rotation.set(.35, .15, 0); t1.flow(t, Math.abs(px) < .3 ? .6 : 1.75);
    x.position.set(.05, .95, .45); x.visible = t > 1.05; x.scale.setScalar(.55 * pop(t, 1.05)); x.quaternion.copy(c.quaternion);
    const s = shake(t, 1); place(c, [.35 + s[0], .95 + s[1], 2.75 - .12 * t], [0, .45, 0]); return { dof: dof(c, V(0, .4, .2), .0015) }; } };
}
// 5 · waxy: water rolls off
function s5({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.4, sunDir: [-2, 5, 3] }), c = cam(33), R = rng(21); noGround(scene);
  const f = floret(.6, 1100, 4); scene.add(f); for (const [x, y, z, r] of [[-.72, -.38, -.2, .38], [.75, -.35, -.25, .4], [0, -.45, -.65, .42]]) { const q = floret(r, 420, 7); q.position.set(x, y, z); scene.add(q); }
  const st = tube([V(0, -1.9, 0), V(0, -1, 0), V(0, -.25, 0)], .22, P(0x8fbf55, .55), 20, 20); scene.add(st);
  const dm = P(0xcfefff, .02, { transparent: true, opacity: .62, clearcoat: 1, envMapIntensity: 3, depthWrite: false }), dg = new THREE.SphereGeometry(1, 28, 22);
  const D = Array.from({ length: 34 }, (_, i) => { const d = new THREE.Mesh(dg, dm); d.o = R(); d.a = (R() - .5) * 4.2; d.r = .035 + .04 * R(); const hi = new THREE.Sprite(new THREE.SpriteMaterial({ color: 0xffffff, transparent: true, opacity: .0 })); scene.add(d); return d; });
  return { scene, camera: c, update(t) { for (const d of D) { const q = (d.o * 1.4 + t * .75) % 1.4, fall = clamp(q / .45), th = fall < 1 ? 0 : 0;
        if (q < .45) { d.position.set(Math.sin(d.a) * .25, lerp(1.6, .56, easeIn(q / .45)), Math.cos(d.a) * .25); d.scale.set(d.r * .85, d.r * 1.35, d.r * .85); }
        else { const u = (q - .45) / .95, an = lerp(.45, 2.3, u * u), rr = .64; d.position.set(Math.sin(d.a) * Math.sin(an) * rr, Math.cos(an) * rr * .82 + .02 - (u > .7 ? (u - .7) ** 2 * 6 : 0), Math.cos(d.a) * Math.sin(an) * rr); d.scale.setScalar(d.r); } }
    const k = easeInOut(t / 2.7), s = shake(t, .7); place(c, [lerp(.4, -.25, k) + s[0], lerp(1.15, .85, k) + s[1], lerp(2.9, 2.4, k)], [0, .12, 0]); return { dof: dof(c, V(0, .35, .45), .004), label: t > .5 ? ['WAXY', 'water slides off'] : null }; } };
}
// 6 · aphids inside
function s6({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2, sunDir: [-2, 5, 4] }), c = cam(34), R = rng(31); noGround(scene);
  const st = P(0x9ac762, .55, { sheen: .3 });
  for (const s of [-1, 1]) { const g = new THREE.Group(); scene.add(g); g.add(tube([V(0, -1.6, 0), V(s * .05, -.8, 0), V(s * .42, -.15, 0), V(s * .55, .2, -.05)], .14, st, 30, 20, true)); const f = floret(.44, 800, 13 + s); f.position.set(s * .6, .42, -.08); g.add(f); const f2 = floret(.28, 420, 17 + s); f2.position.set(s * .33, .02, -.3); g.add(f2); }
  const back = floret(.55, 500, 40); back.position.set(0, .15, -.75); scene.add(back);
  const A = [[-.24, -.46, .13, .7], [.2, -.4, .14, -.9], [-.04, -.7, .17, .15], [.3, -.16, .12, -.5], [-.36, -.18, .13, .9], [.05, -1.0, .17, -.2]].map(([x, y, z, rz], i) => { const a = aphid(1.35); scene.add(a); a.p = [x, y, z, rz]; a.i = i; return a; });
  return { scene, camera: c, update(t) { for (const a of A) { const [x, y, z, rz] = a.p; a.position.set(x + .025 * Math.sin(t * 1.5 + a.i), y + .05 * Math.sin(t * 1.1 + a.i * 2), z + .02); a.rotation.set(Math.PI / 2 - .25, rz + .12 * Math.sin(t * 2 + a.i), 0, 'XZY'); a.rotation.set(-Math.PI / 2 + .45, 0, -rz * .7 - .1 * Math.sin(t * 2 + a.i)); a.scale.setScalar(1.35 * pop(t, .1 + a.i * .17)); a.walk(t + a.i); }
    const k = easeInOut(t / 2.3), s = shake(t, .7); place(c, [lerp(-.3, .12, k) + s[0], lerp(.35, -.05, k) + s[1], lerp(3.6, 2.35, k)], [0, lerp(-.15, -.3, k), 0]); return { dof: dof(c, V(0, -.45, .15), .005) }; } };
}
// 7 · flip it and swish
function s7({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-2, 5, 3] }), c = cam(35), R = rng(51); counter(scene, 0); const bw = bowl(), b = broccoli({ n: 240 }), h = hand(); scene.add(bw, b, h); b.scale.setScalar(.72);
  const A = Array.from({ length: 7 }, (_, i) => { const a = aphid(.85); scene.add(a); a.a = R() * 6.283; a.o = R(); a.i = i; return a; });
  return { scene, camera: c, update(t) { const flip = easeInOut(range(t, .15, .85)), dunk = easeInOut(range(t, .75, 1.15)), sw = range(t, 1.1, 1.35), x = sw * .16 * Math.sin((t - 1.1) * 9), y = lerp(1.35, .88, dunk);
    const rot = Math.PI * flip + .18 * sw * Math.sin((t - 1.1) * 9 + 1); b.rotation.set(0, 0, rot); const L = .36; b.position.set(x + Math.sin(rot) * L, y - Math.cos(rot) * L, 0);
    h.position.set(x + .05, y + lerp(-.28, .36, flip), .18); h.rotation.set(.5 * flip, .2, 0); bw.ripple(t, .25 + sw);
    for (const a of A) { const q = easeOut(range(t, 1.35 + a.o * .6, 2.1 + a.o * .6)); a.visible = q > 0; a.position.set(x + Math.sin(a.a) * (.15 + .42 * q), lerp(.4, .5, q), Math.cos(a.a) * (.12 + .36 * q)); a.rotation.set(.4 * Math.sin(t * 7 + a.i), a.a, Math.sin(t * 5 + a.i)); a.walk(t); }
    const k = easeInOut(range(t, .6, 2.2)), s = shake(t, .7); place(c, [lerp(.2, .1, k) + s[0], lerp(1.55, 2.35, k) + s[1], lerp(3.2, 2.35, k)], [0, lerp(.75, .42, k), 0]); return { dof: dof(c, V(0, .5, .2), .0012) }; } };
}
// 8 · rinse and rub
function s8({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-2, 5, 4] }), c = cam(35); sinkSet(scene); const t1 = tap(1.0), b = broccoli({ n: 260 }), l = hand(0xf0b592, 0xf2b134, -1), r = hand(); t1.position.set(0, 1.45, 0); scene.add(t1, b, l, r); b.scale.setScalar(.78); b.rotation.z = -.35; b.position.set(-.18, -.05, 0);
  return { scene, camera: c, update(t) { const k = Math.sin(t * 11); t1.flow(t, .75); b.rotation.y = .5 * t; l.position.set(-.42, .02 + .03 * k, .12); l.rotation.set(.15, -.8, -.5); r.position.set(.3 + .05 * k, .58 - .06 * k, .18); r.rotation.set(.1, .65 + .15 * k, .25);
    const s = shake(t, .8); place(c, [.2 + s[0], 1.15 + s[1], 2.65 - .15 * t], [0, .5, 0]); return { dof: dof(c, V(0, .5, .2), .0015) }; } };
}
// 9 · no soap
function s9({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-2, 5, 4] }), c = cam(34); counter(scene, 0); const sp = soap(), x = mark(false); scene.add(sp, x);
  return { scene, camera: c, update(t) { sp.rotation.y = -.35 + .4 * t; sp.scale.setScalar(.3 + .7 * easeOut(range(t, 0, .2))); x.position.set(0, .5, .45); x.scale.setScalar(1.25 * pop(t, .16)); x.visible = t > .16; x.quaternion.copy(c.quaternion);
    const s = shake(t, 1 + 3 * Math.exp(-((t - .3) ** 2) * 80)); place(c, [.15 + s[0], 1.0 + s[1], 2.7 - .2 * t], [0, .45, 0]); return { dof: dof(c, V(0, .5, .2), .001) }; } };
}
// 10 · fewer germs, then eat
function s10({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.6, sunDir: [-2, 5, 4] }), c = cam(34), R = rng(61); counter(scene, 0); const b = broccoli({ n: 300 }); scene.add(b);
  const G = Array.from({ length: 30 }, (_, i) => { const g = germ(.034), a = R() * 2.6 - 1.3, y = .58 + .5 * R(); g.p = [Math.sin(a) * .47, y, Math.cos(a) * .47]; g.stay = i % 10 === 4; g.o = R(); scene.add(g); return g; });
  return { scene, camera: c, update(t) { let n = 0; for (const g of G) { const q = g.stay ? 0 : easeIn(range(t, .25 + g.o * .8, .75 + g.o * .8)); g.position.set(g.p[0] * (1 + .9 * q), g.p[1] - 1.1 * q, g.p[2] + .2 * q); g.scale.setScalar(Math.max(.001, 1 - q)); g.rotation.z = Math.sin(t * 5 + g.o * 20) * .3 + q * 4; if (q < .5) n++; }
    b.rotation.y = .12 * Math.sin(t); const s = shake(t, .6); place(c, [.15 + s[0], 1.15 + s[1], 2.9 - .15 * t], [0, .6, 0]); return { dof: dof(c, V(0, .75, .4), .0015), label: [t > 1.4 ? 'FEWER' : 'RINSING…', t > 1.4 ? 'not zero' : ''] }; } };
}
function s11(a) { const e = eater(a), { m, c } = e; const q = mark(true); e.scene.add(q);
  return { scene: e.scene, camera: c, update(t) { const near = smooth(range(t, .05, .7)), chew = range(t, .8, 1.0); e.pose(t, near); m.face({ open: .65 * near * (1 - chew) + chew * .22 * Math.abs(Math.sin(t * 11)), worry: .4, blink: blinkAt(t, 1.5), look: [0, 0] });
    q.position.set(-.19, 1.72, .2); q.scale.setScalar(.15 * pop(t, .9)); q.visible = t > .9; const s = shake(t, .7); place(c, [.12 + s[0], 1.48 + s[1], 1.85 - .08 * t], [-.07, 1.41, 0]); return { dof: dof(c, V(-.08, 1.45, .2)) }; } };
}
export const SHOTS = [[0, 2.28, s1], [2.28, 4.70, s2], [4.70, 6.48, s3], [6.48, 8.30, s4], [8.30, 11.0, s5], [11.0, 13.32, s6], [13.32, 15.90, s7], [15.90, 17.32, s8], [17.32, 18.14, s9], [18.14, 20.7, s10], [20.7, 23, s11]].map(([start, end, build]) => ({ start, end, build }));
