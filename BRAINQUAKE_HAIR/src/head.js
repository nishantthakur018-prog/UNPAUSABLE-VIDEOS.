import * as THREE from 'three';
import { materials } from './materials.js';
const sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
// a friendly cartoon head: one smooth skull, big eyes, small nose, a mouth that can shout or smile
export function newHead(h, { skin, brow, hair, female }) {
  const G = new THREE.Group(), M = materials(), Sk = M.skin.clone(); Sk.color.set(skin); Sk.bumpScale = .15; Sk.roughness = .5; const H = h.j.head; H.children.forEach(c => c.visible = false); H.add(G);
  const add = (g, m, p, s = [1, 1, 1], par = G) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.scale.set(...s); o.castShadow = o.receiveShadow = true; par.add(o); return o; }, S = (r, a = 40) => new THREE.SphereGeometry(r, a, Math.round(a * .75));
  const shape = (x, y, z, k = 1) => { const lo = sm(.02, -.95, y), w = 1 - .27 * lo; return [x * .095 * w * k, .1 + y * (y > 0 ? .119 : .136) * k, -.006 + z * .111 * (1 - .12 * lo) * k + .012 * lo * (z > 0 ? 1 : 0) + (z > 0 ? .004 * sm(.3, -.3, y) : 0)]; };
  const sk = new THREE.SphereGeometry(1, 72, 56), p = sk.attributes.position; for (let i = 0; i < p.count; i++) p.setXYZ(i, ...shape(p.getX(i), p.getY(i), p.getZ(i))); sk.computeVertexNormals(); add(sk, Sk, [0, 0, 0]);
  // hair base: covers the scalp up to the hairline, so no skin shows between strands
  const hg = new THREE.SphereGeometry(1, 96, 64), q = hg.attributes.position; for (let i = 0; i < q.count; i++) { const x = q.getX(i), y = q.getY(i), z = q.getZ(i), a = Math.abs(Math.atan2(x, z)), th = Math.acos(Math.min(1, Math.max(-1, y))), line = a < .95 ? .80 : a < 1.75 ? .80 + (a - .95) / .8 * .65 : 1.95; q.setXYZ(i, ...shape(x, y, z, 1.018 - .045 * sm(line - .10, line + .03, th))); } hg.computeVertexNormals(); add(hg, new THREE.MeshStandardMaterial({ color: new THREE.Color(hair).multiplyScalar(.62), roughness: .8 }), [0, 0, 0]);
  const lipM = new THREE.MeshStandardMaterial({ color: new THREE.Color(skin).multiply(new THREE.Color(female ? 0xd8606a : 0xc97a70)), roughness: .4 }), dark = new THREE.MeshStandardMaterial({ color: 0x4a1216, roughness: .8 }), wh = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .12, clearcoat: 1 }), ir = new THREE.MeshPhysicalMaterial({ color: female ? 0x2f7d5b : 0x5a3a1c, roughness: .15, clearcoat: 1 }), bk = new THREE.MeshBasicMaterial({ color: 0x080808 }), sp = new THREE.MeshBasicMaterial({ color: 0xffffff }), bw = new THREE.MeshStandardMaterial({ color: brow, roughness: .9 });
  add(S(.0165), Sk, [0, .066, .116], [1.05, .95, 1]); add(S(.011), Sk, [0, .082, .109], [.8, 1.7, .9]);
  const E = [];
  for (const s of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(s * .0375, .103, .083); e.rotation.y = s * .22; G.add(e); add(S(.0255), wh, [0, 0, 0], [1, 1.16, .72], e);
    const pu = new THREE.Group(); e.add(pu); add(S(.0135, 32), ir, [0, 0, .0155], [1, 1, .42], pu); add(S(.0078, 24), bk, [0, 0, .0200], [1, 1, .35], pu); add(S(.0030, 12), sp, [.005, .006, .0222], [1, 1, .4], pu);
    const lid = new THREE.Mesh(new THREE.SphereGeometry(.0272, 40, 20, 0, 6.2832, 0, 1.45), Sk); lid.scale.set(1, 1.14, .76); e.add(lid);
    if (female) for (let i = 0; i < 4; i++) { const l = add(new THREE.ConeGeometry(.0016, .012, 6), bk, [s * (.008 + i * .0055), .0245 - i * .0035, .014 - i * .002], [1, 1, 1], lid); l.rotation.set(.9, 0, -s * (.3 + i * .25)); }
    const b = add(new THREE.CapsuleGeometry(female ? .0036 : .0052, .034, 6, 12), bw, [s * .039, .15, .096], [1, 1, .6]); E.push({ s, pu, lid, b });
    add(S(.024), Sk, [s * .094, .088, -.008], [.38, 1.1, .75]); add(S(.014), lipM, [s * .0995, .088, -.002], [.3, 1, .7]);
  }
  const mo = new THREE.Group(); mo.position.set(0, .028, .1015); G.add(mo); const hole = add(S(.02), dark, [0, 0, 0], [1, 1, .35], mo), te = add(S(.0165), M.teeth, [0, .006, .0015], [1, .3, .36], mo), to = add(S(.012), new THREE.MeshStandardMaterial({ color: 0xd9525a, roughness: .5 }), [0, -.01, .002], [1.1, .5, .36], mo), ring = add(new THREE.TorusGeometry(.0205, .0034, 12, 48), lipM, [0, 0, .001], [1, 1, .8], mo);
  const smile = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[-.024, .006, -.006], [-.012, -.003, .002], [0, -.006, .0045], [.012, -.003, .002], [.024, .006, -.006]].map(v => new THREE.Vector3(...v))), 24, .0028, 8), lipM); mo.add(smile);
  // open 0..1 · worry 0..1 · blink 0..1 · look [x,y]
  h.face = ({ open = 0, worry = 0, blink = 0, look = [0, 0], wide = 1 } = {}) => {
    const on = open > .06; hole.visible = te.visible = to.visible = ring.visible = on; smile.visible = !on; const w = (.62 + .35 * open) * wide, y = .12 + 1.05 * open; hole.scale.set(w, y, .35); ring.scale.set(w, y, .8); te.scale.set(w * .85, .22 + .2 * open, .36); te.position.y = .0175 * y - .003; to.scale.set(w * 1.05, .3 + .4 * open, .36); to.position.y = -.0125 * y; mo.position.y = .028 - .012 * open;
    for (const e of E) { e.pu.rotation.set(-look[1] * .5, look[0] * .5 - e.s * .16, 0); e.pu.scale.set(1 - .22 * worry, 1 - .22 * worry, 1); e.lid.rotation.x = -.62 - .35 * worry + 1.45 * blink; e.b.rotation.z = Math.PI / 2 + e.s * (.10 - .42 * worry); e.b.position.y = .148 + .012 * worry; e.b.rotation.y = e.s * .45; e.b.position.z = .087 - .004 * worry; }
  };
  h.setMouth = v => h.face({ open: v }); h.face(); G.scale.setScalar(1.0); H.scale.setScalar(1.22); return G;
}
export const blinkAt = (t, ...q) => Math.max(0, ...q.map(a => 1 - Math.abs(t - a) / .08));
