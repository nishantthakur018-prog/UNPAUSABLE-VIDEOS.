"""Realistic people from Microsoft Rocketbox (MIT licence, https://github.com/microsoft/Microsoft-Rocketbox). Set ROCKETBOX to a checkout of it."""
import bpy, os, numpy as np; from mathutils import Vector, Matrix, Quaternion
ROOT = os.environ.get('ROCKETBOX', '/home/user/microsoft/microsoft-rocketbox') + '/Assets/Avatars/'
def material(name, tex, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .28
    def img(kind, data=False):
        p = '%s_%s.tga' % (tex, kind)
        if not os.path.exists(p): return None
        n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(p, check_existing=True)
        if data: n.image.colorspace_settings.name = 'Non-Color'
        return n
    c = img('color')
    t.links.new(c.outputs['Color'], b.inputs['Base Color'])
    if alpha: t.links.new(c.outputs['Alpha'], b.inputs['Alpha'])
    nm = img('normal', True)
    if nm: n = t.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = .7; t.links.new(nm.outputs['Color'], n.inputs['Color']); t.links.new(n.outputs['Normal'], b.inputs['Normal'])
    return m
ALL = []
class Person:
    def __init__(s, kind, loc=(0, 0, 0), turn=0., group='Adults'):
        d = ROOT + group + '/' + kind; before = set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=d + '/Export/%s.fbx' % kind); new = [o for o in bpy.data.objects if o not in before]
        s.arm = [o for o in new if o.type == 'ARMATURE'][0]; s.mesh = [o for o in new if o.type == 'MESH']
        tex = sorted(f for f in os.listdir(d + '/Textures') if f.endswith('_body_color.tga'))[0].rsplit('_body_color', 1)[0]
        for o in s.mesh:
            for i, slot in enumerate(o.material_slots):
                part = slot.material.name.split('.')[0].rsplit('_', 1)[1]
                if os.path.exists(d + '/Textures/%s_%s_color.tga' % (tex, part)): slot.material = material(kind + part, d + '/Textures/%s_%s' % (tex, part), part == 'opacity')
        s.arm.animation_data_clear(); s.top = bpy.data.objects.new(kind + 'at', None); bpy.context.collection.objects.link(s.top); s.arm.parent = s.top; s.top.location = loc; s.top.rotation_euler = (0, 0, turn); bpy.context.view_layer.update(); ALL.append(s)
    def reset(s):
        for b in s.arm.pose.bones: b.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
    def idle(s, t, k=0):
        """breathing and small head movement on top of the pose"""
        x = s.top.matrix_world.to_3x3() @ Vector((1, 0, 0)); o = k * 2.1
        s.turn('Spine1', x, .022 * np.sin(t * 2.4 + o)); s.turn('Head', (0, 0, 1), .07 * np.sin(t * 1.7 + o)); s.turn('Head', x, .045 * np.sin(t * 3.1 + o))
    def bone(s, n): return s.arm.pose.bones['Bip01 ' + n]
    def pos(s, n): return s.arm.matrix_world @ s.bone(n).head
    def turn(s, n, axis, ang):
        """rotate a bone about a world axis"""
        b = s.bone(n); ax = (s.arm.matrix_world.to_3x3().inverted() @ Vector(axis)).normalized(); h = b.head.copy()
        b.matrix = Matrix.Translation(h) @ Matrix.Rotation(ang, 4, ax) @ Matrix.Translation(-h) @ b.matrix; bpy.context.view_layer.update()
    def aim(s, n, child, d):
        """point a limb along a world direction (given in the person's own frame: -y is their front)"""
        b = s.bone(n); inv = s.arm.matrix_world.to_3x3().inverted(); w = s.top.matrix_world.to_3x3() @ Vector(d); want = (inv @ w).normalized(); have = (s.bone(child).head - b.head).normalized(); h = b.head.copy()
        b.matrix = Matrix.Translation(h) @ have.rotation_difference(want).to_matrix().to_4x4() @ Matrix.Translation(-h) @ b.matrix; bpy.context.view_layer.update()
    def arms(s, l, r):
        """l, r: (upper arm direction, forearm direction)"""
        for side, v in (('L', l), ('R', r)): s.aim(side + ' UpperArm', side + ' Forearm', v[0]); s.aim(side + ' Forearm', side + ' Hand', v[1])
    def face(s, jaw=0., brow=0., wide=0., smile=0.):
        up = s.arm.matrix_world.to_3x3().inverted() @ Vector((0, 0, 1))
        for n, k in (('LInnerEyebrow', 1), ('RInnerEyebrow', 1), ('LOuterEyebrow', .8), ('ROuterEyebrow', .8), ('MMiddleEyebrow', 1), ('LEyeBlinkTop', .4 * wide), ('REyeBlinkTop', .4 * wide)):
            b = s.bone(n); r = b.bone.matrix_local.to_3x3().inverted(); b.location += r @ (up.normalized() * (brow * .012 * k / s.arm.scale[0]))
        for n in ('LMouthCorner', 'RMouthCorner'):
            b = s.bone(n); b.location += b.bone.matrix_local.to_3x3().inverted() @ (up.normalized() * (smile * .01 / s.arm.scale[0]))
        bpy.context.view_layer.update()
        if jaw: s.turn('MJaw', s.top.matrix_world.to_3x3() @ Vector((1, 0, 0)), jaw)
