extends Node3D

const DURATION := 15.0
var camera: Camera3D
var elapsed := 0.0
var camera_home := Vector3(0.0, 17.0, 20.0)
var camera_target := Vector3(0.0, 0.5, -24.0)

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
	camera.fov = 58.0
	camera.near = 0.08
	camera.far = 180.0
	add_child(camera)
	camera.current = true
	camera.look_at(camera_target, Vector3.UP)

func _build_city_environment() -> void:
	# One continuous ground plane keeps every building grounded, including the skyline.
	var ground := MeshInstance3D.new()
	ground.name = "CityGround"
	var ground_mesh := PlaneMesh.new()
	ground_mesh.size = Vector2(100.0, 145.0)
	ground.mesh = ground_mesh
	ground.position = Vector3(0.0, -0.18, -48.0)
	ground.material_override = _mat(Color(0.16, 0.19, 0.21), 0.96)
	add_child(ground)

	var road := MeshInstance3D.new()
	road.name = "Boulevard"
	var road_mesh := PlaneMesh.new()
	road_mesh.size = Vector2(9.0, 136.0)
	road.mesh = road_mesh
	road.position = Vector3(0.0, -0.135, -48.0)
	road.material_override = _mat(Color(0.045, 0.055, 0.068), 0.94)
	add_child(road)

	for side in [-1.0, 1.0]:
		var sidewalk := MeshInstance3D.new()
		sidewalk.name = "WideSidewalk"
		var sidewalk_mesh := BoxMesh.new()
		sidewalk_mesh.size = Vector3(2.35, 0.22, 136.0)
		sidewalk.mesh = sidewalk_mesh
		sidewalk.position = Vector3(side * 5.68, -0.045, -48.0)
		sidewalk.material_override = _mat(Color(0.36, 0.38, 0.39), 0.9)
		add_child(sidewalk)

		var curb := MeshInstance3D.new()
		curb.name = "StoneCurb"
		var curb_mesh := BoxMesh.new()
		curb_mesh.size = Vector3(0.18, 0.32, 136.0)
		curb.mesh = curb_mesh
		curb.position = Vector3(side * 4.55, 0.02, -48.0)
		curb.material_override = _mat(Color(0.58, 0.59, 0.56), 0.86)
		add_child(curb)

	# Dashed center line and subtle lane separators.
	for z in range(-94, 18, 5):
		var dash := MeshInstance3D.new()
		dash.name = "CenterLaneMark"
		var dash_mesh := BoxMesh.new()
		dash_mesh.size = Vector3(0.14, 0.018, 2.1)
		dash.mesh = dash_mesh
		dash.position = Vector3(0.0, -0.055, float(z))
		dash.material_override = _mat(Color(0.94, 0.82, 0.56), 0.72)
		add_child(dash)

	# Fourteen hero buildings form a balanced street canyon.
	var hero_buildings := [
		["building-a.glb", Vector3(-7.7, 0.0, -7.0), 0.0],
		["building-b.glb", Vector3(7.7, 0.0, -9.0), PI],
		["building-c.glb", Vector3(-7.8, 0.0, -20.0), 0.0],
		["building-d.glb", Vector3(7.8, 0.0, -22.0), PI],
		["building-e.glb", Vector3(-7.9, 0.0, -33.0), 0.0],
		["building-f.glb", Vector3(7.9, 0.0, -35.0), PI],
		["building-g.glb", Vector3(-7.8, 0.0, -46.0), 0.0],
		["building-h.glb", Vector3(7.8, 0.0, -48.0), PI],
		["building-i.glb", Vector3(-7.8, 0.0, -59.0), 0.0],
		["building-j.glb", Vector3(7.8, 0.0, -61.0), PI],
		["building-k.glb", Vector3(-7.8, 0.0, -72.0), 0.0],
		["building-l.glb", Vector3(7.8, 0.0, -74.0), PI],
		["building-m.glb", Vector3(-7.8, 0.0, -85.0), 0.0],
		["building-n.glb", Vector3(7.8, 0.0, -87.0), PI]
	]
	for item in hero_buildings:
		_add_environment_asset(String(item[0]), item[1], float(item[2]), 3.0)

	# Five tall towers create a layered skyline behind the main street.
	var towers := [
		["building-skyscraper-a.glb", Vector3(-17.0, 0.0, -48.0), 0.0],
		["building-skyscraper-b.glb", Vector3(17.0, 0.0, -54.0), 0.0],
		["building-skyscraper-c.glb", Vector3(-16.5, 0.0, -72.0), 0.0],
		["building-skyscraper-d.glb", Vector3(16.5, 0.0, -78.0), 0.0],
		["building-skyscraper-e.glb", Vector3(0.0, 0.0, -105.0), 0.0]
	]
	for item in towers:
		_add_environment_asset(String(item[0]), item[1], float(item[2]), 2.7)

	# Sixteen low-detail buildings fill both outer blocks and the distant horizon.
	var background_blocks := [
		["low-detail-building-a.glb", Vector3(-16.0, 0.0, -12.0), 0.0, 1.55],
		["low-detail-building-b.glb", Vector3(16.0, 0.0, -15.0), 0.0, 1.55],
		["low-detail-building-c.glb", Vector3(-16.5, 0.0, -27.0), 0.0, 1.55],
		["low-detail-building-d.glb", Vector3(16.5, 0.0, -30.0), 0.0, 1.55],
		["low-detail-building-e.glb", Vector3(-17.0, 0.0, -42.0), 0.0, 1.55],
		["low-detail-building-f.glb", Vector3(17.0, 0.0, -45.0), 0.0, 1.55],
		["low-detail-building-g.glb", Vector3(-17.5, 0.0, -57.0), 0.0, 1.55],
		["low-detail-building-h.glb", Vector3(17.5, 0.0, -60.0), 0.0, 1.55],
		["low-detail-building-i.glb", Vector3(-17.0, 0.0, -72.0), 0.0, 1.55],
		["low-detail-building-j.glb", Vector3(17.0, 0.0, -75.0), 0.0, 1.55],
		["low-detail-building-k.glb", Vector3(-16.5, 0.0, -87.0), 0.0, 1.55],
		["low-detail-building-l.glb", Vector3(16.5, 0.0, -90.0), 0.0, 1.55],
		["low-detail-building-m.glb", Vector3(-19.0, 0.0, -99.0), 0.0, 1.55],
		["low-detail-building-n.glb", Vector3(19.0, 0.0, -102.0), 0.0, 1.55],
		["low-detail-building-wide-a.glb", Vector3(-21.0, 0.0, -80.0), 0.0, 1.55],
		["low-detail-building-wide-b.glb", Vector3(21.0, 0.0, -83.0), 0.0, 1.55]
	]
	for item in background_blocks:
		_add_environment_asset(String(item[0]), item[1], float(item[2]), 2.1)

	# Facade ornaments and parasols make the nearest blocks feel like a lived-in district.
	_add_environment_asset("detail-awning-wide.glb", Vector3(-8.3, 2.0, -6.8), 0.0, 1.0)
	_add_environment_asset("detail-awning.glb", Vector3(8.3, 2.0, -8.8), PI, 1.0)
	_add_environment_asset("detail-overhang-wide.glb", Vector3(-8.5, 2.2, -19.8), 0.0, 1.0)
	_add_environment_asset("detail-overhang.glb", Vector3(8.5, 2.2, -21.8), PI, 1.0)
	_add_environment_asset("detail-parasol-a.glb", Vector3(-4.1, 0.0, -5.0), 0.0, 1.0)
	_add_environment_asset("detail-parasol-b.glb", Vector3(4.1, 0.0, -7.5), 0.0, 1.0)

func _build_street_details() -> void:
	# Repeating street lamps give the boulevard scale and a clear visual rhythm.
	for z in [-5.0, -20.0, -35.0, -50.0, -65.0, -80.0, -95.0]:
		_add_street_lamp(-5.25, z)
		_add_street_lamp(5.25, z)

	# Small planted islands add color without hiding the uploaded architecture.
	for z in [-14.0, -38.0, -62.0, -86.0]:
		_add_planter(-4.25, z)
		_add_planter(4.25, z)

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
	var forward_travel := 19.0 * eased_progress
	camera.position = camera_home + Vector3(0.12 * sin(t * TAU / DURATION), 0.10 * sin(t * TAU / 7.0), -forward_travel)
	camera.look_at(camera_target + Vector3(0.0, 0.0, -forward_travel), Vector3.UP)
