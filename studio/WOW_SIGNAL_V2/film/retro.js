// 1970s science-fiction magazine, made of cut paper: inks, lettering, backlit card, props, camera and print. Every picture is a pure function of time.
import * as X from './vox.js'; export * from './vox.js';
import { SVGLoader } from './three/SVGLoader.js';
const { THREE, W, H, V3, RAD, clamp, lerp, smooth, hash, rng, stepOf, onTwos, jitter, canvas, renderer, texture, lamp, paperMat, FIBRE_UNITS } = X;
export const C = { cream: '#f6e8c6', card: '#e9d5aa', ink: '#1b1412', teal: '#12595c', deep: '#0b3540', night: '#0b2033', aqua: '#2f9a94', mint: '#93cbb0', orange: '#ee6a28', rust: '#b23d1c', red: '#d92a1c', must: '#f4b32c', sand: '#e0b878', brown: '#552a1b', plum: '#3b1a3a', pink: '#ea9a82', skin: '#e9a878', green: '#5d7f3b', dgreen: '#27473a' };
export const GL = await (await fetch('../assets/glyphs.json')).json();
export const out = x => 1 - (1 - clamp(x)) ** 3, inn = x => clamp(x) ** 3, io = x => { x = clamp(x); return x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2; }, back = (x, k = 1.7) => { x = clamp(x) - 1; return x * x * ((k + 1) * x + k) + 1; };
export const pr = (t, a, d) => clamp((t - a) / d);

// ------------------------------------------------------------------ the set being built: scene, lamp, light behind the card
export let G = null;
export function stage({ key = [-.7, .95, 1.3], int = 2.9, col = 0xfff0dc, size = .3, span = 11, fill = .75, sky = 0xfff2dc, ground = 0x8a6a58, bg = C.night, at = [0, 0, 0], map = 2048 } = {}) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(bg);
  G = { scene, key: lamp(scene, { dir: key, color: col, intensity: int, size, span, at, map }), u: { uGP: { value: new V3(0, 0, -5) }, uGC: { value: new THREE.Color(0, 0, 0) }, uGR: { value: 6 } } };
  G.hemi = new THREE.HemisphereLight(sky, ground, fill); scene.add(G.hemi); return G;
}
/** light(x, y, z, color, power, radius): the bulb behind the card */
export const light = (x, y, z, c, p, r) => { G.u.uGP.value.set(x, y, z); G.u.uGC.value.set(c).multiplyScalar(p); G.u.uGR.value = r; };
function glowMat(m, tr) {
  const u = G.u; m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.uniforms.uTr = { value: tr };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; uniform vec3 uGP,uGC; uniform float uGR,uTr;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n{ vec2 d=vWP.xy-uGP.xy; totalEmissiveRadiance+=(diffuseColor.rgb*.8+.2*uGC*.3)*uGC*uTr*exp(-dot(d,d)/(uGR*uGR)); }'); };
  m.customProgramCacheKey = () => 'glow'; return m;
}
// ------------------------------------------------------------------ shapes: outlines are point lists, so everything has a slightly uneven scissor edge
const V2 = (x, y) => new THREE.Vector2(x, y);
export const wob = (pts, a = .02, seed = 1) => pts.map(([x, y], i) => [x + (hash(seed * 31 + i) - .5) * a, y + (hash(seed * 57 + i) - .5) * a]);
export const shape = (pts, holes = []) => { const s = new THREE.Shape(pts.map(p => V2(...p))); s.holes = holes.map(h => new THREE.Path(h.map(p => V2(...p)))); return s; };
export const disc = (r, n = 0, seed = 1, cx = 0, cy = 0, a = .012) => { n = n || Math.max(24, Math.min(150, Math.round(34 + r * 24))); return Array.from({ length: n }, (_, i) => { const u = i / n * 6.28319, q = r * (1 + (hash(seed * 7 + i) - .5) * a); return [cx + Math.cos(u) * q, cy + Math.sin(u) * q]; }); };
export const arc = (r, a, b, n = 40, cx = 0, cy = 0) => Array.from({ length: n + 1 }, (_, i) => { const u = (a + (b - a) * i / n) * RAD; return [cx + Math.cos(u) * r, cy + Math.sin(u) * r]; });
export const rect = (w, h, x = 0, y = 0, s = 1) => wob([[x - w / 2, y - h / 2], [x + w / 2, y - h / 2], [x + w / 2, y + h / 2], [x - w / 2, y + h / 2]], .03, s);
export const rrect = (w, h, r, x = 0, y = 0) => [...arc(r, 180, 270, 6, x - w / 2 + r, y - h / 2 + r), ...arc(r, 270, 360, 6, x + w / 2 - r, y - h / 2 + r), ...arc(r, 0, 90, 6, x + w / 2 - r, y + h / 2 - r), ...arc(r, 90, 180, 6, x - w / 2 + r, y + h / 2 - r)];
export const ringS = (r1, r2, s = 1, a = 0, b = 360) => b - a >= 360 ? shape(disc(r1, 0, s), [disc(r2, 0, s + 3).reverse()]) : shape([...arc(r1, a, b), ...arc(r2, b, a)]);
/** hill(w, h(x), depth): ground line from a height function */
export const hill = (w, f, down = 6, n = 60, s = 1) => { const p = wob(Array.from({ length: n + 1 }, (_, i) => { const x = (i / n - .5) * w; return [x, f(x)]; }), .03, s); return shape([[-w / 2, -down], [w / 2, -down], ...p.reverse()]); };
export const ridge = (s, a = 1, k = .35) => x => a * (Math.sin(x * k + s) * .5 + Math.sin(x * k * 2.3 + s * 3) * .25 + (hash(Math.round(x * 2.2) + s * 91) - .5) * .18);
/** cloud(w, bumps, seed): scalloped cloud bank */
export const cloud = (w, n, seed, amp = 1, down = 6) => { const r = rng(seed), p = []; let x = -w / 2; const step = w / n; for (let i = 0; i < n; i++) { const q = step * (.52 + r() * .25), cy = (r() - .4) * amp; p.push(...arc(q, 172, 8, 12, x + step / 2, cy)); x += step; } return shape([[-w / 2 - 1, -down], [w / 2 + 1, -down], ...p.reverse()]); };
export const star = (r, k = .42, n = 5, seed = 1) => Array.from({ length: n * 2 }, (_, i) => { const a = i / n / 2 * 6.28319 + 1.5708, q = i % 2 ? r * k : r; return [Math.cos(a) * q, Math.sin(a) * q]; });
/** svg(d, k, ox, oy): shapes from a path string; y runs down in the drawing */
const ldr = new SVGLoader();
export function svg(d, k = .01, ox = 0, oy = 0) { const P = ldr.parse(`<svg xmlns="http://www.w3.org/2000/svg"><path d="${d}"/></svg>`).paths, o = []; for (const p of P) for (const s of SVGLoader.createShapes(p)) { const f = q => q.map(v => [(v.x - ox) * k, -(v.y - oy) * k]); const e = s.extractPoints(9); o.push(shape(f(e.shape), e.holes.map(f))); } return o; }

// ------------------------------------------------------------------ paper(shapes, {...}): cut card with real thickness
export function paper(sh, { color = C.cream, edge = null, th = .05, tr = .25, tex = null, box = null, z = 0, x = 0, y = 0, rot = 0, rough = .5, cast = true, glow = 0, parent = null, spin = 0 } = {}) {
  sh = Array.isArray(sh) && !(sh[0] instanceof THREE.Shape) ? shape(sh) : sh;
  const g = new THREE.ExtrudeGeometry(sh, { depth: th, bevelEnabled: false, curveSegments: 10 }), p = g.attributes.position, uv = new Float32Array(p.count * 2), u1 = new Float32Array(p.count * 2), o = hash(p.count) * 7;
  if (tex && !box) { g.computeBoundingBox(); const b = g.boundingBox; box = [b.min.x, b.min.y, b.max.x, b.max.y]; }
  for (let i = 0; i < p.count; i++) { const a = p.getX(i), b = p.getY(i); u1[i * 2] = a / FIBRE_UNITS + o; u1[i * 2 + 1] = b / FIBRE_UNITS + o; if (box) { uv[i * 2] = (a - box[0]) / (box[2] - box[0]); uv[i * 2 + 1] = (b - box[1]) / (box[3] - box[1]); } }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('uv1', new THREE.BufferAttribute(u1, 2));
  const front = glowMat(paperMat({ map: tex, color, rough, glow }), tr), side = paperMat({ color: edge || '#fff6e2', glow: 0 }); side.emissive.set(edge || '#fff0d0'); side.emissiveIntensity = .10;
  const m = new THREE.Mesh(g, [front, side]); m.castShadow = cast; m.receiveShadow = true; m.position.set(x, y, z); m.rotation.z = rot; (parent || G.scene).add(m); return m;
}
export const grp = (parent, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); (parent || G.scene).add(g); return g; };
/** lamps, windows, stars: holes with the bulb right behind them */
export function lit(sh, { color = C.must, power = 1.6, x = 0, y = 0, z = 0, parent = null } = {}) { sh = Array.isArray(sh) && !(sh[0] instanceof THREE.Shape) ? shape(sh) : sh; const m = new THREE.Mesh(new THREE.ShapeGeometry(sh, 10), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(power), side: THREE.DoubleSide })); m.position.set(x, y, z); (parent || G.scene).add(m); return m; }
export function stars(n, { w = 30, h = 18, z = -8, seed = 3, r = .05, color = '#ffe9b8', y = 0, big = .12, power = 1.5 } = {}) { const q = rng(seed), g = grp(null, 0, y, z), A = []; for (let k = 0; k < 3; k++) { const s = []; for (let i = 0; i < n / 3; i++) { const x = (q() - .5) * w, yy = (q() - .5) * h, b = q() < big, R = r * (.4 + q() * 1.1) * (b ? 2.6 : 1); s.push(shape((b ? star(R, .22, 4) : disc(R, 7)).map(p => [p[0] + x, p[1] + yy]))); } A.push(lit(s, { color, power, parent: g })); } g.twinkle = t => A.forEach((m, k) => m.material.color.set(color).multiplyScalar(power * (.75 + .35 * hash(k * 9 + Math.floor(t * 4))))); return g; }

// ------------------------------------------------------------------ printed inks: halftone gradients on a sheet
/** dots(w, h, base, ink, f(u, v) 0..1, pitch): a one-ink screen over a flat colour */
export function dots(w, h, base, ink, f, pitch = 13, ang = 27) { return texture(canvas(w, h, (g) => { g.fillStyle = base; g.fillRect(0, 0, w, h); g.fillStyle = ink; const c = Math.cos(ang * RAD), s = Math.sin(ang * RAD), R = Math.hypot(w, h); g.beginPath(); for (let a = -R; a < R; a += pitch) for (let b = -R; b < R; b += pitch) { const x = w / 2 + a * c - b * s, y = h / 2 + a * s + b * c; if (x < -pitch || y < -pitch || x > w + pitch || y > h + pitch) continue; const v = clamp(f(x / w, y / h)); if (v < .02) continue; const r = Math.sqrt(v) * pitch * .72; g.moveTo(x + r, y); g.arc(x, y, r, 0, 6.2832); } g.fill(); })); }
export function sky(top, bot, { w = 44, h = 26, z = -10, y = 0, pow = 1.1, pitch = 15, tr = .5 } = {}) { return paper(shape(rect(w, h)), { tex: dots(1760, 1040, bot, top, (u, v) => (1 - v) ** pow, pitch), z, y, tr, cast: false }); }
/** planet(r, {a, b, bands, ring}): shaded with a printed dot screen, with stripes cut from other sheets */
export function planet(r, { a = C.orange, b = C.rust, x = 0, y = 0, z = -4, parent = null, bands = null, tr = .5, ring = null, lx = -.35, ly = .35, craters = 0, pitch = 13 } = {}) {
  const g = grp(parent, x, y, z), S = Math.min(1400, 300 + r * 160); paper(shape(disc(r)), { tex: dots(S, S, a, b, (u, v) => clamp((Math.hypot(u - .5 - lx * .42, v - .5 + ly * .42) - .22) * 1.55), pitch), tr, parent: g });
  if (bands) bands.forEach(([y0, y1, c], i) => { const n = 26, L = [], R = []; for (let k = 0; k <= n; k++) { const v = lerp(y0, y1, k / n), q = Math.sqrt(Math.max(0, 1 - v * v)) * .992; R.push([q * r, v * r]); L.push([-q * r, v * r]); } const top = R[n], bt = R[0], wv = (yy, s) => Array.from({ length: 24 }, (_, k) => { const f = (k + 1) / 25; return f; }); const T = Array.from({ length: 22 }, (_, k) => { const f = 1 - (k + 1) / 23; return [lerp(-top[0], top[0], f), y1 * r + Math.sin(f * 14 + i * 2) * r * .018]; }), B = Array.from({ length: 22 }, (_, k) => { const f = (k + 1) / 23; return [lerp(-bt[0], bt[0], f), y0 * r + Math.sin(f * 11 + i) * r * .018]; }); paper(shape([...B, ...R, ...T, ...L.reverse()]), { color: c, z: .055 + i * .012, th: .03, tr, parent: g }); });
  if (craters) { const q = rng(craters); for (let i = 0; i < 9; i++) { const a2 = q() * 6.28, d = Math.sqrt(q()) * r * .8, s = r * (.05 + q() * .13); paper(shape(disc(s, 22, i, Math.cos(a2) * d, Math.sin(a2) * d), []), { color: b, z: .05, th: .02, tr, parent: g }); } }
  if (ring) { const e = .27; const mkr = (f0, f1, zz) => { const o = arc(r * ring[1], f0, f1, 50).map(([p, q]) => [p, q * e]), n = arc(r * ring[0], f1, f0, 50).map(([p, q]) => [p, q * e]); return paper(shape([...o, ...n]), { color: ring[2], z: zz, tr, parent: g, rot: ring[3] ?? -.28 }); }; mkr(180, 360, .16); mkr(0, 180, -.14); }
  return g;
}
/** rays(n, r, color): a sunburst cut from one sheet */
export const rays = (n, r, color, o = {}) => { const s = []; for (let i = 0; i < n; i++) { const a = i / n * 6.28319, b = a + 3.14159 / n; s.push(shape([[Math.cos(a) * .3, Math.sin(a) * .3], [Math.cos(a) * r, Math.sin(a) * r], [Math.cos(b) * r, Math.sin(b) * r], [Math.cos(b) * .3, Math.sin(b) * .3]])); } return paper(s, { color, ...o }); };

// ------------------------------------------------------------------ cut-out lettering
/** word(s, {font, size, color, back}): letters are separate cards, optionally each on a slightly larger backing sheet. S = script slab, R = round, B = block, M = sci-fi */
export function word(s, { font = 'R', size = 1, color = C.cream, backC = null, grow = .05, th = .1, ls = 0, x = 0, y = 0, z = 0, parent = null, al = .5, tr = .15, layers = null, glow = 0 } = {}) {
  const g = grp(parent, x, y, z), k = size / 100, L = []; let w = 0; for (const c of s) { L.push([c, w]); w += GL[font][c][0] * size + ls; } w -= ls; g.w = w; g.L = [];
  for (const [c, px] of L) { if (c === ' ') continue; const [adv, d] = GL[font][c], hw = adv * size / 2, e = grp(g, px - w * al + hw, 0, 0); e.x0 = e.position.x; e.ch = c; const S = svg(d, k, hw / k, 0); paper(S, { color, th, tr, parent: e, glow });
    (layers || (backC ? [[backC, grow]] : [])).forEach(([col, gr], i) => { for (let q = 0; q < 8; q++) { const a = q / 8 * 6.2832; paper(S, { color: col, edge: col, th: .04, tr, parent: e, x: Math.cos(a) * gr, y: Math.sin(a) * gr, z: -.045 * (i + 1) - .0004 * q, cast: q === 5 || q === 7 }); } });
    g.L.push(e); }
  return g;
}
/** slap letters on, one after the other, in hand-posed steps */
export const slap = (g, t, t0, gap = .07, drop = 2) => g.L.forEach((e, i) => { const u = onTwos(t) - t0 - i * gap, k = clamp(u / .22); e.visible = u >= 0; e.position.z = drop * (1 - out(k)); e.rotation.z = (hash(i + 5) - .5) * .9 * (1 - k) + (hash(i * 3 + 1) - .5) * .05 + jitter(i + 200, t, .006); e.scale.setScalar(k < 1 ? lerp(1.5, .96, k) : 1); });

// ------------------------------------------------------------------ camera and print stage
export const camera = new THREE.PerspectiveCamera(38, W / H, .3, 120);
export function look(p, q, fov = 38, roll = 0) { camera.fov = fov; camera.up.set(0, 1, 0); camera.position.set(...p); camera.lookAt(...q); if (roll) camera.rotateZ(roll); camera.updateProjectionMatrix(); camera.updateMatrixWorld(); }
/** cam([[t, pos, target, fov, roll], ...], t, ease): a move through keys */
export function cam(K, t, e = io) { let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++; const a = K[i], b = K[i + 1] || a, k = b === a ? 0 : e((t - a[0]) / (b[0] - a[0])), m = (p, q) => p.map((v, j) => lerp(v, q[j], k)); look(m(a[1], b[1]), m(a[2], b[2]), lerp(a[3] ?? 38, b[3] ?? a[3] ?? 38, k), lerp(a[4] ?? 0, b[4] ?? a[4] ?? 0, k)); }
export function shake(t, t0, a = .12, d = 9) { const u = t - t0; if (u < 0 || u > 1) return; const k = a * Math.exp(-u * d); camera.position.x += Math.sin(u * 71) * k; camera.position.y += Math.cos(u * 59) * k; camera.rotateZ(Math.sin(u * 47) * k * .08); camera.updateMatrixWorld(); }
const rt = new THREE.WebGLRenderTarget(W, H, { samples: 4, type: THREE.HalfFloatType }); rt.depthTexture = new THREE.DepthTexture(W, H); rt.depthTexture.type = THREE.UnsignedIntType;
const FN = `uniform sampler2D uC,uD; uniform vec2 uN; uniform float uF,uB;
 float zAt(vec2 u){ float d=texture2D(uD,u).r*2.-1.; return 2.*uN.x*uN.y/(uN.y+uN.x-d*(uN.y-uN.x)); }
 float coc(float z){ return clamp((abs(z-uF)-uF*.10)/z*uB*26.,0.,13.); }`, VS = 'varying vec2 vU; void main(){ vU=uv; gl_Position=vec4(position.xy,0.,1.); }';
const rh = new THREE.WebGLRenderTarget(W / 2, H / 2, { type: THREE.HalfFloatType, depthBuffer: false });
const U = { uC: { value: rt.texture }, uD: { value: rt.depthTexture }, uH: { value: rh.texture }, uN: { value: V2(0, 0) }, uF: { value: 10 }, uB: { value: 1 }, uV: { value: .5 } };
const pass = f => { const q = new THREE.Scene(); q.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: U, depthTest: false, depthWrite: false, vertexShader: VS, fragmentShader: f }))); return q; };
/* out-of-focus parts are gathered at half size (they are soft anyway), then laid under the sharp ones */
const qBlur = pass(`varying vec2 vU; ${FN} void main(){ vec2 px=1./vec2(1920.,1080.); float z0=zAt(vU), c0=coc(z0), f=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283; vec3 s=min(texture2D(uC,vU).rgb,vec3(6.)); float n=1.;
  for(int i=0;i<16;i++){ float r=sqrt((float(i)+.5)/16.)*13., a=float(i)*2.39996+f; vec2 u=vU+vec2(cos(a),sin(a))*r*px; float z=zAt(u), c=coc(z); if(z>z0) c=min(c,c0*1.2); float w=smoothstep(r-1.5,r+.5,c)/max(1.,c*.35); s+=min(texture2D(uC,u).rgb,vec3(6.))*w; n+=w; }
  gl_FragColor=vec4(s/n, smoothstep(.4,2.2,max(c0,(n-1.)*1.6))); }`);
const quad = pass(`varying vec2 vU; ${FN} uniform sampler2D uH; uniform float uV; void main(){ vec3 c=min(texture2D(uC,vU).rgb,vec3(6.)); if(uB>0.){ vec4 h=texture2D(uH,vU); c=mix(c,h.rgb,h.a); }
  vec2 q=vU-.5; c*=1.-uV*smoothstep(.18,.62,dot(q,q)*1.9);
  c=c/(1.+max(c-.80,0.)*.62);
  c=mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));
  float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,1.12); c=mix(c,c*c*(3.-2.*c),.30);
  c=c*vec3(.955,.94,.90)+vec3(.030,.022,.026); /* old ink: blacks never quite black, whites a little yellow */
  gl_FragColor=vec4(c,1.); }`);
const depthOnly = new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide });
export const clock = { t: 0 };
const oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
export function shoot(set, { focus = null, blur = .7, vig = .5 } = {}) { U.uN.value.set(camera.near, camera.far); U.uF.value = focus == null ? camera.position.length() : typeof focus === 'number' ? focus : camera.position.distanceTo(new V3(...focus)); U.uB.value = blur; U.uV.value = vig; const st = stepOf(clock.t); renderer.shadowMap.autoUpdate = false; if (set.shadowStep !== st || set.stT == null) { renderer.shadowMap.needsUpdate = true; set.shadowStep = st; set.stT = 1; } renderer.setRenderTarget(rt);
  /* depth first, so each pixel is lit once. Clear sheets (ink, lamp beams) must not count as solid there */
  const clear = []; set.scene.traverseVisible(m => { if (!m.isMesh) return; const L = Array.isArray(m.material) ? m.material : [m.material]; for (const x of L) if (!x._p) { x._p = 1; if (x.isMeshStandardMaterial || x.isMeshBasicMaterial) x.depthFunc = THREE.LessEqualDepth; } if (L[0].transparent) clear.push(m); }); clear.forEach(m => { m.visible = false; });
  renderer.autoClear = true; set.scene.overrideMaterial = depthOnly; renderer.render(set.scene, camera); set.scene.overrideMaterial = null; clear.forEach(m => { m.visible = true; }); const bg = set.scene.background; renderer.autoClear = false; renderer.clearColor(); renderer.setRenderTarget(rt); renderer.setClearColor(bg, 1); renderer.clear(true, false, false); set.scene.background = null; renderer.render(set.scene, camera); set.scene.background = bg; renderer.autoClear = true;
  if (blur > 0) { renderer.setRenderTarget(rh); renderer.render(qBlur, oc); } renderer.setRenderTarget(null); renderer.render(quad, oc); }
