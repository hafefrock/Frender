import bpy, math, os
from mathutils import Vector
from math import sin,cos,pi
O=os.environ.get("FROCKS_OUT","/tmp/frocks_aaa"); os.makedirs(O,exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def mat(n,c,r=.4,s=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True; p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Roughness"].default_value=r
 if "Subsurface Weight" in p.inputs:p.inputs["Subsurface Weight"].default_value=s
 return m
skin=mat("Golden skin",(.95,.52,.045),.34,.08); hi=mat("Skin highlights",(1,.67,.13)); shirt=mat("Black cotton",(.012,.014,.021),.72); pants=mat("Charcoal denim",(.018,.021,.03),.58); hair=mat("Deep black hair",(.008,.012,.023),.25); seam=mat("Fabric seam",(.1,.11,.13),.8); white=mat("Eye ivory",(.92,.91,.84),.2); iris=mat("Amber iris",(.24,.095,.018),.2); pupil=mat("Pupil",(.008,.006,.004),.1)
def uv(n,l,s,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=28,location=l); o=bpy.context.object;o.name=n;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def line(n,pts,r,m,cy=False):
 c=bpy.data.curves.new(n,"CURVE");c.dimensions="3D";c.bevel_depth=r;c.bevel_resolution=3;q=c.splines.new("BEZIER");q.bezier_points.add(len(pts)-1)
 for b,p in zip(q.bezier_points,pts):b.co=p;b.handle_left_type="AUTO";b.handle_right_type="AUTO"
 q.use_cyclic_u=cy;o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.data.materials.append(m)
def tube(n,a,b,r,m):
 a=Vector(a);b=Vector(b);o=uv(n,(a+b)/2,(r,r,(b-a).length/2+r*.5),m);o.rotation_mode="QUATERNION";o.rotation_quaternion=Vector((0,0,1)).rotation_difference((b-a).normalized())
def lathe(n,rows,m):
 N=40;v=[];f=[]
 for z,x,y,rx,ry in rows:
  for j in range(N):
   a=2*pi*j/N;v.append((x+rx*cos(a),y+ry*sin(a),z))
 for i in range(len(rows)-1):
  for j in range(N):
   a=i*N+j;b=i*N+(j+1)%N;f.append((a,b,b+N,a+N))
 f.extend([tuple(range(N-1,-1,-1)),tuple((len(rows)-1)*N+j for j in range(N))])
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.materials.append(m);o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o)
 for p in me.polygons:p.use_smooth=True
 sub=o.modifiers.new("Smooth silhouette","SUBSURF");sub.levels=2
# seamless organic skin silhouette
mb=bpy.data.metaballs.new("Organic anatomy");mb.resolution=.04;mb.render_resolution=.03;mb.threshold=.62;ob=bpy.data.objects.new("Organic body",mb);bpy.context.collection.objects.link(ob)
parts=[((-.17,0,.55),(.19,.17,.48)),((.17,0,.55),(.19,.17,.48)),((0,0,1.02),(.34,.20,.24)),((0,0,1.43),(.39,.22,.48)),((0,0,1.82),(.14,.14,.20)),((0,0,2.25),(.29,.24,.38)),((-.34,0,1.69),(.18,.18,.18)),((.34,0,1.69),(.18,.18,.18)),((-.48,0,1.39),(.105,.105,.32)),((.48,0,1.39),(.105,.105,.32)),((-.53,-.03,1.12),(.085,.09,.26)),((.53,-.03,1.12),(.085,.09,.26)),((-.55,-.06,.94),(.095,.075,.12)),((.55,-.06,.94),(.095,.075,.12))]
for pos,sc in parts:
 e=mb.elements.new();e.co=pos;e.radius=1;e.stiffness=2;e.size_x=sc[0];e.size_y=sc[1];e.size_z=sc[2]
bpy.ops.object.select_all(action="DESELECT");ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.convert(target="MESH");body=bpy.context.view_layer.objects.active;body.name="Frocks seamless anatomy";body.data.materials.append(skin)
for p in body.data.polygons:p.use_smooth=True
uv("Jaw",(0,-.095,2.10),(.235,.185,.20),skin)
for s,n in [(-1,"L"),(1,"R")]:
 uv(n+" cheek",(s*.17,-.168,2.19),(.105,.085,.095),hi);uv(n+" ear",(s*.285,-.015,2.29),(.09,.075,.14),skin)
uv("Nose",(0,-.27,2.22),(.07,.07,.09),hi)
lathe("Fitted black T-shirt",[(1.13,0,0,.275,.17),(1.22,0,0,.33,.19),(1.48,0,0,.35,.20),(1.70,0,0,.39,.205),(1.82,0,0,.31,.17),(1.88,0,0,.16,.13)],shirt)
uv("Waistband",(0,.005,1.06),(.30,.17,.12),pants)
for s,n in [(-1,"L"),(1,"R")]:
 tube(n+" sleeve",(s*.31,0,1.72),(s*.49,0,1.49),.145,shirt)
 lathe(n+" tailored pants",[(.20,s*.17,.015,.115,.13),(.34,s*.17,.015,.12,.135),(.62,s*.166,.005,.135,.14),(.87,s*.15,0,.16,.15),(1.04,s*.13,0,.17,.15)],pants)
 uv(n+" sneaker",(s*.17,-.12,.15),(.16,.30,.12),shirt);uv(n+" sole",(s*.17,-.12,.07),(.17,.31,.045),seam)
 tube(n+" forearm",(s*.49,-.005,1.47),(s*.56,-.045,1.02),.09,skin);uv(n+" hand",(s*.56,-.06,.94),(.095,.075,.12),skin)
 for j in range(4):
  x=s*(.50+j*.038);z=.90-(.025 if j in (0,3) else 0);tube(n+f" finger{j}",(x,-.075,z),(x+s*.012,-.085,z-.085),.018,skin)
 x=s*.115;uv(n+" socket",(x,-.211,2.34),(.103,.045,.071),hair);uv(n+" eye",(x,-.251,2.34),(.085,.037,.052),white);uv(n+" iris",(x+s*.006,-.282,2.338),(.038,.018,.039),iris);uv(n+" pupil",(x+s*.006,-.296,2.338),(.019,.009,.026),pupil)
 line(n+" brow",[(x-s*.08,-.255,2.425),(x,-.275,2.45),(x+s*.085,-.25,2.43)],.025,hair)
 line(n+" eyelid",[(x-.088,-.265,2.35),(x,-.276,2.389),(x+.088,-.265,2.35)],.012,skin)
line("Mouth",[(-.06,-.255,2.105),(0,-.268,2.096),(.06,-.255,2.105)],.009,hair)
uv("Hair cap",(0,.012,2.49),(.30,.245,.20),hair);uv("Hair back",(0,.105,2.36),(.285,.19,.22),hair)
for i in range(13):
 x=-.24+i*.04;y=-.13+abs(x)*.2;z=2.53+.045*cos((x/.25)*pi/2);line(f"Hair strand{i}",[(x,y,z-.015),(x*.78,y-.045,z+.045),(x*.48,y-.09,z+.055)],.02,hair)
for i in range(7):
 x=-.22+i*.073;line(f"Fringe{i}",[(x,-.205,2.53),(x+.025,-.255,2.49),(x+.055,-.245,2.435+abs(x)*.035)],.035,hair)
floor=mat("Studio floor",(.045,.055,.075),.8);bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,.015));bpy.context.object.data.materials.append(floor)
w=bpy.context.scene.world or bpy.data.worlds.new("World");bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.055,.07,.11,1);w.node_tree.nodes["Background"].inputs[1].default_value=.35
def light(n,loc,pow,col,size):
 bpy.ops.object.light_add(type="AREA",location=loc);l=bpy.context.object;l.name=n;l.data.energy=pow;l.data.color=col;l.data.shape="DISK";l.data.size=size;l.rotation_euler=(Vector((0,0,1.4))-l.location).to_track_quat("-Z","Y").to_euler()
light("Warm key",(-3,-4,5),850,(1,.78,.55),4);light("Cool fill",(3,-2,3),650,(.48,.68,1),3);light("Rim",(1,2,4),1100,(.35,.55,1),2.5)
bpy.ops.object.empty_add(type="PLAIN_AXES",location=(0,0,1.35));target=bpy.context.object
bpy.ops.object.camera_add(location=(3.2,-7.5,2.45));cam=bpy.context.object;cam.data.lens=52;cam.rotation_euler=(target.location-cam.location).to_track_quat("-Z","Y").to_euler();bpy.context.scene.camera=cam
for fr,loc in [(1,(3.2,-7.5,2.45)),(91,(.4,-8,2.25)),(181,(-2.6,-7.4,2.55)),(271,(-3.1,-7.2,2.5)),(361,(3.2,-7.5,2.45))]:
 cam.location=loc;cam.rotation_euler=(target.location-cam.location).to_track_quat("-Z","Y").to_euler();cam.keyframe_insert(data_path="location",frame=fr);cam.keyframe_insert(data_path="rotation_euler",frame=fr)
for fr,sc in [(1,(1,1,1)),(46,(1.008,1,1.012)),(91,(1,1,1)),(136,(.997,1,.995)),(181,(1,1,1)),(226,(1.008,1,1.012)),(271,(1,1,1)),(316,(.997,1,.995)),(361,(1,1,1))]:
 body.scale=sc;body.keyframe_insert(data_path="scale",frame=fr)
scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=360;scene.render.fps=24;scene.render.engine="BLENDER_EEVEE_NEXT";scene.eevee.taa_render_samples=64;scene.render.resolution_x=720;scene.render.resolution_y=1280;scene.render.resolution_percentage=100;scene.view_settings.view_transform="AgX";scene.render.image_settings.file_format="PNG"
scene.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=os.path.join(O,"frocks_aaa_cartoon.blend"))
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.data.objects:
 if o.type in {"MESH","CURVE"} and o.name!="Plane":o.select_set(True)
bpy.context.view_layer.objects.active=body;bpy.ops.export_scene.gltf(filepath=os.path.join(O,"frocks_aaa_cartoon.glb"),export_format="GLB",use_selection=True,export_animations=True)
scene.render.filepath=os.path.join(O,"frocks_aaa_preview.png");bpy.ops.render.render(write_still=True)
os.makedirs(os.path.join(O,"frames"),exist_ok=True);scene.render.filepath=os.path.join(O,"frames","frame_");bpy.ops.render.render(animation=True)
print("FROCKS_AAA_OK",O)
