extends Node3D

const DURATION := 15.0
const YELLOW := Color(1.0, 0.78, 0.12)
const BLACK := Color(0.018, 0.022, 0.03)
const WHITE := Color(0.96, 0.96, 0.91)

var character: Node3D
var camera: Camera3D
var arms: Array[Node3D] = []
var legs: Array[Node3D] = []
var elapsed := 0.0

func _ready() -> void:
	_setup_world()
	_build_character()

func _setup_world() -> void:
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.035, 0.055, 0.09)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.62, 0.68, 0.82)
	env.ambient_light_energy = 0.8
	world.environment = env
	add_child(world)

	var key := DirectionalLight3D.new()
	key.rotation_degrees = Vector3(-32, -28, 0)
	key.light_energy = 2.0
	key.shadow_enabled = true
	add_child(key)

	var fill := OmniLight3D.new()
	fill.position = Vector3(-3.5, 2.0, 2.0)
	fill.light_color = Color(0.3, 0.62, 1.0)
	fill.light_energy = 2.2
	fill.omni_range = 9.0
	add_child(fill)

	camera = Camera3D.new()
	camera.position = Vector3(0, 1.55, 7.4)
	camera.look_at(Vector3(0, 1.35, 0), Vector3.UP)
	camera.fov = 34.0
	add_child(camera)
	camera.current = true

	var floor := MeshInstance3D.new()
	var floor_mesh := PlaneMesh.new()
	floor_mesh.size = Vector2(30, 30)
	floor.mesh = floor_mesh
	floor.position.y = -0.04
	var floor_mat := StandardMaterial3D.new()
	floor_mat.albedo_color = Color(0.055, 0.075, 0.11)
	floor_mat.roughness = 0.82
	floor.material_override = floor_mat
	add_child(floor)

func _mat(color: Color, roughness := 0.62, metallic := 0.0) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = roughness
	material.metallic = metallic
	return material

func _sphere(parent: Node3D, name: String, pos: Vector3, scale: Vector3, color: Color) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = name
	var mesh := SphereMesh.new()
	mesh.radius = 0.5
	mesh.height = 1.0
	node.mesh = mesh
	node.position = pos
	node.scale = scale
	node.material_override = _mat(color)
	parent.add_child(node)
	return node

func _box(parent: Node3D, name: String, pos: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = name
	var mesh := BoxMesh.new()
	mesh.size = size
	node.mesh = mesh
	node.position = pos
	node.material_override = _mat(color)
	parent.add_child(node)
	return node

func _build_character() -> void:
	character = Node3D.new()
	character.name = "Frocks"
	add_child(character)

	# Body and clothing silhouette.
	_sphere(character, "Torso", Vector3(0, 1.42, 0), Vector3(0.94, 1.08, 0.48), BLACK)
	_sphere(character, "Neck", Vector3(0, 2.02, 0), Vector3(0.3, 0.3, 0.3), YELLOW)
	_sphere(character, "Head", Vector3(0, 2.48, 0), Vector3(0.78, 0.84, 0.72), YELLOW)

	# Hair cap and swept fringe.
	_sphere(character, "HairCap", Vector3(0, 2.91, -0.025), Vector3(0.8, 0.34, 0.75), Color(0.018, 0.02, 0.025))
	_sphere(character, "HairFringe", Vector3(0, 2.78, 0.42), Vector3(0.63, 0.19, 0.22), Color(0.018, 0.02, 0.025))

	# Eyes, brows and subtle mouth facing camera (-Z).
	for side in [-1.0, 1.0]:
		_sphere(character, "EyeWhite", Vector3(side * 0.23, 2.52, 0.635), Vector3(0.17, 0.105, 0.075), WHITE)
		_sphere(character, "Iris", Vector3(side * 0.23, 2.515, 0.7), Vector3(0.072, 0.082, 0.035), Color(0.08, 0.12, 0.16))
		var brow := _box(character, "Eyebrow", Vector3(side * 0.23, 2.68, 0.65), Vector3(0.27, 0.065, 0.07), Color(0.025, 0.02, 0.018))
		brow.rotation.z = side * -0.12
	_sphere(character, "Nose", Vector3(0, 2.39, 0.69), Vector3(0.105, 0.13, 0.11), Color(0.9, 0.61, 0.08))
		_box(character, "Mouth", Vector3(0, 2.24, 0.69), Vector3(0.22, 0.035, 0.035), Color(0.18, 0.045, 0.025))

	# Arms are pivoted at shoulders for a continuous idle gesture.
	for side in [-1.0, 1.0]:
		var pivot := Node3D.new()
		pivot.position = Vector3(side * 0.54, 1.78, 0)
		character.add_child(pivot)
		_sphere(pivot, "UpperArm", Vector3(0, -0.31, 0), Vector3(0.27, 0.58, 0.28), BLACK)
		_sphere(pivot, "Hand", Vector3(0, -0.69, 0.02), Vector3(0.23, 0.24, 0.23), YELLOW)
		arms.append(pivot)

	# Legs, shoes and a subtle studio floor shadow.
	for side in [-1.0, 1.0]:
		var pivot := Node3D.new()
		pivot.position = Vector3(side * 0.25, 0.92, 0)
		character.add_child(pivot)
		_sphere(pivot, "TrouserLeg", Vector3(0, -0.36, 0), Vector3(0.29, 0.78, 0.32), BLACK)
		_sphere(pivot, "Shoe", Vector3(0, -0.78, -0.1), Vector3(0.34, 0.19, 0.48), Color(0.008, 0.01, 0.015))
		legs.append(pivot)

func _process(_delta: float) -> void:
	var t := fmod(float(Time.get_ticks_msec()) / 1000.0, DURATION)
	if character == null:
		return
	character.position.y = 0.035 * sin(t * TAU / 3.0)
	character.rotation.y = 0.10 * sin(t * TAU / 8.0)
	for i in range(arms.size()):
		var direction := -1.0 if i == 0 else 1.0
		arms[i].rotation.z = direction * (0.08 + 0.12 * sin(t * 2.0 + float(i)))
	for i in range(legs.size()):
		legs[i].rotation.x = 0.025 * sin(t * 2.0 + float(i) * PI)
	camera.position.x = 0.12 * sin(t * TAU / 10.0)
	camera.look_at(Vector3(0, 1.42, 0), Vector3.UP)
