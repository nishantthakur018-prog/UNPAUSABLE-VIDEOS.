"""The hole in an airplane window, 240 frames. Units are centimetres (window 25.4 x 35.6, hole 2.5 mm).
x = right, z = up, y = outwards. Run: python scene.py OUTDIR WIDTH SAMPLES [frames]"""
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Vector

OUT, W, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
SEL = sys.argv[4] if len(sys.argv) > 4 else 'all'
N = 240
rng = np.random.default_rng(5)
ease = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, t)))
HOLE = (0.0, -14.6)          # x, z of the bleed hole
HR = 0.125

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'; C = S.cycles
C.device = 'CPU'; C.samples = SPP; C.use_adaptive_sampling = True; C.use_denoising = True
C.denoiser = 'OPENIMAGEDENOISE'; C.max_bounces = 4; C.diffuse_bounces = 2; C.glossy_bounces = 2
C.transparent_max_bounces = 24; C.sample_clamp_indirect = 3
C.caustics_reflective = C.caustics_refractive = False
S.render.resolution_x, S.render.resolution_y = W, W * 16 // 9
S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Medium High Contrast'

# sky seen through the window: deep blue above, haze, a cloud deck below
wd = S.world = bpy.data.worlds.new('w'); wd.use_nodes = True
t = wd.node_tree; nd, ln = t.nodes, t.links
bg = nd['Background']
tc = nd.new('ShaderNodeTexCoord'); sep = nd.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs['Generated'], sep.inputs[0])
ramp = nd.new('ShaderNodeValToRGB'); mr = nd.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1
ln.new(sep.outputs['Z'], mr.inputs['Value']); ln.new(mr.outputs[0], ramp.inputs[0])
cr = ramp.color_ramp
for i, (p, c) in enumerate(((0.0, (.16, .24, .38)), (.47, (.80, .62, .48)), (.52, (.52, .66, .86)), (.72, (.07, .20, .55)), (1.0, (.008, .030, .14)))):
    e = cr.elements[i] if i < 2 else cr.elements.new(p)
    e.position = p; e.color = (*c, 1)
mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.2, 2.2, 11)
ns = nd.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.6; ns.inputs['Detail'].default_value = 7; ns.inputs['Roughness'].default_value = .62
ln.new(tc.outputs['Generated'], mp.inputs['Vector']); ln.new(mp.outputs[0], ns.inputs['Vector'])
cov = nd.new('ShaderNodeMapRange'); cov.inputs['From Min'].default_value = .46; cov.inputs['From Max'].default_value = .68
ln.new(ns.outputs['Fac'], cov.inputs['Value'])
below = nd.new('ShaderNodeMapRange'); below.inputs['From Min'].default_value = .03; below.inputs['From Max'].default_value = -.06
ln.new(sep.outputs['Z'], below.inputs['Value'])
mul = nd.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; ln.new(cov.outputs[0], mul.inputs[0]); ln.new(below.outputs[0], mul.inputs[1])
mix = nd.new('ShaderNodeMix'); mix.data_type = 'RGBA'
ln.new(mul.outputs[0], mix.inputs['Factor']); ln.new(ramp.outputs[0], mix.inputs['A'])
mix.inputs['B'].default_value = (1.25, 1.08, .96, 1)
ln.new(mix.outputs['Result'], bg.inputs['Color'])


def mat(name, col, rough=.5, metal=0.0, emit=0.0, bump=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = emit
    if bump:
        nd, ln = m.node_tree.nodes, m.node_tree.links
        g = nd.new('ShaderNodeNewGeometry'); tx = nd.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = bump[0]
        b = nd.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump[1]; b.inputs['Distance'].default_value = bump[2]
        ln.new(g.outputs['Position'], tx.inputs['Vector']); ln.new(tx.outputs['Fac'], b.inputs['Height']); ln.new(b.outputs[0], p.inputs['Normal'])
    return m


def glass(name, tint, edge):
    """Clear pane without refraction noise: see-through, a glossy sheen at glancing angles, and an optional glow."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    t = m.node_tree; nd, ln = t.nodes, t.links
    nd.remove(nd['Principled BSDF']); out = nd['Material Output']
    tr = nd.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tint, 1)
    gl = nd.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .06
    lw = nd.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = edge
    k = nd.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = .45; ln.new(lw.outputs['Fresnel'], k.inputs[0])
    mx = nd.new('ShaderNodeMixShader'); ln.new(k.outputs[0], mx.inputs[0]); ln.new(tr.outputs[0], mx.inputs[1]); ln.new(gl.outputs[0], mx.inputs[2])
    em = nd.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 0.0; em.name = 'glow'
    add = nd.new('ShaderNodeAddShader'); ln.new(mx.outputs[0], add.inputs[0]); ln.new(em.outputs[0], add.inputs[1])
    ln.new(add.outputs[0], out.inputs['Surface'])
    return m


def link(o):
    S.collection.objects.link(o); return o


def meshobj(name, verts, faces, mats, smooth=False, idx=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    for m in mats: me.materials.append(m)
    for i, p in enumerate(me.polygons):
        p.use_smooth = smooth
        if idx: p.material_index = idx[i]
    return link(bpy.data.objects.new(name, me))


def outline(w, h, n=72, k=3.2):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    return np.stack([w / 2 * np.sign(c) * np.abs(c) ** (2 / k), h / 2 * np.sign(s) * np.abs(s) ** (2 / k)], 1)


def plate(name, outer, inner, thick, face, side, y=0.0):
    """Flat plate in the x-z plane between two loops (inner may be None)."""
    bm = bmesh.new()
    loops = [outer] + ([] if inner is None else [inner])
    edges = []
    for lp in loops:
        vs = [bm.verts.new((p[0], -thick / 2, p[1])) for p in lp]
        edges += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    fill = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
    faces = [f for f in fill['geom'] if isinstance(f, bmesh.types.BMFace)]
    ext = bmesh.ops.extrude_face_region(bm, geom=faces)
    bmesh.ops.translate(bm, vec=(0, thick, 0), verts=[v for v in ext['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.material_index = 0 if abs(f.normal.y) > .7 else 1
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(face); me.materials.append(side)
    o = link(bpy.data.objects.new(name, me)); o.location.y = y
    return o


def tube(name, loop, y, r, m, seg=12):
    """A round rail following a loop in the x-z plane."""
    n = len(loop); V, F = [], []
    for i, p in enumerate(loop):
        t = loop[(i + 1) % n] - loop[i - 1]; t = t / np.linalg.norm(t)
        side = np.array([t[1], -t[0]])
        for j in range(seg):
            a = 2 * math.pi * j / seg
            q = p + side * math.cos(a) * r
            V.append((q[0], y + math.sin(a) * r, q[1]))
    F = [(i * seg + j, ((i + 1) % n) * seg + j, ((i + 1) % n) * seg + (j + 1) % seg, i * seg + (j + 1) % seg) for i in range(n) for j in range(seg)]
    return meshobj(name, V, F, [m], True)


WW, WH = 25.4, 35.6
hole_loop = np.array([(HOLE[0] + HR * math.cos(a), HOLE[1] + HR * math.sin(a)) for a in np.linspace(0, 6.283185, 32, endpoint=False)])
EDGE = {k: mat('edge' + k, c, .25, 0, e) for k, c, e in (('in', (.75, .82, .9), .25), ('mid', (.20, .85, .95), .9), ('out', (1.0, .62, .18), .6))}
G_in = glass('gin', (.97, .98, 1.0), .12)
G_mid = glass('gmid', (.90, .98, 1.0), .18)
G_out = glass('gout', (.92, .95, 1.0), .2)
inner = plate('inner', outline(WW + 1.2, WH + 1.2), None, .2, G_in, EDGE['in'])
middle = plate('middle', outline(WW + 1.6, WH + 1.6), hole_loop, .55, G_mid, EDGE['mid'])
outer = plate('outer', outline(WW + 2.0, WH + 2.0), None, .9, G_out, EDGE['out'])
rim = tube('rim', np.array(hole_loop), 0, .022, mat('rim', (.9, .95, 1.0), .18, .7, .15))
rim2 = tube('rim2', np.array(hole_loop), 0, .022, bpy.data.materials['rim'])
seals = [tube('seal_' + o.name, outline(o.dimensions.x, o.dimensions.z), 0, r, EDGE[k]) for o, k, r in ((inner, 'in', .16), (middle, 'mid', .25), (outer, 'out', .3))]

# cabin side wall with its moulded reveal and a half-open shade
PLASTIC = mat('plastic', (.20, .18, .165), .42, bump=(5.0, .22, .06))
TRIM = mat('trim', (.42, .40, .37), .28, bump=(9.0, .1, .03))
SHADE = mat('shade', (.16, .155, .15), .55, bump=(3.0, .2, .05))
plate('wall', np.array([(-140, -160), (140, -160), (140, 160), (-140, 160)], float), outline(WW + 2.4, WH + 2.4), 4.0, PLASTIC, PLASTIC, y=.5)
tube('reveal', outline(WW + 3.2, WH + 3.2), -1.6, 1.05, TRIM, 20)
tube('outerframe', outline(WW + 11, WH + 12), -1.5, .55, TRIM, 16)
shade = plate('shade', outline(WW - .6, 7.0, k=6), None, .5, SHADE, SHADE, y=1.9); shade.location.z = WH / 2 - 2.5
plate('shadegrip', outline(6.5, 1.0, k=6), None, .7, TRIM, TRIM, y=1.4).location.z = WH / 2 - 5.2

# wing and engine outside
SKIN = mat('wing', (.34, .37, .42), .42, .8)
A = [(40, 420, -150), (1500, 980, -95), (1500, 1120, -95), (40, 900, -150)]
V = A + [(x, y, z - 16) for x, y, z in A]
meshobj('wing', V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], [SKIN])

def sun(name, col, e, angle, rot):
    l = bpy.data.lights.new(name, 'SUN'); l.color = col; l.energy = e; l.angle = math.radians(angle)
    o = link(bpy.data.objects.new(name, l)); o.rotation_euler = [math.radians(a) for a in rot]


def area(name, loc, col, power, size, aim):
    l = bpy.data.lights.new(name, 'AREA'); l.color = col; l.energy = power; l.size = size
    o = link(bpy.data.objects.new(name, l)); o.location = loc; o.visible_glossy = False
    o.rotation_euler = Vector(Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


sun('sun', (1.0, .78, .55), 2.6, 3, (-62, 38, 0))        # low sun from outside
# cabin lamps: energy in watts for a cm-sized set
area('cabin', (-42, -55, 38), (1.0, .86, .70), 4200, 22, (0, 0, 0))
area('blue', (46, -30, -20), (.45, .65, 1.0), 3200, 18, (0, 0, -6))
area('top', (6, -16, 34), (1.0, .92, .84), 1500, 10, (0, 0, 10))


def sphere(name, r, m, sub=1):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return link(bpy.data.objects.new(name, me))


def instances(name, proto, n):
    out = []
    for i in range(n):
        o = link(bpy.data.objects.new('%s%d' % (name, i), proto.data)); out.append(o)
    proto.hide_render = True
    return out


AIR = mat('air', (.35, .90, 1.0), 1, 0, 3.0)
ICE = mat('ice', (.86, .94, 1.0), .15, .2, .35)
DUST = mat('dust', (1.0, .86, .62), 1, 0, 1.4)
halo = tube('halo', np.array([(HOLE[0] + .75 * math.cos(a), HOLE[1] + .75 * math.sin(a)) for a in np.linspace(0, 6.283185, 48, endpoint=False)]), 0, .07, mat('halo', (1.0, .62, .14), 1, 0, 4.0))
WATER = mat('water', (.75, .86, 1.0), .03, .6)
air = instances('air', sphere('airp', 1, AIR), 260)
frost = instances('frost', sphere('frostp', 1, ICE, 1), 170)
drops = instances('drop', sphere('dropp', 1, WATER, 2), 14)
snow = instances('snow', sphere('snowp', 1, ICE), 160)
dust = instances('dust', sphere('dustp', 1, DUST), 170)
AP = rng.random((260, 4))
FA = rng.uniform(0, 6.283, 170); FR = HR + .04 + rng.random(170) ** 2.2 * .8; FS = rng.uniform(.004, .014, 170)
DR = [(rng.uniform(-1.1, 1.1), rng.uniform(-.3, 1.4), rng.uniform(.018, .045), rng.uniform(0, 30)) for _ in range(14)]
SN = rng.random((160, 3)); DP = rng.uniform(-1, 1, (170, 3)); DS = rng.uniform(-1, 1, (170, 3))

# ---------- pane positions ----------
REST = {'inner': -1.7, 'middle': -.55, 'outer': .9}


def ypos(f):
    """Panes sit in the wall, slide out into the cabin (gaps widened to be readable), then go home."""
    apart = {'inner': -27.0, 'middle': -15.5, 'outer': -4.5}
    flow = {'inner': -26.0, 'middle': -9.5, 'outer': -5.0}
    k = ease((f - 74) / 26); m = ease((f - 128) / 18); b = ease((f - 190) / 24)
    out = {}
    for n in REST:
        v = REST[n] + (apart[n] - REST[n]) * k
        v += (flow[n] - apart[n]) * m
        out[n] = v + (REST[n] - flow[n]) * b
    return out


# ---------- camera ----------
cam = bpy.data.cameras.new('cam'); cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36
cob = link(bpy.data.objects.new('cam', cam)); S.camera = cob
cam.clip_start, cam.clip_end = .05, 20000
H0 = (HOLE[0], REST['middle'] - .3, HOLE[1])
#      frame  target                 distance azimuth elevation lens
KEYS = [(0, H0, 3.0, -7, -10, 70), (32, H0, 5.6, -4, -6, 70), (42, (0, -.5, -13.5), 30, -2, -2, 55), (52, (0, -.3, -9), 58, 0, 0, 48), (66, (0, 0, -1), 88, 0, 1, 45),
        (78, (0, -3, -1), 96, -12, 4, 45), (106, (0, -15, -1), 118, -48, 12, 50), (126, (0, -14, -2), 112, -56, 11, 50),
        (148, (0, -7.5, -12.5), 40, -64, 9, 50), (168, (0, -7.2, -11.5), 46, -56, 10, 50),
        (186, (0, -7, -2), 104, -34, 7, 50), (212, (0, -1, -2), 82, -8, 3, 45), (222, (0, -.8, -11), 44, 2, 2, 55), (231, (0, -.8, -14), 17, -3, -3, 62),
        (239, H0, 3.04, -7.1, -10, 70)]
K = [np.array([k[0], *k[1], math.log(k[2]), k[3], k[4], k[5]], float) for k in KEYS]


def spline(f):
    i = max(0, min(len(K) - 2, sum(1 for k in K if k[0] <= f) - 1))
    a, b = K[i], K[i + 1]; h = b[0] - a[0]; t = min(1, max(0, (f - a[0]) / h))
    def slope(j):
        if j <= 0 or j >= len(K) - 1: return np.zeros_like(K[0])
        d0 = (K[j] - K[j - 1]) / (K[j][0] - K[j - 1][0]); d1 = (K[j + 1] - K[j]) / (K[j + 1][0] - K[j][0])
        return np.where(d0 * d1 > 0, 2 * d0 * d1 / (d0 + d1 + 1e-9), 0)
    t2, t3 = t * t, t * t * t
    v = (2 * t3 - 3 * t2 + 1) * a + (t3 - 2 * t2 + t) * h * slope(i) + (-2 * t3 + 3 * t2) * b + (t3 - t2) * h * slope(i + 1)
    return v[1:4], math.exp(v[4]), v[5], v[6], v[7]


def frame(f):
    y = ypos(f)
    inner.location.y, middle.location.y, outer.location.y = y['inner'], y['middle'], y['outer']
    for s, n in zip(seals, ('inner', 'middle', 'outer')): s.location.y = y[n]
    rim.location = (0, y['middle'] - .29, 0); rim2.location = (0, y['middle'] + .29, 0)
    tg, d, az, el, lens = spline(f)
    az, el = math.radians(az), math.radians(el)
    off = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)])
    pos = tg + off * d
    cob.location = tuple(pos)
    q = Vector(tuple(-off)).to_track_quat('-Z', 'Y'); cob.rotation_euler = q.to_euler()
    cam.lens = lens; cam.dof.use_dof = True; cam.dof.focus_distance = d
    rad = d * (.022 if d < 12 else .004)
    cam.dof.aperture_fstop = lens / 1000 / (2 * rad)
    fw = np.array(q @ Vector((0, 0, -1))); rt = np.array(q @ Vector((1, 0, 0))); up = np.array(q @ Vector((0, 1, 0)))
    # outer pane lights up when it carries the load
    g = bpy.data.materials['gout'].node_tree.nodes['glow']
    g.inputs['Color'].default_value = (1.0, .55, .12, 1)
    part = ease((f - 76) / 14) * (1 - ease((f - 196) / 14))
    load = ease((f - 160) / 12) * (1 - ease((f - 196) / 12))
    g.inputs['Strength'].default_value = .025 * part + .16 * load * (1 + .25 * math.sin(f * .7))
    # air: from the cabin, through the hole, spreading onto the outer pane
    flowing = ease((f - 134) / 12) * (1 - ease((f - 188) / 8))
    hole = np.array([HOLE[0], y['middle'], HOLE[1]])
    for i, o in enumerate(air):
        o.hide_render = i >= int(len(air) * flowing)
        u = (AP[i, 0] + (f - 134) / 30 * .9) % 1.0
        ang, sp = AP[i, 1] * 6.283, AP[i, 2]
        if u < .5:                       # funnel in from the cabin side
            k = 1 - u / .5
            spread = .05 + 3.6 * k ** 1.4 * sp
            p = hole + (math.cos(ang) * spread, -9 * k, math.sin(ang) * spread)
        else:                            # fan out across the gap onto the outer pane
            k = (u - .5) / .5
            gap = y['outer'] - y['middle'] - .55
            spread = .05 + 7.5 * k * math.sqrt(sp)
            p = hole + (math.cos(ang) * spread, gap * min(1, k * 1.6), math.sin(ang) * spread * (1.0 if math.sin(ang) > 0 else .35))
        o.location = tuple(p); o.scale = (.12 + .09 * AP[i, 3],) * 3
    halo.hide_render = flowing < .3; halo.location = (0, y['middle'] - .34, 0)
    # glass faintly coloured only while the panes are apart
    part = ease((f - 76) / 14) * (1 - ease((f - 196) / 14))
    for nm, col, st in (('gin', (.7, .8, 1.0), .012), ('gmid', (.2, .8, 1.0), .035)):
        n_ = bpy.data.materials[nm].node_tree.nodes['glow']; n_.inputs['Color'].default_value = (*col, 1); n_.inputs['Strength'].default_value = st * part
    for k_, e_ in (('in', .25), ('mid', .9), ('out', .6)):
        bpy.data.materials['edge' + k_].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .06 + e_ * part
    # frost around the hole: there at the start, gone when the hole has done its job, back for the loop
    fk = max(1 - ease((f - 178) / 30), ease((f - 214) / 22))
    for i, o in enumerate(frost):
        o.location = (HOLE[0] + math.cos(FA[i]) * FR[i], y['middle'] - .285, HOLE[1] + math.sin(FA[i]) * FR[i])
        o.scale = (FS[i] * fk, FS[i] * fk * .35, FS[i] * fk * 2.2)
        o.rotation_euler = (0, FA[i] * 3, 0)
        o.hide_render = fk < .02
    # a few water beads slide down under gravity
    for o, (dx, dz, r, t0) in zip(drops, DR):
        s = max(0, (f - t0) % 120 - 45) / 30
        z = HOLE[1] + dz - .5 * 1.6 * s * s            # sticking water: slow slide
        o.location = (HOLE[0] + dx + (0 if abs(dx) > .3 else .45), y['middle'] - .29, z)
        o.scale = (r, r * .6, r * (1.15 + min(1, s)))
        o.hide_render = f >= 74 and f < 214
    for i, o in enumerate(snow):        # ice crystals rushing past outside
        x = ((SN[i, 0] * 400 - f * 7.5) % 400) - 200
        o.location = (x, 30 + SN[i, 1] * 260, -120 + SN[i, 2] * 240 - .6 * (f % 40))
        o.scale = (2.4, .16, .16)
    span = min(d, 60)
    q3 = (DP + DS * (f / 30) * .06 + 1) % 2 - 1
    for i, o in enumerate(dust):
        p = pos + fw * (span * (.9 + .6 * q3[i, 2])) + rt * (q3[i, 0] * span * .3) + up * (q3[i, 1] * span * .5)
        o.location = tuple(p); o.scale = (span * .0007,) * 3


os.makedirs(OUT, exist_ok=True)
if SEL == 'all': todo = range(N)
elif '-' in SEL: todo = range(int(SEL.split('-')[0]), int(SEL.split('-')[1]) + 1)
else: todo = [int(v) for v in SEL.split(',')]
for f in todo:
    p = os.path.join(OUT, 'f%04d.png' % f)
    if os.path.exists(p): continue
    frame(f); S.frame_set(f)
    S.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, flush=True)
print('DONE', flush=True)
