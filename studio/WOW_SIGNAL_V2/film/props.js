import * as R from './retro.js';
const { THREE, C, paper, grp, svg, shape, disc, rect, rrect, arc, ringS, lit, hash, lerp, clamp, jitter, onTwos, canvas, texture, RAD, wob } = R;

/** man(): profile figure facing right, cut in jointed pieces like a cut-out puppet. Origin at the hips; about 5 units tall sitting */
export function man(parent, x, y, z) {
  const g = grp(parent, x, y, z), k = .0125, sv = (p, d, c, zz, o = {}) => paper(svg(d, k, o.ox ?? 200, o.oy ?? 400), { color: c, z: zz, parent: p, th: .05, ...o });
  const far = grp(g, .55, 2.65, -.18), body = grp(g);                                            // far arm
  sv(far, 'M-26 -18 C0 -34 30 -20 32 6 L66 104 L186 92 L190 128 L56 146 C36 146 26 138 20 126 L-24 26 Z', '#c9512a', 0, { ox: 0, oy: 0 }); sv(far, 'M184 92 L214 84 C236 80 262 92 262 104 C262 114 246 112 240 112 L224 128 L188 130 Z', '#c98660', .02, { ox: 0, oy: 0 });
  sv(body, 'M118 404 C112 330 110 250 136 200 C152 176 182 164 214 164 C252 166 282 190 290 230 C300 290 296 350 298 404 Z', C.orange, 0);
  for (let i = 0; i < 3; i++) sv(body, ['M116 372 L298 372 L298 392 L117 392 Z', 'M114 338 L297 338 L298 358 L115 358 Z', 'M113 304 L296 304 L297 324 L113 324 Z'][i], [C.brown, C.must, C.cream][i], .06, { th: .02 });
  const head = grp(g, -.05, 2.95, .08); const h = (d, c, zz, o = {}) => sv(head, d, c, zz, { ox: 200, oy: 170, ...o });
  h('M176 120 L236 118 L240 176 C220 192 190 190 172 178 Z', '#c98660', -.05);                                  // neck
  h('M150 52 C156 14 196 -14 238 -10 C272 -8 292 14 294 44 C294 58 291 66 294 74 L312 98 C316 106 308 110 299 110 L300 122 C305 126 304 131 299 133 C303 138 301 144 296 147 C298 162 288 170 270 168 L228 160 C190 156 152 110 150 52 Z', C.skin, 0);
  h('M288 124 C280 123 274 126 270 131 C278 132 290 131 299 131 C303 129 302 126 299 124 Z', C.rust, .055, { th: .015 });            // mouth
  h('M136 66 C120 18 160 -44 226 -42 C274 -42 302 -18 296 10 C290 24 276 18 262 16 C244 12 236 22 238 38 C240 50 232 56 226 60 L224 96 C216 108 202 104 200 92 L196 70 C190 70 186 76 188 88 C192 110 186 134 176 146 C152 134 140 98 136 66 Z', C.brown, .06);  // 70s hair and sideburn
  h('M196 62 C186 52 172 58 174 76 C176 92 190 98 198 90 Z', '#d9906a', .12, { th: .03 });                          // ear
  head.brow = grp(head, (268 - 200) * k, (170 - 34) * k, .12); sv(head.brow, 'M-16 2 C-6 -6 10 -6 20 2 L18 8 C8 2 -6 2 -16 8 Z', C.brown, 0, { ox: 0, oy: 0, th: .02 });
  const gx = (270 - 200) * k, gy = (170 - 62) * k; paper(ringS(.29, .21), { color: C.ink, edge: C.ink, x: gx, y: gy, z: .13, th: .04, parent: head }); head.glass = lit(shape(disc(.21)), { color: '#cfe9dc', power: .75, x: gx, y: gy, z: .13, parent: head }); paper(rect(.85, .07), { color: C.ink, x: gx - .68, y: gy + .02, z: .13, th: .03, parent: head });
  head.eye = grp(head, gx + .03, gy, .145); paper(disc(.065, 14), { color: C.ink, edge: C.ink, th: .02, parent: head.eye });
  sv(body, 'M176 186 L206 156 L250 176 L240 210 L214 188 L196 216 Z', C.cream, .09);                                      // wide collar
  const arm = grp(g, .05, 2.5, .25), fore = grp(arm, .62, -1.55, .03);
  sv(arm, 'M-34 -10 C-28 -36 24 -40 36 -8 L76 112 C80 136 46 152 30 134 Z', '#f07a35', 0, { ox: 0, oy: 0 }); sv(fore, 'M-14 -22 C-2 -34 12 -30 20 -24 L140 -24 L142 16 L10 22 C-14 20 -24 -6 -14 -22 Z', '#f07a35', 0, { ox: 0, oy: 0 }); sv(fore, 'M136 -26 L158 -26 L160 18 L138 18 Z', C.cream, .05, { ox: 0, oy: 0, th: .03 });
  const hand = grp(fore, 2.0, .05, .04); sv(hand, 'M-4 -18 C20 -30 44 -28 62 -18 L92 -8 C100 -2 94 8 84 6 L64 2 L86 12 C92 20 82 26 74 22 L40 16 C24 20 8 18 -4 14 Z', C.skin, 0, { ox: 0, oy: 0 });
  Object.assign(g, { head, arm, fore, hand, far, body }); return g;
}
/** redPen(hand): a cut-paper felt pen, tip at the origin, with the fist that holds it */
export function redPen(parent, { hand = true } = {}) {
  const g = grp(parent), s = grp(g), k = .01, sv = (d, c, z, o = {}) => paper(svg(d, k, 0, 0), { color: c, z, parent: s, th: .06, ...o });
  sv('M0 0 L-9 -34 L9 -34 Z', C.red, 0, { th: .04 }); sv('M-10 -30 L10 -30 L24 -84 L-24 -84 Z', C.cream, .02); sv('M-27 -82 L27 -82 L27 -330 L-27 -330 Z', C.red, .04, { glow: .12 }); sv('M-27 -100 L27 -100 L27 -118 L-27 -118 Z', C.must, .11, { th: .02 }); sv('M-24 -330 L24 -330 L22 -430 C10 -442 -10 -442 -22 -430 Z', '#8f1a12', .02); sv('M-15 -130 L-7 -130 L-7 -318 L-15 -318 Z', '#f0705a', .11, { th: .015, rough: .2 });
  if (hand) {
    const h = grp(s, 0, 0, 0), q = (d, c, z, o = {}) => paper(svg(d, k, 0, 0), { color: c, z, parent: h, th: .07, ...o });
    q('M30 -150 C70 -180 150 -190 210 -170 L330 -60 L270 60 C190 40 110 20 70 -20 C40 -50 20 -110 30 -150 Z', '#d9906a', -.10);
    q('M250 -90 L340 -150 L620 60 L540 200 Z', C.orange, -.02); q('M262 -112 L306 -142 L352 -62 L292 30 L252 -10 Z', C.cream, .06, { th: .05 });
    for (let i = 0; i < 3; i++) q(`M-34 ${-128 - i * 44} C-44 ${-148 - i * 44} -28 ${-166 - i * 44} -8 ${-164 - i * 44} L${130 + i * 10} ${-160 - i * 30} C${170 + i * 6} ${-150 - i * 28} ${168 + i * 6} ${-112 - i * 30} ${132 + i * 8} ${-116 - i * 34} L-6 ${-122 - i * 42} C-20 ${-120 - i * 42} -30 ${-120 - i * 44} -34 ${-128 - i * 44} Z`, i % 2 ? '#efb489' : C.skin, .16 - i * .01);
    q('M-8 -92 C-26 -98 -30 -118 -12 -126 C20 -136 60 -132 96 -108 C130 -84 150 -50 130 -34 C104 -26 60 -70 -8 -92 Z', '#efb489', .24); q('M-16 -100 C-20 -110 -14 -120 -4 -121 C6 -118 8 -106 2 -99 Z', '#f8d9ba', .315, { th: .012 });
  }
  s.rotation.z = -.62; g.s = s; return g;
}
/** page: the printout. One line every twelve seconds, fifty channels across; the third line of pen work is ours to draw */
export const CW = 1, SIG = '6EQUJ5';
export function printout(parent, { w = 15, h = 10.4, px = 280, col0 = 5.2, row0 = 10, seed = 5, cx = .235, cy = .312, z = 0 } = {}) {
  const r = R.rng(seed), T = texture(canvas(w * px, h * px, (g, W, H) => {
    g.fillStyle = '#f3e7c9'; g.fillRect(0, 0, W, H); g.fillStyle = 'rgba(147,203,176,.32)'; for (let i = 0; i < h / cy / 6; i++) g.fillRect(0, i * cy * 6 * px, W, cy * 3 * px);
    for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(90,60,30,${.03 + r() * .06})`; g.fillRect(r() * W, r() * H, 1 + r() * 6, 1 + r() * 2); }
    g.fillStyle = '#2b1a14'; for (let y = .25; y < h; y += .5) { g.beginPath(); g.arc(.28 * px, y * px, .085 * px, 0, 7); g.fill(); g.beginPath(); g.arc((w - .28) * px, y * px, .085 * px, 0, 7); g.fill(); }
    g.font = `${cy * px * .86}px "Special Elite"`; g.textAlign = 'center'; const n = Math.floor((w - col0 - 1.2) / cx);
    for (let j = 0; j < h / cy - 1; j++) for (let i = 0; i < n; i++) { const q = r(), s = i === 1 && j >= row0 && j < row0 + 6; if (!s && (i < 3 && Math.abs(j - row0 - 2.5) < 4 || q > .36)) continue; g.fillStyle = `rgba(38,26,32,${s ? .95 : .5 + r() * .3})`; g.fillText(s ? SIG[j - row0] : q < .22 ? '1' : q < .31 ? '2' : q < .345 ? '3' : '4', (col0 + i * cx) * px, (j + 1.1) * cy * px); }
  })); T.anisotropy = 16;
  const m = paper(shape(rect(w, h)), { tex: T, parent, th: .03, z, tr: .1, rough: .35 }); m.at = (c, l) => [-w / 2 + col0 + c * cx, h / 2 - (l + .82) * cy]; m.sig = i => m.at(1, row0 + i); return m;
}
/** ink: pen strokes drawn on a clear sheet over the page. draw(list of [stroke, progress]) returns the pen tip */
export function ink(parent, strokes, k, z = .045, px = 300) {
  const P = strokes.flat(), x0 = Math.min(...P.map(p => p[0])) - 60, x1 = Math.max(...P.map(p => p[0])) + 60, y0 = Math.min(...P.map(p => p[1])) - 60, y1 = Math.max(...P.map(p => p[1])) + 60, W = (x1 - x0) * k, H = (y1 - y0) * k, c = canvas(W * px, H * px), T = texture(c), m = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshStandardMaterial({ map: T, transparent: true, roughness: .6, depthWrite: false })); m.position.z = z; m.receiveShadow = true; parent.add(m); let last = '';
  const loc = p => [((p[0] - (x0 + x1) / 2)) * k, -((p[1] - (y0 + y1) / 2)) * k]; m.loc = loc; m.size = [W, H];
  m.draw = (pr, lw = .085) => { let tip = null; const key = pr.map(p => p.toFixed(3)).join(); const on = key !== last; last = key; const g = c.getContext('2d'); if (on) { g.clearRect(0, 0, c.width, c.height); g.lineCap = g.lineJoin = 'round'; }
    strokes.forEach((s, i) => { const p = clamp(pr[i] ?? 0); if (p <= 0) return; const n = Math.max(1, Math.floor((s.length - 1) * p)); if (p < 1 || !tip) tip = loc(s[n]); if (p > 0 && i === strokes.length - 1) tip = loc(s[n]); if (!on) return; for (const [dw, a, cc] of [[1, .95, C.red], [.45, .35, '#8f1208']]) { g.strokeStyle = cc; g.globalAlpha = a; for (let j = 0; j < n; j++) { g.lineWidth = lw * px * dw * (.82 + .3 * hash(Math.floor(j / 4) + i * 50)); g.beginPath(); g.moveTo((s[j][0] - x0) * k * px, (s[j][1] - y0) * k * px); g.lineTo((s[j + 1][0] - x0) * k * px, (s[j + 1][1] - y0) * k * px); g.stroke(); } } });
    if (on) T.needsUpdate = true; return tip; }; return m;
}
/** a tape cabinet from a 1970s machine room */
export function cabinet(parent, x, y, z, { w = 2.6, h = 5.4, c = C.aqua, seed = 1 } = {}) {
  const g = grp(parent, x, y, z); paper(shape(rect(w, h, 0, h / 2)), { color: c, parent: g, th: .5 }); paper(shape(rect(w * .9, h * .45, 0, h * .70)), { color: C.ink, parent: g, z: .51, th: .03 }); g.reels = [];
  for (const s of [-1, 1]) { const r = grp(g, s * w * .22, h * .74, .58); paper(ringS(w * .19, w * .055), { color: C.cream, parent: r, th: .05 }); for (let i = 0; i < 3; i++) paper(disc(w * .042, 16, i, Math.cos(i * 2.094) * w * .12, Math.sin(i * 2.094) * w * .12), { color: C.ink, edge: C.ink, parent: r, z: .055, th: .012 }); paper(disc(w * .05, 16), { color: C.orange, parent: r, z: .05, th: .05 }); g.reels.push(r); }
  paper(shape(rect(w * .9, h * .1, 0, h * .40)), { color: C.must, parent: g, z: .51 }); g.lamps = []; for (let i = 0; i < 8; i++) for (let j = 0; j < 3; j++) g.lamps.push(lit(shape(disc(w * .026, 10)), { color: [C.orange, C.must, C.red][(i + j + seed) % 3], power: 1, parent: g, x: (i - 3.5) * w * .1, y: h * (.29 - j * .055), z: .53 })); paper(shape(rect(w * .7, h * .08, 0, h * .08)), { color: C.deep, parent: g, z: .51 });
  g.run = (t, sp = 2) => { const s = onTwos(t); g.reels.forEach((r, i) => r.rotation.z = -s * sp * (i ? 1.15 : 1)); g.lamps.forEach((l, i) => { const on = hash(i * 13 + seed * 7 + Math.floor(t * 5)) > .5; l.material.color.set([C.orange, C.must, C.red][i % 3]).multiplyScalar(on ? 2 : .22); }); }; return g;
}
/** the Big Ear telescope on the x/z ground: a tilted flat reflector facing a fixed curved one across a metal floor. 1 unit = 12 m */
export function bigEar(parent) {
  const g = grp(parent), lattice = (w, h, nx, ny, bar) => { const H = []; for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const a = w / nx, b = h / ny; H.push([[-w / 2 + i * a + bar, j * b + bar], [-w / 2 + i * a + bar, (j + 1) * b - bar], [-w / 2 + (i + 1) * a - bar, (j + 1) * b - bar], [-w / 2 + (i + 1) * a - bar, j * b + bar]]); } return shape([[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]], H); };
  const fl = grp(g, 0, .1, -5); fl.rotation.x = -.2; paper(lattice(8.7, 2.55, 26, 8, .028), { color: C.cream, parent: fl, th: .07 });
  for (let i = 0; i < 9; i++) { const s = grp(g, -4.2 + i * 1.05, 0, -6.2); s.rotation.x = .42; paper(shape(rect(.09, 2.5, 0, 1.2)), { color: C.rust, parent: s, th: .09 }); }
  const cu = paper(lattice(9.2, 1.75, 30, 6, .026), { color: C.cream, parent: g, th: .07, z: 5.3 }), p = cu.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i); p.setZ(i, p.getZ(i) - x * x * .045); } cu.geometry.computeVertexNormals(); cu.position.y = .1;
  for (let i = 0; i < 9; i++) { const x = -4.4 + i * 1.1, s = grp(g, x, 0, 6.3 - x * x * .045); s.rotation.x = -.42; paper(shape(rect(.09, 1.9, 0, .9)), { color: C.rust, parent: s, th: .09 }); }
  const f = grp(g, 0, .04, 0); f.rotation.x = -Math.PI / 2; const H = []; paper(shape(rect(9.4, 9.6)), { color: '#7fb6a8', parent: f, th: .05 }); for (let i = 1; i < 10; i++) { paper(shape(rect(.03, 9.4, -4.7 + i * .94, 0)), { color: C.teal, parent: f, z: .05, th: .01 }); paper(shape(rect(9.2, .03, 0, -4.8 + i * .96)), { color: C.teal, parent: f, z: .05, th: .01 }); }
  const hn = grp(g, 0, .1, -4.1); for (const s of [-1, 1]) { paper(shape([[-.24, 0], [.24, 0], [.3, .55], [-.3, .55]]), { color: C.orange, parent: hn, x: s * .34, th: .4 }); paper(shape(rect(.36, .36, 0, .3)), { color: C.ink, parent: hn, x: s * .34, z: .41, th: .02 }); } g.floor = f; g.flat = fl; g.curve = cu; g.horns = hn; return g;
}
export function tree(parent, x, z, s = 1, c = C.dgreen, seed = 1) { const g = grp(parent, x, 0, z); g.rotation.y = (hash(seed) - .5) * .8; g.scale.setScalar(s); paper(shape(rect(.12, .7, 0, .3)), { color: C.brown, parent: g }); paper(shape(disc(.55, 16, seed, 0, 1.05, .22)), { color: c, parent: g, z: .05 }); paper(shape(disc(.38, 14, seed + 4, .18, .85, .25)), { color: C.green, parent: g, z: .12 }); return g; }
export function rocket(parent, k = 1) { const g = grp(parent); g.scale.setScalar(k); const q = (d, c, z, o = {}) => paper(svg(d, .01, 0, 0), { color: c, z, parent: g, th: .06, ...o }); q('M-46 60 L-120 130 L-96 10 Z M46 60 L120 130 L96 10 Z', C.rust, -.05); q('M0 -230 C70 -140 74 0 46 80 L-46 80 C-74 0 -70 -140 0 -230 Z', C.cream, 0); q('M0 -230 C34 -186 50 -140 58 -104 L-58 -104 C-50 -140 -34 -186 0 -230 Z', C.red, .06, { th: .03 }); q('M-10 20 L10 20 L14 140 L-14 140 Z', C.rust, .07); paper(ringS(.26, .17), { color: C.must, parent: g, y: .42, z: .07 }); lit(shape(disc(.17)), { color: '#9fe0d0', power: 1.2, parent: g, y: .42, z: .075 }); g.fire = grp(g, 0, -.8, -.03); lit(svg('M-34 0 L34 0 L20 70 L8 40 L0 120 L-10 40 L-22 74 Z', .01), { color: C.must, power: 1.9, parent: g.fire }); return g; }
