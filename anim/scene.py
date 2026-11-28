# engine: blender
# Cerita 30 detik: Ty melihat bintang jatuh, berjalan ke sana, memungutnya, lalu melepasnya ke langit.
# Butuh assets/FROCKS.zip (atau zip lain) berisi Ty.fbx, idle.fbx, walking.fbx, jump.fbx.
import bpy
import math
import os
import random
import mathutils

random.seed(7)
FPS = 24
END = 720
SPEED = 24.0 / 30.0      # animasi Mixamo 30 fps -> adegan 24 fps
FACE_DEG = 90            # putar kalau Ty berjalan mundur: coba -90
TY_HEIGHT = 1.8
ASSETS = os.path.join(os.getcwd(), "assets")

print("Versi Blender:", bpy.app.version_string)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def find(name):
    for dp, _, fs in os.walk(ASSETS):
        for f in fs:
            if f.lower() == name.lower():
                return os.path.join(dp, f)
    raise SystemExit("File tidak ditemukan di assets: " + name)


def import_fbx(path):
    d, n = os.path.split(path)
    tries = []
    if hasattr(bpy.ops.wm, "fbx_import"):
        tries.append(("importer baru", lambda: bpy.ops.wm.fbx_import(filepath=path)))
    tries.append(("legacy+files", lambda: bpy.ops.import_scene.fbx(filepath=path, directory=d, files=[{"name": n}])))
    tries.append(("legacy", lambda: bpy.ops.import_scene.fbx(filepath=path)))
    errs = []
    for name, fn in tries:
        try:
            fn()
            print("Impor FBX berhasil lewat:", name, "-", n)
            return
        except Exception as e:
            errs.append(name + ": " + str(e).strip().splitlines()[-1][:160])
    raise SystemExit("Impor FBX gagal: " + " | ".join(errs))


def link(o):
    scene.collection.objects.link(o)
    return o


def fcurves_of(action):
    # Blender 4.3 ke bawah: action.fcurves. Blender 4.4+/5.0: layers -> strips -> channelbags.
    if hasattr(action, "fcurves"):
        return list(action.fcurves)
    out = []
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def mat_pbr(name, color, rough=0.6, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def mat_emit(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs["Emission"], out.inputs["Surface"])
    return m, e


def prim(kind, mat, loc=(0, 0, 0), scale=(1, 1, 1), smooth=True, **kw):
    if kind == 'sphere':
        bpy.ops.mesh.primitive_uv_sphere_add(location=loc, **kw)
    elif kind == 'cyl':
        bpy.ops.mesh.primitive_cylinder_add(location=loc, **kw)
    else:
        bpy.ops.mesh.primitive_cone_add(location=loc, **kw)
    o = bpy.context.object
    o.scale = scale
    o.data.materials.append(mat)
    if smooth:
        bpy.ops.object.shade_smooth()
    return o


def gz(x, y):
    return -(x * x + y * y) / 120.0


def kloc(o, f, v):
    o.location = v
    o.keyframe_insert("location", frame=f)


def linear(*objs):
    for o in objs:
        ad = o.animation_data
        if ad and ad.action:
            for fc in fcurves_of(ad.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'


# ---------- pengaturan render ----------
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = END
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.environ["FRAMES_DIR"] + "/"
scene.render.engine = 'CYCLES'
cy = scene.cycles
cy.device = 'CPU'
cy.samples = 16
cy.use_adaptive_sampling = True
cy.max_bounces = 4
try:
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
scene.render.use_persistent_data = True

# ---------- langit ----------
w = bpy.data.worlds.new("Langit")
scene.world = w
w.use_nodes = True
nt = w.node_tree
bg = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
ramp.color_ramp.elements[0].position = 0.0
ramp.color_ramp.elements[0].color = (0.16, 0.08, 0.22, 1)
ramp.color_ramp.elements[1].position = 0.75
ramp.color_ramp.elements[1].color = (0.01, 0.02, 0.09, 1)
bg.inputs["Strength"].default_value = 0.6

# ---------- lingkungan ----------
grass = mat_pbr("Rumput", (0.07, 0.22, 0.14), 0.9)
prim('sphere', grass, loc=(0, 0, -60), radius=60, segments=96, ring_count=48)
moon, _ = mat_emit("Bulan", (1, 0.93, 0.75), 4)
prim('sphere', moon, loc=(-14, 70, 30), radius=5, segments=32, ring_count=16)

star_small, _ = mat_emit("BintangKecil", (1, 1, 0.9), 4)
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.15, subdivisions=1, location=(0, 0, -500))
base = bpy.context.object
base.data.materials.append(star_small)
star_mesh = base.data
bpy.data.objects.remove(base)
for i in range(220):
    x = random.uniform(-70, 70)
    y = random.uniform(45, 95)
    z = random.uniform(10, 75)
    o = bpy.data.objects.new("s%d" % i, star_mesh)
    o.location = (x, y, z)
    s = (math.sqrt(x * x + y * y + z * z) / 50) * random.uniform(0.5, 1.4)
    o.scale = (s, s, s)
    link(o)

dark = mat_pbr("Pohon", (0.03, 0.12, 0.09), 0.9)
trunk = mat_pbr("Batang", (0.12, 0.07, 0.05), 0.9)
for i in range(16):
    x = random.uniform(-14, 12)
    y = random.uniform(3.5, 12)
    s = random.uniform(0.8, 1.6)
    z = gz(x, y)
    prim('cyl', trunk, loc=(x, y, z + 0.3 * s), scale=(s, s, s), smooth=False, radius=0.12, depth=0.6, vertices=6)
    prim('cone', dark, loc=(x, y, z + 1.2 * s), scale=(s, s, s), smooth=False, radius1=0.7, depth=1.6, vertices=7)
    prim('cone', dark, loc=(x, y, z + 1.9 * s), scale=(s, s, s), smooth=False, radius1=0.5, depth=1.3, vertices=7)

# ---------- cahaya ----------
moonlight = bpy.data.lights.new("CahayaBulan", 'SUN')
moonlight.energy = 2.5
moonlight.color = (0.55, 0.65, 1.0)
mo = link(bpy.data.objects.new("CahayaBulan", moonlight))
mo.rotation_euler = (math.radians(-55), 0, math.radians(-35))
fill = bpy.data.lights.new("Isi", 'SUN')
fill.energy = 0.6
fill.color = (0.35, 0.45, 0.9)
fo = link(bpy.data.objects.new("Isi", fill))
fo.rotation_euler = (math.radians(60), 0, math.radians(20))

# ---------- karakter Ty ----------
before = set(bpy.data.objects)
import_fbx(find("Ty.fbx"))
new = [o for o in bpy.data.objects if o not in before]
bpy.context.view_layer.update()
arm = next(o for o in new if o.type == 'ARMATURE')
meshes = [o for o in new if o.type == 'MESH']
zs = []
for m in meshes:
    for c in m.bound_box:
        zs.append((m.matrix_world @ mathutils.Vector(c)).z)
zmin, zmax = min(zs), max(zs)
factor = TY_HEIGHT / max(zmax - zmin, 0.001)
arm.location.z -= zmin
print("Tinggi Ty (asli):", zmax - zmin, "faktor:", factor)

root = link(bpy.data.objects.new("Ty", None))
root.scale = (factor, factor, factor)
root.rotation_euler = (0, 0, math.radians(FACE_DEG))
arm.parent = root
for m in meshes:
    if m.parent is None:
        m.parent = root


def flatten_root(action):
    cands = [fc for fc in fcurves_of(action) if "Hips" in fc.data_path and fc.data_path.endswith(".location")]
    if len(cands) < 3:
        return
    means = [sum(k.co[1] for k in fc.keyframe_points) / max(1, len(fc.keyframe_points)) for fc in cands]
    keep = max(range(len(cands)), key=lambda i: abs(means[i]))
    for i, fc in enumerate(cands):
        if i == keep:
            continue
        v = fc.keyframe_points[0].co[1]
        for k in fc.keyframe_points:
            k.co[1] = v
            k.handle_left[1] = v
            k.handle_right[1] = v
        fc.update()


def load_action(fname, tag):
    b = set(bpy.data.objects)
    import_fbx(find(fname))
    added = [o for o in bpy.data.objects if o not in b]
    act = None
    for o in added:
        if o.type == 'ARMATURE' and o.animation_data and o.animation_data.action:
            act = o.animation_data.action
    if act is None:
        raise SystemExit("Tidak ada animasi di " + fname)
    act.name = tag
    act.use_fake_user = True
    flatten_root(act)
    for o in added:
        bpy.data.objects.remove(o, do_unlink=True)
    print("Animasi dimuat:", fname, tuple(act.frame_range))
    return act


a_idle = load_action("idle.fbx", "idle")
a_walk = load_action("walking.fbx", "walking")
a_jump = load_action("jump.fbx", "jump")

# FBX bisa mengubah pengaturan adegan, kembalikan
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = END

arm.animation_data_clear()
ad = arm.animation_data_create()


def add_strip(action, start, until=None, blend=8):
    tr = ad.nla_tracks.new()
    st = tr.strips.new(action.name, int(start), action)
    if hasattr(st, "action_slot") and st.action_slot is None and hasattr(action, "slots") and len(action.slots):
        st.action_slot = action.slots[0]
    st.scale = SPEED
    st.blend_type = 'REPLACE'
    st.use_auto_blend = False
    if start > 1:
        st.blend_in = blend
    if until:
        length = st.frame_end - st.frame_start
        st.repeat = max(1.0, (until - start) / length + 1.0)
    return st


add_strip(a_idle, 1, END)
add_strip(a_walk, 240, 500)
add_strip(a_idle, 480, END)
add_strip(a_jump, 600)

# gerak Ty di tanah
kloc(root, 1, (-8, 0, gz(-8, 0)))
kloc(root, 240, (-8, 0, gz(-8, 0)))
for f in range(264, 481, 24):
    x = -8 + 12.6 * (f - 240) / 240.0
    kloc(root, f, (x, 0, gz(x, 0)))
kloc(root, END, (4.6, 0, gz(4.6, 0)))
linear(root)

# ---------- bintang ----------
star_m, star_e = mat_emit("Bintang", (1, 0.85, 0.3), 10)
star = prim('sphere', star_m, loc=(0, 0, 0), radius=0.2, segments=24, ring_count=12)
sl = bpy.data.lights.new("CahayaBintang", 'POINT')
sl.color = (1, 0.85, 0.4)
sl.shadow_soft_size = 0.3
slo = link(bpy.data.objects.new("CahayaBintang", sl))
slo.parent = star

for f, p in [(1, (-22, 45, 40)), (144, (-22, 45, 40)), (192, (-8, 22.5, 20)), (240, (6, 0, -0.1)),
             (480, (6, 0, -0.1)), (540, (6, 0, 0.3)), (600, (5.35, 0, 1.15)), (624, (5.35, 0, 1.15)),
             (END, (6, 10, 30))]:
    kloc(star, f, p)
for f, s in [(1, 1.0), (624, 1.0), (END, 0.5)]:
    star.scale = (s, s, s)
    star.keyframe_insert("scale", frame=f)
linear(star)
for f, e in [(1, 0), (144, 100), (240, 150), (480, 300), (540, 600), (600, 900), (END, 150)]:
    sl.energy = e
    sl.keyframe_insert("energy", frame=f)
for f, e in [(1, 10), (540, 10), (600, 20), (END, 6)]:
    star_e.inputs["Strength"].default_value = e
    star_e.inputs["Strength"].keyframe_insert("default_value", frame=f)

# ---------- kamera ----------
cd = bpy.data.cameras.new("Kamera")
cd.lens = 32
cam = link(bpy.data.objects.new("Kamera", cd))
scene.camera = cam
tgt = link(bpy.data.objects.new("Target", None))
c = cam.constraints.new('TRACK_TO')
c.target = tgt
c.track_axis = 'TRACK_NEGATIVE_Z'
c.up_axis = 'UP_Y'
cd.dof.use_dof = True
cd.dof.focus_object = tgt
cd.dof.aperture_fstop = 2.8

shots = [
    (1, (-3, -7, 1.4), (-7.5, 0, 1.1)),
    (144, (-5, -5.5, 1.3), (-7.8, 0, 1.2)),
    (192, (-5.5, -5, 1.2), (-8, 22.5, 20)),
    (240, (-5.5, -5, 1.2), (6, 0, -0.1)),
    (252, (-5.2, -5, 1.2), (-6.2, 0, 1.0)),
]
for f in range(276, 481, 24):
    rx = -8 + 12.6 * (f - 240) / 240.0
    shots.append((f, (rx + 2.2, -5, 1.2), (rx + 1.2, 0, 1.0)))
shots += [
    (540, (6.2, -3.4, 1.2), (5.6, 0, 1.1)),
    (600, (6.2, -3.4, 1.2), (5.4, 0, 1.2)),
    (END, (5.4, -4.2, 1.0), (6, 10, 26)),
]
for f, cp, tp in shots:
    kloc(cam, f, cp)
    kloc(tgt, f, tp)
linear(cam, tgt)

# ---------- render ----------
try:
    scene.view_settings.view_transform = 'AgX'
except Exception:
    pass
bpy.ops.render.render(animation=True)
