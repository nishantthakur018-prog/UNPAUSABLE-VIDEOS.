"""Small preview of the whole video, 18 shots timed to the narrator.  preview.py <out dir> <bp3d dir> <width> <samples> <times.json> [shot numbers]
env STILL=1 renders only the middle frame of each shot."""
import sys, os, json
from heroes import *
A = sys.argv[1:]; T = json.load(open(A[4])); FPS = 30; L = [l[0] for l in T['line']]; END = round(T['line'][-1][1] + .6, 2)
def word(line, w): return next(x[1] for x in T['words'] if x[3] == line and x[0].lower().startswith(w))
# shot start times, taken from the narrator
CUT = [0, word(0, 'you') - .1, L[1] - .15, L[2] - .15, L[3] - .15, word(3, 'core') - .25, L[4] - .15, word(4, 'they') + 0.9, L[5] - .15, word(5, 'and') - .1,
       L[6] - .15, L[7] - .15, word(7, 'how') - .1, L[8] - .15, L[9] - .15, word(9, 'and', ) - .1 if False else word(9, 'shoulders') - .25, L[10] - .15, L[11] - .15, END]
sm = lambda k: k * k * (3 - 2 * k)
def rep(u, n): return .5 - .5 * np.cos(2 * np.pi * n * u)          # 0 top .. 1 chest down .. 0, n times

def scene_gym_man(window=(.25, .5, .9), wpow=1.1, key=AM, rim=CY, phi=8):
    gym(window, wpow, key, rim); area('edge', (-1.8, -.9, 2.4), (-.6, .9, .9), .5, 80, ICE); return man(phi, 0)
def lift(m, low): pose(m, 8 + 8 * (1 - low), low)

def p1():
    u1 = s1()
    return lambda u: u1(.75 * u)
def p2():
    m = scene_gym_man(); plates(-.95, .15, 24); plates(-.72, 1.0, 34); plates(-.25, 1.45, 40); plates(.75, 1.2, 28); plates(1.15, .35, 16)
    area('pl', (1.6, -.8, 3.2), (-.2, 1.0, 1.4), 1.2, 140, ICE)
    def upd(u):
        lift(m, rep(u, 1)); k = sm(u)
        cam((1.9 + .7 * k, -2.6 - 1.1 * k, .35 + .2 * k), (-.1, .4, .75 + .45 * k), 34, focus=(0, .2, .5), fstop=4)
    return upd
def p3():
    m = scene_gym_man(); glows = []
    for d in 'LR':
        h = m.hands[d]
        for r, k in ((.11, 5.), (.19, 1.6), (.28, .7)): glows.append((r, k, tube('g%s%d' % (d, int(r * 100)), [(h[0] + r * np.cos(a), h[1] + r * np.sin(a), .012) for a in np.linspace(0, 6.3, 48)], .008, emis('gl%s%d' % (d, int(r * 100)), CY, k))))
    def upd(u):
        lift(m, .2 + .3 * rep(u, 1.5))
        for r, k, o in glows: o.hide_render = u < .12 + r
        k = sm(u); x = m.hands['L']
        cam((x[0] + 1.25 - .35 * k, x[1] - 1.05 + .2 * k, .42 - .1 * k), (x[0] - .12, x[1] + .12, .22), 50, focus=(x[0], x[1], .1), fstop=2.2)
    return upd
def p4():
    m = scene_gym_man(); w = bpy.data.materials['winm'].node_tree.nodes['Emission']; key = bpy.data.objects['key'].data
    day, night = np.array(hexc('CFE4FF')), np.array(hexc('101B3A'))
    def upd(u):
        lift(m, rep(u, 2)); d = .5 + .5 * np.cos(2 * np.pi * 3 * u)
        w.inputs[0].default_value = (*(night + (day - night) * d), 1); w.inputs[1].default_value = .6 + 5 * d; key.energy = 60 + 220 * d; key.color = tuple(np.array(AM) * (1 - d) + np.array(ICE) * d)
        k = sm(sm(u)); c = np.array((2.6, -2.6, .95)) * (1 - k) + np.array((1.05, -1.25, .5)) * k
        cam(tuple(c), (-.02, -.6 + .05 * k, .45 - .1 * k), 55 + 25 * k, focus=(0, -.6, .3), fstop=2.4)
    return upd
def p5():
    u5 = s5()
    return lambda u: u5(min(1, .08 + u * .98))
def p6():
    u5 = s5()
    mats = {n: bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for n in ('pec', 'tri', 'delt', 'abs', 'serr')}
    def upd(u):
        u5(1)
        for n in ('pec', 'tri', 'delt'): mats[n].default_value = .15
        mats['abs'].default_value = .06 + 1.3 * sm(min(1, u * 1.8)); mats['serr'].default_value = .12 + 1.1 * sm(min(1, u * 1.8))
        cam((1.75 - .2 * u, .05 + .1 * u, -.55), (0, -.05, -.02), 52, focus=(.1, 0, -.05), fstop=2.4)
    return upd
def p7():
    u7 = s7(); b = [bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Base Color'] for n in ('fib', 'band')]; c0 = [tuple(x.default_value) for x in b]
    def upd(u):
        u7(.05 + .55 * u)
        for x, c in zip(b, c0): x.default_value = tuple(v * (1 - .65 * sm(u)) for v in c[:3]) + (1,)
    return upd
def p8():
    u7 = s7(); pulse = [ball('sig%d' % i, .06 - .007 * i, (0, 0, 0), emis('sigm', AM, 14)) for i in range(7)]; lamp = area('sigl', (0, 0, 0), (0, 5, 0), .15, 14, AM)
    def upd(u):
        u7(.55 + .25 * u); y = .3 + 2.6 * u
        for i, o in enumerate(pulse): o.location = (.30 + .02 * np.sin(9 * u + i), y - .13 * i, -.24)
        lamp.location = (.2, y, -.2)
    return upd
def p9():
    u9 = s9()
    return u9
def path(kind, pts):
    v = np.array(pts, float); return push_pose(v, kind)
def p10():
    world(MID, .35); anatomy(); area('k', (1.2, -1.4, -1.0), (0, -.3, 0), 1.2, 22, ICE); area('r', (-1.3, .4, 1.2), (0, -.3, 0), .8, 50, VI)
    for n in ('pec', 'tri', 'delt', 'serr', 'abs', 'bi'): bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .28
    nm = emis('nerve', VI, 5.); spine = path('pec', [(0, -.02, z) for z in np.linspace(1.62, 1.02, 12)]); tracks = [spine]
    for sx in (1, -1):
        root = path('pec', [(0, -.04, 1.44), (sx * .09, -.07, 1.40)]); arm = path('tri', [(sx * .19, -.085, 1.32), (sx * .235, -.075, 1.17), (sx * .25, -.07, 1.02), (sx * .27, -.08, .90), (sx * .285, -.09, .78)])
        tracks.append(np.vstack((root, arm)))
    wires = [tube('nv%d' % i, t, .006, nm) for i, t in enumerate(tracks)]
    dots = [[ball('nd%d_%d' % (i, j), .016, (0, 0, 0), emis('ndm', ICE, 9)) for j in range(3)] for i in range(len(tracks))]
    def along(t, k):
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(t, axis=0), axis=1))]; return tuple(np.interp(k * d[-1], d, t[:, i]) for i in range(3))
    def upd(u):
        for i, w in enumerate(wires): w.data.bevel_factor_end = min(1, .15 + u * 1.6)
        for i, ds in enumerate(dots):
            for j, o in enumerate(ds): k = (u * 1.8 + j / 3) % 1; o.location = along(tracks[i], k); o.hide_render = k > .15 + u * 1.6
        k = sm(u); cam((1.3 - .15 * k, -1.15 + .3 * k, .75 - .2 * k), (0, -.32, -.08), 48, focus=(0, -.35, -.05), fstop=2.4)
    return upd
def p11():
    m = scene_gym_man(wpow=.5); key, rim = bpy.data.objects['key'].data, bpy.data.objects['rim'].data; fill = bpy.data.objects['fill'].data
    beam = area('beam', (0, -.6, 2.8), (0, -.6, 0), .45, 0, ICE)
    stop = (word(6, 'bigger') - CUT[10]) / (CUT[11] - CUT[10])
    def upd(u):
        v = min(u, stop); lift(m, rep(v / stop, 2) * .8); k = sm(min(1, v / stop))
        key.energy = 190 - 170 * k; fill.energy = 16 - 14 * k; beam.data.energy = 10 + 120 * k
        a = np.radians(35 + 30 * k); cam((3.1 * np.sin(a), -.6 - 3.1 * np.cos(a), .95), (0, -.6, .38), 62, focus=(0, -.7, .35), fstop=2.4)
    return upd
def p12():
    m = scene_gym_man(hexc('FFE3B8'), 4.5, hexc('FFE0B0'), CY)
    def upd(u):
        lift(m, rep(u, 3)); y = -1.0 + .8 * sm(u)
        cam((2.9, y, .7), (0, y + .25, .42), 55, focus=(0, -.5, .35), fstop=2.8)
    return upd
def p13():
    gym((.25, .5, .9), 1.1, ICE, CY); men = []
    for i, x in enumerate((-1.5, 0, 1.5)):
        p = athlete(); pose(p, 8, 0); p.top.location.x += x; p.hands['L'][0] += x; p.hands['R'][0] += x; men.append(p)
        col = (CY, VI, AM)[i]; area('pool%d' % i, (x, -.5, 2.2), (x, -.5, 0), .5, 55, col); tube('mk%d' % i, [(x + .55 * np.cos(a), -.45 + 1.15 * np.sin(a), .006) for a in np.linspace(0, 6.3, 64)], .006, emis('mkm%d' % i, col, 2))
    bpy.context.view_layer.update()
    def upd(u):
        for i, p in enumerate(men):
            low = rep(u, (1, 2, 3)[i]); p.reset(); x = (-1.5, 0, 1.5)[i]; pose(p, 8 + 8 * (1 - low), low)
        k = sm(u); cam((-1.2 + 2.4 * k, -5.4, 1.7), (-.5 + 1.0 * k, -.5, .35), 45, focus=(0, -.5, .35), fstop=4)
    return upd
def p14():
    m = scene_gym_man(); plates(-1.7, 1.6, 12); x = np.linspace(0, 1, 60); z = .75 + 1.0 * (1 - np.exp(-4.5 * x)) / (1 - np.exp(-4.5)); X = -1.35 + 2.4 * x
    line = tube('graph', np.stack((X, np.full(60, .5), z), 1), .018, emis('grm', CY, 4)); tube('ax', [(-1.35, .52, 1.9), (-1.35, .52, .72), (1.1, .52, .72)], .007, emis('axm', ICE, 1.2))
    dot = ball('gdot', .05, (0, 0, 0), emis('gdm', AM, 8)); key = bpy.data.objects['key'].data
    def upd(u):
        lift(m, rep(u, 5)); k = min(1, u * 1.35); line.data.bevel_factor_end = max(.01, k); dot.location = (np.interp(k, x, X), .5, np.interp(k, x, z))
        fade = sm(max(0, (u - .55) / .45)); key.color = tuple(np.array(AM) * (1 - fade) + np.array((.3, .3, .32)) * fade)
        a = np.radians(18 - 14 * sm(u)); r = 4.6 - .5 * u; cam((r * np.sin(a), -r * np.cos(a), 1.35), (-.1, -.1, .85), 50, focus=(0, -.2, .8), fstop=4)
    return upd
def p15():
    m = scene_gym_man(wpow=.4, key=hexc('FF5A3C'), rim=hexc('5A6478')); R2 = np.random.default_rng(3); sweat = mat('sweat', (.8, .85, .9), .05, trans=1., ior=1.33)
    drops = [ball('s%d' % i, R2.uniform(.004, .008), (0, 0, 0), sweat) for i in range(14)]; st = R2.uniform((-.14, -.98, .1), (.14, -.75, .42), (14, 3))
    def upd(u):
        lift(m, .55 + .06 * np.sin(u * 90) * u + .15 * u)
        for i, (o, s) in enumerate(zip(drops, st)): o.location = (s[0], s[1], max(.01, s[2] - ((u * 1.3 + i * .11) % 1) * .4))
        j = .006 * np.sin(u * 47); k = sm(u); cam((1.0 - .1 * k + j, -1.85 + .15 * k, .42 + j), (0, -.78, .33), 85, focus=(0, -.85, .35), fstop=1.8)
    return upd
def p16():
    world(MID, .35); anatomy()
    for n in ('pec', 'tri', 'delt', 'serr', 'abs', 'bi'): bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .12
    area('k', (1.2, -1.4, -1.0), (0, -.3, 0), 1.2, 18, ICE); area('r', (-1.3, .4, 1.2), (0, -.3, 0), .8, 40, VI)
    sh = path('tri', [(.185, -.085, 1.33)])[0]; el = path('tri', [(.25, -.07, 1.02)])[0]; wr = path('tri', [(.285, -.09, .79)])[0]
    joints = []
    for i, p in enumerate((sh, el, wr)):
        core = ball('j%d' % i, .026, tuple(p), emis('jm%d' % i, AM, 7)); ring_ = tube('jr%d' % i, [(p[0] + .02, p[1] + .075 * np.cos(a), p[2] + .075 * np.sin(a)) for a in np.linspace(0, 6.3, 48)], .006, emis('jrm%d' % i, AM, 3)); joints.append((core, ring_, p))
    times = [(word(9, w) - CUT[15]) / (CUT[16] - CUT[15]) for w in ('shoulders', 'elbows', 'wrists')]
    def upd(u):
        for (c, r, p), t0 in zip(joints, times):
            on = u >= t0 - .02; c.hide_render = r.hide_render = not on; s = 1 + .5 * max(0, 1 - (u - t0) * 6) if on else 1; c.scale = (s, s, s)
        tgt = np.array([np.interp(u, [0] + times + [1], [sh[i], sh[i], el[i], wr[i], wr[i]]) for i in range(3)])
        cam(tuple(tgt + (1.15, -.55, .25)), tuple(tgt), 55, focus=tuple(tgt), fstop=1.8)
    return upd
def p17():
    u17 = s17()
    return u17
def p18():
    u1 = s1(); m = P.ALL[-1]; flash = None
    def upd(u):
        if u < .72:
            u1(0); lift(m, 0); k = sm(min(1, u / .5))
            for n, a in (('Neck', (0, 0, 1)), ('Head', (0, 0, 1))): m.turn(n, a, .35 * k)
            m.face(smile=k, brow=.3 * k)
            cam((2.65, -2.75, .7), (-.1, -.55, .52), 52, focus=(0, -.6, .45), fstop=2.4)
        else:
            u1(0); v = sm((u - .72) / .28); lift(m, v)          # sinks into the first frame of shot 1
    return upd

SHOTS = [p1, p2, p3, p4, p5, p6, p7, p8, p9, p10, p11, p12, p13, p14, p15, p16, p17, p18]
if __name__ == '__main__':
    OUT = A[0]; W, SPP = int(A[2]), int(A[3]); todo = [int(x) for x in A[5].split(',')] if len(A) > 5 else range(1, 19)
    json.dump(dict(cut=CUT, end=END, fps=FPS), open(OUT + '/cuts.json', 'w'))
    for n in todo:
        a, b = round(CUT[n - 1] * FPS), round(CUT[n] * FPS)
        fr = [(a + b) // 2] if os.environ.get('STILL') else [f for f in range(a, b) if not os.path.exists('%s/%05d.png' % (OUT, f))]
        if not fr: continue
        start(W, W * 16 // 9, SPP); P.ALL.clear(); upd = SHOTS[n - 1]()
        for f in fr:
            upd((f - a) / max(1, b - a - 1)); shoot('%s/still_%02d.png' % (OUT, n) if os.environ.get('STILL') else '%s/%05d.png' % (OUT, f))
        print('SHOT', n, 'done', len(fr), flush=True)
