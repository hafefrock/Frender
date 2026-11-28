# engine: blender
import bpy
import math
import os

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 16
scene.cycles.use_denoising = False
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 720

world = bpy.data.worlds.new("Langit Malam")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.015, 0.025, 0.08, 1)

# Environment
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
tanah = bpy.context.object
tanah.name = "Jalan Kota"

m1 = bpy.data.materials.new("Aspal")
m1.diffuse_color = (0.04, 0.05, 0.09, 1)
tanah.data.materials.append(m1)

# Hero character
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 1))
hero = bpy.context.object
hero.name = "Robot Biru"
hero.scale = (0.5, 0.4, 0.8)

m2 = bpy.data.materials.new("Biru")
m2.diffuse_color = (0.02, 0.15, 1, 1)
hero.data.materials.append(m2)

# Chaser character
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 5, 1))
enemy = bpy.context.object
enemy.name = "Robot Merah"
enemy.scale = (0.5, 0.4, 0.8)

m3 = bpy.data.materials.new("Merah")
m3.diffuse_color = (1, 0.02, 0.03, 1)
enemy.data.materials.append(m3)

# Obstacle
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -5, 0.5))
obstacle = bpy.context.object
obstacle.scale = (2, 1, 1)

# Hero running animation
for frame, y in [(1, 0), (120, -4), (240, -8),
                 (360, -12), (480, -16),
                 (600, -20), (720, -24)]:
    hero.location = (0, y, 1)
    hero.keyframe_insert("location", frame=frame)

# Hero jumping
for frame, z in [(120, 1), (150, 3), (180, 1)]:
    hero.location.z = z
    hero.keyframe_insert("location", frame=frame)

# Enemy chase animation
for frame, y in [(1, 5), (120, 1), (240, -3),
                 (360, -7), (480, -11),
                 (600, -15), (720, -19)]:
    enemy.location = (0, y, 1)
    enemy.keyframe_insert("location", frame=frame)

# Enemy crash
for frame, rotation in [(600, 0), (650, 1.5), (680, 2.5), (720, 2.5)]:
    enemy.rotation_euler.y = rotation
    enemy.keyframe_insert("rotation_euler", frame=frame)

# Camera
bpy.ops.object.camera_add(location=(0, -12, 5))
camera = bpy.context.object
camera.rotation_euler = (math.radians(75), 0, 0)
scene.camera = camera

# Camera movement
for frame, y in [(1, -12), (180, -16),
                 (360, -20), (540, -24),
                 (720, -28)]:
    camera.location.y = y
    camera.keyframe_insert("location", frame=frame)

# Lighting
bpy.ops.object.light_add(type='AREA', location=(0, -3, 8))
light = bpy.context.object
light.data.energy = 1500
light.data.shape = 'DISK'
light.data.size = 8

# Rendering
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.filepath = os.path.join(os.path.expanduser("~"), "action_30_seconds.mp4")

scene.frame_set(1)
bpy.ops.render.render(animation=True)
        mod.segments = 2
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return apply_mat(obj, mat)

def sphere(name, location, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.shade_smooth()
    return apply_mat(obj, mat)

def cylinder(name, location, radius, depth, mat, vertices=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    mod = obj.modifiers.new("Soft edges", "BEVEL")
    mod.width = min(radius * 0.15, 0.04)
    mod.segments = 2
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return apply_mat(obj, mat)

def animate(obj, frame, location=None, scale=None, rotation=None):
    if location is not None:
        obj.location = location
        obj.keyframe_insert(data_path="location", frame=frame)
    if scale is not None:
        obj.scale = scale
        obj.keyframe_insert(data_path="scale", frame=frame)
    if rotation is not None:
        obj.rotation_euler = rotation
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)

def point_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

# ---------- Palette ----------
ground = material("Rain-dark rooftop", (0.018, 0.035, 0.075), 0.35, 0.28)
tower = material("Blue-black buildings", (0.025, 0.055, 0.12), 0.35, 0.42)
robot_white = material("Robot ceramic shell", (0.62, 0.76, 0.88), 0.45, 0.25)
robot_dark = material("Robot joints", (0.012, 0.025, 0.045), 0.55, 0.3)
cyan = material("Cyan neon", (0.01, 0.3, 0.5), 0.1, 0.25, (0.01, 0.55, 1.0), 3.0)
gold = material("Golden light", (0.8, 0.28, 0.025), 0.05, 0.25, (1.0, 0.24, 0.015), 4.0)
leaf_green = material("Emerald leaves", (0.025, 0.22, 0.08), 0.0, 0.4, (0.02, 0.12, 0.025), 0.5)
petal = material("Amber flower petals", (1.0, 0.35, 0.035), 0.0, 0.3, (1.0, 0.18, 0.01), 2.5)

# ---------- Rooftop and skyline ----------
bevel_cube("Rooftop", (0, 0, -0.2), (12, 16, 0.4), ground, 0.12)

for x in (-5.7, 5.7):
    bevel_cube("Neon roof edge", (x, 0, 0.025), (0.045, 15, 0.035), cyan, 0.01)

# Tall background buildings create a futuristic city silhouette.
for i in range(13):
    x = -8.5 + i * 1.42
    h = 3.0 + (i * 7 % 5) * 0.75
    y = 5.5 + (i % 3) * 0.8
    bevel_cube("City tower %02d" % i, (x, y, h / 2), (1.0, 1.0, h), tower, 0.06)
    for row in range(2, int(h * 1.4), 2):
        for dx in (-0.22, 0.18):
            if (i + row) % 3:
                bevel_cube(
                    "Tiny lit window",
                    (x + dx, y - 0.51, row * 0.38),
                    (0.075, 0.025, 0.12),
                    cyan if (i + row) % 4 else gold,
                    0.008,
                )

# ---------- Little robot ----------
# Build as separate objects grouped under an animated empty.
robot = bpy.data.objects.new("ROBOT_ROOT", None)
bpy.context.collection.objects.link(robot)

def robot_part(obj):
    obj.parent = robot
    return obj

robot_part(bevel_cube("Robot torso", (-1.8, -0.5, 1.0), (0.72, 0.55, 0.82), robot_white, 0.15))
robot_part(bevel_cube("Robot head", (-1.8, -0.53, 1.78), (0.9, 0.66, 0.68), robot_white, 0.18))
robot_part(bevel_cube("Face display", (-1.8, -0.19, 1.78), (0.72, 0.035, 0.39), robot_dark, 0.08))
robot_part(sphere("Left eye", (-2.02, -0.15, 1.82), (0.055, 0.035, 0.075), cyan))
robot_part(sphere("Right eye", (-1.58, -0.15, 1.82), (0.055, 0.035, 0.075), cyan))
robot_part(cylinder("Antenna stem", (-1.8, -0.53, 2.18), 0.025, 0.22, robot_dark))
robot_part(sphere("Antenna tip", (-1.8, -0.53, 2.31), (0.07, 0.07, 0.07), gold))

for side in (-1, 1):
    robot_part(bevel_cube("Arm", (-1.8 + side * 0.53, -0.5, 1.12), (0.18, 0.22, 0.58), robot_white, 0.06))
    robot_part(sphere("Hand", (-1.8 + side * 0.53, -0.52, 0.78), (0.13, 0.13, 0.13), robot_dark))
    robot_part(bevel_cube("Leg", (-1.8 + side * 0.22, -0.48, 0.38), (0.2, 0.24, 0.48), robot_dark, 0.05))
    robot_part(bevel_cube("Foot", (-1.8 + side * 0.22, -0.62, 0.13), (0.31, 0.38, 0.16), robot_white, 0.04))

# Robot moves toward the glowing seed and pauses beside it.
for f, x in ((1, 0), (170, 0), (300, 0.85), (720, 0.85)):
    animate(robot, f, location=(x, 0, 0))

# Gentle idle bob on torso
torso = bpy.data.objects.get("Robot torso")
for f, z in ((1, 0.0), (40, 0.045), (80, 0.0), (120, 0.045), (160, 0.0),
             (300, 0.0), (400, 0.025), (500, 0.0), (620, 0.02), (720, 0.0)):
    torso.location.z = 1.0 + z
    torso.keyframe_insert(data_path="location", frame=f)

# ---------- Mysterious seed ----------
seed = sphere("The last light seed", (1.15, -0.55, 0.22), (0.19, 0.19, 0.19), gold)
animate(seed, 1, scale=(0.001, 0.001, 0.001))
animate(seed, 260, scale=(0.001, 0.001, 0.001))
animate(seed, 300, scale=(1, 1, 1))
animate(seed, 430, scale=(0.8, 0.8, 0.8))

# ---------- Flower growth ----------
stem = cylinder("Flower stem", (1.15, -0.55, 0.72), 0.055, 1.05, leaf_green)
animate(stem, 1, scale=(1, 1, 0.001))
animate(stem, 390, scale=(1, 1, 0.001))
animate(stem, 510, scale=(1, 1, 1))

for name, loc, rot in (
    ("Left leaf", (0.82, -0.55, 0.82), (0, -0.5, 0)),
    ("Right leaf", (1.47, -0.55, 1.02), (0, 0.5, 0)),
):
    leaf = sphere(name, loc, (0.34, 0.11, 0.14), leaf_green)
    leaf.rotation_euler = rot
    animate(leaf, 1, scale=(0.001, 0.001, 0.001))
    animate(leaf, 510, scale=(1, 1, 1))

center = sphere("Flower center", (1.15, -0.55, 1.42), (0.14, 0.14, 0.14), gold)
animate(center, 1, scale=(0.001, 0.001, 0.001))
animate(center, 535, scale=(1, 1, 1))

for i in range(6):
    angle = math.tau * i / 6
    p = sphere(
        "Flower petal %d" % i,
        (1.15 + math.cos(angle) * 0.24, -0.55 + math.sin(angle) * 0.24, 1.42),
        (0.2, 0.13, 0.1),
        petal,
    )
    animate(p, 1, scale=(0.001, 0.001, 0.001))
    animate(p, 535, scale=(1, 1, 1))

# Rising glowing motes around the flower
for i in range(12):
    a = i * 2.399
    mote = sphere(
        "Magic mote %02d" % i,
        (1.15 + math.cos(a) * 0.5, -0.55 + math.sin(a) * 0.35, 0.6 + (i % 4) * 0.2),
        (0.035, 0.035, 0.035),
        cyan if i % 3 else gold,
    )
    animate(mote, 1, location=(1.15, -0.55, 0.2), scale=(0.001, 0.001, 0.001))
    animate(mote, 450 + i * 3, location=(1.15, -0.55, 0.2), scale=(0.001, 0.001, 0.001))
    animate(
        mote,
        540 + i * 3,
        location=(1.15 + math.cos(a) * 0.65, -0.55 + math.sin(a) * 0.5, 1.0 + (i % 4) * 0.3),
        scale=(1, 1, 1),
    )
    animate(
        mote,
        680,
        location=(1.15 + math.cos(a) * 0.9, -0.55 + math.sin(a) * 0.7, 2.0),
        scale=(0.001, 0.001, 0.001),
    )

# ---------- Lighting ----------
def area(name, location, energy, color, size, target):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    point_at(obj, target)
    return obj

area("Cool moonlight", (0, -6, 8), 950, (0.28, 0.45, 1.0), 7, (0, 0, 1))
area("Blue city rim", (3, 4, 6), 1200, (0.08, 0.3, 1.0), 5, (0, 0, 1))
area("Warm flower light", (1, -2, 3), 280, (1.0, 0.28, 0.05), 2, (1, -0.5, 0.8))

point_data = bpy.data.lights.new("Flower glow", "POINT")
point_data.energy = 0
point_data.color = (1.0, 0.25, 0.03)
point_data.shadow_soft_size = 1.0
point = bpy.data.objects.new("Flower glow", point_data)
bpy.context.collection.objects.link(point)
point.location = (1.15, -0.55, 1.5)
for f, energy in ((1, 0), (400, 0), (540, 500), (620, 850), (720, 1000)):
    point_data.energy = energy
    point_data.keyframe_insert(data_path="energy", frame=f)

# ---------- Vertical camera ----------
camera_data = bpy.data.cameras.new("Portrait camera")
camera = bpy.data.objects.new("Portrait camera", camera_data)
bpy.context.collection.objects.link(camera)
scene.camera = camera
camera_data.lens = 48
camera.location = (3.4, -12.5, 5.0)
point_at(camera, (0.0, 0.0, 1.2))
camera.keyframe_insert(data_path="location", frame=1)
camera.keyframe_insert(data_path="rotation_euler", frame=1)
camera.location = (2.9, -11.5, 4.6)
point_at(camera, (0.1, 0.0, 1.25))
camera.keyframe_insert(data_path="location", frame=720)
camera.keyframe_insert(data_path="rotation_euler", frame=720)

# ---------- Glow compositor ----------
scene.use_nodes = True
nodes = scene.node_tree.nodes
nodes.clear()
render_layers = nodes.new("CompositorNodeRLayers")
glare = nodes.new("CompositorNodeGlare")
glare.glare_type = "FOG_GLOW"
glare.quality = "MEDIUM"
glare.threshold = 1.2
composite = nodes.new("CompositorNodeComposite")
scene.node_tree.links.new(render_layers.outputs["Image"], glare.inputs["Image"])
scene.node_tree.links.new(glare.outputs["Image"], composite.inputs["Image"])

# Smooth keyframe motion
for obj in scene.objects:
    if obj.animation_data and obj.animation_data.action:
        for fcurve in obj.animation_data.action.fcurves:
            for point in fcurve.keyframe_points:
                point.interpolation = "BEZIER"

# Render all frames to the Frender-provided directory.
scene.frame_set(scene.frame_start)
print("Rendering THE LAST LIGHT to:", scene.render.filepath)
bpy.ops.render.render(animation=True)
print("THE LAST LIGHT render finished.")
