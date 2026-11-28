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
scene.frame_end = 48

world = bpy.data.worlds.new("Langit")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.4, 0.75, 1, 1)

bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
tanah = bpy.context.object
m1 = bpy.data.materials.new("Tanah")
m1.use_nodes = True
m1.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.2, 0.8, 0.3, 1)
tanah.data.materials.append(m1)

bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 4))
bola = bpy.context.object
m2 = bpy.data.materials.new("Bola")
m2.use_nodes = True
m2.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, 0.8, 0, 1)
bola.data.materials.append(m2)
for frame, z in [(1, 4), (12, 1), (24, 4), (36, 1), (48, 4)]:
    bola.location = (0, 0, z)
    bola.keyframe_insert("location", frame=frame)

bpy.ops.object.camera_add(location=(0, -12, 3), rotation=(math.radians(82), 0, 0))
scene.camera = bpy.context.object

bpy.ops.object.light_add(type='SUN', location=(3, -3, 8), rotation=(math.radians(50), 0, math.radians(30)))
bpy.context.object.data.energy = 3

scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.environ["FRAMES_DIR"] + "/"
bpy.ops.render.render(animation=True)
