"""
INSIDE THE OBJECT - shared Blender helpers for every episode (from ITO002 on).
Usage in an episode script:
    import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from ito_core import *
    setup(fps=30, end=2250)
    ... build model with box()/cyl()/torus()/empty(), animate with key()/emit_key() ...
    camera(SHOTS); lights(target_obj); world(); render_settings(); finish_run(ANCHORS, extra_export)
Command line (after "--"): --render --out PATH --res W H --engine CYCLES|EEVEE --save X.blend --labels X.json
"""
import bpy, math, sys, json, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, n=1, default=None):
    if name in argv:
        i = argv.index(name); v = argv[i + 1:i + 1 + n]
        return v if n > 1 else (v[0] if n == 1 else True)
    return default

PAL = {
    "case_light": (0.86, 0.84, 0.80), "case_dark": (0.22, 0.20, 0.32),
    "pcb": (0.05, 0.42, 0.22), "trace": (0.95, 0.72, 0.15), "chip": (0.06, 0.06, 0.08),
    "metal": (0.70, 0.72, 0.76), "rubber": (0.10, 0.10, 0.12), "red": (0.90, 0.18, 0.20),
    "green": (0.15, 0.75, 0.30), "blue": (0.15, 0.45, 0.95), "yellow": (0.98, 0.80, 0.10),
    "brown": (0.55, 0.32, 0.16), "white": (0.92, 0.92, 0.90), "copper": (0.85, 0.45, 0.20),
    "signal": (0.10, 1.00, 0.95), "pink": (0.95, 0.35, 0.65), "screen": (0.03, 0.03, 0.06),
}
M = {}
scn = None
END = 0

def mat(name, col, emit=0.0, rough=0.45, metal=0.0, alpha=1.0, emit_col=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*(emit_col or col), 1)
    b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        for a, v in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try: setattr(m, a, v)
            except Exception: pass
    M[name] = m
    return m

def emit_key(m, f, strength):
    inp = m.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
    inp.default_value = strength; inp.keyframe_insert("default_value", frame=f)

def setup(fps=30, end=2250):
    global scn, END
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene; END = end
    scn.frame_start, scn.frame_end = 1, end
    scn.render.fps = fps
    for k, v in PAL.items(): mat(k, v)
    mat("signal", PAL["signal"], emit=12.0)
    mat("trace", PAL["trace"], rough=0.3, metal=0.6)
    mat("metal", PAL["metal"], rough=0.25, metal=1.0)
    return scn

def set_parent(o, parent):
    bpy.context.view_layer.update()
    o.parent = parent
    o.matrix_parent_inverse = parent.matrix_world.inverted()

def finish(o, m, bevel=0.0, segs=2, parent=None):
    o.data.materials.append(M[m] if isinstance(m, str) else m)
    if bevel:
        b = o.modifiers.new("Bevel", "BEVEL"); b.width, b.segments = bevel, segs; b.limit_method = "ANGLE"
    for p in o.data.polygons: p.use_smooth = False
    if parent: set_parent(o, parent)
    return o

def box(name, loc, size, m, bevel=0.05, parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, bevel, parent=parent)

def cyl(name, loc, r, d, m, verts=12, bevel=0.03, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    return finish(o, m, bevel, parent=parent)

def torus(name, loc, R, r, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=16, minor_segments=6, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    return finish(o, m, parent=parent)

def text(name, loc, body, size, m, parent=None, rot=(90, 0, 0)):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.extrude = 0.02
    o = bpy.data.objects.new(name, cu); scn.collection.objects.link(o)
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    cu.materials.append(M[m] if isinstance(m, str) else m)
    if parent: set_parent(o, parent)
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); scn.collection.objects.link(o); o.location = loc
    if parent: set_parent(o, parent)
    return o

def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = [math.radians(a) for a in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        s = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
        o.scale = s; o.keyframe_insert("scale", frame=f)

def camera(shots, lens=32):
    tgt = empty("CamTarget")
    d = bpy.data.cameras.new("Cam"); d.lens = lens; d.sensor_fit = "VERTICAL"; d.clip_start = 0.05
    cam = bpy.data.objects.new("Camera", d); scn.collection.objects.link(cam); scn.camera = cam
    c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    for f, cl, tl in shots: key(cam, f, loc=cl); key(tgt, f, loc=tl)
    return cam

def lights(target):
    def L(name, loc, e, col, size):
        d = bpy.data.lights.new(name, "AREA"); d.energy = e; d.color = col; d.size = size
        o = bpy.data.objects.new(name, d); scn.collection.objects.link(o); o.location = loc
        c = o.constraints.new("TRACK_TO"); c.target = target; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    L("Key", (-10, -12, 18), 3000, (1.0, 0.95, 0.88), 8)
    L("Fill", (12, -14, 8), 900, (0.75, 0.82, 1.0), 10)
    L("Rim_Cyan", (-10, 14, 6), 2200, (0.2, 0.95, 1.0), 6)
    L("Rim_Magenta", (12, 12, 4), 2200, (1.0, 0.25, 0.75), 6)

def world():
    w = bpy.data.worlds.new("RetroWorld"); scn.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.035, 0.02, 0.07, 1)

def render_settings():
    r = scn.render; res = [int(x) for x in arg("--res", 2, ["360", "640"])]
    r.resolution_x, r.resolution_y, r.resolution_percentage = res[0], res[1], 100
    r.filter_size = 0.5
    if arg("--engine", 1, "CYCLES").upper() == "CYCLES":
        r.engine = "CYCLES"; scn.cycles.samples = 12; scn.cycles.use_denoising = True; scn.cycles.device = "CPU"
    else:
        for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try: r.engine = e; break
            except TypeError: pass
    scn.view_settings.view_transform = "Standard"; scn.view_settings.look = "None"
    r.image_settings.file_format = "PNG"; r.filepath = arg("--out", 1, "//renders/f_")

def export_labels(path, anchors, extra=None):
    from bpy_extras.object_utils import world_to_camera_view
    data, ext = {}, {}
    for f in range(1, END + 1):
        scn.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = scn.camera.evaluated_get(dg)
        for label, obj, a, b in anchors:
            if not (a <= f <= b): continue
            o = bpy.data.objects[obj].evaluated_get(dg)
            # NOTE: box() bakes its location into the mesh (transform_apply defaults), so use the
            # world-space bounding-box centre, never the object origin.
            if o.type == "MESH":
                c = sum((Vector(v) for v in o.bound_box), Vector()) / 8
                wp = o.matrix_world @ c
            else:
                wp = o.matrix_world.translation
            co = world_to_camera_view(scn, cam, wp)
            data.setdefault(str(f), []).append([label, round(co.x, 4), round(1 - co.y, 4)])
        if extra:
            v = extra(f)
            if v is not None: ext[str(f)] = v
    with open(path, "w") as fh: json.dump({"labels": data, "extra": ext}, fh)

def finish_run(anchors, extra=None):
    if arg("--labels", 1, None): export_labels(arg("--labels"), anchors, extra)
    scn.frame_set(1)
    if arg("--save", 1, None): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg("--save")))
    if "--render" in argv: bpy.ops.render.render(animation=True)
