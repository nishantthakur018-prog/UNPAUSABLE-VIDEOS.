"""The 3D pictures (no text). film.py <out> <width> <samples> stills t,t | seq from to step
Every shot is a class: setup() builds the set once, draw(t) moves everything. Times come from audio/times.json (made from the recorded voice)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import anatomy as A, friend as F; from mathutils import noise as mn
HERE = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(HERE + '/../audio/times.json')); L = T['line']; W = T['word']; OUT, WD, SP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(OUT, exist_ok=True)
ss = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (x - a) / (b - a)))); eo = lambda a, b, x: 1 - (1 - min(1, max(0, (x - a) / (b - a)))) ** 3
mix = lambda a, b, k: tuple(np.array(a) * (1 - k) + np.array(b) * k); wob = lambda t, s, f=1.: mn.noise((t * f, s * 7.3, 0)); bump_ = lambda t, c, w: np.exp(-((t - c) / w) ** 2)
def beat(t, bpm=70): p = (t * bpm / 60) % 1; return np.exp(-(p / .09) ** 2) + .6 * np.exp(-((p - .26) / .08) ** 2)
def blink(t, times): return max([0] + [np.exp(-((t - b) / .055) ** 4) for b in times])
def mood(t, keys):
    """keys: (time, expression name). smooth change in .22 s with a small overshoot"""
    i = max([0] + [k for k, x in enumerate(keys) if x[0] <= t]); n = keys[i][1]
    if i == 0: return F.ex((n, 1))
    q = min(1, (t - keys[i][0]) / .26); k = 1 + 2.2 * (q - 1) ** 3 + 1.2 * (q - 1) ** 2; return F.ex((keys[i - 1][1], 1 - k), (n, k))


# ---------- the desk and the hundred cigarettes ----------
DZ = -3.62
def pack_mat():
    import cv2
    p = OUT + '/_pack_%d.png' % os.getpid(); im = np.full((680, 440, 3), (52, 74, 82), 'u1'); im[:300] = (40, 48, 52); cv2.putText(im, 'WARNING', (62, 90), 2, 2.0, (225, 228, 230), 4, 16)
    for i, s in enumerate(('SMOKING', 'DAMAGES', 'YOUR LUNGS')): cv2.putText(im, s, (62 if i < 2 else 34, 150 + i * 56), 2, 1.75 if i < 2 else 1.55, (225, 228, 230), 3, 16)
    cv2.putText(im, '20 CIGARETTES', (92, 610), 2, 1.0, (150, 165, 172), 2, 16); cv2.imwrite(p, im); m = mat('pack', (.2, .2, .17), .45); t = m.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(p); n.image.pack(); os.remove(p); t.links.new(n.outputs[0], t.nodes['Principled BSDF'].inputs[0]); return m


def build_pack(name, m, parent):
    """flat pack lying down: big face up, side to camera shows the warning too"""
    w, d, h = .98, .62, .25; import bmesh; o = cube(name, (w, d, h), (0, 0, 0), m, .025, parent=parent); me = o.data; uv = me.uv_layers.new(); 
    for p in me.polygons:
        n = p.normal
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = ((c.x / w + .5) * .98 + .01, .56 + (c.z / h + .5) * .43) if abs(n.y) > .6 else ((c.x / w + .5), .02 + (c.y / d + .5) * .4)
    return o


class Desk:
    def __init__(s, room=True, tower=True):
        s.tw = bpy.data.objects.new('tower', None); bpy.context.collection.objects.link(s.tw); wood = mat('wood', (.115, .060, .036), .38, coat=.25, bump=(14, .18, 'noise')); cube('desk', (11, 7.6, .22), (0, -4.65, DZ - .11), wood, .05)
        if tower:
            pm = pack_mat(); R = np.random.default_rng(3)
            for i in range(5): o = build_pack('pk%d' % i, pm, s.tw); o.location = (1.18 + R.normal(0, .03), -2.35 + R.normal(0, .03), DZ + .125 + i * .253); o.rotation_euler = (0, 0, R.normal(-.10, .09))
            paper, filt, tob = mat('paper', (.80, .79, .75), .7), mat('filter', (.50, .29, .12), .75, bump=(60, .3, 'noise')), mat('tob', (.12, .06, .025), .9, bump=(40, 1., 'noise')); a = np.linspace(0, 2 * np.pi, 14, endpoint=False); r = .044; ln = .98
            pts = sorted([((i + .5 * (j % 2)) * r * 2.04, j * r * 1.77) for i in range(-8, 9) for j in range(-8, 9)], key=lambda p: p[0] ** 2 + p[1] ** 2)[:100]
            for nm, z0, z1, m, rr in (('cp', 0, ln * .72, paper, r), ('cf', ln * .72, ln, filt, r * 1.01)):
                vs, fs = [], []
                for k, (x, y) in enumerate(pts):
                    b = len(vs) * 28; h = R.normal(0, .018); ring = np.stack([np.cos(a) * rr + x, np.sin(a) * rr + y], 1); vs.append(np.concatenate([np.c_[ring, np.full(14, z0 + h)], np.c_[ring, np.full(14, z1 + h)]])); o = np.arange(14); q = (o + 1) % 14; fs.append(np.stack([b + o, b + q, b + 14 + q, b + 14 + o], 1)); c = np.stack([b + 14 + o[:-2] * 0, b + 14 + o[1:-1], b + 14 + o[2:], b + 14 + o[2:]], 1)
                    fs.append(np.stack([np.full(6, b + 14), b + 15 + 2 * np.arange(6), b + 16 + 2 * np.arange(6), b + 14 + (17 - 14 + 2 * np.arange(6)) % 14], 1))
                ob = obj(nm, np.concatenate(vs), np.concatenate(fs), m, parent=s.tw); ob.location = (-1.12, -2.35, DZ + .02); [setattr(p, 'use_smooth', len(set(p.vertices)) == 4 and abs(p.normal.z) < .5) for p in ob.data.polygons]
            v, f = tube_ring(.535, .030, .10); o = obj('band', v, f, mat('band', (.62, .06, .05), .5), parent=s.tw); o.location = (-1.12, -2.35, DZ + .42)
            for i, (x, y, z) in enumerate(((-.15, -3.05, .4), (.30, -2.85, 1.9), (-.42, -2.75, 2.7))):
                for nm, z0, z1, m in (('sp', -.5, .22, paper), ('sf', .22, .5, filt)): v, f = A.polytube([(np.array([(z0, 0, 0), (z1, 0, 0)]), .044)], 14); f = f[:]; o = obj('%s%d' % (nm, i), v, f, m, parent=s.tw); o.location = (x, y, DZ + .045); o.rotation_euler = (0, 0, z)
        if room:
            wall = mat('wall', (.030, .042, .085), .8, bump=(5, .15, 'noise')); cube('wall', (16, .2, 14), (0, 4.2, 0), wall, 0); sh = mat('shelf', (.10, .055, .035), .5); cube('shelf', (4.6, .8, .12), (-2.6, 3.7, .35), sh, .02); cube('shelf2', (3.6, .8, .12), (3.2, 3.7, 1.5), sh, .02); R = np.random.default_rng(8); x = -4.4
            for i in range(11): w = R.uniform(.14, .28); h = R.uniform(.7, 1.1); cube('bk%d' % i, (w, .5, h), (x + w / 2, 3.65, .41 + h / 2), mat('bk%d' % (i % 5), [(.35, .10, .08), (.06, .16, .24), (.34, .22, .06), (.12, .08, .25), (.3, .3, .3)][i % 5], .7), .015, (0, R.normal(0, .02), 0)); x += w + .02
            cube('poster', (1.7, .05, 2.2), (2.7, 4.05, -.6), mat('poster', (.10, .30, .36), .6), .01); cube('led', (9, .05, .05), (0, 4.0, 3.0), emis('led', VIO, 9), 0); v, f = tube_ring(.28, .28, .5); o = obj('pot', v, f, mat('pot', (.45, .20, .12), .7)); o.location = (2.4, 3.6, 1.8)
            leaf = mat('leaf', (.05, .20, .09), .5, sss=.1); R = np.random.default_rng(2)
            for i in range(9): an = i * .7; v, f = leafmesh(); o = obj('lf%d' % i, v, f, leaf); o.location = (2.4, 3.6, 1.95); o.rotation_euler = (R.uniform(.2, .8), 0, an); o.scale = (1, 1, R.uniform(.9, 1.4))
            me = bpy.data.meshes.new('bulb'); import bmesh; b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=24, v_segments=16, radius=.34); b.to_mesh(me); b.free(); o = bpy.data.objects.new('bulb', me); me.materials.append(emis('bulb', (1, .62, .30), 14)); bpy.context.collection.objects.link(o); o.location = (-3.5, 3.4, -.85); s.bulb = o
        s.k = area('k', (-4.2, -5.2, 2.6), (0, -.8, -1.2), 2.6, 640, (1, .80, .60)); s.r = area('r', (4.2, 2.4, 1.6), (0, 0, -.8), 1.8, 560, CYAN); s.l = area('l', (-4.0, 2.4, .4), (0, 0, -1), 1.8, 380, VIO); s.f = area('f', (3.2, -6, -.5), (0, 0, -1), 4.5, 170, (.75, .85, 1)); s.base = [x.data.energy for x in (s.k, s.r, s.l, s.f)]; s.wl = area('wl', (0, 1.8, 3.2), (0, 4.2, .2), 3.5, 130, VIO)

    def light(s, k):
        """k 1 = normal evening light, 0 = nearly dark"""
        for x, b, m in zip((s.k, s.r, s.l, s.f), s.base, (.06, .5, .5, .12)): x.data.energy = b * (m + (1 - m) * k)


def tube_ring(r, th, h, n=40):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); pr = [(r, -h / 2), (r + th * .4, -h / 2), (r + th * .4, h / 2), (r, h / 2)]; v = np.concatenate([np.stack([np.cos(a) * x, np.sin(a) * x, 0 * a + z], 1) for x, z in pr]); f = []
    for k in range(4): i = np.arange(n); j = (i + 1) % n; b, c = k * n, ((k + 1) % 4) * n; f.append(np.stack([b + i, b + j, c + j, c + i], 1))
    return v, np.concatenate(f)
def leafmesh():
    u = np.linspace(0, 1, 10); v = []; f = []
    for i, x in enumerate(u): w = .16 * np.sin(np.pi * x ** .8) + .004; y = .55 * x ** 2; z = 1.0 * x - .35 * x ** 3; v += [(-w, y + .05 * (w > .05), z), (0, y, z), (w, y + .05, z)]; f += [(3 * i - 3, 3 * i - 2, 3 * i + 1, 3 * i), (3 * i - 2, 3 * i - 1, 3 * i + 2, 3 * i + 1)] if i else []
    return np.array(v), np.array(f)


ELB = lambda x, wr, **k: dict(wr=wr, **k)
ARMS = {   # hand poses
    'desk': dict(l=dict(el=(-1.52, -.45, -3.20), wr=(-.52, -1.28, -3.42)), r=dict(el=(1.52, -.45, -3.20), wr=(.52, -1.28, -3.42))),
    'proud': dict(l=dict(el=(-1.70, -.50, -3.00), wr=(-1.95, -1.55, -2.55), fwd=(-.10, -.45, 1), palm=(.75, -.55, 0), curl=.10, spread=.34, thumb=.1), r=dict(el=(1.70, -.50, -3.00), wr=(1.98, -1.45, -2.45), fwd=(.10, -.45, 1), palm=(-.75, -.55, 0), curl=.10, spread=.34, thumb=.1)),
    'chest': dict(l=dict(el=(-1.60, -.70, -3.05), wr=(-.62, -1.12, -2.62), fwd=(1, .10, .30), palm=(.1, 1, 0), curl=.16), r=dict(el=(1.52, -.45, -3.20), wr=(.60, -1.28, -3.42))),
    'belly': dict(l=dict(el=(-1.62, -.70, -3.20), wr=(-.70, -1.10, -3.18), fwd=(1, .10, .05), palm=(.1, 1, 0), curl=.22), r=dict(el=(1.62, -.70, -3.20), wr=(.74, -1.16, -3.05), fwd=(-1, .10, .05), palm=(-.1, 1, 0), curl=.22)),
    'away': dict(l=dict(el=(-1.72, -.55, -3.05), wr=(-1.72, -1.45, -2.45), fwd=(-.25, -.30, 1), palm=(.1, -1, .05), curl=.12, spread=.40, thumb=.1), r=dict(el=(1.72, -.55, -3.05), wr=(1.72, -1.45, -2.40), fwd=(.25, -.30, 1), palm=(-.1, -1, .05), curl=.12, spread=.40, thumb=.1)),
    'side': dict(l=dict(el=(-1.62, .12, -3.25), wr=(-1.74, -.30, -4.45), fwd=(0, -.2, -1), palm=(1, 0, 0)), r=dict(el=(1.62, .12, -3.25), wr=(1.74, -.30, -4.45), fwd=(0, -.2, -1), palm=(-1, 0, 0))),
    'stop': dict(l=dict(el=(-1.70, -.70, -3.05), wr=(-1.55, -1.85, -2.35), fwd=(-.05, -.10, 1), palm=(.1, -1, .05), curl=.05, spread=.30, thumb=.1), r=dict(el=(1.70, -.70, -3.05), wr=(1.55, -1.85, -2.35), fwd=(.05, -.10, 1), palm=(-.1, -1, .05), curl=.05, spread=.30, thumb=.1)),
    'wave': dict(l=dict(el=(-1.52, -.45, -3.20), wr=(-.52, -1.28, -3.42)), r=dict(el=(1.60, -.55, -3.15), wr=(.98, -1.50, -2.40), fwd=(.12, -.10, 1), palm=(-.1, -1, .05), curl=.08, spread=.32, thumb=.1)),
    'point': dict(l=dict(el=(-1.52, -.45, -3.20), wr=(-.52, -1.28, -3.42)), r=dict(el=(1.62, -.80, -2.95), wr=(1.05, -2.05, -2.15), fwd=(-.22, -1, .12), palm=(-.5, 0, -1), curl=[.02, 1.25, 1.3, 1.3], thumb=.9)),
}
def arms_mix(a, b, k):
    A_, B_ = ARMS[a], ARMS[b]; o = {}
    for sd in 'lr':
        x, y = {**F.arm_default(sd), **A_[sd]}, {**F.arm_default(sd), **B_[sd]}; o[sd] = {j: (np.round(np.array(x[j], float) * (1 - k) + np.array(y[j], float) * k, 3).tolist() if np.ndim(x[j]) or np.ndim(y[j]) else round(x[j] * (1 - k) + y[j] * k, 3)) for j in x}
    return o


def head_move(t, amp=1.): return dict(tilt=(.030 * amp * wob(t, 1, .9), .035 * amp * wob(t, 2, .8), .07 * amp * wob(t, 3, .7)), shift=(.02 * wob(t, 4), 0, .012 * wob(t, 5)))


C0, T0, LN0 = (-.62, -6.5, -2.05), (-.22, -1.0, -1.28), 31
class Hook:
    """close grin -> pull back over the hundred cigarettes -> his chest answers"""
    def setup(s): s.fr = Friend(); s.d = Desk(); s.c = W['his']; s.mark = {}
    def camera(s, t):
        k = ss(0, 2.4, t); k2 = ss(s.c - .1, L[1][1], t); q = mix(C0, (.35, -10.4, -.55), k); q = mix(q, (.10, -8.6, -1.1), k2); l = mix(T0, (0, -1.0, -1.62), k); l = mix(l, (0, -.6, -1.75), k2); return q, l, LN0 + (40 - LN0) * k + 6 * k2
    def draw(s, t, x=False):
        a = s.c; e = mood(t, [(-1, 'grin'), (.55, 'smug'), (a + .30, 'huh'), (a + 1.15, 'fear')]); bl = blink(t, (1.55, a + .32)); e['lid'] = e['lid'] * (1 - bl) + bl; dn = ss(a + .25, a + .5, t) * (1 - ss(a + 1.7, a + 1.95, t)); e['gaze'] = (.10 * wob(t, 9), -.42 * dn)
        h = head_move(t); nod = .13 * bump_(t, W['big'] + .1, .16); lift = -.10 * (1 - ss(a, a + .3, t)); h['tilt'] = (h['tilt'][0] + nod + lift + .34 * dn, h['tilt'][1] + .08 * (1 - ss(a, a + .3, t)), h['tilt'][2] - .10 * (1 - ss(a, a + .3, t))); jump = .10 * bump_(t, a + .34, .10); h['shift'] = (h['shift'][0], h['shift'][1], jump)
        k = ss(a + .1, a + .55, t); am = arms_mix('proud', 'away', round(k, 2)); s.fr.pose(e, am, **h, breath=round(.5 * np.sin(t * 2), 1)); s.d.light(1 - .72 * ss(a - .05, a + .25, t)); c, l, ln = s.camera(t); cam(c, l, ln, focus=(0, -1.6, -.9), fstop=3.2); s.mark = dict(chest=(0, -.6, -2.55))


class Pile:
    """low over the desk: the pile is huge, he peeks over it and swallows"""
    def setup(s): s.fr = Friend(); s.d = Desk()
    def draw(s, t):
        a, i, b = L[2][0] - .35, W['sitting'], W['what'] - .16; e = mood(t, [(a - 1, 'huh'), (a + 1.0, 'grin'), (i - .15, 'worry'), (i + .75, 'fear')]); bl = blink(t, (a + .9, i - .1)); e['lid'] = e['lid'] * (1 - bl) + bl; dn = 1 - ss(a + .8, a + 1.1, t) + ss(i - .1, i + .15, t) * (1 - ss(i + .6, i + .8, t)); e['gaze'] = (-.30 * dn, -.34 * dn); gulp = bump_(t, i + .5, .12); e['puff'] = e['puff'] + .3 * gulp
        h = head_move(t); h['tilt'] = (h['tilt'][0] + .16 * dn + .10 * gulp, h['tilt'][1] - .06, h['tilt'][2] - .22 * dn); h['shift'] = (0, 0, -.16 * ss(i - .1, i + .3, t) + .07 * gulp); s.fr.pose(e, ARMS['desk'], **h); s.d.light(.80); k = ss(a, b, t); f = ss(a + .35, a + .95, t); cam((-1.55 + .75 * k, -5.9 + .25 * k, -2.75 + .12 * k), (-.62 + .22 * k, -1.0, -1.62), 33, focus=(-1.1 * (1 - f), -2.6 * (1 - f) - .9 * f, -3.0 * (1 - f) - .1 * f), fstop=1.1)


class XBody:
    """the same body as glass: lungs, windpipe, heart, brain, nerves"""
    def setup(s, brain=False, nerve=False):
        s.fr = Friend(); s.lm = lm = A.lung_mat('lung', (.60, .19, .18)); s.L = A.lungs('L', lm); s.V, s.Pa, s.r, s.dep = A.tree(); v, f = A.tubes(s.V, s.Pa, s.r, 10); s.air = obj('air', v, f, mat('airm', (.72, .47, .36), .4, sss=.2, coat=.3)); s.h = A.heart(); s.ring = []
        rm = mat('ringm', (.80, .66, .55), .4, coat=.3)
        for i in range(11): v, f = tube_ring(.128, .055, .045, 24); o = obj('rg%d' % i, v, f, rm); o.location = (0, .0 + .05 * i / 11, -1.02 - .083 * i); s.ring.append(o)
        for n in ('hoodie', 'cords'): pass
        s.x = xray('xb', CYAN, 1.05, .012); s.xh = xray('xh', CYAN, .9, .012); world((.004, .010, .022), 1.0)
        s.k = area('k', (-3.2, -6, .5), (0, 0, -2.6), 3, 330, (1, .88, .78)); s.r_ = area('r', (4, 2.5, -1), (0, 0, -2.6), 2, 420, CYAN); area('l', (-4, 2, -1), (0, 0, -2.6), 2, 320, VIO)
        if nerve or brain:
            v, f, n = A.brain_mesh(); s.b = obj('brain', v, f, mat('brainm', (.60, .30, .30), .36, sss=.2, coat=.4), n); s.nl = A.nerves(); v, f = A.polytube(s.nl); s.n = obj('nerves', v, f, emis('nerve', VIO, .8))
        s.parts = None
    def glass(s):
        for n, m in (('hoodie', s.x), ('head', s.xh), ('hands', s.xh), ('hair', s.xh)): o = bpy.data.objects[n]; o.data.materials.clear(); o.data.materials.append(m)
        for n in ('cords', 'brows', 'teethm', 'tonguem', 'eye0', 'eye1'): bpy.data.objects[n].hide_render = True
    def beatheart(s, t, bpm=70): b = beat(t, bpm); s.h.scale = (1 + .045 * b,) * 3; c = Vector((.1, -.16, -2.8)); s.h.location = c * (-.045 * b)
    def breathe(s, t, amp=1.):
        k = .022 * amp * np.sin(t * 2.1)
        for o, sd in zip(s.L, (-1, 1)): c = Vector((.55 * sd, .12, -2.0)); o.scale = (1 + k, 1 + k, 1 + k * .6); o.location = c - Vector((c.x * (1 + k), c.y * (1 + k), c.z * (1 + .6 * k)))


class HookX(XBody):
    """glass version of the hook camera, seen only through the glowing hole in post"""
    def setup(s): super().setup(); s.hk = Hook()
    def draw(s, t):
        s.hk.c = W['his']; am = arms_mix('proud', 'away', round(ss(s.hk.c + .1, s.hk.c + .55, t), 2)); s.fr.pose(F.ex(('huh', 1)), am, qb=.05); s.glass(); s.beatheart(t, 95); s.breathe(t); c, l, ln = Hook.camera(s.hk, t); cam(c, l, ln)


class Chest(XBody):
    """push into the see-through chest"""
    def draw(s, t):
        a, b = W['what'] - .16, L[3][0]; s.fr.pose(F.ex(('worry', 1)), arms_mix('away', 'side', round(ss(a + .25, a + 1.1, t), 2)), qb=.05, **head_move(t)); s.glass(); s.beatheart(t, 88); s.mark = dict(lung=(-.75, -.3, -2.6), heart=(.25, -.45, -2.95), pipe=(.1, -.1, -1.45)); s.breathe(t); k = ss(a, b, t); an = .34 * k
        d = 8.6 - 2.6 * k; cam((d * np.sin(an), -d * np.cos(an), -1.1 - 1.25 * k), (0, 0, -1.75 - .75 * k), 46 + 6 * k)


def puffs(P, size, seed=0, cam_o=None):
    """camera facing soft smoke cards at points P. returns verts, faces, uvs"""
    M = np.array(cam_o.matrix_world.to_3x3()); R = np.random.default_rng(seed); an = R.uniform(0, 6.28, len(P)); u, w = M[:, 0], M[:, 1]; v = []; 
    for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)): c, s_ = np.cos(an), np.sin(an); x = (sx * c - sy * s_) * size; y = (sx * s_ + sy * c) * size; v.append(P + x[:, None] * u + y[:, None] * w)
    v = np.stack(v, 1).reshape(-1, 3); return v, np.arange(len(v)).reshape(-1, 4)
def smoke_mat(col=(.20, .17, .13), dens=.42):
    m = bpy.data.materials.new('smoke'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; Lk = t.links.new; uv = N('ShaderNodeUVMap'); g = N('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (-1, -1, 0); mp.inputs['Scale'].default_value = (2, 2, 2)
    Lk(uv.outputs[0], mp.inputs[0]); Lk(mp.outputs[0], g.inputs[0]); geo = N('ShaderNodeNewGeometry'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 5.; n.inputs['Detail'].default_value = 4; Lk(geo.outputs['Position'], n.inputs[0]); r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .38; r.inputs['From Max'].default_value = .68; Lk(n.outputs[0], r.inputs[0])
    x = N('ShaderNodeMath'); x.operation = 'MULTIPLY'; Lk(g.outputs[1], x.inputs[0]); Lk(r.outputs[0], x.inputs[1]); y = N('ShaderNodeMath'); y.operation = 'MULTIPLY'; y.inputs[1].default_value = dens; Lk(x.outputs[0], y.inputs[0]); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = 1.; tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); Lk(y.outputs[0], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(e.outputs[0], mx.inputs[2]); o = N('ShaderNodeOutputMaterial'); Lk(mx.outputs[0], o.inputs[0]); return m
def cards(name, v, f, m):
    o = obj(name, v, f, m); uv = o.data.uv_layers.get('UVMap') or o.data.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.tile(np.array(((0, 0), (1, 0), (1, 1), (0, 1)), 'f4'), (len(f), 1)).ravel()); o.visible_shadow = False; return o


class Lungs(XBody):
    """dirty smoke goes down the airways; then the lungs show what they think about it"""
    def setup(s):
        super().setup(); s.sm = smoke_mat((.21, .155, .092), .72); bpy.context.scene.cycles.transparent_max_bounces = 40; s.gl = xray('lg', (.90, .30, .28), .9, .03, power=2.0); R = np.random.default_rng(1); leaves = [i for i in range(len(s.V)) if i not in set(s.Pa)]; s.path = []
        for i in R.choice(leaves, 150):
            p = []; 
            while i >= 0: p.append(s.V[i]); i = s.Pa[i]
            p = np.array(p[::-1]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s.path.append((p, d, R.uniform(0, 1), R.normal(0, .035, 3), R.uniform(.8, 1.3)))
        import bmesh; s.ey = []; em = eye_mat(); lidm = mat('lidm', (.50, .13, .13), .4, sss=.2, coat=.3); dark = mat('mo', (.10, .012, .015), .5)
        def ball_(n, m, half=0, r=1.):
            b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=40, v_segments=28, radius=r, matrix=Matrix.Rotation(math.pi / 2, 4, 'Y'))
            if half: bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, half), clear_inner=True)
            me = bpy.data.meshes.new(n); b.to_mesh(me); b.free(); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(m); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); return o
        for x in (-1, 1):
            for e in (-1, 1): s.ey.append((ball_('le', em), ball_('lu', lidm, 1, 1.12), ball_('ld', lidm, -1, 1.12), x, e))
        s.mo = []
        for x in (-1, 1): v, fc = A.polytube([(np.array([(-.13, .02, -.03 * (x > 0)), (-.06, -.01, .012), (.06, -.01, .010), (.13, .02, -.025)]), .021)], 10); s.mo.append((obj('mo%d' % x, v, fc, dark), x))
    def draw(s, t):
        a, b = L[3][0], L[4][0]; ey = W['and_lungs']; s.fr.pose(F.ex(('worry', 1)), ARMS['side'], qb=.055); s.glass(); s.beatheart(t, 96); k = ss(a, ey, t); k2 = ss(ey - .25, ey + .25, t); an = -.38 + .60 * k; an = an * (1 - k2) + .02 * k2
        d = 5.2 - .5 * k; d = d * (1 - k2) + 5.0 * k2; z = -1.35 - 1.25 * k; z = z * (1 - k2) - 2.55 * k2; co = cam((d * np.sin(an), -d * np.cos(an), z + .15), (0, 0, mix((z, 0, 0), (-2.55, 0, 0), k2)[0]), 40); bpy.context.view_layer.update()
        solid = k2; [o.data.materials.__setitem__(0, s.lm if solid > .5 else s.gl) for o in s.L]; s.air.data.materials[0] = bpy.data.materials['airm']; s.breathe(t, .8 if solid < .5 else .5)
        q = t - a + .25; P, S = [], []
        for p, dd, ph, off, sp in s.path:
            for j in range(4):
                u = q * 1.15 * sp - ph * 1.9 - j * .55
                if u < 0: continue
                u = min(u, dd[-1] - .02 * j); x = np.array([np.interp(u, dd, p[:, c]) for c in range(3)]) + off * min(1, .5 + u); P.append(x); S.append(.13 + .045 * j + .05 * min(1, u / 2))
        if P and solid < .5: v, f = puffs(np.array(P), np.array(S), 2, co); cards('smk', v, f, s.sm).hide_render = False
        elif 'smk' in bpy.data.objects: bpy.data.objects['smk'].hide_render = True
        op = eo(ey + .05, ey + .40, t); bl = blink(t, (ey + 1.05, ey + 1.75)); look = -.35 * bump_(t, ey + 1.45, .22)
        pop = 1 + .22 * bump_(t, ey + .34, .09)
        for o, u_, d_, x, e in s.ey:
            c = Vector((.61 * x + .150 * e, -.335 - .02 * (e * x < 0), -2.34)); r = .138 * max(op, .001) * pop
            for q_ in (o, u_, d_): q_.location = c; q_.scale = (r,) * 3; q_.hide_render = bool(op <= .01)
            o.rotation_euler = (.10, 0, look); u_.rotation_euler = (-.10 + 1.05 * bl, .10 * x * 0, 0); d_.rotation_euler = (1.0, 0, 0)
        for o, x in s.mo: o.location = (.61 * x, -.415, -2.64); o.scale = (max(op, .001),) * 3; o.hide_render = bool(op <= .01)


class Nerves(XBody):
    """nicotine: too many signals"""
    def setup(s):
        super().setup(True, True); import bmesh; s.pm = emis('pulse', (.80, .66, 1), 26); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1); me = bpy.data.meshes.new('pl'); b.to_mesh(me); b.free(); me.materials.append(s.pm); R = np.random.default_rng(4); s.pl = [(bpy.data.objects.new('pl%d' % i, me), R.integers(0, len(s.nl)), R.uniform(), R.uniform(.7, 1.3)) for i in range(90)]; [bpy.context.collection.objects.link(o[0]) for o in s.pl]
        [setattr(o, 'hide_render', True) for o in s.ring + s.L + [s.air]]; s.gl = area('bl', (0, -1.6, .9), (0, 0, .3), .6, 40, VIO)
    def draw(s, t):
        a, b = L[4][0], W['causing']; k = ss(a - .2, b + .1, t); s.fr.pose(F.ex(('fear', 1)), ARMS['side'], qb=.05, **head_move(t, 1.6)); s.glass(); s.beatheart(t, 90 + 50 * k); an = -.75 + 1.0 * k; d = 7.2 - 1.5 * k; cam((d * np.sin(an), -d * np.cos(an), .55 - .5 * k), (0, .1, -.95 + .35 * k), 42)
        fl = .5 + .5 * np.sin(t * (14 + 14 * k)); s.n.data.materials[0].node_tree.nodes['Emission'].inputs[1].default_value = .5 + (.6 + 1.4 * fl) * k; s.gl.data.energy = 25 + 120 * k * fl; h = s.fr.hd; s.b.rotation_euler = h.rotation_euler; s.mark = dict(brain=(-.35, -.6, .55), nerve=(.75, .2, -1.35), heart=(.2, -.45, -2.8))
        for i, (o, li, ph, sp) in enumerate(s.pl):
            p, r = s.nl[li]; o.hide_render = bool(i > 14 + 80 * k); u = ((t - a) * sp * (.8 + 1.4 * k) + ph) % 1 * (len(p) - 1); j = min(int(u), len(p) - 2); o.location = p[j] * (1 - u + j) + p[j + 1] * (u - j); o.scale = (max(r * 1.2, .020),) * 3


class Queasy:
    def setup(s): s.fr = Friend(); s.d = Desk()
    def draw(s, t):
        a, b = W['causing'], W['and_racing']; q = t - a; e = mood(t, [(a - 1, 'worry'), (a + .12, 'queasy')]); bl = blink(t, (a + 1.0, a + 1.75)); e['lid'] = e['lid'] * (1 - bl) + bl; e['gaze'] = (.32 * np.sin(q * 3.1), -.08 + .16 * np.cos(q * 3.1)); e['puff'] = e['puff'] + .5 * bump_(t, a + .75, .16)
        dz = ss(W['dizzi'] - .1, W['dizzi'] + .5, t); sw = .10 + .16 * dz; h = dict(tilt=(.10 + .05 * np.sin(q * 2.3), sw * np.sin(q * 2.6), .06 * np.sin(q * 1.7)), shift=(.12 * np.sin(q * 2.6 + .4), 0, -.05)); s.fr.pose(e, ARMS['belly'], **h); s.d.light(.72); cam((.35 * np.sin(q * 1.2), -6.9 + .5 * ss(a, b, t), -.35), (.05 * np.sin(q * 2), -.2, -.95), 42, roll=.12 * dz * np.sin(q * 2.2), focus=(0, -1, -.2), fstop=2.4)


class Heart(XBody):
    def setup(s): super().setup(); [setattr(o, 'hide_render', True) for o in s.L]
    def draw(s, t):
        a, b = W['and_racing'], L[5][0]; k = ss(a - .1, b, t); s.fr.pose(F.ex(('worry', 1)), ARMS['side'], qb=.055); s.glass(); s.beatheart(t - a, 150); an = .35 - .5 * k; d = 4.6 - 1.2 * k; bt = beat(t - a, 150); cam((d * np.sin(an) + .1, -d * np.cos(an), -2.55), (.08, 0, -2.72), 42 + 1.0 * bt); s.k.data.energy = 300 + 160 * bt; s.mark = dict(heart=(.1, -.5, -2.8))


# ---------- blood ----------
def ball(name, m, sub=4):
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(m); return me
class Mol:
    """two joined atoms. kind O2 (two cyan) or CO (amber + dark)"""
    def __init__(s, i, kind):
        ms = bpy.data.meshes; k = 'm' + kind
        if k + 'a' not in ms: mo = mat('o2', CYAN, .22, coat=.6, emit=.35); mc = mat('coA', (1., .33, .025), .28, coat=.4, emit=.12); md = mat('coB', (.075, .045, .05), .3, coat=.7); ball('mO2a', mo); ball('mO2b', mo); ball('mCOa', mc); ball('mCOb', md)
        s.e = bpy.data.objects.new('mol%s%d' % (kind, i), None); bpy.context.collection.objects.link(s.e); s.o = []
        for c, x in (('a', -.52), ('b', .52)): o = bpy.data.objects.new('mol%s%d%s' % (kind, i, c), ms[k + c]); bpy.context.collection.objects.link(o); o.parent = s.e; o.location = (x, 0, 0); o.scale = ((.82,) * 3 if kind == 'O2' or c == 'a' else (.92,) * 3); s.o.append(o)
    def put(s, loc, rot, sc): s.e.location = loc; s.e.rotation_euler = rot; s.e.scale = (sc,) * 3; [setattr(o, 'hide_render', bool(sc < 1e-3)) for o in s.o]


class Vessel:
    """inside a blood vessel. Something that is not oxygen comes along"""
    def setup(s):
        world((.03, .004, .006), .8); R = np.random.default_rng(6); n, m = 120, 64; y = np.linspace(-14, 40, n); a = np.linspace(0, 2 * np.pi, m, endpoint=False); Y, AA = np.meshgrid(y, a, indexing='ij'); r = 4.4 + .22 * np.sin(Y * .9 + 2 * np.sin(AA * 2)) + .10 * np.sin(AA * 9 + Y * .6); v = np.stack([r * np.cos(AA) + 1.6 * np.sin(Y * .07), Y, r * np.sin(AA) + 1.2 * np.cos(Y * .08) - 1.2], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij'); f = np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j], -1).reshape(-1, 4)
        obj('vessel', v, f, mat('ves', (.30, .022, .026), .62, coat=.05, spec=.25, bump=(1.6, .8, 'noise'), ssss=.4)); v, f = A.rbc_mesh(); me = A.rmesh('rbc', v, f, mat('rbc', (.52, .028, .022), .36, coat=.3)); s.c = []
        for i in range(62): an, rr = R.uniform(0, 6.28), 3.4 * np.sqrt(R.uniform(.10, 1)); s.c.append((A.inst('rc%d' % i, me, None, (0, 0, 0)), rr * np.cos(an), rr * np.sin(an), R.uniform(-12, 40), R.uniform(0, 6.28, 3), R.normal(0, .35, 3), R.uniform(.85, 1.1), R.uniform(.85, 1.15)))
        s.o2 = [(Mol(i, 'O2'), R.uniform(-2.6, 2.6), R.uniform(-2.4, 2.4), R.uniform(-10, 34), R.uniform(0, 6, 3)) for i in range(16)]; s.co = [Mol(i, 'CO') for i in range(9)]; s.cr = [(R.uniform(-2.2, 2.2), R.uniform(-2., 2.), R.uniform(3, 24), R.uniform(0, 6, 3)) for i in range(9)]
        area('k', (-1.5, -9, 2.6), (0, 6, 0), 3, 760, (1, .75, .65)); area('r', (2.5, 14, 1.5), (0, 2, 0), 3, 380, CYAN); s.am = area('am', (-1.2, -4, -1.4), (0, 1, 0), 1.2, 0, AMB)
    def draw(s, t):
        a, m, b = L[5][0], W['only'], L[7][0]; q = t - a; slow = .55 + .45 * (1 - ss(a + .2, m, t)) + .6 * ss(L[6][0], L[6][0] + .8, t); fl = q * 2.4 * slow
        for o, x, z, y, r0, w, sp, sc in s.c:
            yy = (y - fl * sp + 12) % 52 - 12; o.location = (x + .15 * wob(t, y) + 1.6 * np.sin(yy * .07), yy, z + .15 * wob(t, y + 9) + 1.2 * np.cos(yy * .08) - 1.2); o.rotation_euler = r0 + w * t; o.scale = (sc,) * 3; near = (yy < 1.5) and (x * x + z * z < 2.6); o.hide_render = bool(near or yy < -7.2)
        for mo, x, z, y, r0 in s.o2: yy = (y - fl + 10) % 44 - 10; mo.put((x, yy, z), r0 + .6 * t, .20 if yy > -5 and x * x + z * z > 1.2 else 0)
        k = eo(m - .15, m + 1.0, t); y = 7 - 10.2 * k + .5 * ss(m + 1, b, t); s.co[0].put((mix((3.4, 0, 0), (.0, 0, 0), k)[0] + .06 * np.sin(t * 1.3), y, .10 + .06 * np.sin(t * 1.7)), (.5 + .35 * q, .2, .6 + .45 * q), .62 if t > m - .2 else 0); s.am.data.energy = 90 * ss(m, m + .8, t)
        g = ss(L[6][0] + .2, L[6][0] + 1.4, t)
        for mo, (x, z, y0, r0) in zip(s.co[1:], s.cr): yy = y0 + 14 * (1 - g) - (t - L[6][0]) * 2.0; mo.put((x, yy, z), r0 + .7 * t, .34 * g if yy > -4.6 and x * x + z * z > 1.0 else 0)
        cam((.25 * np.sin(q * .5), -8.6 + .9 * ss(a, b, t), .15), (0, 2, 0), 30, roll=.05 * np.sin(q * .6), focus=(0, y if t > m - .1 else 2, 0), fstop=1.6); s.mark = dict(co=(s.co[0].e.location.x, y, s.co[0].e.location.z), cell=tuple(s.c[0][0].location))


SEAT = [(-.83, -.98, .80), (.83, -.98, .80), (-.83, -.98, -.80), (.83, -.98, -.80)]
class Haemo:
    """haemoglobin has four seats for oxygen. Carbon monoxide takes them"""
    def setup(s):
        world((.020, .004, .010), .9); s.root = bpy.data.objects.new('hb', None); bpy.context.collection.objects.link(s.root); hm = mat('haem', (.55, .10, .06), .3, coat=.5, emit=.12); s.seat = []
        for i, (x, y, z) in enumerate(SEAT):
            v, f, n = A.hb_unit(i + 3, .045); o = obj('h%d' % i, v, f, mat('hb%d' % (i in (1, 2)), ((.46, .055, .065), (.34, .045, .15))[i in (1, 2)], .42, sss=.25, coat=.25), n, parent=s.root); o.location = (x, 0, z); v, f = tube_ring(.36, .10, .06, 48); r = obj('sr%d' % i, v, f, emis('seat%d' % i, CYAN, 1.2), parent=s.root); r.location = (x, -.84, z); r.rotation_euler = (math.pi / 2, 0, 0); s.seat.append(r)
        s.o2 = [Mol(i, 'O2') for i in range(10)]; s.co = [Mol(i, 'CO') for i in range(8)]; [setattr(m.e, 'parent', s.root) for m in s.o2 + s.co]; v, f = A.rbc_mesh(); me = A.rmesh('rbc', v, f, mat('rbc', (.40, .02, .018), .5, sss=.3)); R = np.random.default_rng(3); s.bg = [(A.inst('rc%d' % i, me, None, (0, 0, 0)), R.uniform(-9, 9), R.uniform(8, 16), R.uniform(-11, 11), R.uniform(0, 6, 3)) for i in range(16)]
        area('k', (-4, -7, 4), (0, 0, 0), 3, 620, (1, .88, .8)); area('r', (4.5, 2, 2), (0, 0, 0), 2, 620, CYAN); area('l', (-4.5, 2, -2), (0, 0, 0), 2, 380, VIO)
    def draw(s, t):
        a, bi, b = L[7][0], W['bind'], L[8][0]; k = ss(a - .3, b, t); an = -.42 + .55 * k; d = 10.0 - 1.3 * ss(a, bi + .4, t); cam((d * np.sin(an), -d * np.cos(an), .9 - .7 * k), (0, 0, -.15), 44, focus=(0, -1, 0), fstop=2.2); s.root.rotation_euler = (0, .05 * np.sin(t * .8), 0)
        R_ = s.root.rotation_euler.to_matrix(); s.mark = {'s%d' % i: tuple(R_ @ Vector(p)) for i, p in enumerate(SEAT)}
        for o, x, y, z, r in s.bg: o.location = (x, y, z + .3 * np.sin(t + x)); o.rotation_euler = r + .2 * t; o.scale = (1.5,) * 3
        for m in s.o2 + s.co: m.put((0, 0, 0), (0, 0, 0), 0)
        hit = [(1, bi - .45), (2, bi + .10), (3, bi + .75)]; taken = dict(hit)
        for i, p in enumerate(SEAT):
            p = np.array(p); out = 0
            if i in taken: out = eo(taken[i] - .12, taken[i] + 1.1, t)
            dr = np.array((np.sign(p[0]) * 1.9, -2.6, np.sign(p[2]) * 1.9 + .4)); s.o2[i].put(p + dr * out, (.3 * np.sin(t + i), .2, 1.57 * 0 + .5 * np.sin(t * .9 + i) + 2.5 * out), .30 * (1 - ss(.75, 1, out)))
            s.seat[i].data.materials[0].node_tree.nodes['Emission'].inputs[0].default_value = (*(AMB if i in taken and t > taken[i] else CYAN), 1); s.seat[i].data.materials[0].node_tree.nodes['Emission'].inputs[1].default_value = 1.1 + 5 * (bump_(t, taken[i] + .05, .12) if i in taken else 0)
        for j, (i, h) in enumerate(hit):
            p = np.array(SEAT[i]); st = p + np.array((np.sign(p[0]) * 3.6, -3.4, 1.2 - j)); u = ss(h - 1.15, h, t); w = p * u + st * (1 - u) + np.array((0, -.6, .5)) * np.sin(np.pi * u); s.co[j].put(w + np.array((0, .06, 0)) * bump_(t, h + .05, .06), (1.2 * (1 - u), .2, .4 + 4 * (1 - u)), .335 if t > h - 1.3 else 0)
        for j in range(4, 9):                             # oxygen that finds no free seat
            h0 = W['harder'] - .3 + .32 * (j - 4); i = (1, 2, 3, 1, 2)[j - 4]; p = np.array(SEAT[i]) + (0, -.75, 0); st = p + np.array(((-1) ** j * 3.4, -2.6, 2.4 - j * .8)); u = t - h0; q = ss(-.9, 0, u) if u < 0 else 1 - .75 * eo(0, 1.2, u); w = p * q + st * (1 - q); s.o2[j].put(w, (t + j, .5 * t, j + t), .26 * ss(-1.0, -.6, u) if u < 1.6 else 0)


class Tissue:
    """healthy lung next to a lung after years of smoking, behind a cloud of chemicals"""
    def setup(s):
        world((.006, .012, .024), 1.); g = A.lung_mat('good', (.66, .23, .21)); d = A.lung_mat('bad', (.27, .145, .125), .80); s.L = []
        V, Pa, rr, dp = A.tree(); keep = dp < 9
        for m, nm, z, bp in ((g, 'gL', 1.72, 0), (d, 'dL', -1.72, .035)):
            e = bpy.data.objects.new(nm, None); bpy.context.collection.objects.link(e); e.location = (0, 0, z); s.L.append(e); kids = A.lungs(nm, m, .026, bp, e); v, fc = A.tubes(V[:8], Pa[:8], rr[:8], 14); kids.append(obj(nm + 't', v, fc, mat(nm + 'air', (.74, .52, .42) if not bp else (.30, .20, .15), .45, sss=.2, coat=.3), parent=e))
            for i in range(9): v, fc = tube_ring(.128, .05, .045, 24); q = obj('%sr%d' % (nm, i), v, fc, mat(nm + 'rg', (.80, .66, .55) if not bp else (.38, .27, .20), .4, coat=.3), parent=e); kids.append(q); q.location = (0, .03, 2.56 - 1.10 - .083 * i)
            for o in kids[:3]: o.location = (0, 0, 2.56)
        s.P0 = [o.location.copy() for o in s.L]
        cube('gls', (4.2, 1.2, .022), (0, 0, .0), emis('gls', CYAN, 1.4), 0); R = np.random.default_rng(9); ms = [mat('c%d' % i, c, .3, coat=.5) for i, c in enumerate(((.30, .32, .30), (.42, .30, .12), (.20, .16, .26), (.12, .13, .14)))]; s.rm = mat('cbad', (.80, .10, .05), .3, coat=.5, emit=.8); me = [ball('cb%d' % i, m, 2) for i, m in enumerate(ms)]; mr = ball('cbr', s.rm, 2); s.p = []
        for i in range(330):
            bad = i % 5 == 0; e = bpy.data.objects.new('ch%d' % i, None); bpy.context.collection.objects.link(e); n = R.integers(2, 6); c = np.zeros(3); kid = []
            for j in range(n): o = bpy.data.objects.new('ch%d_%d' % (i, j), mr if bad else me[R.integers(0, 4)]); bpy.context.collection.objects.link(o); o.parent = e; o.location = c; o.scale = (R.uniform(.7, 1.1),) * 3; v = R.normal(0, 1, 3); c = c + v / np.linalg.norm(v) * 1.35; kid.append(o)
            s.p.append((e, R.uniform((-3.4, -4.5, -5.2), (3.4, 2.0, 5.2)), R.uniform(0, 6, 3), R.uniform(.075, .150), bad, kid))
        area('k', (-3.5, -7, 3), (0, 0, 0), 3.5, 520, (1, .92, .86)); area('r', (4.5, 2.5, 2), (0, 0, 0), 2, 480, CYAN); area('l', (-4.5, 2.5, 1), (0, 0, 0), 2, 360, VIO)
    def draw(s, t):
        a, m, b = L[8][0], W['including'], L[9][0]; k = ss(m - .3, m + .5, t); cl = eo(a, a + 1.6, t); d = 7.5 + 2.6 * eo(a - .1, m, t) + 1.1 * ss(m - .3, m + .4, t) - .35 * ss(m + .4, b, t); cam((.5 * np.sin((t - a) * .5), -d, .2), (0, 0, .05 - .38 * k), 46, focus=(0, -.4, 0), fstop=3)
        for e, p, r, sc, bad, kid in s.p: q = p * (.35 + .65 * cl) + np.array((.15 * wob(t, p[0]), 0, .2 * wob(t, p[2]))); q[2] += .25 * (t - a); fade = 1 - k * (1 if not bad else .45); in_ = abs(q[0]) < 1.9 and abs(q[2]) < 3.4 and k > .4; e.location = q; e.rotation_euler = r + .5 * t; z = sc * fade * (0 if in_ else 1) * min(1, 3 * cl); e.scale = (max(z, 1e-4),) * 3; [setattr(o, 'hide_render', bool(z < .002)) for o in kid]
        s.rm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .3 + 2.5 * k * (.6 + .4 * np.sin(t * 7))
        for o, z, sd in zip(s.L, (1.72, -1.72), (-1, 1)):
            u = eo(m - .30 + .35 * (sd > 0), m + .35 + .35 * (sd > 0), t); c = 1.06 * max(u, .001) * (1 + (.020 if sd < 0 else .006) * np.sin(t * 2.2)); o.scale = (c,) * 3; o.rotation_euler = (0, 0, -.5 * (1 - u) * sd + .16 * np.sin((t - m) * .9)); [setattr(q, 'hide_render', bool(u < .02)) for q in o.children]
        s.mark = dict(good=(0, 0, 1.72), bad=(0, 0, -1.72)); bpy.data.objects['gls'].scale = (max(.001, k), .01, 1)
def grid_(a, b, s): return F.grid(a, b, s)


class Closing:
    """he looks at the pile again, pushes it away"""
    def setup(s): s.fr = Friend(); s.d = Desk()
    def draw(s, t):
        a, r, y, b = L[9][0], W['remind'], W['your_body'], L[10][0]; e = mood(t, [(a - 1, 'queasy'), (a + .25, 'regret'), (r, 'worry'), (y, 'regret')]); bl = blink(t, (a + .8, r + .1, y + 1.3)); e['lid'] = e['lid'] * (1 - bl) + bl; lk = ss(a + .2, a + .5, t) * (1 - ss(y - .25, y, t)); e['gaze'] = (.30 * lk, -.36 * lk); h = head_move(t); h['tilt'] = (h['tilt'][0] + .20 * lk + .05, h['tilt'][1], h['tilt'][2] + .34 * lk)
        push = ss(r - .1, r + 1.0, t); k = ss(a + .3, r - .15, t) * (1 - ss(r + 1.1, r + 1.6, t)); am = arms_mix('desk', 'stop', round(k, 2)); am['r']['wr'][1] -= .5 * push * (k > 0); s.d.tw.location = (0, -1.7 * push - 6 * ss(y - .1, y + .9, t), 0); s.d.tw.rotation_euler = (0, 0, 0)
        s.fr.pose(e, am, **h); s.d.light(.80 + .20 * ss(y, b, t)); q = ss(a, b, t); cam((-.5 + .4 * q, -9.6 + 1.7 * q, -.55), (0, -.6, -1.45 + .35 * q), 41, focus=(0, -1, -.4), fstop=3)


class End:
    """same place, same framing as the first frame: but no pile and a different face"""
    def setup(s): s.fr = Friend(); s.d = Desk(tower=False); g = mat('glass', (.70, .90, .95), .05, alpha=.22, coat=1.); v, f = tube_ring(.27, .10, .85); o = obj('gl', v, f, g); o.location = (-1.25, -2.2, DZ + .43); v, f = tube_ring(.001, .66, .60, 40); o = obj('wt', v, f, mat('water', (.25, .62, .78), .05, alpha=.45, emit=.15)); o.location = (-1.25, -2.2, DZ + .32); cube('phone', (.62, 1.05, .07), (1.25, -2.4, DZ + .04), mat('ph', (.02, .02, .025), .25, coat=.8), .06, (0, 0, .25)); s.sc = cube('phs', (.54, .93, .012), (1.25, -2.4, DZ + .080), emis('phs', CYAN, .6), .004, (0, 0, .25)); world((.02, .03, .05), 1.)
    def draw(s, t):
        a, q, z, e_ = L[10][0], W['if_you'], W['send'], T['end']; e = mood(t, [(a - 1, 'regret'), (a + .2, 'soft'), (q + .6, 'soft'), (z, 'sheepish'), (e_ - 1.15, 'smug')]); bl = blink(t, (a + .9, q + 1.2, z - .1, e_ - 1.15)); e['lid'] = e['lid'] * (1 - bl) + bl; e['gaze'] = (.04 * wob(t, 3), 0); h = head_move(t); nod = .10 * bump_(t, q + 1.6, .2) + .10 * bump_(t, q + 2.1, .2); h['tilt'] = (h['tilt'][0] + nod, h['tilt'][1] + .10 * ss(z, z + .3, t), h['tilt'][2]); k = ss(z - .05, z + .28, t) * (1 - ss(e_ - 1.4, e_ - 1.0, t))
        am = arms_mix('desk', 'wave', round(k, 2)); am['r']['fwd'][0] += round(.32 * k * np.sin((t - z) * 11), 2); s.fr.pose(e, am, **h); c = ss(e_ - 1.5, e_, t); s.sc.data.materials[0].node_tree.nodes['Emission'].inputs[1].default_value = .3 + 4 * ss(z, z + .15, t) * (1 - .5 * c); u = ss(a, z, t); p = mix((.15, -8.2, -.60), (.10, -7.4, -.55), u); l = mix((0, -.6, -1.15), (0, -.6, -1.0), u); cam(mix(p, C0, c), mix(l, T0, c), 41 + (LN0 - 41) * c, focus=(0, -1.0, -.1), fstop=3.2)


hr = HookX
SHOT = [(0, Hook, 'a'), (L[2][0] - .35, Pile, 'p'), (W['what'] - .16, Chest, 'b'), (L[3][0] - .15, Lungs, 'c'), (L[4][0] - .20, Nerves, 'd'), (W['causing'] - .06, Queasy, 'e'), (W['and_racing'] - .06, Heart, 'f'), (L[5][0] - .30, Vessel, 'g'), (L[7][0] - .22, Haemo, 'h'), (L[8][0] - .15, Tissue, 'i'), (L[9][0] - .20, Closing, 'j'), (L[10][0] - .22, End, 'k')]
if __name__ == '__main__':
    import time
    m = sys.argv[4]; FR = [round(float(x) * 30) for x in sys.argv[5].split(',')] if m == 'stills' else list(range(*map(int, sys.argv[5:8]))); cur = None; Q_ = float(os.environ.get('HQ', '.022')); QB = float(os.environ.get('BQ', '.042'))
    Friend.pose.__defaults__ = Friend.pose.__defaults__[:-2] + (Q_, QB)
    from bpy_extras.object_utils import world_to_camera_view as w2c
    if m == 'x' or os.environ.get('XRAY'): SHOT = [(0, HookX, 'x')]
    for f in FR:
        p = f'{OUT}/{f:05d}.png'
        if os.path.exists(p) and m != 'stills': continue
        t = f / 30; i = max(j for j, s in enumerate(SHOT) if t >= s[0] - 1e-6)
        if i != cur: start(WD, round(WD * 16 / 9), SP); sh = SHOT[i][1](); sh.setup(); cur = i
        q = time.time(); sh.draw(t); shoot(p + '.t.png'); os.rename(p + '.t.png', p); sc = bpy.context.scene; json.dump({k: [round(q_, 4) for q_ in w2c(sc, sc.camera, Vector(v))[:2]] for k, v in getattr(sh, 'mark', {}).items()}, open(p[:-4] + '.json', 'w')); print(f, SHOT[i][2], round(time.time() - q, 1), flush=True)
