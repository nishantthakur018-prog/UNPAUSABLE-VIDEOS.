"""Five hero stills, 16:9.  heroes.py <out dir> <width> <samples> [1,2,3,4,5]"""
import sys, os; A = sys.argv[1:]; OUT, W, SPP = A[0], int(A[1]), int(A[2]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../SMOKING_FRIEND/src')
import numpy as np, bpy; from kit import start, mat, emis, obj, area, cam, cube, shoot, world, HX
R = np.random.default_rng(5); AMB, CY, ICE = HX('#FFB547'), HX('#35D9E8'), HX('#EDF4FA')
def noise(x, y, s, n=5):
    v = 0; a = 1
    for i in range(n):
        p = R.uniform(0, 9, 4); v = v + a * np.sin(x * s + p[0] + 1.3 * np.sin(y * s * .7 + p[1])) * np.sin(y * s + p[2] + 1.1 * np.sin(x * s * .8 + p[3])); a *= .52; s *= 2.03
    return v
def grid(name, x0, x1, y0, y1, n, fz, m):
    X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, n)); v = np.stack((X, Y, fz(X, Y)), 2).reshape(-1, 3); i = np.arange(n * n).reshape(n, n)
    return obj(name, v, np.stack((i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]), 2).reshape(-1, 4), m)
def balls(name, pts, rad, m):
    import bmesh
    mes = bpy.data.meshes.new(name); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1); b.to_mesh(mes); b.free(); mes.materials.append(m)
    for i, (p, r) in enumerate(zip(pts, rad)):
        o = bpy.data.objects.new('%s%d' % (name, i), mes); bpy.context.collection.objects.link(o); o.location = p; o.scale = (r, r, r)
def water(name='wat', col='#0B2A33', rough=.08): return mat(name, HX(col), rough, bump=(3.5, .25, 'noise'), spec=.6)
def lakeland(night=True):
    land = mat('land', HX('#22331F' if night else '#4C6B33'), .9, bump=(6., .8, 'noise'))
    def z(X, Y):
        r = np.sqrt((X / 1.25) ** 2 + Y ** 2) * (1 + .09 * noise(X, Y, .5, 3)); rim = np.clip((r - 4.6) / 2.2, 0, 1) ** .7
        return -.6 + rim * (1.9 + .55 * noise(X, Y, .55)) - np.clip((r - 9) / 8, 0, 1) * 1.2
    grid('land', -22, 22, -16, 28, 420, z, land)
def h1():
    world(HX('#1C3550'), 1.0); lakeland(); grid('lake', -7, 7, -6, 6, 320, lambda X, Y: 1.9 * np.exp(-((X ** 2 + Y ** 2) / 2.6) ** 1.3) + .03 * noise(X, Y, 3, 3) * np.exp(-(X ** 2 + Y ** 2) / 14), water())
    area('moon', (-9, 12, 9), (0, 0, 0), 5, 2600, HX('#9FC4FF')); area('back', (0, 7, 3), (0, 0, 1), 3, 700, HX('#66E0EE')); area('side', (-5, -2, 3), (0, 0, 1), 2, 260, CY); area('rim', (8, 4, 3), (0, 0, 0), 2, 500, HX('#4FD1E0'))
    cam((1.2, -10.5, 3.4), (0, .2, .8), 46)
def h2():
    world(HX('#05080F'), 1.0); rock = mat('rock', HX('#6B5648'), .95, bump=(2.5, 1., 'noise'))
    def block(x0, x1, z0, z1, name): cube(name, (x1 - x0, 2, z1 - z0), ((x0 + x1) / 2, 1, (z0 + z1) / 2), rock, .08)
    block(-9, -3.2, -5, .3, 'l'); block(3.2, 9, -5, .3, 'r'); block(-3.2, 3.2, -5, -3.45, 'b'); cube('backw', (6.6, .2, 3.2), (0, 1.9, -1.35), mat('deep', HX('#07202B'), .9, emit=.6), 0)
    for i, (zz, c, a) in enumerate((('-0.55', '#1E7A8C', .9), ('-2.0', '#0A2E46', 1.0))): cube('w%d' % i, (6.4, .1, 1.1 if i == 0 else 1.75), (0, 1.7, float(zz)), mat('wl%d' % i, HX(c), .4, emit=.45), 0)
    magma = mat('magma', HX('#FF6A1E'), .6, emit=5.); grid('mg', -3.1, 3.1, -.3, 1.6, 90, lambda X, Y: -2.75 + .18 * noise(X, Y, 3.2, 4), mat('lava', HX('#FF5A14'), .5, emit=2.2, bump=(4., 1., 'noise'))); cube('lavaface', (6.3, .1, .7), (0, -.25, -3.15), mat('lf', HX('#8A2806'), .7, emit=1.4, bump=(5., 1., 'noise')), 0)
    P = []; S = []
    for k, x0 in enumerate((-1.3, .1, 1.4)):
        for j in range(60): t = j / 59; P.append((x0 * (1 - .25 * t) + .12 * np.sin(t * 9 + k) + R.normal(0, .03), -.1, -2.8 + 1.7 * t)); S.append(.02 + .035 * R.random())
    for j in range(260): P.append((R.uniform(-2.9, 2.9), R.uniform(0, 1.2), R.uniform(-2.75, -1.25))); S.append(R.uniform(.012, .035))
    balls('gas', P, S, emis('gm', AMB, 3.5)); area('k', (-5, -7, 3), (0, 0, -2), 4, 1100, ICE); area('m', (0, -.8, -3.6), (0, 0, -1), 1.5, 90, AMB)
    cam((0, -13.5, -.6), (0, 0, -1.6), 78)
def h3():
    world(HX('#03131C'), 1.0); P, S, C = [], [], []
    for i in range(5200):
        t = R.random() ** .9; z = -3.6 + 7.2 * t; w = .35 + 2.0 * t ** 2.2; a, r = R.uniform(0, 6.283), w * np.sqrt(R.random()); P.append((r * np.cos(a) + .18 * np.sin(z * 1.7), r * np.sin(a), z)); S.append((.02 + .13 * t ** 2) * R.uniform(.3, 1.4))
    bub = mat('bub', HX('#BFEFF5'), .08, trans=.85, ior=1.15, emit=.22); balls('b', P, S, bub); balls('spark', [(R.uniform(-4, 4), R.uniform(-1, 5), R.uniform(-4, 4)) for i in range(500)], R.uniform(.006, .02, 500), emis('sm', CY, 2))
    area('top', (0, -1, 6), (0, 0, 0), 3, 600, ICE); area('side', (-4, -2, 0), (0, 0, 0), 2, 260, CY); area('low', (3, -1, -3), (0, 0, -1), 1.5, 180, AMB)
    cam((0, -11, -.4), (0, 0, .1), 55, focus=(0, 0, .5), fstop=1.0)
def h4():
    world(HX('#1B2A40'), 1.0); land = mat('land', HX('#3D5A2C'), .9, bump=(9., .6, 'noise'))
    def valley(X, Y): return np.exp(-((X - 2.2 * np.sin(Y * .28)) / 1.7) ** 2)
    def z(X, Y): return 1.9 + .8 * noise(X, Y, .42) - 2.3 * valley(X, Y) - np.clip((Y - 6) / 10, 0, 1) * .3
    grid('land', -16, 16, -12, 22, 460, z, land); crater = water('cw', '#5A2A18', .15); grid('lake', -2, 4, 12.5, 17, 40, lambda X, Y: np.full_like(X, .55), crater)
    fog = mat('fog', HX('#DCEBF2'), .9, emit=.5)
    N = 900; Y = R.uniform(-9, 14, N); X = 2.2 * np.sin(Y * .28) + R.normal(0, .55, N); Z = R.uniform(-.35, .25, N); m = bpy.data.materials.new('cl'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); pv = t.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value = .9; pv.inputs['Color'].default_value = (.8, .9, .95, 1); pv.inputs['Emission Strength'].default_value = .12; pv.inputs['Emission Color'].default_value = (.7, .85, .95, 1); t.links.new(pv.outputs[0], o.inputs['Volume'])
    balls('c', list(zip(X, Y, Z)), R.uniform(.25, .7, N) * np.array((1,)), m)
    for i in range(46): yy = R.uniform(-8, 6); xx = 2.2 * np.sin(yy * .28) + R.uniform(-.9, .9); cube('house%d' % i, (.22, .28, .2), (xx, yy, -.3), mat('hm', HX('#8A6A4A'), .8), .02); balls('lt%d' % i, [(xx, yy - .15, -.22)], [.035], emis('lm', AMB, 6))
    area('sun', (-12, -4, 12), (0, 2, 0), 5, 4200, HX('#FFD2A0')); area('sky', (10, 8, 8), (0, 4, 0), 6, 1500, HX('#8FB4F0'))
    cam((-7.5, -12, 9.5), (.3, 3, 0), 38)
def h5():
    world(HX('#7FA9C8'), .9); lakeland(False); grid('lake', -7, 7, -6, 6, 260, lambda X, Y: .025 * noise(X, Y, 3, 3), water('w2', '#14505A'))
    wood = mat('raft', HX('#5A4A3A'), .7); steel = mat('steel', (.55, .57, .6), .3, metal=1.)
    cube('raft', (1.5, 1.0, .14), (0, 0, .08), wood, .03); cube('pipe', (.13, .13, .9), (0, 0, .55), steel, .05)
    for dx in (-.6, .6): cube('post%d' % int(dx * 10), (.05, .05, .5), (dx, -.4, .35), steel, .01)
    P, S = [], []
    for i in range(2200):
        t = R.random(); a = R.uniform(0, 6.283); up = t < .55; u = t / .55 if up else (t - .55) / .45
        rad = (.05 + .12 * u) if up else .12 + .95 * u; z = .95 + 2.6 * u if up else 3.55 - 2.9 * u * u; r = rad * np.sqrt(R.random()) if up else rad * R.uniform(.55, 1.0); P.append((r * np.cos(a), r * np.sin(a), z)); S.append(R.uniform(.012, .05))
    balls('f', P, S, mat('foam', (.9, .95, 1.), .4, emit=.25)); area('sun', (-6, -5, 9), (0, 0, 1), 3, 1900, HX('#FFE0B0')); area('rim', (5, 5, 4), (0, 0, 1), 2, 700, CY)
    cam((2.6, -8.2, 2.3), (0, 0, 1.55), 45, focus=(0, 0, 1.6), fstop=2.0)
for n in (A[3].split(',') if len(A) > 3 else '12345'):
    start(W, W * 9 // 16, SPP); [h1, h2, h3, h4, h5][int(n) - 1](); shoot('%s/hero%s.png' % (OUT, n)); print('DONE', n, flush=True)
