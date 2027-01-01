import * as THREE from 'three';
import { rng } from './textures.js';
import { torsoShell, makeHuman } from './human.js';
import { materials } from './materials.js';
import { newHead } from './head.js';
import { V, lerp, smooth, clamp } from './anim.js';

const HC = [0, 0.1, -0.006], HR = [0.095, 0.119, 0.111], TH1 = 1.95;
function onHead(th, ph, k, o) { const s = Math.sin(th); return o.set(HC[0] + HR[0] * k * s * Math.sin(ph), HC[1] + HR[1] * k * Math.cos(th), HC[2] + HR[2] * k * s * Math.cos(ph)); }

// strands rooted on the head; they run over the scalp, then join a tress that follows a path of world points
export class Hair {
  constructor({ n = 460, seg = 44, color = 0x4a2a16, seed = 5, rad = 0.0038, width = 1, wave = 1 } = {}) {
    Object.assign(this, { n, seg, width, wave }); const R = rng(seed); this.S = [];
    while (this.S.length < n) {
      const th = Math.acos(1 - R() * 1.32), ph = (R() * 2 - 1) * Math.PI, a = Math.abs(ph);
      const line = a < 0.95 ? 0.80 : a < 1.75 ? lerp(0.80, 1.45, (a - 0.95) / 0.8) : 1.9;       // the hairline
      if (th > line) continue;
      const sg = ph === 0 ? 1 : Math.sign(ph), pe = sg * Math.max(a, 1.95 + R() * 0.5);
      this.S.push({ th, ph, pe, lay: 1.0 + R() * 0.075, u: clamp(Math.sin(pe) * 0.75 + (R() - .5) * .7, -1, 1), v: R() * 2 - 1, len: 0.80 + 0.2 * R() ** .5, p: R() * 6.28, f: 5 + R() * 5, r: rad * (0.75 + R() * .5) });
    }
    const vc = n * (seg + 1) * 3, pos = new Float32Array(vc * 3), nor = new Float32Array(vc * 3), col = new Float32Array(vc * 3), idx = [];
    const c0 = new THREE.Color(color), c = new THREE.Color();
    for (let i = 0; i < n; i++) {
      const k = 0.62 + R() * 0.75; c.copy(c0).multiplyScalar(k);
      for (let j = 0; j <= seg; j++) for (let q = 0; q < 3; q++) { const o = ((i * (seg + 1) + j) * 3 + q); const tip = 1 + .10 * (j / seg); col[o * 3] = c.r * tip; col[o * 3 + 1] = c.g * tip; col[o * 3 + 2] = c.b * tip; if (j < seg) { const a = o, b = (i * (seg + 1) + j) * 3 + (q + 1) % 3; idx.push(a, b, a + 3, b, b + 3, a + 3); } }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setIndex(idx);
    this.mesh = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .42, sheen: .5, sheenColor: new THREE.Color(0xffd9b0), sheenRoughness: .4, side: THREE.DoubleSide }));
    this.mesh.frustumCulled = false; this.mesh.castShadow = this.mesh.receiveShadow = true;
  }
  // head: Object3D of the head; path: world points from the nape on; side: world vector across the tress
  set(head, L, path, side, { t = 0, sway = 0, wid } = {}) {
    head.updateWorldMatrix(true, false); const M = head.matrixWorld, { seg } = this, P = this.mesh.geometry.attributes.position.array, N = this.mesh.geometry.attributes.normal.array;
    const cum = [0]; for (let i = 1; i < path.length; i++) cum.push(cum[i - 1] + path[i].distanceTo(path[i - 1]));
    const A = V(0, 0, 0), T = V(0, 0, 0), E = V(0, 0, 0), D = V(0, 0, 0), B = V(0, 0, 0), C = V(0, 0, 0), pts = Array.from({ length: seg + 1 }, () => V(0, 0, 0));
    const sd = side.clone().normalize(), down = V(0, -1, 0), wf = wid || (d => 0.135 - 0.045 * smooth(d / .5) + .03 * smooth((d - 1.4) / .6));
    let o = 0;
    for (const s of this.S) {
      const La = 0.108 * (TH1 - s.th), len = L * s.len;
      onHead(TH1, s.pe, s.lay, E).applyMatrix4(M);
      let ci = 0;
      for (let j = 0; j <= seg; j++) {
        const q = len * (j / seg), p = pts[j];
        if (q <= La) { const k = q / La, th = lerp(s.th, TH1, k); onHead(th, lerp(s.ph, s.pe, smooth(k)), 1 + (s.lay - 1) * smooth(q / .02), p).applyMatrix4(M); continue; }
        const d = q - La; while (ci < cum.length - 2 && cum[ci + 1] < d) ci++;
        const k = (d - cum[ci]) / (cum[ci + 1] - cum[ci]); T.lerpVectors(path[ci], path[ci + 1], k); D.subVectors(path[ci + 1], path[ci]).normalize(); C.crossVectors(D, sd).normalize();
        const w = wf(d) * this.width, w2 = .012 * this.wave * smooth(d / .3);
        T.addScaledVector(sd, s.u * w + Math.sin(d * s.f + s.p) * w2 + Math.sin(d * 3.1 + t * 2.2) * sway * smooth(d / .5) * .05).addScaledVector(C, s.v * .024 * (1 + .3 * this.width) + Math.cos(d * s.f * .8 + s.p) * w2 * .5);
        A.copy(E).addScaledVector(down, d * .92); p.lerpVectors(A, T, smooth(d / .24)); if (p.y < .006 + s.r) p.y = .006 + s.r + .012 * Math.abs(s.v);
      }
      B.set(0, 0, 0);
      for (let j = 0; j <= seg; j++) {
        D.subVectors(pts[Math.min(seg, j + 1)], pts[Math.max(0, j - 1)]).normalize(); if (j === 0) B.set(D.y, D.z, D.x); B.addScaledVector(D, -B.dot(D)).normalize(); C.crossVectors(D, B);
        const r = s.r * (j > seg - 6 ? .25 + .75 * (seg - j) / 6 : 1);
        for (let a = 0; a < 3; a++) { const c = Math.cos(a * 2.0944), q = Math.sin(a * 2.0944), nx = B.x * c + C.x * q, ny = B.y * c + C.y * q, nz = B.z * c + C.z * q; P[o] = pts[j].x + nx * r; P[o + 1] = pts[j].y + ny * r; P[o + 2] = pts[j].z + nz * r; N[o] = nx; N[o + 1] = ny; N[o + 2] = nz; o += 3; }
      }
    }
    this.mesh.geometry.attributes.position.needsUpdate = this.mesh.geometry.attributes.normal.needsUpdate = true;
  }
}

// smooth list of world points from a few control points
export function pathOf(ctrl, n = 70) { return new THREE.CatmullRomCurve3(ctrl, false, 'centripetal').getSpacedPoints(n); }

const mk = (c, r = .85, x = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: r, sheen: .4, sheenRoughness: .6, bumpMap: materials().cloth.bumpMap, bumpScale: .35, ...x });
// an everyday person: t-shirt, jeans, trainers
export function person({ shirt = 0xf2b134, jeans = 0x22405f, shoe = 0xf4f4f2, skin = 0xf0b592, brow = 0x3a2618, hair = 0x5a3118, female = false } = {}) {
  const h = makeHuman('none'), M = materials(), S = mk(shirt), J = mk(jeans, .9), K = new THREE.MeshPhysicalMaterial({ color: shoe, roughness: .5, clearcoat: .3 }), Sk = M.skin.clone(), Bw = new THREE.MeshStandardMaterial({ color: brow, roughness: .9 }); Sk.color.set(skin);
  const under = (o, j) => { while (o) { if (o === j) return true; o = o.parent; } return false; }, legs = [h.j.lHip, h.j.rHip];
  h.cap = [];
  h.root.traverse(o => {
    if (!o.isMesh) return; const leg = legs.some(l => under(o, l));
    if (o.material === M.beard || (o.material.transparent && o.material.opacity < .3)) { o.visible = false; return; }
    if (o.material === M.hair) { if (o.geometry.type === 'CapsuleGeometry') o.material = Bw; else { o.material = Bw; h.cap.push(o); } return; }
    if (o.material === M.cloth) { const el = under(o, h.j.lEl) || under(o, h.j.rEl); o.material = leg ? J : el ? Sk : S; return; }
    if (o.material === M.skin) { const an = under(o, h.j.lAn) || under(o, h.j.rAn); o.material = an ? K : Sk; if (an && o.geometry.type === 'SphereGeometry' && o.geometry.parameters.radius < .02) o.visible = false; }
  });
  const slv = [[0, .070], [.03, .066], [.055, .047], [.068, .015], [.070, -.03], [.0715, -.10], [.076, -.175]].map(q => new THREE.Vector2(...q)); S.side = THREE.DoubleSide;
  for (const k of ['l', 'r']) { const s = k === 'l' ? 1 : -1, sl = new THREE.Mesh(new THREE.LatheGeometry(slv, 36), S); h.j[k + 'Sh'].add(sl); const so = new THREE.Mesh(new THREE.CapsuleGeometry(.05, .13, 6, 20), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .6 })); so.rotation.x = Math.PI / 2; so.scale.set(1, 1, .3); so.position.set(0, -.066, .052); h.j[k + 'An'].add(so); }
  const hem = new THREE.Mesh(torsoShell(-.24, .2, y => .020 + .03 * Math.max(0, .05 - y)), S); h.j.spine.add(hem);
  if (female) { h.root.scale.setScalar(.95); h.j.chest.scale.set(.9, 1, .95); }
  h.root.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  newHead(h, { skin, brow, hair, female });
  return h;
}
// blank expression helpers: brows and lids live on the head group; setMouth drives surprise
export const STAND = { lSh: [0.05, 0, 0.14], rSh: [0.05, 0, -0.14], lEl: [-0.22, 0, 0], rEl: [-0.22, 0, 0], lHip: [0, 0, 0.05], rHip: [0, 0, -0.05], lAn: [0, 0, -0.05], rAn: [0, 0, 0.05] };
export function walkPose(p) { const s = Math.sin(p), c = Math.cos(p); return { drop: -.018 + .014 * Math.cos(2 * p), pelvis: [0, .09 * s, 0], spine: [.05, -.07 * s, 0], chest: [.03, -.09 * s, 0], lHip: [-.10 - .27 * s, 0, .03], rHip: [-.10 + .27 * s, 0, -.03], lKn: [.12 + .55 * Math.max(0, c) ** 1.3, 0, 0], rKn: [.12 + .55 * Math.max(0, -c) ** 1.3, 0, 0], lAn: [.1 * s, 0, 0], rAn: [-.1 * s, 0, 0], lSh: [.42 * s, 0, .13], rSh: [-.42 * s, 0, -.13], lEl: [-.35 - .15 * Math.max(0, -s), 0, 0], rEl: [-.35 - .15 * Math.max(0, s), 0, 0] }; }

export function scissors() {
  const g = new THREE.Group(), M = materials(), red = new THREE.MeshPhysicalMaterial({ color: 0xe23b2e, roughness: .3, clearcoat: 1 }); g.h = [];
  for (const s of [1, -1]) {
    const b = new THREE.Group(), sh = new THREE.Shape(); sh.moveTo(-.010 * s, -.02); sh.lineTo(.016 * s, 0); sh.lineTo(.017 * s, .05); sh.quadraticCurveTo(.012 * s, .17, 0, .2); sh.lineTo(-.003 * s, .05); sh.lineTo(-.010 * s, -.02);
    const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: .004, bevelEnabled: true, bevelSize: .0012, bevelThickness: .0012, bevelSegments: 2 }), M.steelBright.clone()); m.material.side = THREE.DoubleSide; m.material.roughness = .3; m.position.z = s * .003; b.add(m);
    const st = new THREE.Mesh(new THREE.CapsuleGeometry(.008, .07, 6, 14), red); st.position.set(-.012 * s, -.055, s * .003); st.rotation.z = -.25 * s; b.add(st);
    const r = new THREE.Mesh(new THREE.TorusGeometry(.03, .0085, 14, 40), red); r.scale.y = 1.25; r.position.set(-.032 * s, -.125, s * .003); b.add(r); g.add(b); g.h.push([b, s]);
  }
  const pin = new THREE.Mesh(new THREE.CylinderGeometry(.007, .007, .018, 20), M.steelDark); pin.rotation.x = Math.PI / 2; g.add(pin);
  g.open = a => g.h.forEach(([b, s]) => { b.rotation.z = -s * a; }); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); g.open(.3); return g;
}

// a clock face drawn in a shader: p = 0..1 of time used
export function face(r = .1) {
  const m = new THREE.ShaderMaterial({ transparent: true, toneMapped: false, uniforms: { p: { value: 0 }, c: { value: new THREE.Color(0x24c25e) }, a: { value: 1 } }, vertexShader: 'varying vec2 u; void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec2 u; uniform float p,a; uniform vec3 c; float S(float e,float d){float w=fwidth(d);return 1.-smoothstep(e-w,e+w,d);}
    void main(){ float r=length(u), an=atan(u.x,u.y)/6.28318; if(an<0.)an+=1.; float disc=S(.97,r); vec3 k=mix(vec3(.98),vec3(.86,.88,.9),smoothstep(.2,1.,r));
      float w=fwidth(an)+.002; float sec=1.-smoothstep(p-w,p+w,an); if(p<=.001)sec=0.; k=mix(k,c,sec*S(.80,r)*.92); float q=abs(fract(u.x>9.?0.:atan(u.x,u.y)/6.28318*12.+.5)-.5)/12.*6.28318*r; k=mix(k,vec3(.12),S(.018,q)*step(.80,r)*step(r,.93));
      float ta=p*6.28318; vec2 d=vec2(sin(ta),cos(ta)); float hd=max(abs(u.x*d.y-u.y*d.x),max(-dot(u,d)-.12,dot(u,d)-.76)); k=mix(k,vec3(.08),S(.035,hd)); k=mix(k,vec3(.08),S(.09,r)); k=mix(k,vec3(.10,.12,.16),smoothstep(.90,.92,r)*disc);
      gl_FragColor=vec4(k,disc*a);
 #include <colorspace_fragment>\n }` });
  const f = new THREE.Mesh(new THREE.PlaneGeometry(2 * r, 2 * r), m); f.p = (v, col) => { m.uniforms.p.value = v; if (col != null) m.uniforms.c.value.set(col); }; f.mat = m; return f;
}
export function stopwatch(r = .16) {
  const g = new THREE.Group(), M = materials(), sil = M.steelBright; const b = new THREE.Mesh(new THREE.CylinderGeometry(r * 1.14, r * 1.14, r * .34, 64), sil); b.rotation.x = Math.PI / 2; g.add(b);
  const t = new THREE.Mesh(new THREE.TorusGeometry(r * 1.1, r * .085, 16, 64), sil); t.position.z = r * .17; g.add(t);
  const f = face(r); f.position.z = r * .2; g.add(f); g.face = f; const c = new THREE.Mesh(new THREE.CylinderGeometry(r * .16, r * .16, r * .26, 24), sil); c.position.y = r * 1.32; g.add(c); g.btn = c;
  const n = new THREE.Mesh(new THREE.CylinderGeometry(r * .09, r * .09, r * .2, 20), sil); n.position.y = r * 1.18; g.add(n); g.traverse(o => { if (o.isMesh && o !== f) o.castShadow = true; }); return g;
}

export function tube(pts, r, mat, seg = 60, rs = 12, taper = false) {
  const c = new THREE.CatmullRomCurve3(pts), g = new THREE.TubeGeometry(c, seg, r, rs), m = new THREE.Mesh(g, mat);
  if (taper) { const p = g.attributes.position, q = c.getPointAt.bind(c), v = V(0, 0, 0); for (let i = 0; i <= seg; i++) { const o = q(i / seg), k = Math.min(1, Math.sqrt((1 - i / seg) * 6) + .02); for (let j = 0; j <= rs; j++) { const n = i * (rs + 1) + j; v.fromBufferAttribute(p, n).sub(o).multiplyScalar(k).add(o); p.setXYZ(n, v.x, v.y, v.z); } } }
  m.castShadow = m.receiveShadow = true; return m;
}

export function car(color = 0xd8392b) {
  const g = new THREE.Group(), pt = new THREE.MeshPhysicalMaterial({ color, roughness: .28, clearcoat: 1, clearcoatRoughness: .08, metalness: .15 }), gl = new THREE.MeshPhysicalMaterial({ color: 0x141c26, roughness: .08, clearcoat: 1 }), bk = new THREE.MeshStandardMaterial({ color: 0x17181a, roughness: .85 }), M = materials();
  // side profile, x along the car (4.5 m), extruded across
  const ex = (P, w, mat, bev, y = 0) => { const s = new THREE.Shape(); s.moveTo(...P[0]); for (const p of P.slice(1)) p.length === 2 ? s.lineTo(...p) : s.quadraticCurveTo(...p); const e = new THREE.ExtrudeGeometry(s, { depth: w - 2 * bev, bevelEnabled: true, bevelSize: bev, bevelThickness: bev, bevelSegments: 8, curveSegments: 20 }); e.translate(0, y, -(w - 2 * bev) / 2); const m = new THREE.Mesh(e, mat); g.add(m); return m; };
  ex([[-2.13, .34], [-2.15, .72, ], [-2.12, .86, -1.95, .88], [-1.2, .92], [1.15, .92], [1.85, .84, 2.08, .72], [2.16, .6, 2.14, .34], [-2.13, .34]], 1.78, pt, .10);
  ex([[-1.72, .92], [-1.35, 1.36, -1.0, 1.38], [.05, 1.38], [.35, 1.36, .98, .92], [-1.72, .92]], 1.50, gl, .08);
  ex([[-1.18, 1.36], [-1.0, 1.43, -.8, 1.43], [-.05, 1.43], [.1, 1.42, .22, 1.35], [-1.18, 1.36]], 1.40, pt, .05);
  for (const x of [-1.35, 1.35]) for (const z of [-.82, .82]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(.33, .33, .22, 40), bk); w.rotation.x = Math.PI / 2; w.position.set(x, .33, z); g.add(w); const r = new THREE.Mesh(new THREE.CylinderGeometry(.2, .2, .235, 10), M.steelBright); r.rotation.x = Math.PI / 2; r.position.copy(w.position); g.add(r); }
  for (const z of [-.62, .62]) { const l = new THREE.Mesh(new THREE.SphereGeometry(.13, 24, 16), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .1, emissive: 0xfff2d0, emissiveIntensity: .5 })); l.scale.set(.6, .6, 1.4); l.position.set(2.14, .68, z); g.add(l); const q = new THREE.Mesh(new THREE.BoxGeometry(.05, .12, .34), new THREE.MeshStandardMaterial({ color: 0xb00f0f, emissive: 0x700000 })); q.position.set(-2.24, .72, z); g.add(q); }
  g.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); return g;
}
