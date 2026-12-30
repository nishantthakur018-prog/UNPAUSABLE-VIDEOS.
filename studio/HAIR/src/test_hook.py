import sys, numpy as np; R_ = '/home/user/UNPAUSABLE-VIDEOS./studio/HAIR/src'; W = int(sys.argv[1]); SPP = int(sys.argv[2]); OUT = sys.argv[3]; sys.path[:0] = [R_, R_ + '/../../SMOKING_FRIEND/src']
import bpy; from mathutils import Vector; from kit import start, world, mat, cube, area, cam, emis, shoot; import people as P
start(W, W * 16 // 9, SPP); s = bpy.context.scene; s.view_settings.view_transform = 'Standard'; world((.36, .60, .82), .85)
R = np.random.default_rng(4)
cube('road', (60, 60, .2), (0, 6, -.12), mat('road', (.09, .095, .11), .85, bump=(40, .15, 'noise')), 0)
cube('pave', (9, 60, .12), (0, 6, -.06), mat('pave', (.46, .43, .40), .8, bump=(8, .1, 'noise')), 0)
for i in range(-12, 14): cube('seam%d' % i, (9, .025, .006), (0, i * .9, .001), mat('seam', (.20, .19, .18), .9), 0)
cols = [(.55, .20, .12), (.75, .60, .38), (.30, .42, .50), (.62, .30, .18), (.70, .72, .70)]
for side in (-1, 1):
    y = 2.0 if side > 0 else 3.0; n = 0
    while y < 40:
        w = R.uniform(3, 5); h = R.uniform(5, 11); x = side * (6.2 + R.uniform(0, .5)); c = cols[int(R.integers(5))]; k = '%d_%d' % (side, n)
        cube('b' + k, (3, w, h), (x, y + w / 2, h / 2), mat('bm%d' % int(np.sum(c) * 100), c, .8), .03)
        for a in range(int(w // 1.1)):
            for z in range(int((h - 1) // 1.5)): cube('wn%s_%d_%d' % (k, a, z), (.06, .62, .9), (x - side * 1.51, y + .7 + a * 1.1, 1.9 + z * 1.5), mat('win', (.05, .11, .18), .12, coat=1.), 0)
        y += w + .25; n += 1
cube('far', (20, 1, 7), (0, 46, 3.5), mat('farm', (.55, .62, .70), .9), 0)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 3.2; sun.data.color = (1, .90, .76); sun.data.angle = .06; sun.rotation_euler = (np.radians(48), 0, np.radians(32))
area('fill', (1.5, -4, 2.2), (0, 0, 1.2), 3, 60, (.9, .95, 1))
# the woman whose hair never gets cut
w = P.Person('Female_Adult_08', (0, 0, 0)); w.arms(((.55, 0, -.83), (.75, -.45, -.1)), ((-.55, 0, -.83), (-.75, -.45, -.1))); w.turn('Head', (0, 1, 0), .10); w.face(jaw=.10, brow=1.0, wide=1)
head = w.pos('Head') + Vector((0, 0, .09))
def strands(name, paths, r, m):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 0
    for p in paths:
        sp = cu.splines.new('NURBS'); sp.points.add(len(p) - 1); sp.order_u = 4; sp.use_endpoint_u = True; sp.resolution_u = 5
        for i, q in enumerate(p): sp.points[i].co = (*q, 1); sp.points[i].radius = 1 - .6 * (i / (len(p) - 1))
    o = bpy.data.objects.new(name, cu); s.collection.objects.link(o); cu.materials.append(m); return o
hm = [mat('hr%d' % i, c, .38, coat=.25) for i, c in enumerate([(.045, .018, .008), (.085, .035, .012), (.14, .062, .022)])]
H = np.array(head)
for c in range(3):
    paths = []
    for i in range(2200):
        sd = R.choice((-1, 1)); a = R.uniform(0, 1); j = R.normal(0, .012, 3)
        p0 = H + (sd * (.055 + .03 * a), -.02 + .10 * a, .06 - .05 * a) + j
        p1 = H + (sd * (.125 + .03 * a), -.03 + .14 * a, -.08) + j
        p2 = np.array((sd * (.24 + .10 * a) + R.normal(0, .02), -.06 + .26 * a, 1.20 + R.normal(0, .05)))
        p3 = np.array((sd * (.30 + .22 * a) + R.normal(0, .03), -.05 + .22 * a, .55 + R.normal(0, .08)))
        p4 = np.array((sd * (.34 + .30 * a) + R.normal(0, .05), -.18 - .2 * R.uniform(), .05))
        ex = sd * R.uniform(.05, 1.7); wv = R.uniform(0, 6.3)
        p5 = np.array((p4[0] * .5 + ex * .5 + .16 * np.sin(wv), -.75 - R.uniform(0, .4), .02 + R.uniform(0, .03)))
        p6 = np.array((ex + .2 * np.sin(wv + 2), -1.45 - R.uniform(0, .6), .015))
        p7 = np.array((ex * 1.15 + .25 * np.sin(wv + 4), -2.5 - R.uniform(0, 1.3), .012))
        paths.append([p0, p1, p2, p3, p4, p5, p6, p7])
    strands('hair%d' % c, paths, .0017, hm[c])
# people reacting
a = P.Person('Male_Adult_01', (-.80, .45, 0), .55); a.arms(((.75, -.35, -.55), (.3, -.75, .55)), ((-.75, -.35, -.55), (-.3, -.75, .55))); a.aim('L Thigh', 'L Calf', (.05, -.75, -.66)); a.aim('L Calf', 'L Foot', (.02, .15, -1)); a.turn('Spine1', (1, -.5, 0), .16); a.turn('Head', (0, 0, 1), -.2); a.turn('Head', (1, 0, 0), .15); a.face(jaw=.22, brow=1.3, wide=1)
b = P.Person('Male_Adult_06', (.82, .95, 0), -.6); b.arms(((.3, -.2, -.93), (.1, -.25, -.96)), ((-.75, -.55, .1), (.05, -.45, .89))); b.turn('Head', (0, 0, 1), -.15); b.face(jaw=.2, brow=1.1, wide=1)
import friend as F; from kit import obj; from mathutils import Matrix
def empty(n, loc, parent=None):
    e = bpy.data.objects.new(n, None); s.collection.objects.link(e); e.location = loc; e.parent = parent; return e
def ring(name, r, th, m, parent, loc):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=th); o = bpy.context.object; o.name = name; o.data.materials.append(m); o.parent = parent; o.location = loc; o.rotation_euler = (np.pi / 2, 0, 0); return o
steel = mat('steel', (.62, .65, .70), .16, metal=1.); grip = mat('grip', (.60, .02, .015), .3, coat=.6)
sc = empty('sc', (.40, -.55, 1.12)); sc.scale = (.36,) * 3; sc.rotation_euler = (0, -.12, 0)
for sd in (-1, 1):
    e = empty('bl%d' % sd, (0, sd * .02, 0), sc); e.rotation_euler = (0, sd * .36, 0)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=.14, radius2=.004, depth=1.5); o = bpy.context.object; o.data.materials.append(steel); o.parent = e; o.location = (-.72, 0, 0); o.rotation_euler = (0, -np.pi / 2, 0); o.scale = (1, .35, 1)
    cube('sh%d' % sd, (.55, .08, .12), (.22, 0, 0), steel, .03, parent=e); ring('rg%d' % sd, .25, .07, grip, e, (.70, 0, -sd * .10))
h = empty('gh', (1.02, -.56, 1.02)); G = F.grid((-.5, -.3, -.2), (.5, .3, .75), .012); D = F.hand(G, (0, 0, 0), (0, 0, 1), (0, -1, 0), .95, 1, spread=.12); v = F.mesh(D, (-.5, -.3, -.2), .012)
obj('ghm', np.asarray(v[0]) * .62, v[1], mat('gskin', (.62, .33, .22), .5, sss=.25, bump=(45, .08, 'noise')), parent=h); h.rotation_euler = (0, -np.pi / 2, 0); h.location = (.80, -.55, 1.075)
cube('wrist', (.75, .17, .24), (1.11, -.55, 1.075), bpy.data.materials['gskin'], .08); cube('cuff', (.9, .30, .38), (1.66, -.55, 1.075), mat('shirt', (.80, .82, .86), .8), .1)
cam((.02, -4.5, 1.12), (0, 0, 1.02), 43, focus=(0, -.2, 1.35), fstop=2.6)
shoot(OUT)
