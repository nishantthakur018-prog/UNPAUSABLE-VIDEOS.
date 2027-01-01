import * as THREE from 'three';
import { materials } from './materials.js';
import { rng } from './textures.js';
import { tube } from './hair.js';
import { V } from './anim.js';
const P = (c, r = .6, x = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: r, ...x });
const put = (g, geo, m, p = [0, 0, 0], s = [1, 1, 1]) => { const o = new THREE.Mesh(geo, m); o.position.set(...p); o.scale.set(...s); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
const S = (r, a = 24) => new THREE.SphereGeometry(r, a, Math.round(a * .75));
// one floret: a dome packed with little buds
export function floret(r, n = 320, seed = 3) {
  const g = new THREE.Group(), R = rng(seed), bud = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), P(0xffffff, .75, { sheen: .5, sheenColor: 0x9fd06a }), n), d = new THREE.Object3D(), c = new THREE.Color();
  put(g, S(r * .8), P(0x2f6b1f, .9), [0, 0, 0], [1, .72, 1]);
  for (let i = 0; i < n; i++) { const y = 1 - (i + .5) / n * 1.25, a = i * 2.39996, q = Math.sqrt(Math.max(0, 1 - y * y)), k = r * (.9 + .14 * R()); d.position.set(Math.cos(a) * q * k, y * k * .78, Math.sin(a) * q * k); d.scale.setScalar(r * (.085 + .05 * R())); d.rotation.set(R() * 3, R() * 3, R() * 3); d.updateMatrix(); bud.setMatrixAt(i, d.matrix); bud.setColorAt(i, c.setHSL(.27 + .04 * R(), .55 + .15 * R(), .16 + .12 * R())); }
  bud.castShadow = bud.receiveShadow = true; g.add(bud); return g;
}
// whole head, origin at the cut end of the stalk, about 1 unit tall
export function broccoli({ seed = 5, n = 300, leaves = false } = {}) {
  const g = new THREE.Group(), R = rng(seed), stem = P(0x8fbf55, .55, { sheen: .3 });
  put(g, new THREE.LatheGeometry([[0, 0], [.13, 0], [.14, .04], [.115, .2], [.125, .38], [.17, .52], [0, .54]].map(p => new THREE.Vector2(...p)), 36), stem);
  put(g, new THREE.CircleGeometry(.125, 32), P(0xd6e6a8, .8), [0, -.002, 0]).rotation.x = Math.PI / 2;
  const heads = [[0, .86, 0, .24]]; for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283 + .3; heads.push([Math.cos(a) * .27, .70 + .06 * R(), Math.sin(a) * .27, .185 + .025 * R()]); }
  heads.forEach(([x, y, z, r], i) => { g.add(tube([V(0, .36, 0), V(x * .4, .52, z * .4), V(x * .85, y - .09, z * .85)], .052, stem, 20, 10, true)); const f = floret(r, n, seed + i); f.position.set(x, y, z); f.rotation.set(z * .9, 0, -x * .9); g.add(f); });
  g.heads = heads; return g;
}
export function aphid(s = 1) {
  const g = new THREE.Group(), m = P(0xcfe27a, .4, { clearcoat: .5 }), k = P(0x1c2410, .5);
  put(g, S(.05), m, [0, 0, 0], [.8, .72, 1.2]); put(g, S(.03), m, [0, .004, .062]);
  for (const e of [-1, 1]) { put(g, S(.009, 12), k, [e * .019, .016, .082]); g.add(tube([V(e * .012, .02, .08), V(e * .04, .06, .1), V(e * .075, .05, .085)], .0035, k, 10, 5)); g.add(tube([V(e * .018, .01, -.04), V(e * .035, .035, -.075)], .006, m, 6, 6));
    g.legs = g.legs || []; for (const z of [.035, 0, -.035]) { const l = new THREE.Group(); l.position.set(e * .03, -.008, z); l.add(tube([V(0, 0, 0), V(e * .04, .012, z * .4), V(e * .065, -.045, z * .9)], .005, k, 10, 5)); g.add(l); g.legs.push(l); } }
  g.scale.setScalar(s); g.walk = t => g.legs.forEach((l, i) => l.rotation.y = .3 * Math.sin(t * 14 + i * 2.1)); return g;
}
export function germ(r = .03, col = 0xe8402f) {
  const g = new THREE.Group(), m = P(col, .35, { emissive: col, emissiveIntensity: .35 }), c = new THREE.CapsuleGeometry(r * .55, r * 1.1, 6, 14); put(g, c, m);
  for (let i = 0; i < 10; i++) { const a = i * 2.4, y = (i / 9 - .5) * r * 1.8; g.add(tube([V(Math.cos(a) * r * .5, y, Math.sin(a) * r * .5), V(Math.cos(a) * r * 1.15, y * 1.3, Math.sin(a) * r * 1.15)], r * .07, m, 4, 5)); }
  const e = P(0xffffff, .2), k = P(0x111111, .3); for (const s of [-1, 1]) { put(g, S(r * .2, 12), e, [s * r * .22, r * .25, r * .52]); put(g, S(r * .1, 10), k, [s * r * .2, r * .25, r * .7]); }
  return g;
}
// simple cartoon hand, palm down, fingers towards -z
export function hand(skin = 0xf0b592, sleeve = 0xf2b134, side = 1) {
  const g = new THREE.Group(), m = materials().skin.clone(); m.color.set(skin); m.bumpScale = .15;
  put(g, S(.1), m, [0, 0, 0], [.95, .42, 1.05]);
  for (let i = 0; i < 4; i++) { const x = (i - 1.5) * .047, L = i === 0 || i === 3 ? .085 : .105; g.add(tube([V(x, .005, -.06), V(x * 1.08, .0, -.07 - L * .6), V(x * 1.1, -.04, -.07 - L)], .024, m, 14, 10)); put(g, S(.024, 14), m, [x * 1.1, -.04, -.07 - L]); }
  g.add(tube([V(-side * .07, -.005, .01), V(-side * .125, -.03, -.05), V(-side * .125, -.055, -.1)], .028, m, 14, 10)); put(g, S(.028, 14), m, [-side * .125, -.055, -.1]);
  g.add(tube([V(0, 0, .05), V(0, .02, .22)], .062, m, 10, 16)); g.add(tube([V(0, .02, .2), V(0, .07, .62)], .082, P(sleeve, .8), 10, 18)); return g;
}
const water = (o = .45) => P(0x9fd8ff, .05, { transparent: true, opacity: o, clearcoat: 1, envMapIntensity: 1.6, depthWrite: false });
// running tap: the spout end is at the origin, water falls down by len
export function tap(len = 1) {
  const g = new THREE.Group(), st = materials().steelBright;
  g.add(tube([V(0, .02, 0), V(0, .18, -.02), V(0, .27, -.16), V(0, .22, -.34), V(0, -.5, -.38)], .055, st, 50, 20));
  put(g, new THREE.CylinderGeometry(.068, .068, .07, 28), st, [0, .02, 0]);
  const w = put(g, new THREE.CylinderGeometry(.036, .052, len, 20, 24, true), water(.55), [0, -len / 2 - .02, 0]); w.castShadow = false;
  const R = rng(8), D = []; for (let i = 0; i < 70; i++) { const d = put(g, S(.008 + .009 * R(), 10), water(.8)); d.castShadow = false; D.push([d, R(), R() * 6.283, .04 + .06 * R()]); }
  const base = w.geometry.attributes.position.array.slice();
  g.flow = (t, hit = len) => { const p = w.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const y = base[i * 3 + 1], k = 1 + .13 * Math.sin(y * 31 + t * 26) + .07 * Math.sin(y * 57 + t * 41); p.setXYZ(i, base[i * 3] * k, y, base[i * 3 + 2] * k); } p.needsUpdate = true;
    for (const [d, o, a, r] of D) { const q = (o + t * 2.4) % 1; d.position.set(Math.cos(a) * (.05 + r * q * 3), -hit + .22 * Math.sin(Math.PI * q) * (.4 + o) - .1 * q, Math.sin(a) * (.05 + r * q * 3)); d.scale.setScalar(1.2 - q); } };
  return g;
}
export function bowl() {
  const g = new THREE.Group(), glass = P(0xeaf6ff, .04, { transparent: true, opacity: .26, clearcoat: 1, side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 2 });
  const b = put(g, new THREE.LatheGeometry([[0, 0], [.34, 0], [.52, .1], [.66, .34], [.72, .6], [.75, .61]].map(p => new THREE.Vector2(...p)), 72), glass); b.castShadow = false;
  put(g, new THREE.TorusGeometry(.735, .018, 12, 90), P(0xffffff, .1, { clearcoat: 1 }), [0, .61, 0]).rotation.x = Math.PI / 2;
  const w = put(g, new THREE.CircleGeometry(.68, 72), water(.34), [0, .48, 0]); w.rotation.x = -Math.PI / 2; w.castShadow = false;
  const base = w.geometry.attributes.position.array.slice(); g.ripple = (t, a = 1) => { const p = w.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = base[i * 3], y = base[i * 3 + 1]; p.setZ(i, .02 * a * Math.sin(Math.hypot(x, y) * 22 - t * 9) * Math.min(1, Math.hypot(x, y) * 3)); } p.needsUpdate = true; w.geometry.computeVertexNormals(); };
  return g;
}
export function soap() {
  const g = new THREE.Group(), body = P(0xff7ab0, .25, { clearcoat: 1 }), w = P(0xffffff, .4);
  put(g, new THREE.LatheGeometry([[0, 0], [.22, 0], [.25, .05], [.25, .55], [.2, .66], [.08, .72], [.08, .8], [0, .8]].map(p => new THREE.Vector2(...p)), 48), body);
  put(g, new THREE.CylinderGeometry(.253, .253, .26, 48, 1, true), w, [0, .31, 0]); put(g, new THREE.CylinderGeometry(.035, .035, .14, 20), w, [0, .87, 0]); put(g, new THREE.BoxGeometry(.22, .06, .09), w, [.06, .95, 0]);
  return g;
}
export function mark(ok) { // big 3D tick or cross
  const g = new THREE.Group(), m = new THREE.MeshBasicMaterial({ color: ok ? 0x24c25e : 0xff3b2a, toneMapped: false });
  const bar = (a, b) => g.add(tube([V(...a, 0), V((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0), V(...b, 0)], .055, m, 8, 14));
  if (ok) { bar([-.3, 0], [-.08, -.24]); bar([-.08, -.24], [.34, .22]); } else { bar([-.28, -.28], [.28, .28]); bar([-.28, .28], [.28, -.28]); }
  g.traverse(o => { if (o.isMesh) o.castShadow = false; }); return g;
}
