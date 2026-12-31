"""3 s hook: the mosquito's needle searching under the skin.  GPU version.  blender -b -P bite_gpu.py -- <out> <width> <samples> all|t,t"""
import sys, os, math, random; A = sys.argv[sys.argv.index('--') + 1:]; OUT, W, SPP, WHAT = os.path.abspath(A[0]), int(A[1]), int(A[2]), A[3]
import bpy; from mathutils import Vector as V, noise
os.makedirs(OUT, exist_ok=True); random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA'):
    prefs.compute_device_type = kind; prefs.refresh_devices()
    if any(d.type == kind for d in prefs.devices): break
for d in prefs.devices: d.use = d.type == kind
used = [d.name for d in prefs.devices if d.use]; print('GPU', kind, used, flush=True)
if not used: sys.exit('no graphics card found, not rendering on CPU')
sc.cycles.device = 'GPU'; sc.render.use_persistent_data = True; sc.cycles.adaptive_threshold = .02; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24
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
def tissue(n, c1, c2, scale, rough=.45, sss=.5, coat=.15, bump=.5, cells=0., cs=40.):
    """two-colour mottled tissue with fine grain, optional cell / pore pattern"""
    m = mat(n, c1, rough, sss=sss, coat=coat); t = m.node_tree; b = t.nodes['Principled BSDF']; N = t.nodes.new
    co = N('ShaderNodeNewGeometry').outputs['Position']
    big = N('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = scale; big.inputs['Detail'].default_value = 8; big.inputs['Roughness'].default_value = .65; t.links.new(co, big.inputs['Vector'])
    ramp = N('ShaderNodeValToRGB'); e = ramp.color_ramp.elements; e[0].position, e[0].color = .36, (*c1, 1); e[1].position, e[1].color = .66, (*c2, 1); t.links.new(big.outputs['Fac'], ramp.inputs['Fac'])
    col = ramp.outputs['Color']
    fine = N('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = scale * 9; fine.inputs['Detail'].default_value = 4; t.links.new(co, fine.inputs['Vector'])
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .03; t.links.new(fine.outputs['Fac'], bp.inputs['Height']); nrm = bp.outputs['Normal']
    if cells:
        vo = N('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = cs; t.links.new(co, vo.inputs['Vector'])
        mr = N('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = .09; t.links.new(vo.outputs['Distance'], mr.inputs['Value'])
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        inv = N('ShaderNodeMapRange'); inv.inputs['To Min'].default_value = cells; inv.inputs['To Max'].default_value = 0; t.links.new(mr.outputs['Result'], inv.inputs['Value'])
        t.links.new(inv.outputs['Result'], mx.inputs['Factor']); t.links.new(col, mx.inputs['A']); mx.inputs['B'].default_value = (.35, .2, .18, 1); col = mx.outputs['Result']
        b2 = N('ShaderNodeBump'); b2.inputs['Strength'].default_value = cells; b2.inputs['Distance'].default_value = .025; t.links.new(mr.outputs['Result'], b2.inputs['Height']); t.links.new(nrm, b2.inputs['Normal']); nrm = b2.outputs['Normal']
    t.links.new(col, b.inputs['Base Color']); t.links.new(nrm, b.inputs['Normal']); return m
skin = tissue('skin', (.46, .20, .12), (.62, .31, .20), 3.5, .42, .7, .25, .45, cells=.45, cs=13)
def hgt(x, y): return .045 * noise.noise(V((x * 2.1, y * 2.1, 0))) + .016 * noise.noise(V((x * 8, y * 8, 1))) + .006 * noise.noise(V((x * 25, y * 25, 2))) - .05 * math.exp(-(x * x + (y - .08) ** 2) / .03)
NX, NY = 320, 180; xs = [-4 + 8 * i / NX for i in range(NX + 1)]; ys = [4.5 * (j / NY) ** 1.3 for j in range(NY + 1)]
def grid(n, nx, ny, m):
    return [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
mesh('top', [(x, y, hgt(x, y)) for y in ys for x in xs], grid('top', NX, NY, skin), skin)
def curves(n, m, bevel=1., res=2):
    cu = bpy.data.curves.new(n, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = bevel; cu.bevel_resolution = res; cu.use_fill_caps = True; add(n, cu, m); return cu
def strand(cu, pts, r0, r1, k=6):
    path = smooth_path(pts, k); sp = cu.splines.new('POLY'); sp.points.add(len(path) - 1)
    for i, q in enumerate(path): sp.points[i].co = (*q, 1); sp.points[i].radius = r0 + (r1 - r0) * i / (len(path) - 1)
# short body hairs on the skin
fine_hair = curves('vellus', mat('vellus', (.35, .2, .12), .4), res=1)
for i in range(420):
    x, y = random.uniform(-1.8, 2.2), random.uniform(.03, 1.6) ; p = V((x, y, hgt(x, y))); h = random.uniform(.05, .16); d = V((random.uniform(-.06, .06), random.uniform(-.04, .04), 0))
    strand(fine_hair, [p, p + V((0, 0, h * .7)) + d * .5, p + V((0, 0, h)) + d * 1.6], .0022, .0004, 4)
# layer borders are shared by both neighbours, so there are no black gaps
def b0(x): return hgt(x, 0)
def b1(x): return -.17 + .045 * math.sin(x * 9 + 2 * noise.noise(V((x * 2, 5, 0)))) + .02 * noise.noise(V((x * 7, 1, 0)))
def b2(x): return -.245 + .040 * math.sin(x * 9 + .5 + 2 * noise.noise(V((x * 2, 5, 0)))) + .02 * noise.noise(V((x * 6, 2, 0)))
def band(n, top, bot, m, nz, relief, y=0.):
    v = []
    for j in range(nz + 1):
        u = j / nz
        for x in xs:
            z = top(x) * (1 - u) + bot(x) * u
            d = relief * (noise.noise(V((x * 7, z * 7, 4))) + .5 * noise.noise(V((x * 19, z * 19, 5)))) - .025 * math.sin(math.pi * u)
            v.append((x, y + d * min(1, 8 * u), z))
    mesh(n, v, grid(n, NX, nz, m), m)
band('epi', b0, b1, tissue('epi', (.40, .15, .09), (.62, .30, .18), 9, .5, .5, .1, .8, cells=.45, cs=22), 14, .03)
band('epi2', b1, b2, tissue('epi2', (.66, .25, .22), (.80, .42, .34), 14, .4, .5, .3, .7, cells=.35, cs=34), 6, .02)
derm = tissue('derm', (.27, .050, .045), (.55, .17, .13), 4.5, .42, .3, .15, .8, cells=.22, cs=9); dbsdf = derm.node_tree.nodes['Principled BSDF']
band('derm', b2, lambda x: -2.6 + .08 * noise.noise(V((x * 3, 0, 2))), derm, 90, .07, .008)
mesh('back', [(-5, 1.3, -5), (5, 1.3, -5), (5, 1.3, -.02), (-5, 1.3, -.02)], [(0, 1, 2, 3)], tissue('back', (.020, .003, .005), (.085, .012, .014), 2.2, .8, 0, 0, 1.), False)
# wavy collagen bundles
def rvec(a, b, c): return V((random.uniform(-a, a), random.uniform(-b, b), random.uniform(-c, c)))
fib = curves('fib', mat('fib', (.62, .27, .22), .32, emit=(.35, .08, .05), es=.10, coat=.4))
for i in range(75):
    c = V((random.uniform(-1.9, 2.1), random.uniform(.45, 1.2), random.uniform(-2.7, -.35))); d = V((random.uniform(.35, .8) * random.choice((-1, 1)), random.uniform(-.1, .1), random.uniform(-.3, .3)))
    pts = [c + d * (k / 4) + rvec(.05, .05, .07) for k in range(5)]
    for s in range(6): strand(fib, [p + rvec(.022, .022, .022) for p in pts], .0065, .0025, 8)
def lump(seed, amp, f):
    me = bpy.data.meshes.new('l'); me.from_pydata([V(v) * (1 + amp * noise.noise(V(v) * f + V((seed, 0, 0)))) for v in SV], [], SF)
    for p in me.polygons: p.use_smooth = True
    return me
def place(me, c, sc_, m, rot=None):
    o = add('i', me); o.location = c; o.scale = sc_; o.rotation_euler = rot or (random.random() * 6, random.random() * 6, random.random() * 6)
    if not me.materials: me.materials.append(m)
    return o
cellm = mat('cell', (.55, .18, .17), .2, .55, (.45, .10, .08), .20, coat=.6); nucm = mat('nuc', (.20, .02, .07), .4, emit=(.4, .03, .12), es=.35)
shells = [lump(i * 9.1, .17, 1.4) for i in range(6)]; nuc = lump(3.3, .2, 2.)
for i in range(120):
    c = V((random.uniform(-1.9, 2.1), random.uniform(.25, 1.1), random.uniform(-2.8, -.3))); r = random.uniform(.03, .08); long = random.choice((1, 1, 1.9)); rot = (random.random(), random.uniform(-.6, .6), random.random())
    place(shells[i % 6], c, (r * long, r * .7, r * .8), cellm, rot); place(nuc, c, (r * .42 * long, r * .3, r * .34), nucm, rot)
fatm = tissue('fat', (.70, .40, .07), (.86, .62, .20), 9, .22, .6, .6, .35)
fats = [lump(i * 4.7, .14, 2.2) for i in range(6)]
for i in range(170):
    r = random.uniform(.10, .22); place(fats[i % 6], (random.uniform(-2.2, 2.4), random.uniform(.2, 1.0), random.uniform(-3.4, -2.5)), (r, r, r * .9), fatm)
# tiny floating specks for depth
dust = mat('dust', (.8, .5, .35), .5, emit=(1, .55, .3), es=1.2); speck = lump(1., 0, 1)
for i in range(260): r = random.uniform(.002, .007); place(speck, (random.uniform(-1.6, 1.9), random.uniform(-.9, 1.0), random.uniform(-2.4, .9)), (r,) * 3, dust)
# ---------- blood vessels ----------
ves = mat('ves', (.45, .006, .01), .12, .5, (.8, .02, .01), .25, coat=1.); vb = ves.node_tree.nodes['Principled BSDF']
lw = ves.node_tree.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35
rim = ves.node_tree.nodes.new('ShaderNodeMapRange'); rim.inputs['To Min'].default_value = .22; rim.inputs['To Max'].default_value = .95
ves.node_tree.links.new(lw.outputs['Facing'], rim.inputs['Value']); ves.node_tree.links.new(rim.outputs['Result'], vb.inputs['Alpha'])
MAIN = [(-2.2, .16, -1.25), (-1.0, .2, -1.55), (-.1, .14, -1.42), (.55, .12, -1.56), (1.3, .2, -1.35), (2.4, .2, -1.6)]
tube(MAIN, .17, ves, .17, 16)
for pts, r in (([(-1.0, .2, -1.55), (-1.2, .35, -.9), (-.8, .4, -.55)], .05), ([(.9, .18, -1.45), (1.15, .3, -.9), (1.6, .35, -.6)], .055), ([(-.1, .14, -1.42), (-.4, .4, -2.0), (-1.3, .5, -2.3)], .06), ([(1.3, .2, -1.35), (1.2, .5, -2.1), (1.9, .5, -2.4)], .05)):
    tube(pts, r, ves, r * .45, 14)
path = smooth_path(MAIN, 30); rbc = mat('rbc', (.55, .01, .008), .25, emit=(1, .04, .01), es=.28, coat=.8, sss=.3)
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
for i in range(190):
    o = mesh('rbc', DV, DF, rbc); o.scale = (random.uniform(.048, .064),) * 3; cells.append((o, random.random(), V((0, random.uniform(-.09, .06), random.uniform(-.1, .1))), (random.random() * 3, random.random() * 3, random.random() * 3)))

# ---------- mosquito ----------
chi = mat('chi', (.018, .013, .011), .32, coat=.6, bump=.3, bs=60); white = mat('white', (.72, .70, .66), .45, bump=.2, bs=60)
eye = mat('eye', (.05, .02, .008), .07, coat=1.); wing = mat('wing', (.55, .62, .70), .08, .16, coat=1.)
et = eye.node_tree; vo = et.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 90; et.links.new(et.nodes.new('ShaderNodeNewGeometry').outputs['Position'], vo.inputs['Vector'])
eb = et.nodes.new('ShaderNodeBump'); eb.invert = True; eb.inputs['Strength'].default_value = 1.; eb.inputs['Distance'].default_value = .012; et.links.new(vo.outputs['Distance'], eb.inputs['Height']); et.links.new(eb.outputs['Normal'], et.nodes['Principled BSDF'].inputs['Normal'])
wing.node_tree.nodes['Principled BSDF'].inputs['Thin Film Thickness'].default_value = 420; vein = mat('vein', (.09, .07, .06), .4)
hair = mat('hair', (.09, .065, .045), .5)
def fuzz(c, r, n, ln, th=.0022):
    for i in range(n):
        d = V((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized(); p = V(c) + V((d.x * r[0], d.y * r[1], d.z * r[2]))
        tube([p, p + d * ln * random.uniform(.5, 1.2) + V((.02, 0, 0))], th, hair, .0004, 2)
HEAD = V((0, .10, .80)); THX = V((.28, .12, .93))
ball(HEAD, .115, chi); ball(THX, (.23, .16, .17), chi, (0, -.25, 0)); fuzz(HEAD, (.11,) * 3, 90, .06); fuzz(THX, (.22, .15, .16), 520, .075)
for s in (-1, 1): ball(HEAD + V((-.02, s * .082, .012)), (.075, .06, .085), eye)
ax = V((.93, 0, .36))
def abdomen():
    ry = V((-ax.z, 0, ax.x)); seg, ring = 40, 160; v, f, band_ = [], [], []
    for i in range(ring + 1):
        u = i / ring; c = THX + V((.19, 0, .02)) + ax * (u * .86); g = (u * 8) % 1
        r = (.128 * (1 - (u * .84) ** 2) + .012) * min(1, .35 + u * 9) * (1 - .13 * math.exp(-(min(g, 1 - g) / .07) ** 2))
        if i == ring: r = .008
        for j in range(seg):
            a = 2 * math.pi * j / seg; v.append(c + V((0, 1, 0)) * r * math.cos(a) + ry * r * math.sin(a))
        band_.append(g < .2)
    for i in range(ring):
        for j in range(seg): a, b = i * seg + j, i * seg + (j + 1) % seg; f.append((a, b, b + seg, a + seg))
    o = mesh('abd', v, f, chi); o.data.materials.append(white)
    for k, p in enumerate(o.data.polygons): p.material_index = 1 if band_[k // seg] else 0
    for i in range(8):
        u = (i + .5) / 8; r = .128 * (1 - (u * .84) ** 2) + .012; fuzz(THX + V((.19, 0, .02)) + ax * (u * .86), (.06, r, r), 55, .042)
abdomen()
for s in (-1, 1):
    base = THX + V((.04, s * .1, .14)); tip = base + V((1.05, s * .42, .30))
    outline = [base, base + V((.3, s * .14, .19)), base + V((.75, s * .32, .33)), tip, base + V((.85, s * .34, .17)), base + V((.4, s * .17, .06))]
    edge = smooth_path(outline + [base], 8); mesh('wing', edge[:-1], [tuple(range(len(edge) - 1))], wing, False); tube(edge, .0035, vein, .0035, 1)
    for u, w in ((.3, 1), (.45, 2), (.6, 4), (.72, 1), (.86, 4)): q = outline[w].lerp(outline[w + 1], u); tube([base, base.lerp(q, .55) + V((0, 0, .012)), q], .0022, vein, .0008)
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
    found = ss((t - 2.4) / .35); vb.inputs['Emission Strength'].default_value = .22 + .4 * found; glow.data.energy = 4 * found
    co.location = kf(t, [(0, (.85, -4.5, 1.25)), (.55, (.6, -4.2, .95)), (1.55, (.05, -4.1, -.45)), (2.3, (.25, -3.6, -.85)), (3.0, (.45, -2.7, -1.05))])
    tg = kf(t, [(0, (.3, .08, .55)), (.55, (.18, .08, .35)), (1.55, (-.02, .08, -.78)), (2.3, (.14, .08, -1.0)), (3.0, (.3, .08, -1.22))])
    co.rotation_euler = (tg - co.location).to_track_quat('-Z', 'Y').to_euler()
    cam.dof.focus_distance = (V((0, .08, tg.z)) - co.location).length
FR = [n / 30 for n in range(90)] if WHAT == 'all' else [float(x) for x in WHAT.split(',')]
for t in FR:
    p = '%s/%05d.png' % (OUT, round(t * 30))
    if WHAT == 'all' and os.path.exists(p): continue
    draw(t); sc.render.filepath = p + '.t.png'; bpy.ops.render.render(write_still=True); os.replace(p + '.t.png', p); print('FRAME', round(t, 2), flush=True)
