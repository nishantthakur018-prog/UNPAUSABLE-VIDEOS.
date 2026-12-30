"""Inside the body: lungs with a grown airway tree, heart, brain and nerves, blood vessel, red cells, haemoglobin, molecules. All made here.
Chest space: same units as the friend (see friend.py). Lungs sit at about z -1.9 to -3.6."""
import numpy as np, bpy
from kit import *
from friend import smin, smax, ell, cap, grid, mesh, smooth
f4 = np.float32


def noise3(P, k, seed=0, oct=3):
    R = np.random.default_rng(seed); out = 0; a = 1
    for o in range(oct):
        for _ in range(4):
            d = R.normal(0, 1, 3); d *= k * 2 ** o / np.linalg.norm(d); out = out + a * np.sin(P @ d.astype(f4) + R.uniform(0, 6.28) + 1.3 * np.sin(P @ (np.roll(d, 1) * .7).astype(f4) + R.uniform(0, 6.28)))
        a *= .5
    return out / 5


def lung_d(P, side, big=0.):
    """side -1 = picture left (his right lung, 3 lobes), +1 = picture right (his left lung, 2 lobes and a notch for the heart)"""
    x = P[..., 0] * side; Q = np.stack([x, P[..., 1], P[..., 2]], -1); g = 1 + big
    D = ell(Q, (.56, .12, -2.72), (.44 * g, .50 * g, .98 * g)); D = smin(D, ell(Q, (.47, .14, -2.12), (.28 * g, .34 * g, .46 * g)), .22); D = smin(D, ell(Q, (.62, .16, -3.20), (.44 * g, .50 * g, .52 * g)), .2)
    D = smax(D, -ell(Q, (.62, .10, -4.05), (.80, .85, .55)), .12)                    # hollow base on the diaphragm
    D = smax(D, .13 - x, .10)                                                     # inner side
    if side > 0: D = smax(D, -ell(Q, (.10, -.30, -3.0), (.40, .42, .50)), .12)
    cuts = [Q[..., 2] + 2.95 - .75 * (Q[..., 1] - .1)] + ([Q[..., 2] + 2.52 + .12 * Q[..., 1]] if side < 0 else [])
    for i, c in enumerate(cuts):
        m = np.abs(c) - .004; m = np.where((i == 1) & (Q[..., 1] > .2), 9, m); D = smax(D, -(np.abs(m) - .016), .035) if i == 0 or side < 0 else D
    return D


def tree(seed=3, n=900):
    """airways: space filling growth inside the lung volumes. returns list of (parent, child, radius_parent, radius_child, depth)"""
    R = np.random.default_rng(seed); pts = R.uniform((-1.1, -.45, -3.75), (1.1, .65, -1.6), (n * 14, 3)).astype(f4); d = np.minimum(lung_d(pts, -1), lung_d(pts, 1)); A = pts[d < -.045][:n * 2]
    V = [np.array(p, f4) for p in ((0, -.02, -1.0), (0, .0, -1.35), (0, .04, -1.7), (0, .06, -1.95), (-.16, .08, -2.12), (-.34, .10, -2.26), (.18, .08, -2.12), (.36, .10, -2.28))]; Pa = [-1, 0, 1, 2, 3, 4, 3, 6]; tip = {5, 7}
    for it in range(60):
        VV = np.array(V); W = np.linalg.norm(A[:, None] - VV[None], axis=2); W[:, :5 if it < 1 else 3] = 99; same = np.sign(A[:, None, 0]) == np.sign(VV[None, :, 0] + 1e-9); W[~same] = 99
        w = W.argmin(1); m = W.min(1); new = []
        for k in np.unique(w[m < 3]):
            g = (A[(w == k) & (m < 3)] - VV[k]); g /= np.linalg.norm(g, axis=1, keepdims=True); g = g.mean(0) + R.normal(0, .10, 3); g /= np.linalg.norm(g) + 1e-6; new.append((k, VV[k] + g.astype(f4) * .075))
        for k, p in new: V.append(p); Pa.append(int(k))
        A = A[np.min(np.linalg.norm(A[:, None] - np.array(V)[None, -len(new):], axis=2), axis=1) > .085] if new else A
        if len(A) < 40 or not new: break
    ch = [0.] * len(V)
    for i in range(len(V) - 1, 0, -1): ch[i] = ch[i] or 1.; ch[Pa[i]] += ch[i]
    r = [max(.0085, .0092 * c ** .40) for c in ch]; r[0] = r[1] = r[2] = r[3] = .135; dep = [0] * len(V)
    for i in range(1, len(V)): dep[i] = dep[Pa[i]] + 1
    for i in range(4, len(V)): r[i] = min(r[i], .088)
    return np.array(V), np.array(Pa), np.array(r), np.array(dep)


def tubes(V, Pa, r, sides=8):
    """one mesh of tapered tubes"""
    vs, fs, col = [], [], []; k = 0; a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    for i in range(1, len(V)):
        p, q = V[Pa[i]], V[i]; d = q - p; L = np.linalg.norm(d); d = d / (L + 1e-9); u = np.cross(d, (0, 1, .31)); u /= np.linalg.norm(u); w = np.cross(d, u); ring = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w
        ra = min(r[Pa[i]], r[i] * 1.35) if i > 3 else r[Pa[i]]
        for c, rr in ((p - d * rr_e(ra), ra * .6), (p, ra), (q, r[i]), (q + d * r[i] * .6, r[i] * .6)): vs.append(c + ring * rr)
        for j in range(3): b = k + j * sides; o = np.arange(sides); n_ = (o + 1) % sides; fs.append(np.stack([b + o, b + n_, b + sides + n_, b + sides + o], 1))
        k += 4 * sides
    return np.concatenate(vs).astype(f4), np.concatenate(fs).astype(np.int32)


rr_e = lambda x: x * .5


def lung_mat(name, col, dirty=0.):
    m = mat(name, col, .38, sss=.25, coat=.35, spec=.5, sssr=(1, .3, .2), ssss=.12); t = m.node_tree; N = t.nodes; L = t.links.new; b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord')
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 3.2; n1.inputs['Detail'].default_value = 6; v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 17; v.feature = 'DISTANCE_TO_EDGE'
    L(tc.outputs['Object'], n1.inputs[0]); L(tc.outputs['Object'], v.inputs[0]); r = N.new('ShaderNodeValToRGB'); L(v.outputs[0], r.inputs[0]); c = np.array(col); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (*(c * (.62, .45, .5)), 1); e[1].position = .10; e[1].color = (*c, 1)
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .62 - .30 * dirty; mr.inputs['From Max'].default_value = .74 - .16 * dirty; mr.inputs['To Max'].default_value = min(1, .25 + .75 * dirty); L(n1.outputs[0], mr.inputs[0]); L(mr.outputs[0], mx.inputs[0]); L(r.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (*((.045, .036, .034) if dirty else tuple(c * (.75, .5, .55))), 1); L(mx.outputs[2], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .30 + .3 * dirty; bp.inputs['Distance'].default_value = .02; L(v.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m


def lungs(name, m, s=.03, bumps=0., parent=None):
    out = []
    for i, sd in enumerate((-1, 1)):
        lo, hi = ((-1.3, -.75, -4.0), (.05, .95, -1.35)) if sd < 0 else ((-.05, -.75, -4.0), (1.3, .95, -1.35)); P = grid(lo, hi, s); D = lung_d(P, sd)
        if bumps: D = D + bumps * np.maximum(noise3(P, 6, 5), 0) ** 2 + bumps * .5 * noise3(P, 3, 8)
        v, f, n = mesh(D, lo, s); v, n = smooth(v, f, 5); out.append(obj('%s%d' % (name, i), v, f, m, n, parent=parent))
    return out


def heart_mesh(s=.026):
    lo, hi = (-.62, -.72, -3.75), (.72, .42, -1.75); P = grid(lo, hi, s); D = ell(P, (.10, -.16, -2.80), (.36, .32, .40)); D = smin(D, cap(P, (.02, -.14, -2.72), (.30, -.26, -3.16), .29, .15), .16); D = smin(D, ell(P, (-.22, -.12, -2.62), (.20, .22, .25)), .10); D = smin(D, ell(P, (.26, -.02, -2.50), (.18, .2, .17)), .08)
    arch = np.full(D.shape, 9., f4); q = [(.03, -.12, -2.5), (-.02, -.12, -2.22), (.06, -.06, -2.02), (.22, .04, -1.98), (.32, .16, -2.12)]
    for a, b in zip(q, q[1:]): arch = smin(arch, cap(P, a, b, .10), .03)
    D = smin(D, arch, .05); D = smin(D, cap(P, (.14, -.26, -2.52), (.24, -.16, -2.20), .085), .05); D = smin(D, cap(P, (-.26, -.08, -2.55), (-.24, -.04, -2.0), .080), .05)
    groove = np.abs((P[..., 0] - .10) * .85 + (P[..., 2] + 2.85) * .38 + .03 * np.sin(P[..., 2] * 14)); D += .022 * np.exp(-(groove / .035) ** 2) * (P[..., 1] < -.1)
    v, f, n = mesh(D, lo, s); v, n = smooth(v, f, 4); return v, f, n


def heart(parent=None):
    m = mat('heart', (.42, .035, .03), .30, sss=.2, coat=.5, bump=(9, .35, 'noise'), ssss=.08); v, f, n = heart_mesh(); return obj('heart', v, f, m, n, parent=parent)


def brain_mesh(s=.025):
    lo, hi = (-.92, -.95, -.55), (.92, 1.05, 1.15); P = grid(lo, hi, s); X = np.abs(P[..., 0]); Q = P.copy(); Q[..., 0] = X
    D = ell(Q, (.34, .05, .42), (.40, .80, .55)); D = smin(D, ell(Q, (.44, -.12, .10), (.28, .48, .26)), .10)
    N = np.sin(15 * noise3(P, 2.6, 11, 1) + 5 * noise3(P, 2.0, 4, 1) + P[..., 2] * 6); D = D + .060 * np.exp(-((1 - np.abs(N)) / .22) ** 2)            # folds
    ce = ell(Q, (.24, .58, -.12), (.34, .30, .22)) + .016 * np.sin(P[..., 2] * 75); D = np.minimum(D, ce); D = smin(D, cap(P, (0, .22, .05), (0, .30, -.70), .16, .105), .06)
    v, f, n = mesh(D, lo, s); v, n = smooth(v, f, 3); return v, f, n


def nerves(seed=5):
    """spinal cord with branches to shoulders, arms and chest. returns polylines"""
    R = np.random.default_rng(seed); L = []; sp = np.array([(0, .30 + .10 * np.sin(z * 1.4), z) for z in np.linspace(-.6, -4.6, 40)]); L.append((sp, .055))
    for k in range(15):
        z = -1.15 - .23 * k
        for x in (-1, 1):
            p = [np.array((0, .32, z))]; d = np.array((x * 1., -.05, .10 if k < 5 else -.30)); ln = 9 if k > 4 else 14
            for j in range(ln): d = d + np.array((0, -.10 if j > 3 else .02, -.13 if k < 5 and j > 5 else -.02)) + R.normal(0, .10, 3); d /= np.linalg.norm(d); p.append(p[-1] + d * .125)
            L.append((np.array(p), .020 if k < 5 else .014))
            for b in (4, 7):
                if b < len(p):
                    q = [p[b]]; d2 = d + R.normal(0, .5, 3)
                    for j in range(5): d2 = d2 + R.normal(0, .18, 3) + (0, 0, -.12); d2 /= np.linalg.norm(d2); q.append(q[-1] + d2 * .10)
                    L.append((np.array(q), .008))
    return L


def polytube(L, sides=6):
    V, Pa, r = [], [], []
    for p, rad in L:
        for j, x in enumerate(p): V.append(x); Pa.append(len(V) - 2 if j else -1); r.append(rad * (1 - .5 * j / len(p)))
    V, Pa, r = np.array(V, f4), np.array(Pa), np.array(r); vs, fs = [], []; a = np.linspace(0, 2 * np.pi, sides, endpoint=False); k = 0
    for i in range(len(V)):
        if Pa[i] < 0: continue
        p, q = V[Pa[i]], V[i]; d = q - p; d /= np.linalg.norm(d) + 1e-9; u = np.cross(d, (.2, 1, .31)); u /= np.linalg.norm(u); w = np.cross(d, u); ring = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w; vs += [p + ring * r[Pa[i]], q + ring * r[i]]; o = np.arange(sides); n_ = (o + 1) % sides; fs.append(np.stack([k + o, k + n_, k + sides + n_, k + sides + o], 1)); k += 2 * sides
    return np.concatenate(vs).astype(f4), np.concatenate(fs).astype(np.int32)


# ---------- blood ----------
def rbc_mesh(n=56, m=28):
    """red blood cell: the real biconcave disc shape"""
    r = np.sin(np.linspace(0, np.pi / 2, m)); z = .5 * np.sqrt(np.clip(1 - r * r, 0, 1)) * (.207 + 2.003 * r ** 2 - 1.123 * r ** 4) * 1.15; pr = np.concatenate([np.stack([r, z], 1), np.stack([r, -z], 1)[-2::-1]]); a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    v = np.stack([pr[:, None, 0] * np.cos(a), pr[:, None, 0] * np.sin(a), np.repeat(pr[:, 1:], n, 1)], -1).reshape(-1, 3); K = len(pr); i, j = np.meshgrid(np.arange(K - 1), np.arange(n), indexing='ij'); f = np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n], -1).reshape(-1, 4); return v, f


def inst(name, me, m, loc, rot=(0, 0, 0), sc=1.):
    o = bpy.data.objects.get(name)
    if o is None:
        if not me.materials: me.materials.append(m)
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = (sc,) * 3 if np.isscalar(sc) else sc; return o


def rmesh(name, v, f, m): me = bpy.data.meshes.new(name); setmesh(me, v, f); me.materials.append(m); return me


def hb_unit(seed, s=.05):
    """one of haemoglobin's four parts: a lumpy folded protein blob with a pocket for the haem"""
    R = np.random.default_rng(seed); lo, hi = (-1.45,) * 3, (1.45,) * 3; P = grid(lo, hi, s); D = ell(P, (0, 0, 0), (.88, .80, .88)); p = R.normal(0, 1, 3); p = p / np.linalg.norm(p) * .7
    for k in range(26):                                          # coiled chain on the surface
        q = p + R.normal(0, .55, 3); q = q / np.linalg.norm(q) * R.uniform(.72, .92); D = smin(D, cap(P, p, q, .20, .20), .06); p = q
    D = smax(D, -ell(P, (0, -1.02, 0), (.46, .50, .46)), .08); v, f, n = mesh(D, lo, s); v, n = smooth(v, f, 2); return v, f, n
