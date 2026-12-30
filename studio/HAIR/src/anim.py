"""Animatic: rough scenes, real camera moves.  anim.py <out> <times.json> stills t,t | seq a b"""
import sys, os, json; A_ = sys.argv[1:]; OUT, TJ = A_[0], A_[1]; H = os.path.dirname(os.path.abspath(__file__)); SM = H + '/../../SMOKING_FRIEND/src'; sys.path.insert(0, SM)
sys.argv = ['x', OUT, '360', '4']; import film as FM, numpy as np, bpy
from kit import *; import friend as F, anatomy as AN
os.makedirs(OUT, exist_ok=True); T = json.load(open(TJ)); L = T['line']; END = T['end']
ss = FM.ss; mix = FM.mix; AMBER = (1.0, .46, .06); CY = (.04, .72, .80); VI = (.24, .14, 1.0); ICE = (.85, .9, .96); DK = (.006, .009, .016); DZ = -3.62
lerp = lambda a, b, k: tuple(np.array(a, float) * (1 - k) + np.array(b, float) * k)
def tubes(name, paths, r, m, n=6, parent=None):
    v, f = AN.polytube([(np.asarray(p, float), r) for p in paths], n); return obj(name, v, f, m, parent=parent)
def ball(name, c, r, m):
    cube(name, (2 * r, 2 * r, 2 * r), c, m, r * .98, seg=5); return bpy.data.objects[name]
def hm(name, col=(.10, .045, .018)): return mat(name, col, .45, coat=.2)
SKY = (.20, .50, .66); NIGHT = (.20, .018, .016); WHITE = (.82, .84, .86); Z0 = -7.55
LABEL = {}      # shot -> [(from u, x 0..1, y 0..1, text)] : white pop-up cards, drawn by overlay.py
def pose(fr, expr, arms='desk', gaze=None, lid=None, **kw):
    e = F.ex((expr, 1))
    if gaze is not None: e['gaze'] = np.array(gaze, float)
    if lid is not None: e['lid'] = lid
    fr.pose(e, FM.ARMS[arms], q=.04, qb=.07, **kw)
def longhair(seed=2, n=700, length=(2.6, 3.4), name='long'):
    R = np.random.default_rng(seed); P = []
    for i in range(n):
        th = R.uniform(0, 2 * np.pi)
        if np.sin(th) < -.55: th = R.choice((0, np.pi)) + R.uniform(-.35, .5)
        top = np.array((np.cos(th) * .55, .06 + np.sin(th) * .55, 1.22)); side = np.array((np.cos(th) * 1.16, .10 + np.sin(th) * 1.1, .35)); ln = R.uniform(*length)
        end = side + (np.cos(th) * R.uniform(.05, .5), np.sin(th) * .25, -ln); u = np.linspace(0, 1, 14)[:, None]; p = (1 - u) ** 2 * top + 2 * u * (1 - u) * (side + (side - top) * .35) + u * u * end
        p[:, 0] += np.sin(u[:, 0] * 7 + i) * .035; P.append(p)
    return tubes(name, P, .014, hm('lh', (.075, .032, .014)), 5)
def strand(name, pts, r=.05, col=AMBER, k=1.4): return tubes(name, [pts], r, emis(name + 'm', col, k), 10)
def follicle(x=0., s=1., z=0., name='fo'):
    skin = mat('skinf', (.55, .25, .17), .6, sss=.2); sac = mat('sac', (.60, .22, .28), .45); cube(name + 'skin', (4.2, .5, 2.6), (x, .55, z - 1.3), skin, .06)
    u = np.linspace(0, 1, 16); w = .20 + .22 * np.exp(-((u - .06) / .16) ** 2)
    for sd in (-1, 1): tubes(name + 'w%d' % sd, [np.c_[x + sd * w * s, np.zeros(16), z - 2.1 * s + u * 2.1 * s]], .075 * s, sac, 10)
    b = ball(name + 'bulb', (x, 0, z - 2.02 * s), .30 * s, mat(name + 'bm', (.90, .28, .12), .35, emit=.5)); st = strand(name + 'st', [(x, -.05, z - 2.0 * s + v * (3.2 * s)) for v in np.linspace(0, 1, 12)], .075 * s, (.75, .38, .06), .9); return b, st

def studio(col=SKY, floor=True, z=Z0):
    world(col, .9); fl = mat('floor', col, .9)
    if floor: cube('floor', (400, 400, .4), (0, 150, z - .2), fl, 0)
    area('k', (-6, -10, 6), (0, 0, -2), 5, 1150, (1, .93, .84)); area('r', (7, 2, 3), (0, 0, -2), 3, 550, (.7, .9, 1)); area('f', (3, -9, -1), (0, 0, -3), 6, 350, (1, 1, 1))
def mood(k):
    col = lerp(SKY, NIGHT, k); bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value = (*col, 1)
    f = bpy.data.materials.get('floor')
    if f: f.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*col, 1)
def friend(expr='huh', arms='side', hair=True, gaze=None):
    """the friend, full body: head and hoodie from the old film plus jeans and shoes"""
    fr = FM.Friend(); pose(fr, expr, arms, gaze); jean = mat('jean', (.035, .09, .22), .85, bump=(160, .3, 'noise')); shoe = mat('shoe', (.75, .76, .78), .45); sole = mat('sole', (.05, .05, .06), .6)
    kids = [ball('hip', (0, .2, -4.45), .1, jean)]; kids[0].scale = (9.6, 6.4, 5.0)
    for sd in (-1, 1):
        kids.append(tubes('leg%d' % sd, [[(sd * .50, .2, -4.3), (sd * .56, .14, -5.8), (sd * .60, .2, -7.2)]], .40, jean, 16))
        for n, sz, lc, m in (('sh', (.72, 1.25, .46), (sd * .60, -.12, -7.26), shoe), ('so', (.76, 1.30, .14), (sd * .60, -.12, -7.48), sole)): cube('%s%d' % (n, sd), sz, lc, m, .06 if n == 'so' else .2, seg=4); kids.append(bpy.data.objects['%s%d' % (n, sd)])
    for o in kids: o.parent = fr.root
    fr.kids = kids
    if hair: fr.long = longhair(); fr.long.parent = fr.root
    return fr
def grow(o, k, top=1.22): o.scale = (1, 1, max(.02, k)); o.location.z = top * (1 - max(.02, k))
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = loc; e.parent = parent; return e
def bighand(name='gh', loc=(0, 0, 0), size=3.0, rot=(0, 0, 0)):
    """a giant hand with a sleeve; fingers point to -z, origin between the fingertips"""
    e = empty(name, loc); P = F.grid((-.5, -.3, -.2), (.5, .3, .75), .016); D = F.hand(P, (0, 0, 0), (0, 0, 1), (0, -1, 0), .55, 1, spread=.2)
    v = F.mesh(D, (-.5, -.3, -.2), .016); pts = np.asarray(v[0]) * size; pts[:, 2] = 2.0 - pts[:, 2]; pts[:, 0] *= -1
    obj(name + 'h', pts, v[1], mat('ghskin', (.66, .36, .25), .5, sss=.2), parent=e)
    tubes(name + 'arm', [[(0, 0, 2.0), (0, 0, 9.0)]], .52, mat('sleeve', (.80, .82, .85), .8), 20, parent=e); e.rotation_euler = rot; return e
def scissors(name='sc', loc=(0, 0, 0), size=1.0):
    met = mat('steel', (.62, .65, .70), .18, metal=1.); g = mat('grip', (.65, .04, .03), .35); base = empty(name, loc); base.scale = (size,) * 3; bl = []
    for sd in (-1, 1):
        e = empty('%s%d' % (name, sd), (0, 0, 0), base); cube('%sb%d' % (name, sd), (1.9, .10, .17), (.75, 0, 0), met, .02, parent=e)
        v, f = FM.tube_ring(.30, .11, .12, 32); o = obj('%sr%d' % (name, sd), v, f, g, parent=e); o.location = (-.52, 0, sd * .22); o.rotation_euler = (np.pi / 2, 0, 0); bl.append((e, sd))
    def open_(k):
        for e, sd in bl: e.rotation_euler = (0, sd * .46 * k, 0)
    return base, open_
def factory(name, loc, s=1.0, col=(.78, .30, .10), hairlen=1.2):
    """a tiny factory that pushes out one hair"""
    e = empty(name, loc); e.scale = (s,) * 3; body = mat('fbody' + str(col), col, .5); roof = mat('froof', (.10, .12, .16), .4, metal=.4)
    cube(name + 'b', (1.0, .8, .6), (0, 0, .3), body, .04, parent=e)
    for i in range(3): cube(name + 't%d' % i, (.30, .82, .16), (-.33 + i * .33, 0, .66), roof, .02, (0, .45, 0), parent=e)
    tubes(name + 'ch', [[(.34, .2, .5), (.34, .2, 1.15)]], .10, roof, 10, parent=e)
    for i in range(3): cube(name + 'w%d' % i, (.16, .04, .18), (-.3 + i * .3, -.41, .3), emis('fwin', (1, .72, .25), 1.6), .01, parent=e)
    h = tubes(name + 'h', [[(-.12, 0, .6), (-.16, -.02, .6 + hairlen * .5), (-.02, -.05, .6 + hairlen)]], .055, hm('fh'), 8, parent=e); return e, h
def timer(name, loc, s=1.0):
    e = empty(name, loc); e.scale = (s,) * 3; ball(name + 'b', (0, 0, 0), .5, mat('tred', (.60, .025, .02), .25, coat=.8)).parent = e
    v, f = FM.tube_ring(.001, .34, .06, 48); d = obj(name + 'd', v, f, mat('dial', (.85, .86, .88), .4), parent=e); d.location = (0, -.47, 0); d.rotation_euler = (np.pi / 2, 0, 0)
    n = empty(name + 'n', (0, -.53, 0), e); cube(name + 'nd', (.05, .03, .28), (0, 0, .12), mat('needle', (.02, .02, .02), .5), .01, parent=n); cube(name + 'kn', (.2, .2, .16), (0, 0, .55), mat('steel', (.62, .65, .70), .18, metal=1.), .03, parent=e); return e, n
def skin_block(top, w=14, d=5, name='blk'):
    cube(name, (w, d, 2.6), (0, .4, top - 1.3), mat('skinb', (.55, .25, .17), .6), 0); cube(name + 'e', (w + .02, d + .02, .22), (0, .4, top - .11), mat('epi', (.70, .40, .28), .5), 0)
def follicle_bright():
    studio(floor=False); b, st = follicle(); return b, st
def look(a, b, k): return cam(lerp(a[0], b[0], k), lerp(a[1], b[1], k), a[2] + (b[2] - a[2]) * k)
ease = lambda u: u * u * (3 - 2 * u)

# ---------- shots ----------
def s1():
    """a giant hand puts the friend down; the hair starts growing"""
    studio(); fr = friend('huh'); h = bighand(); LABEL['S1'] = [(.55, .5, .12, 'NEVER CUT IT?')]
    def draw(u, t):
        d = ss(0, .28, u); fr.root.location = (0, 0, 3.0 * (1 - d) ** 2); up = ss(.3, .55, u); h.location = (0, .1, 1.4 + 3.0 * (1 - d) ** 2 + 9 * up)
        grow(fr.long, .35 + .65 * ss(.45, 1, u)); pose(fr, 'huh' if u < .5 else 'grin', 'side', lid=float(np.exp(-((u - .5) / .03) ** 2))); look(((0, -20, -1.6), (0, 0, -2.2), 50), ((0, -16.5, -1.2), (0, 0, -2.2), 52), ease(u))
    return draw
def s2():
    """rooftop: the hair pours all the way down to the street"""
    studio(floor=False); fr = friend('grin', hair=False); R = np.random.default_rng(3); roof = -7.55; street = -26.0
    cube('tower', (7, 5, roof - street), (0, 1.8, (roof + street) / 2), mat('brick', (.34, .13, .08), .8, bump=(6, .2, 'noise')), .1)
    for i in range(3):
        for j in range(7): cube('w%d_%d' % (i, j), (1.0, .1, 1.3), (-2.1 + i * 2.1, -.73, roof - 1.9 - j * 2.3), mat('glass', (.10, .28, .42), .1, coat=1.), .02)
    cube('street', (80, 40, .4), (0, 0, street - .2), mat('asph', (.05, .055, .065), .9), 0)
    for i in range(7):
        x = -9 + i * 3.1; c = mat('car%d' % i, [(.6, .04, .03), (.03, .2, .6), (.75, .5, .03), (.8, .8, .82)][i % 4], .25, coat=.8); cube('car%d' % i, (1.9, 1.0, .55), (x, -3.6, street + .5), c, .15); cube('top%d' % i, (1.0, .9, .45), (x, -3.6, street + 1.0), c, .12)
    P = []
    for i in range(170):
        x0 = R.choice((-1, 1)) * R.uniform(.7, 1.08); ex = x0 * R.uniform(1.0, 2.2); P.append([(x0 * .55, .0, 1.25), (x0 * 1.2, -.1, .4), (x0 * 1.15, -.55, -3), (x0 * 1.4, -1.0, -7.4), (x0 * 1.3 + R.normal(0, .1), -1.4, -12), (ex * 1.1, -1.3 - R.uniform(0, .6), -19), (ex * 1.4, -2.0 - R.uniform(0, 1.5), street + .12)])
    hr = tubes('river', P, .028, hm('lh', (.10, .045, .018)), 5); LABEL['S2'] = [(.6, .5, .12, 'TO THE STREET?')]
    def draw(u, t):
        k = ss(0, .85, u); grow(hr, .12 + .88 * k); pose(fr, 'grin', 'side'); look(((0, -19, -2), (0, 0, -3), 45), ((5, -33, -14), (0, -1, -17), 40), ss(.4, .95, u))
    return draw
def s3():
    """but it won't"""
    studio(); fr = friend('regret'); red = emis('no', (.8, .01, .01), 1.0); a = cube('x1', (4.2, .2, .55), (0, -1.6, -1.2), red, .08, (0, .78, 0)); cube('x2', (4.2, .2, .55), (0, -1.6, -1.2), red, .08, (0, -.78, 0)); X = [bpy.data.objects['x1'], bpy.data.objects['x2']]
    def draw(u, t):
        k = ss(0, .22, u); mood(1 - ss(.35, .8, u)); grow(fr.long, 1 - .55 * ss(.2, .4, u)); pose(fr, 'regret', 'side')
        for o in X: o.scale = (max(.01, k + .25 * np.sin(k * np.pi)),) * 3; o.hide_render = u > .65
        look(((0, -15, -.8), (0, 0, -1.4), 55), ((0, -12, -.4), (0, 0, -.8), 60), ease(u))
    return draw
def s4():
    """a hundred thousand tiny factories in the skin"""
    studio(z=0); bpy.data.materials['floor'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.62, .30, .20, 1); R = np.random.default_rng(5); X = []
    for i in range(-5, 6):
        for j in range(-3, 6):
            e, h = factory('f%d_%d' % (i, j), (i * 1.5 + (j % 2) * .7, j * 1.6, 0), 1.0, [(.78, .30, .10), (.10, .45, .55), (.75, .55, .08)][int(R.integers(3))]); X.append((h, R.uniform(0, 1)))
    LABEL['S3'] = [(.35, .5, .12, 'THE FOLLICLE')]
    def draw(u, t):
        for h, ph in X: h.scale = (1, 1, .4 + .7 * ((ph + t * .25) % 1)); h.location.z = .6 * (1 - h.scale[2])
        look(((2, -6, 2.2), (0, 0, .7), 50), ((7, -20, 15), (0, 1.5, 0), 45), ease(u))
    return draw
def s5():
    """one factory works: cells push the hair up, a ruler shows one centimetre"""
    follicle_bright(); cells = [ball('c%d' % i, (0, -.22, -2), .095, mat('cm%d' % (i % 2), ((.9, .42, .12), (.85, .2, .18))[i % 2], .4, emit=.5)) for i in range(14)]
    cube('ruler', (.34, .05, 1.7), (.95, -.3, .45), mat('yel', (.9, .65, .05), .4), .01)
    for i in range(11): cube('tk%d' % i, (.20 if i % 5 == 0 else .11, .03, .022), (.88, -.33, -.3 + i * .15), mat('ink', (.02, .02, .02), .6), 0)
    st = bpy.data.objects['fost']; LABEL['S4'] = [(.5, .5, .12, '1 cm A MONTH')]
    def draw(u, t):
        for i, c in enumerate(cells): q = (i / 14 + t * .3) % 1; c.location = (.11 * np.sin(i * 2.4) * (1 - q), -.22, -2.0 + 1.9 * q); c.scale = (1.15 - .6 * q,) * 3
        st.location.z = -1.5 * (1 - ss(0, 1, u)) * .6; look(((3.6, -9.5, -.6), (0, 0, -1.2), 60), ((1.6, -8.0, .5), (.25, 0, -.2), 65), ease(u))
    return draw
def s6():
    """every factory has a timer"""
    studio(); e, h = factory('one', (0, 0, -3.2), 2.6); tm, nd = timer('tm', (0, -.6, .9), 2.2); hand = bighand(loc=(0, -.6, 4), size=2.6)
    LABEL['S5'] = [(.45, .5, .12, 'SHUTS DOWN')]
    def draw(u, t):
        d = ss(0, .35, u); tm.location = (0, -.6, .2 + 5 * (1 - d) ** 2); hand.location = (0, -.6, 1.4 + 5 * (1 - d) ** 2 + 9 * ss(.4, .7, u)); nd.rotation_euler = (0, t * 6, 0); tm.scale = (2.2 * (1 + .04 * abs(np.sin(t * 9))),) * 3
        cube_z = Z0; look(((0, -17, -.4), (0, 0, -1.2), 55), ((0, -13, .2), (0, 0, -.2), 60), ease(u))
    for o in (e,): o.location.z = -3.4
    cube('stand', (3.6, 3, Z0 * -1 - 3.4), (0, 0, (-3.4 + Z0) / 2), mat('plinth', (.75, .77, .8), .5), .1)
    return draw
def s7():
    """grows for years, shuts down, rests, drops the hair"""
    b, st = follicle_bright(); world(SKY, .9); tm, nd = timer('tm', (-1.25, -.4, .9), .9); LABEL['S7'] = [(.05, .5, .12, 'ANAGEN: 2-6 YEARS')]
    def draw(u, t):
        nd.rotation_euler = (0, u * 12, 0); st.scale = (1, 1, 1); st.location.z = -.9 * (1 - u); look(((0, -10.5, .2), (0, 0, -.8), 65), ((0, -9, -.2), (0, 0, -.8), 65), ease(u))
    return draw
def s8():
    b, st = follicle_bright(); tm, nd = timer('tm', (-1.25, -.4, .9), .9); LABEL['S8'] = [(.03, .5, .12, 'CATAGEN'), (.36, .5, .12, 'TELOGEN'), (.7, .5, .12, 'FALLS OUT')]
    def draw(u, t):
        off = ss(.02, .2, u); mood(off * (1 - ss(.68, .8, u))); b.scale = (1 - .5 * off,) * 3; b.location.z = -2.02 + .55 * ss(.1, .4, u); nd.rotation_euler = (0, 12, 0)
        d = max(0, u - .66) / .34; st.location = (1.4 * d, 0, .45 * ss(.1, .4, u) - 3.2 * d * d); st.rotation_euler = (0, .9 * d, 0); look(((0, -9, -.2), (0, 0, -.8), 65), ((0, -10.5, 0), (0, 0, -.9), 65), ease(u))
    return draw
def s9():
    """about a hundred fall out every day"""
    studio(); fr = friend('huh'); R = np.random.default_rng(9); F_ = []
    for i in range(90):
        a = R.uniform(0, 6.28); o = tubes('d%d' % i, [[(-.22, 0, 0), (0, 0, .07), (.22, 0, -.02)]], .022, hm('lh', (.075, .032, .014)), 5); F_.append((o, R.uniform(-3, 3), R.uniform(-2.5, .5), R.uniform(0, 9), R.uniform(.25, .5), a))
    LABEL['S9'] = [(.05, .5, .12, '50 TO 100 A DAY'), (.55, .5, .12, 'OWN CLOCKS')]
    def draw(u, t):
        for o, x, y, p, v, a in F_: z = 2.5 - ((p + t * v * 8) % 10); o.location = (x + .2 * np.sin(t * 3 + a), y, z); o.rotation_euler = (0, np.sin(t * 2 + a), a)
        pose(fr, 'huh' if u < .6 else 'sheepish', 'side'); look(((0, -13, -.6), (0, 0, -1.2), 55), ((0, -18, -1.4), (0, 0, -2.3), 50), ease(u))
    return draw
def s10():
    """short timer, short hair. long timer, long hair"""
    studio(); X = []
    for x, ln, col, nm, ts in ((-1.9, 1.3, (.10, .45, .55), 'sh', .7), (1.9, 4.6, (.78, .30, .10), 'lo', 1.3)):
        e, h = factory(nm, (x, 0, -5.6), 2.0, col, ln); cube(nm + 'p', (2.8, 2.6, Z0 * -1 - 5.6), (x, 0, (-5.6 + Z0) / 2), mat('plinth', (.75, .77, .8), .5), .1); tm, nd = timer(nm + 't', (x, -1.4, -6.4), ts); X.append((h, nd, ln))
    LABEL['S10'] = [(.05, .27, .12, 'SHORT TIMER'), (.45, .73, .12, 'LONG TIMER')]
    def draw(u, t):
        for (h, nd, ln), k in zip(X, (ss(0, .3, u), ss(.3, .95, u))): h.scale = (1, 1, .1 + .9 * k); h.location.z = .6 * (1 - h.scale[2]); nd.rotation_euler = (0, k * ln * 2.5, 0)
        look(((0, -24, -1.5), (0, 0, -2.0), 55), ((0, -21, .5), (0, 0, -1.6), 55), ease(u))
    return draw
def s11():
    """so he says: I'll trim it"""
    studio(); fr = friend('grin', 'point'); sc, op = scissors('sc', (1.45, -2.4, -1.5), .8); sc.rotation_euler = (0, -1.9, 0); LABEL['S11'] = [(.35, .5, .12, 'TRIM = FASTER?')]
    def draw(u, t):
        op(.5 + .5 * np.sin(t * 9)); pose(fr, 'smug' if u < .6 else 'grin', 'point'); look(((0, -14, -.6), (0, 0, -1.3), 55), ((0, -11.5, -.3), (0, 0, -.8), 60), ease(u))
    return draw
def s12():
    """snip: the hand cuts, the piece falls, the factory inside does not notice"""
    studio(); fr = friend('fear'); full = fr.long; grow(full, 1); sc, op = scissors('sc', (-4.4, -1.8, -1.2), 1.4); hand = bighand(loc=(-6, -1.8, -1.2), size=2.2, rot=(0, -1.57, 0))
    R = np.random.default_rng(4); cut = tubes('cut', [[(x, 0, 0), (x * 1.1 + R.normal(0, .05), 0, -1.6)] for x in R.uniform(-1.3, 1.3, 90)], .016, hm('lh', (.075, .032, .014)), 5); cut.location = (0, -1.0, -1.3)
    LABEL['S12'] = [(.3, .5, .12, 'SNIP!')]
    def draw(u, t):
        k = ss(0, .22, u); x = -6.5 + 5.0 * k - 5 * ss(.5, .8, u); sc.location = (x + .5, -1.8, -1.3); hand.location = (x - 1.3, -1.8, -1.3); op(1 - ss(.24, .28, u)); done = u > .27
        grow(full, .45 if done else 1.0); cut.hide_render = not done; d = max(0, u - .27); cut.location = (0, -1.0, -1.0 - 14 * d * d); pose(fr, 'fear' if u < .55 else 'huh', 'side'); look(((0, -15, -.8), (0, 0, -1.6), 55), ((0, -13, -.6), (0, 0, -1.2), 55), ease(u))
    return draw
def s13():
    """old tips: sun and brushing, then they snap"""
    studio(floor=False); sh = mat('shaft', (.34, .17, .06), .35, coat=.4); tubes('shaft', [[(0, 0, -5), (0, 0, .5)]], .55, sh, 24); sun = ball('sun', (2.0, 1.5, 2.6), .7, emis('sunm', (1, .55, .06), 2.5))
    for i in range(60):
        a = i * 2.4; z = -3.6 + i * .068; lift = max(0, z + 1.2) * .55; cube('s%d' % i, (.5, .06, .34), (np.cos(a) * (.57 + lift * .18), np.sin(a) * (.57 + lift * .18), z), sh, .02, (lift * .8, 0, a + np.pi / 2))
    ends = [tubes('e%d' % i, [[(0, 0, .4), (np.cos(a) * .35, np.sin(a) * .35, 1.2), (np.cos(a) * 1.0, np.sin(a) * 1.0, 2.0)]], .13, sh, 10) for i, a in enumerate((0.2, 2.2, 4.3))]
    brush = empty('brush', (-4, -.9, -1.2)); cube('bh', (.5, .5, 2.0), (-.55, 0, 0), mat('grip', (.65, .04, .03), .35), .15, parent=brush)
    for i in range(14): tubes('br%d' % i, [[(-.3, 0, -.9 + i * .14), (.25, 0, -.9 + i * .14)]], .03, mat('ink', (.02, .02, .02), .6), 6, parent=brush)
    LABEL['S13'] = [(.05, .5, .12, 'SUN + BRUSHING'), (.72, .5, .12, 'SNAP!')]
    def draw(u, t):
        brush.location = (-.9 if .25 < u < .7 else -4, -.2, -1.6 + 1.8 * abs((u * 5) % 1)); br = max(0, u - .72); ends[0].location = (7 * br, 0, -14 * br * br); sun.scale = (1 + .08 * np.sin(t * 5),) * 3
        a = -1.6 + .3 * u; cam((11 * np.cos(a), 11 * np.sin(a), 1.0), (0, 0, -.4), 60)
    return draw
def s14():
    """the record: more than five and a half metres"""
    studio(); fr = friend('huh', hair=False); fr.root.location = (-3.4, 0, -1.6 + 0); fr.root.scale = (.78,) * 3; top = 9.0; R = np.random.default_rng(6)
    cube('pole', (.55, .2, top - Z0), (2.0, .3, (top + Z0) / 2), mat('yel', (.9, .65, .05), .4), .02)
    for i in range(int((top - Z0) / .5)): cube('m%d' % i, (.55 if i % 4 == 0 else .28, .08, .07), (1.9, .18, Z0 + i * .5), mat('ink', (.02, .02, .02), .6), 0)
    hr = tubes('rec', [[(R.normal(0, .07) + .25 * np.sin(v * 2.1 + i * .3), R.normal(0, .08), top - v * 1.0) for v in np.linspace(0, top - Z0 - .1, 30)] for i in range(14)], .04, hm('lh', (.10, .045, .018)), 6); hr.location = (.5, 0, 0)
    ball('bun', (.5, 0, top), .55, hm('lh', (.075, .032, .014))); LABEL['S14'] = [(.4, .5, .12, 'MORE THAN 5.5 m')]
    def draw(u, t):
        pose(fr, 'huh', 'side'); look(((0, -20, -4.5), (0, 0, -3.2), 45), ((0, -36, 1.0), (0, 0, .8), 45), ease(min(1, u * 1.2)))
    return draw
def s15():
    """back to the start: the hand takes the friend away, so the first frame can put them down again"""
    studio(); fr = friend('grin'); h = bighand(loc=(0, .1, 10))
    def draw(u, t):
        d = ss(.3, .6, u); up = ss(.68, 1.0, u); h.location = (0, .1, 10 - 8.6 * d + 3.0 * up); fr.root.location = (0, 0, 3.0 * up); grow(fr.long, 1 - .65 * ss(.55, 1, u)); pose(fr, 'grin' if u < .55 else 'huh', 'side'); look(((0, -16.5, -1.2), (0, 0, -2.2), 52), ((0, -20, -1.6), (0, 0, -2.2), 50), ease(u))
    return draw
def s_stop():
    """something up there keeps hitting stop"""
    studio(); fr = friend('huh'); cube('base', (1.3, 1.3, .25), (0, -.1, 2.0), mat('steel', (.62, .65, .70), .18, metal=1.), .08); btn = ball('btn', (0, -.1, 2.2), .5, mat('tred', (.60, .025, .02), .25, coat=.8)); h = bighand(loc=(0, -.1, 5), size=2.2)
    LABEL['STOP'] = [(.45, .5, .12, 'STOP')]
    def draw(u, t):
        p = max(0, np.sin(u * np.pi * 3)) ** 3; h.location = (0, -.1, 2.55 + 1.6 * (1 - p)); btn.scale = (1, 1, 1 - .45 * p); pose(fr, 'huh' if u < .4 else 'worry', 'side', gaze=(0, .12)); look(((0, -14, .9), (0, 0, .2), 55), ((0, -12, 1.1), (0, 0, .5), 60), ease(u))
    return draw
def s_dead():
    """the hair you can see is not alive"""
    follicle_bright(); up = strand('dead', [(0, -.08, .02 + v * 2.6) for v in np.linspace(0, 1, 10)], .085, (.30, .30, .34), .8); b = bpy.data.objects['fobulb']; LABEL['DEAD'] = [(.1, .5, .12, 'NOT ALIVE'), (.65, .5, .86, 'ALIVE DOWN HERE')]
    def draw(u, t):
        up.hide_render = u < .12; b.scale = (1 + .15 * ss(.6, .7, u) * abs(np.sin(t * 7)),) * 3; k = ss(.5, .8, u); look(((1.2, -9, 1.4), (0, 0, .9), 65), ((0, -8.5, -1.2), (0, 0, -1.3), 65), ease(k))
    return draw
# id, function, (line, part of line where it starts)
SH = [('S1', s1, (0, 0)), ('S2', s2, (0, .55)), ('S3', s3, (1, 0)), ('S4', s_stop, (2, 0)), ('S5', s4, (3, 0)), ('S6', s5, (4, 0)), ('S7', s_dead, (5, 0)), ('S8', s6, (6, 0)), ('S9', s7, (7, 0)), ('S10', s8, (8, 0)),
      ('S11', s9, (9, 0)), ('S12', s10, (10, 0)), ('S13', s11, (11, 0)), ('S14', s12, (12, 0)), ('S15', s13, (13, 0)), ('S16', s14, (14, 0)), ('S17', s15, (15, 0))]
CARD = {'S1': 'S1', 'S2': 'S2', 'S4': 'STOP', 'S5': 'S4', 'S6': 'S5', 'S7': 'DEAD', 'S8': 'S6', 'S9': 'S7', 'S10': 'S8', 'S11': 'S9', 'S12': 'S10', 'S13': 'S11', 'S14': 'S12', 'S15': 'S13', 'S16': 'S14'}
def bounds():
    return [0.] + [round(L[l][0] + f * (L[l][1] - L[l][0]) - .12, 2) for _, _, (l, f) in SH[1:]] + [END]
if __name__ == '__main__':
    B = bounds(); 
    mode = A_[2]; FR = [float(x) for x in A_[3].split(',')] if mode == 'stills' else [n / 15 for n in range(int(B[0] * 15), int(END * 15))]
    if mode == 'seq': FR = FR[int(A_[3]):int(A_[4])]
    cur, draw = None, None
    for t in FR:
        p = '%s/%05d.png' % (OUT, round(t * 15))
        if mode == 'seq' and os.path.exists(p): continue
        i = max(j for j in range(len(SH)) if t >= B[j] - 1e-6)
        if i != cur:
            start(360, 640, 4); bpy.context.scene.view_settings.view_transform = 'Standard'; LABEL.clear(); draw = SH[i][1](); cur = i
            json.dump(dict(t0=B[i], t1=B[i + 1], cards=LABEL.get(CARD.get(SH[i][0]), [])), open('%s/%s.json' % (OUT, SH[i][0]), 'w'))
        draw(min(1, max(0, (t - B[i]) / (B[i + 1] - B[i]))), t); shoot(p + '.t.png'); os.rename(p + '.t.png', p); print(SH[i][0], round(t, 2), flush=True)
