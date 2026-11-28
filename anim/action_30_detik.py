# engine: blender
import bpy
import math
import os

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 720

world = bpy.data.worlds.new("Langit Malam")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.015, 0.025, 0.08, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.5

# Material jalan
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
jalan = bpy.context.object
jalan.name = "Jalan Kota"
m1 = bpy.data.materials.new("Aspal Gelap")
m1.use_nodes = True
m1.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.025, 0.035, 0.07, 1)
m1.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
jalan.data.materials.append(m1)

# Dinding gang
dinding_mat = bpy.data.materials.new("Dinding Kota")
dinding_mat.diffuse_color = (0.07, 0.09, 0.16, 1)
for x in [-4, 4]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, 2.5))
    dinding = bpy.context.object
    dinding.name = "Dinding Gang"
    dinding.scale = (0.3, 30, 5)
    dinding.data.materials.append(dinding_mat)

# Material karakter
biru = bpy.data.materials.new("Biru Hero")
biru.diffuse_color = (0.02, 0.18, 0.9, 1)
merah = bpy.data.materials.new("Merah Pengejar")
merah.diffuse_color = (0.8, 0.025, 0.035, 1)
visor_biru = bpy.data.materials.new("Visor Biru")
visor_biru.diffuse_color = (0.1, 0.8, 1, 1)
visor_merah = bpy.data.materials.new("Visor Merah")
visor_merah.diffuse_color = (1, 0.2, 0.02, 1)

# Karakter utama
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1, location=(-0.8, 5, 1))
hero = bpy.context.object
hero.name = "Robot Biru"
hero.scale = (0.48, 0.38, 0.75)
hero.data.materials.append(biru)

bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1, location=(-0.8, 4.6, 1.35))
kepala_hero = bpy.context.object
kepala_hero.name = "Kepala Robot Biru"
kepala_hero.scale = (0.42, 0.35, 0.4)
kepala_hero.data.materials.append(biru)

bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.8, 4.25, 1.4))
mata_hero = bpy.context.object
mata_hero.name = "Visor Robot Biru"
mata_hero.scale = (0.42, 0.08, 0.12)
mata_hero.data.materials.append(visor_biru)

# Karakter pengejar
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1, location=(0.8, 10, 1))
enemy = bpy.context.object
enemy.name = "Robot Merah"
enemy.scale = (0.48, 0.38, 0.75)
enemy.data.materials.append(merah)

bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1, location=(0.8, 9.6, 1.35))
kepala_enemy = bpy.context.object
kepala_enemy.name = "Kepala Robot Merah"
kepala_enemy.scale = (0.42, 0.35, 0.4)
kepala_enemy.data.materials.append(merah)

bpy.ops.mesh.primitive_cube_add(size=1, location=(0.8, 9.25, 1.4))
mata_enemy = bpy.context.object
mata_enemy.name = "Visor Robot Merah"
mata_enemy.scale = (0.42, 0.08, 0.12)
mata_enemy.data.materials.append(visor_merah)

# Obstacle peti
bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.8, -3, 0.55))
peti = bpy.context.object
peti.name = "Peti Penghalang"
peti.scale = (1.4, 1.2, 1.1)
peti_mat = bpy.data.materials.new("Warna Peti")
peti_mat.diffuse_color = (0.25, 0.12, 0.045, 1)
peti.data.materials.append(peti_mat)

# Pipa di atas jalan
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.12, depth=7,
                                    location=(0, -9, 2.3),
                                    rotation=(0, math.radians(90), 0))
pipa = bpy.context.object
pipa.name = "Pipa Penghalang"
pipa_mat = bpy.data.materials.new("Logam Pipa")
pipa_mat.diffuse_color = (0.25, 0.35, 0.45, 1)
pipa.data.materials.append(pipa_mat)

# Animasi lari robot biru
for frame, y in [(1, 5), (120, 1), (240, -3), (360, -7),
                 (480, -11), (600, -15), (720, -19)]:
    hero.location = (-0.8, y, 1)
    hero.keyframe_insert("location", frame=frame)
    kepala_hero.location = (-0.8, y - 0.4, 1.35)
    kepala_hero.keyframe_insert("location", frame=frame)
    mata_hero.location = (-0.8, y - 0.75, 1.4)
    mata_hero.keyframe_insert("location", frame=frame)

# Animasi lompatan melewati peti
for frame, z in [(105, 1), (125, 2), (145, 3), (165, 2), (185, 1)]:
    hero.location.z = z
    hero.keyframe_insert("location", frame=frame)
    kepala_hero.location.z = z + 0.35
    kepala_hero.keyframe_insert("location", frame=frame)
    mata_hero.location.z = z + 0.4
    mata_hero.keyframe_insert("location", frame=frame)

# Robot merah mengejar
for frame, y in [(1, 10), (120, 7), (240, 3), (360, -1),
                 (480, -5), (600, -9), (720, -12)]:
    enemy.location = (0.8, y, 1)
    enemy.keyframe_insert("location", frame=frame)
    kepala_enemy.location = (0.8, y - 0.4, 1.35)
    kepala_enemy.keyframe_insert("location", frame=frame)
    mata_enemy.location = (0.8, y - 0.75, 1.4)
    mata_enemy.keyframe_insert("location", frame=frame)

# Robot merah tersandung dan jatuh di akhir
for frame, z, rot in [(590, 1, 0), (630, 0.7, 0.5),
                      (665, 0.45, 1.3), (720, 0.45, 1.3)]:
    enemy.location.z = z
    enemy.rotation_euler.y = rot
    enemy.keyframe_insert("location", frame=frame)
    enemy.keyframe_insert("rotation_euler", frame=frame)

# Kamera mengikuti aksi
bpy.ops.object.camera_add(location=(0, -12, 5))
kamera = bpy.context.object
kamera.name = "Kamera Aksi"
kamera.data.lens = 42
kamera.rotation_euler = (math.radians(76), 0, 0)
scene.camera = kamera

for frame, y in [(1, -12), (180, -16), (360, -20),
                 (540, -24), (720, -28)]:
    kamera.location.y = y
    kamera.keyframe_insert("location", frame=frame)

# Pencahayaan
bpy.ops.object.light_add(type='AREA', location=(0, -3, 8))
lampu = bpy.context.object
lampu.data.energy = 1800
lampu.data.shape = 'DISK'
lampu.data.size = 8

bpy.ops.object.light_add(type='AREA', location=(-3, 2, 4))
lampu_biru = bpy.context.object
lampu_biru.data.energy = 900
lampu_biru.data.color = (0.05, 0.2, 1)
lampu_biru.data.size = 5

bpy.ops.object.light_add(type='AREA', location=(3, 5, 5))
lampu_merah = bpy.context.object
lampu_merah.data.energy = 1000
lampu_merah.data.color = (1, 0.08, 0.025)
lampu_merah.data.size = 5

# Pengaturan output video
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.filepath = os.path.join(os.path.expanduser("~"), "action_30_detik.mp4")

scene.frame_set(1)
bpy.ops.render.render(animation=True)
