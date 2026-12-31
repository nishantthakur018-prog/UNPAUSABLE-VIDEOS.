"""3 s hook: the mosquito's needle searching under the skin.  bite.py <out> <width> <samples> all|t,t"""
import sys, os, math, random; A = sys.argv[1:]; OUT, W, SPP, WHAT = A[0], int(A[1]), int(A[2]), A[3]
import bpy; from mathutils import Vector as V, noise
os.makedirs(OUT, exist_ok=True); random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24
sc.render.resolution_x, sc.render.resolution_y = W, W * 16 // 9; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (.010, .007, .008, 1)
def mat(n, col, rough=.45, alpha=1., emit=None, es=0., sss=0., coat=0., bump=0., bs=8.):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Alpha'].default_value = alpha; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Scale'].default_value = .08
    if bump:
        nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = bs; co = t.nodes.new('ShaderNodeNewGeometry'); t.links.new(co.outputs['Position'], nz.inputs['Vector'])
        bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .06; t.links.new(nz.outputs['Fac'], bp.inputs['Height']); t.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
def add(n, data, m=None):
    o = bpy.data.objects.new(n, data); sc.collection.objects.link(o)
    if m: data.materials.append(m)
    return o
def mesh(n, v, f, m, smooth=True):
    me = bpy.data.meshes.new(n); me.from_pydata(v, [], f); me.update()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return add(n, me, m)
def sphere_data(seg=32, ring=16):
    v = [(0, 0, 1)] + [(math.sin(math.pi * i / ring) * math.cos(2 * math.pi * j / seg), math.sin(math.pi * i / ring) * math.sin(2 * math.pi * j / seg), math.cos(math.pi * i / ring)) for i in range(1, ring) for j in range(seg)] + [(0, 0, -1)]
    f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for i in range(ring - 2):
        a, b = 1 + i * seg, 1 + (i + 1) * seg
        f += [(a + j, b + j, b + (j + 1) % seg, a + (j + 1) % seg) for j in range(seg)]
    last = len(v) - 1; a = 1 + (ring - 2) * seg; f += [(last, a + (j + 1) % seg, a + j) for j in range(seg)]
    return v, f
SV, SF = sphere_data()
def ball(c, r, m, rot=(0, 0, 0)):
    o = mesh('b', SV, SF, m); o.location = c; o.scale = r if hasattr(r, '__len__') else (r,) * 3; o.rotation_euler = rot; return o
def smooth_path(pts, k=10):
    p = [V(x) for x in pts]; p = [p[0]] + p + [p[-1]]; out = []
    for i in range(1, len(p) - 2):
        for s in range(k):
            u = s / k; a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
            out.append(.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3))
    out.append(p[-2]); return out
def tube(pts, r0, m, r1=None, k=10):
    path = smooth_path(pts, k); cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(path) - 1); r1 = r0 if r1 is None else r1
    for i, q in enumerate(path): sp.points[i].co = (*q, 1); sp.points[i].radius = r0 + (r1 - r0) * i / (len(path) - 1)
    return add('t', cu, m)

# ---------- skin ----------
skin = mat('skin', (.50, .24, .15), .5, sss=.6, bump=.55, bs=11)
def hgt(x, y): return .035 * noise.noise(V((x * 2.1, y * 2.1, 0))) + .012 * noise.noise(V((x * 9, y * 9, 1))) - .05 * math.exp(-(x * x + (y - .08) ** 2) / .03)
NX, NY = 220, 120; xs = [-4 + 8 * i / NX for i in range(NX + 1)]; ys = [4.5 * (j / NY) ** 1.3 for j in range(NY + 1)]
mesh('top', [(x, y, hgt(x, y) if y > 0 else hgt(x, 0)) for y in ys for x in xs], [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i) for j in range(NY) for i in range(NX)], skin)
def band(n, z0, z1, m, y=0.):
    mesh(n, [(x, y, (hgt(x, 0) if z0 is None else z0 + .05 * noise.noise(V((x * 3, 0, 2))))) for x in xs] + [(x, y, z1 + .06 * noise.noise(V((x * 2.6, 3, 0)))) for x in xs], [(i, i + 1, i + NX + 2, i + NX + 1) for i in range(NX)], m, False)
band('epi', None, -.17, mat('epi', (.42, .17, .10), .55, sss=.5, bump=.6, bs=18))
band('epi2', -.17, -.24, mat('epi2', (.62, .27, .22), .5, bump=.5, bs=22), .004)
derm = mat('derm', (.36, .09, .075), .35, coat=.3, bump=.35, bs=7); dbsdf = derm.node_tree.nodes['Principled BSDF']
band('derm', -.24, -2.6, derm, .008)
mesh('back', [(-5, 1.3, -5), (5, 1.3, -5), (5, 1.3, -.02), (-5, 1.3, -.02)], [(0, 1, 2, 3)], mat('back', (.045, .006, .008), .9, bump=.8, bs=5), False)
for i in range(150):
    c = V((random.uniform(-1.9, 2.1), random.uniform(.45, 1.2), random.uniform(-2.7, -.35)))
    tube([c, c + V((random.uniform(-.5, .5), random.uniform(-.1, .1), random.uniform(-.25, .25))), c + V((random.uniform(-.9, .9), 0, random.uniform(-.4, .4)))], .012, mat('fib', (.55, .22, .17), .5, emit=(.35, .08, .05), es=.12), .006, 6)
for i in range(130):
    c = (random.uniform(-1.9, 2.1), random.uniform(.25, 1.1), random.uniform(-2.8, -.3)); r = random.uniform(.025, .075)
    ball(c, (r, r * .7, r * .85), mat('cell', (.50, .16, .15), .3, .8, (.45, .10, .08), .18), (random.random(), random.random(), random.random()))
for i in range(60): ball((random.uniform(-2.2, 2.4), random.uniform(.2, 1.0), random.uniform(-3.3, -2.45)), random.uniform(.16, .27), mat('fat', (.75, .50, .14), .3, sss=.4, coat=.5))
# ---------- blood vessels ----------
ves = mat('ves', (.45, .006, .01), .18, .5, (.8, .02, .01), .25, coat=1.); vb = ves.node_tree.nodes['Principled BSDF']
MAIN = [(-2.2, .16, -1.25), (-1.0, .2, -1.55), (-.1, .14, -1.42), (.55, .12, -1.56), (1.3, .2, -1.35), (2.4, .2, -1.6)]
tube(MAIN, .17, ves, .17, 16)
for pts, r in (([(-1.0, .2, -1.55), (-1.2, .35, -.9), (-.8, .4, -.55)], .05), ([(.9, .18, -1.45), (1.15, .3, -.9), (1.6, .35, -.6)], .055), ([(-.1, .14, -1.42), (-.4, .4, -2.0), (-1.3, .5, -2.3)], .06), ([(1.3, .2, -1.35), (1.2, .5, -2.1), (1.9, .5, -2.4)], .05)):
    tube(pts, r, ves, r * .45, 14)
path = smooth_path(MAIN, 30); rbc = mat('rbc', (.55, .01, .008), .25, emit=(1, .04, .01), es=.55)
def disc(seg=24, ring=8):
    v, f = [], []
    for i in range(ring + 1):
        for j in range(seg):
            a = 2 * math.pi * j / seg; rr = math.sin(math.pi / 2 * i / ring)
            v.append((rr * math.cos(a), rr * math.sin(a), (.12 + .3 * rr * rr) * math.cos(math.pi / 2 * i / ring) ** .4 if i < ring else 0))
    n = len(v); v += [(x, y, -z) for x, y, z in v]
    for i in range(ring):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            f += [(a, b, b + seg, a + seg), (n + a, n + a + seg, n + b + seg, n + b)]
    return v, f
DV, DF = disc(); cells = []
for i in range(120):
    o = mesh('rbc', DV, DF, rbc); o.scale = (.062,) * 3; cells.append((o, random.random(), V((0, random.uniform(-.09, .06), random.uniform(-.1, .1))), (random.random() * 3, random.random() * 3, random.random() * 3)))

# ---------- mosquito ----------
chi = mat('chi', (.018, .013, .011), .32, coat=.6, bump=.3, bs=60); white = mat('white', (.72, .70, .66), .45, bump=.2, bs=60)
eye = mat('eye', (.028, .012, .006), .08, coat=1., bump=1., bs=130); wing = mat('wing', (.55, .62, .70), .1, .2, coat=1.); vein = mat('vein', (.09, .07, .06), .4)
hair = mat('hair', (.09, .065, .045), .5)
def fuzz(c, r, n, ln, th=.0022):
    for i in range(n):
        d = V((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized(); p = V(c) + V((d.x * r[0], d.y * r[1], d.z * r[2]))
        tube([p, p + d * ln * random.uniform(.5, 1.2) + V((.02, 0, 0))], th, hair, .0004, 2)
HEAD = V((0, .10, .80)); THX = V((.28, .12, .93))
ball(HEAD, .115, chi); ball(THX, (.23, .16, .17), chi, (0, -.25, 0)); fuzz(HEAD, (.11,) * 3, 90, .06); fuzz(THX, (.22, .15, .16), 260, .075)
for s in (-1, 1): ball(HEAD + V((-.02, s * .082, .012)), (.075, .06, .085), eye)
ax = V((.93, 0, .36))
for i in range(8):
    c = THX + V((.24, 0, .02)) + ax * (i * .105); r = .125 * (1 - (i / 9.5) ** 2) + .03
    ball(c, (.085, r, r), chi, (0, -.37, 0)); ball(c - ax * .048, (.02, r * 1.03, r * 1.03), white, (0, -.37, 0)); fuzz(c, (.07, r, r), 30, .045)
for s in (-1, 1):
    base = THX + V((.04, s * .1, .14)); tip = base + V((1.05, s * .42, .30))
    outline = [base, base + V((.3, s * .14, .19)), base + V((.75, s * .32, .33)), tip, base + V((.85, s * .34, .17)), base + V((.4, s * .17, .06))]
    mesh('wing', outline, [tuple(range(6))], wing, False); tube(outline + [base], .004, vein)
    for q in (outline[2], outline[3], outline[4]): tube([base, base.lerp(q, .5) + V((0, 0, .03)), q], .0035, vein, .0015)
    for k, (hx, fx, fy) in enumerate(((.14, -.55, .34), (.3, .30, .62), (.42, 1.15, .5))):
        hip = V((hx, .1 + s * .12, .84)); knee = V(((hx + fx) / 2, .12 + s * (fy * .75), 1.08 if k < 2 else 1.3)); ankle = V((fx * .93, .14 + s * fy, .28)); foot = V((fx, .16 + s * (fy + .05), .02))
        tube([hip, knee], .024, chi, .017, 2); tube([knee, ankle], .016, chi, .010, 2); tube([ankle, foot, foot + V((.09 if fx > 0 else -.09, 0, -.005))], .009, chi, .006, 3)
        for a, b in ((knee, ankle), (ankle, foot)):
            for u in (.18, .55, .9):
                q = a.lerp(b, u); tube([q, a.lerp(b, u + .07)], .0165 if a == knee else .011, white, None, 2)
    an = HEAD + V((-.09, s * .04, .03)); tube([an, an + V((-.22, s * .10, .12)), an + V((-.46, s * .2, .10))], .007, chi, .002)
    for i in range(12):
        u = (i + 1) / 13; q = an.lerp(an + V((-.46, s * .2, .10)), u) + V((0, 0, .06 * math.sin(math.pi * u)))
        for d in (-1, 1): tube([q, q + V((-.02, d * .03, d * .06))], .0016, hair, .0004, 2)
    tube([an + V((0, 0, -.04)), an + V((-.16, s * .03, -.10))], .014, chi, .008)
# the sheath folds back while the needle goes in
tube([HEAD + V((-.07, -.02, -.07)), V((-.30, .06, .46)), V((-.33, .06, .22)), V((-.035, .06, .03))], .019, chi, .012, 14)

# ---------- the needle ----------
steel = mat('needle', (.75, .42, .18), .2, emit=(1, .45, .08), es=1.1, coat=1.); tipm = mat('tip', (1, .8, .4), .2, emit=(1, .6, .15), es=14.)
sip = mat('sip', (1, .1, .02), .2, emit=(1, .03, .01), es=3.)
tube([HEAD + V((-.07, -.02, -.07)), V((-.085, .06, .40)), V((-.03, .06, .02))], .014, steel, .012, 14)
def ss(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def kf(t, keys):
    if t <= keys[0][0]: return V(keys[0][1])
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b: return V(x).lerp(V(y), ss((t - a) / (b - a)))
    return V(keys[-1][1])
def needle_points(t):
    """enters, probes left, pulls back, bends right, finds the vessel"""
    top = V((-.03, .06, .02))
    tip = kf(t, [(0, (-.01, .06, -.12)), (.9, (.03, .07, -.55)), (1.55, (-.42, .08, -1.02)), (1.95, (-.08, .08, -.72)), (2.45, (.44, .07, -1.50)), (3.0, (.47, .07, -1.54))])
    mid = top.lerp(tip, .5) + kf(t, [(0, (0, 0, 0)), (.9, (-.08, 0, 0)), (1.55, (.16, 0, .05)), (1.95, (0, 0, 0)), (2.45, (-.13, 0, -.08))])
    return [top, top.lerp(mid, .5) + V((.01, 0, 0)), mid, mid.lerp(tip, .5), tip]
moving = []
def L(n, loc, col, power, size):
    l = bpy.data.lights.new(n, 'AREA'); l.energy = power; l.color = col; l.size = size; o = add(n, l); o.location = loc; o.rotation_euler = (-V(loc) + V((0, 0, -.3))).to_track_quat('-Z', 'Y').to_euler(); return o
L('key', (-2.5, -2.5, 3.0), (1, .80, .62), 190, 1.6); L('rim', (2.6, 2.2, 2.2), (.35, .6, 1), 260, 1.2); L('rim2', (-2.4, 1.8, 1.2), (1, .35, .18), 90, 1.0); L('front', (.8, -3.5, -.6), (1, .72, .62), 35, 2.5)
glow = L('glow', (0, -.2, -1.4), (1, .12, .04), 0, .5)
cam = bpy.data.cameras.new('c'); cam.lens = 60; cam.dof.use_dof = True; cam.dof.aperture_fstop = .35; co = add('c', cam); sc.camera = co
def draw(t):
    for o in moving: bpy.data.objects.remove(o, do_unlink=True)
    moving.clear()
    pts = needle_points(t); n = tube(pts, .016, steel, .008, 14); moving.append(n); moving.append(ball(pts[-1], .022, tipm))
    moving.append(ball(pts[-1], .05, mat('halo', (1, .5, .1), .5, .18, (1, .5, .1), 3.)))
    if t > 2.45:
        path_n = smooth_path(pts, 14)[::-1]
        for k in range(6):
            u = (t - 2.45) * 1.7 - k * .13
            if 0 < u < 1: moving.append(ball(path_n[int(u * (len(path_n) - 1))], .033, sip))
        whole = [V((-.03, .06, .02)), V((-.085, .06, .40)), HEAD + V((-.07, -.02, -.07))]
        for k in range(4):
            u = (t - 2.45) * 1.7 - 1 - k * .13
            if 0 < u < 1: q = smooth_path(whole, 20); moving.append(ball(q[int(u * (len(q) - 1))], .03, sip))
    for o, ph, off, rot in cells:
        u = (ph + t * .10) % 1; o.location = path[int(u * (len(path) - 1))] + off; o.rotation_euler = (rot[0] + t * 1.5, rot[1] + t, rot[2])
    dbsdf.inputs['Alpha'].default_value = 1 - .9 * ss((t - .55) / .65)
    found = ss((t - 2.4) / .35); vb.inputs['Emission Strength'].default_value = .25 + .7 * found; glow.data.energy = 9 * found
    co.location = kf(t, [(0, (.85, -4.5, 1.25)), (.55, (.6, -4.2, .95)), (1.55, (.05, -4.1, -.45)), (2.3, (.25, -3.6, -.85)), (3.0, (.45, -2.7, -1.05))])
    tg = kf(t, [(0, (.3, .08, .55)), (.55, (.18, .08, .35)), (1.55, (-.02, .08, -.78)), (2.3, (.14, .08, -1.0)), (3.0, (.3, .08, -1.22))])
    co.rotation_euler = (tg - co.location).to_track_quat('-Z', 'Y').to_euler()
    cam.dof.focus_distance = (V((0, .08, tg.z)) - co.location).length
FR = [n / 30 for n in range(90)] if WHAT == 'all' else [float(x) for x in WHAT.split(',')]
for t in FR:
    p = '%s/%05d.png' % (OUT, round(t * 30))
    if WHAT == 'all' and os.path.exists(p): continue
    draw(t); sc.render.filepath = p + '.t.png'; bpy.ops.render.render(write_still=True); os.rename(p + '.t.png', p); print('FRAME', round(t, 2), flush=True)
