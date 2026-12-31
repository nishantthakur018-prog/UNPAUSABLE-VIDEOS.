"""Mosquito hook with Microsoft Rocketbox people (MIT).  hook_real.py <out> <width> <samples> <kind>"""
import sys, os; A = sys.argv[1:]; OUT, W, SPP, KIND = A[0], int(A[1]), int(A[2]), A[3]
H = os.path.dirname(os.path.abspath(__file__)); R = H + '/../../..'; sys.path[:0] = [R + '/HAIR/src', R + '/SMOKING_FRIEND/src']
import bpy, numpy as np; from mathutils import Vector
from kit import start, world, mat, cube, area, cam, shoot; import people as P
os.makedirs(OUT, exist_ok=True)
def empty(n):
    e = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(e); return e
def button():
    e = empty('btn'); yel = mat('yel', (.85, .48, .01), .3, coat=.5); blk = mat('blk', (.012, .013, .016), .35); red = mat('red', (.62, .005, .004), .12, coat=1.)
    cube('box', (.46, .28, .13), (0, 0, 0), yel, .022, seg=4, parent=e); cube('top', (.47, .29, .02), (0, 0, .072), blk, .008, parent=e)
    for i in range(-3, 4):
        s = cube('st%d' % i, (.028, .004, .135), (i * .062, -.142, -.004), blk, .001, parent=e); s.rotation_euler = (0, .55, 0)
    for n, r, z, m, k in (('ring', .12, .092, mat('chrome', (.65, .68, .72), .15, metal=1.), .22), ('dome', .093, .10, red, .72)):
        cube(n, (2 * r,) * 3, (0, 0, z), m, r * .985, seg=8, parent=e); bpy.data.objects[n].scale.z = k
    return e
start(W, W * 16 // 9, SPP); bpy.context.scene.view_settings.view_transform = 'Standard'
world((.17, .38, .52), 1.0); cube('floor', (30, 30, .1), (0, 0, -.05), mat('fl', (.20, .40, .52), .95), 0)
s = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); bpy.context.scene.collection.objects.link(s); s.data.energy = 2.2; s.data.color = (1, .94, .86); s.data.angle = .2; s.rotation_euler = (np.radians(48), 0, np.radians(28))
area('fill', (-2.2, -3, 2.2), (0, 0, 1.3), 2.5, 55, (.93, .96, 1)); area('rim', (2.0, 1.6, 2.6), (0, 0, 1.5), 1.2, 90, (1, .88, .75))
p = P.Person(KIND, group='Professions' if KIND.startswith(('Medical','Sports','Construction')) else 'Adults'); p.arms(((.22, -.12, -.97), (-.10, -.96, .06)), ((-.22, -.12, -.97), (.10, -.96, .06)))
p.face(smile=.35, brow=.25); p.turn('Head', (0, 0, 1), .05); bpy.context.view_layer.update()
l, r = p.pos('L Hand'), p.pos('R Hand'); b = button(); b.location = ((l.x + r.x) / 2, (l.y + r.y) / 2 - .02, (l.z + r.z) / 2 + .085); b.rotation_euler = (.30, 0, 0)
b.scale = (max(1.0, (abs(l.x - r.x) + .06) / .46),) * 3
cam((0, -4.2, 1.35), (0, 0, 1.23), 60); shoot(OUT + '/%s.png' % KIND)
