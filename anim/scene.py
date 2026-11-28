# engine: blender
# Robot biru dikejar robot merah di gang malam (30 detik = 720 frame pada 24 fps).
# FRAME_END dibuat kecil dulu untuk uji cepat. Ganti 48 menjadi 720 untuk versi penuh.
import bpy
import math
import os

FRAME_END = int(os.environ.get("FRAME_END", 48))
FRAMES_DIR = os.environ.get("FRAMES_DIR", "frames")
PANJANG = 120   # panjang jalan dan dinding
PUSAT_Y = -15   # titik tengahnya, supaya jalan membentang melewati seluruh aksi

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 16
scene.cycles.use_denoising = False  # Blender dari apt tidak punya denoiser
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = FRAME_END


def bahan(nama, warna, kasar=0.5, cahaya=0.0):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    n = m.node_tree.nodes["Principled BSDF"]
    n.inputs["Base Color"].default_value = (*warna, 1)
    n.inputs["Roughness"].default_value = kasar
    if cahaya > 0:
        for nama_input in ("Emission Color", "Emission"):
            if nama_input in n.inputs:
                n.inputs[nama_input].default_value = (*warna, 1)
                break
        if "Emission Strength" in n.inputs:
            n.inputs["Emission Strength"].default_value = cahaya
    return m


def lurus(obj, indeks=(0, 1)):
    """Gerak maju dibuat konstan (bukan melambat di tiap keyframe)."""
    try:
        for fc in obj.animation_data.action.fcurves:
            if fc.data_path == "location" and fc.array_index in indeks:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
    except Exception:
        pass  # versi Blender lain: pakai interpolasi bawaan


# Langit malam
world = bpy.data.worlds.new("Langit Malam")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.015, 0.025, 0.08, 1)
bg.inputs[1].default_value = 0.5

# Jalan
bpy.ops.mesh.primitive_plane_add(size=PANJANG, location=(0, PUSAT_Y, 0))
jalan = bpy.context.object
jalan.name = "Jalan Kota"
jalan.data.materials.append(bahan("Aspal Gelap", (0.025, 0.035, 0.07), kasar=0.35))

# Dinding gang
dinding_mat = bahan("Dinding Kota", (0.07, 0.09, 0.16))
for x in (-4, 4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, PUSAT_Y, 2.5))
    dinding = bpy.context.object
    dinding.name = "Dinding Gang"
    dinding.scale = (0.3, PANJANG, 5)
    dinding.data.materials.append(dinding_mat)

# Bahan karakter
biru = bahan("Biru Hero", (0.02, 0.18, 0.9))
merah = bahan("Merah Pengejar", (0.8, 0.025, 0.035))
visor_biru = bahan("Visor Biru", (0.1, 0.8, 1.0), cahaya=3)
visor_merah = bahan("Visor Merah", (1.0, 0.2, 0.02), cahaya=3)


def buat_robot(nama, x, y, warna_badan, warna_visor):
    """Robot = satu empty (akar) + badan, kepala, visor sebagai anak.
    Cukup menganimasikan akar, jadi semua bagian ikut bergerak bersama."""
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(x, y, 0))
    akar = bpy.context.object
    akar.name = nama
    bagian = [
        ("Badan", 'bola', (0, 0, 0.75), (0.48, 0.38, 0.75), warna_badan),
        ("Kepala", 'bola', (0, -0.4, 1.1), (0.42, 0.35, 0.4), warna_badan),
        ("Visor", 'kotak', (0, -0.75, 1.15), (0.42, 0.08, 0.12), warna_visor),
    ]
    for label, bentuk, lokal, skala, warna in bagian:
        if bentuk == 'bola':
            bpy.ops.mesh.primitive_uv_sphere_add(
                segments=24, ring_count=16, radius=1, location=lokal)
            bpy.ops.object.shade_smooth()
        else:
            bpy.ops.mesh.primitive_cube_add(size=1, location=lokal)
        obj = bpy.context.object
        obj.name = f"{nama} - {label}"
        obj.scale = skala
        obj.data.materials.append(warna)
        obj.parent = akar
    return akar


hero = buat_robot("Robot Biru", -0.8, 5, biru, visor_biru)
musuh = buat_robot("Robot Merah", 0.8, 10, merah, visor_merah)

# Peti penghalang (robot biru melompatinya sekitar frame 240)
bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.8, -3, 0.55))
peti = bpy.context.object
peti.name = "Peti Penghalang"
peti.scale = (1.4, 1.2, 1.1)
peti.data.materials.append(bahan("Warna Peti", (0.25, 0.12, 0.045)))

# Pipa melintang di atas jalan
bpy.ops.mesh.primitive_cylinder_add(
    vertices=24, radius=0.12, depth=7,
    location=(0, -9, 2.3), rotation=(0, math.radians(90), 0))
pipa = bpy.context.object
pipa.name = "Pipa Penghalang"
pipa.data.materials.append(bahan("Logam Pipa", (0.25, 0.35, 0.45), kasar=0.3))

# Robot biru berlari
for frame, y in [(1, 5), (120, 1), (240, -3), (360, -7),
                 (480, -11), (600, -15), (720, -19)]:
    hero.location = (-0.8, y, 0)
    hero.keyframe_insert("location", frame=frame)

# Lompatan: hanya sumbu Z (index=2). Peti ada di y = -3 (frame 240), tingginya 1,1
# dan robot harus terangkat lebih dari itu selama frame 211-270.
for frame, z in [(195, 0), (212, 1.5), (240, 2.2), (268, 1.5), (285, 0)]:
    hero.location.z = z
    hero.keyframe_insert("location", index=2, frame=frame)
lurus(hero)

# Robot merah mengejar, lalu tersandung dan jatuh ke depan
for frame, y in [(1, 10), (120, 7), (240, 3), (360, -1), (480, -5),
                 (600, -9), (650, -10.2), (720, -10.2)]:
    musuh.location = (0.8, y, 0)
    musuh.keyframe_insert("location", frame=frame)
for frame, z in [(585, 0), (620, 0.17), (650, 0.33), (720, 0.33)]:
    musuh.location.z = z
    musuh.keyframe_insert("location", index=2, frame=frame)
for frame, rot in [(585, 0), (620, 0.6), (650, 1.2), (720, 1.2)]:
    musuh.rotation_euler = (rot, 0, 0)
    musuh.keyframe_insert("rotation_euler", frame=frame)
lurus(musuh)

# Rig kamera: kamera dan lampu ikut bergerak menyusuri gang
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
rig = bpy.context.object
rig.name = "Rig Kamera"
for frame, y in [(1, 0), (180, -4), (360, -8), (540, -12), (720, -16)]:
    rig.location = (0, y, 0)
    rig.keyframe_insert("location", frame=frame)
lurus(rig)

bpy.ops.object.camera_add(location=(0, -12, 5), rotation=(math.radians(76), 0, 0))
kamera = bpy.context.object
kamera.name = "Kamera Aksi"
kamera.data.lens = 42
kamera.parent = rig
scene.camera = kamera

# Pencahayaan (posisi relatif terhadap rig)
bpy.ops.object.light_add(type='AREA', location=(0, 9, 8))
lampu = bpy.context.object
lampu.data.energy = 1800
lampu.data.shape = 'DISK'
lampu.data.size = 8
lampu.parent = rig

bpy.ops.object.light_add(type='AREA', location=(-3, 14, 4))
lampu_biru = bpy.context.object
lampu_biru.data.energy = 900
lampu_biru.data.color = (0.05, 0.2, 1)
lampu_biru.data.size = 5
lampu_biru.parent = rig

bpy.ops.object.light_add(type='AREA', location=(3, 17, 5))
lampu_merah = bpy.context.object
lampu_merah.data.energy = 1000
lampu_merah.data.color = (1, 0.08, 0.025)
lampu_merah.data.size = 5
lampu_merah.parent = rig

# Keluaran: frame PNG ke FRAMES_DIR (blender.sh yang merangkainya jadi MP4)
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = FRAMES_DIR + "/"
bpy.ops.render.render(animation=True)
