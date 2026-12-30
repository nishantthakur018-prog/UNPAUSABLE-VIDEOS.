"""The friend: one cartoon character sculpted from smooth maths shapes (signed distance fields), so every expression is a real new sculpt.
Units: head about 2 high, head centre at 0,0,0, face looks to -Y, Z up. Same numbers in every scene = same person in every scene."""
import numpy as np
from skimage.measure import marching_cubes
f4 = np.float32
SKIN, LIP, RED, SICK = [np.array(c, f4) for c in ((.80, .47, .33), (.62, .24, .20), (.86, .30, .22), (.50, .58, .34))]
EYE = np.array([[-.375, -.76, .10], [.375, -.76, .10]], f4); ER = .315


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k): return -smin(-a, -b, k)


def ell(P, c, r):
    q = (P - np.array(c, f4)) / np.array(r, f4); n = np.sqrt((q * q).sum(-1)); g = np.sqrt(((q / np.array(r, f4)) ** 2).sum(-1))
    return n * (n - 1) / (g + 1e-6)


def cap(P, a, b, r0, r1=None):
    a, b = np.array(a, f4), np.array(b, f4); d = b - a; h = np.clip(((P - a) @ d) / (d @ d), 0, 1); r1 = r0 if r1 is None else r1
    return np.linalg.norm(P - a - h[..., None] * d, axis=-1) - (r0 + (r1 - r0) * h)


def grid(lo, hi, s):
    ax = [np.arange(a, b, s, f4) for a, b in zip(lo, hi)]; return np.stack(np.meshgrid(*ax, indexing='ij'), -1)


def mesh(D, lo, s):
    v, f, n, _ = marching_cubes(D, 0, spacing=(s, s, s)); return (v + np.array(lo, f4)).astype(f4), f[:, ::-1].astype(np.int32), n


def smooth(v, f, it=6):
    """Taubin smoothing: takes away grid steps, keeps the shape. returns verts + normals"""
    from scipy.sparse import coo_matrix
    n = len(v); i = np.concatenate([f[:, 0], f[:, 1], f[:, 2], f[:, 1], f[:, 2], f[:, 0]]); j = np.concatenate([f[:, 1], f[:, 2], f[:, 0], f[:, 0], f[:, 1], f[:, 2]])
    A = coo_matrix((np.ones(len(i), f4), (i, j)), (n, n)).tocsr(); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel().clip(1)[:, None]
    for k in range(it): v = v + .5 * (A @ v / d - v); v = v - .52 * (A @ v / d - v)
    a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); N = np.zeros_like(v); [np.add.at(N, f[:, q], a) for q in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; return v.astype(f4), N.astype(f4)


NEUTRAL = dict(smile=.1, wide=0., open=0., asym=0., jaw=0., lid=.12, lidlow=.0, lidasym=0., brow=0., browin=0., browasym=0., puff=0., sick=0., gaze=(0., 0.), pucker=0., teeth=1.)
EX = {
    'smug': dict(smile=.95, wide=.18, asym=.45, open=.10, lid=.36, lidlow=.22, brow=.10, browasym=.75, browin=-.25),
    'grin': dict(smile=1.0, wide=.32, asym=.10, open=.42, lid=.10, lidlow=.30, brow=.45, browin=.05),
    'huh': dict(smile=-.15, wide=-.12, open=.06, lid=.0, brow=.55, browasym=.5, browin=.25),
    'worry': dict(smile=-.65, wide=-.02, open=.10, lid=.02, brow=.35, browin=.95),
    'fear': dict(smile=-.75, wide=.16, open=.40, lid=-.08, brow=.75, browin=1.0),
    'queasy': dict(smile=-.8, wide=-.18, open=.0, lid=.46, lidlow=.22, brow=-.05, browin=.9, puff=.8, sick=.75),
    'regret': dict(smile=-.40, wide=-.08, open=.0, lid=.28, lidlow=.08, brow=.18, browin=.9),
    'sheepish': dict(smile=.45, wide=.26, open=.13, lid=.14, lidlow=.15, brow=.35, browin=.85, asym=-.12),
    'soft': dict(smile=.55, wide=.05, open=.0, lid=.18, lidlow=.16, brow=.15, browin=.35),
}


def ex(*pairs, **over):
    """blend expressions: ex(('smug',.3),('fear',.7), gaze=(x,z))"""
    out = {k: (np.array(v, f4) if isinstance(v, tuple) else v) * 0. for k, v in NEUTRAL.items()}
    w = sum(p[1] for p in pairs) or 1
    for n, a in pairs:
        e = {**NEUTRAL, **(EX.get(n, {}) if isinstance(n, str) else n)}
        for k in out: out[k] = out[k] + np.array(e[k]) * (a / w)
    out.update(over); return out


def head(e, s=.022):
    """returns verts, faces, normals, colours. The mouth is a real hole; cheeks, jaw and eyelids move the flesh around it."""
    lo, hi = (-1.32, -1.36, -1.75), (1.32, 1.16, 1.36); P = grid(lo, hi, s); X = np.abs(P[..., 0]); Q = P.copy(); Q[..., 0] = X
    sm, op, wd, jaw = float(e['smile']), float(max(e['open'], 0)), float(e['wide']), float(e['open']) * .22 + float(e['jaw'])
    pf = float(e['puff']); up = max(sm, 0)
    D = ell(P, (0, .06, .30), (.96, 1.0, .98))
    D = smin(D, ell(P, (0, -.16, -.42 - jaw * .5), (.76 + .05 * pf, .74, .62 + jaw * .4)), .42)
    D = smin(D, ell(P, (0, -.56, -.86 - jaw), (.30, .26, .20)), .30)                                     # chin
    D = smin(D, ell(Q, (.50 + .05 * up, -.62 - .05 * up, -.30 + .13 * up), (.27 + .06 * pf, .25 + .08 * up + .1 * pf, .22 + .02 * up + .08 * pf)), .22)  # cheeks
    D = smax(D, -ell(Q, (.38, -1.06, .13), (.30, .24, .26)), .20)                                       # eye sockets
    D = smin(D, ell(P, (0, -.93, .06), (.085, .16, .26)), .12)                                          # nose bridge
    D = smin(D, ell(P, (0, -1.10, -.12), (.165, .17, .135)), .09)
    D = smin(D, ell(Q, (.12, -1.00, -.15), (.085, .09, .075)), .05)
    D = smax(D, -ell(Q, (.065, -1.09, -.265), (.036, .06, .04)), .03)
    ear = smax(ell(Q, (1.0, .10, .02), (.12, .22, .29)), -ell(Q, (1.10, .02, .03), (.09, .13, .19)), .06); D = smin(D, ear, .07)
    D = smin(D, cap(P, (0, .12, -.7), (0, .22, -1.9), .40, .46), .16)                                     # neck
    # eyelids: a shell round each eye with an opening
    C = np.zeros_like(D); lidmask = np.full_like(D, 9.)
    for i, (cx, cy, cz) in enumerate(EYE):
        sgn = -1 if i == 0 else 1; up_ = np.clip(float(e['lid']) + sgn * float(e['lidasym']), -.2, 1.); low = float(e['lidlow'])
        q = P - EYE[i]; r = np.linalg.norm(q, axis=-1); sh = r - (ER + .045)
        ang = np.arctan2(q[..., 2], np.maximum(-q[..., 1], 1e-3) + np.where(q[..., 1] > 0, -9, 0) * 0)       # height angle seen from the eye centre
        tilt = float(e['browin']) * .22 * (-sgn) * q[..., 0] / ER                                          # sad/angry lid slope
        top = np.interp(up_, [-.2, 0, 1], [1.10, .86, -.30]) + tilt; bot = np.interp(low, [0, 1], [-.88, -.18])
        cut = np.minimum((top - ang), (ang - bot)) * ER; front = -q[..., 1] - .02
        shell = smax(sh, np.minimum(cut, front), .035); shell = np.maximum(shell, -(r - ER - .004)); lidmask = np.minimum(lidmask, shell)
        D = np.maximum(D, -(r - ER - .004)); D = smin(D, shell, .035)
        D = np.maximum(D, -(r - ER - .004))
    # mouth
    mz, hw = -.50 - .03 * sm, .30 + .16 * wd + .10 * up - .10 * float(e['pucker']); u = P[..., 0] / hw; w = u * u; asy = float(e['asym'])
    mid = mz + (.17 * sm + .0) * np.clip(w, 0, 1.6) + asy * .10 * u * (np.abs(u) < 1.4) - .05 * sm
    ho = (.024 + .24 * op) * np.sqrt(np.clip(1 - w, 0, 1)) ; dz = P[..., 2] - mid + .35 * ho
    ins = np.maximum(np.abs(dz) - ho, (np.abs(P[..., 0]) - hw)); depth = P[..., 1] + .52 + .33 * np.clip(1 - op / .08, 0, 1)
    hole = np.maximum(ins, depth); lipd = np.sqrt(np.maximum(ins + .012, 0) ** 2 + np.maximum(D, 0) ** 2)
    lip = np.where(P[..., 1] < -.4, np.sqrt((np.maximum(np.abs(dz) - ho, 0)) ** 2 + (np.maximum(np.abs(P[..., 0]) - hw * .98, 0)) ** 2 + (D * .9) ** 2) - .050 * np.clip(1.15 - w, .25, 1), 9)
    D = smin(D, lip, .055); D = smax(D, -hole, .02)
    v, f, n = mesh(D, lo, s); v, n = smooth(v, f)
    # colours
    x, y, z = v.T; ax_ = np.abs(x); c = np.repeat(SKIN[None], len(v), 0)
    def tint(m, col, a): m = (np.clip(m, 0, 1) * a)[:, None]; c[:] = c * (1 - m) + col * m
    g = lambda a, b, r: np.exp(-(((v * [0, 1, 1] + np.stack([ax_, 0 * x, 0 * x], 1)) - np.array(a)) ** 2).sum(1) / r ** 2) if b else np.exp(-((v - np.array(a)) ** 2).sum(1) / r ** 2)
    sick = float(e['sick'])
    tint(g((.56, -.72, -.24), 1, .26), RED, .38 * (1 - sick)); tint(g((0, -1.2, -.12), 0, .20), RED, .42); tint(g((1.05, .1, .0), 1, .25), RED, .35)
    tint(g((.38, -1.0, -.16), 1, .2), np.array((.55, .30, .33), f4), .20 + .45 * sick); tint(g((0, -.6, -.75), 0, .42), np.array((.55, .36, .28), f4), .16)
    tint(np.ones(len(v)) * np.clip(1.2 - np.abs(z + .1) * .5, 0, 1), SICK, .62 * sick)
    uu = x / hw; mm = mz + .17 * sm * np.clip(uu * uu, 0, 1.6) + asy * .10 * uu - .05 * sm; hh = (.024 + .24 * op) * np.sqrt(np.clip(1 - uu * uu, 0, 1)); dd = z - mm + .35 * hh
    lipm = np.clip(1 - (np.maximum(np.abs(dd) - hh, 0) - .030) / .025, 0, 1) * (np.abs(uu) < 1.0) * (y < -.5) * np.clip((1.05 - np.abs(uu)) * 5, 0, 1); tint(lipm, LIP, .62 - .2 * sick)
    inside = (np.abs(dd) < hh + .004) * (np.abs(uu) < 1) * (y > -.98 + .22 * uu * uu) * (y < -.30); c[(inside > 0) & (y > -.90 + .2 * uu * uu)] = (.09, .015, .018)
    return v, f, n, np.concatenate([c, np.ones((len(v), 1), f4)], 1)


def mouth_parts(e):
    """teeth and tongue as small smooth meshes behind the lips"""
    s = .020; lo, hi = (-.62, -1.0, -1.05), (.62, -.35, -.15); P = grid(lo, hi, s); sm, op = float(e['smile']), float(max(e['open'], 0)); up = max(sm, 0)
    hw = .30 + .16 * float(e['wide']) + .10 * up; u = P[..., 0] / hw; w = u * u; mid = -.50 - .03 * sm + .17 * sm * np.clip(w, 0, 1.6) + float(e['asym']) * .10 * u - .05 * sm; ho = (.012 + .24 * op) * np.sqrt(np.clip(1 - w, 0, 1))
    arc = np.sqrt((P[..., 0] * .92) ** 2 + (P[..., 1] + .30) ** 2) - .54; z = P[..., 2] - mid + .35 * ho
    th = np.minimum(.12, .03 + .6 * op); top = np.maximum(np.maximum(np.abs(arc) - .035, z - ho - .05), -(z - ho + th)); top = np.maximum(top, np.abs(P[..., 0]) - hw * 1.02)
    gap = .008 * np.exp(-((np.mod(P[..., 0] + .5 * .115, .115) - .0575) / .010) ** 2 * 0 - (np.minimum(np.mod(P[..., 0], .115), .115 - np.mod(P[..., 0], .115)) / .009) ** 2)
    T = mesh(top + gap, lo, s) if op > .085 and (top < 0).any() else None
    zz = -.50 - .03 * sm - .05 * sm - .35 * .25 * op - .24 * op; tg = ell(P, (0, -.66, zz + .01), (.20 + .2 * up * .4, .22, .02 + .20 * op)); G = mesh(tg, lo, s) if op > .16 and (tg < 0).any() else None
    return T, G


def _brow(e, i):
    sgn = -1 if i == 0 else 1; h = float(e['brow']) * .16 + (float(e['browasym']) * .17 if i == 1 else -float(e['browasym']) * .09); inn = float(e['browin']) * .17; pts = []
    for t in np.linspace(0, 1, 9):
        x = .13 + .53 * t; z = .500 + h + inn * (1 - t) ** 1.3 - .10 * max(float(e['browin']), 0) * t + .085 * np.sin(np.pi * min(t * 1.1, 1)) - .07 * t ** 3
        y = -1.075 + .42 * x * x + .34 * max(z - .45, 0) ** 1.35; pts.append((sgn * x, y, z,   .088 * (1 - .55 * t ** 1.7) * (.72 + .28 * min(t * 5, 1))))
    return pts


def brows(e, s=.024):
    lo, hi = (-.85, -1.3, .22), (.85, -.55, 1.12); P = grid(lo, hi, s); D = np.full(P.shape[:3], 9., f4)
    for i in (0, 1):
        p = _brow(e, i); d = np.full_like(D, 9.)
        for a, b in zip(p, p[1:]): d = np.minimum(d, cap(P, a[:3], b[:3], a[3], b[3]))
        D = np.minimum(D, d)
    D += .010 * np.sin(P[..., 0] * 95 + P[..., 2] * 60) ; m = mesh(D, lo, s); return (*smooth(m[0], m[1], 3)[:1], m[1], smooth(m[0], m[1], 3)[1])


def hair(s=.026, seed=4):
    """messy hair: a cap plus overlapping bent locks that all grow from the crown"""
    R = np.random.default_rng(seed); lo, hi = (-1.75, -1.75, -.75), (1.75, 1.6, 2.1); P = grid(lo, hi, s)
    c0 = np.array((0, .06, .30)); r0 = np.array((1.0, 1.045, 1.03)); q = P - c0.astype(f4); base = ell(P, c0, r0 * 1.03)
    line = .74 + .10 * np.cos(P[..., 0] * 2.2) - np.clip((P[..., 1] + .55) * 1.25, 0, 1.55) + .10 * np.clip(np.abs(P[..., 0]) - .55, 0, 1) * 0
    D = smax(base, (line - q[..., 2]) * .8, .10)
    crown = np.array((.12, .42, 1.0)); L = []
    for k in range(230):
        th = R.uniform(0, 2 * np.pi); ph = R.uniform(.08, 1.28) if np.sin(th) > -.3 else R.uniform(.08, .80)                 # th: direction round the head (-y = forehead)
        a = np.array((np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), np.cos(ph))); a = a + .25 * (crown / np.linalg.norm(crown)) * (1 - ph / 1.3); a /= np.linalg.norm(a)
        g = a - crown / np.linalg.norm(crown) * .9; g -= a * (g @ a); g /= np.linalg.norm(g) + 1e-6; sw = np.cross(a, g); g = g + sw * R.normal(.25, .45); g /= np.linalg.norm(g)
        ln = R.uniform(.38, .66) * (.80 if a[1] < -.2 else .9); lift = R.uniform(.20, .60) * (1.25 if a[2] > .55 else .65); p = []
        for t in np.linspace(0, 1, 6):
            d = a + g * ln * t * 1.0; d /= np.linalg.norm(d); h = 1.0 + .02 + lift * np.sin(t * 2.05) * .42 - .05 * t
            p.append(c0 + d * r0 * h + np.array((0, -.10, -.03)) * (t ** 2) * (a[1] < 0))
        L.append((p, R.uniform(.060, .115)))
    for p, rad in L:
        mn, mx = np.min(p, 0) - .30, np.max(p, 0) + .30; ii = [slice(max(0, int((mn[j] - lo[j]) / s)), max(1, int((mx[j] - lo[j]) / s))) for j in range(3)]; ii = tuple(ii); Pp = P[ii]
        if Pp.size == 0: continue
        d = np.full(Pp.shape[:3], 9., f4)
        for j in range(5): d = smin(d, cap(Pp, p[j], p[j + 1], rad * (1 - .16 * j), rad * (1 - .16 * (j + 1)) * (.55 if j == 4 else 1)), .03)
        D[ii] = smin(D[ii], d, .018)
    return mesh(D, lo, s)


# ---------- body ----------
def rot(ax, a):
    c, s_ = np.cos(a), np.sin(a); return np.array({'x': ((1, 0, 0), (0, c, -s_), (0, s_, c)), 'y': ((c, 0, s_), (0, 1, 0), (-s_, 0, c)), 'z': ((c, -s_, 0), (s_, c, 0), (0, 0, 1))}[ax])


def hand(P, wrist, fwd, palm, curl, side, spread=.18, point=0., thumb=.5):
    """cartoon hand with 4 fingers + thumb. fwd: where the fingers point, palm: where the palm looks"""
    fwd = np.array(fwd, float); fwd /= np.linalg.norm(fwd); palm = np.array(palm, float); palm -= fwd * (palm @ fwd); palm /= np.linalg.norm(palm); lat = np.cross(palm, fwd) * side; w = np.array(wrist, float)
    B = np.stack([lat, palm, fwd], 0).astype(f4); q = (P - w.astype(f4)) @ B.T                      # x lateral (thumb side +), y palm side, z forward
    D = ell(q, (0, .0, .21), (.215, .105, .235))
    for k in range(4):
        x = .150 - .100 * k; ln = (.27, .31, .29, .22)[k]; c = curl[k] if np.ndim(curl) else curl; a = np.array((x, 0, .36)); p = a; an = 0.
        d = np.full(D.shape, 9., f4); sp = (1.5 - k) * spread * .5
        for j in range(3):
            an += c * (1.0, 1.25, .8)[j]; dv = np.array((np.sin(sp) * np.cos(an), np.sin(an), np.cos(sp) * np.cos(an))); n = p + dv * ln * (.42, .32, .26)[j]
            d = smin(d, cap(q, p, n, .066 - .006 * j, .060 - .006 * j), .02); p = n
        D = smin(D, d, .035)
    t0 = np.array((.15, .02, .10)); t1 = t0 + np.array((.16, .06 + .10 * thumb, .13)); t2 = t1 + np.array((.05 - .16 * thumb, .04 + .11 * thumb, .15)); D = smin(D, smin(cap(q, t0, t1, .080, .070), cap(q, t1, t2, .068, .056), .02), .05)
    return D


REST = dict(l=dict(el=(-1.45, -.55, -3.30), wr=(-.80, -1.55, -3.20)), r=dict(el=(1.45, -.55, -3.30), wr=(.80, -1.55, -3.20)))


def arm_default(side):
    x = 1 if side == 'r' else -1
    return dict(sh=(1.02 * x, .22, -2.0), el=(1.42 * x, -.35, -3.15), wr=(.72 * x, -1.45, -3.32), fwd=(-.55 * x, -.80, -.05), palm=(0, -.05, -1.), curl=.25, thumb=.4, spread=.18)


def body(arms, breath=0., lean=0., s=.042):
    """oversized hoodie with hood, pocket and strings. returns hoodie, hands, strings meshes"""
    lo, hi = (-2.35, -2.55, -4.75), (2.35, 1.35, -.85); P = grid(lo, hi, s); X = np.abs(P[..., 0]); Q = P.copy(); Q[..., 0] = X
    b = .03 * breath
    D = ell(P, (0, .22, -2.75), (1.12 + b, .80 + b, 1.25)); D = smin(D, ell(P, (0, .18, -3.75), (1.14, .84, 1.05)), .4)
    D = smin(D, cap(P, (-.80, .24, -1.98), (.80, .24, -1.98), .42), .35)
    D = smin(D, ell(P, (0, .26, -1.55), (.70, .58, .42)), .28)
    fold = .030 * np.sin(P[..., 2] * 7.5 + 2.2 * np.sin(P[..., 0] * 2.4) + P[..., 1] * 3) * np.clip((-2.6 - P[..., 2]) * .8, 0, 1)
    D += fold
    # neck opening + hood lying on the back
    D = smax(D, -ell(P, (0, -.02, -1.10), (.50, .52, .55)), .10)
    ang = np.arctan2(P[..., 1] - .12, P[..., 0]); rr = np.sqrt((P[..., 0] * .86) ** 2 + (P[..., 1] - .12) ** 2); back = np.clip((np.sin(ang) + 1) / 2, 0, 1)
    ztube = -1.42 + .26 * back - .10 * (1 - back) ** 2 * 2; tube = np.sqrt((rr - (.60 + .14 * back)) ** 2 + ((P[..., 2] - ztube) * .85) ** 2) - (.150 + .13 * back)
    tube += .018 * np.sin(ang * 9 + P[..., 2] * 6); D = smin(D, tube, .06)
    D = smin(D, ell(P, (0, .92, -1.72), (.66, .36, .60)), .16)
    pk = smax(ell(P, (0, -.50, -3.55), (.78, .26, .50)), -(P[..., 2] + 4.1), .05); D = smin(D, pk, .03)
    H = np.full(D.shape, 9., f4)
    for k, side in (('l', -1), ('r', 1)):
        a = {**arm_default(k), **arms.get(k, {})}; sh, el, wr = [np.array(a[j], float) for j in ('sh', 'el', 'wr')]; u = wr - el; u /= np.linalg.norm(u)
        d1 = cap(P, sh, el, .42, .36); d2 = cap(P, el, wr - u * .10, .37, .27); A = smin(d1, d2, .16)
        t = np.clip(((P - el.astype(f4)) @ u.astype(f4)), -.5, 1.4); nearel = np.exp(-(np.linalg.norm(P - el.astype(f4), axis=-1) / .55) ** 2)
        A += .030 * np.sin(t * 17 + P[..., 0] * 2) * (.35 + nearel) + .016 * np.sin(((P - sh.astype(f4)) @ (el - sh).astype(f4)) * 9 + P[..., 1] * 4)
        D = smin(D, A, .13)
        cuff = cap(P, wr - u * .13, wr + u * .03, .215, .205); D = smin(D, cuff, .02)
        D = smax(D, -cap(P, wr, wr + u * .3, .155), .02)
        H = np.minimum(H, smin(hand(P, wr + u * .06, a['fwd'], a['palm'], a['curl'], -side, a['spread'], thumb=a['thumb']), cap(P, wr - u * .12, wr + u * .10, .125, .13), .06))
    ls = (-.45, -.85, -2.72); P = grid(ls, (.45, -.50, -1.55), .022)
    strings = np.minimum(*[smin(cap(P, (x * .30, -.62, -1.66), (x * (.33 + .02 * k), -.68, -2.05), .030), cap(P, (x * (.33 + .02 * k), -.68, -2.05), (x * .30, -.70, -2.42 - .12 * k), .030), .02) for k, x in enumerate((-1, 1))])
    strings = np.minimum(strings, np.minimum(*[cap(P, (x * .30, -.70, -2.40 - .12 * k), (x * .30, -.70, -2.52 - .12 * k), .042) for k, x in enumerate((-1, 1))]))
    return mesh(D, lo, s), mesh(H, lo, s) if (H < 0).any() else None, mesh(strings, ls, .022)
