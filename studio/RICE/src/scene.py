"""Rice on a chessboard, 240 frames. Units are centimetres, so every grain is 7 x 2.1 x 1.8 mm.
Run: python scene.py OUTDIR WIDTH SAMPLES [frames: all | 0,24,90 | 0-119]"""
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Vector

OUT, W, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
SEL = sys.argv[4] if len(sys.argv) > 4 else 'all'
N, CUT, SQ, G, BULK, SLOPE = 240, 150, 5.5, 88.0, 0.031, math.tan(math.radians(35))
# frame on which each square's rice lands (sound.py reads the same list)
LAND = {1: 20, 2: 34, 3: 44, 4: 53, 5: 61, 6: 68, 7: 75, 8: 82, 9: 89, 10: 96, 11: 103, 12: 110, 13: 117, 14: 124}
rng = np.random.default_rng(7)
ease = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, t)))


def square(n):
    r, c = (n - 1) // 8, (n - 1) % 8
    if r % 2: c = 7 - c
    return np.array([(c - 3.5) * SQ, (r - 3.5) * SQ, 0.0])


def cone(n):
    rad = (3 * 2 ** (n - 1) * BULK / (math.pi * SLOPE)) ** (1 / 3)
    return rad, rad * SLOPE


# ---------- scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'; C = S.cycles
C.device = 'CPU'; C.samples = SPP; C.use_adaptive_sampling = True; C.use_denoising = True
C.denoiser = 'OPENIMAGEDENOISE'; C.max_bounces = 4; C.diffuse_bounces = 2; C.glossy_bounces = 2
C.sample_clamp_indirect = 3; C.caustics_reflective = C.caustics_refractive = False
S.render.resolution_x, S.render.resolution_y = W, W * 16 // 9
S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Medium High Contrast'
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True
BG = S.world.node_tree.nodes['Background']


def mat(name, col, rough=.5, metal=0.0, noise=None, bump=None, sss=0.0, emit=0.0, vary=0.0):
    """noise=(scale, colour2, stretch); bump=(scale, strength, distance)"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    t = m.node_tree; nd, ln = t.nodes, t.links
    p = nd['Principled BSDF']
    p.inputs['Base Color'].default_value = (*col, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = emit
    if sss:
        p.subsurface_method = 'BURLEY'
        p.inputs['Subsurface Weight'].default_value = 1.0; p.inputs['Subsurface Scale'].default_value = sss
    geo = nd.new('ShaderNodeNewGeometry')
    if noise:
        mp = nd.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = noise[2]
        tx = nd.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = noise[0]; tx.inputs['Detail'].default_value = 5
        rp = nd.new('ShaderNodeValToRGB')
        rp.color_ramp.elements[0].position = .38; rp.color_ramp.elements[0].color = (*col, 1)
        rp.color_ramp.elements[1].position = .66; rp.color_ramp.elements[1].color = (*noise[1], 1)
        ln.new(geo.outputs['Position'], mp.inputs['Vector']); ln.new(mp.outputs[0], tx.inputs['Vector'])
        ln.new(tx.outputs['Fac'], rp.inputs[0]); ln.new(rp.outputs[0], p.inputs['Base Color'])
    if bump:
        tx = nd.new('ShaderNodeTexVoronoi'); tx.inputs['Scale'].default_value = bump[0]
        b = nd.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump[1]; b.inputs['Distance'].default_value = bump[2]
        ln.new(geo.outputs['Position'], tx.inputs['Vector']); ln.new(tx.outputs['Distance'], b.inputs['Height'])
        ln.new(b.outputs[0], p.inputs['Normal'])
    if vary:
        oi = nd.new('ShaderNodeObjectInfo'); mr = nd.new('ShaderNodeMapRange')
        mr.inputs['To Min'].default_value = 1 - vary; mr.inputs['To Max'].default_value = 1 + vary * .5
        hv = nd.new('ShaderNodeHueSaturation'); hv.inputs['Color'].default_value = (*col, 1)
        ln.new(oi.outputs['Random'], mr.inputs['Value']); ln.new(mr.outputs[0], hv.inputs['Value'])
        ln.new(hv.outputs[0], p.inputs['Base Color'])
    return m


def link(o, coll):
    coll.objects.link(o); return o


def meshobj(name, verts, faces, m, coll, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if m: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return link(bpy.data.objects.new(name, me), coll)


def box(name, cen, size, m, coll, bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = link(bpy.data.objects.new(name, me), coll); o.location = cen
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 2
    return o


def cyl(name, cen, r, depth, m, coll, rot=(0, 0, 0), seg=40, bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = link(bpy.data.objects.new(name, me), coll); o.location = cen; o.rotation_euler = rot
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 2
    return o


def sun(name, col, strength, angle, rot, coll):
    l = bpy.data.lights.new(name, 'SUN'); l.color = col; l.energy = strength; l.angle = math.radians(angle)
    o = link(bpy.data.objects.new(name, l), coll); o.rotation_euler = [math.radians(a) for a in rot]
    return o


A = bpy.data.collections.new('board'); B = bpy.data.collections.new('truck'); X = bpy.data.collections.new('shared')
for c in (A, B, X): S.collection.children.link(c)

# ---------- rice ----------
RICE = mat('rice', (.80, .70, .48), .36, sss=.05, vary=.16)
HERO = mat('hero', (.82, .73, .52), .33, sss=.09, noise=(9, (.70, .60, .40), (1, 3, 3)), bump=(22, .25, .03))
HIDE = bpy.data.collections.new('hide'); S.collection.children.link(HIDE)


def grain(name, sub, m):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        x, y, z = v.co
        k = 1 - .10 * max(0, x) ** 2                       # one end a little thinner
        dent = .22 * math.exp(-((x + .86) ** 2) / .02 - ((z - .45) ** 2) / .08)  # germ notch
        v.co = (x * .35, y * .105 * k * (1 - dent), z * .090 * k * (1 - dent))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return bpy.data.objects.new(name, me)


SRC = link(grain('grain', 2, RICE), HIDE); SRC.location = (0, 0, -10000)
hero = link(grain('herograin', 5, HERO), X)
loopg = link(grain('loopgrain', 5, HERO), X)


def cloud(name, coll, src=SRC):
    """A point cloud; every point shows one grain with its own rotation."""
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); link(o, coll)
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    nd, ln = g.nodes, g.links
    i, out = nd.new('NodeGroupInput'), nd.new('NodeGroupOutput')
    ins = nd.new('GeometryNodeInstanceOnPoints'); oi = nd.new('GeometryNodeObjectInfo'); oi.inputs[0].default_value = src
    at = nd.new('GeometryNodeInputNamedAttribute'); at.data_type = 'FLOAT_VECTOR'; at.inputs['Name'].default_value = 'rot'
    e2r = nd.new('FunctionNodeEulerToRotation')
    ln.new(i.outputs[0], ins.inputs['Points']); ln.new(oi.outputs['Geometry'], ins.inputs['Instance'])
    ln.new(at.outputs['Attribute'], e2r.inputs[0]); ln.new(e2r.outputs[0], ins.inputs['Rotation'])
    ln.new(ins.outputs[0], out.inputs[0])
    o.modifiers.new('g', 'NODES').node_group = g
    return o


def setpts(o, pos, rot):
    me = o.data; me.clear_geometry(); me.vertices.add(len(pos))
    if len(pos):
        me.vertices.foreach_set('co', np.asarray(pos, 'f4').ravel())
        a = me.attributes.new('rot', 'FLOAT_VECTOR', 'POINT')
        a.data.foreach_set('vector', np.asarray(rot, 'f4').ravel())
    me.update()


def rots(n, tilt=.5):
    return np.stack([rng.normal(0, tilt, n), rng.normal(0, tilt * .6, n), rng.uniform(0, 6.283, n)], 1)


# heaps on the board: exactly 2^(n-1) grains on square n
fin, arr, rot, cen = [], [], [], []
for n in range(2, 15):
    m = 2 ** (n - 1); rad, h = cone(n); c = square(n)
    z = h * (1 - rng.random(m) ** (1 / 3))
    rr = (rad * (1 - z / h) + .12) * np.sqrt(rng.random(m)); th = rng.uniform(0, 6.283, m)
    p = np.stack([c[0] + rr * np.cos(th), c[1] + rr * np.sin(th), z + .09], 1)
    if n == 2: p = np.array([c + (-.35, .05, .09), c + (.35, -.08, .09)])
    order = np.argsort(np.argsort(p[:, 2] + rng.random(m) * .2)) / max(1, m - 1)
    fin.append(p); rot.append(rots(m, .35)); cen.append(np.tile(c, (m, 1)))
    arr.append(LAND[n] + order * min(11, 1 + n * .8) - (0 if n < 5 else 2))
fin, arr, rot, cen = map(np.concatenate, (fin, arr, rot, cen))
pile = cloud('pile', A)
spin = rng.uniform(-5, 5, (len(fin), 3))


def board_points(f):
    dt = np.maximum(0, (arr - f) / 30.0)
    up = .5 * G * dt ** 2
    on = up < 14
    k = np.clip(1 - up[on] / 14, 0, 1)[:, None]
    p = fin[on].copy()
    p[:, :2] = cen[on, :2] + (p[:, :2] - cen[on, :2]) * (.3 + .7 * k)
    p[:, 2] += up[on]
    return p, rot[on] + spin[on] * dt[on][:, None]


HOME = square(1) + (0, 0, .09)


def hero_state(f):
    if f <= 20:
        d = (20 - f) / 30
        return HOME + (0, 0, .5 * G * d * d), (.4 + 5 * d, .15 + 3.5 * d, .5 + 2.5 * d)
    t = (f - 20) / 8
    z = .45 * 4 * t * (1 - t) if t < 1 else 0
    k = 1 - ease((f - 20) / 10)
    return HOME + (0, 0, z), (.4 * k, .15 * k, .5 + .25 * (1 - k))


# ---------- board set ----------
MAPLE = mat('maple', (.46, .25, .10), .42, noise=(1.0, (.36, .19, .07), (.35, 3.5, 1)), bump=(9, .05, .05))
WALNUT = mat('walnut', (.075, .032, .014), .40, noise=(1.0, (.028, .012, .006), (.35, 3.5, 1)), bump=(9, .05, .05))
for i in range(8):
    for j in range(8):
        box('sq', ((i - 3.5) * SQ, (j - 3.5) * SQ, -.6), (SQ - .03, SQ - .03, 1.2), MAPLE if (i + j) % 2 else WALNUT, A, .06)
for x, y, sx, sy in ((0, -23.5, 50, 3), (0, 23.5, 50, 3), (-23.5, 0, 3, 44), (23.5, 0, 3, 44)):
    box('rim', (x, y, -.7), (sx, sy, 1.5), WALNUT, A, .25)
box('table', (0, 0, -3.4), (900, 900, 3), mat('table', (.012, .011, .013), .45), A)
LA = [sun('key', (1.0, .72, .45), 3.4, 12, (42, 38, 0), A),
      sun('rimlight', (.42, .62, 1.0), 2.4, 6, (-58, -25, 0), A),
      sun('fill', (.9, .85, 1.0), .35, 40, (55, -45, 0), A)]
LA[1].visible_glossy = False
# warm window glow behind the board
glow = mat('glow', (1.0, .52, .20), 1, emit=2.2)
for i in range(46):
    p = (rng.uniform(-130, 130), rng.uniform(110, 240), rng.uniform(4, 75))
    cyl('bokeh', p, rng.uniform(.5, 1.5), .1, glow, A, (math.pi / 2, 0, 0), 14)

# dust in the light
dmat = mat('dust', (1.0, .80, .55), 1, emit=1.1)
dbm = bmesh.new(); bmesh.ops.create_icosphere(dbm, subdivisions=1, radius=1)
dme = bpy.data.meshes.new('mote'); dbm.to_mesh(dme); dbm.free(); dme.materials.append(dmat)
mote = link(bpy.data.objects.new('mote', dme), HIDE); mote.location = (0, 0, -10000)
dust = cloud('dust', X, mote)
DP = rng.uniform(-1, 1, (260, 3)); DS = rng.uniform(-1, 1, (260, 3))
mote.scale = (1, 1, 1)
for v in dme.vertices: v.co *= 1.0

# ---------- truck set ----------
PAINT = mat('paint', (.30, .022, .012), .25, .35, noise=(.012, (.22, .016, .01), (1, 1, 1)))
STEEL = mat('steel', (.30, .31, .33), .34, .9, noise=(.02, (.17, .17, .18), (1, 1, 4)))
BLACK = mat('black', (.012, .012, .013), .55)
RUBBER = mat('rubber', (.008, .008, .008), .8, bump=(.35, .4, .6))
GLASS = mat('glass', (.015, .03, .05), .04, .6)
LAMP = mat('lamp', (1.0, .70, .35), .2, emit=6)
PILEM = mat('ricemass', (.82, .71, .47), .55, noise=(.35, (.48, .39, .23), (1, 1, 1)), bump=(.55, 1.0, 1.6))
GROUND = mat('ground', (.075, .062, .052), .85, noise=(.004, (.13, .10, .075), (1, 1, 1)), bump=(.08, .5, 3))
box('ground', (0, 0, -6), (60000, 60000, 12), GROUND, B)
# trailer: floor, walls with ribs
box('floor', (0, 0, 130), (250, 1110, 16), STEEL, B, 3)
for sx in (-1, 1):
    box('wall', (sx * 128, 0, 213), (9, 1110, 150), PAINT, B, 3)
    box('top', (sx * 128, 0, 291), (17, 1120, 12), STEEL, B, 3)
    for y in np.linspace(-520, 520, 9):
        box('rib', (sx * 136, y, 213), (8, 16, 150), PAINT, B, 2)
    box('rail', (sx * 95, 40, 108), (16, 1000, 26), BLACK, B, 3)
    for y in (300, 435, -425):
        cyl('tyre', (sx * 112, y, 55), 55, 38, RUBBER, B, (0, math.pi / 2, 0), 40, 9)
        cyl('hub', (sx * 133, y, 55), 27, 5, STEEL, B, (0, math.pi / 2, 0), 24, 2)
        box('fender', (sx * 112, y, 119), (46, 130, 7), BLACK, B, 2)
for y in (-556, 556):
    box('end', (0, y, 213), (265, 9, 150), PAINT, B, 3)
    box('endtop', (0, y, 291), (265, 17, 12), STEEL, B, 3)
# cab (front is -y)
box('cab', (0, -740, 235), (250, 250, 260), PAINT, B, 34)
box('roof', (0, -715, 378), (232, 190, 34), PAINT, B, 15)
box('windscreen', (0, -866, 283), (214, 6, 105), GLASS, B, 3)
for sx in (-1, 1):
    box('sidewin', (sx * 126, -760, 287), (4, 138, 92), GLASS, B, 2)
    box('mirror', (sx * 154, -858, 280), (14, 18, 66), BLACK, B, 4)
    box('headlamp', (sx * 88, -868, 150), (42, 5, 20), LAMP, B, 3)
    for y in (-780, -630):
        cyl('tyre', (sx * 112, y, 55), 55, 40, RUBBER, B, (0, math.pi / 2, 0), 40, 9)
        cyl('hub', (sx * 134, y, 55), 27, 5, STEEL, B, (0, math.pi / 2, 0), 24, 2)
box('bumper', (0, -868, 112), (262, 30, 55), BLACK, B, 9)
box('grille', (0, -868, 180), (140, 6, 55), STEEL, B, 3)
box('chassis', (0, -660, 105), (150, 430, 34), BLACK, B, 4)
for i, y in enumerate(np.linspace(1500, 2600, 3)):
    cyl('silo', (-1300 - i * 120, y, 650), 260, 1300, STEEL, B, seg=48)
    cyl('cap', (-1300 - i * 120, y, 1330), 268, 70, PAINT, B, seg=48)


def mound_z(x, y):
    ex = np.clip(1 - (x / 124.0) ** 2, 0, 1); ey = np.clip(1 - np.abs(y / 552.0) ** 4, 0, 1)
    wob = 7 * np.sin(x * .071 + y * .019) + 6 * np.sin(y * .047 + 1.3) + 3 * np.sin(x * .13 - y * .083)
    return 262 + ex ** .6 * ey * (100 + wob) + 12 * np.sin(y * .022) ** 2


xs, ys = np.linspace(-124, 124, 90), np.linspace(-552, 552, 300)
gx, gy = np.meshgrid(xs, ys); gz = mound_z(gx, gy)
V = np.stack([gx, gy, gz], 2).reshape(-1, 3); nx = len(xs)
F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(ys) - 1) for i in range(nx - 1)]
meshobj('mound', V - (0, 0, .35), F, PILEM, B, True)

P0 = np.array([30.0, -170.0, float(mound_z(30.0, -170.0))])


def scatter(m, rad, depth):
    r = rad * rng.random(m) ** .7; th = rng.uniform(0, 6.283, m)
    x, y = P0[0] + r * np.cos(th), P0[1] + r * np.sin(th)
    keep = np.abs(x) < 120
    x, y = x[keep], y[keep]
    return np.stack([x, y, mound_z(x, y) - rng.random(len(x)) * depth], 1)


gp = np.concatenate([scatter(30000, 16, .9), scatter(320000, 95, .5)])
setpts(cloud('toppile', B), gp, rots(len(gp), .45))

# grain spilling over the sides, and heaps on the ground
SPILL = [(1, -330, 1.0), (1, 60, 1.5), (1, 370, .8), (-1, -60, 1.0)]
streams = cloud('streams', B)
per = 110000
u0 = rng.random((len(SPILL), per)); jit = rng.normal(0, 1, (len(SPILL), per, 3))
srot = rots(len(SPILL) * per, 1.2)
for sx, y, k in SPILL:
    r, h, segs = 92 * k, 58 * k, 48
    ring = [(sx * 178 + r * math.cos(a) * (1 + .08 * math.sin(3 * a)), y + r * math.sin(a), 0) for a in np.linspace(0, 6.283, segs, endpoint=False)]
    meshobj('heap', ring + [(sx * 178, y, h)], [(i, (i + 1) % segs, segs) for i in range(segs)], PILEM, B, True)

def stream_points(f):
    pts = []
    for i, (sx, y, k) in enumerate(SPILL):
        t = (u0[i] + (f / 30.0) * 1.28) % 1.0      # 296 cm fall takes about 0.78 s
        T = t * .78
        z = np.maximum(38 * k, 296 - .5 * 981 * T * T)
        x = sx * (132 + 58 * T) + jit[i][:, 0] * (1.6 + 7 * T)
        pts.append(np.stack([x, y + jit[i][:, 1] * (8 * k + 8 * T), z + jit[i][:, 2] * 5], 1))
    return np.concatenate(pts)


LB = [sun('gold', (1.0, .66, .36), 6.0, 5, (56, 48, 0), B),
      sun('sky', (.45, .62, 1.0), 1.6, 20, (-50, -40, 0), B),
      sun('bounce', (1.0, .86, .68), .7, 40, (65, -20, 0), B)]

# ---------- camera ----------
cam = bpy.data.cameras.new('cam'); cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36
cob = link(bpy.data.objects.new('cam', cam), X); S.camera = cob
cam.clip_start, cam.clip_end = .05, 100000

keys = []   # frame, target, log distance, azimuth, elevation, lens
for f, n, d, az, el, lens in [
        (27, 1, 9, 14, 38, 55), (33, 2, 14, 6, 46, 50), (43, 3, 14.5, -4, 46, 50), (52, 4, 15, -10, 44, 48),
        (60, 5, 15, -14, 42, 48), (68, 6, 15, -16, 30, 48), (77, 7, 15, -10, 30, 45), (84, 8, 18, 4, 32, 42),
        (91, 9, 19, 20, 33, 42), (98, 10, 22, 22, 34, 42), (105, 11, 27, 14, 34, 42), (112, 12, 34, 6, 36, 42),
        (119, 13, 43, 0, 38, 42), (127, 14, 52, -6, 42, 40)]:
    h = cone(n)[1] if n > 1 else .1
    aim = square(n) if n < 2 or n > 8 else square(n) * .68 + square(n - 1) * .32   # keep the last heap in view
    keys.append((f, aim + (0, 0, h * .35), math.log(d), az, el, lens))
keys.append((140, square(14) + (0, 0, cone(14)[1] * .7), math.log(17), -4, 66, 38))
keys.append((150, square(14) + (0, 0, cone(14)[1]), math.log(2.6), 0, 84, 35))
K = [np.array([k[0], *k[1], k[2], k[3], k[4], k[5]], float) for k in keys]


def spline(f):
    """Smooth path through the keys, each channel monotone between them."""
    i = max(0, min(len(K) - 2, sum(1 for k in K if k[0] <= f) - 1))
    a, b = K[i], K[i + 1]; h = b[0] - a[0]; t = min(1, max(0, (f - a[0]) / h))
    def slope(j):
        if j <= 0 or j >= len(K) - 1: return np.zeros_like(K[0])
        d0 = (K[j] - K[j - 1]) / (K[j][0] - K[j - 1][0]); d1 = (K[j + 1] - K[j]) / (K[j + 1][0] - K[j][0])
        return np.where(d0 * d1 > 0, 2 * d0 * d1 / (d0 + d1 + 1e-9), 0)
    t2, t3 = t * t, t * t * t
    v = (2 * t3 - 3 * t2 + 1) * a + (t3 - 2 * t2 + t) * h * slope(i) + (-2 * t3 + 3 * t2) * b + (t3 - t2) * h * slope(i + 1)
    return v[1:4], math.exp(v[4]), v[5], v[6], v[7]


def view(f):
    if f < CUT:
        macro = (hero_state(max(0, f - .35))[0], 3.9, 18.0, 27.0, 70.0)
        if f <= 22: return macro
        if f < 30:
            e = ease((f - 22) / 8); tg, d, az, el, ln_ = spline(max(27, f))
            return (macro[0] * (1 - e) + tg * e, math.exp(math.log(3.9) * (1 - e) + math.log(d) * e),
                    18 * (1 - e) + az * e, 27 * (1 - e) + el * e, 70 * (1 - e) + ln_ * e)
        return spline(f)
    e = ease((f - CUT) / 68)
    drift = max(0, f - 205) / 35
    d = math.exp(math.log(3.2) * (1 - e) + math.log(2550) * e) * (1 + .06 * drift)
    tg = P0 * (1 - ease((f - CUT - 14) / 48)) + np.array([0, -260, 250.0]) * ease((f - CUT - 14) / 48)
    return tg, d, 18 + 24 * e + 5 * drift, 82 - 60 * e, 38.0


def sky(col, k):
    BG.inputs[0].default_value = (*col, 1); BG.inputs[1].default_value = k


def frame(f):
    a = f < CUT
    for c, on in ((A, a), (B, not a)):
        for o in c.objects: o.hide_render = not on
    tg, d, az, el, lens = view(f)
    az, el = math.radians(az), math.radians(el)
    off = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)])
    pos = tg + off * d
    shake = 0.0 if f < CUT else 0
    cob.location = tuple(pos + shake)
    q = Vector(tuple(-off)).to_track_quat('-Z', 'Y'); cob.rotation_euler = q.to_euler()
    cam.lens = lens
    cam.dof.use_dof = f < 166
    rad = d * (.016 if f < 24 else .009 if a else .006 * (1 - ease((f - 150) / 16)) + .00005)
    cam.dof.focus_distance = d; cam.dof.aperture_fstop = lens / 1000 / (2 * rad)
    fw = np.array(q @ Vector((0, 0, -1))); rt = np.array(q @ Vector((1, 0, 0))); up = np.array(q @ Vector((0, 1, 0)))

    hp, hr = hero_state(f)
    hero.hide_render = not a; hero.location = tuple(hp); hero.rotation_euler = hr
    # last half second: one grain drops past the lens into the place of the grain in frame 0
    loopg.hide_render = f < 224
    if f >= 224:
        d0 = 3.9 * lens / 70; t = (239 - f) / 15
        loopg.location = tuple(pos + fw * d0 + up * (t * t * .9 * d0 * .5 + .004 * (240 - f)))
        _, hr0 = hero_state(0)
        base = cob.rotation_euler.to_quaternion()
        from mathutils import Euler, Quaternion
        vt = Vector(tuple(-np.array([math.sin(math.radians(18)) * math.cos(math.radians(27)), -math.cos(math.radians(18)) * math.cos(math.radians(27)), math.sin(math.radians(27))]))).to_track_quat('-Z', 'Y')
        spinq = Euler(tuple(np.array(hr0) + t * np.array((3.0, 2.0, 1.5)))).to_quaternion()
        loopg.rotation_euler = (base @ vt.inverted() @ spinq).to_euler()
    if a:
        setpts(pile, *board_points(f))
        sky((.030, .018, .020), 1.0)
    else:
        setpts(streams, stream_points(f), srot)
        sky((.62, .36, .22), .8)
    # dust motes ride in the camera's view volume and drift slowly
    span = d if f < CUT else min(d, 500)
    q3 = (DP + DS * (f / 30) * .05 + 1) % 2 - 1
    dp = pos + fw * (span * (1.0 + .65 * q3[:, 2:3])) + rt * (q3[:, 0:1] * span * .33) + up * (q3[:, 1:2] * span * .55)
    mote.scale = (1, 1, 1)
    for v, co in zip(dme.vertices, MV): v.co = co * float(span * .00065)
    dme.update()
    setpts(dust, dp, np.zeros((len(dp), 3)))


MV = [v.co.copy() for v in dme.vertices]
os.makedirs(OUT, exist_ok=True)
if SEL == 'all': todo = range(N)
elif '-' in SEL: todo = range(int(SEL.split('-')[0]), int(SEL.split('-')[1]) + 1)
else: todo = [int(v) for v in SEL.split(',')]
for f in todo:
    p = os.path.join(OUT, 'f%04d.png' % f)
    if os.path.exists(p): continue
    frame(f); S.frame_set(f); S.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, flush=True)
print('DONE', flush=True)
