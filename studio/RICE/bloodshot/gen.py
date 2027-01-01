"""Writes the Bloodshot film for the rice video. Camera, hero grain and set pieces are read from ../src/scene.py,
so both versions share them. python gen.py BLOODSHOT_CHECKOUT  (python with bpy)"""
import sys, os, math, runpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = sys.argv[1]
sys.argv = ['scene', '/tmp/rice_unused', '360', '1', '1-0']
G = runpy.run_path(os.path.join(HERE, '../src/scene.py'))
import bpy
from mathutils import Vector, Euler, Quaternion

c3 = lambda p: (float(p[0]), float(p[2]), float(-p[1]))
f3 = lambda p: 'v(%.4f, %.4f, %.4f)' % tuple(float(a) for a in p)


def xf(R, s=(1, 1, 1), o=(0, 0, 0)):
    """Blender rotation matrix + local scale + position -> Bloodshot Transform3D (Y up)."""
    X = np.array(c3(R.col[0])) * s[0]; Y = np.array(c3(R.col[2])) * s[2]; Z = -np.array(c3(R.col[1])) * s[1]
    return 'bloodshot.Transform3D { x: %s, y: %s, z: %s, origin: %s }' % (f3(X), f3(Y), f3(Z), f3(c3(o)))


rows = []
for f in range(240):
    tg, d, az, el, lens = G['view'](f)
    az, el = math.radians(az), math.radians(el)
    off = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)])
    pos = tg + off * d
    rad = d * (.016 if f < 24 else .009 if f < 150 else .006 * (1 - G['ease']((f - 150) / 16)) + .00005)
    if f >= 166: rad = 0.0
    q = Vector(tuple(-off)).to_track_quat('-Z', 'Y')
    fw = np.array(q @ Vector((0, 0, -1))); up = np.array(q @ Vector((0, 1, 0))); rt = np.array(q @ Vector((1, 0, 0)))
    hp, hr = G['hero_state'](f)
    lp, lr = np.zeros(3), Euler((0, 0, 0))
    if f >= 224:
        d0 = 3.9 * lens / 70; t = (239 - f) / 15
        lp = pos + fw * d0 + up * (t * t * .9 * d0 * .5 + .004 * (240 - f))
        a, e = math.radians(18), math.radians(27)
        vt = Vector((-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e))).to_track_quat('-Z', 'Y')
        spin = Euler(tuple(np.array(G['hero_state'](0)[1]) + t * np.array((3.0, 2.0, 1.5)))).to_quaternion()
        lr = (q @ vt.inverted() @ spin).to_euler()
    r = [*c3(pos), *c3(tg), math.degrees(2 * math.atan(18 / lens)), d, rad, *c3(fw), *c3(rt), *c3(up),
         *hp, *hr, *lp, *lr]
    rows.append(r)

out = ['namespace bloodshot.rice', '', 'priv fn v(x: f32, y: f32, z: f32) -> bloodshot.V3 { bloodshot.v3(x, y, z) }', '']
W = len(rows[0])
for k in range(0, 240, 30):
    out.append('priv fn cam%d(mut t: Vec<f32>) {' % (k // 30))
    for r in rows[k:k + 30]:
        out.append('    ' + '; '.join('t.push(%.5f)' % x for x in r))
    out.append('}')
out.append('priv fn camera_table() -> Vec<f32> {\n    let t: Vec<f32> = Vec.new()')
out += ['    cam%d(mut t)' % i for i in range(8)] + ['    t\n}', 'priv const ROW: u64 = %d' % W, '']

# set pieces: every box and cylinder of the Blender sets
bpy.context.view_layer.update()
meshes, draws = {}, {'board': [], 'truck': []}
for cname in draws:
    for o in G['A' if cname == 'board' else 'B'].objects:
        if o.type != 'MESH' or o.name.startswith(('mound', 'heap', 'toppile', 'streams', 'pile')): continue
        pts = np.array([v.co for v in o.data.vertices])
        dim = pts.max(0) - pts.min(0)
        bev = next((m.width for m in o.modifiers if m.type == 'BEVEL'), 0)
        round_ = o.name.startswith(('cyl', 'tyre', 'hub', 'silo', 'cap', 'bokeh'))
        if round_:
            key = ('cyl', round(float(dim[0]) / 2, 3), round(float(dim[2]), 3))
            code = 'bloodshot.Mesh3D.cylinder(%.4f, %.4f, 40u64, true)' % key[1:]
        else:
            b = min(bev, float(dim.min()) * .45)
            key = ('box', *[round(float(a), 3) for a in dim], round(b, 3))
            if b > .01:
                code = 'bloodshot.Mesh3D.slab(v(%.4f, %.4f, %.4f), %.4f)' % (dim[0], dim[2], dim[1], b)
            else:
                code = 'bloodshot.Mesh3D.slab(v(%.4f, %.4f, %.4f), %.4f)' % (dim[0], dim[2], dim[1], float(dim.min()) * .02)
        if key not in meshes: meshes[key] = (len(meshes), code)
        mi = meshes[key][0]
        draws[cname].append((mi, xf(o.rotation_euler.to_matrix(), o=o.location), o.data.materials[0].name))
out.append('priv fn build_parts(mut g: bloodshot.Geometry3D) -> Vec<bloodshot.MeshId> {\n    let m: Vec<bloodshot.MeshId> = Vec.new()')
out += ['    m.push(g.add(%s))' % code for _, code in sorted(meshes.values())]
out += ['    m\n}']
MATS = dict(maple='mapwood(wood, true)', walnut='mapwood(wood, false)', table='flat(0.012, 0.011, 0.013, 0.45, 0.0)',
            glow='glow(2.2, 1.15, 0.42)', paint='flat(0.30, 0.022, 0.012, 0.25, 0.35)', steel='flat(0.28, 0.29, 0.31, 0.34, 0.9)',
            black='flat(0.012, 0.012, 0.013, 0.55, 0.0)', rubber='flat(0.008, 0.008, 0.008, 0.8, 0.0)',
            glass='flat(0.015, 0.03, 0.05, 0.06, 0.6)', lamp='glow(6.0, 4.2, 2.1)', ground='flat(0.095, 0.075, 0.058, 0.85, 0.0)')
for cname, items in draws.items():
    chunks = [items[i:i + 40] for i in range(0, len(items), 40)]
    for i, ch in enumerate(chunks):
        out.append('priv fn %s%d(p: [bloodshot.MeshId], wood: Wood, mut s: bloodshot.Scene3D) {' % (cname, i))
        out += ['    s.instance(p[%d], %s, %s)' % (mi, t, MATS[m]) for mi, t, m in ch] + ['}']
    out.append('priv fn draw_%s_set(p: [bloodshot.MeshId], wood: Wood, mut s: bloodshot.Scene3D) {' % cname)
    out += ['    %s%d(p, wood, mut s)' % (cname, i) for i in range(len(chunks))] + ['}']

D = os.path.join(REPO, 'src/examples/flagship/rice'); os.makedirs(D, exist_ok=True)
open(os.path.join(D, 'data.blood'), 'w').write('\n'.join(out) + '\n')
import shutil; shutil.copy(os.path.join(HERE, 'main.blood'), os.path.join(D, 'main.blood'))
print('WROTE', D, len(meshes), 'meshes', {k: len(v) for k, v in draws.items()})
