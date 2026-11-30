extends Node3D

const DURATION := 30.0
var camera: Camera3D
var elapsed := 0.0
var camera_home := Vector3(0.0, 48.0, 58.0)
var camera_target := Vector3(0.0, 2.0, -18.0)

var trailer_caption: Label
var trailer_title: Label

func _setup_trailer_titles() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 10
	add_child(layer)
	trailer_caption = Label.new()
	trailer_caption.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	trailer_caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	trailer_caption.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	trailer_caption.offset_bottom = -150.0
	trailer_caption.add_theme_font_size_override("font_size", 27)
	trailer_caption.add_theme_color_override("font_color", Color(0.92, 0.91, 0.86))
	trailer_caption.add_theme_color_override("font_outline_color", Color(0.015, 0.02, 0.03, 0.95))
	trailer_caption.add_theme_constant_override("outline_size", 5)
	layer.add_child(trailer_caption)

	trailer_title = Label.new()
	trailer_title.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	trailer_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	trailer_title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	trailer_title.add_theme_font_size_override("font_size", 58)
	trailer_title.add_theme_color_override("font_color", Color(1.0, 0.88, 0.68))
	trailer_title.add_theme_color_override("font_outline_color", Color(0.01, 0.015, 0.025, 1.0))
	trailer_title.add_theme_constant_override("outline_size", 7)
	layer.add_child(trailer_title)
	trailer_title.text = ""


func _ready() -> void:
	_setup_world()
	_build_city_environment()
	_build_street_details()
	_setup_trailer_titles()

func _setup_world() -> void:
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color(0.075, 0.12, 0.20)
	sky_material.sky_horizon_color = Color(0.92, 0.57, 0.34)
	sky_material.ground_bottom_color = Color(0.12, 0.16, 0.20)
	sky_material.ground_horizon_color = Color(0.48, 0.43, 0.37)
	sky_material.sun_angle_max = 18.0
	sky_material.sun_curve = 0.18
	sky.sky_material = sky_material
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.66, 0.73, 0.88)
	env.ambient_light_energy = 0.72
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.ssao_enabled = true
	env.ssao_radius = 1.4
	env.ssao_intensity = 1.5
	env.glow_enabled = true
	env.glow_intensity = 0.22
	env.glow_bloom = 0.08
	world.environment = env
	add_child(world)

	var sun := DirectionalLight3D.new()
	sun.name = "GoldenHourSun"
	sun.rotation_degrees = Vector3(-38.0, -32.0, 0.0)
	sun.light_color = Color(1.0, 0.82, 0.65)
	sun.light_energy = 1.35
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 100.0
	add_child(sun)

	var fill := DirectionalLight3D.new()
	fill.name = "CoolSkyFill"
	fill.rotation_degrees = Vector3(-18.0, 145.0, 0.0)
	fill.light_color = Color(0.42, 0.62, 1.0)
	fill.light_energy = 0.32
	add_child(fill)

	camera = Camera3D.new()
	camera.name = "CityCinematicCamera"
	camera.position = camera_home
	camera.fov = 62.0
	camera.near = 0.08
	camera.far = 180.0
	add_child(camera)
	camera.current = true
	camera.look_at(camera_target, Vector3.UP)

func _build_city_environment() -> void:
	# Kota metropolitan padat: blok lebih rapat dan beberapa bangunan per blok.
	var blocks := 7
	var block_span := 14.0
	var road_width := 6.5
	var step := block_span + road_width
	var total_size := float(blocks) * block_span + float(blocks + 1) * road_width
	var origin := -total_size * 0.5 + road_width
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261130

	var ground := MeshInstance3D.new()
	ground.name = "CityGround"
	var ground_mesh := PlaneMesh.new()
	ground_mesh.size = Vector2(total_size + 42.0, total_size + 42.0)
	ground.mesh = ground_mesh
	ground.position = Vector3(0.0, -0.2, 0.0)
	ground.material_override = _mat(Color(0.055, 0.073, 0.092), 0.98)
	add_child(ground)

	var road_mat := _mat(Color(0.028, 0.037, 0.049), 0.96)
	var sidewalk_mat := _mat(Color(0.23, 0.26, 0.28), 0.9)
	var curb_mat := _mat(Color(0.48, 0.49, 0.48), 0.86)

	for i in range(blocks + 1):
		var road_axis := origin - road_width * 0.5 + float(i) * step
		_add_city_box("Boulevard_X_%d" % i, Vector3(road_width, 0.04, total_size), Vector3(road_axis, -0.10, 0.0), road_mat)
		_add_city_box("Boulevard_Z_%d" % i, Vector3(total_size, 0.04, road_width), Vector3(0.0, -0.095, road_axis), road_mat)

	var commercial: Array[String] = []
	for i in range(14):
		commercial.append("building-" + String.chr(97 + i) + ".glb")
	var skyscrapers: Array[String] = []
	for i in range(5):
		skyscrapers.append("building-skyscraper-" + String.chr(97 + i) + ".glb")
	var low_detail: Array[String] = []
	for i in range(14):
		low_detail.append("low-detail-building-" + String.chr(97 + i) + ".glb")

	var slots := [
		Vector2(-3.7, -3.0),
		Vector2(3.5, -3.1),
		Vector2(-0.1, 3.6)
	]

	for bx in range(blocks):
		for bz in range(blocks):
			var block_x := origin + float(bx) * step
			var block_z := origin + float(bz) * step
			var center := Vector3(block_x + block_span * 0.5, 0.015, block_z + block_span * 0.5)
			_add_city_box("BlockSidewalk_%d_%d" % [bx, bz], Vector3(block_span + 0.7, 0.16, block_span + 0.7), center, sidewalk_mat)
			_add_city_box("BlockCurb_%d_%d" % [bx, bz], Vector3(block_span + 0.95, 0.10, block_span + 0.95), Vector3(center.x, 0.10, center.z), curb_mat)

			var distance_to_center := Vector2(float(bx) - 3.0, float(bz) - 3.0).length()
			var is_plaza := (bx == 0 and bz == 3) or (bx == 6 and bz == 3) or (bx == 3 and bz == 0) or (bx == 3 and bz == 6)
			if is_plaza:
				_add_plaza(center.x, center.z)
				continue

			# Tiga massa bangunan per blok membuat skyline rapat tanpa menutup jalan.
			for slot_index in range(slots.size()):
				var slot: Vector2 = slots[slot_index]
				var chosen := ""
				var asset_scale := rng.randf_range(0.58, 0.68)
				if distance_to_center <= 2.0 and slot_index == 0:
					chosen = skyscrapers[rng.randi_range(0, skyscrapers.size() - 1)]
					asset_scale = rng.randf_range(0.88, 1.02)
				elif distance_to_center >= 3.2:
					chosen = low_detail[rng.randi_range(0, low_detail.size() - 1)]
					asset_scale = rng.randf_range(0.62, 0.74)
				else:
					chosen = commercial[rng.randi_range(0, commercial.size() - 1)]
					asset_scale = rng.randf_range(0.62, 0.76)

				var offset_x := slot.x + rng.randf_range(-0.35, 0.35)
				var offset_z := slot.y + rng.randf_range(-0.35, 0.35)
				var building_position := Vector3(center.x + offset_x, 0.18, center.z + offset_z)
				var yaw := float(rng.randi_range(0, 3)) * PI * 0.5
				_add_environment_asset(chosen, building_position, yaw, asset_scale)

	# Marka jalan di seluruh boulevard agar skala kota terbaca dari udara.
	for i in range(blocks + 1):
		var z := origin - road_width * 0.5 + float(i) * step
		for x in range(-70, 71, 7):
			_add_city_box("RoadMark_%d_%d" % [i, x], Vector3(0.12, 0.012, 0.95), Vector3(float(x), -0.072, z), _mat(Color(0.82, 0.70, 0.48), 0.78))

func _add_plaza(x: float, z: float) -> void:
	var plaza_mat := _mat(Color(0.34, 0.36, 0.34), 0.9)
	var green_mat := _mat(Color(0.10, 0.24, 0.17), 0.96)
	_add_city_box("PlazaPaving", Vector3(8.0, 0.12, 8.0), Vector3(x, 0.13, z), plaza_mat)
	for dx in [-2.8, 2.8]:
		for dz in [-2.8, 2.8]:
			_add_city_box("PlazaGarden", Vector3(1.7, 0.24, 1.7), Vector3(x + dx, 0.28, z + dz), green_mat)

func _add_city_box(node_name: String, box_size: Vector3, world_position: Vector3, material: Material) -> void:
	var mesh_instance := MeshInstance3D.new()
	mesh_instance.name = node_name
	var box := BoxMesh.new()
	box.size = box_size
	mesh_instance.mesh = box
	mesh_instance.position = world_position
	mesh_instance.material_override = material
	add_child(mesh_instance)

func _build_street_details() -> void:
	# Lampu ditempatkan di sepanjang boulevard tengah dan beberapa ruas silang.
	for z in [-20.0, -10.0, 0.0, 10.0, 20.0]:
		_add_street_lamp(-1.9, z)
		_add_street_lamp(1.9, z)


func _add_street_lamp(x: float, z: float) -> void:
	var lamp := Node3D.new()
	lamp.name = "StreetLamp"
	lamp.position = Vector3(x, 0.0, z)
	add_child(lamp)
	var pole := MeshInstance3D.new()
	var pole_mesh := CylinderMesh.new()
	pole_mesh.top_radius = 0.055
	pole_mesh.bottom_radius = 0.085
	pole_mesh.height = 4.2
	pole.mesh = pole_mesh
	pole.position.y = 2.1
	pole.material_override = _mat(Color(0.12, 0.15, 0.18), 0.36, 0.72)
	lamp.add_child(pole)
	var arm := MeshInstance3D.new()
	var arm_mesh := CylinderMesh.new()
	arm_mesh.top_radius = 0.045
	arm_mesh.bottom_radius = 0.045
	arm_mesh.height = 1.15
	arm.mesh = arm_mesh
	arm.rotation.z = PI / 2.0
	arm.position = Vector3(-0.48, 4.12, 0.0) if x < 0.0 else Vector3(0.48, 4.12, 0.0)
	lamp.add_child(arm)
	var bulb := MeshInstance3D.new()
	var bulb_mesh := SphereMesh.new()
	bulb_mesh.radius = 0.18
	bulb_mesh.height = 0.36
	bulb.mesh = bulb_mesh
	bulb.position = Vector3(-0.98, 4.08, 0.0) if x < 0.0 else Vector3(0.98, 4.08, 0.0)
	bulb.material_override = _mat(Color(1.0, 0.78, 0.42), 0.25, 0.0)
	lamp.add_child(bulb)

func _add_planter(x: float, z: float) -> void:
	var planter := MeshInstance3D.new()
	planter.name = "StreetPlanter"
	var box := BoxMesh.new()
	box.size = Vector3(0.95, 0.48, 1.35)
	planter.mesh = box
	planter.position = Vector3(x, 0.24, z)
	planter.material_override = _mat(Color(0.28, 0.31, 0.30), 0.9)
	add_child(planter)
	var shrub := MeshInstance3D.new()
	var shrub_mesh := SphereMesh.new()
	shrub_mesh.radius = 0.58
	shrub_mesh.height = 0.92
	shrub.mesh = shrub_mesh
	shrub.position = Vector3(x, 0.82, z)
	shrub.scale = Vector3(1.0, 0.75, 1.0)
	shrub.material_override = _mat(Color(0.12, 0.29, 0.19), 0.94)
	add_child(shrub)

func _add_environment_asset(file_name: String, world_position: Vector3, yaw: float, asset_scale: float) -> void:
	var path := "res://assets/environments/buildings/" + file_name
	if not ResourceLoader.exists(path):
		push_warning("Environment asset not found: " + path)
		return
	var packed := load(path) as PackedScene
	if packed == null:
		push_warning("Environment asset could not be imported: " + path)
		return
	var instance := packed.instantiate()
	instance.name = file_name.get_basename().replace("-", "_")
	instance.position = world_position
	instance.rotation.y = yaw
	instance.scale = Vector3.ONE * asset_scale
	_style_asset_materials(instance, file_name)
	add_child(instance)

func _style_asset_materials(root: Node, file_name: String) -> void:
	# Different restrained architectural palettes; preserve embedded GLB albedo maps.
	var palettes := [
		Color(0.92, 0.76, 0.61), Color(0.67, 0.79, 0.86),
		Color(0.83, 0.72, 0.58), Color(0.68, 0.79, 0.68),
		Color(0.86, 0.67, 0.58), Color(0.72, 0.75, 0.86),
		Color(0.78, 0.81, 0.77), Color(0.88, 0.82, 0.68)
	]
	var tint: Color = palettes[abs(file_name.hash()) % palettes.size()]
	_style_node_recursive(root, tint)

func _style_node_recursive(node: Node, tint: Color) -> void:
	if node is MeshInstance3D:
		var mesh_instance := node as MeshInstance3D
		if mesh_instance.mesh != null:
			for surface in range(mesh_instance.mesh.get_surface_count()):
				var source := mesh_instance.get_active_material(surface)
				var base_texture: Texture2D = null
				var base_color: Color = tint
				var roughness := 0.72
				var metallic := 0.04
				if source is StandardMaterial3D:
					var original := source as StandardMaterial3D
					base_texture = original.albedo_texture
					base_color = original.albedo_color * tint
					roughness = maxf(original.roughness, 0.48)
					metallic = original.metallic

				var material := ShaderMaterial.new()
				material.shader = _architecture_shader()
				material.set_shader_parameter("base_texture", base_texture)
				material.set_shader_parameter("has_base_texture", base_texture != null)
				material.set_shader_parameter("base_tint", base_color)
				material.set_shader_parameter("surface_roughness", roughness)
				material.set_shader_parameter("surface_metallic", metallic)
				mesh_instance.set_surface_override_material(surface, material)

	for child in node.get_children():
		_style_node_recursive(child, tint)

func _architecture_shader() -> Shader:
	var shader := Shader.new()
	shader.code = """
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D base_texture : source_color, filter_linear_mipmap_anisotropic;
uniform bool has_base_texture = false;
uniform vec4 base_tint : source_color = vec4(0.8, 0.75, 0.68, 1.0);
uniform float surface_roughness : hint_range(0.0, 1.0) = 0.72;
uniform float surface_metallic : hint_range(0.0, 1.0) = 0.04;

void fragment() {
	vec3 tex_color = has_base_texture ? texture(base_texture, UV).rgb : vec3(1.0);
	vec2 tiled = UV * vec2(7.0, 11.0);
	vec2 cell = fract(tiled);
	vec2 cell_id = floor(tiled);
	float frame_x = step(0.075, cell.x) * step(cell.x, 0.925);
	float frame_y = step(0.10, cell.y) * step(cell.y, 0.90);
	float window_mask = frame_x * frame_y;
	float variation = fract(sin(dot(cell_id, vec2(127.1, 311.7))) * 43758.5453);
	vec3 glass_a = vec3(0.075, 0.19, 0.27);
	vec3 glass_b = vec3(0.20, 0.34, 0.42);
	vec3 glass = mix(glass_a, glass_b, variation * 0.65);
	float subtle_grain = sin(UV.x * 430.0) * sin(UV.y * 370.0) * 0.012;
	vec3 facade = tex_color * base_tint.rgb;
	facade *= 0.965 + subtle_grain;
	facade = mix(facade, glass, window_mask * 0.38);
	ALBEDO = facade;
	ROUGHNESS = surface_roughness;
	METALLIC = surface_metallic;
}
"""
	return shader

func _mat(color: Color, roughness := 0.62, metallic := 0.0) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = roughness
	material.metallic = metallic
	material.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
	return material

func _process(delta: float) -> void:
	elapsed = minf(elapsed + delta, DURATION)
	var t := elapsed
	var p := t / DURATION

	var camera_from := Vector3(0.0, 48.0, 58.0)
	var camera_mid := Vector3(0.0, 31.0, 32.0)
	var camera_street := Vector3(0.0, 19.0, 8.0)
	var camera_rise := Vector3(0.0, 37.0, -24.0)
	var camera_final := Vector3(0.0, 46.0, -38.0)
	var target_from := Vector3(0.0, 2.0, -12.0)
	var target_mid := Vector3(0.0, 5.0, -22.0)
	var target_street := Vector3(0.0, 7.0, -34.0)
	var target_rise := Vector3(0.0, 8.0, -42.0)
	var target_final := Vector3(0.0, 5.0, -32.0)

	if t < 6.0:
		var q := smoothstep(0.0, 6.0, t)
		camera.position = camera_from.lerp(camera_mid, q)
		camera.look_at(target_from.lerp(target_mid, q), Vector3.UP)
	elif t < 12.0:
		var q := smoothstep(0.0, 6.0, t - 6.0)
		camera.position = camera_mid.lerp(camera_street, q)
		camera.look_at(target_mid.lerp(target_street, q), Vector3.UP)
	elif t < 20.0:
		var q := smoothstep(0.0, 8.0, t - 12.0)
		camera.position = camera_street.lerp(camera_rise, q)
		camera.look_at(target_street.lerp(target_rise, q), Vector3.UP)
	else:
		var q := smoothstep(0.0, 10.0, t - 20.0)
		camera.position = camera_rise.lerp(camera_final, q)
		camera.look_at(target_rise.lerp(target_final, q), Vector3.UP)

	trailer_caption.text = ""
	trailer_title.text = ""
	if t >= 1.0 and t < 6.0:
		trailer_caption.text = "A CITY BUILT FOR TOMORROW"
	elif t >= 7.0 and t < 12.0:
		trailer_caption.text = "MILLIONS OF LIGHTS. ONE SILENT STORY."
	elif t >= 14.0 and t < 20.0:
		trailer_caption.text = "BEHIND EVERY STREET..."
	elif t >= 21.0 and t < 26.0:
		trailer_caption.text = "...A WORLD WAITING TO BE DISCOVERED."
	elif t >= 26.0:
		trailer_title.text = "THE LAST CITY"
		trailer_caption.text = "A CINEMATIC CITY TRAILER"
