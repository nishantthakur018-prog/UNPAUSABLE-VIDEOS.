// Radar-sweep film engine: every frame is a pure function of T (seconds). No clocks, no Math.random.
import * as THREE from './three.module.js';
export { THREE };
export const W = 1920, H = 1080, FPS = 30;
export const COL = { bg: '#04060b', ink: '#EDF4FA', mid: '#B9C8D6', dim: '#7F90A2', cy: '#35D9E8', ice: '#B3DBFF', vio: '#8667FF', amb: '#FFB547', red: '#E0353F' };
export const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, TAU = Math.PI * 2;
export const pr = (t, a, b) => cl((t - a) / (b - a));
export const sm = x => { x = cl(x); return x * x * x * (x * (6 * x - 15) + 10); }, out = x => 1 - (1 - cl(x)) ** 4, inn = x => cl(x) ** 3;
export const eo = (t, a, d) => out((t - a) / d), es = (t, a, d) => sm((t - a) / d);
export const spring = (t, f = 2.2, z = 5) => t <= 0 ? 0 : 1 - Math.exp(-z * t) * Math.cos(f * TAU * t);
export const hash = n => { let x = Math.imul((n | 0) ^ 0x9E3779B9, 0x85EBCA6B); x ^= x >>> 13; x = Math.imul(x, 0xC2B2AE35); x ^= x >>> 16; return (x >>> 0) / 4294967296; };
export const rng = s => { let a = s >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
export const n1 = (x, s = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return mix(hash(i + s * 7919), hash(i + 1 + s * 7919), u) * 2 - 1; };
export const v3 = (a, b, c) => new THREE.Vector3(a, b, c), mix3 = (a, b, t) => a.map((x, i) => mix(x, b[i], t));

// ------------------------------------------------------------------ canvases
export const cv = document.getElementById('c'), g = cv.getContext('2d', { alpha: false });
export const R = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
R.setPixelRatio(1); R.setSize(W, H, false); R.setClearColor(0x000000, 0); R.outputColorSpace = THREE.SRGBColorSpace;
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
export { mk };
const b1 = mk(480, 270), b2 = mk(120, 68), bx = b1.getContext('2d'), by = b2.getContext('2d');

// ------------------------------------------------------------------ camera shared by GL and projected 2D
export const cam = new THREE.PerspectiveCamera(40, W / H, .01, 9000); cam.up.set(0, 0, 1);
export function look(p, q, fov = 40, roll = 0) { cam.fov = fov; cam.position.set(...p); cam.up.set(0, 0, 1); cam.lookAt(...q); if (roll) cam.rotateZ(roll); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
const _v = new THREE.Vector3();
export function P(x, y, z) { _v.set(x, y, z).applyMatrix4(cam.matrixWorldInverse); const d = -_v.z; if (d < .02) return null; _v.applyMatrix4(cam.projectionMatrix); return [(_v.x * .5 + .5) * W, (.5 - _v.y * .5) * H, d]; }
export const lensFov = l => 2 * Math.atan(18 / l * H / W) * 180 / Math.PI;

// ------------------------------------------------------------------ frame lifecycle
export function clear(c = COL.bg) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.filter = 'none'; g.fillStyle = c; g.fillRect(0, 0, W, H); }
export function bgGlow(x, y, r, c, a) { const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, c); q.addColorStop(1, 'rgba(0,0,0,0)'); g.save(); g.globalAlpha = a; g.fillStyle = q; g.fillRect(0, 0, W, H); g.restore(); }
export function gl(scene, a = 1) { R.render(scene, cam); g.save(); g.globalAlpha = a; g.drawImage(R.domElement, 0, 0); g.restore(); }
export function finish(o = {}) { // bloom + vignette
  g.setTransform(1, 0, 0, 1, 0, 0);
  const k = o.bloom ?? .55;
  if (k > 0) {
    bx.globalCompositeOperation = 'copy'; bx.drawImage(cv, 0, 0, 480, 270);
    bx.globalCompositeOperation = 'multiply'; bx.drawImage(cv, 0, 0, 480, 270);
    by.globalCompositeOperation = 'copy'; by.imageSmoothingQuality = 'high'; by.drawImage(b1, 0, 0, 120, 68);
    g.save(); g.globalCompositeOperation = 'screen'; g.imageSmoothingQuality = 'high'; g.globalAlpha = k * .6; g.filter = 'blur(5px)'; g.drawImage(b1, 0, 0, W, H); g.filter = 'none';
    g.globalAlpha = k * .75; g.drawImage(b2, 0, 0, W, H); g.restore();
  }
  const v = o.vig ?? .55; if (v) { const q = g.createRadialGradient(W / 2, H / 2, H * .45, W / 2, H / 2, H * 1.12); q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(1, `rgba(1,2,5,${v})`); g.fillStyle = q; g.fillRect(0, 0, W, H); }
  if (o.black) { g.fillStyle = `rgba(3,4,8,${o.black})`; g.fillRect(0, 0, W, H); }
}

// ------------------------------------------------------------------ type: always written by a scan bar
export const F = { t: '"SG"', b: '"IN"', m: '"PM"' };
export function txt(s, x, y, size, p, o = {}) {
  if (p <= 0) return 0; const { col = COL.ink, font = F.t, w = 500, al = 'left', ls = 0, out: q = 0, a = 1, glow = 0 } = o;
  g.save(); g.font = `${w} ${size}px ${font}`; g.letterSpacing = ls + 'px'; const L = g.measureText(s).width, x0 = al === 'center' ? x - L / 2 : al === 'right' ? x - L : x, e = out(p), e2 = q ? inn(q) : 0;
  g.beginPath(); g.rect(x0 - 12 + (L + 24) * e2, y - size * 1.1, (L + 24) * (e - e2), size * 1.55); g.clip();
  g.fillStyle = col; g.globalAlpha = a; if (glow) { g.shadowColor = col; g.shadowBlur = glow; } g.fillText(s, x0, y); g.shadowBlur = 0;
  if (p < 1) { g.fillStyle = '#fff'; g.globalAlpha = .9 * (1 - p); g.fillRect(x0 - 12 + (L + 24) * e - 2, y - size * .9, 2, size * 1.15); }
  g.restore(); return L;
}
export const lab = (s, x, y, p, o = {}) => txt(s, x, y, o.size ?? 28, p, { font: F.m, w: 400, col: COL.mid, ls: 1.5, ...o });
export function chapter(T, t0, title, o = {}) { const p = pr(T, t0 + .5, t0 + 1.9), q = pr(T, t0 + (o.hold ?? 5.2), t0 + (o.hold ?? 5.2) + .8); if (p <= 0 || q >= 1) return; const y = o.y ?? 930; patch(120, y - 90, 1100, 160, .5 * (1 - q) * p); txt(title, 128, y, 84, p, { w: 500, out: q }); g.save(); g.globalAlpha = 1 - q; g.fillStyle = COL.amb; g.fillRect(132, y + 34, 220 * out(p), 3); g.restore(); }
export function patch(x, y, w, h, a) { g.save(); g.globalAlpha = a; g.filter = 'blur(40px)'; g.fillStyle = '#020408'; g.fillRect(x, y, w, h); g.restore(); }

// ------------------------------------------------------------------ projected lines
export function line(pts, col, w = 2, a = 1, o = {}) { if (a <= 0 || pts.length < 2) return; g.save(); g.globalCompositeOperation = o.op ?? 'lighter'; g.strokeStyle = col; g.lineJoin = 'round'; g.lineCap = 'round'; g.beginPath(); let on = 0; for (const p of pts) { if (!p) { on = 0; continue; } on ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); on = 1; } if (o.glow) { g.globalAlpha = a * .16; g.lineWidth = w * 6; g.stroke(); g.globalAlpha = a * .3; g.lineWidth = w * 2.6; g.stroke(); } if (o.dash) g.setLineDash(o.dash); g.globalAlpha = a; g.lineWidth = w; g.stroke(); g.restore(); }
export const cut = (pts, p) => { if (p >= 1) return pts; const n = (pts.length - 1) * cl(p), i = Math.floor(n), f = n - i, r = pts.slice(0, i + 1); if (i < pts.length - 1 && pts[i] && pts[i + 1]) r.push([mix(pts[i][0], pts[i + 1][0], f), mix(pts[i][1], pts[i + 1][1], f)]); return r; };
export function dot(p, r, col, a = 1, halo = 5) { if (!p || a <= 0) return; g.save(); g.globalCompositeOperation = 'lighter'; const q = g.createRadialGradient(p[0], p[1], 0, p[0], p[1], r * halo); q.addColorStop(0, col); q.addColorStop(1, 'rgba(0,0,0,0)'); g.globalAlpha = a * .45; g.fillStyle = q; g.fillRect(p[0] - r * halo, p[1] - r * halo, r * halo * 2, r * halo * 2); g.globalAlpha = a; g.fillStyle = col; g.beginPath(); g.arc(p[0], p[1], r, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.globalAlpha = a * .8; g.beginPath(); g.arc(p[0], p[1], r * .5, 0, TAU); g.fill(); g.restore(); }
export function ring(p, r, col, w, a) { if (!p || a <= 0 || r <= 0) return; g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = a; g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.arc(p[0], p[1], r, 0, TAU); g.stroke(); g.restore(); }
export function leader(x, y, x2, y2, p, col = COL.ice) { line(cut([[x, y], [x2, y], [x2, y2]], out(p)), col, 1.5, .8); }

// ------------------------------------------------------------------ the one scan function
const SCAN = `
uniform float uS,uW,uL1,uL2,uBase,uGain,uRad,uT; uniform vec3 uD,uO,uC,uWarm; uniform float uFog; uniform float uDay;
vec2 scan(vec3 p){ float d = uRad>.5 ? uS-length(p-uO) : uS-dot(p,uD); if(d<-uW*3.) return vec2(0.); float f=exp(-d*d/(uW*uW)); float s=step(0.,d);
 float gh=0.; for(int i=1;i<4;i++){ float e=d-float(i)*uL1*.55; gh+=exp(-e*e/(uW*uW*.5))*exp(-float(i)*.9); }
 return vec2(f+gh*.35, s*(exp(-max(d,0.)/uL1)*.55+exp(-max(d,0.)/uL2)*.32+uBase)); }`;
export const scanU = o => ({ uS: { value: -1e4 }, uW: { value: 1.2 }, uL1: { value: 18 }, uL2: { value: 120 }, uBase: { value: .2 }, uGain: { value: 1 }, uRad: { value: 0 }, uT: { value: 0 }, uD: { value: v3(0, 1, 0) }, uO: { value: v3(0, 0, 0) }, uC: { value: new THREE.Color('#9fd0ff') }, uWarm: { value: new THREE.Color('#FFB547') }, uFog: { value: 420 }, uDay: { value: 0 }, ...o });
const VS = `attribute float aK; varying float vK; varying vec3 vP; varying vec3 vN; varying float vZ; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; vK=aK; vN=normalize(mat3(modelMatrix)*normal); vec4 m=viewMatrix*w; vZ=-m.z; gl_Position=projectionMatrix*m; }`;
const VI = VS.replace('modelMatrix*vec4(position,1.)', 'modelMatrix*instanceMatrix*vec4(position,1.)').replace('mat3(modelMatrix)*normal', 'mat3(modelMatrix)*mat3(instanceMatrix)*normal').replace('attribute float aK;', '').replace('vK=aK;', 'vK=0.;');
export const mLine = (U, o = {}) => new THREE.ShaderMaterial({ uniforms: { ...U, uA: { value: o.a ?? 1 }, uTint: { value: new THREE.Color(o.col ?? '#ffffff') } }, vertexShader: o.inst ? VI : VS.replace('attribute float aK;', '').replace('vK=aK;', 'vK=0.;'), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fragmentShader: `precision highp float; varying vec3 vP; varying float vZ; uniform float uA; uniform vec3 uTint; ${SCAN} void main(){ vec2 s=scan(vP); vec3 c=(uC*uTint)*s.y*2.6+vec3(1.)*s.x; float a=uA*uGain*exp(-vZ/uFog); gl_FragColor=vec4(c*a, 1.); }` });
export const mSurf = (U, o = {}) => new THREE.ShaderMaterial({ uniforms: { ...U, uRim: { value: o.rim ?? .5 }, uLit: { value: o.lit ?? .25 } }, vertexShader: o.inst ? VI : VS.replace('attribute float aK;', '').replace('vK=aK;', 'vK=0.;'), side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1, fragmentShader: `precision highp float; varying vec3 vP; varying vec3 vN; varying float vZ; uniform float uRim,uLit; ${SCAN} void main(){ vec2 s=scan(vP); vec3 V=normalize(cameraPosition-vP); vec3 N=normalize(vN); float nv=abs(dot(N,V)); float r=pow(1.-nv,3.)*uRim; float l=max(0.,dot(faceforward(N,-V,N),normalize(vec3(-.5,-.45,.75)))); vec3 c=vec3(.006,.010,.018)+uC*(s.y*(uLit*(.25+l)+r)+s.x*.55); gl_FragColor=vec4(c*uGain*exp(-vZ/uFog)+vec3(.004,.006,.011)*(1.-exp(-vZ/uFog)),1.); }` });
export const mGround = (U, o = {}) => new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS.replace('attribute float aK;', '').replace('vK=aK;', 'vK=0.;'), polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2, fragmentShader: `precision highp float; varying vec3 vP; varying vec3 vN; varying float vZ; ${SCAN}
 float ln(float x,float w){ float f=fwidth(x); return (1.-smoothstep(0.,1.3,abs(fract(x-.5)-.5)/f))*w*clamp(.35/f,0.,1.); }
 void main(){ vec2 s=scan(vP); float c1=ln(vP.z/${(o.cont ?? .35).toFixed(2)},.75); float gr=max(ln(vP.x/${(o.grid ?? 20).toFixed(1)},.20),ln(vP.y/${(o.grid ?? 20).toFixed(1)},.20)); float rr=ln(length(vP.xy-uO.xy)/${(o.rings ?? 50).toFixed(1)},.5);
 float e=c1+gr+rr*.6; float fg=exp(-vZ/uFog); vec3 c=uC*s.y*(e*2.0+.16)+uC*s.x*(.35+e); gl_FragColor=vec4((c*fg*uGain+vec3(.003,.005,.010)),1.); }` });
export function edges(geo, ang = 20) { return new THREE.EdgesGeometry(geo, ang); }
export function solid(grp, geo, U, o = {}) { const m = new THREE.Mesh(geo, o.sm ?? mSurf(U, o)), e = new THREE.LineSegments(edges(geo, o.ang), o.lm ?? mLine(U, { a: o.la ?? .8 })); const q = new THREE.Group(); q.add(m, e); if (o.p) q.position.set(...o.p); if (o.r) q.rotation.set(...o.r); grp.add(q); return q; }
export const boxG = (x, y, z) => new THREE.BoxGeometry(x, y, z);
export const segG = a => { const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); return b; };

// ------------------------------------------------------------------ stars (fixed brightness, never flicker) + Milky Way band
const starTex = (() => { const c = mk(32, 32), x = c.getContext('2d'), q = x.createRadialGradient(16, 16, 0, 16, 16, 16); q.addColorStop(0, '#fff'); q.addColorStop(.25, 'rgba(255,255,255,.75)'); q.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = q; x.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(c); })();
export function stars(n, seed, rad, o = {}) { const r = rng(seed), p = [], c = [], s = []; for (let i = 0; i < n; i++) { let x, y, z; if (r() < (o.band ?? .55)) { const a = r() * TAU, h = (r() + r() + r() - 1.5) * .30; x = Math.cos(a); y = Math.sin(a) * .5 + h * .9; z = Math.sin(a) * .86 - h * .5; } else { const u = r() * 2 - 1, a = r() * TAU, q = Math.sqrt(1 - u * u); x = q * Math.cos(a); y = q * Math.sin(a); z = u; } const L = Math.hypot(x, y, z), k = o.vol ? rad * Math.cbrt(r() * .98 + .02) : rad; p.push(x / L * k, y / L * k, z / L * k); const m = Math.pow(r(), 7), b = .62 + .6 * m, w = r(); c.push(b * (w < .2 ? 1 : .78), b * .88, b * (w < .2 ? .75 : 1)); s.push((3.0 + 6.5 * m) * (o.size ?? 1)); }
  const b = segG(p); b.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); b.setAttribute('sz', new THREE.Float32BufferAttribute(s, 1));
  const m = new THREE.ShaderMaterial({ uniforms: { tx: { value: starTex }, uA: { value: 1 }, uCut: { value: -9 }, uP: { value: o.vol ? rad * .25 : 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: `attribute float sz; attribute vec3 color; varying vec3 vC; uniform float uP; void main(){ vC=color; vec4 m=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*m; gl_PointSize = uP>0. ? clamp(sz*uP/-m.z,1.6,22.) : sz; if(uP>0.) vC*=clamp(sz*uP/-m.z/1.6,.12,1.)*smoothstep(0.,uP*.05,-m.z); }`, fragmentShader: `uniform sampler2D tx; uniform float uA; varying vec3 vC; void main(){ float a=texture2D(tx,gl_PointCoord).a; gl_FragColor=vec4(vC*a*uA,1.); }` });
  const q = new THREE.Points(b, m); q.frustumCulled = false; return q; }
export function bandTex() { // fbm Milky Way, dithered so the dark ramps never band
  const w = 1536, h = 512, c = mk(w, h), x = c.getContext('2d'), d = x.createImageData(w, h), r = rng(5), per = (X, Y, P, s) => { const i = Math.floor(X), j = Math.floor(Y), f = X - i, q = Y - j, u = f * f * (3 - 2 * f), v = q * q * (3 - 2 * q), H = (a, b) => hash(((a % P + P) % P) + b * 1031 + s * 77777); return mix(mix(H(i, j), H(i + 1, j), u), mix(H(i, j + 1), H(i + 1, j + 1), u), v); };
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { let n = 0, m = 0, a = .5; for (let o = 0; o < 5; o++) { const P = 8 << o; n += a * per(i / w * P, j / h * P / 3 * 1.6, P, o); m += a * per(i / w * P, j / h * P / 3 * 1.6, P, o + 9); a *= .5; } const y = (j / h - .5 + (n - .5) * .09) / .115, core = Math.exp(-y * y), wide = Math.exp(-y * y * .16), lane = E1(m * 2.3 - .75) * Math.exp(-y * y * 3); const v = (wide * .16 + core * .55 * (.35 + n)) * (1 - .8 * lane) * (.6 + .8 * n), q = (j * w + i) * 4, z = () => r() * 1.6 - .3; d.data[q] = v * 128 + z(); d.data[q + 1] = v * 126 + z(); d.data[q + 2] = v * 160 + z(); d.data[q + 3] = 255; }
  x.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; }
const E1 = x => { x = cl(x); return x * x * (3 - 2 * x); };
export function skyBand(rad, a = 1) { const m = new THREE.Mesh(new THREE.SphereGeometry(rad, 48, 32), new THREE.MeshBasicMaterial({ map: bandTex(), side: THREE.BackSide, color: new THREE.Color(.62, .74, 1.12), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: a })); m.rotation.set(Math.PI / 2 + 1.04, 0, 0); return m; }

// ------------------------------------------------------------------ assets
export const tex = {}, img = {};
export const loadImg = u => new Promise((k, j) => { const i = new Image(); i.onload = () => k(i); i.onerror = () => j(new Error('img ' + u)); i.src = u; });
export async function loadTex(n, u, srgb = 1) { const i = await loadImg(u); img[n] = i; const t = new THREE.Texture(i); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; tex[n] = t; }

// ------------------------------------------------------------------ Blender plate as a depth relief: the camera really moves
export const plates = {};
export async function loadPlate(n, ink = false) {
  const B = '../assets/plates/' + n, meta = await (await fetch(B + '.json')).json(), dz = await (await fetch(B + '_z.f32')).arrayBuffer(), z = new Float32Array(dz), nx = 280, ny = 158, a = 1, ta = 18 / meta.lens, pos = [], uv = [], ix = [];
  await loadTex(n, B + '.jpg'); if (ink) await loadTex(n + '_wow', '../assets/plates/' + ink + '.jpg');
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const u = i / (nx - 1), v = j / (ny - 1), d = z[j * nx + i]; pos.push((u * 2 - 1) * ta * d, (1 - v * 2) * ta * H / W * d, -d); uv.push(u, 1 - v); }
  for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { const q = j * nx + i; ix.push(q, q + nx, q + 1, q + 1, q + nx, q + nx + 1); }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); G.setIndex(ix);
  const M = new THREE.ShaderMaterial({ uniforms: { a: { value: tex[n] }, b: { value: tex[ink ? n + '_wow' : n] }, m: { value: null }, k: { value: 0 }, e: { value: 1 } }, vertexShader: `varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: `uniform sampler2D a,b,m; uniform float k,e; varying vec2 v; void main(){ vec3 c=texture2D(a,v).rgb; if(k>0.) c=mix(c,texture2D(b,v).rgb,texture2D(m,v).r); gl_FragColor=vec4(c*e,1.);\n#include <colorspace_fragment>\n }` });
  const me = new THREE.Mesh(G, M); me.frustumCulled = false; const s = new THREE.Scene(); s.add(me);
  const c = new THREE.PerspectiveCamera(); c.up.set(0, 0, 1); c.position.set(...meta.loc); c.lookAt(...meta.tgt); c.updateMatrixWorld(); me.applyMatrix4(c.matrixWorld); plates[n] = { s, M, meta, c };
}
// off = camera offset [right, up, forward] in metres, zoom>1 crops into the overscan
export function plate(n, off = [0, 0, 0], zoom = 1.1, o = {}) { const p = plates[n], q = v3(off[0], off[1], -off[2]).applyMatrix4(p.c.matrixWorld), piv = o.piv ?? null; cam.fov = 2 * Math.atan(18 / p.meta.lens * H / W / zoom) * 180 / Math.PI; cam.up.set(0, 0, 1); cam.position.copy(q); if (piv) cam.lookAt(...piv); else cam.quaternion.copy(p.c.quaternion); if (o.roll) cam.rotateZ(o.roll); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); p.M.uniforms.e.value = o.e ?? 1; if (o.mask) { p.M.uniforms.m.value = o.mask; p.M.uniforms.k.value = 1; } else p.M.uniforms.k.value = 0; gl(p.s); }

// dust in a light shaft
export function dust(T, n, seed, o = {}) { const { x = 0, y = 0, w = W, h = H, col = '255,214,150', a = .5, wind = 12, sz = 2.2 } = o; g.save(); g.globalCompositeOperation = 'lighter'; for (let i = 0; i < n; i++) { const r = k => hash(seed * 1000 + i * 7 + k), z = .4 + r(3) * 1.6, px = x + ((r(0) * w + T * wind * z + 40 * Math.sin(T * .3 * z + r(4) * 9)) % w + w) % w, py = y + ((r(1) * h - T * 5 * z + 26 * Math.sin(T * .4 + r(5) * 9)) % h + h) % h, b = a * (.25 + .75 * r(6)) * (.55 + .45 * Math.sin(T * (.7 + r(7)) + r(8) * 9)), s = sz * z; const q = g.createRadialGradient(px, py, 0, px, py, s * 2); q.addColorStop(0, `rgba(${col},${b})`); q.addColorStop(1, `rgba(${col},0)`); g.fillStyle = q; g.fillRect(px - s * 2, py - s * 2, s * 4, s * 4); } g.restore(); }
export function shaft(T, x, y, ang, w, len, a, col = '255,205,140') { g.save(); g.globalCompositeOperation = 'lighter'; g.translate(x, y); g.rotate(ang); for (let i = 0; i < 5; i++) { const o = (i - 2) * w * .42, q = g.createLinearGradient(0, 0, len, 0), b = a * (.6 + .4 * Math.sin(T * .23 + i * 1.7)); q.addColorStop(0, `rgba(${col},${b})`); q.addColorStop(1, `rgba(${col},0)`); g.fillStyle = q; g.beginPath(); g.moveTo(0, o - w * .10); g.lineTo(len, o * 2.1 - w * .3); g.lineTo(len, o * 2.1 + w * .3); g.lineTo(0, o + w * .10); g.fill(); } g.restore(); }

// ------------------------------------------------------------------ timeline
export let CUE = {}, TL = null; export async function loadCues() { TL = await (await fetch('cues.json')).json(); for (const c of TL.cues) CUE[c.id] = c; }
export const C = (i, o = 0) => { if (!CUE[i]) throw Error('cue ' + i); return CUE[i].t + o; }, Z = (i, o = 0) => CUE[i].t + CUE[i].d + o;
export const SHOTS = [], EV = [];
export const shot = (id, a, fn) => SHOTS.push({ id, a, fn });
export const ev = (t, s, gain = 1, o = {}) => EV.push({ t, s, gain, ...o });
