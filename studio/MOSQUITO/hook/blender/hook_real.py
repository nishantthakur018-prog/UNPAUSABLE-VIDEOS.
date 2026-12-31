"""3 s mosquito-button hook with Microsoft Rocketbox people (MIT).  hook_real.py <out> <width> <samples> all|t,t"""
import sys, os; A = sys.argv[1:]; OUT, W, SPP, WHAT = A[0], int(A[1]), int(A[2]), A[3]
H = os.path.dirname(os.path.abspath(__file__)); R = H + '/../../..'; sys.path[:0] = [R + '/HAIR/src', R + '/SMOKING_FRIEND/src']
import bpy, bmesh, numpy as np; from mathutils import Vector, Matrix
from kit import start, world, mat, cube, area, cam, shoot; import people as P
os.makedirs(OUT, exist_ok=True); V = Vector
def link(o): bpy.context.scene.collection.objects.link(o); return o
def empty(n, loc=(0, 0, 0)):
    e = link(bpy.data.objects.new(n, None)); e.location = loc; return e
def ball(n, c, m, parent, s):
    cube(n, (2, 2, 2), c, m, .985, seg=8, parent=parent); o = bpy.data.objects[n]; o.scale = s; return o
def rod(n, pts, r, m, parent):
    cu = bpy.data.curves.new(n, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.use_fill_caps = True; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    cu.materials.append(m); o = link(bpy.data.objects.new(n, cu)); o.parent = parent; return o
def button():
    e = empty('btn'); yel = mat('yel', (.85, .48, .01), .3, coat=.5); blk = mat('blk', (.012, .013, .016), .35); red = mat('red', (.62, .005, .004), .12, coat=1.)
    cube('box', (.46, .28, .13), (0, 0, 0), yel, .022, seg=4, parent=e); cube('top', (.47, .29, .02), (0, 0, .072), blk, .008, parent=e)
    for i in range(-3, 4): cube("st%d" % i, (.028, .004, .10), (i * .062, -.142, -.004), blk, .001, parent=e)
    for i in range(-3, 4): bpy.data.objects['st%d' % i].rotation_euler = (0, .55, 0)
    cube('ring', (.24,) * 3, (0, 0, .088), mat('chrome', (.65, .68, .72), .15, metal=1.), .118, seg=8, parent=e); bpy.data.objects['ring'].scale.z = .2
    cube('dome', (.186,) * 3, (0, 0, .10), red, .092, seg=8, parent=e); bpy.data.objects['dome'].scale.z = .72
    return e, red.node_tree.nodes['Principled BSDF']
def mosquito():
    e = empty('bug'); body = mat('bug', (.05, .04, .045), .35, coat=.4); leg = mat('leg', (.015, .012, .014), .4); eye = mat('eye', (.35, .01, .005), .1, coat=1.)
    wing = mat('wing', (.75, .88, .95), .05); wing.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .38
    ball('abd', (0, 0, -.10), body, e, (.085, .085, .17)); ball('tho', (0, 0, .08), body, e, (.10, .09, .09)); ball('hd', (0, -.01, .20), body, e, (.07, .07, .07))
    for i in range(3): ball('band%d' % i, (0, 0, -.04 - i * .065), leg, e, (.089 - .006 * i, .089 - .006 * i, .012))
    for s in (-1, 1):
        ball('ey%d' % s, (s * .045, -.055, .215), eye, e, (.038,) * 3)
        w = ball('wg%d' % s, (s * .22, .05, .12), wing, e, (.19, .006, .062)); w.rotation_euler = (0, -s * .35, 0)
        rod('arm%d' % s, [(s * .07, -.05, .11), (s * .17, -.09, .19), (s * .12, -.08, .36)], .011, leg, e)
        for k, x in enumerate((.20, .27)): rod('lg%d%d' % (s, k), [(s * .07, 0, .03 - k * .07), (s * x, -.03, -.06 - k * .10), (s * (x - .03), -.04, -.34 - k * .05)], .009, leg, e)
        rod('an%d' % s, [(s * .02, -.04, .26), (s * .09, -.06, .37)], .005, leg, e)
    rod('pro', [(0, -.07, .18), (0, -.20, .07), (0, -.24, -.06)], .009, leg, e)
    return e
def giant_hand():
    h = P.Person('Male_Adult_03')
    for o in h.mesh:
        keep = {g.index for g in o.vertex_groups if g.name.startswith(('Bip01 R Hand', 'Bip01 R Finger', 'Bip01 R Fore'))}
        bm = bmesh.new(); bm.from_mesh(o.data); d = bm.verts.layers.deform.verify()
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if sum(w for g, w in v[d].items() if g in keep) < .5], context='VERTS'); bm.to_mesh(o.data); bm.free()
    h.aim('R UpperArm', 'R Forearm', (.35, -.2, -.9)); h.aim('R Forearm', 'R Hand', (.62, 0, -.78)); h.aim('R Hand', 'R Finger2', (.72, -.1, -.69))
    side = (0, -1, 0)
    for f, a in (('1', .35), ('2', .9), ('3', 1.15), ('4', 1.35)):
        for j, k in (('', 1.), ('1', .8), ('2', .5)): h.turn('R Finger' + f + j, side, a * k * .7)
    for j, a in (('0', -.15), ('01', -.35), ('02', -.3)): h.turn('R Finger' + j, side, a)
    bpy.context.view_layer.update(); tip = lambda n: h.arm.matrix_world @ h.bone(n).tail
    pinch = (tip('R Finger02') + tip('R Finger12')) / 2
    e = empty('handE', pinch); bpy.context.view_layer.update(); h.top.parent = e; h.top.matrix_parent_inverse = e.matrix_world.inverted()
    return e, h
def ss(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def kf(t, keys):
    if t <= keys[0][0]: return np.array(keys[0][1], float)
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b: k = ss((t - a) / (b - a)); return np.array(x, float) * (1 - k) + np.array(y, float) * k
    return np.array(keys[-1][1], float)

start(W, W * 16 // 9, SPP); sc = bpy.context.scene; sc.view_settings.view_transform = 'Standard'
world((.17, .38, .52), 1.0); cube('floor', (30, 30, .1), (0, 0, -.05), mat('fl', (.20, .40, .52), .95), 0)
sun = link(bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))); sun.data.energy = 2.2; sun.data.color = (1, .94, .86); sun.data.angle = .2; sun.rotation_euler = (np.radians(48), 0, np.radians(28))
area('fill', (-2.2, -3, 2.2), (0, 0, 1.3), 2.5, 55, (.93, .96, 1)); area('rim', (2.0, 1.6, 2.6), (0, 0, 1.5), 1.2, 90, (1, .88, .75))
glow = link(bpy.data.objects.new('glow', bpy.data.lights.new('glow', 'AREA'))); glow.data.color = (.25, 1, .1); glow.data.size = .5
man = P.Person('Male_Adult_01'); man.arms(((.22, -.12, -.97), (-.10, -.96, .06)), ((-.22, -.12, -.97), (.10, -.96, .06))); man.face(smile=.35, brow=.25); bpy.context.view_layer.update()
l, r = man.pos('L Hand'), man.pos('R Hand'); hold = np.array(((l.x + r.x) / 2, (l.y + r.y) / 2 - .02, (l.z + r.z) / 2 + .085)); hs = max(1.0, (abs(l.x - r.x) + .06) / .46)
base = {b.name: b.matrix_basis.copy() for b in man.arm.pose.bones}
btn, red = button(); bug = mosquito(); hand, hp = giant_hand()
def tree(o): return [o] + [c for k in o.children for c in tree(k)]
def show(o, on):
    for x in tree(o): x.hide_render = not on
def draw(t):
    for b in man.arm.pose.bones: b.matrix_basis = base[b.name].copy()
    bpy.context.view_layer.update()
    # the man walks in from behind, then stands
    q = min(1, max(0, (t - 1.2) / .8)); y = 2.6 * (1 - q) ** 2; man.top.location = (0, y, 0); show(man.top, t >= 1.2)
    w = np.sin((t - 1.2) * 11) * (1 - q)
    if 1.2 <= t < 2.0:
        for side, s in (('L', w), ('R', -w)): man.aim(side + ' Thigh', side + ' Calf', (0, -.38 * s, -1)); man.aim(side + ' Calf', side + ' Foot', (0, .25 * max(0, -s), -1))
    if t >= 2.0: man.turn('Head', (1, 0, 0), .06 * np.sin((t - 2.0) * 5) - .02)
    held = hold + (0, y, .02 * abs(w))
    close = kf(t, [(0, (-.02, -2.2, 1.40)), (.35, (-.01, -2.2, 1.44)), (1.2, (-.03, -2.2, 1.37))])
    k = ss((t - 1.2) / .3); pos = close * (1 - k) + held * k
    btn.location = pos; btn.scale = (float(kf(t, [(0, [.40]), (.5, [.48]), (1.1, [.72]), (1.2, [.72]), (1.5, [hs])])[0]),) * 3
    btn.rotation_euler = tuple(kf(t, [(0, (.35, -1.1, -.6)), (.35, (.4, -.7, -.35)), (1.0, (.5, 0, .08)), (1.5, (.30, 0, 0))]))
    bs = btn.scale.x
    # the giant hand: from the top left, swings to the right side, lets go, leaves
    off = kf(t, [(0, (-.13, 0, .10)), (.45, (-.06, 0, .14)), (1.0, (.20, 0, .03)), (1.5, (.23, 0, .03))]) * bs
    out = ss((t - 1.5) / .35) ** 2
    hand.location = pos + off + (out * 1.2, 0, out * .5)
    hand.rotation_euler = (0, float(kf(t, [(0, [0]), (.35, [0]), (1.0, [1.75]), (1.5, [1.75])])[0]), 0)
    hand.scale = (float(kf(t, [(0, [1.15]), (1.1, [1.45]), (1.5, [1.7])])[0]),) * 3
    show(hand, t < 1.85)
    bug.location = tuple(kf(t, [(0, (-.055, -2.15, 1.235)), (.2, (-.055, -2.15, 1.22)), (.75, (-.04, -2.15, .72))])); bug.scale = (.36,) * 3; bug.rotation_euler = (0, .2 + .7 * t, 0); show(bug, t < .75)
    glow.location = V(pos) + V((-.2, .35, .1)); glow.rotation_euler = (V(pos) - glow.location).to_track_quat('-Z', 'Y').to_euler(); glow.data.energy = float(kf(t, [(.35, [0]), (.6, [14]), (1.15, [14]), (1.45, [0])])[0])
    pulse = np.sin((t - 2.3) / .65 * np.pi) if 2.3 < t < 2.95 else 0
    red.inputs['Emission Color'].default_value = (1, .05, .01, 1); red.inputs['Emission Strength'].default_value = .1 + 2.2 * pulse
    a = np.radians(24 * ss((t - 2.85) / .35)); d = 4.2 * (1 - .14 * ss((t - 2.85) / .35))
    if sc.camera: bpy.data.objects.remove(sc.camera, do_unlink=True)
    cam((float(np.sin(a) * d), float(-np.cos(a) * d), 1.35), (0, 0, 1.30), 72)
FR = [n / 30 for n in range(96)] if WHAT == 'all' else [float(x) for x in WHAT.split(',')]
for t in FR:
    p = '%s/%05d.png' % (OUT, round(t * 30))
    if WHAT == 'all' and os.path.exists(p): continue
    draw(t); bpy.context.view_layer.update(); shoot(p + '.t.png'); os.rename(p + '.t.png', p); print('FRAME', round(t, 2), flush=True)
