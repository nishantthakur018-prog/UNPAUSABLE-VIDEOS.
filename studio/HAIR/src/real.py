"""Hair video with realistic people.  real.py <out> <times.json> <width> <samples> stills t,t | seq a b"""
import sys, os, json; A_ = sys.argv[1:]; OUT, TJ, W, SPP = A_[0], A_[1], int(A_[2]), int(A_[3]); H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../../SMOKING_FRIEND/src']
FPS = int(os.environ.get('FPS', '15'))
import numpy as np, bpy; from mathutils import Vector
from kit import start, world, mat, obj, cube, area, cam, emis, shoot; import friend as F, anatomy as AN, people as P
os.makedirs(OUT, exist_ok=True); T = json.load(open(TJ)); L = T['line']; END = T['end']
LABEL = []
MOVE = [0., 0., 0.]     # orbit start deg, orbit end deg, current u
MOVES = [(-14, 8), (16, -10), (-20, 18), (18, -16), (-12, 14), (14, -12), (-10, 16), (20, -14), (-18, 12), (12, -18), (-16, 14), (14, -10), (-12, 12), (16, -16), (0, 0), (-14, 10), (12, -12), (0, 0), (10, -10), (-10, 10)]
def ss(a, b, t): x = min(1., max(0., (t - a) / (b - a))); return x * x * (3 - 2 * x)
def lerp(a, b, k): return tuple(np.array(a, float) * (1 - k) + np.array(b, float) * k)
def look(a, b, k, **kw):
    """camera move: a -> b, circling the subject, with a quick zoom settle on every cut; everything stays sharp"""
    u = MOVE[2]; l = np.array(lerp(a[0], b[0], k)); t = np.array(lerp(a[1], b[1], k)); an = np.radians(MOVE[0] + (MOVE[1] - MOVE[0]) * ss(0, 1, u)); c, s = np.cos(an), np.sin(an); d = l - t
    d = np.array((c * d[0] - s * d[1], s * d[0] + c * d[1], d[2])); lens = (a[2] + (b[2] - a[2]) * k) * (1 + .16 * (1 - ss(0, .14, u)) ** 2)
    return cam(tuple(t + d), tuple(t), lens)
def card(u, text, x=.5, y=.13): LABEL.append((u, x, y, text))
def sc_(): return bpy.context.scene
def link(o): sc_().collection.objects.link(o); return o
def empty(n, loc=(0, 0, 0), parent=None):
    e = link(bpy.data.objects.new(n, None)); e.location = loc; e.parent = parent; return e
def tubes(n, paths, r, m, k=8, parent=None): v, f = AN.polytube([(np.asarray(p, float), r) for p in paths], k); return obj(n, v, f, m, parent=parent)
def ball(n, c, r, m, parent=None):
    cube(n, (2 * r,) * 3, c, m, r * .98, seg=5, parent=parent); return bpy.data.objects[n]
def sun(energy=3.2, rx=48, rz=32, col=(1, .90, .76)):
    o = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))); o.data.energy = energy; o.data.color = col; o.data.angle = .06; o.rotation_euler = (np.radians(rx), 0, np.radians(rz)); return o
SKY = (.36, .60, .82)
def bg(col, k=.85): world(col, k)

# ---------- hair ----------
def HM(i=0, grey=False): return mat('hr%d' % i, [(.045, .018, .008), (.085, .035, .012), (.14, .062, .022)][i], .38, coat=.25)
def strands(name, paths, r, m, parent=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 0
    for p in paths:
        sp = cu.splines.new('NURBS'); sp.points.add(len(p) - 1); sp.order_u = 4; sp.use_endpoint_u = True; sp.resolution_u = 4
        for i, q in enumerate(p): sp.points[i].co = (*q, 1); sp.points[i].radius = 1 - .6 * (i / (len(p) - 1))
    o = link(bpy.data.objects.new(name, cu)); cu.materials.append(m); o.parent = parent; return o
def hair(name, head, kind, n=2200, seed=4, r=.0017):
    """extra hair growing from a person's head (they face -y). kind: 'street' | length in metres"""
    R = np.random.default_rng(seed); H = np.array(head); o = []
    for c in range(3):
        paths = []
        for i in range(n):
            sd = R.choice((-1, 1)); a = R.uniform(0, 1); j = R.normal(0, .012, 3)
            p0 = H + (sd * (.055 + .03 * a), -.02 + .10 * a, .06 - .05 * a) + j; p1 = H + (sd * (.125 + .03 * a), -.03 + .14 * a, -.08) + j
            if kind == 'street':
                z0 = H[2] - 1.69
                p2 = np.array((H[0] + sd * (.24 + .10 * a) + R.normal(0, .02), H[1] - .06 + .26 * a, z0 + 1.20 + R.normal(0, .05))); p3 = np.array((H[0] + sd * (.30 + .22 * a) + R.normal(0, .03), H[1] - .05 + .22 * a, z0 + .55 + R.normal(0, .08)))
                p4 = np.array((H[0] + sd * (.34 + .30 * a) + R.normal(0, .05), H[1] - .18 - .2 * R.uniform(), z0 + .05)); ex = sd * R.uniform(.05, 1.7); wv = R.uniform(0, 6.3)
                p5 = np.array((p4[0] * .5 + (H[0] + ex) * .5 + .16 * np.sin(wv), H[1] - .75 - R.uniform(0, .4), z0 + .02 + R.uniform(0, .03))); p6 = np.array((H[0] + ex + .2 * np.sin(wv + 2), H[1] - 1.45 - R.uniform(0, .6), z0 + .015)); p7 = np.array((H[0] + ex * 1.15 + .25 * np.sin(wv + 4), H[1] - 2.5 - R.uniform(0, 1.3), z0 + .012))
                paths.append([p0, p1, p2, p3, p4, p5, p6, p7])
            else:
                ln = kind * R.uniform(.88, 1.04); end = H + (sd * (.17 + .09 * a) + R.normal(0, .02), -.06 + .2 * a, -ln); mid = H + (sd * (.20 + .07 * a), -.05 + .2 * a, -min(.45, ln * .6))
                paths.append([p0, p1, mid, (mid + end) / 2 + R.normal(0, .012, 3), end])
        o.append(strands(name + str(c), paths, r, HM(c)))
    return o
def shrink(objs, k, top):
    for o in objs: o.scale.z = max(.02, k); o.location.z = top * (1 - max(.02, k))
def headtop(p): return p.pos('Head') + Vector((0, 0, .09))

# ---------- props ----------
def steel(): return mat('steel', (.62, .65, .70), .16, metal=1.)
def skinm(): return mat('gskin', (.62, .33, .22), .5, sss=.25, bump=(45, .08, 'noise'))
def scissors(name, loc, size):
    base = empty(name, loc); base.scale = (size,) * 3; grip = mat('grip', (.60, .02, .015), .3, coat=.6); bl = []
    for sd in (-1, 1):
        e = empty('%s%d' % (name, sd), (0, sd * .02, 0), base)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=.14, radius2=.004, depth=1.5); o = bpy.context.object; o.data.materials.append(steel()); o.parent = e; o.location = (-.72, 0, 0); o.rotation_euler = (0, -np.pi / 2, 0); o.scale = (1, .35, 1)
        cube('%ssh%d' % (name, sd), (.55, .08, .12), (.22, 0, 0), steel(), .03, parent=e)
        bpy.ops.mesh.primitive_torus_add(major_radius=.25, minor_radius=.07); o = bpy.context.object; o.data.materials.append(grip); o.parent = e; o.location = (.70, 0, -sd * .10); o.rotation_euler = (np.pi / 2, 0, 0); bl.append((e, sd))
    def open_(k):
        for e, sd in bl: e.rotation_euler = (0, sd * .42 * k, 0)
    open_(1); return base, open_
def hand(name, size=.62, curl=.95, arm=True):
    """giant hand; origin at the wrist, fingers along -x, sleeve along +x"""
    e = empty(name); G = F.grid((-.5, -.3, -.2), (.5, .3, .75), .012); D = F.hand(G, (0, 0, 0), (0, 0, 1), (0, -1, 0), curl, 1, spread=.12); v = F.mesh(D, (-.5, -.3, -.2), .012)
    o = obj(name + 'm', np.asarray(v[0]) * size, v[1], skinm(), parent=e); o.rotation_euler = (0, -np.pi / 2, 0)
    if arm: cube(name + 'w', (.75, .17, .24), (.31, 0, 0), skinm(), .08, parent=e); cube(name + 'c', (.9, .30, .38), (.86, 0, 0), mat('shirt', (.80, .82, .86), .8), .1, parent=e)
    return e
def street(n_far=40):
    bg(SKY); R = np.random.default_rng(4)
    cube('road', (60, 60, .2), (0, 6, -.12), mat('road', (.09, .095, .11), .85, bump=(40, .15, 'noise')), 0)
    cube('pave', (9, 60, .12), (0, 6, -.06), mat('pave', (.46, .43, .40), .8, bump=(8, .1, 'noise')), 0)
    for i in range(-12, 14): cube('seam%d' % i, (9, .025, .006), (0, i * .9, .001), mat('seam', (.20, .19, .18), .9), 0)
    cols = [(.55, .20, .12), (.75, .60, .38), (.30, .42, .50), (.62, .30, .18), (.70, .72, .70)]
    for side in (-1, 1):
        y = 2.0 if side > 0 else 3.0; n = 0
        while y < n_far:
            w = R.uniform(3, 5); h = R.uniform(5, 11); x = side * (6.2 + R.uniform(0, .5)); c = cols[int(R.integers(5))]; k = '%d_%d' % (side, n)
            cube('b' + k, (3, w, h), (x, y + w / 2, h / 2), mat('bm%d' % int(np.sum(c) * 100), c, .8), .03)
            for a in range(int(w // 1.1)):
                for z in range(int((h - 1) // 1.5)): cube('wn%s_%d_%d' % (k, a, z), (.06, .62, .9), (x - side * 1.51, y + .7 + a * 1.1, 1.9 + z * 1.5), mat('win', (.05, .11, .18), .12, coat=1.), 0)
            y += w + .25; n += 1
    cube('far', (20, 1, 7), (0, 46, 3.5), mat('farm', (.55, .62, .70), .9), 0); sun(); area('fill', (1.5, -4, 2.2), (0, 0, 1.2), 3, 60, (.9, .95, 1))
def room(wall=(.20, .45, .55), floor=(.45, .30, .18)):
    """clean studio room for close scenes"""
    bg(wall, .8); cube('floor', (14, 14, .2), (0, 0, -.1), mat('flo', floor, .7, bump=(6, .1, 'noise')), 0); cube('wall', (14, .2, 8), (0, 3.0, 4), mat('wal', wall, .9), 0)
    sun(2.2, 52, 25); area('fill', (-2.5, -3, 2.5), (0, 0, 1.2), 2.5, 90, (.95, .97, 1)); area('rim', (2.5, 1.5, 2.8), (0, 0, 1.4), 1.5, 80, (1, .8, .6))

def down(p, spread=.14):   p.arms(((spread + .1, 0, -.98), (spread, -.1, -.99)), ((-spread - .1, 0, -.98), (-spread, -.1, -.99)))
def open_(p):              p.arms(((.55, 0, -.83), (.75, -.45, -.1)), ((-.55, 0, -.83), (-.75, -.45, -.1)))
def up(p):                 p.arms(((.75, -.35, -.55), (.3, -.75, .55)), ((-.75, -.35, -.55), (-.3, -.75, .55)))
def push(p, z=.1):         p.arms(((.18, -.85, -.45), (-.05, -.95, z)), ((-.18, -.85, -.45), (.05, -.95, z)))
def think(p):              p.arms(((.25, 0, -.97), (.15, -.15, -.98)), ((-.2, -.45, -.87), (.35, -.35, .87)))

# ---------- skin, follicle, workers ----------
def follicle(x=0., name='fo', grow=1.0):
    """skin block cut open; surface at z=0, bulb at z=-2"""
    skin = mat('skinf', (.55, .25, .17), .6, sss=.2); sac = mat('sac', (.60, .20, .26), .45); cube(name + 'sk', (5.0, .6, 2.9), (x, .75, -1.45), skin, .06); cube(name + 'ep', (5.0, .62, .16), (x, .75, -.07), mat('epi', (.75, .45, .32), .5), .05)
    cube(name + 'led', (5.0, 1.1, .14), (x, .15, -2.55), mat('ledge', (.35, .14, .12), .7), .05)
    u = np.linspace(0, 1, 16); w = .20 + .22 * np.exp(-((u - .06) / .16) ** 2)
    for sd in (-1, 1): tubes(name + 'w%d' % sd, [np.c_[x + sd * w, np.zeros(16), -2.1 + u * 2.1]], .07, sac, 10)
    b = ball(name + 'bulb', (x, 0, -2.02), .30, mat(name + 'bm', (.90, .30, .12), .35, emit=.5)); h = tubes(name + 'h', [[(x, -.05, -2.0 + v * 3.4) for v in np.linspace(0, 1, 12)]], .07, mat('shaftg', (.45, .20, .05), .35, coat=.4), 10); return b, h
def inskin():
    bg(SKY); sun(2.6, 55, 20); area('fill', (-2, -4, 0), (0, 0, -1.5), 3, 80, (1, .95, .9)); cube('deep', (9, .4, 8), (0, 1.4, -5), mat('skind', (.30, .11, .09), .8), 0)
def worker(kind, x, y=-.25, turn=0., h=1.1, z=-2.48):
    w = P.Person(kind, (0, 0, 0), turn, 'Professions'); w.top.scale = (h / 1.8,) * 3; w.top.location = (x, y, z); bpy.context.view_layer.update(); return w
def redlight(k):
    bpy.data.objects['sun'].data.energy = 2.6 * (1 - .85 * k); bpy.data.objects['fill'].data.color = lerp((1, .95, .9), (1, .08, .05), k); n = sc_().world.node_tree.nodes['Background']; n.inputs[0].default_value = (*lerp(SKY, (.10, .01, .01), k), 1)

# ---------- shots: each builds its scene and returns draw(u, t) ----------
def hook():
    street(); w = P.Person('Female_Adult_08'); open_(w); w.turn('Head', (0, 1, 0), .10); w.face(jaw=.10, brow=1.0, wide=1); hair('h', headtop(w), 'street')
    a = P.Person('Male_Adult_01', (-.80, .45, 0), .55); up(a); a.aim('L Thigh', 'L Calf', (.05, -.75, -.66)); a.aim('L Calf', 'L Foot', (.02, .15, -1)); a.turn('Head', (0, 0, 1), -.2); a.face(jaw=.22, brow=1.3, wide=1)
    b = P.Person('Male_Adult_06', (.82, .95, 0), -.6); b.arms(((.3, -.2, -.93), (.1, -.25, -.96)), ((-.75, -.55, .1), (.05, -.45, .89))); b.turn('Head', (0, 0, 1), -.15); b.face(jaw=.2, brow=1.1, wide=1)
    sc, op = scissors('sc', (.4, -.55, 1.12), .46); gh = hand('gh', .80); return sc, op, gh
def place_sc(sc, gh, op, x, k):
    sc.location = (x, -.55, 1.12); gh.location = (x + .50, -.55, 1.06); op(k)
def s_hook():
    sc, op, gh = hook(); card(0, 'NEVER CUT IT?')
    def draw(u, t):
        k = ss(0, .55, u); place_sc(sc, gh, op, .92 - .57 * k + .05 * np.sin(t * 14) * (u > .55), .55 + .45 * np.cos(t * 9) if u > .55 else 1.0)
        look(((.02, -5.2, 1.2), (0, 0, 1.02), 43), ((.02, -4.2, 1.1), (0, 0, 1.05), 43), ss(0, 1, u), focus=(0, -.2, 1.35), fstop=2.6)
    return draw
def woman(expr='plain', kind='Female_Adult_08', loc=(0, 0, 0)):
    w = P.Person(kind, loc); down(w); return w
def s_nope():
    room(); w = woman(); w.turn('Head', (0, 1, 0), -.12); w.face(brow=.9, wide=.5); h = hair('h', headtop(w), 1.35, 900); top = headtop(w).z; card(.05, 'NOPE')
    def draw(u, t):
        shrink(h, 1.0 - .55 * ss(.1, .5, u), top); look(((0, -3.0, 1.35), (0, 0, 1.25), 50), ((0, -2.0, 1.52), (0, 0, 1.5), 55), ss(0, 1, u), focus=(0, -.1, 1.6), fstop=2.2)
    return draw
def s_stop():
    room((.16, .34, .50)); w = woman(); hair('h', headtop(w), 1.0, 700); top = headtop(w).z; w.turn('Head', (1, 0, 0), .15); w.face(brow=-.5)
    red = mat('tred', (.65, .02, .015), .25, coat=.8); cube('base', (.19, .19, .035), (0, -.02, top + .015), steel(), .012); btn = ball('btn', (0, -.02, top + .045), .07, red); gh = hand('gh', .42, .5); gh.rotation_euler = (0, -np.pi / 2, 0); card(.35, 'STOP')
    def draw(u, t):
        p = max(0., np.sin(u * np.pi * 3)) ** 3; gh.location = (.02, -.02, top + .42 + .22 * (1 - p)); btn.scale = (1, 1, 1 - .45 * p)
        look(((0, -1.9, top + .45), (0, 0, top - .05), 55), ((0, -1.55, top + .35), (0, 0, top), 58), ss(0, 1, u), focus=(0, -.1, top), fstop=2.4)
    return draw
def s_meet():
    inskin(); b, h = follicle(); a = worker('Construction_Male_04', -.85, turn=.5); a.arms(((.3, -.1, -.95), (.2, -.2, -.96)), ((-.9, -.2, .3), (-.3, -.3, .9))); c = worker('Construction_Male_02', .85, turn=-.5); push(c, -.1); card(.1, 'THE FOLLICLE')
    def draw(u, t):
        a.reset(); a.arms(((.3, -.1, -.95), (.2, -.2, -.96)), ((-.9, -.2, .3), (-.3 + .35 * np.sin(t * 8), -.3, .9))); look(((0, -10.5, .9), (0, 0, -.6), 60), ((0, -7.6, -1.2), (0, 0, -1.6), 60), ss(0, .8, u))
    return draw
def s_cells():
    inskin(); b, h = follicle(); a = worker('Construction_Male_04', -.66, -.2, 1.35); c = worker('Construction_Male_02', .66, -.2, -1.35)
    cells = [ball('c%d' % i, (0, -.22, -2), .09, mat('cm%d' % (i % 2), ((.9, .42, .12), (.85, .2, .18))[i % 2], .4, emit=.5)) for i in range(14)]
    cube('ruler', (.30, .05, 1.5), (1.0, -.3, .5), mat('yel', (.9, .65, .05), .4), .01)
    for i in range(11): cube('tk%d' % i, (.18 if i % 5 == 0 else .10, .03, .02), (.93, -.33, -.2 + i * .14), mat('ink', (.02, .02, .02), .6), 0)
    card(.45, '1 cm A MONTH')
    def draw(u, t):
        for i, o in enumerate(cells): q = (i / 14 + t * .3) % 1; o.location = (.1 * np.sin(i * 2.4) * (1 - q), -.22, -2.0 + 1.9 * q); o.scale = (1.15 - .6 * q,) * 3
        for k, w in enumerate((a, c)): w.reset(); push(w, .25 + .3 * np.sin(t * 7 + k * 3))
        h.location.z = .45 * u; look(((0, -8.0, -1.5), (0, 0, -1.55), 62), ((.4, -8.6, -.4), (.2, 0, -.7), 62), ss(0, 1, u))
    return draw
def s_dead():
    inskin(); b, h = follicle(); h.data.materials[0] = mat('shaftg', (.45, .20, .05), .35, coat=.4)
    tubes('dead', [[(0, -.08, .02 + v * 2.4) for v in np.linspace(0, 1, 8)]], .085, mat('grey', (.22, .22, .25), .6), 10)
    d = P.Person('Medical_Female_01', (0, 0, 0), -.35, 'Professions'); d.top.location = (.62, .15, 0); bpy.context.view_layer.update(); card(.1, 'NOT ALIVE')
    def draw(u, t):
        d.reset(); think(d); d.turn('Head', (0, 0, 1), .22 * np.sin(t * 9) * (u > .15)); d.face(brow=-.4)
        look(((.3, -5.6, 1.3), (.25, 0, .85), 58), ((.25, -4.4, 1.35), (.25, 0, 1.05), 58), ss(0, 1, u))
    return draw
def s_shut():
    inskin(); b, h = follicle(); a = worker('Construction_Male_04', -.75, turn=.9, h=1.2); c = worker('Construction_Male_02', .85, turn=-.3); down(c)
    cube('lbox', (.22, .2, .42), (-.33, -.25, -2.28), steel(), .03); lev = empty('lev', (-.33, -.38, -2.18)); tubes('rod', [[(0, 0, 0), (0, 0, .42)]], .035, steel(), 8, lev); ball('knob', (0, 0, .46), .09, mat('tred', (.65, .02, .015), .25, coat=.8), lev); card(.45, 'SHUTS DOWN')
    def draw(u, t):
        k = ss(.25, .45, u); lev.rotation_euler = (-1.9 * k + .35, 0, 0); a.reset(); push(a, .45 - 1.0 * k); redlight(k); b.scale = (1 - .3 * ss(.4, .7, u),) * 3
        look(((0, -7.6, -1.5), (0, 0, -1.6), 62), ((-.2, -6.2, -1.7), (-.1, 0, -1.8), 62), ss(0, 1, u))
    return draw
def timer(loc, s):
    e = empty('tm', loc); e.scale = (s,) * 3; ball('tmb', (0, 0, 0), .5, mat('tred', (.65, .02, .015), .25, coat=.8), e)
    v, f = F_ring(.34); d = obj('tmd', v, f, mat('dial', (.85, .86, .88), .4), parent=e); d.location = (0, -.47, 0); d.rotation_euler = (np.pi / 2, 0, 0)
    n = empty('tmn', (0, -.53, 0), e); cube('tmnd', (.05, .03, .28), (0, 0, .12), mat('ink', (.02, .02, .02), .5), .01, parent=n); cube('tmk', (.2, .2, .16), (0, 0, .55), steel(), .03, parent=e); return n
def F_ring(r, k=48):
    a = np.linspace(0, 2 * np.pi, k, endpoint=False); v = np.array([(0, 0, 0)] + [(r * np.cos(x), r * np.sin(x), 0) for x in a], float); return v, np.array([(0, 1 + i, 1 + (i + 1) % k) for i in range(k)])
def s_grow():
    inskin(); b, h = follicle(); a = worker('Construction_Male_04', -.66, -.2, 1.35); c = worker('Construction_Male_02', .66, -.2, -1.35); n = timer((-1.15, -.3, .75), .8); card(.05, '2 TO 6 YEARS'); card(.6, 'ANAGEN')
    def draw(u, t):
        for k, w in enumerate((a, c)): w.reset(); push(w, .25 + .4 * np.sin(t * 11 + k * 3))
        n.rotation_euler = (0, u * 14, 0); h.location.z = -.9 + 1.4 * u; look(((0, -9.6, -.6), (0, 0, -.7), 62), ((0, -8.8, -.4), (0, 0, -.6), 62), ss(0, 1, u))
    return draw
def s_rest():
    inskin(); b, h = follicle(); a = worker('Construction_Male_04', -.8, turn=.4); c = worker('Construction_Male_02', .8, turn=-.4)
    for w, s in ((a, 1), (c, -1)): down(w); w.turn('Head', (0, 1, 0), .5 * s); w.turn('Head', (1, 0, 0), .25)
    zz = [cube('z%d' % i, (.14, .03, .035), (0, 0, 0), mat('zw', (.9, .9, .95), .6, emit=.6), 0) for i in range(3)]; zz = [bpy.data.objects['z%d' % i] for i in range(3)]
    card(.03, 'CATAGEN'); card(.36, 'TELOGEN'); card(.72, 'FALLS OUT')
    def draw(u, t):
        redlight(.45 * (1 - ss(.66, .8, u))); b.scale = (1 - .45 * ss(.0, .25, u),) * 3; b.location.z = -2.02 + .45 * ss(.1, .35, u)
        for i, o in enumerate(zz): q = (t * .6 + i / 3) % 1; o.location = (-.7 + .3 * q + .08 * i, -.5, -1.45 + .8 * q); o.scale = (.6 + q,) * 3; o.hide_render = u > .66
        d = max(0., u - .68) / .32; h.location = (1.5 * d, 0, .45 * ss(.1, .35, u) - 3.4 * d * d); h.rotation_euler = (0, .7 * d, 0); look(((0, -9.0, -.9), (0, 0, -1.1), 62), ((0, -9.8, -.6), (0, 0, -1.0), 62), ss(0, 1, u))
    return draw
def s_hundred():
    room((.18, .36, .40), (.30, .31, .33)); bpy.data.objects['sun'].data.energy = 1.4; w = woman('', 'Female_Adult_08'); hair('h', headtop(w), .75, 700); w.face(brow=.8, wide=.5); R = np.random.default_rng(9); Fl = []
    cube('sink', (.9, .5, .16), (-.95, .7, .9), mat('porc', (.85, .86, .88), .15, coat=1.), .05); cube('mirror', (.8, .05, 1.0), (-.95, 2.88, 1.65), mat('mir2', (.30, .34, .40), .45, metal=1.), .02)
    for i in range(100):
        o = strands('d%d' % i, [[(-.09, 0, 0), (-.02, 0, .035), (.04, 0, -.01), (.1, 0, .015)]], .0028, HM(0)); Fl.append((o, R.uniform(-.7, .7), R.uniform(-1.0, .2), R.uniform(0, 3), R.uniform(.35, .7), R.uniform(0, 6)))
    card(.05, '50 TO 100 A DAY'); card(.55, 'NOT ALL AT ONCE')
    def draw(u, t):
        for o, x, y, ph, v, a in Fl: o.location = (x + .06 * np.sin(t * 3 + a), y, 2.3 - ((ph + t * v) % 2.3)); o.rotation_euler = (np.sin(t + a), np.sin(t * 2 + a), a)
        w.reset(); w.arms(((.3, -.2, -.93), (.05, -.8, .1)), ((-.3, -.2, -.93), (-.05, -.8, .1))); w.turn('Head', (1, 0, 0), .2 * ss(.1, .3, u)); w.face(brow=.8, wide=.5, jaw=.08)
        look(((0, -2.6, 1.5), (0, 0, 1.4), 55), ((0, -4.2, 1.2), (0, 0, 1.0), 50), ss(0, 1, u), focus=(0, -.1, 1.5), fstop=2.8)
    return draw
def s_genes():
    room((.14, .30, .44)); a = woman('', 'Female_Adult_01', (-.55, 0, 0)); c = woman('', 'Female_Adult_08', (.55, 0, 0)); a.face(smile=.8); c.face(smile=1.0)
    ha = hair('a', headtop(a), .28, 700, 2); hc = hair('c', headtop(c), 1.45, 1300, 3); ta, tc = headtop(a).z, headtop(c).z; card(.05, 'SHORT TIMER', .27); card(.4, 'LONG TIMER', .73)
    def draw(u, t):
        shrink(hc, .3 + .7 * ss(.3, .85, u), tc); look(((0, -5.0, 1.25), (0, 0, 1.1), 50), ((0, -4.3, 1.2), (0, 0, 1.05), 50), ss(0, 1, u))
    return draw
def barber():
    room((.50, .20, .14), (.20, .18, .17)); c = P.Person('Male_Adult_03', (-.34, 0, 0), .75); b = P.Person('Male_Adult_09', (.40, .1, 0), -.75)
    cube('mirror', (1.6, .05, 1.5), (-.2, 2.88, 1.6), mat('mir2', (.30, .34, .40), .45, metal=1.), .02); cube('shelf', (2.0, .35, .08), (-.2, 2.75, .8), mat('wood', (.20, .09, .04), .4), .02)
    for i in range(5): cube('bt%d' % i, (.12, .12, .3), (-.9 + i * .35, 2.75, .99), mat('bt%d' % (i % 3), [(.6, .05, .03), (.05, .3, .5), (.8, .6, .1)][i % 3], .2, coat=1.), .04)
    return c, b
def s_trim():
    c, b = barber(); hc = hair('c', headtop(c), .42, 700); sc, op = scissors('sc', (.02, -.35, 1.6), .2); card(.3, 'TRIM = FASTER?')
    def draw(u, t):
        c.reset(); c.arms(((.25, 0, -.97), (.15, -.3, -.94)), ((-.3, -.3, -.9), (-.05, -.6, .8))); c.face(smile=1.1, brow=.8, jaw=.1 * abs(np.sin(t * 9)))
        b.reset(); b.arms(((.3, -.3, -.9), (-.1, -.9, .4)), ((-.3, 0, -.95), (-.2, -.2, -.96))); b.face(brow=.6); op(.5 + .5 * np.sin(t * 12)); sc.location = (.06, -.3, 1.62); sc.rotation_euler = (0, .25, 0)
        look(((0, -3.9, 1.5), (0, 0, 1.4), 50), ((0, -3.2, 1.6), (0, 0, 1.5), 52), ss(0, 1, u), focus=(-.3, -.1, 1.65), fstop=2.6)
    return draw
def s_snip():
    room((.16, .34, .50)); w = woman(); long_ = hair('l', headtop(w), 1.25, 900); short = hair('s', headtop(w), .55, 900, 8); top = headtop(w); R = np.random.default_rng(4)
    cut = strands('cut', [[(x, 0, 0), (x * 1.05, R.normal(0, .02), -.35), (x * 1.1 + R.normal(0, .03), 0, -.68)] for x in R.uniform(-.3, .3, 260)], .0017, HM(1)); sc, op = scissors('sc', (1.2, -.3, 1.13), .42); gh = hand('gh'); card(.3, 'SNIP!')
    def draw(u, t):
        x = 1.6 - 1.35 * ss(0, .22, u) + 1.6 * ss(.55, .8, u); sc.location = (x, -.3, 1.13); gh.location = (x + .47, -.3, 1.08); op(1 - ss(.24, .28, u)); done = u > .27
        for o in long_: o.hide_render = done
        for o in short: o.hide_render = not done
        d = max(0., u - .28); cut.hide_render = not done; cut.location = (0, -.12, 1.12 - 5.5 * d * d); w.reset(); down(w); w.face(brow=1.0 * (u < .5), wide=1.0 * (u < .5), jaw=.15 * (u < .5), smile=.8 * (u >= .5))
        look(((0, -3.6, 1.2), (0, 0, 1.15), 50), ((0, -3.0, 1.3), (0, 0, 1.25), 52), ss(0, 1, u), focus=(0, -.2, 1.3), fstop=2.6)
    return draw
def s_still():
    inskin(); b, h = follicle(); a = worker('Construction_Male_04', -.66, -.2, 1.35); c = worker('Construction_Male_02', .66, -.2, -1.35); card(.2, "DIDN'T NOTICE")
    def draw(u, t):
        for k, w in enumerate((a, c)): w.reset(); push(w, .25 + .4 * np.sin(t * 11 + k * 3))
        h.location.z = -.7 + .5 * u; look(((0, -7.4, -1.5), (0, 0, -1.6), 62), ((0, -9.2, -.6), (0, 0, -.9), 62), ss(0, 1, u))
    return draw
def s_tips():
    bg(SKY, .9); sun(3.0, 50, 30); area('fill', (-3, -5, 0), (0, 0, -1), 3, 120); sh = mat('shaft', (.34, .17, .06), .35, coat=.4); tubes('shaft', [[(0, 0, -5), (0, 0, .5)]], .55, sh, 24); so = ball('sun_', (2.0, 1.5, 2.6), .7, emis('sunm', (1, .55, .06), 2.5))
    for i in range(60):
        a = i * 2.4; z = -3.6 + i * .068; lift = max(0, z + 1.2) * .55; cube('s%d' % i, (.5, .06, .34), (np.cos(a) * (.57 + lift * .18), np.sin(a) * (.57 + lift * .18), z), sh, .02, (lift * .8, 0, a + np.pi / 2))
    ends = [tubes('e%d' % i, [[(0, 0, .4), (np.cos(a) * .35, np.sin(a) * .35, 1.2), (np.cos(a) * 1.0, np.sin(a) * 1.0, 2.0)]], .13, sh, 10) for i, a in enumerate((0.2, 2.2, 4.3))]
    br = empty('brush', (-4, -.9, -1.2)); cube('bh', (.5, .5, 2.0), (-.55, 0, 0), mat('grip', (.60, .02, .015), .3, coat=.6), .15, parent=br)
    for i in range(14): tubes('br%d' % i, [[(-.3, 0, -.9 + i * .14), (.25, 0, -.9 + i * .14)]], .03, mat('ink', (.02, .02, .02), .6), 6, br)
    card(.05, 'SUN + BRUSHING'); card(.72, 'SNAP!')
    def draw(u, t):
        br.location = (-.9 if .25 < u < .7 else -4, -.2, -1.6 + 1.8 * abs((u * 5) % 1)); q = max(0, u - .72); ends[0].location = (7 * q, 0, -14 * q * q); so.scale = (1 + .08 * np.sin(t * 5),) * 3
        a = -1.6 + .3 * u; cam((11 * np.cos(a), 11 * np.sin(a), 1.0), (0, 0, -.4), 60)
    return draw
def s_record():
    street(); top = 5.6; w = P.Person('Female_Adult_08', (0, .4, top - 1.69)); down(w, .2); w.face(smile=1.0); head = headtop(w)
    for x in (-.45, .45): cube('leg%d' % int(x > 0), (.1, .1, top - 1.7), (x, .75, (top - 1.7) / 2), steel(), .02)
    cube('plat', (1.2, .9, .1), (0, .55, top - 1.74), mat('wood', (.20, .09, .04), .4), .02); hair('h', head, head.z - .06, 1400, 4, .0035)
    cube('pole', (.22, .08, top), (.85, .4, top / 2), mat('yel', (.9, .65, .05), .4), .01)
    for i in range(int(top / .25) + 1): cube('m%d' % i, (.22 if i % 4 == 0 else .11, .04, .03), (.80, .34, i * .25), mat('ink', (.02, .02, .02), .6), 0)
    a = P.Person('Male_Adult_01', (-1.2, -.1, 0), .5); up(a); a.turn('Head', (1, 0, 0), -.45); a.face(jaw=.22, brow=1.2, wide=1); b = P.Person('Male_Adult_06', (1.55, .1, 0), -.5); b.arms(((.3, -.2, -.93), (.1, -.25, -.96)), ((-.75, -.55, .1), (.05, -.45, .89))); b.turn('Head', (1, 0, 0), -.45); b.face(jaw=.2, brow=1.0)
    card(.45, 'OVER 5.5 METRES', .5, .10)
    def draw(u, t):
        look(((0, -5.5, 1.5), (0, 0, 1.2), 40), ((0, -13.5, 3.0), (0, 0, 3.1), 40), ss(0, .75, u))
    return draw
def s_send():
    street(); m = P.Person('Male_Adult_06', (0, 0, 0)); ph = cube('phone', (.085, .014, .17), (0, 0, 0), mat('phm', (.02, .02, .025), .2, coat=1.), .01); ph = bpy.data.objects['phone']; card(.1, 'SEND THIS')
    cube('scr', (.074, .004, .155), (0, .009, 0), emis('scrm', (.25, .75, .9), 1.2), 0, parent=ph); card(.5, 'TO A FRIEND')
    def draw(u, t):
        m.reset(); m.arms(((.25, 0, -.97), (.15, -.2, -.97)), ((-.2, -.35, -.9), (.3, -.7, .65))); m.turn('Head', (1, 0, 0), .3 * (1 - ss(.45, .6, u))); m.face(smile=1.2 * ss(.3, .6, u), brow=.6)
        hp = m.pos('R Hand'); ph.location = hp + Vector((.03, -.05, .06)); ph.rotation_euler = (-.4, 0, .2); look(((0, -2.4, 1.5), (0, 0, 1.42), 50), ((0, -1.9, 1.55), (0, 0, 1.5), 55), ss(0, 1, u), focus=(0, -.2, 1.5), fstop=2.2)
    return draw
def s_loop():
    sc, op, gh = hook()
    def draw(u, t):
        place_sc(sc, gh, op, .92, 1.0); look(((.02, -4.2, 1.1), (0, 0, 1.05), 43), ((.02, -5.2, 1.2), (0, 0, 1.02), 43), ss(0, 1, u), focus=(0, -.2, 1.35), fstop=2.6)
    return draw
def s_growing():
    """cutaway: a real head of hair getting longer while we circle it"""
    room((.55, .30, .12), (.30, .20, .14)); w = woman(); w.face(smile=.9); h = hair('h', headtop(w), 1.3, 1100); top = headtop(w).z; card(.1, 'GROWING')
    def draw(u, t):
        shrink(h, .3 + .7 * ss(0, .9, u), top); w.reset(); down(w); w.face(smile=1.0); look(((0, -3.4, 1.4), (0, 0, 1.3), 50), ((0, -2.7, 1.2), (0, 0, 1.15), 50), ss(0, 1, u))
    return draw
# (function, line, part of line where it starts)
SH = [(s_hook, 0, 0), (s_nope, 1, 0), (s_stop, 2, 0), (s_meet, 3, 0), (s_cells, 4, 0), (s_growing, 4, .62), (s_dead, 5, 0), (s_shut, 6, 0), (s_grow, 7, 0), (s_growing, 7, .55), (s_rest, 8, 0), (s_hundred, 9, 0), (s_genes, 10, 0),
      (s_trim, 11, 0), (s_snip, 12, 0), (s_still, 12, .55), (s_tips, 13, 0), (s_record, 14, 0), (s_send, 15, 0), (s_loop, 15, .62)]
def bounds(): return [0.] + [round(L[l][0] + f * (L[l][1] - L[l][0]) - .12, 2) for _, l, f in SH[1:]] + [END]
if __name__ == '__main__':
    B = bounds(); mode = A_[4]; FR = [float(x) for x in A_[5].split(',')] if mode == 'stills' else [n / FPS for n in range(int(END * FPS))]
    if mode == 'seq': FR = FR[int(A_[5]):int(A_[6])]
    cur = None
    for t in FR:
        p = '%s/%05d.png' % (OUT, round(t * FPS))
        if mode == 'seq' and os.path.exists(p): continue
        i = max(j for j in range(len(SH)) if t >= B[j] - 1e-6)
        if i != cur:
            start(W, W * 16 // 9, SPP); sc_().view_settings.view_transform = 'Standard'; LABEL.clear(); P.ALL.clear(); MOVE[:2] = MOVES[i]; draw = SH[i][0](); cur = i
            base = [{b.name: b.matrix_basis.copy() for b in p.arm.pose.bones} for p in P.ALL]
            json.dump(dict(t0=B[i], t1=B[i + 1], cards=LABEL, name=SH[i][0].__name__), open('%s/S%02d.json' % (OUT, i), 'w'))
        u = min(1, max(0, (t - B[i]) / (B[i + 1] - B[i]))); MOVE[2] = u
        for p_, m in zip(P.ALL, base):
            for b in p_.arm.pose.bones: b.matrix_basis = m[b.name].copy()
        bpy.context.view_layer.update(); draw(u, t)
        for k, p_ in enumerate(P.ALL): p_.idle(t, k)
        shoot(p + '.t.png'); os.rename(p + '.t.png', p); print(i, SH[i][0].__name__, round(t, 2), flush=True)
