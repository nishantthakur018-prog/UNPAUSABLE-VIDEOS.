"""Five test pictures.  heroes.py <out dir> <bp3d dir> <width> <samples> [shots e.g. 1,5]"""
import sys, os, struct, glob; A = sys.argv[1:]; OUT, BP = A[0], A[1]; W, SPP = int(A[2]), int(A[3]); H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H + '/../../SMOKING_FRIEND/src', H + '/../../HAIR/src']
import numpy as np, bpy; from mathutils import Vector, Matrix
from kit import start, mat, xray, emis, obj, area, cam, cube, shoot, world
import people as P
R = np.random.default_rng(7)
def hexc(h): return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4))
MID, NAVY, CY, VI, AM, ICE = [hexc(h) for h in ('080B12', '071321', '35D9E8', '8667FF', 'FFB547', 'EDF4FA')]

def cyl(name, r, d, loc, m, rot=(0, 0, 0), n=48, bev=.012):
    import bmesh
    me = bpy.data.meshes.new(name); b = bmesh.new(); bmesh.ops.create_cone(b, cap_ends=True, segments=n, radius1=r, radius2=r, depth=d)
    if bev: bmesh.ops.bevel(b, geom=[e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle() > 1], offset=bev, segments=3, affect='EDGES')
    b.to_mesh(me); b.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
def tube(name, pts, r, m):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True; s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.materials.append(m); o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o); return o
def ball(name, r, loc, m):
    import bmesh
    me = bpy.data.meshes.new(name); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=r); b.to_mesh(me); b.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; return o

# ---------- the gym and the man ----------
def gym(window, wpow, key, rim):
    world(MID, .5)
    floor = mat('floor', hexc('2A2D31'), .55, bump=(9., .35, 'noise')); wall = mat('wall', hexc('31363E'), .85, bump=(5., .6, 'noise'))
    cube('floor', (16, 16, .2), (0, 0, -.1), floor, 0); cube('back', (16, .3, 8), (0, 4.6, 4), wall, 0)
    for i in range(3):
        x = -2.2 + i * 2.2; cube('win%d' % i, (1.5, .05, 1.6), (x, 4.42, 3.3), emis('winm', window, wpow), 0)
        for dx in (-.38, 0, .38): cube('bar%d%d' % (i, int(dx * 100)), (.035, .07, 1.62), (x + dx, 4.38, 3.3), mat('frame', hexc('14161A'), .4, metal=.8), .006)
    area('key', (2.6, -2.4, 2.8), (0, -.6, .3), 1.3, 190, key); area('rim', (-2.6, 1.6, 2.0), (0, -.6, .4), .7, 230, rim); area('fill', (-2, -2.5, .9), (0, -.6, .3), 2.5, 16, ICE)
def ring(name, r, minor, loc, m, rot=(0, 0, 0)):
    return tube(name, [(r * np.cos(a), r * np.sin(a), 0) for a in np.linspace(0, 2 * np.pi, 65)], minor, m), loc, rot
def plates(x, y, n, r=.25, lean=.02):
    iron = mat('iron', hexc('34363B'), .38, metal=.85, bump=(60., .2, 'noise')); edge = mat('edge_', hexc('8A8F96'), .25, metal=1); z = 0
    for i in range(n):
        d = .052; rr = r * (1, .86, 1.05, .76)[i % 4]; dx, dy = R.normal(0, lean, 2); c = (x + dx, y + dy, z + d / 2); k = '%d_%d' % (int(x * 100), i)
        cyl('pl' + k, rr, d * .62, c, iron); o, _, _ = ring('rim' + k, rr - .012, d * .36, c, iron); o.location = c; h, _, _ = ring('hr' + k, .062, .011, c, edge); h.location = (c[0], c[1], c[2] + d * .3); cyl('hub' + k, .05, d, c, iron); z += d + .014
def athlete():
    """Sports_Male_04 with the kit turned charcoal (skin stays as it is)"""
    p = P.Person('Sports_Male_04', group='Professions')
    for o in p.mesh:
        for sl in o.material_slots:
            if not sl.material.name.endswith('body'): continue
            for nd in sl.material.node_tree.nodes:
                if nd.type == 'TEX_IMAGE' and '_color' in nd.image.name:
                    w, h = nd.image.size; a = np.empty(w * h * 4, 'f4'); nd.image.pixels.foreach_get(a); a = a.reshape(-1, 4); r, g, b = a[:, 0], a[:, 1], a[:, 2]
                    skin = (r > g * 1.08) & (g > b * 1.02) & (r - b > .12); print('CHARCOAL', nd.image.name, round(float(skin.mean()), 2)); grey = (r * .3 + g * .6 + b * .1)[~skin]; a[~skin, :3] = (.055 + .1 * grey)[:, None]
                    im = bpy.data.images.new('charcoal', w, h, alpha=True); im.pixels.foreach_set(a.ravel()); im.pack(); nd.image = im
    return p
def disc(x, y, r, yaw):
    """a weight plate standing up, face to the camera side"""
    rot = (np.radians(90), 0, yaw); n = Vector((np.sin(yaw), -np.cos(yaw), 0))
    for rr, d, off, col, rough in ((r, .06, 0, '33353A', .4), (r * .86, .01, .031, '222327', .5), (r * .34, .02, .035, '3A3D43', .35), (.035, .025, .04, 'B9BEC6', .2)):
        cyl('d%d_%d' % (int(x * 100), int(rr * 1000)), rr, d, Vector((x, y, r)) + n * off, mat('d' + col, hexc(col), rough, metal=.9), rot)
def man(phi, low):
    p = athlete(); pose(p, phi, low); return p
def pose(p, phi, low):
    """push-up pose: phi = body angle above the floor, low = 0 (arms straight) .. 1 (chest down)"""
    p.reset(); th = np.radians(90 - phi); p.top.rotation_euler = (th, 0, 0); p.top.location = (0, .55, .13); bpy.context.view_layer.update(); inv = p.top.matrix_world.to_3x3().inverted()
    if not hasattr(p, 'hands'): p.hands = {d: np.array((np.sign(p.pos(d + ' UpperArm').x) * .27, p.pos(d + ' UpperArm').y - .02, .05)) for d in 'LR'}     # planted once
    for side in 'LR':
        sh = np.array(p.pos(side + ' UpperArm')); el = np.array(p.pos(side + ' Forearm')); wr = np.array(p.pos(side + ' Hand')); a = np.linalg.norm(el - sh); b = np.linalg.norm(wr - el); sx = np.sign(sh[0])
        hand = p.hands[side]; d = hand - sh; L = min(np.linalg.norm(d), a + b - 1e-3); u = d / np.linalg.norm(d)
        x = (a * a - b * b + L * L) / (2 * L); h = np.sqrt(max(a * a - x * x, 0)); pole = np.array((sx * .75, .65, .1)); pole -= u * pole.dot(u); pole /= np.linalg.norm(pole)
        elbow = sh + u * x + pole * h; p.aim(side + ' UpperArm', side + ' Forearm', inv @ Vector(elbow - sh)); p.aim(side + ' Forearm', side + ' Hand', inv @ Vector(hand - np.array(p.pos(side + ' Forearm'))))
        p.aim(side + ' Hand', side + ' Finger2', inv @ Vector((sx * .1, -1, -.12)))
    for n, k in (('Neck', -.3), ('Head', -.35)): p.turn(n, (1, 0, 0), k)
    p.face(brow=-.6 * low, jaw=.08 * low)
    if abs(np.array(p.pos('L Hand'))[2] - .05) > .03: print('HAND OFF FLOOR', np.array(p.pos('L Hand')).round(2))

# ---------- anatomy (BodyParts3D, millimetres, front = -y) ----------
def stl(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[80:84])[0]; v = np.frombuffer(b, np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]), n, 84)['v'].reshape(-1, 3)
    u, i = np.unique(v.round(2), axis=0, return_inverse=True); return u.astype(float) / 1000, i.reshape(-1, 3)
def push_pose(v, kind):
    """swing the arms forward about the shoulders, then lay the body face down"""
    s = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    ax = np.abs(v[:, 0]); z = v[:, 2]
    w = dict(skin=s(.165, .215, ax) * (1 - s(1.34, 1.43, z)), tri=np.ones(len(v)), bi=np.ones(len(v)), delt=.45 * s(.16, .2, ax) * (1 - s(1.28, 1.36, z)), bone=(ax > .17) * (z < 1.335) * 1.0).get(kind, np.zeros(len(v)))
    th = -np.radians(82) * w; py, pz = -.085, 1.33; y = v[:, 1] - py; zz = v[:, 2] - pz; c, sn = np.cos(th), np.sin(th)
    v = np.stack((v[:, 0], py + c * y - sn * zz, pz + sn * y + c * zz), 1)
    return np.stack((v[:, 0], -(v[:, 2] - 1.0), v[:, 1] + .1), 1)     # head towards -y, chest towards -z
def anatomy():
    glow = lambda n, c, e: mat(n, c, .42, emit=e, sss=.3, ssss=.01, bump=(150., .25, 'noise'))
    M = dict(pec=glow('pec', (.55, .07, .03), .55), tri=glow('tri', (.62, .2, .02), .5), delt=glow('delt', (.5, .09, .1), .5), serr=glow('serr', (.22, .05, .12), .12), abs=glow('abs', (.2, .04, .05), .06), bi=glow('bi', (.2, .04, .03), .03),
             bone=mat('bone', (.42, .44, .46), .55, emit=.02), skin=xray('skin', CY, edge=.9, body=.004, power=3.2))
    for f in sorted(glob.glob(BP + '/*.stl')):
        g = os.path.basename(f).split('_')[0]; v, t = stl(f); o = obj(os.path.basename(f)[:-4], push_pose(v, g), t, M[g])
        if g == 'skin': o.visible_shadow = False

def s1():
    gym((.25, .5, .9), 1.1, AM, CY); man(8, 1); area('face', (1.2, -2.6, 1.3), (0, -.9, .35), .8, 28, hexc('FFD9A0')); area('pl', (1.6, -.8, 2.6), (-.4, 1.0, .9), 1.0, 90, ICE); plates(-.95, .15, 17); plates(-.72, 1.0, 25); plates(-.25, 1.45, 29)
    disc(-.5, -.5, .28, np.radians(55)); disc(.62, -.05, .24, np.radians(40))
    area('edge', (-1.8, -.9, 2.4), (-.6, .9, .9), .5, 80, ICE)
    m = P.ALL[-1]
    def upd(u):
        low = .5 + .5 * np.cos(np.pi * min(1, u * 1.15)); pose(m, 8 + 8 * (1 - low), low); k = u * u * (3 - 2 * u)
        cam((2.65 - .4 * k, -2.75 + .4 * k, .7), (-.1, -.55, .52), 52, focus=(0, -.6, .35), fstop=2.4)
    upd(0); return upd
def s5():
    world(MID, .35); anatomy()
    area('k', (1.2, -1.4, -1.0), (0, -.3, 0), 1.2, 30, ICE); area('r', (-1.3, .4, 1.2), (0, -.3, 0), .8, 60, VI); area('a', (-1, -1.2, -.4), (0, -.3, 0), .6, 14, AM)
    for i in range(160):
        p = R.uniform((-1.4, -1.4, -1), (1.4, 1.6, 1)); ball('d%d' % i, R.uniform(.001, .004), p + (0, 1.2, 0), emis('dust', CY, 1.5))
    mats = [bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for n in ('pec', 'tri', 'delt')]
    def upd(u):
        for i, e in enumerate(mats): k = np.clip((u - .1 - .22 * i) / .15, 0, 1); e.default_value = .04 + (.55, .9, .9)[i] * k
        a = np.radians(-12 + 30 * u * u * (3 - 2 * u)); d = np.array((.62, -1.29, -.92)) * (1.08 - .12 * u); d = (d[0] * np.cos(a) - d[1] * np.sin(a), d[0] * np.sin(a) + d[1] * np.cos(a), d[2])
        cam((d[0], -.26 + d[1], -.03 + d[2]), (0, -.26, -.03), 52, focus=(0, -.4, -.05), fstop=2.0)
    upd(.8); return upd
def s7():
    world(hexc('12070C'), .7)
    live = mat('fib', (.32, .035, .04), .36, sss=.5, ssss=.03, coat=.3, bump=(38., .5, 'noise')); tired = mat('fib2', (.09, .015, .045), .5, sss=.4, ssss=.02, bump=(38., .5, 'noise'))
    band = mat('band', (.55, .09, .06), .35, sss=.4, ssss=.02); nuc = mat('nuc', VI, .35, emit=1.6)
    k = 0
    for gx in np.arange(-2.2, 2.3, .46):
        for gz in np.arange(-2.0, 2.1, .46):
            x, z = gx + R.normal(0, .06), gz + R.normal(0, .06)
            if x * x + z * z < .42: continue
            ph, ph2 = R.uniform(0, 6.3, 2); y = np.linspace(-1, 9, 60); pts = np.stack((x + .06 * np.sin(y * .9 + ph), y, z + .06 * np.sin(y * .7 + ph2)), 1); r = R.uniform(.17, .23); m = tired if R.random() < .3 else live
            tube('f%d' % k, pts, r, m)
            for yy in np.arange(-.5, 7, .16):
                i = int((yy + 1) / 10 * 59); c = bpy.data.objects.get('ringm')
                if x * x + z * z < 1.6: tube('b%d_%d' % (k, int(yy * 100)), [(pts[i, 0] + (r + .001) * np.cos(a), yy, pts[i, 2] + (r + .001) * np.sin(a)) for a in np.linspace(0, 6.3, 25)], .006, band)
            if R.random() < .5:
                yy = R.uniform(.6, 4); i = int((yy + 1) / 10 * 59); a = np.arctan2(-z, -x); o = ball('n%d' % k, .06, (pts[i, 0] + r * np.cos(a), yy, pts[i, 2] + r * np.sin(a)), nuc); o.scale = (.8, 2.4, .8)
            k += 1
    for i in range(260): ball('p%d' % i, R.uniform(.003, .012), R.uniform((-.6, -.3, -.6), (.6, 5, .6)), emis('pm', AM, 2.5))
    area('k', (.3, -.6, .45), (0, 2, 0), .4, 22, AM); area('m', (-.3, 2.4, .3), (0, 2.6, -.4), .3, 30, ICE); area('v', (.0, 6.5, 0), (0, 0, 0), .5, 140, VI); area('r', (-.45, .9, -.3), (.6, 1.6, .2), .3, 14, CY)
    dust = [o for o in bpy.data.objects if o.name.startswith('p')]; base = [o.location.copy() for o in dust]
    def upd(u):
        y = -.75 + 1.5 * u
        for i, (o, b) in enumerate(zip(dust, base)): o.location = b + Vector((.02 * np.sin(6 * u + i), -.35 * u, .02 * np.cos(5 * u + i)))
        cam((.02 * np.sin(3 * u), y, .04), (.03, y + 3.75, -.02), 24, roll=.25 * u, focus=(.3, y + 1.7, -.2), fstop=.9)
    upd(0); return upd
def s9():
    world(NAVY, .35)
    sheet = mat('sheet', hexc('45587A'), .9, sheen=.3, bump=(7., .5, 'noise')); blanket = mat('blanket', hexc('1B2A45'), .95, sheen=.4, bump=(5., .9, 'noise')); wood = mat('wood', hexc('2A1D16'), .6)
    cube('floor', (12, 12, .2), (0, 0, -.1), mat('fl', hexc('1C1A1E'), .7), 0); cube('wall', (12, .2, 7), (0, 1.9, 3.5), mat('wl', hexc('232C40'), .9), 0)
    cube('frame', (1.7, 2.5, .32), (0, 0, .3), wood, .03); cube('mattress', (1.6, 2.35, .22), (0, 0, .56), sheet, .09); cube('head', (1.75, .14, 1.0), (0, 1.3, .8), wood, .04); cube('pillow', (.82, .42, .17), (0, .9, .73), sheet, .08)
    p = athlete(); p.top.rotation_euler = (np.radians(-90), 0, 0); p.top.location = (0, -.82, .79); bpy.context.view_layer.update()     # on his back, head on the pillow
    for side, sx in (('L', 1), ('R', -1)):
        inv = p.top.matrix_world.to_3x3().inverted(); s = np.sign(p.pos(side + ' UpperArm').x); p.aim(side + ' UpperArm', side + ' Forearm', inv @ Vector((s * .28, -1, 0))); p.aim(side + ' Forearm', side + ' Hand', inv @ Vector((s * .08, -1, -.02)))
    for side in 'LR':
        for e in ('BlinkTop',):
            b = p.bone(side + 'Eye' + e); b.location += b.bone.matrix_local.to_3x3().inverted() @ (p.arm.matrix_world.to_3x3().inverted() @ Vector((0, -1, 0))).normalized() * (.008 / p.arm.scale[0])
    bpy.context.view_layer.update()
    nx, ny = 60, 70; X, Y = np.meshgrid(np.linspace(-.84, .84, nx), np.linspace(-1.2, .28, ny)); Z = .645 + .29 * np.exp(-(X / .27) ** 4) + .1 * np.exp(-((Y + .86) / .22) ** 2) * np.exp(-(X / .36) ** 4) + .012 * np.sin(Y * 11 + X * 5) * np.sin(X * 7) - .14 * np.clip((np.abs(X) - .7) / .14, 0, 1)
    v = np.stack((X, Y, Z), 2).reshape(-1, 3); i = np.arange(nx * ny).reshape(ny, nx); f = np.stack((i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]), 2).reshape(-1, 4); obj('blanket', v, f, blanket)
    g = mat('grow', (.6, .07, .04), .35, emit=1.1, sss=.3, ssss=.01); g2 = mat('grow2', VI, .35, emit=3.5); strands = []
    for k in range(7):
        a = k * .9; rr = 0 if k == 6 else .075; ox, oz = rr * np.cos(a), rr * np.sin(a); x = np.linspace(-.27, .27, 40); sw = 1 + .35 * np.cos(np.pi * x / .54)
        o = tube('st%d' % k, np.stack((x * .8 - .05, .02 + ox * sw * .8, 1.14 + oz * sw), 1), .02, g); strands.append(o)
        for j, xx in enumerate(np.linspace(-.2, .2, 7)):
            sc = 1 + .35 * np.cos(np.pi * xx / .54); tube('bd%d_%d' % (k, j), [(xx * .8 - .05, .02 + ox * sc * .8 + .022 * np.cos(t), 1.14 + oz * sc + .022 * np.sin(t)) for t in np.linspace(0, 6.3, 20)], .0022, g2)
    for i in range(70): ball('p%d' % i, R.uniform(.002, .005), R.uniform((-.3, .05, .95), (.3, .55, 1.4)), emis('pm', CY, 4))
    cube('window', (1.0, .05, 1.1), (-1.25, 1.78, 2.1), emis('moon', hexc('7FA8E8'), 1.6), 0)
    for dx in (0,): cube('mull', (.04, .07, 1.12), (-1.25, 1.74, 2.1), wood, 0); cube('mull2', (1.02, .07, .04), (-1.25, 1.74, 2.1), wood, 0)
    area('moonl', (-2.0, .4, 2.6), (0, .2, .8), .7, 80, hexc('8FB4F0')); area('warm', (1.9, -1.0, 1.5), (0, .3, .8), .9, 14, AM); area('rim', (1.2, 1.5, 1.6), (0, .6, .8), .4, 30, VI)
    bands = [o for o in bpy.data.objects if o.name.startswith('bd')]
    def upd(u):
        k = u * u * (3 - 2 * u)
        for i, o in enumerate(strands): o.data.bevel_factor_end = min(1, .25 + 1.1 * k + .03 * i); o.data.bevel_depth = .012 + .01 * k
        for o in bands: o.hide_render = (int(o.name.split('_')[1]) / 7) > .25 + 1.1 * k
        cam((1.85 - .35 * k, -2.2 + .3 * k, 2.55 - .4 * k), (-.02, .15, .93), 45, focus=(0, .4, 1.1), fstop=2.2)
    upd(1); return upd
def s17():
    gym(hexc('FFC98A'), 5.5, hexc('FFD2A0'), hexc('FF9E57')); man(16, 0); plates(-1.9, 1.9, 9); plates(1.9, 2.6, 6)
    area('sun', (-1.0, 4.0, 3.6), (0, -.6, .2), .5, 520, hexc('FFB26B'))
    for i in range(350): ball('d%d' % i, R.uniform(.0015, .0045), R.uniform((-2, -1.5, .2), (2, 3.5, 3.2)), emis('dust', hexc('FFD9A8'), 2.2))
    m = P.ALL[-1]
    def upd(u):
        low = .5 + .5 * np.cos(np.pi * min(1, u * 1.3)); pose(m, 8 + 7.5 * (1 - low), low); k = u * u * (3 - 2 * u)
        cam((1.7 + .9 * k, -2.9 - 1.2 * k, 1.0 + .6 * k), (-.05, -.3, .7 + .25 * k), 46, focus=(0, -.5, .4), fstop=2.2)
    upd(.8); return upd

SHOTS = {'1': s1, '5': s5, '7': s7, '9': s9, '17': s17}
if __name__ == '__main__':
    for n in (A[4].split(',') if len(A) > 4 else SHOTS):
        s = start(W, W * 16 // 9, SPP); P.ALL.clear(); upd = SHOTS[n](); N = int(os.environ.get('CLIP', '0'))
        if not N: shoot('%s/shot%s.png' % (OUT, n))
        for f in range(N):
            d = '%s/c%s_%04d.png' % (OUT, n, f)
            if not os.path.exists(d): upd(f / (N - 1)); shoot(d)
        print('DONE', n, flush=True)
