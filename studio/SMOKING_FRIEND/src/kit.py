"""Blender helpers: meshes from arrays, materials, lights, camera, render settings, and the friend as one call."""
import bpy, numpy as np, math, sys, os
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import friend as F
HX = lambda h: tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
MID, NAVY, CYAN, VIO, AMB, ICE = map(HX, ('#080B12', '#071321', '#35D9E8', '#8667FF', '#FFB547', '#EDF4FA'))


def start(w=540, h=960, spp=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .05
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.use_light_tree = False; c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 4; c.transparent_max_bounces = 12; c.volume_bounces = 0
    c.sample_clamp_indirect = 3; c.caustics_reflective = c.caustics_refractive = False; s.render.resolution_x = w; s.render.resolution_y = h; s.render.fps = 30; n = int(os.environ.get('THR', '0')); s.render.threads_mode = 'FIXED' if n else 'AUTO'; s.render.threads = n or 4; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.image_settings.file_format = 'PNG'; s.render.use_persistent_data = True; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; world(MID, .6); return s


def world(col, k):
    n = bpy.context.scene.world.node_tree.nodes['Background']; n.inputs[0].default_value = (*col, 1); n.inputs[1].default_value = k


def setmesh(me, v, f, n=None, c=None):
    me.clear_geometry(); v = np.asarray(v, 'f4'); f = np.asarray(f, 'i4'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); k = f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k, 'i4')); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.update()
    if c is not None: a = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT') if 'Col' not in me.attributes else me.attributes['Col']; a.data.foreach_set('color', np.asarray(c, 'f4').ravel())
    if n is not None: me.normals_split_custom_set_from_vertices(np.asarray(n, 'f4'))
    return me


def obj(name, v, f, m=None, n=None, c=None, parent=None):
    o = bpy.data.objects.get(name)
    if o is None: o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); bpy.context.collection.objects.link(o); o.parent = parent
    setmesh(o.data, v, f, n, c)
    if m and not o.data.materials: o.data.materials.append(m)
    return o


def mat(name, col=(.8, .8, .8), rough=.5, vcol=False, sss=0., coat=0., sheen=0., metal=0., emit=0., bump=None, alpha=1., spec=.5, trans=0., ior=1.45, sssr=(1, .35, .2), ssss=.08):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N = t.nodes; b = N['Principled BSDF']; I = b.inputs; I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = rough
    I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .12; I['Sheen Weight'].default_value = sheen; I['Sheen Roughness'].default_value = .4; I['Alpha'].default_value = alpha; I['Specular IOR Level'].default_value = spec
    I['Transmission Weight'].default_value = trans; I['IOR'].default_value = ior; I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = sssr; I['Subsurface Scale'].default_value = ssss
    if vcol: a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; t.links.new(a.outputs['Color'], I['Base Color'])
    if emit: I['Emission Color'].default_value = (*col, 1); I['Emission Strength'].default_value = emit
    if bump: (sc, st, kind) = bump; tc = N.new('ShaderNodeTexCoord'); x = N.new('ShaderNodeTexNoise' if kind == 'noise' else 'ShaderNodeTexVoronoi'); x.inputs['Scale'].default_value = sc; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = st; bp.inputs['Distance'].default_value = .02; t.links.new(tc.outputs['Object'], x.inputs['Vector']); t.links.new(x.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], I['Normal'])
    return m


def xray(name, col=CYAN, edge=2.2, body=.02, k=1.0, power=2.6):
    """glowing glass skin: bright at the edges, almost clear in the middle"""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power; mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = edge * k; mu.inputs[2].default_value = body * k
    em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); tr = N('ShaderNodeBsdfTransparent'); ad = N('ShaderNodeAddShader'); o = N('ShaderNodeOutputMaterial'); L(lw.outputs['Facing'], pw.inputs[0]); L(pw.outputs[0], mu.inputs[0]); L(mu.outputs[0], em.inputs[1]); L(em.outputs[0], ad.inputs[0]); L(tr.outputs[0], ad.inputs[1]); L(ad.outputs[0], o.inputs[0]); return m


def emis(name, col, k):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k; o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], o.inputs[0]); return m


def area(name, loc, look, size, power, col=(1, 1, 1)):
    o = bpy.data.objects.get(name)
    if o is None: o = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA')); bpy.context.collection.objects.link(o)
    o.data.shape = 'DISK'; o.data.size = size; o.data.energy = power; o.data.color = col; o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o


def cam(loc, look, lens=50, roll=0., focus=None, fstop=2.8):
    s = bpy.context.scene; o = bpy.data.objects.get('cam')
    if o is None: o = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(o); s.camera = o
    o.location = loc; q = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y'); o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler(); d = o.data; d.lens = lens; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.clip_start = .01
    d.dof.use_dof = focus is not None
    if focus is not None: d.dof.focus_distance = (Vector(focus) - Vector(loc)).length; d.dof.aperture_fstop = fstop
    return o


def cube(name, size, loc, m, bevel=.03, rot=(0, 0, 0), parent=None, seg=3):
    import bmesh
    o = bpy.data.objects.get(name)
    if o is None:
        me = bpy.data.meshes.new(name); b = bmesh.new(); bmesh.ops.create_cube(b, size=1); [setattr(v, 'co', Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))) for v in b.verts]
        if bevel: bmesh.ops.bevel(b, geom=b.edges[:], offset=bevel, segments=seg, affect='EDGES', profile=.5)
        b.to_mesh(me); b.free(); [setattr(p, 'use_smooth', bevel > 0) for p in me.polygons]; me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o


def shoot(path): bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)


# ---------- the friend ----------
def eye_mat():
    m = bpy.data.materials.new('eye'); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links.new; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .12; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat Roughness'].default_value = .02
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1.; mr.inputs['From Max'].default_value = -.72; L(sp.outputs['Y'], mr.inputs[0]); L(mr.outputs[0], r.inputs[0])
    e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.004, .004, .005, 1); e[1].position = 1; e[1].color = (.86, .85, .83, 1)
    for p, c in ((.16, (.004, .004, .005)), (.20, (.20, .10, .035)), (.55, (.07, .030, .010)), (.68, (.015, .007, .004)), (.75, (.80, .76, .73))): x = e.new(p); x.color = (*c, 1)
    L(r.outputs[0], b.inputs['Base Color']); return m


class Friend:
    def __init__(s, skin=True):
        s.root = bpy.data.objects.new('friend', None); s.hd = bpy.data.objects.new('headctl', None); [bpy.context.collection.objects.link(o) for o in (s.root, s.hd)]; s.hd.parent = s.root
        s.skin = mat('skin', rough=.46, vcol=True, sss=.16, coat=.05, bump=(38, .10, 'noise'), spec=.4, ssss=.12); s.hairm = mat('hair', (.045, .020, .011), .62, sheen=.4, spec=.35, bump=(60, .35, 'noise'))
        s.hood = mat('hoodie', (.085, .050, .34), .88, sheen=.55, bump=(150, .35, 'noise'), spec=.2); s.white = mat('cord', (.78, .80, .84), .7); s.tee = mat('teeth', (.86, .83, .76), .25, coat=.5); s.tong = mat('tongue', (.55, .12, .12), .35, sss=.2); s.em = eye_mat()
        h = F.hair(); obj('hair', h[0], h[1], s.hairm, h[2], parent=s.hd); s.eyes = []
        import bmesh
        for i in (0, 1):
            b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=48, v_segments=32, radius=1); me = bpy.data.meshes.new('eye%d' % i); b.to_mesh(me); b.free(); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(s.em); o = bpy.data.objects.new('eye%d' % i, me); bpy.context.collection.objects.link(o); o.parent = s.hd; o.location = F.EYE[i]; o.scale = (F.ER,) * 3; s.eyes.append(o)
        s.last = None

    def pose(s, e, arms=None, tilt=(0, 0, 0), shift=(0, 0, 0), breath=0., q=.022, qb=.042):
        """tilt: nod, lean sideways, turn (radians). shift: head offset"""
        ek = repr(({k: np.round(v, 3).tolist() for k, v in e.items() if k != 'gaze'}, q))
        if ek != getattr(s, 'ek', None):
            s.ek = ek
            v = F.head(e, q); obj('head', *v[:2], s.skin, v[2], v[3], s.hd); b = F.brows(e); obj('brows', b[0], b[1], s.hairm, b[2], parent=s.hd)
            for n, p, m in zip(('teethm', 'tonguem'), F.mouth_parts(e), (s.tee, s.tong)):
                if p is None: p = (np.zeros((3, 3)), np.array([[0, 1, 2]]), None)
                obj(n, p[0], p[1], m, p[2], parent=s.hd)
        gx, gz = map(float, e['gaze'])
        for o in s.eyes: o.rotation_euler = (-gz, 0, gx)
        s.hd.rotation_euler = tilt; piv = Vector((0, .15, -1.0)); s.hd.location = piv - (s.hd.rotation_euler.to_matrix() @ piv) + Vector(shift)
        key = repr((arms, round(breath, 2), qb))
        if key != s.last:
            B = F.body(arms or {}, breath, s=qb); s.last = key
            for n, p, m in zip(('hoodie', 'hands', 'cords'), B, (s.hood, s.skin, s.white)):
                if p is not None: obj(n, p[0], p[1], m, p[2], np.tile((*F.SKIN, 1), (len(p[0]), 1)) if n == 'hands' else None, s.root)
