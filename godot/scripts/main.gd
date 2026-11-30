extends Node3D

const DURATION := 15.0
var camera: Camera3D
var elapsed := 0.0
var camera_home := Vector3(0.0, 29.0, 34.0)
var camera_target := Vector3(0.0, 0.5, -8.0)

func _ready() -> void:
	_setup_world()
	_build_city_environment()
	_build_street_details()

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
	# Layout mengikuti contoh: 5x5 blok, tiap blok memiliki grid 3x3.
	var blocks_x := 5
	var blocks_z := 5
	var block_cells := 3
	var cell_size := 2.4
	var road_width := 3.2
	var block_span := float(block_cells) * cell_size
	var step := block_span + road_width
	var total_w := float(blocks_x) * block_span + float(blocks_x + 1) * road_width
	var total_d := float(blocks_z) * block_span + float(blocks_z + 1) * road_width
	var origin_x := -total_w * 0.5 + road_width
	var origin_z := -total_d * 0.5 + road_width
	var rng := RandomNumberGenerator.new()
	rng.seed = 2025

	var ground := MeshInstance3D.new()
	ground.name = "CityAsphaltBase"
	var ground_mesh := PlaneMesh.new()
	ground_mesh.size = Vector2(total_w + 12.0, total_d + 12.0)
	ground.mesh = ground_mesh
	ground.position = Vector3(0.0, -0.19, 0.0)
	ground.material_override = _mat(Color(0.12, 0.145, 0.16), 0.96)
	add_child(ground)

	var road_mat := _mat(Color(0.045, 0.055, 0.068), 0.94)
	var sidewalk_mat := _mat(Color(0.40, 0.42, 0.42), 0.9)
	var curb_mat := _mat(Color(0.66, 0.64, 0.59), 0.86)
	# Jalan utama dan jalan silang membentuk grid yang konsisten.
	for i in range(blocks_x + 1):
		var road_x := origin_x - road_width * 0.5 + float(i) * step
		_add_city_box("Road_X_%d" % i, Vector3(road_width, 0.035, total_d), Vector3(road_x, -0.095, 0.0), road_mat)
	for i in range(blocks_z + 1):
		var road_z := origin_z - road_width * 0.5 + float(i) * step
		_add_city_box("Road_Z_%d" % i, Vector3(total_w, 0.035, road_width), Vector3(0.0, -0.094, road_z), road_mat)

	var commercial := []
	for i in range(14):
		commercial.append("building-" + String.chr(97 + i) + ".glb")
	var skyscrapers := []
	for i in range(5):
		skyscrapers.append("building-skyscraper-" + String.chr(97 + i) + ".glb")
	var low_detail := []
	for i in range(14):
		low_detail.append("low-detail-building-" + String.chr(97 + i) + ".glb")
	var parasols := ["detail-parasol-a.glb", "detail-parasol-b.glb"]

	var center_bx := float(blocks_x - 1) * 0.5
	var center_bz := float(blocks_z - 1) * 0.5
	for bx in range(blocks_x):
		for bz in range(blocks_z):
			var block_start_x := origin_x + float(bx) * step
			var block_start_z := origin_z + float(bz) * step
			var block_center := Vector3(block_start_x + block_span * 0.5, 0.015, block_start_z + block_span * 0.5)
			_add_city_box("BlockSidewalk_%d_%d" % [bx, bz], Vector3(block_span + 0.42, 0.18, block_span + 0.42), block_center, sidewalk_mat)
			_add_city_box("BlockCurb_%d_%d" % [bx, bz], Vector3(block_span + 0.56, 0.12, block_span + 0.56), Vector3(block_center.x, 0.10, block_center.z), curb_mat)

			var is_outer := bx == 0 or bz == 0 or bx == blocks_x - 1 or bz == blocks_z - 1
			var center_distance := Vector2(float(bx) - center_bx, float(bz) - center_bz).length()
			var is_downtown := center_distance <= 1.15
			for cx in range(block_cells):
				for cz in range(block_cells):
					var pos := Vector3(
						block_start_x + (float(cx) + 0.5) * cell_size,
						0.18,
						block_start_z + (float(cz) + 0.5) * cell_size
					)
					var is_inner := cx == 1 and cz == 1
					var chosen := ""
					var yaw := 0.0
					if is_inner and rng.randf() < 0.35:
						chosen = parasols[rng.randi_range(0, parasols.size() - 1)]
					elif is_outer:
						chosen = low_detail[rng.randi_range(0, low_detail.size() - 1)]
					elif is_downtown and rng.randf() < 0.72:
						chosen = skyscrapers[rng.randi_range(0, skyscrapers.size() - 1)]
					else:
						chosen = commercial[rng.randi_range(0, commercial.size() - 1)]
					if cz == 0:
						yaw = PI
					elif cz == block_cells - 1:
						yaw = 0.0
					elif cx == 0:
						yaw = -PI * 0.5
					elif cx == block_cells - 1:
						yaw = PI * 0.5
					var asset_scale := 1.0
					if chosen.begins_with("building-skyscraper"):
						asset_scale = 1.35
					elif chosen.begins_with("low-detail"):
						asset_scale = 0.92
					elif chosen.begins_with("detail-parasol"):
						asset_scale = 0.85
					_add_environment_asset(chosen, pos, yaw, asset_scale)

	# Garis marka tipis memperjelas persimpangan tanpa mengganggu grid kota.
	for i in range(blocks_z + 1):
		var z := origin_z - road_width * 0.5 + float(i) * step
		for x in range(-24, 25, 5):
			_add_city_box("RoadMark_%d_%d" % [i, x], Vector3(0.11, 0.012, 0.85), Vector3(float(x), -0.072, z), _mat(Color(0.91, 0.78, 0.52), 0.72))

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
	elapsed = fmod(elapsed + delta, DURATION)
	var t := elapsed
	var progress := t / DURATION
	var eased_progress := progress * progress * (3.0 - 2.0 * progress)
	var forward_travel := 30.0 * eased_progress
	camera.position = camera_home + Vector3(0.12 * sin(t * TAU / DURATION), 0.10 * sin(t * TAU / 7.0), -forward_travel)
	camera.look_at(camera_target + Vector3(0.0, 0.0, -forward_travel), Vector3.UP)
