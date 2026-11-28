# engine: blender
# THE THING IN THE WALL — 60-second cinematic 3D horror short
import bpy, math, os
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
# Support both legacy Eevee and Eevee Next (Blender 4.x+).
engine_ids = {item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engine_ids else "BLENDER_EEVEE"
if hasattr(scene, "eevee"):
    eevee = scene.eevee
    if hasattr(eevee, "taa_render_samples"):
        eevee.taa_render_samples = 8
    if hasattr(eevee, "use_gtao"):
        eevee.use_gtao = True
    if hasattr(eevee, "gtao_distance"):
        eevee.gtao_distance = 3
    if hasattr(eevee, "gtao_factor"):
        eevee.gtao_factor = 1.35
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 1440
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.filepath = os.environ["FRAMES_DIR"] + "/"
scene.render.film_transparent = False
view_transforms = {item.name for item in scene.view_settings.bl_rna.properties["view_transform"].enum_items}
scene.view_settings.view_transform = "AgX" if "AgX" in view_transforms else "Filmic"
look_items = {item.name for item in scene.view_settings.bl_rna.properties["look"].enum_items}
if "AgX - Medium High Contrast" in look_items:
    scene.view_settings.look = "AgX - Medium High Contrast"
elif "Medium High Contrast" in look_items:
    scene.view_settings.look = "Medium High Contrast"
scene.display.shading.light = 'STUDIO'
scene.camera = None
scene.world = bpy.data.worlds.new("Night atmosphere")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.009, 0.016, 0.028, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.18

def mat(name, color, rough=0.72, metallic=0.0, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metallic
    if emission:
        bs.inputs["Emission"].default_value = (*emission, 1)
        bs.inputs["Emission Strength"].default_value = strength
    return m

wall = mat("Aged blue plaster", (0.095,0.14,0.17))
wall_dark = mat("Passage darkness", (0.008,0.014,0.02))
floor_mat = mat("Old walnut floor", (0.105,0.055,0.032))
wood = mat("Worn dark timber", (0.16,0.085,0.045))
wood_light = mat("Scratched wood", (0.28,0.16,0.085))
cloth = mat("Daniel olive jacket", (0.12,0.17,0.12))
shirt = mat("Daniel charcoal shirt", (0.025,0.035,0.045))
pants = mat("Dark denim", (0.035,0.055,0.075))
skin = mat("Warm skin", (0.48,0.28,0.19))
hair = mat("Dark brown hair", (0.035,0.022,0.018))
eye = mat("Eyes", (0.012,0.009,0.007), 0.25)
pale = mat("Pale worn skin", (0.31,0.27,0.23))
rag = mat("Old stained shirt", (0.22,0.19,0.15))
black = mat("Deep shadow", (0.002,0.003,0.005))
metal = mat("Aged metal", (0.12,0.15,0.16), 0.36, 0.72)
warm = mat("Warm practical light", (0.9,0.55,0.23), 0.3, 0.0, (1.0,0.36,0.08), 2.5)
cold = mat("Cold moonlight", (0.19,0.34,0.52), 0.4, 0.0, (0.08,0.2,0.38), 0.55)
photo_mat = mat("Old photograph", (0.42,0.32,0.21))

def cube(name, loc, scale, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new("Soft worn edges","BEVEL"); mod.width=bevel; mod.segments=2
        o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return o

def uv(name, loc, scale, material, seg=20, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    if material: o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o

def cyl(name, a, b, radius, material, vertices=12):
    mid=(Vector(a)+Vector(b))/2
    direction=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=direction.length, location=mid)
    o=bpy.context.object; o.name=name; o.rotation_mode='QUATERNION'
    o.rotation_quaternion=direction.to_track_quat('Z','Y')
    if material: o.data.materials.append(material)
    bevel=o.modifiers.new("Rounded edges","BEVEL"); bevel.width=0.035; bevel.segments=2
    o.modifiers.new("Normals","WEIGHTED_NORMAL")
    return o

def area(name, loc, target, color, power, size):
    bpy.ops.object.light_add(type='AREA', location=loc)
    l=bpy.context.object; l.name=name; l.data.energy=power; l.data.shape='DISK'; l.data.size=size; l.data.color=color
    l.rotation_euler=(Vector(target)-l.location).to_track_quat('-Z','Y').to_euler()
    return l

def point(name, loc, color, power, radius):
    bpy.ops.object.light_add(type='POINT', location=loc)
    l=bpy.context.object; l.name=name; l.data.energy=power; l.data.color=color; l.data.shadow_soft_size=radius
    return l

def look(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()

# Main set: one neglected bedroom, with a concealed passage beyond the back wall.
cube("Bedroom floor",(0,0,0),(9,9,0.22),floor_mat,0.06)
cube("Back wall left",(-3.35,4.15,1.65),(2.3,0.28,3.3),wall,0.04)
cube("Back wall right",(1.75,4.15,1.65),(4.9,0.28,3.3),wall,0.04)
cube("Back wall lintel",(-1.6,4.15,3.08),(1.2,0.28,0.45),wall,0.04)
cube("Left wall",(-4.45,0,1.65),(0.25,8.3,3.3),wall,0.04)
cube("Right wall",(4.45,0,1.65),(0.25,8.3,3.3),wall,0.04)
cube("Ceiling",(0,0,3.35),(9,8.8,0.18),wall_dark)
# Passage extends behind the concealed opening.
cube("Passage floor",(-1.75,6.55,0.0),(2.5,5.0,0.18),wood)
cube("Passage left wall",(-3.05,6.6,1.55),(0.15,5.2,3.1),wall_dark)
cube("Passage right wall",(-0.45,6.6,1.55),(0.15,5.2,3.1),wall_dark)
cube("Passage ceiling",(-1.75,6.6,3.05),(2.7,5.2,0.15),wall_dark)
# Secret sliding panel, initially flush with the wall; it moves aside at the reveal.
panel=cube("Concealed wall panel",(-1.75,3.98,1.52),(1.55,0.12,2.9),wood,0.035)
panel.location.x=-1.75
panel.keyframe_insert("location",frame=1)
panel.location.x=-1.75; panel.keyframe_insert("location",frame=480)
panel.location.x=-3.05; panel.keyframe_insert("location",frame=650)
panel.keyframe_insert("location",frame=1440)
# Wardrobe and bedroom props.
wardrobe=cube("Tall wardrobe",(-3.25,2.45,1.32),(1.25,1.15,2.55),wood,0.06)
for z in (0.75,1.55,2.3):
    cube("Wardrobe inset",(-3.25,1.86,z),(0.9,0.035,0.58),wood_light,0.025)
for z in (0.75,1.55,2.3):
    uv("Brass wardrobe knob",(-2.91,1.82,z),(0.045,0.035,0.045),metal,12,8)
bed=cube("Unmade bed frame",(2.4,2.15,0.42),(2.2,2.8,0.48),wood,0.08)
cube("Old mattress",(2.4,2.1,0.72),(2.08,2.55,0.25),mat("Dusty linen",(0.28,0.27,0.23)),0.08)
cube("Rumpled blanket",(2.4,1.8,0.89),(2.0,1.5,0.16),mat("Faded blanket",(0.11,0.16,0.19)),0.12)
cube("Bedside table",(3.75,1.9,0.55),(0.75,0.72,1.0),wood,0.05)
cube("Small lamp base",(3.75,1.9,1.12),(0.28,0.28,0.12),metal,0.03)
uv("Lamp shade",(3.75,1.9,1.35),(0.27,0.27,0.24),warm)
point("Weak bedside lamp",(3.75,1.65,1.5),(1.0,0.53,0.27),38,0.5)
# A small framed photo on the table.
cube("Photo frame",(3.45,1.48,1.18),(0.36,0.045,0.48),wood_light,0.025)
cube("Photograph",(3.45,1.45,1.18),(0.29,0.018,0.40),photo_mat,0.008)
# Wall scratches and old damp marks.
for i in range(9):
    x=-0.3+(i%3)*0.18; z=0.8+(i//3)*0.22
    cyl("Fine wall scratch",(x,3.99,z),(x+0.06,3.99,z+0.13),0.009,wood_light,6)

# Daniel character: deliberately stylized realistic proportions, same outfit throughout.
def make_daniel():
    x,y=0.65,1.05
    # legs and boots
    for side in (-1,1):
        sx=x+side*0.19
        cyl("Daniel denim leg",(sx,y,0.23),(sx+side*0.025,y,0.92),0.115,pants)
        cube("Daniel boot",(sx,y-0.12,0.12),(0.26,0.43,0.19),black,0.045)
    # torso, neck, head
    torso=cube("Daniel olive jacket",(x,y,1.25),(0.78,0.42,0.88),cloth,0.16)
    cube("Dark shirt",(x,y-0.225,1.28),(0.31,0.035,0.65),shirt,0.04)
    cyl("Daniel neck",(x,y,1.72),(x,y,1.9),0.13,skin)
    head=uv("Daniel head",(x,y-0.02,2.08),(0.29,0.27,0.38),skin,24,16)
    # hair cap and fringe
    uv("Daniel hair",(x,y+0.015,2.31),(0.31,0.28,0.22),hair,24,12)
    for i in range(5):
        uv("Messy hair lock",(x-0.19+i*0.09,y-0.245,2.28+(i%2)*0.05),(0.08,0.09,0.16),hair,12,8)
    # eyes on the front (-Y)
    for side in (-1,1):
        uv("Daniel eye",(x+side*0.105,y-0.267,2.12),(0.035,0.018,0.025),eye,12,8)
        cyl("Daniel brow",(x+side*0.06,y-0.27,2.19),(x+side*0.15,y-0.26,2.2),0.018,hair,8)
    # arms angled down, flashlight in right hand
    for side in (-1,1):
        shoulder=(x+side*0.43,y,1.52)
        elbow=(x+side*0.53,y-0.03,1.12)
        hand=(x+side*0.55,y-0.09,0.95)
        cyl("Jacket sleeve",shoulder,elbow,0.12,cloth)
        cyl("Daniel hand",elbow,hand,0.075,skin)
    flashlight=cyl("Flashlight",(x+0.55,y-0.11,0.92),(x+0.55,y-0.33,0.92),0.055,metal,16)
    point("Flashlight glow",(x+0.55,y-0.58,0.92),(0.72,0.84,1.0),95,0.35)
    # tiny jacket seams
    cube("Jacket pocket",(x-0.21,y-0.218,1.36),(0.18,0.025,0.19),wood,0.015)
    return head

daniel_head=make_daniel()

# The missing former resident: thin, still, partly swallowed by the passage darkness.
ghost_x,ghost_y=-1.75,7.7
for side in (-1,1):
    gx=ghost_x+side*0.13
    cyl("Hidden man's trouser leg",(gx,ghost_y,0.18),(gx,ghost_y,0.85),0.075,black)
    uv("Bare foot",(gx,ghost_y-0.08,0.1),(0.09,0.16,0.055),pale,12,8)
cube("Hidden man's old shirt",(ghost_x,ghost_y,1.18),(0.48,0.3,0.72),rag,0.1)
cyl("Hidden man's neck",(ghost_x,ghost_y,1.52),(ghost_x,ghost_y,1.67),0.09,pale)
uv("Hidden man's face",(ghost_x,ghost_y-0.03,1.86),(0.21,0.2,0.29),pale,20,12)
uv("Long dark hair",(ghost_x,ghost_y+0.015,2.08),(0.24,0.22,0.22),hair,20,12)
for side in (-1,1):
    uv("Hidden man's eye",(ghost_x+side*0.075,ghost_y-0.22,1.9),(0.024,0.014,0.018),warm,10,6)
    cyl("Hidden man's arm",(ghost_x+side*0.22,ghost_y,1.42),(ghost_x+side*0.29,ghost_y-0.04,0.92),0.065,rag)
# Thin slit and eye glints at the end of the corridor.
cube("Dark viewing slit",(-1.75,4.26,1.85),(0.19,0.025,0.11),black)
for side in (-1,1):
    uv("Watching eye glint",(-1.75+side*0.045,4.235,1.86),(0.018,0.012,0.012),warm,10,6)

# Practical lighting: cold moon through a side window, warm lamp, narrow corridor light.
area("Moonlight key",(-3.8,-1.5,4.8),(0.5,1.0,1.0),(0.36,0.52,0.72),520,4.0)
area("Soft interior fill",(2.8,-3.0,3.0),(0.0,1.5,1.2),(0.30,0.42,0.56),170,3.5)
area("Passage rim",(-1.8,8.8,2.7),(-1.8,5.0,1.4),(0.22,0.31,0.42),65,1.0)
area("Daniel edge light",(1.5,2.7,3.1),(0.5,1.0,1.5),(0.48,0.60,0.74),90,2.0)
# A narrow shaft of dusty light from the hallway.
point("Corridor pin light",(-1.8,5.4,2.4),(0.26,0.36,0.48),24,0.3)

# Camera: deliberate cinematic cuts and slow dolly moves, 24fps.
bpy.ops.object.camera_add(location=(0,-8.8,3.0))
cam=bpy.context.object; cam.name="Cinematic camera"; cam.data.lens=42; scene.camera=cam
cam.data.dof.use_dof=True
cam.data.dof.aperture_fstop=3.2
cam.data.dof.focus_object=daniel_head

def camera_key(frame, loc, target, lens):
    cam.location=loc; look(cam,target); cam.data.lens=lens
    cam.keyframe_insert("location",frame=frame)
    cam.keyframe_insert("rotation_euler",frame=frame)
    cam.data.keyframe_insert("lens",frame=frame)

# 0-10s: slow establishing move through the neglected bedroom.
camera_key(1,(0.2,-8.8,3.0),(0.0,1.5,1.35),38)
camera_key(240,(0.0,-6.8,2.7),(0.0,1.7,1.45),43)
# 10-20s: push toward Daniel as the knocking begins.
camera_key(241,(1.5,-5.6,2.45),(0.45,1.5,1.65),52)
camera_key(480,(0.9,-4.2,2.25),(0.1,3.7,1.65),58)
# 20-32s: wardrobe and hidden panel reveal.
camera_key(481,(1.0,-4.0,2.3),(-1.7,3.9,1.45),48)
camera_key(768,(-0.2,-2.4,2.1),(-1.75,5.9,1.5),38)
# 32-45s: creep into the narrow passage, keep the silhouette half-hidden.
camera_key(769,(-0.1,-1.8,2.05),(-1.75,6.7,1.7),36)
camera_key(1080,(-0.9,2.0,1.9),(-1.75,7.6,1.75),50)
# 45-54s: photograph insert, then Daniel's reaction.
camera_key(1081,(3.8,0.7,1.9),(3.45,1.45,1.18),72)
camera_key(1295,(1.4,-3.1,2.25),(0.65,1.0,2.0),68)
# 54-60s: rack toward the dark slit; the eyes are the last visible detail.
camera_key(1296,(-0.4,-1.6,2.0),(-1.75,4.22,1.86),74)
camera_key(1440,(-1.2,1.0,1.95),(-1.75,4.22,1.86),86)

# Animate the wardrobe sliding just enough to expose the secret door.
wardrobe.location.x=-3.25; wardrobe.keyframe_insert("location",frame=1)
wardrobe.location.x=-3.25; wardrobe.keyframe_insert("location",frame=500)
wardrobe.location.x=-4.15; wardrobe.keyframe_insert("location",frame=640)
wardrobe.keyframe_insert("location",frame=1440)

# The hidden figure subtly leans forward near the final reveal.
for obj in bpy.data.objects:
    if obj.name.startswith("Hidden man's face"):
        obj.location.y=ghost_y
        obj.keyframe_insert("location",frame=1296)
        obj.location.y=ghost_y-0.16
        obj.keyframe_insert("location",frame=1440)

# Gentle camera easing; preserve authored cuts.
for obj in (cam, panel, wardrobe):
    if obj.animation_data and obj.animation_data.action:
        try:
            for fc in obj.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
        except (AttributeError, TypeError):
            # Blender versions with layered Actions use their default interpolation.
            pass

# Frame output and render.
scene.render.filepath=os.environ["FRAMES_DIR"] + "/"
scene.frame_set(1)
bpy.ops.render.render(animation=True)
