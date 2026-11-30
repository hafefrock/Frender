extends Node3D

const DURATION := 15.0
const SKIN := Color(1.0, 0.76, 0.10)
const SKIN_LIGHT := Color(1.0, 0.84, 0.28)
const SHIRT := Color(0.012, 0.014, 0.019)
const TROUSERS := Color(0.022, 0.025, 0.032)
const HAIR := Color(0.009, 0.011, 0.015)
const EYE := Color(0.98, 0.97, 0.88)

var character: Node3D
var head_pivot: Node3D
var camera: Camera3D
var arms: Array[Node3D] = []
var legs: Array[Node3D] = []
var elapsed := 0.0
var camera_home := Vector3(0.0, 2.35, 9.0)

func _ready() -> void:
	_setup_world()
	_build_city_environment()
	_build_character()

func _setup_world() -> void:
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.018, 0.026, 0.045)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.62, 0.68, 0.82)
	env.ambient_light_energy = 0.72
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.ssao_enabled = true
	env.ssao_radius = 1.0
	env.ssao_intensity = 1.4
	env.glow_enabled = true
	env.glow_intensity = 0.18
	world.environment = env
	add_child(world)

	var key := DirectionalLight3D.new()
	key.rotation_degrees = Vector3(-34.0, -28.0, 0.0)
	key.light_color = Color(1.0, 0.84, 0.68)
	key.light_energy = 2.0
	key.shadow_enabled = true
	add_child(key)

	var fill := OmniLight3D.new()
	fill.position = Vector3(-3.0, 2.8, 2.6)
	fill.light_color = Color(0.30, 0.56, 1.0)
	fill.light_energy = 1.65
	fill.omni_range = 9.0
	add_child(fill)

	var rim := OmniLight3D.new()
	rim.position = Vector3(2.8, 3.3, -1.7)
	rim.light_color = Color(0.38, 0.72, 1.0)
	rim.light_energy = 2.3
	rim.omni_range = 7.0
	add_child(rim)

	camera = Camera3D.new()
	camera.position = camera_home
	camera.fov = 42.0
	camera.near = 0.05
	camera.far = 80.0
	add_child(camera)
	camera.current = true
	camera.look_at(Vector3(0.0, 1.55, -1.0), Vector3.UP)



# Compose the uploaded GLB kit into a small cinematic city street.
func _build_city_environment() -> void:
	var ground := MeshInstance3D.new()
	ground.name = "CityGround"
	var ground_mesh := PlaneMesh.new()
	ground_mesh.size = Vector2(52.0, 58.0)
	ground.mesh = ground_mesh
	ground.position = Vector3(0.0, -0.16, -8.0)
	ground.material_override = _mat(Color(0.12, 0.15, 0.18), 0.94)
	add_child(ground)

	var road := MeshInstance3D.new()
	road.name = "MainRoad"
	var road_mesh := PlaneMesh.new()
	road_mesh.size = Vector2(8.0, 48.0)
	road.mesh = road_mesh
	road.position = Vector3(0.0, -0.125, -8.0)
	road.material_override = _mat(Color(0.055, 0.064, 0.078), 0.92)
	add_child(road)

	for side in [-1.0, 1.0]:
		var sidewalk := MeshInstance3D.new()
		sidewalk.name = "Sidewalk"
		var sidewalk_mesh := BoxMesh.new()
		sidewalk_mesh.size = Vector3(2.6, 0.18, 48.0)
		sidewalk.mesh = sidewalk_mesh
		sidewalk.position = Vector3(side * 5.25, -0.055, -8.0)
		sidewalk.material_override = _mat(Color(0.30, 0.32, 0.34), 0.9)
		add_child(sidewalk)

	for z in range(-26, 13, 4):
		var dash := MeshInstance3D.new()
		dash.name = "RoadLaneMark"
		var dash_mesh := BoxMesh.new()
		dash_mesh.size = Vector3(0.12, 0.012, 1.65)
		dash.mesh = dash_mesh
		dash.position = Vector3(0.0, -0.055, float(z))
		dash.material_override = _mat(Color(0.88, 0.78, 0.48), 0.7)
		add_child(dash)

	# Buildings use their original imported materials and textures.
	var placements := [
		["building-a.glb", Vector3(-6.8, 0.0, -7.0), 0.0, 1.0],
		["building-b.glb", Vector3(6.8, 0.0, -9.0), PI, 1.0],
		["building-c.glb", Vector3(-7.8, 0.0, -19.0), 0.12, 1.0],
		["building-d.glb", Vector3(7.8, 0.0, -21.0), PI - 0.12, 1.0],
		["building-e.glb", Vector3(-13.0, 0.0, -12.0), 0.2, 1.0],
		["building-f.glb", Vector3(13.0, 0.0, -14.0), PI - 0.2, 1.0],
		["building-g.glb", Vector3(-14.0, 0.0, -29.0), 0.0, 1.0],
		["building-h.glb", Vector3(14.0, 0.0, -31.0), PI, 1.0],
		["building-i.glb", Vector3(-5.8, 0.0, -34.0), 0.0, 1.0],
		["building-j.glb", Vector3(5.8, 0.0, -37.0), PI, 1.0],
		["building-k.glb", Vector3(-16.0, 0.0, -43.0), 0.0, 1.0],
		["building-l.glb", Vector3(16.0, 0.0, -45.0), PI, 1.0],
		["building-m.glb", Vector3(-8.0, 0.0, -51.0), 0.0, 1.0],
		["building-n.glb", Vector3(8.0, 0.0, -53.0), PI, 1.0],
		["building-skyscraper-a.glb", Vector3(-20.0, 0.0, -55.0), 0.0, 1.0],
		["building-skyscraper-b.glb", Vector3(20.0, 0.0, -58.0), 0.0, 1.0],
		["building-skyscraper-c.glb", Vector3(-12.0, 0.0, -68.0), 0.0, 1.0],
		["building-skyscraper-d.glb", Vector3(12.0, 0.0, -70.0), 0.0, 1.0],
		["building-skyscraper-e.glb", Vector3(0.0, 0.0, -82.0), 0.0, 1.0]
	]
	for item in placements:
		_add_environment_asset(String(item[0]), item[1], float(item[2]), float(item[3]))

	# Low-detail variants extend the skyline without overloading the foreground.
	var low_detail := [
		["low-detail-building-a.glb", Vector3(-24.0, 0.0, -18.0), 0.0, 1.6],
		["low-detail-building-b.glb", Vector3(24.0, 0.0, -22.0), 0.0, 1.6],
		["low-detail-building-c.glb", Vector3(-25.0, 0.0, -40.0), 0.0, 1.6],
		["low-detail-building-d.glb", Vector3(25.0, 0.0, -43.0), 0.0, 1.6],
		["low-detail-building-e.glb", Vector3(-25.0, 0.0, -62.0), 0.0, 1.6],
		["low-detail-building-f.glb", Vector3(25.0, 0.0, -65.0), 0.0, 1.6],
		["low-detail-building-g.glb", Vector3(-31.0, 0.0, -28.0), 0.0, 1.6],
		["low-detail-building-h.glb", Vector3(31.0, 0.0, -31.0), 0.0, 1.6],
		["low-detail-building-i.glb", Vector3(-31.0, 0.0, -51.0), 0.0, 1.6],
		["low-detail-building-j.glb", Vector3(31.0, 0.0, -54.0), 0.0, 1.6],
		["low-detail-building-k.glb", Vector3(-20.0, 0.0, -78.0), 0.0, 1.6],
		["low-detail-building-l.glb", Vector3(20.0, 0.0, -81.0), 0.0, 1.6],
		["low-detail-building-m.glb", Vector3(-29.0, 0.0, -78.0), 0.0, 1.6],
		["low-detail-building-n.glb", Vector3(29.0, 0.0, -81.0), 0.0, 1.6],
		["low-detail-building-wide-a.glb", Vector3(-36.0, 0.0, -70.0), 0.0, 1.6],
		["low-detail-building-wide-b.glb", Vector3(36.0, 0.0, -73.0), 0.0, 1.6]
	]
	for item in low_detail:
		_add_environment_asset(String(item[0]), item[1], float(item[2]), float(item[3]))

	# Decorative facade pieces are placed near the nearer shop fronts.
	_add_environment_asset("detail-awning-wide.glb", Vector3(-6.8, 2.0, -6.8), 0.0, 1.0)
	_add_environment_asset("detail-awning.glb", Vector3(6.8, 2.0, -8.8), PI, 1.0)
	_add_environment_asset("detail-overhang-wide.glb", Vector3(-7.8, 2.3, -18.8), 0.0, 1.0)
	_add_environment_asset("detail-overhang.glb", Vector3(7.8, 2.3, -20.8), PI, 1.0)
	_add_environment_asset("detail-parasol-a.glb", Vector3(-4.8, 0.0, -5.0), 0.0, 1.0)
	_add_environment_asset("detail-parasol-b.glb", Vector3(4.8, 0.0, -7.5), 0.0, 1.0)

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
	add_child(instance)

func _mat(color: Color, roughness := 0.62, metallic := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = roughness
	m.metallic = metallic
	m.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
	return m

func _ellipsoid(parent: Node3D, name: String, pos: Vector3, size: Vector3, color: Color, roughness := 0.55) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = name
	var mesh := SphereMesh.new()
	mesh.radius = 0.5
	mesh.height = 1.0
	mesh.radial_segments = 48
	mesh.rings = 32
	node.mesh = mesh
	node.position = pos
	node.scale = size
	node.material_override = _mat(color, roughness)
	parent.add_child(node)
	return node

func _box(parent: Node3D, name: String, pos: Vector3, size: Vector3, color: Color, roughness := 0.65) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = name
	var mesh := BoxMesh.new()
	mesh.size = size
	node.mesh = mesh
	node.position = pos
	node.material_override = _mat(color, roughness)
	parent.add_child(node)
	return node

# Smooth lathed organic mesh: profile entries store radius-X, height-Y, radius-Z.
func _profile_mesh(parent: Node3D, name: String, pos: Vector3, profile: Array[Vector3], color: Color, segments := 48, roughness := 0.65) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for ring in range(profile.size()):
		var p: Vector3 = profile[ring]
		for step in range(segments):
			var angle := TAU * float(step) / float(segments)
			st.add_vertex(Vector3(cos(angle) * p.x, p.y, sin(angle) * p.z))
	for ring in range(profile.size() - 1):
		for step in range(segments):
			var a := ring * segments + step
			var b := (ring + 1) * segments + step
			var c := ring * segments + ((step + 1) % segments)
			var d := (ring + 1) * segments + ((step + 1) % segments)
			st.add_index(a)
			st.add_index(b)
			st.add_index(c)
			st.add_index(b)
			st.add_index(d)
			st.add_index(c)
	st.generate_normals()
	var node := MeshInstance3D.new()
	node.name = name
	node.mesh = st.commit()
	node.position = pos
	node.material_override = _mat(color, roughness)
	parent.add_child(node)
	return node

func _build_character() -> void:
	character = Node3D.new()
	character.name = "Frocks"
	add_child(character)

	# One continuous shaped shirt torso with broad shoulders and a tapered waist.
	_profile_mesh(character, "UnifiedTShirtTorso", Vector3(0.0, 1.46, 0.0), [
		Vector3(0.34, -0.62, 0.25),
		Vector3(0.43, -0.53, 0.31),
		Vector3(0.46, -0.24, 0.34),
		Vector3(0.50, 0.10, 0.36),
		Vector3(0.58, 0.39, 0.35),
		Vector3(0.48, 0.57, 0.30),
		Vector3(0.29, 0.62, 0.25)
	], SHIRT, 64, 0.78)
	_ellipsoid(character, "Neck", Vector3(0.0, 2.05, 0.0), Vector3(0.28, 0.34, 0.27), SKIN)
	_ellipsoid(character, "Collar", Vector3(0.0, 1.99, 0.025), Vector3(0.34, 0.105, 0.30), SHIRT, 0.8)

	# Head has a broad cheek area, tapered jaw and rounded chin instead of a sphere.
	head_pivot = Node3D.new()
	head_pivot.name = "HeadRig"
	head_pivot.position = Vector3(0.0, 2.12, 0.0)
	character.add_child(head_pivot)
	_profile_mesh(head_pivot, "SculptedHead", Vector3(0.0, 0.34, 0.0), [
		Vector3(0.10, -0.39, 0.14),
		Vector3(0.30, -0.34, 0.29),
		Vector3(0.46, -0.18, 0.39),
		Vector3(0.56, 0.08, 0.47),
		Vector3(0.59, 0.31, 0.49),
		Vector3(0.54, 0.52, 0.44),
		Vector3(0.39, 0.68, 0.34),
		Vector3(0.14, 0.75, 0.16)
	], SKIN, 64, 0.48)
	_ellipsoid(head_pivot, "EarL", Vector3(-0.56, 0.27, 0.0), Vector3(0.15, 0.22, 0.17), SKIN)
	_ellipsoid(head_pivot, "EarR", Vector3(0.56, 0.27, 0.0), Vector3(0.15, 0.22, 0.17), SKIN)

	# Hair cap and shaped fringe follow the head silhouette.
	_profile_mesh(head_pivot, "HairCap", Vector3(0.0, 0.34, -0.025), [
		Vector3(0.54, 0.47, 0.45),
		Vector3(0.58, 0.58, 0.48),
		Vector3(0.51, 0.72, 0.43),
		Vector3(0.36, 0.83, 0.31),
		Vector3(0.12, 0.88, 0.12)
	], HAIR, 64, 0.34)
	_profile_mesh(head_pivot, "Fringe", Vector3(0.0, 0.34, 0.0), [
		Vector3(0.48, 0.49, 0.12),
		Vector3(0.53, 0.42, 0.20),
		Vector3(0.44, 0.35, 0.25),
		Vector3(0.30, 0.38, 0.29),
		Vector3(0.12, 0.42, 0.30)
	], HAIR, 48, 0.34)
	_ellipsoid(head_pivot, "SideHairL", Vector3(-0.48, 0.22, 0.08), Vector3(0.15, 0.34, 0.20), HAIR, 0.35)
	_ellipsoid(head_pivot, "SideHairR", Vector3(0.48, 0.22, 0.08), Vector3(0.15, 0.34, 0.20), HAIR, 0.35)

	# Half-lidded eyes and heavy angled brows preserve the Frocks expression.
	for side in [-1.0, 1.0]:
		_ellipsoid(head_pivot, "EyeWhite", Vector3(side * 0.205, 0.365, 0.438), Vector3(0.18, 0.085, 0.052), EYE, 0.3)
		_ellipsoid(head_pivot, "Iris", Vector3(side * 0.205, 0.36, 0.483), Vector3(0.068, 0.070, 0.026), Color(0.055, 0.075, 0.10), 0.25)
		_ellipsoid(head_pivot, "Pupil", Vector3(side * 0.205, 0.36, 0.503), Vector3(0.030, 0.046, 0.015), HAIR, 0.2)
		var brow := _box(head_pivot, "HeavyBrow", Vector3(side * 0.205, 0.505, 0.47), Vector3(0.29, 0.075, 0.065), HAIR, 0.4)
		brow.rotation.z = side * -0.16
	_ellipsoid(head_pivot, "Nose", Vector3(0.0, 0.22, 0.49), Vector3(0.095, 0.12, 0.09), SKIN_LIGHT)
	_box(head_pivot, "Mouth", Vector3(0.0, 0.055, 0.478), Vector3(0.18, 0.025, 0.018), Color(0.20, 0.045, 0.025), 0.75)

	# Sleeves blend into tapered arm meshes; small fists remain stylized.
	for side in [-1.0, 1.0]:
		var arm := Node3D.new()
		arm.name = "ArmRig"
		arm.position = Vector3(side * 0.51, 1.82, 0.0)
		character.add_child(arm)
		_profile_mesh(arm, "TShirtSleeve", Vector3(0.0, -0.12, 0.0), [
			Vector3(0.19, -0.28, 0.19),
			Vector3(0.21, -0.17, 0.21),
			Vector3(0.20, 0.02, 0.20),
			Vector3(0.16, 0.16, 0.16)
		], SHIRT, 40, 0.82)
		_profile_mesh(arm, "ArmSkin", Vector3(0.0, -0.57, 0.0), [
			Vector3(0.105, -0.45, 0.11),
			Vector3(0.12, -0.34, 0.12),
			Vector3(0.135, -0.14, 0.13),
			Vector3(0.15, 0.04, 0.15)
		], SKIN, 40, 0.55)
		_ellipsoid(arm, "Fist", Vector3(0.0, -1.05, 0.035), Vector3(0.205, 0.20, 0.19), SKIN)
		_ellipsoid(arm, "Knuckles", Vector3(0.0, -1.02, 0.19), Vector3(0.15, 0.09, 0.055), SKIN_LIGHT)
		arms.append(arm)

	# Straight tapered trouser legs and compact sneakers.
	for side in [-1.0, 1.0]:
		var leg := Node3D.new()
		leg.name = "LegRig"
		leg.position = Vector3(side * 0.235, 0.91, 0.0)
		character.add_child(leg)
		_profile_mesh(leg, "TailoredTrouserLeg", Vector3(0.0, -0.39, 0.0), [
			Vector3(0.13, -0.82, 0.14),
			Vector3(0.145, -0.68, 0.15),
			Vector3(0.16, -0.42, 0.16),
			Vector3(0.18, -0.14, 0.18),
			Vector3(0.19, 0.04, 0.19)
		], TROUSERS, 40, 0.84)
		_ellipsoid(leg, "SneakerSole", Vector3(0.0, -0.91, 0.075), Vector3(0.35, 0.085, 0.47), Color(0.075, 0.08, 0.09), 0.48)
		_ellipsoid(leg, "SneakerUpper", Vector3(0.0, -0.85, 0.11), Vector3(0.31, 0.16, 0.42), SHIRT, 0.42)
		legs.append(leg)

func _process(delta: float) -> void:
	elapsed = fmod(elapsed + delta, DURATION)
	if character == null:
		return
	var t := elapsed
	character.position.y = 0.012 * sin(t * TAU / 3.2)
	character.rotation.y = 0.055 * sin(t * TAU / 8.0)
	head_pivot.rotation.y = 0.035 * sin(t * TAU / 5.5)
	head_pivot.rotation.x = 0.012 * sin(t * TAU / 4.0)
	for i in range(arms.size()):
		var direction := -1.0 if i == 0 else 1.0
		arms[i].rotation.z = direction * (0.035 + 0.045 * sin(t * 1.6 + float(i)))
	for i in range(legs.size()):
		legs[i].rotation.x = 0.008 * sin(t * 1.4 + float(i) * PI)
	camera.position = camera_home + Vector3(0.075 * sin(t * TAU / 10.0), 0.018 * sin(t * TAU / 7.0), -0.08 * sin(t * TAU / 15.0))
	camera.look_at(Vector3(0.0, 1.64, 0.0), Vector3.UP)
